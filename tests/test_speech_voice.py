"""Tests for the voice setting and making clips (Stage 3)."""

import subprocess
import threading
import time

import numpy as np
import pytest

from wizardcastle import config
from wizardcastle.settings import Settings
from wizardcastle.speech import voice as voices
from tests.test_config import write_tuning

LISTING = """\
Daniel              en_GB    # Hello! My name is Daniel.
Eddy (English (UK)) en_GB    # Hello! My name is Eddy.
Joelle (Enhanced)   en_US    # Hello! My name is Joelle.
"""


def test_the_voices_on_this_mac_are_read_from_the_listing():
    assert voices.parse_voices(LISTING) == (
        'Daniel',
        'Eddy (English (UK))',
        'Joelle (Enhanced)',
    )
    assert voices.parse_voices(LISTING, 'en_US') == ('Joelle (Enhanced)',)


def test_the_tuning_file_names_joelle_and_falls_back_to_daniel():
    tuning = config.load_tuning()
    assert tuning.voice_default == 'Joelle (Enhanced)'
    assert tuning.voice_fall_back == 'Daniel'
    assert 'Daniel' in tuning.voice_choices
    assert tuning.voice_words_per_minute == 160


def test_a_voice_that_is_not_on_this_mac_falls_back():
    installed = ('Daniel', 'Joelle (Enhanced)')
    choose = voices.choose_voice
    # A player's own choice comes first, then the default, then Daniel.
    assert choose('Daniel', 'Joelle (Enhanced)', 'Daniel', installed) == (
        'Daniel'
    )
    assert choose('', 'Joelle (Enhanced)', 'Daniel', installed) == (
        'Joelle (Enhanced)'
    )
    assert choose('Gone', 'Joelle (Enhanced)', 'Daniel', installed) == (
        'Joelle (Enhanced)'
    )
    assert choose('', 'Joelle (Enhanced)', 'Daniel', ('Daniel',)) == 'Daniel'
    # With no voice at all, the game shows captions only.
    assert choose('', 'Joelle (Enhanced)', 'Daniel', ()) is None


@pytest.mark.parametrize(
    'line, message',
    [
        ('default = ""', r'\[voice\] default: .*the name of a voice'),
        ('default = "Fred"', 'must also be one of the choices'),
        ('choices = []', r'\[voice\] choices: .*a list of voice names'),
        ('words_per_minute = 20', 'from 80 to 300'),
    ],
)
def test_wrong_voice_values_are_explained(tmp_path, line, message):
    key = line.split(' = ')[0]
    path = write_tuning(tmp_path, (rf'^{key} = .*$', line))
    with pytest.raises(config.ConfigError, match=message):
        config.load_tuning(path)


def test_each_player_keeps_their_own_voice_and_caption_setting():
    settings = Settings.from_dict({'voice': 'Daniel', 'captions': False})
    assert settings.voice == 'Daniel'
    assert settings.captions is False
    assert Settings().voice == ''  # the default from the tuning file
    assert Settings().captions is True  # captions on by default (Query 2)
    assert Settings.from_dict({'voice': 3}).voice == ''


# --- Making clips -----------------------------------------------------


def counting_stand_in(made):
    def make(words, voice, rate, path):
        made.append((words, voice))
        voices.silent_clip(words, voice, rate, path)

    return make


def test_a_clip_is_made_once_and_then_kept(tmp_path):
    made = []
    maker = voices.ClipMaker(tmp_path, counting_stand_in(made), workers=0)
    first = maker.request('Daniel', 160, 'Six times seven.')
    again = maker.request('Daniel', 160, 'Six times seven.')
    assert first == again and first.exists()
    assert made == [('Six times seven.', 'Daniel')]
    # A maker that starts later, such as the next time the game starts,
    # finds the clip already made.
    later = voices.ClipMaker(tmp_path, counting_stand_in(made), workers=0)
    assert later.ready('Daniel', 160, 'Six times seven.') == first


def test_changed_words_or_another_voice_make_a_new_clip(tmp_path):
    made = []
    maker = voices.ClipMaker(tmp_path, counting_stand_in(made), workers=0)
    first = maker.request('Daniel', 160, 'Hello!')
    changed = maker.request('Daniel', 160, 'Hello there!')
    other_voice = maker.request('Joelle (Enhanced)', 160, 'Hello!')
    faster = maker.request('Daniel', 180, 'Hello!')
    assert len({first, changed, other_voice, faster}) == 4
    assert len(made) == 4


def test_a_clip_needed_now_jumps_the_queue(tmp_path):
    made = []
    gate = threading.Event()

    def slow(words, voice, rate, path):
        gate.wait(5)
        made.append(words)
        voices.silent_clip(words, voice, rate, path)

    maker = voices.ClipMaker(tmp_path, slow, workers=1)
    maker.request('Daniel', 160, 'first', voices.LATER)
    time.sleep(0.05)  # the worker has started on "first"
    for number in range(5):
        maker.request('Daniel', 160, f'later {number}', voices.LATER)
    assert maker.request('Daniel', 160, 'now') is None
    gate.set()
    deadline = time.time() + 5
    while maker.waiting() and time.time() < deadline:
        time.sleep(0.01)
    time.sleep(0.1)
    maker.stop()
    assert made[0] == 'first'
    assert made[1] == 'now'  # ahead of every clip for later


def test_with_no_workers_a_clip_for_later_waits_until_needed(tmp_path):
    made = []
    maker = voices.ClipMaker(tmp_path, counting_stand_in(made), workers=0)
    assert maker.request('Daniel', 160, 'Later.', voices.LATER) is None
    assert made == []


def test_a_clip_the_voice_cannot_make_is_reported_not_retried(tmp_path):
    calls = []

    def broken(words, voice, rate, path):
        calls.append(words)
        raise subprocess.CalledProcessError(1, 'say')

    maker = voices.ClipMaker(tmp_path, broken, workers=0)
    assert maker.request('Daniel', 160, 'Hello.') is None
    assert maker.failed('Daniel', 160, 'Hello.')
    assert maker.request('Daniel', 160, 'Hello.') is None
    assert calls == ['Hello.']
    assert list(tmp_path.iterdir()) == []  # nothing half made is left


def test_clips_are_trimmed_and_evened_out(tmp_path):
    rate = voices.SAMPLE_RATE
    loud = 0.6 * np.sin(np.linspace(0, 400 * np.pi, rate))
    quiet = 0.05 * np.sin(np.linspace(0, 400 * np.pi, rate))
    silence = np.zeros(rate)  # a second of silence at each end
    levels = []
    for number, sound in enumerate((loud, quiet)):
        path = tmp_path / f'clip{number}.wav'
        samples = np.concatenate([silence, sound, silence])
        voices.write_wave(path, np.round(samples * 32767))
        voices.even_out(path)
        assert voices.clip_seconds(path) < 1.3  # the silence is trimmed
        evened = voices.read_wave(path) / 32768
        levels.append(np.sqrt(np.mean(evened[np.abs(evened) > 0.01] ** 2)))
    assert levels[0] == pytest.approx(levels[1], rel=0.1)


def test_the_words_go_in_through_the_input_never_the_command(monkeypatch):
    seen = {}

    def run(command, **options):
        seen['command'] = command
        seen['input'] = options.get('input')

    monkeypatch.setattr(voices.subprocess, 'run', run)
    voices.say_clip('-v Fred [[rate 500]]', 'Daniel', 160, 'clip.wav')
    assert '-v Fred [[rate 500]]' not in seen['command']
    assert seen['command'][-2:] == ['-f', '-']
    # Square brackets, which the voice reads as instructions, are taken
    # out before anything is spoken.
    assert seen['input'] == '-v Fred rate 500'


def test_tidying_deletes_only_the_clips_not_needed(tmp_path):
    maker = voices.ClipMaker(tmp_path, voices.silent_clip, workers=0)
    kept = maker.request('Daniel', 160, 'Still in the script.')
    old = maker.request('Daniel', 160, 'Changed since.')
    (tmp_path / 'half.part').write_bytes(b'')
    assert maker.tidy({kept}) == 1
    assert kept.exists() and not old.exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == [kept.name]
