"""Soft temporary sounds, made in code, until the final ones (Stage 11).

Each one is short and gentle, starts softly (no click), and stays well
below full volume, so nothing is ever startling (the audio-cues skill).
"""

import numpy as np

# Each sound is a list of notes: (start in seconds, frequency in hertz,
# length in seconds, loudness from 0 to 1).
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
}


def make_wave(name: str, sample_rate: int) -> np.ndarray:
    """The sound ``name`` as numbers from -1 to 1."""
    notes = NOTES[name]
    length = max(start + duration for start, _, duration, _ in notes) + 0.05
    wave = np.zeros(int(length * sample_rate), dtype=np.float64)
    for start, frequency, duration, loudness in notes:
        count = int(duration * sample_rate)
        time = np.arange(count) / sample_rate
        # A bell-like tone: the note, with a quieter note an octave up.
        tone = np.sin(2 * np.pi * frequency * time) + 0.25 * np.sin(
            4 * np.pi * frequency * time
        )
        # Rise over 5 milliseconds, so there is no click, then fade away
        # gently.
        rise = np.minimum(1.0, time / 0.005)
        fade = np.exp(-time * 5.0 / duration)
        first = int(start * sample_rate)
        wave[first : first + count] += loudness * tone * rise * fade
    return np.clip(wave, -1.0, 1.0)


def to_samples(wave: np.ndarray, channels: int) -> np.ndarray:
    """A wave as 16-bit samples for pygame, a column per channel."""
    samples = (wave * 32767).astype(np.int16)
    if channels == 1:
        return samples
    return np.repeat(samples[:, np.newaxis], channels, axis=1)
