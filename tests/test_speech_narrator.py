"""Tests for the narrator, captions, and the speaker button (Stage 3,
Tasks 5 and 6)."""

import pygame
import pytest

from tests.helpers import click, key, make_app
from wizardcastle.app import LONGEST_GOODBYE
from wizardcastle.speech import narrator as narrators
from wizardcastle.speech import voice as voices
from wizardcastle.speech.script import Speech
from wizardcastle.scenes.pause import PauseMenu
from wizardcastle.ui import caption, layout

STEP = 1 / 60
MESSAGE = 'The castle is ready. The rest of the game is on its way!'


def run_for(narrator, seconds):
    for _ in range(round(seconds / STEP)):
        narrator.update(STEP)


def run_until_quiet(narrator, longest=30):
    """Until the friend has finished, and paused, so whatever is said
    next starts straight away."""
    for _ in range(round(longest / STEP)):
        if narrator.state == narrators.IDLE and not narrator.waiting:
            run_for(narrator, narrator.between_messages)
            return
        narrator.update(STEP)
    raise AssertionError('The friend never stopped speaking.')


def clip_length(narrator, words):
    path = narrator.maker.ready(narrator.voice, narrator.rate, words)
    return voices.clip_seconds(path)


def start_times(narrator, longest=30):
    """Run until the friend is quiet, and return when each part
    started playing, in seconds, as (part, time)."""
    starts, time, before = [], 0.0, None
    for _ in range(round(longest / STEP)):
        now = (id(narrator.current), narrator.part, narrator.state)
        if narrator.state == narrators.PLAYING and now != before:
            starts.append((narrator.current, narrator.part, time))
        before = now
        if narrator.state == narrators.IDLE and not narrator.waiting:
            return starts
        narrator.update(STEP)
        time += STEP
    raise AssertionError('The friend never stopped speaking.')


def recorder(app):
    played = []
    app.audio.play_speech = played.append
    return played


def said(narrator):
    """What the friend is saying now, with or without a caption."""
    return narrator.current.caption if narrator.current else None


# A line with one way of saying it, read from the script so RJC can
# change its words.
LINE = 'wand.full'


def words_of(app, line_id=LINE):
    return app.script.line(line_id).words


# --- Speaking
# ------------------------------------------------------------


def test_the_test_screen_speaks_when_it_opens(pygame_ready):
    app = make_app()
    narrator = app.narrator
    assert said(narrator) == MESSAGE
    assert narrator.speaking
    # The words are already on the screen, so they are not captioned.
    assert narrator.caption is None
    run_until_quiet(narrator)
    assert said(narrator) is None
    assert not narrator.speaking


def test_no_animal_sound_comes_before_the_friend_speaks(pygame_ready):
    app = make_app()
    narrator = app.narrator
    run_until_quiet(narrator)
    played = recorder(app)
    narrator.say_line(LINE)
    narrator.update(STEP)
    assert len(played) == 1  # the words only (RJC, Stage 3, Prompt 2)
    assert played[0] is not app.audio.sound('friend_cat')


def test_a_friend_introduces_itself_with_its_sound(pygame_ready):
    app = make_app()
    narrator = app.narrator
    run_until_quiet(narrator)
    played = recorder(app)
    owl = next(f for f in app.characters.friends if f.kind == 'owl')
    narrator.introduce(owl)
    hoot = app.audio.sound('friend_owl')
    assert played == [hoot]  # its own sound first
    assert narrator.caption == "Hoo, hoo... I'm an owl!"
    run_for(narrator, hoot.get_length() + 0.05)
    assert len(played) == 2 and narrator.state == narrators.PLAYING


def test_speeches_are_said_one_after_another(pygame_ready):
    app = make_app()
    narrator = app.narrator
    played = recorder(app)
    run_until_quiet(narrator)
    played.clear()
    narrator.say(
        Speech.same('One.'), Speech.same('Two.'), Speech.same('Three.')
    )
    run_until_quiet(narrator)
    assert len(played) == 3
    assert narrator.last.caption == 'One. Two. Three.'


def test_the_speaker_button_says_it_again_from_the_start(pygame_ready):
    app = make_app()
    narrator = app.narrator
    run_until_quiet(narrator)
    played = recorder(app)
    click(app, layout.SPEAKER_BUTTON.center)
    assert said(narrator) == MESSAGE
    assert narrator.part == 0 and narrator.speaking
    assert played  # it started again


def test_the_speaker_button_never_cuts_the_friend_off(pygame_ready):
    """Pressed while the friend is speaking, the line is said again
    once the friend has finished (RJC, Stage 4, Prompt 2)."""
    app = make_app()
    narrator = app.narrator
    run_for(narrator, 1)
    first = narrator.current
    click(app, layout.SPEAKER_BUTTON.center)
    click(app, layout.SPEAKER_BUTTON.center)  # twice adds nothing more
    assert narrator.current is first and narrator.part == 0
    assert len(narrator.waiting) == 1
    while narrator.state != narrators.LINGERING:
        narrator.update(STEP)
    # Said again from the start, after the pause between messages.
    run_for(narrator, narrator.between_messages + STEP)
    assert said(narrator) == MESSAGE
    assert narrator.state == narrators.PLAYING and narrator.part == 0
    assert narrator.waiting == []


def test_pressing_the_speaker_again_and_again_says_it_once(pygame_ready):
    """RJC, Stage 4, Prompt 4: however many times the child presses the
    speaker button while the friend is speaking, the friend says it
    again only once, after they have finished."""
    app = make_app()
    narrator = app.narrator
    starts, before = 0, None
    # The child presses all the time the friend is speaking: through the
    # test screen's words, the pause, and the words said again.
    for _ in range(round(30 / STEP)):
        if narrator.busy:
            click(app, layout.SPEAKER_BUTTON.center)
            assert len(narrator.waiting) <= 1
        elif starts:
            break
        started = narrator.state == narrators.PLAYING and narrator.part == 0
        if started and before != narrators.PLAYING:
            starts += 1
        before = narrator.state
        narrator.update(STEP)
    assert starts == 2  # the first time, and once again
    run_for(narrator, 10)
    assert narrator.state == narrators.IDLE and narrator.waiting == []
    # Pressed once the friend is quiet, it is said again.
    click(app, layout.SPEAKER_BUTTON.center)
    assert said(narrator) == MESSAGE


def test_a_click_anywhere_in_the_top_left_corner_counts(pygame_ready):
    app = make_app(size=(3456, 2234))  # this Mac, with gaps top and bottom
    narrator = app.narrator
    for position in ((1, 1), (130, 130), (-15, -15), (130, 5)):
        narrator.stop()
        click(app, position)
        assert narrator.speaking, position
    narrator.stop()
    click(app, (200, 200))  # outside the corner
    assert not narrator.speaking


def test_the_s_key_says_it_again_unless_the_screen_takes_letters(
    pygame_ready,
):
    app = make_app()
    narrator = app.narrator
    narrator.stop()
    key(app, pygame.K_s)
    assert said(narrator) == MESSAGE
    narrator.stop()
    app.scenes.top.uses_letter_keys = True  # such as typing a name
    key(app, pygame.K_s)
    assert said(narrator) is None


def test_the_speaker_button_glows_while_the_friend_speaks(pygame_ready):
    app = make_app()
    speaker = app.scenes.top.buttons.buttons[0]
    assert speaker.glow()
    run_until_quiet(app.narrator)
    assert not speaker.glow()


# --- Captions
# ------------------------------------------------------------


def test_the_caption_stays_a_moment_for_slower_readers(pygame_ready):
    app = make_app()
    narrator = app.narrator
    words = words_of(app)
    run_until_quiet(narrator)
    narrator.say_line(LINE)
    assert narrator.caption == words
    while narrator.speaking:
        narrator.update(STEP)
    assert narrator.caption == words
    run_for(narrator, narrators.CAPTION_LINGER - 0.1)
    assert narrator.caption == words
    run_for(narrator, 0.2)
    assert narrator.caption is None


def test_a_long_caption_stays_long_enough_to_read(pygame_ready):
    app = make_app()
    narrator = app.narrator
    words = ' '.join(['Sparks'] * 30)
    narrator.say(Speech(words, 'Hi.'))  # quick to say, slow to read
    while narrator.speaking:
        narrator.update(STEP)
    reading = narrators.READING_SECONDS
    reading += narrators.READING_SECONDS_PER_WORD * 30
    run_for(narrator, reading - narrators.CAPTION_LINGER - 1)
    assert narrator.caption == words
    run_for(narrator, narrators.CAPTION_LINGER + 1.1)
    assert narrator.caption is None


def test_captions_can_be_turned_off(pygame_ready):
    app = make_app()
    app.settings.captions = False
    app.apply_settings()
    app.narrator.say_line(LINE)
    assert app.narrator.speaking
    assert app.narrator.caption is None


def test_with_no_sound_the_caption_always_shows_for_reading(pygame_ready):
    app = make_app()
    app.settings.captions = False
    app.settings.speech_volume = 0
    app.apply_settings()
    narrator = app.narrator
    words = words_of(app)
    run_until_quiet(narrator)
    played = recorder(app)
    narrator.say_line(LINE)
    assert narrator.caption == words  # even with captions turned off
    assert narrator.state == narrators.READING and played == []
    reading = narrators.READING_SECONDS
    reading += narrators.READING_SECONDS_PER_WORD * len(words.split())
    run_for(narrator, reading - 0.1)
    assert narrator.caption == words
    run_for(narrator, 0.2)
    assert narrator.caption is None


def test_with_no_voice_on_this_mac_the_game_shows_captions(
    pygame_ready, monkeypatch
):
    monkeypatch.setattr(voices, 'installed_voices', lambda: ())
    app = make_app()
    assert app.narrator.voice is None
    assert app.narrator.state == narrators.READING
    run_until_quiet(app.narrator)
    app.narrator.say_line(LINE)
    assert app.narrator.caption == words_of(app)


def test_every_screen_draws_the_caption(pygame_ready, monkeypatch):
    drawn = []
    real = caption.draw_caption

    def draw(canvas, theme, assets, words, friend):
        drawn.append((words, friend))
        return real(canvas, theme, assets, words, friend)

    monkeypatch.setattr(caption, 'draw_caption', draw)
    app = make_app()
    app.run(max_frames=1, realtime=False)
    assert drawn == []  # the test screen already shows its words
    app.pause()
    app.run(max_frames=1, realtime=False)
    assert drawn == [
        (
            'The game is paused. Keep going, or stop here?',
            'friends/friend_cat',
        )
    ]


def test_the_longest_caption_fits_at_every_text_size(pygame_ready):
    app = make_app()
    longest = max((s.caption for s in app.everything_to_say()), key=len)
    lines = []
    for size in ('small', 'medium', 'large', 'extra_large'):
        app.settings.text_size = size
        app.apply_settings()
        app.run(max_frames=1, realtime=False)
        canvas = app.display.canvas
        bubble = caption.bubble_rect(canvas, app.theme, longest)
        assert bubble.left > layout.CAPTION_FRIEND.right
        assert bubble.bottom <= layout.CAPTION_FRIEND.bottom
        assert bubble.top > layout.FIELD.top
        assert bubble.right < 1920
        lines.append(bubble.height / app.theme.text_px())
    # Bigger text gets a wider bubble, so it needs only a few lines.
    assert max(lines) < 6


# --- A clip that isn't ready yet --------------------------------------


class SlowMaker:
    """A clip maker whose clips are ready only when the test says so."""

    def __init__(self, path):
        self.path = path
        self.allowed = False
        self.broken = False
        self.asked = []

    def request(self, voice, rate, words, urgency=voices.NOW):
        self.asked.append(words)

    def ready(self, voice, rate, words):
        return self.path if self.allowed else None

    def failed(self, voice, rate, words):
        return self.broken

    def stop(self):
        pass


def slow_narrator(app, tmp_path):
    path = tmp_path / 'clip.wav'
    voices.silent_clip('One two three', 'Daniel', 160, path)
    maker = SlowMaker(path)
    app.narrator = narrators.Narrator(
        app.script, maker, app.audio, 'Daniel', 160
    )
    return app.narrator, maker


def test_the_caption_shows_while_a_clip_is_being_made(pygame_ready, tmp_path):
    app = make_app()
    narrator, maker = slow_narrator(app, tmp_path)
    narrator.say_line(LINE)
    assert maker.asked == [words_of(app)]
    assert narrator.caption == words_of(app)
    run_for(narrator, 1)
    assert narrator.state == narrators.WAITING
    maker.allowed = True
    narrator.update(STEP)
    assert narrator.state == narrators.PLAYING


def test_a_clip_that_never_comes_leaves_the_caption_to_read(
    pygame_ready, tmp_path
):
    app = make_app()
    narrator, maker = slow_narrator(app, tmp_path)
    narrator.say_line(LINE)
    run_for(narrator, narrators.LONGEST_WAIT + 0.1)
    assert narrator.state == narrators.READING
    assert narrator.caption == words_of(app)
    maker.broken = True
    run_until_quiet(narrator)
    narrator.say_line('help.type_it')
    narrator.update(STEP)
    assert narrator.state == narrators.READING


# --- Pause, and stopping ----------------------------------------------


def test_pause_stops_the_friend_and_keep_going_does_not_replay(pygame_ready):
    app = make_app()
    narrator = app.narrator
    app.pause()
    assert narrator.caption == 'The game is paused. Keep going, or stop here?'
    # The pause menu has its own speaker button, top left.
    menu = app.scenes.top
    assert menu.buttons.buttons[-1].rect == layout.SPEAKER_BUTTON
    narrator.stop()
    click(app, layout.SPEAKER_BUTTON.center)
    assert narrator.caption.startswith('The game is paused.')
    keep_going = menu.buttons.buttons[0].rect.center
    click(app, keep_going)  # it waits for the friend (Prompt 6)
    assert isinstance(app.scenes.top, PauseMenu)
    while narrator.holding:
        app.tick()
    click(app, keep_going)
    assert not isinstance(app.scenes.top, PauseMenu)
    assert narrator.caption is None  # nothing is replayed
    click(app, layout.SPEAKER_BUTTON.center)
    assert said(narrator) == MESSAGE  # the screen's own words again


def test_stop_here_saves_says_goodbye_then_closes(pygame_ready):
    app = make_app()
    saved = []
    real_save = app.save
    app.save = lambda: (saved.append(1), real_save())
    app.pause()
    stop_here = app.scenes.top.buttons.buttons[1].rect.center
    # The child hears the two choices before choosing (Prompt 6).
    click(app, stop_here)
    assert saved == [] and not app.closing
    assert app.narrator.caption.startswith('The game is paused.')
    while app.narrator.holding:
        app.tick()
    click(app, stop_here)
    assert saved == [1]  # saved straight away
    assert app.closing
    click(app, layout.PAUSE_BUTTON.center)  # nothing works while closing
    goodbyes = [words for words, _ in app.script.line('pause.goodbye').ways]
    while app.narrator.caption not in goodbyes:
        app.tick()
    app.run(max_frames=600, realtime=False)
    assert app.running is False
    assert app.game_time < LONGEST_GOODBYE


def test_the_friend_is_never_cut_off(pygame_ready):
    """Something said while the friend is speaking waits its turn (RJC,
    Stage 4, Prompt 2)."""
    app = make_app()
    narrator = app.narrator
    run_until_quiet(narrator)
    first = narrator.say(Speech.same('One, two, three, four.'))
    second = narrator.say(Speech.same('Five.'))
    assert narrator.current is first and narrator.is_waiting(second)
    assert narrator.busy and narrator.speaking
    while narrator.current is first:
        narrator.update(STEP)
    assert narrator.current is second and narrator.part == 0
    run_until_quiet(narrator)


# --- Taking time (RJC, Stage 4, Prompt 4) -----------------------------


def test_the_friend_pauses_between_two_messages(pygame_ready):
    app = make_app()
    narrator = app.narrator
    assert narrator.between_messages == app.tuning.between_messages_seconds
    run_until_quiet(narrator)
    first = narrator.say(Speech.same('Are you ready?'))
    second = narrator.say(Speech.same('One times one is one.'))
    starts = start_times(narrator)
    assert [item for item, _, _ in starts] == [first, second]
    finished = starts[0][2] + clip_length(narrator, 'Are you ready?')
    gap = starts[1][2] - finished
    assert gap == pytest.approx(narrator.between_messages, abs=0.05)


def test_the_friend_pauses_after_finishing_before_saying_more(pygame_ready):
    """Even something said just after the friend has finished waits for
    the pause, such as the next question after "Next question."."""
    app = make_app()
    narrator = app.narrator
    run_until_quiet(narrator)
    narrator.say(Speech.same('Next question.'))
    while narrator.state != narrators.LINGERING:
        narrator.update(STEP)
    following = narrator.say(Speech.same('Six times seven.'))
    assert narrator.is_waiting(following) and narrator.holding
    run_for(narrator, narrator.between_messages - 0.1)
    assert narrator.is_waiting(following)
    run_for(narrator, 0.2)
    assert narrator.current is following


def test_a_short_pause_between_sentences_and_a_longer_one_for_a_break(
    pygame_ready,
):
    app = make_app()
    narrator = app.narrator
    run_until_quiet(narrator)
    words = ('Well done!', 'Six.', 'Seven.')
    narrator.say(
        Speech.same(words[0]),
        Speech.same(words[1]),
        narrators.BREAK,
        Speech.same(words[2]),
    )
    starts = start_times(narrator)
    assert [part for _, part, _ in starts] == [0, 1, 2]
    ends = [
        time + clip_length(narrator, said)
        for (_, _, time), said in zip(starts, words)
    ]
    sentence = starts[1][2] - ends[0]
    message = starts[2][2] - ends[1]
    assert sentence == pytest.approx(narrator.between_sentences, abs=0.05)
    assert message == pytest.approx(narrator.between_messages, abs=0.05)
    # One utterance: the speaker button says all of it again.
    assert narrator.last.caption == 'Well done! Six. Seven.'


def test_counting_keeps_a_steady_beat(pygame_ready):
    app = make_app()
    narrator = app.narrator
    run_until_quiet(narrator)
    beat = narrators.Pause(beat=1.25)
    narrator.say(
        Speech.same('Seven...'),
        beat,
        Speech.same('Fourteen...'),
        beat,
        Speech.same('Twenty-one!'),
    )
    starts = [time for _, _, time in start_times(narrator)]
    gaps = [later - earlier for earlier, later in zip(starts, starts[1:])]
    assert all(gap == pytest.approx(1.25, abs=0.05) for gap in gaps)


def test_a_line_is_never_said_the_same_way_twice_in_a_row(pygame_ready):
    app = make_app()
    narrator = app.narrator
    ways = {words for words, _ in app.script.line('cheer.right').ways}
    assert len(ways) > 2
    said_ = [narrator.speech('cheer.right').caption for _ in range(300)]
    assert set(said_) == ways  # every way comes up
    assert all(one != two for one, two in zip(said_, said_[1:]))
    # A line with one way is always said that way.
    assert {narrator.speech(LINE).caption for _ in range(5)} == {words_of(app)}


def test_the_child_waits_while_the_friend_speaks(pygame_ready):
    app = make_app()
    narrator = app.narrator
    assert narrator.holding  # the test screen's words
    run_until_quiet(narrator)
    assert not narrator.holding
    narrator.say(Speech.same('Choose one.'))
    assert narrator.holding
    while narrator.state != narrators.LINGERING:
        narrator.update(STEP)
    # The caption stays a moment, but the child can go on.
    assert narrator.caption and not narrator.holding


def test_an_aside_never_holds_the_child_up(pygame_ready):
    """A choice's number, said as the child rests on it, lets the child
    choose straight away, and the speaker button still repeats what the
    friend asked."""
    app = make_app()
    narrator = app.narrator
    run_until_quiet(narrator)
    asked = narrator.say(Speech.same('Which one?'))
    while narrator.state != narrators.LINGERING:
        narrator.update(STEP)
    number = narrator.say(Speech('', 'forty-two'), aside=True)
    assert narrator.current is number  # at once: no pause first
    assert narrator.speaking and not narrator.holding
    assert narrator.last is asked
    narrator.repeat()
    assert narrator.is_waiting(asked)


def test_only_the_newest_thing_waits(pygame_ready):
    app = make_app()
    narrator = app.narrator
    run_until_quiet(narrator)
    first = narrator.say(Speech.same('One, two, three, four.'))
    narrator.say(Speech.same('Five.'))
    newest = narrator.say(Speech.same('Six.'), replace_waiting=True)
    # "Five." was never started, so nothing is cut off by dropping it.
    assert narrator.current is first
    assert narrator.waiting == [newest]


def test_pausing_silences_the_friend_and_what_was_waiting(pygame_ready):
    app = make_app()
    narrator = app.narrator
    narrator.say(Speech.same('Five.'))
    app.pause()
    assert narrator.caption == 'The game is paused. Keep going, or stop here?'
    assert narrator.waiting == []


def test_closing_the_window_does_not_wait_for_a_goodbye(pygame_ready):
    app = make_app()
    app.running = True
    app.handle_event(pygame.event.Event(pygame.QUIT))
    assert app.running is False
    assert not app.closing
