"""The narrator: the friend says a line, with its caption.

Every screen speaks through the one narrator (the audio-cues skill). It
plays the clips on the speech channel, and remembers the last thing
said, for the speaker button. A friend's own sound plays only when the
friend introduces itself, such as when the child is choosing a friend:
"Meow... I'm a cat!" (RJC, Stage 3, Prompt 2). Captions
show the words, unless a player turns them off (Stage 3, Query 2).

The friend is never cut off (RJC, Stage 4, Prompt 2). Anything said
while the friend is speaking waits its turn, so the child always hears
the whole of what to do next. A screen can say that something newer
replaces what is still waiting, which was never started, so the friend
never falls behind. Only pausing silences the friend (``stop``), as the
whole game stops.

The friend takes their time (RJC, Stage 4, Prompt 4):
- a short pause between the sentences of one thing the friend says,
  and a longer one between two things, such as "Let's charge the
  shield! Are you ready?" and the first fact. A ``BREAK`` starts a new
  message within one utterance, and the caption shows one message at a
  time, so it stays short;
- while the friend speaks, the child waits: ``holding`` says so, and
  the screens take no answers or choices until the friend has finished.
  Words the child asks for by resting on a choice are an ``aside``:
  they never hold the child up, and the speaker button doesn't repeat
  them;
- a line with several ways of saying it, such as the cheers, is said
  one way at random, never the same way twice in a row.

The narrator keeps its own time, moved on by ``update``, so tests can
follow it exactly without any sound. If a clip isn't ready, the caption
shows straight away and the words follow when the clip is made. If the
friend can't be heard at all, the caption always shows, for long enough
to read, so sound is never needed to play.
"""

import logging
import math
import random
from collections import OrderedDict
from dataclasses import dataclass

from wizardcastle.config import Friend
from wizardcastle.speech import names, voice as voices
from wizardcastle.speech.script import Script, Speech

log = logging.getLogger(__name__)

# The caption stays at least this long after the friend finishes, and
# longer if it needs more time to read, for slower readers.
CAPTION_LINGER = 2.0
# With no sound, a caption shows for this long, plus a little for each
# word.
READING_SECONDS = 1.5
READING_SECONDS_PER_WORD = 0.4
# If a clip still isn't made after this long, the friend gives up
# speaking that line, and the caption shows for reading instead.
LONGEST_WAIT = 3.0
KEPT_CLIPS = 64  # clips kept loaded, ready to play again
# The pauses, in seconds, unless the tuning file says otherwise.
BETWEEN_SENTENCES = 0.3
BETWEEN_MESSAGES = 1.0

IDLE = 'idle'
INTRO = 'intro'  # a sound before the words, such as a friend's sound
WAITING = 'waiting'  # for a clip to be made
PLAYING = 'playing'
RESTING = 'resting'  # a pause between two parts of what is said
LINGERING = 'lingering'  # the caption, after the friend finishes
READING = 'reading'  # the caption, with no sound
# The friend is saying something (or showing it to read).
_SAYING = (INTRO, WAITING, PLAYING, RESTING, READING)


@dataclass(frozen=True)
class Pause:
    """A pause after one part of what the friend says.

    With ``message``, the next part starts a new message, after the
    longer pause between messages. With ``beat``, the parts keep a
    steady pace, as in counting: the next part starts at least ``beat``
    seconds after this one started.
    """

    message: bool = False
    beat: float = 0.0


BREAK = Pause(message=True)


@dataclass(frozen=True)
class Utterance:
    """What the friend says at one time: one or more speeches, perhaps
    after a sound, with the pause after each."""

    speeches: tuple[Speech, ...]
    show_caption: bool = True
    sound: str | None = None
    pauses: tuple[Pause | None, ...] = ()
    aside: bool = False

    @property
    def caption(self) -> str:
        """Everything it says, as words."""
        return _words(self.speeches)

    def pause_after(self, part: int) -> Pause | None:
        return self.pauses[part] if part < len(self.pauses) else None

    def message(self, part: int) -> tuple[int, int]:
        """The first part, and the part after the last, of the message
        that ``part`` is in: the parts between two breaks."""
        start = part
        while start > 0 and not self._breaks_after(start - 1):
            start -= 1
        end = part
        while end < len(self.speeches) - 1 and not self._breaks_after(end):
            end += 1
        return start, end + 1

    def message_caption(self, part: int) -> str:
        """The words of the message that ``part`` is in."""
        start, end = self.message(part)
        return _words(self.speeches[start:end])

    def _breaks_after(self, part: int) -> bool:
        pause = self.pause_after(part)
        return pause is not None and pause.message


def _words(speeches) -> str:
    return ' '.join(s.caption for s in speeches if s.caption)


def utterance(items, show_caption=True, sound=None, aside=False) -> Utterance:
    """Speeches, with any pauses between them, as one utterance."""
    speeches, pauses = [], []
    for item in items:
        if isinstance(item, Pause):
            if pauses:
                pauses[-1] = item
        else:
            speeches.append(item)
            pauses.append(None)
    return Utterance(
        tuple(speeches), show_caption, sound, tuple(pauses), aside
    )


class Narrator:
    def __init__(
        self,
        script: Script,
        maker: voices.ClipMaker,
        audio,
        voice: str | None,
        rate: int,
        captions: bool = True,
        gaps: dict[str, Speech] | None = None,
        between_sentences: float = BETWEEN_SENTENCES,
        between_messages: float = BETWEEN_MESSAGES,
        rng: random.Random | None = None,
    ):
        self.script = script
        self.maker = maker
        self.audio = audio
        self.voice = voice
        self.rate = rate
        self.captions = captions
        self.gaps = dict(gaps or {})
        self.between_sentences = between_sentences
        self.between_messages = between_messages
        self.rng = rng or random.Random()
        self.current: Utterance | None = None
        self.last: Utterance | None = None
        # What the friend will say next, in order, once the friend has
        # finished what they are saying now.
        self.waiting: list[Utterance] = []
        self.state = IDLE
        self.part = 0
        self._left = 0.0
        self._waited = 0.0
        self._elapsed = 0.0  # since the friend started this utterance
        self._part_started = 0.0
        self._message_started = 0.0
        # Seconds since the friend last finished saying something.
        self._quiet = math.inf
        # Whether the friend is saying the last thing again, after the
        # speaker button, and what is waiting to be said again.
        self._repeating = False
        self._repeat = None
        # The way each line was said last time.
        self._ways: dict[str, int] = {}
        self._clips = OrderedDict()

    # --- What the friend says
    # ------------------------------------------

    @property
    def can_speak(self) -> bool:
        """Whether the friend can be heard."""
        return self.voice is not None and self.audio.speech_on

    @property
    def speaking(self) -> bool:
        """Whether the friend is speaking (the speaker button glows)."""
        saying = self.state in (INTRO, WAITING, PLAYING, RESTING)
        return saying or bool(self.waiting)

    @property
    def busy(self) -> bool:
        """Whether the friend is still saying something, or has more
        to say, or its caption is still showing for reading."""
        return self.state in _SAYING or bool(self.waiting)

    @property
    def holding(self) -> bool:
        """Whether the child waits for the friend to finish before
        answering or choosing (RJC, Stage 4, Prompt 4). Asides, such as
        a choice's number, never hold the child up."""
        current = self.current
        if current is not None and not current.aside:
            if self.state in _SAYING:
                return True
        return any(not item.aside for item in self.waiting)

    @property
    def caption(self) -> str | None:
        """The caption to show now, if any: the message the friend is
        saying. With no sound, captions show even if they are turned
        off, so the child never misses what the friend says."""
        if self.current is None or self.state == IDLE:
            return None
        if not self.current.show_caption:
            return None
        if self.captions or not self.can_speak:
            return self.current.message_caption(self._caption_part())
        return None

    def _caption_part(self) -> int:
        """The part whose message the caption shows. While the friend
        pauses, it is still the part just said."""
        part = self.part
        if self.state == RESTING:
            part -= 1
        return max(0, min(part, len(self.current.speeches) - 1))

    def speech(self, line_id: str, **gaps: Speech) -> Speech:
        """A line from the script, with the player's names filled in.
        A line with several ways of saying it is said one of them at
        random, never the way it was said last time."""
        ways = len(self.script.line(line_id).ways)
        way = 0
        if ways > 1:
            others = [n for n in range(ways) if n != self._ways.get(line_id)]
            way = self.rng.choice(others)
            self._ways[line_id] = way
        return self.script.speech(line_id, way, **(self.gaps | gaps))

    def say_line(
        self,
        line_id: str,
        show_caption: bool = True,
        replace_waiting: bool = False,
        **gaps: Speech,
    ) -> Utterance:
        """Say a line from the script. A screen that already shows the
        words turns the caption off, so they never show twice."""
        return self.say(
            self.speech(line_id, **gaps),
            show_caption=show_caption,
            replace_waiting=replace_waiting,
        )

    def say(
        self,
        *items: Speech | Pause,
        show_caption: bool = True,
        sound: str | None = None,
        replace_waiting: bool = False,
        aside: bool = False,
    ) -> Utterance:
        """Say some speeches, one after another, with a short pause
        between them, or a ``Pause`` given between two. A ``sound``,
        such as "friend_cat", plays first.

        If the friend is already speaking, or has only just finished,
        this waits its turn: the friend is never cut off, and pauses
        between messages. With ``replace_waiting``, it takes the place
        of anything still waiting, which the child has not heard any
        of, so the friend says only the newest thing. An ``aside``
        starts as soon as the friend is quiet. Returns what will be
        said, to follow it.
        """
        said = utterance(items, show_caption, sound, aside)
        too_soon = not aside and self._quiet < self.between_messages
        if self.busy or too_soon:
            if replace_waiting:
                self.waiting.clear()
                self._repeat = None
            self.waiting.append(said)
        else:
            self._begin(said)
        return said

    def is_waiting(self, utterance: Utterance) -> bool:
        """Whether ``utterance`` is waiting its turn, not started."""
        return any(item is utterance for item in self.waiting)

    def introduce(self, friend: Friend) -> None:
        """A friend introduces itself: its own sound, then "Meow... I'm
        a cat!" Used when the child points at a friend to choose one,
        and when a new friend says hello."""
        self.say(
            names.friend_introduction(self.script, friend),
            sound=names.friend_sound(friend),
        )

    def repeat(self) -> None:
        """Say the last thing again, from the start (the speaker
        button). If the friend is speaking, it is said again once they
        have finished. However many times it is pressed meanwhile, it is
        said again only once (RJC, Stage 4, Prompt 4)."""
        last = self.last
        if last is None:
            return
        if self._repeating and self.current is last and self.busy:
            return  # the friend is already saying it again
        if not self.busy:
            self._begin(last, repeat=True)
        elif self._repeat is None:
            self._repeat = last
            self.waiting.append(last)

    def stop(self) -> None:
        """Stop speaking, forget anything waiting, and hide the caption.
        Only pausing does this, because the whole game stops."""
        self.audio.stop_speech()
        self.current = None
        self.waiting.clear()
        self._repeat = None
        self._repeating = False
        self.state = IDLE
        self._quiet = math.inf

    def warm_up(self, speeches) -> None:
        """Make clips ahead of time, in the background."""
        if self.voice is None:
            return
        for speech in speeches:
            self.maker.request(
                self.voice, self.rate, speech.spoken, voices.LATER
            )

    def close(self) -> None:
        self.stop()
        self.maker.stop()

    # --- Keeping time
    # ----------------------------------------------------

    def _begin(self, utterance: Utterance, repeat: bool = False) -> None:
        self.audio.stop_speech()
        self.current = utterance
        if not utterance.aside:
            self.last = utterance
        self._repeating = repeat
        self.part = 0
        self._waited = 0.0
        self._elapsed = 0.0
        self._part_started = 0.0
        self._message_started = 0.0
        if not self.can_speak or not utterance.speeches:
            self._read()
            return
        for speech in utterance.speeches:
            self.maker.request(self.voice, self.rate, speech.spoken)
        sound = self.audio.sound(utterance.sound) if utterance.sound else None
        if sound is not None:
            self.audio.play_speech(sound)
            self._left = sound.get_length()
            self.state = INTRO
        else:
            self.state = WAITING
        self._start_part()

    def _reading_time(self) -> float:
        """Long enough to read the message being said."""
        if not self.current.speeches:
            return READING_SECONDS
        words = self.current.message_caption(self._caption_part())
        return READING_SECONDS + READING_SECONDS_PER_WORD * len(words.split())

    def _read(self) -> None:
        """Show the caption long enough to read, with no sound: each
        message in turn."""
        self._left = self._reading_time()
        self.state = READING

    def _read_next(self) -> bool:
        """With no sound, show the next message, if there is one."""
        if not self.current.speeches:
            return False
        _, end = self.current.message(self._caption_part())
        if end >= len(self.current.speeches):
            return False
        self.part = end
        self._read()
        return True

    def _start_part(self) -> None:
        """Play the clip for the current part, if it is ready."""
        if self.state != WAITING:
            return
        spoken = self.current.speeches[self.part].spoken
        path = self.maker.ready(self.voice, self.rate, spoken)
        if path is None:
            if (
                self.maker.failed(self.voice, self.rate, spoken)
                or self._waited >= LONGEST_WAIT
            ):
                log.warning('The friend could not say "%s".', spoken)
                self._read()
            return
        sound = self._clip(path)
        if sound is not None:
            self.audio.play_speech(sound)
            self._left = sound.get_length()
        else:
            self._left = voices.clip_seconds(path)
        self._part_started = self._elapsed
        if self.current.message(self.part)[0] == self.part:
            self._message_started = self._elapsed
        self.state = PLAYING

    def _clip(self, path):
        if path in self._clips:
            self._clips.move_to_end(path)
            return self._clips[path]
        sound = self.audio.load_clip(path)
        if sound is not None:
            self._clips[path] = sound
            while len(self._clips) > KEPT_CLIPS:
                self._clips.popitem(last=False)
        return sound

    def _rest(self, part: int) -> float:
        """The pause after a part, before the next part starts."""
        pause = self.current.pause_after(part)
        if pause is None:
            return self.between_sentences
        if pause.message:
            return self.between_messages
        played = self._elapsed - self._part_started
        return max(self.between_sentences, pause.beat - played)

    def update(self, dt: float) -> None:
        self._move_on(dt)
        # The friend has finished, and paused: the next thing waiting
        # starts now. An aside starts as soon as the friend is quiet.
        if self.waiting and self.state in (IDLE, LINGERING):
            following = self.waiting[0]
            if following.aside or self._quiet >= self.between_messages:
                self.waiting.pop(0)
                repeat = following is self._repeat
                if repeat:
                    self._repeat = None
                self._begin(following, repeat=repeat)

    def _move_on(self, dt: float) -> None:
        aside = self.current is not None and self.current.aside
        if self.state in (IDLE, LINGERING) or aside:
            self._quiet += dt
        if self.state == IDLE:
            return
        self._elapsed += dt
        if self.state == WAITING:
            self._waited += dt
            self._start_part()
            return
        self._left -= dt
        if self._left > 0:
            return
        if self.state == INTRO:
            self.state = WAITING
            self._start_part()
        elif self.state == RESTING:
            self.state = WAITING
            self._start_part()
        elif self.state == PLAYING:
            rest = self._rest(self.part)
            self.part += 1
            self._waited = 0.0
            if self.part < len(self.current.speeches):
                # The next part starts after a pause. The part number
                # moves on now, as the part before has been said.
                self.state = RESTING
                self._left = rest
            else:
                self._finished()
                self.state = LINGERING
                said_for = self._elapsed - self._message_started
                self._left = max(
                    CAPTION_LINGER, self._reading_time() - said_for
                )
        else:
            if self.state == READING:
                if self._read_next():
                    return
                self._finished()
            self.current = None
            self.state = IDLE

    def _finished(self) -> None:
        """The friend has finished saying something."""
        if not self.current.aside:
            self._quiet = 0.0
