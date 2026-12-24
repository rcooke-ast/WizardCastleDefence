"""The friend's voice: which voices this Mac has, and making clips.

Clips are made with the Mac's own ``say`` command, which works offline
(the narration-pipeline skill). Each clip is kept in
``assets/audio/voice/`` under a fingerprint of its voice, speed, and
words, so a clip is made once and then played at once, and a changed
line or another voice gets a new clip by itself.

Clips are made in the background, so the game never stops to wait,
and a clip that is needed now goes ahead of the rest.
"""

import hashlib
import itertools
import logging
import os
import queue
import re
import subprocess
import threading
import wave
from collections.abc import Callable
from pathlib import Path

import numpy as np

from wizardcastle import paths

log = logging.getLogger(__name__)

SAMPLE_RATE = 22050
# Change this when the way clips are made changes, so every clip is
# made again.
CLIP_VERSION = 1
# Each clip is evened out to this loudness (root mean square, from 0 to
# 1), and its loudest moment is kept under PEAK, so no clip is louder
# than the rest.
LOUDNESS = 0.1
PEAK = 0.9
# The silence kept at the start and end of a clip, in seconds, so the
# friend answers promptly.
LEAD_IN = 0.03
TAIL = 0.12
QUIET = 0.01  # quieter than this counts as silence
SAY_TIMEOUT = 30  # seconds

NOW = 0  # how urgent a clip is: needed now, or for later
LATER = 1
WORKERS = 2  # background threads making clips

# Setting this environment variable makes the game pretend to have
# these voices, and make silent clips straight away instead of using
# the Mac's voice: for tests and the screen-check tool.
PRETEND_VARIABLE = 'WIZARDCASTLE_PRETEND_VOICE'
PRETEND_VOICES = ('Joelle (Enhanced)', 'Daniel')

_VOICE_LINE = re.compile(r'^(.+?)\s+([a-z]{2,3}_[A-Za-z0-9]+)\s+#')

MakeClip = Callable[[str, str, int, Path], None]


# --- Which voices this Mac has ----------------------------------------


def pretending() -> bool:
    return bool(os.environ.get(PRETEND_VARIABLE))


_installed = None


def installed_voices() -> tuple[str, ...]:
    """The names of the voices on this Mac, or none if there is no
    ``say`` command (for example, on another kind of computer). They
    are looked up once, when they are first needed."""
    global _installed
    if pretending():
        return PRETEND_VOICES
    if _installed is None:
        _installed = _find_voices()
    return _installed


def _find_voices() -> tuple[str, ...]:
    try:
        result = subprocess.run(
            ['say', '-v', '?'],
            capture_output=True,
            text=True,
            timeout=SAY_TIMEOUT,
            check=True,
        )
    except (OSError, subprocess.SubprocessError) as error:
        log.warning('No voices could be found: %s', error)
        return ()
    return parse_voices(result.stdout)


def parse_voices(listing: str, language: str = '') -> tuple[str, ...]:
    """The voice names in the listing ``say -v ?`` prints, perhaps only
    those for a language, such as "en" for English."""
    names = []
    for line in listing.splitlines():
        match = _VOICE_LINE.match(line)
        if match and match.group(2).startswith(language):
            names.append(match.group(1).strip())
    return tuple(names)


def choose_voice(
    wanted: str, default: str, fall_back: str, installed
) -> str | None:
    """The voice to speak with: the one wanted, then the default, then
    the fall-back, whichever is first on this Mac. None means no voice
    works, and the game shows captions only."""
    for voice in (wanted or default, default, fall_back):
        if voice in installed:
            if voice != (wanted or default):
                log.warning(
                    'The voice "%s" is not on this Mac, so "%s" speaks '
                    'instead.',
                    wanted or default,
                    voice,
                )
            return voice
    log.warning('None of the voices is on this Mac, so captions only.')
    return None


# --- Making one clip --------------------------------------------------


def say_clip(words: str, voice: str, rate: int, path: Path) -> None:
    """Make a clip with the Mac's voice. The words go in through the
    command's input, never on its command line, and lose any square
    brackets, so any name a child types is only ever spoken."""
    subprocess.run(
        [
            'say',
            '-v',
            voice,
            '-r',
            str(rate),
            '--file-format=WAVE',
            f'--data-format=LEI16@{SAMPLE_RATE}',
            '-o',
            str(path),
            '-f',
            '-',
        ],
        input=clean_words(words),
        text=True,
        capture_output=True,
        timeout=SAY_TIMEOUT,
        check=True,
    )


def silent_clip(words: str, voice: str, rate: int, path: Path) -> None:
    """A stand-in for ``say_clip`` in tests and the screen-check tool:
    silence, as long as the words would take to say."""
    seconds = max(0.2, len(words.split()) * 60 / rate)
    write_wave(path, np.zeros(int(seconds * SAMPLE_RATE), dtype=np.int16))


def clean_words(words: str) -> str:
    """The words, safe to speak: no square brackets, which the Mac's
    voice would read as instructions, and no line breaks."""
    words = words.replace('[', ' ').replace(']', ' ')
    return ' '.join(words.split())


def even_out(path: Path) -> None:
    """Trim the silence at each end of a clip, and even out its
    loudness."""
    samples = read_wave(path).astype(np.float64) / 32768
    loud = np.flatnonzero(np.abs(samples) > QUIET)
    if loud.size == 0:
        return
    first = max(0, loud[0] - int(LEAD_IN * SAMPLE_RATE))
    last = min(samples.size, loud[-1] + int(TAIL * SAMPLE_RATE))
    samples = samples[first:last]
    level = np.sqrt(np.mean(samples[np.abs(samples) > QUIET] ** 2))
    gain = min(LOUDNESS / level, PEAK / np.max(np.abs(samples)))
    write_wave(path, np.round(samples * gain * 32767).astype(np.int16))


def read_wave(path: Path) -> np.ndarray:
    with wave.open(str(path), 'rb') as clip:
        frames = clip.readframes(clip.getnframes())
    return np.frombuffer(frames, dtype='<i2')


def write_wave(path: Path, samples: np.ndarray) -> None:
    with wave.open(str(path), 'wb') as clip:
        clip.setnchannels(1)
        clip.setsampwidth(2)
        clip.setframerate(SAMPLE_RATE)
        clip.writeframes(samples.astype('<i2').tobytes())


def clip_seconds(path: Path) -> float:
    """How long a clip lasts."""
    with wave.open(str(path), 'rb') as clip:
        return clip.getnframes() / clip.getframerate()


def fingerprint(voice: str, rate: int, words: str) -> str:
    text = f'{CLIP_VERSION}\n{voice}\n{rate}\n{words}'
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:20]


# --- The clip maker
# -----------------------------------------------------


class ClipMaker:
    """Makes clips when they are asked for, and keeps them.

    With ``workers`` at 0, a clip needed now is made straight away, and
    a clip for later waits until it is needed, which keeps tests simple.
    Otherwise, background threads make the clips, the most urgent
    first.
    """

    def __init__(
        self,
        folder: Path | None = None,
        make: MakeClip | None = None,
        workers: int | None = None,
    ):
        self.folder = Path(folder) if folder else paths.voice_dir()
        if make is None:
            make = silent_clip if pretending() else say_clip
        if workers is None:
            workers = 0 if pretending() else WORKERS
        self.make = make
        self.workers = workers
        self._queue = queue.PriorityQueue()
        self._order = itertools.count()
        self._lock = threading.Lock()
        self._waiting = set()
        self._failed = set()
        self._threads = []
        self.made = 0

    def path(self, voice: str, rate: int, words: str) -> Path:
        return self.folder / f'{fingerprint(voice, rate, words)}.wav'

    def ready(self, voice: str, rate: int, words: str) -> Path | None:
        """The clip, if it has been made."""
        path = self.path(voice, rate, words)
        return path if path.exists() else None

    def failed(self, voice: str, rate: int, words: str) -> bool:
        """Whether the voice could not make this clip."""
        return self.path(voice, rate, words) in self._failed

    def request(
        self, voice: str, rate: int, words: str, urgency: int = NOW
    ) -> Path | None:
        """Ask for a clip. Returns it if it is ready; otherwise it is
        made, straight away or in the background."""
        path = self.ready(voice, rate, words)
        if path is not None or self.failed(voice, rate, words):
            return path
        if self.workers == 0:
            # With no background threads, a clip for later is made when
            # it is needed.
            if urgency == LATER:
                return None
            return self.make_now(voice, rate, words)
        with self._lock:
            key = (self.path(voice, rate, words), urgency)
            if key in self._waiting:
                return None
            self._waiting.add(key)
        self._queue.put((urgency, next(self._order), voice, rate, words))
        self._start()
        return None

    def make_now(self, voice: str, rate: int, words: str) -> Path | None:
        """Make a clip now, and wait for it."""
        path = self.path(voice, rate, words)
        if path.exists():
            return path
        self.folder.mkdir(parents=True, exist_ok=True)
        # Each clip is made under a name of its own first, so a clip
        # that is half made is never played.
        part = path.with_name(f'{path.stem}.{threading.get_ident()}.part')
        try:
            self.make(words, voice, rate, part)
            even_out(part)
            os.replace(part, path)
        except (OSError, subprocess.SubprocessError, wave.Error) as error:
            log.warning('The words "%s" could not be spoken: %s', words, error)
            self._failed.add(path)
            part.unlink(missing_ok=True)
            return None
        self.made += 1
        return path

    def tidy(self, keep) -> int:
        """Delete every clip not in ``keep``, such as clips for lines
        that have changed since. Any clip deleted is simply made again
        if it is ever needed. Returns how many were deleted."""
        keep = {Path(path) for path in keep}
        removed = 0
        for path in self.folder.glob('*.wav'):
            if path not in keep:
                path.unlink()
                removed += 1
        for path in self.folder.glob('*.part'):
            path.unlink()  # left over if the game stopped part way
        return removed

    def waiting(self) -> int:
        """How many clips are still to be made."""
        return self._queue.qsize()

    def _start(self) -> None:
        with self._lock:
            while len(self._threads) < self.workers:
                thread = threading.Thread(
                    target=self._work, name='voice', daemon=True
                )
                thread.start()
                self._threads.append(thread)

    def _work(self) -> None:
        while True:
            urgency, _, voice, rate, words = self._queue.get()
            if voice is None:
                return
            with self._lock:
                self._waiting.discard((self.path(voice, rate, words), urgency))
            self.make_now(voice, rate, words)

    def stop(self) -> None:
        """Stop the background threads once they finish their clip."""
        with self._lock:
            threads, self._threads = self._threads, []
        while True:
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break
        with self._lock:
            self._waiting.clear()
        for _ in threads:
            self._queue.put((-1, next(self._order), None, 0, ''))
