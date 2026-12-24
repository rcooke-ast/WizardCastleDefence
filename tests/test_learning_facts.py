"""Tests for the facts and each level's facts (Stage 2, Task 1)."""

import pytest

from wizardcastle import config
from wizardcastle.learning import facts
from wizardcastle.learning.facts import Fact

ORDER = config.load_tuning().level_order
# The table in gameplay.md ("Order"): new facts in each level, in order.
NEW_FACTS = [12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]


def test_there_are_78_places_for_144_facts():
    places = facts.all_places()
    assert len(places) == 78
    every_fact = [Fact(a, b) for a in facts.TABLES for b in facts.TABLES]
    assert len(every_fact) == 144
    assert {fact.place for fact in every_fact} == set(places)


def test_a_fact_and_its_turn_around_share_a_place():
    assert Fact(6, 7).place == Fact(7, 6).place == (6, 7)
    assert Fact(6, 7).answer == 42
    assert Fact(6, 7).turned_around() == Fact(7, 6)
    assert str(Fact(6, 7)) == '6 × 7'


@pytest.mark.parametrize('level', range(1, 13))
def test_each_level_has_the_new_facts_gameplay_md_says(level):
    new, known = facts.level_facts(level, ORDER)
    assert len(new) == NEW_FACTS[level - 1]
    assert len(new) + len(known) == 12
    table = ORDER[level - 1]
    # Every fact is written with the level's table first (Query 1).
    assert all(fact.first == table for fact in new + known)


def test_every_place_is_new_in_exactly_one_level():
    seen = []
    for level in range(1, 13):
        seen += [fact.place for fact in facts.level_facts(level, ORDER)[0]]
    assert sorted(seen) == sorted(facts.all_places())


def test_known_facts_were_new_in_an_earlier_level():
    # In the 7s level (level 11), 7 × 6 is already known from the 6s.
    new, known = facts.level_facts(11, ORDER)
    assert Fact(7, 6) in known
    assert [f.second for f in new] == [7, 12]
    assert facts.first_level((6, 7), ORDER) == 10


def test_look_alikes():
    assert facts.look_alike(24, 42)
    assert facts.look_alike(132, 123)
    assert not facts.look_alike(24, 24)
    assert not facts.look_alike(7, 7)
    assert not facts.look_alike(24, 25)
    # 6 × 4 = 24 and 6 × 7 = 42 look alike (gameplay.md).
    assert (6, 7) in facts.LOOK_ALIKES[(4, 6)]
    assert (4, 6) in facts.LOOK_ALIKES[(6, 7)]
    # Facts with the same answer are not look-alikes.
    assert (3, 8) not in facts.LOOK_ALIKES[(4, 6)]
    assert all(place not in near for place, near in facts.LOOK_ALIKES.items())
