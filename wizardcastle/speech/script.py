"""The script: every spoken line, read from config/script.toml.

Each line has its words, shown as the caption, and the words spoken
when they differ. Gaps in curly brackets, such as ``{wizard}``, are
filled with a name or a fact when the line is spoken, so any name is
spoken whatever it is (Stage 3, Query 1).

A line can have several ways of saying it, such as the cheers, written
as a list. The friend says one of them at random, never the same one
twice in a row, so the game feels fresh (RJC, Stage 4, Prompt 4).

The facts and numbers are not in the file. The functions at the end of
this module make them, so they are always said the same way (the
narration-pipeline skill).
"""

import string
import tomllib
from dataclasses import dataclass
from pathlib import Path

from wizardcastle import paths
from wizardcastle.config import ConfigError, _show
from wizardcastle.speech import numbers

# The gaps a line can have, and what fills them.
GAPS = {
    'my_wizard': 'the name the child gives their wizard',
    'my_friend': "the friend's name",
    'friend_kind': 'what kind of animal the friend is, such as "Cat"',
    'friend_a_kind': 'the same, with "a" or "an", such as "an owl"',
    'friend_says': "the friend's word when it introduces itself",
    'wizard': "a level's wizard",
    'baddie': "a level's baddie",
    'baddies': "a level's baddies",
    'turns_into': 'what a spell turns the baddie into',
    'old_wizard': 'the wizard of an earlier table that comes back',
    'old_baddies': 'the baddies of an earlier table that come back',
    'fact': 'a fact, such as 6 × 7',
    'turned': 'the same fact the other way round, such as 7 × 6',
    'digits': 'the digits a child typed, in their order, such as "6 and 3"',
}
_KEYS = ('words', 'spoken')


@dataclass(frozen=True)
class Speech:
    """Words to say: the caption, and the words the voice speaks."""

    caption: str
    spoken: str

    @classmethod
    def same(cls, words: str) -> 'Speech':
        return cls(words, words)


@dataclass(frozen=True)
class Line:
    """A line, with each way of saying it: the words shown, and the
    words spoken. Most lines have one way."""

    id: str
    ways: tuple[tuple[str, str], ...]

    @property
    def words(self) -> str:
        """The first way's words, such as for a button's label."""
        return self.ways[0][0]

    @property
    def spoken(self) -> str:
        return self.ways[0][1]

    def gaps(self) -> set[str]:
        """The gaps in every way of saying it."""
        found = set()
        for words, spoken in self.ways:
            found |= _gaps(words) | _gaps(spoken)
        return found


class Script:
    """Every line in config/script.toml, by its id."""

    def __init__(self, lines: dict[str, Line]):
        self.lines = lines

    def __contains__(self, line_id: str) -> bool:
        return line_id in self.lines

    def line(self, line_id: str) -> Line:
        try:
            return self.lines[line_id]
        except KeyError:
            raise KeyError(
                f'There is no line "{line_id}" in config/script.toml.'
            ) from None

    def speech(self, line_id: str, way: int = 0, **gaps: Speech) -> Speech:
        """A line, said its ``way`` (the first, unless it says), with
        its gaps filled in."""
        line = self.line(line_id)
        missing = line.gaps() - set(gaps)
        if missing:
            raise KeyError(
                f'The line "{line_id}" needs {", ".join(sorted(missing))}.'
            )
        written = {name: gap.caption for name, gap in gaps.items()}
        spoken = {name: gap.spoken for name, gap in gaps.items()}
        words, said = line.ways[way]
        return Speech(words.format_map(written), said.format_map(spoken))

    def speeches(self, line_id: str, **gaps: Speech) -> list[Speech]:
        """Every way of saying a line, with its gaps filled in."""
        count = len(self.line(line_id).ways)
        return [self.speech(line_id, way, **gaps) for way in range(count)]


def load_script(path: Path = paths.SCRIPT_FILE) -> Script:
    """Read config/script.toml and check every line."""
    name = _show(path)
    if not path.exists():
        raise ConfigError(f'The file {name} is missing.')
    try:
        with path.open('rb') as file:
            data = tomllib.load(file)
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f'The file {name} could not be read: {error}.')
    lines = {}
    _read_group(data, '', lines, name)
    if not lines:
        raise ConfigError(f'The file {name} has no lines.')
    return Script(lines)


def _read_group(group: dict, prefix: str, lines: dict, name: str) -> None:
    """Read a group of lines, such as [shield], and the groups in it."""
    for key, value in group.items():
        line_id = f'{prefix}{key}'
        if not isinstance(value, dict):
            raise ConfigError(
                f'{name}, [{prefix.rstrip(".") or key}]: "{key}" is not '
                f'something the game knows. Each line needs its own name '
                f'in square brackets, such as [shield.start], with its '
                f'words below it.'
            )
        if 'words' in value:
            lines[line_id] = _read_line(line_id, value, name)
        elif 'spoken' in value:
            raise ConfigError(f'{name}, [{line_id}]: "words" is missing.')
        else:
            _read_group(value, f'{line_id}.', lines, name)


def _read_line(line_id: str, table: dict, name: str) -> Line:
    where = f'{name}, [{line_id}]'
    for key in table:
        if key not in _KEYS:
            raise ConfigError(
                f'{where}: "{key}" is not something the game knows. A line '
                f'has "words", and "spoken" if it is said differently.'
            )
    words = _read_ways(table['words'], where, 'words')
    if 'spoken' not in table:
        spoken = words
    else:
        spoken = _read_ways(table['spoken'], where, 'spoken')
        if isinstance(table['words'], list) != isinstance(
            table['spoken'], list
        ) or len(spoken) != len(words):
            raise ConfigError(
                f'{where}: "spoken" needs one way of saying it for each of '
                f'the {len(words)} in "words", in the same order.'
            )
    return Line(line_id, tuple(zip(words, spoken)))


def _read_ways(value, where: str, key: str) -> list[str]:
    """The words of a line: some words in quotes, or a list of ways of
    saying it, each in quotes."""
    if isinstance(value, list):
        if not value:
            raise ConfigError(
                f'{where}: "{key}" is an empty list. Put at least one way '
                f'of saying it in the square brackets.'
            )
        return [_read_words(way, where, key) for way in value]
    return [_read_words(value, where, key)]


def _read_words(value, where: str, key: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(
            f'{where}: "{key}" must be some words in quotes, but it is '
            f'{value!r}.'
        )
    if any(ord(character) < 32 for character in value):
        raise ConfigError(
            f'{where}: "{key}" has a hidden character in it. Keep the '
            f'text plain.'
        )
    try:
        gaps = _gaps(value)
    except ValueError:
        raise ConfigError(
            f'{where}: "{key}" has a curly bracket that is not part of '
            f'a gap, such as {{wizard}}.'
        ) from None
    unknown = gaps - set(GAPS)
    if unknown:
        raise ConfigError(
            f'{where}: the game has no gap called '
            f'{", ".join("{" + gap + "}" for gap in sorted(unknown))}. '
            f'The gaps are '
            f'{", ".join("{" + gap + "}" for gap in GAPS)}.'
        )
    return ' '.join(value.split())


def _gaps(text: str) -> set[str]:
    """The gaps in some words. Raises ValueError for a stray bracket."""
    gaps = set()
    for _, field, spec, conversion in string.Formatter().parse(text):
        if field is None:
            continue
        if not field.isidentifier() or spec or conversion:
            raise ValueError(field)
        gaps.add(field)
    return gaps


# --- Facts and numbers ------------------------------------------------
# Each is made by code, so it is always said the same way. A fact is
# written with digits and the sign ×, and spoken in words.

LARGEST_NUMBER = 144


def number(value: int) -> Speech:
    return Speech(str(value), numbers.number_words(value))


def digits(value: int) -> Speech:
    """A typed answer's digits in their order, as a gap in a line: "6
    and 3", spoken "six and three"."""
    written = numbers.joined(list(str(value)))
    return Speech(written, numbers.digits_words(value))


def fact(first: int, second: int) -> Speech:
    """A fact as a gap in a line, or a question: "6 × 7"."""
    return Speech(f'{first} × {second}', numbers.question_words(first, second))


def answer(first: int, second: int) -> Speech:
    """A fact with its answer: "6 × 7 = 42"."""
    return Speech(
        f'{first} × {second} = {first * second}',
        numbers.answer_words(first, second).capitalize() + '.',
    )


def explanation(first: int, second: int) -> list[Speech]:
    """The friend's explanation, the last step of Help: the groups,
    then counting up one row at a time, then the answer. Each running
    total is its own clip, so each row can light up as it is said."""
    groups = 'group' if first == 1 else 'groups'
    sparks = 'spark' if second == 1 else 'sparks'
    question = numbers.question_words(first, second).capitalize()
    speeches = [
        Speech(
            f'{first} × {second} means {first} {groups} of {second} {sparks}.',
            f'{question} means {numbers.groups_words(first, second)}.',
        ),
        Speech.same(f"Let's count up in {numbers.counting_words(second)}!"),
    ]
    for row in range(1, first + 1):
        total = row * second
        last = row == first
        speeches.append(
            Speech(
                f'{total}!' if last else f'{total}...',
                numbers.number_words(total).capitalize()
                + ('!' if last else '...'),
            )
        )
    speeches.append(answer(first, second))
    return speeches


def every_fact_speech() -> list[Speech]:
    """Every number, question, answer, and explanation: what the game
    can say about facts, for making clips ahead of time and the
    check."""
    speeches = [number(value) for value in range(LARGEST_NUMBER + 1)]
    for first in range(1, 13):
        for second in range(1, 13):
            speeches.append(fact(first, second))
            speeches += explanation(first, second)
    unique = {}
    for speech in speeches:
        unique.setdefault(speech.spoken, speech)
    return list(unique.values())
