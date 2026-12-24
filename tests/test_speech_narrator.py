"""Tests for the narrator, captions, and the speaker button (Stage 3,
Tasks 5 and 6)."""

import pygame

from tests.helpers import click, key, make_app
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
    for _ in range(round(longest / STEP)):
        if narrator.state == narrators.IDLE:
            return
        narrator.update(STEP)
    raise AssertionError('The friend never stopped speaking.')


def recorder(app):
    played = []
    app.audio.play_speech = played.append
    return played


def said(narrator):
    """What the friend is saying now, with or without a caption."""
    return narrator.current.caption if narrator.current else None


SHIELD = "Let's charge the shield!"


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
    narrator.say_line('shield.start')
    narrator.update(STEP)
    assert len(played) == 1  # the words only (RJC, Stage 3, Prompt 2)
    assert played[0] is not app.audio.sound('friend_cat')


def test_a_friend_introduces_itself_with_its_sound(pygame_ready):
    app = make_app()
    narrator = app.narrator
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
    run_for(narrator, 1)
    played = recorder(app)
    click(app, layout.SPEAKER_BUTTON.center)
    assert said(narrator) == MESSAGE
    assert narrator.part == 0 and narrator.speaking
    assert played  # it started again
    run_until_quiet(narrator)
    click(app, layout.SPEAKER_BUTTON.center)
    assert said(narrator) == MESSAGE  # and again, at any time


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
    narrator.say_line('shield.start')
    assert narrator.caption == SHIELD
    while narrator.speaking:
        narrator.update(STEP)
    assert narrator.caption == SHIELD
    run_for(narrator, narrators.CAPTION_LINGER - 0.1)
    assert narrator.caption == SHIELD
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
    app.narrator.say_line('shield.start')
    assert app.narrator.speaking
    assert app.narrator.caption is None


def test_with_no_sound_the_caption_always_shows_for_reading(pygame_ready):
    app = make_app()
    app.settings.captions = False
    app.settings.speech_volume = 0
    app.apply_settings()
    narrator = app.narrator
    played = recorder(app)
    narrator.say_line('shield.start')
    assert narrator.caption == SHIELD  # even with captions turned off
    assert narrator.state == narrators.READING and played == []
    words = len(SHIELD.split())
    reading = narrators.READING_SECONDS
    reading += narrators.READING_SECONDS_PER_WORD * words
    run_for(narrator, reading - 0.1)
    assert narrator.caption == SHIELD
    run_for(narrator, 0.2)
    assert narrator.caption is None


def test_with_no_voice_on_this_mac_the_game_shows_captions(
    pygame_ready, monkeypatch
):
    monkeypatch.setattr(voices, 'installed_voices', lambda: ())
    app = make_app()
    assert app.narrator.voice is None
    assert app.narrator.state == narrators.READING
    app.narrator.say_line('shield.start')
    assert app.narrator.caption == SHIELD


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
    narrator.say_line('shield.start')
    assert maker.asked == ["Let's charge the shield!"]
    assert narrator.caption == "Let's charge the shield!"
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
    narrator.say_line('shield.start')
    run_for(narrator, narrators.LONGEST_WAIT + 0.1)
    assert narrator.state == narrators.READING
    assert narrator.caption == "Let's charge the shield!"
    maker.broken = True
    narrator.say_line('shield.done')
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
    click(app, menu.buttons.buttons[0].rect.center)  # keep going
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
    click(app, app.scenes.top.buttons.buttons[1].rect.center)
    assert saved == [1]  # saved straight away
    assert app.closing
    assert app.narrator.caption == 'Well done today! See you next time.'
    click(app, layout.PAUSE_BUTTON.center)  # nothing works while closing
    app.run(max_frames=600, realtime=False)
    assert app.running is False
    assert app.game_time < 6


def test_closing_the_window_does_not_wait_for_a_goodbye(pygame_ready):
    app = make_app()
    app.running = True
    app.handle_event(pygame.event.Event(pygame.QUIT))
    assert app.running is False
    assert not app.closing
