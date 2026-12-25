"""Tests for the script, numbers, names, and the check.

Stage 3, Tasks 2, 4, and 7.
"""

import re
import warnings
from dataclasses import replace

import pytest

from wizardcastle import config, paths
from wizardcastle.speech import names, numbers
from wizardcastle.speech import script as scripts
from wizardcastle.speech.script import Speech

SCRIPT = scripts.load_script()
CHARACTERS = config.load_characters()


# --- Numbers ----------------------------------------------------------


@pytest.mark.parametrize(
    'number, words',
    [
        (0, 'zero'),
        (7, 'seven'),
        (13, 'thirteen'),
        (15, 'fifteen'),
        (40, 'forty'),
        (42, 'forty-two'),
        (50, 'fifty'),
        (100, 'one hundred'),
        (108, 'one hundred and eight'),
        (121, 'one hundred and twenty-one'),
        (144, 'one hundred and forty-four'),
    ],
)
def test_numbers_are_said_the_british_way(number, words):
    assert numbers.number_words(number) == words


def test_every_number_up_to_144_has_its_own_words():
    every = [numbers.number_words(n) for n in range(145)]
    assert len(set(every)) == 145


def test_counting_up_in_each_table():
    assert numbers.counting_words(1) == 'ones'
    assert numbers.counting_words(6) == 'sixes'
    assert numbers.counting_words(7) == 'sevens'
    assert numbers.counting_words(12) == 'twelves'


def test_facts_are_always_said_the_same_way():
    assert scripts.fact(6, 7) == Speech('6 × 7', 'six times seven')
    assert scripts.answer(6, 7) == Speech(
        '6 × 7 = 42', 'Six times seven is forty-two.'
    )
    assert scripts.fact(12, 12).spoken == 'twelve times twelve'


def test_the_explanation_counts_up_one_row_at_a_time():
    speeches = scripts.explanation(6, 7)
    assert speeches[0] == Speech(
        '6 × 7 means 6 groups of 7 sparks.',
        'Six times seven means six groups of seven sparks.',
    )
    assert speeches[1].spoken == "Let's count up in sevens!"
    totals = [s.spoken for s in speeches[2:-1]]
    assert totals == [
        'Seven...',
        'Fourteen...',
        'Twenty-one...',
        'Twenty-eight...',
        'Thirty-five...',
        'Forty-two!',
    ]
    assert speeches[-1] == scripts.answer(6, 7)
    one = scripts.explanation(1, 1)[0]
    assert one.spoken == 'One times one means one group of one spark.'


def test_typed_digits_are_said_in_their_order():
    """For swapped digits: "6 and 3 are the correct numbers to use"
    (RJC, Stage 4, Prompt 4)."""
    assert scripts.digits(63) == Speech('6 and 3', 'six and three')
    assert scripts.digits(108) == Speech('1, 0, and 8', 'one, zero, and eight')
    swapped = names.swapped_answers()
    assert 24 in swapped and 63 in swapped and 180 in swapped
    # 10 turned round is 01, and no typed answer starts with 0.
    assert 10 not in swapped and 1 not in swapped
    assert all(n < 1000 for n in swapped)


def test_every_fact_has_its_question_answer_and_explanation():
    spoken = {s.spoken for s in scripts.every_fact_speech()}
    for value in range(scripts.LARGEST_NUMBER + 1):
        assert numbers.number_words(value) in spoken
    for first in range(1, 13):
        for second in range(1, 13):
            assert scripts.fact(first, second).spoken in spoken
            for speech in scripts.explanation(first, second):
                assert speech.spoken in spoken


# --- The script file --------------------------------------------------


def test_the_script_has_the_lines_carried_forward_from_stage_2():
    trolls = names.returning_gaps(CHARACTERS, 2)
    assert SCRIPT.speech('battle.coming_back', **trolls).caption == (
        "Oh no, the trolls are coming back! Let's help Tam protect the castle!"
    )
    hint = SCRIPT.speech(
        'help.turn_around',
        fact=scripts.fact(6, 7),
        turned=scripts.fact(7, 6),
    )
    assert hint.caption.startswith('6 × 7 is the same as 7 × 6')
    assert hint.spoken.startswith('six times seven is the same as seven')
    assert 'pause.goodbye' in SCRIPT


def write_script(tmp_path, text):
    path = tmp_path / 'script.toml'
    path.write_text(text)
    return path


@pytest.mark.parametrize(
    'text, message',
    [
        ('[a.b]\nspoken = "Hi"\n', r'\[a.b\]: "words" is missing'),
        ('[a.b]\nwords = ""\n', r'\[a.b\]: "words" must be some words'),
        ('[a.b]\nwords = "Hi"\nsaid = "Hi"\n', r'"said" is not something'),
        ('[a.b]\nwords = "Hi {dragon}!"\n', r'no gap called \{dragon\}'),
        ('[a.b]\nwords = "Hi {!"\n', 'a curly bracket'),
        ('[a.b]\nwords = "Hi\\tthere"\n', 'hidden character'),
        ('[a]\nb = "Hi"\n', r'"b" is not something the game knows'),
        ('', 'has no lines'),
    ],
)
def test_mistakes_in_the_script_are_explained(tmp_path, text, message):
    with pytest.raises(config.ConfigError, match=message):
        scripts.load_script(write_script(tmp_path, text))


def test_a_line_can_be_spoken_differently_from_how_it_shows(tmp_path):
    path = write_script(
        tmp_path, '[map.tower]\nwords = "Hi {wizard}"\nspoken = "Hey"\n'
    )
    speech = scripts.load_script(path).speech(
        'map.tower', wizard=Speech.same('Mo')
    )
    assert speech == Speech('Hi Mo', 'Hey')


def test_a_line_can_have_several_ways_of_saying_it(tmp_path):
    path = write_script(
        tmp_path,
        '[cheer.right]\nwords = [\n  "Well done!",\n  "Hi {wizard}!",\n]\n',
    )
    script = scripts.load_script(path)
    line = script.line('cheer.right')
    assert line.words == 'Well done!'  # the first way
    assert len(line.ways) == 2 and line.gaps() == {'wizard'}
    mo = Speech.same('Mo')
    assert script.speeches('cheer.right', wizard=mo) == [
        Speech.same('Well done!'),
        Speech.same('Hi Mo!'),
    ]
    assert script.speech('cheer.right', 1, wizard=mo).caption == 'Hi Mo!'


@pytest.mark.parametrize(
    'text, message',
    [
        ('[a.b]\nwords = []\n', 'an empty list'),
        ('[a.b]\nwords = ["Hi", 3]\n', 'must be some words'),
        (
            '[a.b]\nwords = ["Hi", "Yo"]\nspoken = ["Hey"]\n',
            'one way of saying it for each of the 2',
        ),
        (
            '[a.b]\nwords = ["Hi", "Yo"]\nspoken = "Hey"\n',
            'one way of saying it for each',
        ),
    ],
)
def test_mistakes_in_a_list_of_ways_are_explained(tmp_path, text, message):
    with pytest.raises(config.ConfigError, match=message):
        scripts.load_script(write_script(tmp_path, text))


def test_every_way_of_every_line_can_be_spoken():
    """The voice clips are made for every way of saying a line, so the
    friend never pauses on one of the cheers."""
    player = names.player_gaps(CHARACTERS.approved_friends()[0])
    spoken = {s.spoken for s in names.every_line(SCRIPT, CHARACTERS, player)}
    for words, said in SCRIPT.line('cheer.right').ways:
        assert said in spoken
    swapped = SCRIPT.speech('wand.swapped', digits=scripts.digits(63))
    assert swapped.spoken in spoken
    assert swapped.caption == (
        '6 and 3 are the correct numbers to use, but what order should '
        'they be in?'
    )


def test_a_line_that_needs_a_name_says_so():
    with pytest.raises(KeyError, match='needs wizard'):
        SCRIPT.speech('map.tower')
    with pytest.raises(KeyError, match='no line'):
        SCRIPT.speech('map.towers')


# --- Names ------------------------------------------------------------


def test_sounds_like_changes_only_what_is_said():
    wizard = replace(CHARACTERS.wizard(12), sounds_like='Roe-an')
    characters = replace(
        CHARACTERS,
        wizards=tuple(
            wizard if w.table == 12 else w for w in CHARACTERS.wizards
        ),
    )
    speech = SCRIPT.speech('map.tower', **names.level_gaps(characters, 12))
    assert speech == Speech('This is Rowan.', 'This is Roe-an.')


def test_a_renamed_wizard_and_a_typed_name_are_spoken():
    wizard = replace(CHARACTERS.wizard(1), name='Pip')
    characters = replace(
        CHARACTERS,
        wizards=tuple(
            wizard if w.table == 1 else w for w in CHARACTERS.wizards
        ),
    )
    assert SCRIPT.speech(
        'map.tower', **names.level_gaps(characters, 1)
    ) == Speech.same('This is Pip.')
    friend = CHARACTERS.approved_friends()[0]
    # A typed name is never corrected, only spoken.
    gaps = names.player_gaps(friend, my_wizard='Zxqy', my_friend='Fluff')
    assert (
        SCRIPT.speech('back.welcome', **gaps).spoken == 'Welcome back, Zxqy!'
    )
    assert SCRIPT.speech('mirror.new_friend', **gaps).caption == (
        "Hello, Zxqy! I'm Fluff, your new friend."
    )


def test_every_friend_introduces_itself():
    said = {
        f.kind: names.friend_introduction(SCRIPT, f).caption
        for f in CHARACTERS.friends
    }
    assert said['cat'] == "Meow... I'm a cat!"
    assert said['owl'] == "Hoo, hoo... I'm an owl!"
    assert said['elephant'].endswith("I'm an elephant!")
    assert said['unicorn'].endswith("I'm a unicorn!")
    assert said['baby dragon'].endswith("I'm a baby dragon!")
    quiet = replace(CHARACTERS.friends[0], says='')
    assert names.friend_introduction(SCRIPT, quiet).caption == (
        "Hello! I'm a cat!"
    )
    assert names.friend_sound(CHARACTERS.friends[2]) == 'friend_baby_dragon'


def test_a_friend_not_yet_named_is_called_by_its_kind():
    dragon = next(f for f in CHARACTERS.friends if f.kind == 'baby dragon')
    gaps = names.player_gaps(dragon)
    assert gaps['my_friend'] == Speech.same('Baby dragon')
    assert gaps['my_wizard'] == Speech.same(names.DEFAULT_WIZARD_NAME)


def test_sounds_like_is_checked_in_the_characters_file(tmp_path):
    text = paths.CHARACTERS_FILE.read_text().replace(
        'name = "Rowan"', 'name = "Rowan"\nsounds_like = 7', 1
    )
    path = tmp_path / 'characters.toml'
    path.write_text(text)
    with pytest.raises(config.ConfigError, match='"sounds_like" must be'):
        config.load_characters(path)


# --- The check --------------------------------------------------------

# Ways the code names a line: in a call, or in a constant whose name
# ends in _LINE.
_LINE_ID = r"'([a-z_]+\.[a-z_]+)'"
_USES = re.compile(
    rf'(?:say_line|speech|line|words)\(\s*{_LINE_ID}|_LINE = {_LINE_ID}'
)


def line_ids_in_code() -> set[str]:
    found = set()
    for path in (paths.PROJECT_ROOT / 'wizardcastle').rglob('*.py'):
        for match in _USES.finditer(path.read_text()):
            found.add(match.group(1) or match.group(2))
    return found


def test_every_line_the_code_uses_is_in_the_script():
    used = line_ids_in_code()
    assert 'test_screen.message' in used and 'pause.goodbye' in used
    missing = sorted(used - set(SCRIPT.lines))
    assert missing == []
    unused = sorted(set(SCRIPT.lines) - used)
    if unused:
        # Most screens come in later stages, so this is only a warning.
        warnings.warn(
            f'{len(unused)} lines in config/script.toml are not used yet.',
            stacklevel=1,
        )


def test_every_line_can_be_filled_for_every_character():
    for friend in CHARACTERS.friends:
        player = names.player_gaps(friend)
        speeches = names.every_line(SCRIPT, CHARACTERS, player)
        assert all(s.caption and s.spoken for s in speeches)
        assert not any('{' in s.spoken or '}' in s.spoken for s in speeches)
    # A line about two tables is filled for every pair of tables.
    mixed = [s for s in speeches if s.caption.endswith('help with the ogres!')]
    assert len(mixed) == 11
