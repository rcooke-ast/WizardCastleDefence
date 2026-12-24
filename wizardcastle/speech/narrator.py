"""The narrator: the friend says a line, with its caption.

Every screen speaks through the one narrator (the audio-cues skill). It
plays the clips on the speech channel, and remembers the last thing
said, for the speaker button. A friend's own sound plays only when the
friend introduces itself, such as when the child is choosing a friend:
"Meow... I'm a cat!" (RJC, Stage 3, Prompt 2). Captions
show the words, unless a player turns them off (Stage 3, Query 2).

The narrator keeps its own time, moved on by ``update``, so tests can
follow it exactly without any sound. If a clip isn't ready, the caption
shows straight away and the words follow when the clip is made. If the
friend can't be heard at all, the caption always shows, for long enough
to read, so sound is never needed to play.
"""

import logging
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

IDLE = 'idle'
INTRO = 'intro'  # a sound before the words, such as a friend's sound
WAITING = 'waiting'  # for a clip to be made
PLAYING = 'playing'
LINGERING = 'lingering'  # the caption, after the friend finishes
READING = 'reading'  # the caption, with no sound


@dataclass(frozen=True)
class Utterance:
    """What the friend says at one time: one or more speeches, perhaps
    after a sound."""

    speeches: tuple[Speech, ...]
    show_caption: bool = True
    sound: str | None = None

    @property
    def caption(self) -> str:
        return ' '.join(s.caption for s in self.speeches if s.caption)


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
    ):
        self.script = script
        self.maker = maker
        self.audio = audio
        self.voice = voice
        self.rate = rate
        self.captions = captions
        self.gaps = dict(gaps or {})
        self.current: Utterance | None = None
        self.last: Utterance | None = None
        self.state = IDLE
        self.part = 0
        self._left = 0.0
        self._waited = 0.0
        self._elapsed = 0.0  # since the friend started this utterance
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
        return self.state in (INTRO, WAITING, PLAYING)

    @property
    def busy(self) -> bool:
        """Whether the friend is still saying something, or its
        caption is still showing for reading."""
        return self.state in (INTRO, WAITING, PLAYING, READING)

    @property
    def caption(self) -> str | None:
        """The caption to show now, if any. With no sound, captions
        show even if they are turned off, so the child never misses
        what the friend says."""
        if self.current is None or self.state == IDLE:
            return None
        if not self.current.show_caption:
            return None
        if self.captions or not self.can_speak:
            return self.current.caption
        return None

    def speech(self, line_id: str, **gaps: Speech) -> Speech:
        """A line from the script, with the player's names filled in."""
        return self.script.speech(line_id, **(self.gaps | gaps))

    def say_line(
        self, line_id: str, show_caption: bool = True, **gaps: Speech
    ) -> None:
        """Say a line from the script. A screen that already shows the
        words turns the caption off, so they never show twice."""
        self.say(self.speech(line_id, **gaps), show_caption=show_caption)

    def say(
        self,
        *speeches: Speech,
        show_caption: bool = True,
        sound: str | None = None,
    ) -> None:
        """Say some speeches, one after another, stopping anything the
        friend was saying. A ``sound``, such as "friend_cat", plays
        first."""
        self._begin(Utterance(tuple(speeches), show_caption, sound))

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
        button)."""
        if self.last is not None:
            self._begin(self.last)

    def stop(self) -> None:
        """Stop speaking, and hide the caption."""
        self.audio.stop_speech()
        self.current = None
        self.state = IDLE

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

    def _begin(self, utterance: Utterance) -> None:
        self.audio.stop_speech()
        self.current = self.last = utterance
        self.part = 0
        self._waited = 0.0
        self._elapsed = 0.0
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
        words = len(self.current.caption.split())
        return READING_SECONDS + READING_SECONDS_PER_WORD * words

    def _read(self) -> None:
        """Show the caption long enough to read, with no sound."""
        self._left = self._reading_time()
        self.state = READING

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

    def update(self, dt: float) -> None:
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
        elif self.state == PLAYING:
            self.part += 1
            self._waited = 0.0
            if self.part < len(self.current.speeches):
                self.state = WAITING
                self._start_part()
            else:
                self.state = LINGERING
                self._left = max(
                    CAPTION_LINGER, self._reading_time() - self._elapsed
                )
        else:
            self.current = None
            self.state = IDLE
