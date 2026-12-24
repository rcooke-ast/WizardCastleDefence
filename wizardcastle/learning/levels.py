"""Mixed battles, the end of a level, and when division opens.

- From level 3, about one battle in three is mixed, never the first
  battle of a level, and every level has at least one: a level's last
  battle is mixed if none has been yet.
- The returning table is the earlier table that needs the most practice
  on the heatmap. If two need it equally, the one that came back least
  recently returns.
- A level is ready to end after the battle in which every new fact has
  been taught and then answered in 2 later wand rounds, at least 10 of
  the 12 facts in the level's table are known, and no more than 5 facts
  are still being learned (RJC, Stage 2, Query 5). So that no child is
  ever stuck, a level ends anyway after 30 battles. The numbers are in
  config/tuning.toml.
- Division opens when all 78 places are remembered on a later day, or
  when a grown-up opens it.
"""

from datetime import date

from wizardcastle.config import Tuning
from wizardcastle.learning import spacing
from wizardcastle.learning.facts import Fact, first_level
from wizardcastle.learning.heatmap import Heatmap, Stage


def table_facts_known(table: int, heatmap: Heatmap) -> int:
    """How many of a table's 12 facts are known now."""
    places = {(min(table, n), max(table, n)) for n in range(1, 13)}
    return sum(heatmap.stage(place) >= Stage.KNOWN for place in places)


def is_ready_to_end(
    new_facts: list[Fact],
    heatmap: Heatmap,
    tuning: Tuning,
    table: int,
    battle: int = 1,
) -> bool:
    """Whether the level can end after battle number ``battle``."""
    if battle >= tuning.ends_anyway_after_battles:
        return True
    for fact in new_facts:
        record = heatmap.record(fact.place)
        if record.stage == Stage.NEW:
            return False
        if record.wand_rounds < tuning.wand_rounds_per_new_fact:
            return False
    return (
        table_facts_known(table, heatmap) >= tuning.facts_known_to_move_on
        and len(heatmap.still_learning()) <= tuning.most_still_learning
    )


def will_end_after_next_round(
    new_facts: list[Fact],
    heatmap: Heatmap,
    tuning: Tuning,
    table: int,
    battle: int = 1,
) -> bool:
    """Whether the next battle may well be the level's last.

    It is used to make sure every level has a mixed battle.
    """
    if battle >= tuning.ends_anyway_after_battles:
        return True
    for fact in new_facts:
        record = heatmap.record(fact.place)
        if record.stage == Stage.NEW:
            return False
        if record.wand_rounds < tuning.wand_rounds_per_new_fact - 1:
            return False
    return (
        table_facts_known(table, heatmap) >= tuning.facts_known_to_move_on
        and len(heatmap.still_learning()) <= tuning.most_still_learning
    )


def is_mixed(
    level: int,
    battle: int,
    mixed_so_far: int,
    will_be_last: bool,
    tuning: Tuning,
    struggling: bool = False,
) -> bool:
    """Whether battle number ``battle`` (from 1) of a level is mixed.

    ``struggling`` is true when an earlier table has facts still being
    learned: then its baddies come back (RJC, Stage 2, Query 4).
    """
    if level < tuning.mixed_from_level or battle == 1:
        return False
    if struggling:
        return True
    if battle % tuning.mixed_about_one_battle_in == 0:
        return True
    return will_be_last and mixed_so_far == 0


def struggling_tables(
    level: int, level_order: tuple[int, ...], heatmap: Heatmap, tuning: Tuning
) -> list[int]:
    """The earlier tables with enough facts still being learned to bring
    their baddies back."""
    learning = [
        place
        for place in heatmap.still_learning()
        if first_level(place, level_order) < level
    ]
    return [
        table
        for table in level_order[: level - 1]
        if sum(table in place for place in learning)
        >= tuning.bring_back_when_still_learning
    ]


def returning_table(
    level: int,
    level_order: tuple[int, ...],
    heatmap: Heatmap,
    last_returned: dict[int, int],
    round_number: int,
    today: date,
    tuning: Tuning,
    choose_from: list[int] | None = None,
) -> int:
    """The earlier table that needs the most practice (from
    ``choose_from``, if given)."""
    earlier = level_order[: level - 1]
    candidates = choose_from or earlier

    def key(table: int):
        need = spacing.table_need(heatmap, table, round_number, today, tuning)
        return (-need, last_returned.get(table, -1), earlier.index(table))

    return min(candidates, key=key)


def division_open(heatmap: Heatmap, opened_by_grown_up: bool) -> bool:
    if opened_by_grown_up:
        return True
    return all(
        record.stage == Stage.REMEMBERED for record in heatmap.records.values()
    )
