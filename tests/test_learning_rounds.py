"""Tests for choosing shield rounds and wand rounds (Tasks 4 and 5)."""

import random
from datetime import date

from wizardcastle import config
from wizardcastle.learning.facts import LOOK_ALIKES, Fact, level_facts
from wizardcastle.learning.heatmap import Heatmap, Stage
from wizardcastle.learning.rounds import (
    Question,
    RoundContext,
    choose_shield_round,
    choose_wand_round,
)

TUNING = config.load_tuning()
DAY = date(2027, 1, 4)


def context(level=1, heatmap=None, **changes):
    order = TUNING.level_order
    values = dict(
        heatmap=heatmap or Heatmap(),
        tuning=TUNING,
        level=level,
        table=order[level - 1],
        level_new_facts=level_facts(level, order)[0],
        round_number=10,
        today=DAY,
        rng=random.Random(4),
    )
    values.update(changes)
    return RoundContext(**values)


def learned(heatmap, places, stage=Stage.KNOWN, strength=3):
    for place in places:
        record = heatmap.record(place)
        record.stage, record.best, record.strength = stage, stage, strength
        record.last_round, record.last_date = 1, DAY.isoformat()
        record.taught_round = 1
        record.seen_small_first = True


def level_one_known(heatmap):
    learned(heatmap, [(1, n) for n in range(1, 13)])
    for place in [(1, n) for n in range(1, 13)]:
        heatmap.record(place).wand_rounds = 2


def test_a_first_ever_round_teaches_four_new_facts():
    spells = choose_shield_round(context(level=1, first_of_session=True))
    assert [q.fact for q in spells] == [Fact(1, n) for n in (1, 2, 3, 4)]
    assert all(q.new for q in spells)


def test_the_first_spell_of_a_session_is_known():
    heatmap = Heatmap()
    level_one_known(heatmap)
    spells = choose_shield_round(
        context(level=2, heatmap=heatmap, first_of_session=True)
    )
    assert heatmap.stage(spells[0].fact.place) >= Stage.KNOWN
    assert len(spells) == TUNING.shield_spells
    # Then up to 2 new facts, then review.
    assert sum(q.new for q in spells) == 2


def test_later_levels_teach_two_new_facts_at_most():
    heatmap = Heatmap()
    level_one_known(heatmap)
    spells = choose_shield_round(context(level=2, heatmap=heatmap))
    new = [q for q in spells if q.new]
    assert [q.fact for q in new] == [Fact(2, 2), Fact(2, 3)]


def test_facts_that_needed_help_come_before_taught_and_known_facts():
    heatmap = Heatmap()
    level_one_known(heatmap)
    learned(heatmap, [(2, 2)], stage=Stage.TAUGHT, strength=1)
    learned(heatmap, [(2, 3)], stage=Stage.LEARNING, strength=1)
    heatmap.record((2, 3)).help_round = 9
    spells = choose_shield_round(context(level=2, heatmap=heatmap))
    review = [q.fact.place for q in spells if not q.new]
    assert review[:2] == [(2, 3), (2, 2)]


def test_look_alikes_are_not_taught_in_the_same_round_or_the_one_after():
    # In the 3s (level 5), 3 × 4 = 12 and 3 × 7 = 21 look alike.
    heatmap = Heatmap()
    for level in range(1, 5):
        learned(
            heatmap,
            [f.place for f in level_facts(level, TUNING.level_order)[0]],
        )
    learned(heatmap, [(3, 3), (3, 4)], stage=Stage.TAUGHT, strength=1)
    spells = choose_shield_round(
        context(level=5, heatmap=heatmap, previous_new=((3, 3), (3, 4)))
    )
    new = [q.fact for q in spells if q.new]
    assert Fact(3, 7) not in new
    assert new == [Fact(3, 6), Fact(3, 8)]
    for question in new:
        for other in new:
            assert other.place not in LOOK_ALIKES[question.place]


def test_before_a_mixed_battle_review_comes_from_the_returning_table():
    heatmap = Heatmap()
    for level in range(1, 4):
        learned(
            heatmap,
            [f.place for f in level_facts(level, TUNING.level_order)[0]],
        )
    spells = choose_shield_round(
        context(level=4, heatmap=heatmap, returning_table=2)
    )
    for question in spells:
        assert question.new or 2 in question.fact.place


def test_facts_are_written_with_the_level_table_first_and_mixed_later():
    ctx = context(level=10)  # the 6s
    assert ctx.written((6, 7)) == Fact(6, 7)
    assert ctx.written((2, 6)) == Fact(6, 2)
    ways = [ctx.written((3, 4)) for _ in range(400)]
    small_first = ways.count(Fact(3, 4)) / len(ways)
    assert 0.4 < small_first < 0.6  # about half the time each way


def test_a_wand_round_asks_the_shield_facts_again_in_a_new_order():
    heatmap = Heatmap()
    level_one_known(heatmap)
    ctx = context(level=2, heatmap=heatmap)
    shield = choose_shield_round(ctx)
    for question in shield:
        if question.new:
            heatmap.teach(question.fact, 10, DAY)
    earlier = [Question(Fact(1, 11)), Question(Fact(1, 12))]
    wand = choose_wand_round(ctx, shield, earlier)
    assert len(wand) == TUNING.wand_questions
    facts = [q.fact for q in wand]
    for question in shield:
        assert question.fact in facts  # the same way round
    assert Fact(1, 11) in facts and Fact(1, 12) in facts
    shield_order = [q.fact for q in shield]
    assert [f for f in facts if f in shield_order] != shield_order
    assert not any(q.new for q in wand)
    assert all(heatmap.stage(f.place) != Stage.NEW for f in facts)


def test_facts_that_need_practice_fill_a_gap_in_the_wand_round():
    heatmap = Heatmap()
    level_one_known(heatmap)
    learned(heatmap, [(1, 5)], stage=Stage.LEARNING, strength=1)
    ctx = context(level=2, heatmap=heatmap)
    shield = [Question(Fact(1, n)) for n in (1, 2, 3, 4)]
    wand = choose_wand_round(ctx, shield, [])
    assert len(wand) == 6
    # Either way round: it isn't from this level's table.
    assert (1, 5) in [q.fact.place for q in wand]


def test_the_hint_is_marked_when_only_the_turn_around_was_seen():
    heatmap = Heatmap()
    level_one_known(heatmap)
    heatmap.teach(Fact(2, 2), 1, DAY)
    # In the 2s level, 2 × 1 is written table first; 1 × 2 has been
    # seen.
    ctx = context(level=2, heatmap=heatmap)
    hinted = [q for q in choose_shield_round(ctx) if q.fact == Fact(2, 1)]
    for question in hinted:
        assert question.hint


def still_learning(heatmap, count):
    """Make ``count`` level-1 facts still learning (needing help)."""
    places = [(1, n) for n in range(1, count + 1)]
    learned(heatmap, places, stage=Stage.LEARNING, strength=1)
    for place in places:
        heatmap.record(place).help_round = 9


def test_no_new_facts_while_five_are_still_being_learned():
    heatmap = Heatmap()
    level_one_known(heatmap)
    still_learning(heatmap, 5)
    spells = choose_shield_round(context(level=2, heatmap=heatmap))
    assert not any(q.new for q in spells)
    # The round practises the facts still being learned instead.
    assert all(heatmap.stage(q.fact.place) == Stage.LEARNING for q in spells)


def test_new_facts_never_take_it_past_five():
    heatmap = Heatmap()
    level_one_known(heatmap)
    still_learning(heatmap, 4)
    spells = choose_shield_round(context(level=2, heatmap=heatmap))
    assert sum(q.new for q in spells) == 1
    still_learning(heatmap, 3)
    for n in (4, 5):
        heatmap.record((1, n)).stage = Stage.KNOWN
    spells = choose_shield_round(context(level=2, heatmap=heatmap))
    assert sum(q.new for q in spells) == 2


def test_one_new_fact_anyway_so_no_child_is_stuck():
    heatmap = Heatmap()
    level_one_known(heatmap)
    still_learning(heatmap, 8)
    waited = TUNING.one_new_fact_after_rounds
    stuck = choose_shield_round(
        context(level=2, heatmap=heatmap, rounds_without_new=waited - 1)
    )
    assert not any(q.new for q in stuck)
    moving = choose_shield_round(
        context(level=2, heatmap=heatmap, rounds_without_new=waited)
    )
    assert sum(q.new for q in moving) == 1
