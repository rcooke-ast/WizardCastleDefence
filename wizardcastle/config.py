"""Read and check config/tuning.toml and config/characters.toml.

A missing or wrong value raises ConfigError with a message in plain
words that names the file, the entry, and what is expected, so RJC can
fix it straight away.
"""

import tomllib
from dataclasses import dataclass
from pathlib import Path

from wizardcastle import paths

TABLES = tuple(range(1, 13))
STATUSES = ('approved', 'proposed', 'rejected')


class ConfigError(Exception):
    """A config file is missing, unreadable, or has a wrong value."""


def _read_toml(path: Path) -> dict:
    if not path.exists():
        raise ConfigError(f'The file {_show(path)} is missing.')
    try:
        with path.open('rb') as file:
            return tomllib.load(file)
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(
            f'The file {_show(path)} could not be read: {error}.'
        ) from None


def _show(path: Path) -> str:
    """A path from the project folder if possible, for easy reading."""
    try:
        return str(path.relative_to(paths.PROJECT_ROOT))
    except ValueError:
        return str(path)


def _is_whole_number(value) -> bool:
    # In Python, True and False count as numbers, so rule them out.
    return isinstance(value, int) and not isinstance(value, bool)


# --- Tuning -----------------------------------------------------------


@dataclass(frozen=True)
class Tuning:
    """The numbers that set the game's pace ("Numbers to tune")."""

    level_order: tuple[int, ...]
    shield_spells: int
    shield_new_facts: int
    shield_new_facts_first_level: int
    most_still_learning: int
    one_new_fact_after_rounds: int
    wand_questions: int
    wand_rounds_per_new_fact: int
    facts_known_to_move_on: int
    ends_anyway_after_battles: int
    mixed_from_level: int
    mixed_about_one_battle_in: int
    bring_back_when_still_learning: int
    upgrade_times_per_level: int
    battle_length_seconds: int
    first_wave: int
    fewest_in_wave: int
    most_in_wave: int
    spots_first_levels: int
    spots_later_levels: int
    more_spots_from_level: int
    friend_first_wait_seconds: int
    friend_second_wait_seconds: int
    between_messages_seconds: float
    between_sentences_seconds: float
    counting_seconds_per_number: float
    ignore_pauses_over_seconds: int
    speed_target_seconds: int
    speed_from_strength: int
    speed_last_answers: int
    review_round_gaps: tuple[int, ...]
    review_day_gaps: tuple[int, ...]
    school_check_paces_seconds: tuple[int, ...]
    voice_default: str
    voice_choices: tuple[str, ...]
    voice_fall_back: str
    voice_words_per_minute: int


# Each whole-number value: the field, its section and key in the file,
# and the lowest and highest values allowed.
_WHOLE_NUMBERS = (
    ('shield_spells', 'shield_round', 'spells', 1, 12),
    ('shield_new_facts', 'shield_round', 'new_facts', 1, 12),
    (
        'shield_new_facts_first_level',
        'shield_round',
        'new_facts_first_level',
        1,
        12,
    ),
    ('most_still_learning', 'shield_round', 'most_still_learning', 1, 20),
    (
        'one_new_fact_after_rounds',
        'shield_round',
        'one_new_fact_after_rounds',
        1,
        20,
    ),
    ('wand_questions', 'wand_round', 'questions', 1, 24),
    (
        'wand_rounds_per_new_fact',
        'level_end',
        'wand_rounds_per_new_fact',
        1,
        10,
    ),
    ('facts_known_to_move_on', 'level_end', 'facts_known_to_move_on', 1, 12),
    (
        'ends_anyway_after_battles',
        'level_end',
        'ends_anyway_after_battles',
        2,
        500,
    ),
    ('mixed_from_level', 'mixed_battles', 'from_level', 2, 12),
    (
        'mixed_about_one_battle_in',
        'mixed_battles',
        'about_one_battle_in',
        1,
        10,
    ),
    (
        'bring_back_when_still_learning',
        'mixed_battles',
        'bring_back_when_still_learning',
        1,
        12,
    ),
    ('upgrade_times_per_level', 'upgrades', 'times_per_level', 1, 10),
    ('battle_length_seconds', 'battle', 'length_seconds', 10, 600),
    ('first_wave', 'waves', 'first_wave', 1, 50),
    ('fewest_in_wave', 'waves', 'fewest', 1, 50),
    ('most_in_wave', 'waves', 'most', 1, 50),
    ('spots_first_levels', 'spots', 'first_levels', 1, 6),
    ('spots_later_levels', 'spots', 'later_levels', 1, 6),
    ('more_spots_from_level', 'spots', 'more_from_level', 1, 12),
    ('friend_first_wait_seconds', 'friend_help', 'first_wait_seconds', 1, 600),
    (
        'friend_second_wait_seconds',
        'friend_help',
        'second_wait_seconds',
        1,
        600,
    ),
    (
        'ignore_pauses_over_seconds',
        'answer_speed',
        'ignore_pauses_over_seconds',
        1,
        600,
    ),
    ('speed_target_seconds', 'answer_speed', 'target_seconds', 1, 60),
    ('speed_from_strength', 'answer_speed', 'use_from_strength', 1, 5),
    ('speed_last_answers', 'answer_speed', 'last_answers', 1, 50),
    ('voice_words_per_minute', 'voice', 'words_per_minute', 80, 300),
)
# Each value that can have a decimal point, in the same way.
_DECIMALS = (
    (
        'between_messages_seconds',
        'speaking',
        'between_messages_seconds',
        0,
        5,
    ),
    (
        'between_sentences_seconds',
        'speaking',
        'between_sentences_seconds',
        0,
        3,
    ),
    (
        'counting_seconds_per_number',
        'speaking',
        'counting_seconds_per_number',
        0.5,
        5,
    ),
)
_LISTS = (
    ('level_order', 'levels', 'order'),
    ('school_check_paces_seconds', 'school_check', 'timed_paces_seconds'),
    ('review_round_gaps', 'review', 'round_gaps'),
    ('review_day_gaps', 'review', 'day_gaps'),
)
# Each voice name: the field, and its key in the [voice] section.
_VOICE_NAMES = (
    ('voice_default', 'default'),
    ('voice_fall_back', 'fall_back'),
)
# A fact's strength runs from 1 to this, and each review list has one
# gap for each strength.
STRENGTHS = 5


def load_tuning(path: Path = paths.TUNING_FILE) -> Tuning:
    """Read config/tuning.toml and check every value."""
    data = _read_toml(path)
    name = _show(path)
    expected = {}
    for field, section, key, *_ in _WHOLE_NUMBERS + _DECIMALS:
        expected.setdefault(section, set()).add(key)
    for field, section, key in _LISTS:
        expected.setdefault(section, set()).add(key)
    expected['voice'] |= {key for _, key in _VOICE_NAMES} | {'choices'}
    _check_known(data, expected, name)

    values = {}
    for field, section, key, lowest, highest in _WHOLE_NUMBERS:
        value = _get(data, section, key, name)
        if not _is_whole_number(value) or not lowest <= value <= highest:
            raise ConfigError(
                f'{name}, [{section}] {key}: this must be a whole number '
                f'from {lowest} to {highest}, but it is {value!r}.'
            )
        values[field] = value

    for field, section, key, lowest, highest in _DECIMALS:
        value = _get(data, section, key, name)
        number = _is_whole_number(value) or isinstance(value, float)
        if not number or not lowest <= value <= highest:
            raise ConfigError(
                f'{name}, [{section}] {key}: this must be a number from '
                f'{lowest} to {highest}, such as 1.25, but it is {value!r}.'
            )
        values[field] = float(value)

    order = _get(data, 'levels', 'order', name)
    if (
        not isinstance(order, list)
        or not all(_is_whole_number(n) for n in order)
        or sorted(order) != list(TABLES)
    ):
        raise ConfigError(
            f'{name}, [levels] order: this must list every times table '
            f'from 1 to 12 exactly once, but it is {order!r}.'
        )
    values['level_order'] = tuple(order)

    paces = _get(data, 'school_check', 'timed_paces_seconds', name)
    if (
        not isinstance(paces, list)
        or not paces
        or not all(_is_whole_number(n) and 1 <= n <= 60 for n in paces)
    ):
        raise ConfigError(
            f'{name}, [school_check] timed_paces_seconds: this must be a '
            f'list of whole numbers of seconds from 1 to 60, such as '
            f'[12, 9, 6], but it is {paces!r}.'
        )
    values['school_check_paces_seconds'] = tuple(paces)

    for field, key, lowest in (
        ('review_round_gaps', 'round_gaps', 1),
        ('review_day_gaps', 'day_gaps', 0),
    ):
        values[field] = _review_gaps(data, key, lowest, name)

    values.update(_voices(data, name))

    tuning = Tuning(**values)
    _check_together(tuning, name)
    return tuning


def _voices(data: dict, name: str) -> dict:
    """Read the voice names in the [voice] section."""
    values = {}
    for field, key in _VOICE_NAMES:
        value = _get(data, 'voice', key, name)
        if not _is_voice_name(value):
            raise ConfigError(
                f'{name}, [voice] {key}: this must be the name of a voice '
                f'in quotes, such as "Daniel", but it is {value!r}.'
            )
        values[field] = value
    choices = _get(data, 'voice', 'choices', name)
    if (
        not isinstance(choices, list)
        or not choices
        or not all(_is_voice_name(choice) for choice in choices)
    ):
        raise ConfigError(
            f'{name}, [voice] choices: this must be a list of voice names '
            f'in quotes, such as ["Daniel"], but it is {choices!r}.'
        )
    if values['voice_default'] not in choices:
        raise ConfigError(
            f'{name}, [voice] default: "{values["voice_default"]}" must '
            f'also be one of the choices.'
        )
    values['voice_choices'] = tuple(choices)
    return values


def _is_voice_name(value) -> bool:
    return (
        isinstance(value, str)
        and bool(value.strip())
        and not any(ord(character) < 32 for character in value)
    )


def _review_gaps(data: dict, key: str, lowest: int, name: str) -> tuple:
    """Read one list of review gaps: one for each strength, never
    shrinking as a fact gets stronger."""
    gaps = _get(data, 'review', key, name)
    if (
        not isinstance(gaps, list)
        or len(gaps) != STRENGTHS
        or not all(_is_whole_number(n) and lowest <= n <= 365 for n in gaps)
        or gaps != sorted(gaps)
    ):
        raise ConfigError(
            f'{name}, [review] {key}: this must be a list of {STRENGTHS} '
            f'whole numbers from {lowest} to 365, one for each strength, '
            f'each at least as big as the one before, but it is {gaps!r}.'
        )
    return tuple(gaps)


def _check_known(data: dict, expected: dict[str, set[str]], name: str) -> None:
    """Catch misspelt sections and keys, which would be ignored."""
    for section, table in data.items():
        if section not in expected:
            raise ConfigError(
                f'{name}: the section [{section}] is not one the game knows.'
            )
        if not isinstance(table, dict):
            raise ConfigError(
                f'{name}: [{section}] must be a section, not a single value.'
            )
        for key in table:
            if key not in expected[section]:
                raise ConfigError(
                    f'{name}, [{section}] {key}: this is not a value the '
                    f'game knows. Check the spelling.'
                )


def _get(data: dict, section: str, key: str, name: str):
    try:
        return data[section][key]
    except KeyError:
        raise ConfigError(f'{name}: [{section}] {key} is missing.') from None


def _check_together(tuning: Tuning, name: str) -> None:
    """Check the values that only make sense alongside each other."""
    if tuning.shield_new_facts > tuning.shield_spells:
        raise ConfigError(
            f'{name}: [shield_round] new_facts ({tuning.shield_new_facts}) '
            f'cannot be more than spells ({tuning.shield_spells}).'
        )
    if tuning.shield_new_facts_first_level > tuning.shield_spells:
        raise ConfigError(
            f'{name}: [shield_round] new_facts_first_level '
            f'({tuning.shield_new_facts_first_level}) cannot be more than '
            f'spells ({tuning.shield_spells}).'
        )
    if tuning.wand_questions < tuning.shield_spells:
        raise ConfigError(
            f'{name}: [wand_round] questions ({tuning.wand_questions}) '
            f"cannot be fewer than the shield round's spells "
            f'({tuning.shield_spells}), because the wand round asks those '
            f'facts again.'
        )
    if not tuning.fewest_in_wave <= tuning.first_wave <= tuning.most_in_wave:
        raise ConfigError(
            f'{name}: [waves] first_wave ({tuning.first_wave}) must be '
            f'between fewest ({tuning.fewest_in_wave}) and most '
            f'({tuning.most_in_wave}).'
        )
    if tuning.friend_second_wait_seconds < tuning.friend_first_wait_seconds:
        raise ConfigError(
            f'{name}: [friend_help] second_wait_seconds cannot be shorter '
            f'than first_wait_seconds.'
        )


# --- Characters -------------------------------------------------------


@dataclass(frozen=True)
class Wizard:
    table: int
    name: str
    picture: str
    spell: str
    # How to say the name, if the voice says it wrongly (Stage 3).
    sounds_like: str = ''


@dataclass(frozen=True)
class Baddie:
    table: int
    name: str
    plural: str
    picture: str
    turns_into: str
    turns_into_picture: str
    status: str
    look: str = ''


@dataclass(frozen=True)
class Friend:
    kind: str
    picture: str
    status: str
    look: str = ''
    sound: str = ''
    sounds_like: str = ''  # how to say "kind", if the voice says it wrongly
    says: str = ''  # its word when it introduces itself, such as "Meow"


@dataclass(frozen=True)
class Characters:
    """The twelve wizards and baddies, and the animal friends."""

    wizards: tuple[Wizard, ...]
    baddies: tuple[Baddie, ...]
    friends: tuple[Friend, ...]

    def wizard(self, table: int) -> Wizard:
        return next(w for w in self.wizards if w.table == table)

    def baddie(self, table: int) -> Baddie:
        return next(b for b in self.baddies if b.table == table)

    def approved_friends(self) -> tuple[Friend, ...]:
        """The friends the game offers: every one marked "approved"."""
        return tuple(f for f in self.friends if f.status == 'approved')


_REQUIRED = {
    'wizard': ('table', 'name', 'picture', 'spell'),
    'baddie': (
        'table',
        'name',
        'plural',
        'picture',
        'turns_into',
        'turns_into_picture',
        'status',
    ),
    'friend': ('kind', 'picture', 'status'),
}
_OPTIONAL = {
    'wizard': ('sounds_like',),
    'baddie': ('look',),
    'friend': ('look', 'sound', 'sounds_like', 'says'),
}
_PICTURES = {
    'wizard': ('picture',),
    'baddie': ('picture', 'turns_into_picture'),
    'friend': ('picture',),
}


def load_characters(path: Path = paths.CHARACTERS_FILE) -> Characters:
    """Read config/characters.toml and check every entry."""
    data = _read_toml(path)
    name = _show(path)
    for section in data:
        if section not in _REQUIRED:
            raise ConfigError(
                f'{name}: [[{section}]] is not a kind of entry the game '
                f'knows. It knows [[wizard]], [[baddie]], and [[friend]].'
            )

    entries = {}
    for kind in _REQUIRED:
        items = data.get(kind, [])
        if not isinstance(items, list):
            raise ConfigError(
                f'{name}: each {kind} must be written as [[{kind}]].'
            )
        entries[kind] = [
            _check_entry(kind, number, item, name)
            for number, item in enumerate(items, start=1)
        ]

    for kind in ('wizard', 'baddie'):
        tables = sorted(item['table'] for item in entries[kind])
        if tables != list(TABLES):
            raise ConfigError(
                f'{name}: there must be one [[{kind}]] for each times '
                f'table from 1 to 12, but the tables are {tables}.'
            )

    friends = entries['friend']
    if not any(item['status'] == 'approved' for item in friends):
        raise ConfigError(
            f'{name}: at least one [[friend]] must be "approved".'
        )
    kinds = [item['kind'] for item in friends]
    for kind in kinds:
        if kinds.count(kind) > 1:
            raise ConfigError(
                f'{name}: there are two friends called "{kind}".'
            )

    return Characters(
        wizards=tuple(
            Wizard(**item)
            for item in sorted(
                entries['wizard'], key=lambda item: item['table']
            )
        ),
        baddies=tuple(
            Baddie(**item)
            for item in sorted(
                entries['baddie'], key=lambda item: item['table']
            )
        ),
        friends=tuple(Friend(**item) for item in friends),
    )


def _check_entry(kind: str, number: int, item: dict, name: str) -> dict:
    where = f'{name}, {kind} {number}'
    if not isinstance(item, dict):
        raise ConfigError(f'{where}: this must be written as [[{kind}]].')
    allowed = _REQUIRED[kind] + _OPTIONAL[kind]
    for key in item:
        if key not in allowed:
            raise ConfigError(
                f'{where}: "{key}" is not a value the game knows. '
                f'Check the spelling.'
            )
    for key in _REQUIRED[kind]:
        if key not in item:
            raise ConfigError(f'{where}: "{key}" is missing.')

    checked = {}
    for key in allowed:
        if key not in item:
            continue
        value = item[key]
        if key == 'table':
            if not _is_whole_number(value) or value not in TABLES:
                raise ConfigError(
                    f'{where}: "table" must be a whole number from 1 to 12, '
                    f'but it is {value!r}.'
                )
        elif not isinstance(value, str) or not value.strip():
            raise ConfigError(
                f'{where}: "{key}" must be some words in quotes, but it is '
                f'{value!r}.'
            )
        elif any(ord(character) < 32 for character in value):
            raise ConfigError(
                f'{where}: "{key}" has a hidden character in it. Keep the '
                f'text plain.'
            )
        if key == 'status' and value not in STATUSES:
            raise ConfigError(
                f'{where}: "status" must be "approved", "proposed", or '
                f'"rejected", but it is {value!r}.'
            )
        if key in _PICTURES[kind] and (
            not value.endswith('.png') or '/' in value
        ):
            raise ConfigError(
                f'{where}: "{key}" must be a picture file name ending in '
                f'.png, with no folder, such as "friend_cat.png", but it is '
                f'{value!r}.'
            )
        checked[key] = value.strip() if isinstance(value, str) else value
    return checked
