"""Tests for settings and player profiles (Stage 1, Task 7)."""

import json

from wizardcastle import paths
from wizardcastle.saves import Profile, SaveStore, write_json
from wizardcastle.settings import Settings


def test_saves_go_in_the_hidden_folder_by_default(monkeypatch, tmp_path):
    monkeypatch.delenv(paths.SAVE_DIR_VARIABLE)
    monkeypatch.setattr(paths.Path, 'home', lambda: tmp_path)
    assert paths.save_dir() == tmp_path / '.WizardCastleDefence'


def test_the_defaults_are_the_kindest():
    settings = Settings()
    assert settings.font == 'andika'
    assert settings.school_check_practice is False
    assert settings.reduce_motion is False
    assert settings.battle_speed == 'normal'


def test_every_setting_survives_saving_and_loading(save_dir):
    store = SaveStore()
    profile = store.new_profile()
    profile.settings = Settings(
        font='opendyslexic',
        text_size='extra_large',
        speech_volume=55,
        effects_volume=0,
        music_volume=10,
        reduce_motion=True,
        battle_speed='slow',
        school_check_practice=True,
    )
    store.save_profile(profile)
    loaded = SaveStore().load_profile(profile.id)
    assert loaded.settings == profile.settings
    assert loaded.created == profile.created


def test_saved_files_are_readable_and_versioned(save_dir):
    store = SaveStore()
    profile = store.new_profile()
    data = json.loads(
        (save_dir / 'profiles' / f'{profile.id}.json').read_text()
    )
    assert data['version'] == 3
    assert data['settings']['font'] == 'andika'
    assert data['play'] == {}


def test_saving_leaves_no_half_written_file(save_dir):
    path = save_dir / 'example.json'
    write_json(path, {'a': 1})
    write_json(path, {'a': 2})
    assert json.loads(path.read_text()) == {'a': 2}
    assert [p.name for p in save_dir.iterdir()] == ['example.json']


def test_a_missing_profile_gets_the_defaults(save_dir):
    profile = SaveStore().load_profile('abc12345')
    assert profile.settings == Settings()


def test_an_empty_or_damaged_profile_is_kept_and_replaced(save_dir):
    store = SaveStore()
    for damage in ('', '{not json', '[1, 2, 3]', '\xff\xfe'):
        profile = store.new_profile()
        path = save_dir / 'profiles' / f'{profile.id}.json'
        path.write_bytes(damage.encode('latin-1'))
        loaded = store.load_profile(profile.id)
        assert loaded.settings == Settings()
        copies = list(path.parent.glob(f'{profile.id}.damaged-*.json'))
        assert len(copies) == 1
        assert copies[0].read_bytes() == damage.encode('latin-1')
    # The damaged copies are not mistaken for players.
    assert all('damaged' not in name for name in store.profile_ids())


def test_values_that_are_not_allowed_fall_back_to_the_defaults():
    settings = Settings.from_dict(
        {
            'font': 'comic sans',
            'text_size': 'huge',
            'speech_volume': 300,
            'effects_volume': True,
            'reduce_motion': 'yes',
            'battle_speed': 'slow',
            'unknown': 1,
        }
    )
    assert settings.font == 'andika'
    assert settings.text_size == 'medium'
    assert settings.speech_volume == 100
    assert settings.effects_volume == 70
    assert settings.reduce_motion is False
    assert settings.battle_speed == 'slow'  # this one was allowed
    assert Settings.from_dict(None) == Settings()


def test_the_last_player_is_remembered(save_dir):
    store = SaveStore()
    first = store.new_profile()
    second = store.new_profile()
    store.save_last_profile(second.id)
    assert SaveStore().current_profile().id == second.id
    store.save_last_profile(first.id)
    assert SaveStore().current_profile().id == first.id


def test_a_damaged_game_file_does_not_stop_the_game(save_dir):
    store = SaveStore()
    profile = store.new_profile()
    store.game_file.write_text('{oops')
    assert store.current_profile().id == profile.id
    assert list(save_dir.glob('game.damaged-*.json'))


def test_a_first_player_is_made_when_there_is_none(save_dir):
    profile = SaveStore().current_profile()
    assert isinstance(profile, Profile)
    assert SaveStore().profile_ids() == [profile.id]
