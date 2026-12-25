"""Names for the gaps in lines, from config/characters.toml.

A name is shown as written, and spoken as its ``sounds_like`` spelling
if it has one, so a name the voice says wrongly can be put right without
changing the name (Stage 3). A name a child types is never corrected,
only spoken.
"""

from itertools import permutations

from wizardcastle.config import Characters, Friend
from wizardcastle.speech import script as scripts
from wizardcastle.speech.script import Script, Speech

TABLES = range(1, 13)
# Until the child names their wizard (Stage 8), the friend calls them
# this.
DEFAULT_WIZARD_NAME = 'Wizard'


def name(written: str, sounds_like: str = '') -> Speech:
    return Speech(written, sounds_like or written)


def player_gaps(
    friend: Friend, my_wizard: str = '', my_friend: str = ''
) -> dict[str, Speech]:
    """The gaps for the player: their wizard's name, and their friend.
    A friend not yet named is called by its kind, such as "Cat"."""
    kind = name(friend.kind.capitalize(), friend.sounds_like)
    return {
        'my_wizard': name(my_wizard or DEFAULT_WIZARD_NAME),
        'my_friend': name(my_friend) if my_friend else kind,
        'friend_kind': kind,
    }


def with_article(word: str) -> str:
    """A word with "a" or "an": "an owl", "an elephant", "a unicorn"."""
    sounds_like_you = word.lower().startswith(('uni', 'use', 'eu', 'one'))
    vowel = word[:1].lower() in 'aeiou' and not sounds_like_you
    return f'an {word}' if vowel else f'a {word}'


def friend_gaps(friend: Friend) -> dict[str, Speech]:
    """The gaps for a friend introducing itself."""
    return {
        'friend_kind': name(friend.kind.capitalize(), friend.sounds_like),
        'friend_a_kind': name(
            with_article(friend.kind),
            with_article(friend.sounds_like or friend.kind),
        ),
        'friend_says': name(friend.says),
    }


def friend_introduction(script: Script, friend: Friend) -> Speech:
    """What a friend says when it introduces itself, after its sound:
    "Meow... I'm a cat!" (RJC, Stage 3, Prompt 2)."""
    line = 'friends.introduce' if friend.says else 'friends.introduce_plain'
    return script.speech(line, **friend_gaps(friend))


def friend_sound(friend: Friend) -> str:
    """The name of a friend's own sound: "friend_baby_dragon"."""
    return 'friend_' + friend.kind.replace(' ', '_')


def level_gaps(characters: Characters, table: int) -> dict[str, Speech]:
    """The gaps for a level: its wizard and baddies."""
    wizard = characters.wizard(table)
    baddie = characters.baddie(table)
    return {
        'wizard': name(wizard.name, wizard.sounds_like),
        'baddie': name(baddie.name),
        'baddies': name(baddie.plural),
        'turns_into': name(baddie.turns_into),
    }


def returning_gaps(characters: Characters, table: int) -> dict[str, Speech]:
    """The gaps for an earlier table that comes back."""
    gaps = level_gaps(characters, table)
    return {'old_wizard': gaps['wizard'], 'old_baddies': gaps['baddies']}


def every_line(
    script: Script,
    characters: Characters,
    player: dict[str, Speech],
    line_ids=None,
) -> list[Speech]:
    """Every line, or those in ``line_ids``, said every way it can be,
    and filled in every way it can be: for each level, each earlier
    table, each fact, and each answer with swapped digits. Used to make
    clips ahead of time, and by the check that every line can be
    spoken."""
    speeches = []
    for line_id in script.lines if line_ids is None else line_ids:
        gaps = script.line(line_id).gaps()
        for filling in _fillings(gaps, characters):
            speeches += script.speeches(line_id, **(player | filling))
    return speeches


def swapped_answers() -> list[int]:
    """Every answer a child can type with the right digits in the wrong
    order, such as 24 for 42, smallest first. No typed answer starts
    with 0."""
    found = set()
    for first in TABLES:
        for second in TABLES:
            answer = str(first * second)
            for order in permutations(answer):
                typed = ''.join(order)
                if typed[0] != '0' and typed != answer:
                    found.add(int(typed))
    return sorted(found)


def _fillings(gaps: set[str], characters: Characters) -> list[dict]:
    uses_level = bool(gaps & {'wizard', 'baddie', 'baddies', 'turns_into'})
    uses_old = bool(gaps & {'old_wizard', 'old_baddies'})
    uses_fact = bool(gaps & {'fact', 'turned'})
    if gaps & {'friend_says', 'friend_a_kind'}:
        return [friend_gaps(friend) for friend in characters.friends]
    fillings = [{}]
    if uses_level and uses_old:
        fillings = [
            level_gaps(characters, table) | returning_gaps(characters, old)
            for table in TABLES
            for old in TABLES
            if old != table
        ]
    elif uses_level:
        fillings = [level_gaps(characters, table) for table in TABLES]
    elif uses_old:
        fillings = [returning_gaps(characters, old) for old in TABLES]
    if uses_fact:
        fillings = [
            filling
            | {
                'fact': scripts.fact(first, second),
                'turned': scripts.fact(second, first),
            }
            for filling in fillings
            for first in TABLES
            for second in TABLES
            if first != second
        ]
    if 'digits' in gaps:
        fillings = [
            filling | {'digits': scripts.digits(typed)}
            for filling in fillings
            for typed in swapped_answers()
        ]
    return fillings
