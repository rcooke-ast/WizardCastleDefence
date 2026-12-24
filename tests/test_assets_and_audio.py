"""Tests for pictures and sounds by name (Stage 1, Task 8)."""

import logging

import numpy as np
import pygame
import pytest

from wizardcastle import config, paths, sounds
from wizardcastle.assets import Assets, MissingPicture
from wizardcastle.audio import Audio
from wizardcastle.settings import Settings


def test_every_picture_in_the_images_folder_loads(pygame_ready):
    assets = Assets(strict=True)
    names = assets.names()
    assert len(names) >= 114  # the 114 pictures RJC made (Prompt 6)
    for name in names:
        image = assets.image(name, width=48)
        assert image.get_width() == 48, name


def test_svg_drawings_keep_their_shape(pygame_ready):
    assets = Assets(strict=True)
    assert assets.natural_size('scene/field') == (1920, 1080)
    field = assets.image('scene/field', width=960)
    assert field.get_size() == (960, 540)


def test_pictures_are_made_once_for_each_size(pygame_ready):
    assets = Assets()
    assert assets.image('scene/castle', width=200) is assets.image(
        'scene/castle', width=200
    )


def test_pictures_named_in_the_characters_file(pygame_ready):
    characters = config.load_characters()
    assets = Assets()
    for baddie in characters.baddies:
        for file_name in (baddie.picture, baddie.turns_into_picture):
            assert assets.has(Assets.character_picture('baddie', file_name)), (
                file_name
            )
    for friend in characters.friends:
        assert assets.has(
            Assets.character_picture('friend', friend.picture)
        ), friend.kind
    # The twelve wizards have temporary pictures until RJC chooses their
    # parts (Stage 8).
    for wizard in characters.wizards:
        name = Assets.character_picture('wizard', wizard.picture)
        image = assets.image(name, width=100)
        assert image.get_size() == (100, 100)


def test_a_missing_picture_gets_a_temporary_one_and_is_logged_once(
    pygame_ready, caplog
):
    assets = Assets()
    with caplog.at_level(logging.WARNING):
        first = assets.image('baddies/baddie_99', width=120)
        assets.image('baddies/baddie_99', width=60)
    assert first.get_size() == (120, 120)
    assert sum('baddie_99' in message for message in caplog.messages) == 1


def test_a_missing_picture_is_an_error_when_asked_to_be_strict(pygame_ready):
    with pytest.raises(MissingPicture):
        Assets(strict=True).image('icons/icon_nothing', width=50)


def test_a_damaged_drawing_falls_back(pygame_ready, tmp_path):
    folder = tmp_path / 'images' / 'scene'
    folder.mkdir(parents=True)
    (folder / 'broken.svg').write_text('<svg this is not right')
    assets = Assets(images_dir=tmp_path / 'images')
    assert assets.image('scene/broken', width=80, height=40).get_size() == (
        80,
        40,
    )


def test_volumes_come_from_the_settings(pygame_ready):
    audio = Audio(
        Settings(speech_volume=80, effects_volume=30, music_volume=0)
    )
    assert audio.enabled
    assert audio.speech_channel.get_volume() == pytest.approx(0.8, abs=0.01)
    assert all(
        c.get_volume() == pytest.approx(0.3, abs=0.01)
        for c in audio.effect_channels
    )
    assert pygame.mixer.music.get_volume() == pytest.approx(0.0, abs=0.01)
    audio.set_volumes(
        Settings(speech_volume=100, effects_volume=70, music_volume=40)
    )
    assert audio.volume('effects') == pytest.approx(0.7)


@pytest.mark.parametrize('name', sorted(sounds.NOTES))
def test_temporary_sounds_are_short_soft_and_start_gently(name):
    wave = sounds.make_wave(name, 44100)
    assert len(wave) / 44100 < 1.5  # short
    assert np.max(np.abs(wave)) < 0.5  # well below full volume
    assert abs(wave[0]) < 0.01  # no click at the start
    assert (
        np.max(np.abs(wave[:22])) < 0.1
    )  # it rises over the first milliseconds


def test_temporary_sounds_play(pygame_ready):
    audio = Audio(Settings())
    for name in sounds.NOTES:
        assert audio.sound(name) is not None
        audio.play_effect(name)
    assert audio.sound('no such sound') is None
    audio.play_effect('no such sound')  # nothing happens, and nothing breaks


def test_a_sound_file_is_used_when_there_is_one(pygame_ready, tmp_path):
    audio = Audio(Settings(), sounds_dir=tmp_path)
    frequency, _, channels = pygame.mixer.get_init()
    samples = sounds.to_samples(sounds.make_wave('tap', frequency), channels)
    pygame.mixer.Sound(pygame.sndarray.make_sound(samples))
    import wave

    with wave.open(str(tmp_path / 'tap.wav'), 'wb') as file:
        file.setnchannels(channels)
        file.setsampwidth(2)
        file.setframerate(frequency)
        file.writeframes(samples.tobytes())
    assert audio.sound('tap').get_length() == pytest.approx(
        len(samples) / frequency, abs=0.01
    )


def test_no_sound_device_means_silence_not_a_crash(monkeypatch):
    def no_device(*args, **kwargs):
        raise pygame.error('no audio device')

    monkeypatch.setattr(pygame.mixer, 'get_init', lambda: None)
    monkeypatch.setattr(pygame.mixer, 'init', no_device)
    audio = Audio(Settings())
    assert not audio.enabled
    audio.play_effect('tap')
    audio.set_volumes(Settings(effects_volume=10))
    audio.stop()


def test_the_audio_folder_is_where_sounds_are_looked_for():
    assert Audio.__init__.__defaults__[0] == paths.AUDIO_DIR / 'sfx'
