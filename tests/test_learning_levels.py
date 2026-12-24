"""Tests for mixed battles, ending a level, and division (Task 7)."""

from datetime import date

import pytest

from wizardcastle import config
from wizardcastle.learning import levels
from wizardcastle.learning.facts import all_places, level_facts
from wizardcastle.learning.heatmap import Heatmap, Stage

TUNING = config.load_tuning()
DAY = date(2027, 1, 4)


@pytest.mark.parametrize('level', range(1, 13))
def test_the_mixed_battle_rule_for_every_level(level):
    mixed = []
    for battles in range(2, 9):  # levels of every length
        count = 0
        pattern = []
        for battle in range(1, battles + 1):
            is_mixed = levels.is_mixed(
                level, battle, count, battle == battles, TUNING
            )
            pattern.append(is_mixed)
            count += is_mixed
        mixed.append(pattern)
        assert not pattern[0]  # never the first battle
        if level >= TUNING.mixed_from_level:
            assert any(pattern)  # at least one in every level
            assert sum(pattern) <= max(1, battles // 3)  # about 1 in 3
        else:
            assert not any(pattern)


def heatmap_with_tables(tables, strength):
    heatmap = Heatmap()
    for place in all_places():
        if set(place) & set(tables):
            record = heatmap.record(place)
            record.stage = Stage.KNOWN
            record.strength = strength
            record.last_round, record.last_date = 1, DAY.isoformat()
    return heatmap


def test_the_returning_table_needs_the_most_practice():
    heatmap = heatmap_with_tables((1, 2, 10, 5), strength=5)
    for n in range(1, 13):
        heatmap.record((min(2, n), max(2, n))).strength = 1
    order = TUNING.level_order
    assert levels.returning_table(5, order, heatmap, {}, 5, DAY, TUNING) == 2


def test_equal_tables_take_turns():
    heatmap = heatmap_with_tables((1, 2, 10), strength=3)
    order = TUNING.level_order
    first = levels.returning_table(4, order, heatmap, {}, 5, DAY, TUNING)
    second = levels.returning_table(
        4, order, heatmap, {first: 5}, 6, DAY, TUNING
    )
    assert first != second


def ready_heatmap(level, known=12, learning=0, wand_rounds=2):
    """A heatmap where a level's new facts are taught, with ``known`` of
    the table's 12 facts known and ``learning`` facts still learning."""
    order = TUNING.level_order
    table = order[level - 1]
    heatmap = Heatmap()
    for earlier in range(1, level + 1):
        for fact in level_facts(earlier, order)[0]:
            record = heatmap.record(fact.place)
            record.stage, record.strength = Stage.KNOWN, 3
            record.wand_rounds = wand_rounds
    table_places = [(min(table, n), max(table, n)) for n in range(1, 13)]
    for place in table_places[known:]:
        heatmap.record(place).stage = Stage.LEARNING
    others = [p for p in all_places() if table not in p]
    for place in others[:learning]:
        heatmap.record(place).stage = Stage.LEARNING
    return heatmap


def test_a_level_ends_when_ten_of_its_twelve_facts_are_known():
    level = 2
    table = TUNING.level_order[level - 1]
    new = level_facts(level, TUNING.level_order)[0]

    def ready(heatmap, battle=5):
        return levels.is_ready_to_end(new, heatmap, TUNING, table, battle)

    assert ready(ready_heatmap(level, known=12))
    assert ready(ready_heatmap(level, known=10))
    assert not ready(ready_heatmap(level, known=9))
    # No more than 5 facts still being learned, in any table.
    assert ready(ready_heatmap(level, known=12, learning=5))
    assert not ready(ready_heatmap(level, known=12, learning=6))
    # Every new fact needs its 2 wand rounds first.
    assert not ready(ready_heatmap(level, known=12, wand_rounds=1))
    assert levels.will_end_after_next_round(
        new, ready_heatmap(level, known=12, wand_rounds=1), TUNING, table, 5
    )
    # A new fact not yet taught keeps the level going.
    heatmap = ready_heatmap(level, known=12)
    heatmap.record(new[-1].place).stage = Stage.NEW
    assert not ready(heatmap)


def test_a_level_ends_anyway_so_no_child_is_stuck():
    level = 2
    table = TUNING.level_order[level - 1]
    new = level_facts(level, TUNING.level_order)[0]
    stuck = Heatmap()
    last = TUNING.ends_anyway_after_battles
    assert not levels.is_ready_to_end(new, stuck, TUNING, table, last - 1)
    assert levels.is_ready_to_end(new, stuck, TUNING, table, last)


def test_division_opens_when_everything_is_remembered_or_a_grown_up_says():
    heatmap = Heatmap()
    assert not levels.division_open(heatmap, False)
    assert levels.division_open(heatmap, True)
    for record in heatmap.records.values():
        record.stage = Stage.REMEMBERED
    assert levels.division_open(heatmap, False)
    heatmap.record((7, 8)).stage = Stage.KNOWN
    assert not levels.division_open(heatmap, False)


def test_a_struggling_earlier_table_comes_back():
    order = TUNING.level_order
    heatmap = heatmap_with_tables((1, 2, 10, 5), strength=4)
    assert levels.struggling_tables(5, order, heatmap, TUNING) == []

    def learning(place):
        record = heatmap.record(place)
        record.stage, record.strength = Stage.LEARNING, 1

    # This level's own facts (the 3s, level 5) don't count.
    learning((3, 3))
    learning((3, 4))
    assert levels.struggling_tables(5, order, heatmap, TUNING) == []
    # One 2s fact is not enough; two are.
    learning((2, 7))
    assert levels.struggling_tables(5, order, heatmap, TUNING) == []
    learning((2, 9))
    struggling = levels.struggling_tables(5, order, heatmap, TUNING)
    assert struggling == [2]
    # "Oh no, the trolls are coming back!": the battle is mixed, even if
    # it isn't one of the usual mixed battles, but never the first.
    assert levels.is_mixed(5, 2, 0, False, TUNING, struggling=True)
    assert not levels.is_mixed(5, 1, 0, False, TUNING, struggling=True)
    returning = levels.returning_table(
        5, order, heatmap, {}, 5, DAY, TUNING, choose_from=struggling
    )
    assert returning == 2
