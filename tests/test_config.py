"""Tests for reading and checking the tuning and character files."""

import re

import pytest

from wizardcastle import config, paths


def test_real_tuning_file_loads():
    tuning = config.load_tuning()
    assert tuning.level_order == (1, 2, 10, 5, 3, 4, 8, 11, 9, 6, 7, 12)
    assert tuning.shield_spells == 4
    assert tuning.wand_questions == 6
    assert tuning.school_check_paces_seconds == (12, 9, 6)


def test_real_characters_file_loads():
    characters = config.load_characters()
    assert [w.table for w in characters.wizards] == list(range(1, 13))
    assert [b.table for b in characters.baddies] == list(range(1, 13))
    assert characters.baddie(2).name == 'troll'
    assert len(characters.approved_friends()) >= 1


def write_tuning(tmp_path, change):
    """Write the tuning file with one change; return the new file."""
    text = paths.TUNING_FILE.read_text()
    old, new = change
    assert re.search(old, text, re.M), old
    path = tmp_path / 'tuning.toml'
    path.write_text(re.sub(old, new, text, count=1, flags=re.M))
    return path


@pytest.mark.parametrize(
    'change, message',
    [
        (
            (r'^spells = 4$', 'spells = "four"'),
            r'\[shield_round\] spells: .*whole number',
        ),
        ((r'^spells = 4$', 'spells = true'), r'\[shield_round\] spells'),
        (
            (r'^first_wave = 6$', 'first_wave = 0'),
            r'first_wave: .*from 1 to 50',
        ),
        (
            (r'^order = .*$', 'order = [1, 2, 3]'),
            r'\[levels\] order: .*exactly once',
        ),
        (
            (
                r'^order = .*$',
                'order = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 11]',
            ),
            r'order',
        ),
        (
            (r'^first_wave = 6$', 'frist_wave = 6'),
            r'frist_wave: this is not a value',
        ),
        ((r'^first_wave = 6$', ''), r'\[waves\] first_wave is missing'),
        (
            (r'^first_wave = 6$', 'first_wave = 20'),
            r'first_wave \(20\) must be between',
        ),
        (
            (r'^new_facts = 2$', 'new_facts = 5'),
            r'new_facts \(5\) cannot be more',
        ),
        (
            (r'^timed_paces_seconds = .*$', 'timed_paces_seconds = []'),
            r'timed_paces_seconds',
        ),
        ((r'^\[battle\]$', '[batle]'), r'\[batle\] is not one the game knows'),
        ((r'^spells = 4$', 'spells = 4 4'), r'could not be read'),
    ],
)
def test_tuning_mistakes_give_clear_messages(tmp_path, change, message):
    path = write_tuning(tmp_path, change)
    with pytest.raises(config.ConfigError, match=message):
        config.load_tuning(path)


def test_missing_tuning_file(tmp_path):
    with pytest.raises(config.ConfigError, match='is missing'):
        config.load_tuning(tmp_path / 'nowhere.toml')


def write_characters(tmp_path, old, new):
    text = paths.CHARACTERS_FILE.read_text()
    assert old in text, old
    path = tmp_path / 'characters.toml'
    path.write_text(text.replace(old, new, 1))
    return path


@pytest.mark.parametrize(
    'old, new, message',
    [
        (
            'table = 12\nname = "Rowan"',
            'table = 11\nname = "Rowan"',
            r'one \[\[wizard\]\] for each times table',
        ),
        ('name = "Mo"\n', '', r'wizard 1: "name" is missing'),
        ('name = "Mo"', 'name = ""', r'"name" must be some words'),
        (
            'picture = "wizard_01.png"',
            'picture = "wizard_01.jpg"',
            r'ending in\s+\.png',
        ),
        (
            'picture = "baddie_01.png"',
            'picture = "baddies/baddie_01.png"',
            r'with no folder',
        ),
        (
            'status = "approved"',
            'status = "maybe"',
            r'"status" must be "approved"',
        ),
        (
            'name = "Mo"',
            'nmae = "Mo"',
            r'"nmae" is not a value the game knows',
        ),
        (
            '[[wizard]]\ntable = 1',
            '[[wizzard]]\ntable = 1',
            r'\[\[wizzard\]\] is not a kind',
        ),
        ('kind = "bat"', 'kind = "cat"', r'two friends called "cat"'),
    ],
)
def test_character_mistakes_give_clear_messages(tmp_path, old, new, message):
    path = write_characters(tmp_path, old, new)
    with pytest.raises(config.ConfigError, match=message):
        config.load_characters(path)


def test_a_friend_must_be_approved(tmp_path):
    text = paths.CHARACTERS_FILE.read_text()
    friends_start = text.index('[[friend]]')
    path = tmp_path / 'characters.toml'
    path.write_text(
        text[:friends_start]
        + text[friends_start:].replace('"approved"', '"proposed"')
    )
    with pytest.raises(config.ConfigError, match='at least one'):
        config.load_characters(path)


def test_missing_characters_file(tmp_path):
    with pytest.raises(config.ConfigError, match='is missing'):
        config.load_characters(tmp_path / 'nowhere.toml')
