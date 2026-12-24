"""Soft temporary sounds, made in code, until the final ones (Stage 11).

Each one is short and gentle, starts softly (no click), and stays well
below full volume, so nothing is ever startling (the audio-cues skill).
"""

import numpy as np

# Each sound is a list of notes: (start in seconds, frequency in hertz,
# length in seconds, loudness from 0 to 1), and optionally a style:
# "bell" (the usual), "purr" (a low, wobbling hum), or "breath" (a
# soft rush of air, where the frequency sets how high it sounds).
NOTES = {
    'tap': [(0.0, 660, 0.07, 0.22)],  # a soft button tap
    'chime': [
        (0.0, 1047, 0.45, 0.20),
        (0.09, 1319, 0.5, 0.18),
    ],  # a warm "well done"
    'celebrate': [
        (0.0, 523, 0.35, 0.18),
        (0.15, 659, 0.35, 0.18),
        (0.30, 784, 0.6, 0.20),
    ],  # three soft rising notes
    # Each friend's own little sound, played as the friend starts to
    # speak (gameplay.md, "The animal friends").
    'friend_cat': [(0.0, 95, 0.55, 0.19, 'purr')],
    'friend_bat': [(0.0, 1760, 0.07, 0.17), (0.08, 2093, 0.08, 0.16)],
    'friend_baby_dragon': [(0.0, 700, 0.35, 0.30, 'breath')],
    'friend_owl': [(0.0, 392, 0.3, 0.18), (0.32, 330, 0.4, 0.16)],
    'friend_dog': [(0.0, 262, 0.12, 0.20), (0.06, 196, 0.16, 0.18)],
    'friend_rabbit': [
        (0.0, 2500, 0.07, 0.28, 'breath'),
        (0.13, 2500, 0.07, 0.28, 'breath'),
    ],
    'friend_unicorn': [
        (0.0, 1568, 0.3, 0.10),
        (0.07, 1976, 0.3, 0.09),
        (0.14, 2349, 0.4, 0.08),
    ],
    'friend_panda': [(0.0, 150, 0.08, 0.24), (0.16, 140, 0.08, 0.22)],
    'friend_penguin': [(0.0, 466, 0.12, 0.16), (0.1, 440, 0.16, 0.14)],
    'friend_elephant': [(0.0, 349, 0.18, 0.14), (0.14, 440, 0.3, 0.14)],
}


def make_wave(name: str, sample_rate: int) -> np.ndarray:
    """The sound ``name`` as numbers from -1 to 1."""
    notes = NOTES[name]
    length = max(note[0] + note[2] for note in notes) + 0.05
    wave = np.zeros(int(length * sample_rate), dtype=np.float64)
    for start, frequency, duration, loudness, *style in notes:
        count = int(duration * sample_rate)
        time = np.arange(count) / sample_rate
        tone = _tone(style[0] if style else 'bell', frequency, time)
        # Rise over 5 milliseconds, so there is no click, then fade away
        # gently.
        rise = np.minimum(1.0, time / 0.005)
        fade = np.exp(-time * 5.0 / duration)
        first = int(start * sample_rate)
        wave[first : first + count] += loudness * tone * rise * fade
    return np.clip(wave, -1.0, 1.0)


def _tone(style: str, frequency: float, time: np.ndarray) -> np.ndarray:
    if style == 'purr':
        # A low hum that wobbles about 25 times a second.
        wobble = 0.55 + 0.45 * np.sin(2 * np.pi * 25 * time)
        hum = np.sin(2 * np.pi * frequency * time) + 0.5 * np.sin(
            4 * np.pi * frequency * time
        )
        return wobble * hum
    if style == 'breath':
        # Soft noise, smoothed so it sounds like air, not a hiss. The
        # same noise every time, so the sound never changes.
        noise = np.random.default_rng(7).uniform(-1, 1, time.size)
        width = max(1, int(len(time) / (time[-1] + 1e-9) / frequency))
        smooth = np.convolve(noise, np.ones(width) / width, mode='same')
        return smooth / (np.max(np.abs(smooth)) + 1e-9)
    # A bell-like tone: the note, with a quieter note an octave up.
    return np.sin(2 * np.pi * frequency * time) + 0.25 * np.sin(
        4 * np.pi * frequency * time
    )


def to_samples(wave: np.ndarray, channels: int) -> np.ndarray:
    """A wave as 16-bit samples for pygame, a column per channel."""
    samples = (wave * 32767).astype(np.int16)
    if channels == 1:
        return samples
    return np.repeat(samples[:, np.newaxis], channels, axis=1)
