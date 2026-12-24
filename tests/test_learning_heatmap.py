"""Tests for the heatmap (Task 2) and spacing (Task 3)."""

from datetime import date, timedelta

from wizardcastle import config
from wizardcastle.learning import spacing
from wizardcastle.learning.facts import Fact
from wizardcastle.learning.heatmap import Heatmap, Record, Stage

TUNING = config.load_tuning()
DAY = date(2027, 1, 4)
FACT = Fact(6, 7)


def answer(
    heatmap, helped=False, round_number=1, today=DAY, wand=True, seconds=None
):
    heatmap.answered(
        FACT,
        helped=helped,
        round_number=round_number,
        today=today,
        in_wand_round=wand,
        seconds=seconds,
    )


def test_a_fact_moves_through_every_stage_and_back():
    heatmap = Heatmap()
    record = heatmap.record(FACT.place)
    assert record.stage == Stage.NEW
    heatmap.teach(FACT, 1, DAY)
    assert record.stage == Stage.TAUGHT and record.strength == 1
    answer(heatmap, helped=True)
    assert record.stage == Stage.LEARNING
    answer(heatmap)
    assert record.stage == Stage.KNOWN and record.strength == 2
    answer(heatmap)  # the same day: still known
    assert record.stage == Stage.KNOWN
    answer(heatmap, today=DAY + timedelta(days=1))
    assert record.stage == Stage.REMEMBERED
    answer(heatmap, helped=True, today=DAY + timedelta(days=2))
    assert record.stage == Stage.LEARNING and record.strength == 1
    # The spell book shows the best stage, which never goes down (Query
    # 2).
    assert record.best == Stage.REMEMBERED
    assert (record.with_help, record.without_help) == (2, 3)


def test_only_a_wand_round_makes_a_fact_known():
    heatmap = Heatmap()
    heatmap.teach(FACT, 1, DAY)
    answer(heatmap, wand=False)  # the third step of a shield spell
    assert heatmap.stage(FACT.place) == Stage.TAUGHT
    answer(heatmap, wand=True)
    assert heatmap.stage(FACT.place) == Stage.KNOWN


def test_answer_times_keep_the_last_ten_and_leave_out_long_pauses():
    heatmap = Heatmap()
    heatmap.teach(FACT, 1, DAY)
    for seconds in range(1, 13):
        answer(heatmap, seconds=seconds)
    answer(heatmap, seconds=45)  # over 30 seconds: left out
    answer(heatmap, helped=True, seconds=2)  # with help: left out
    answer(heatmap, wand=False, seconds=1)  # in a shield round: left out
    assert heatmap.record(FACT.place).times == list(range(3, 13))
    assert heatmap.average_time(FACT.place) == 7.5


def test_the_turn_around_hint():
    heatmap = Heatmap()
    assert not heatmap.turn_around_hint(Fact(6, 7))
    heatmap.teach(Fact(6, 7), 1, DAY)
    assert not heatmap.turn_around_hint(Fact(6, 7))  # seen this way round
    assert heatmap.turn_around_hint(Fact(7, 6))  # only the other way
    heatmap.answered(Fact(7, 6), False, 2, DAY, True)
    assert not heatmap.turn_around_hint(Fact(7, 6))  # now seen both ways
    assert not heatmap.turn_around_hint(Fact(4, 4))  # no turn-around


def test_the_heatmap_saves_and_loads():
    heatmap = Heatmap()
    heatmap.teach(FACT, 3, DAY)
    answer(heatmap, seconds=4.25)
    loaded = Heatmap.from_dict(heatmap.to_dict())
    assert loaded.record(FACT.place) == heatmap.record(FACT.place)
    assert loaded.stage((1, 1)) == Stage.NEW
    assert list(heatmap.to_dict()) == ['6x7']  # untouched places are left out


def due_after(record, rounds=0, days=0):
    return spacing.is_due(
        record, record.last_round + rounds, DAY + timedelta(days=days), TUNING
    )


def record_with(strength, stage=Stage.KNOWN, times=()):
    return Record(
        stage=stage,
        strength=strength,
        last_round=10,
        last_date=DAY.isoformat(),
        times=list(times),
    )


def test_gaps_grow_as_a_fact_gets_stronger():
    gaps = []
    for strength in range(1, 6):
        record = record_with(strength)
        rounds = next(r for r in range(0, 50) if due_after(record, r, 30))
        days = next(d for d in range(0, 50) if due_after(record, 50, d))
        gaps.append((rounds, days))
    assert gaps == list(zip(TUNING.review_round_gaps, TUNING.review_day_gaps))
    assert gaps == sorted(gaps)


def test_help_brings_a_fact_back_sooner():
    heatmap = Heatmap()
    heatmap.teach(FACT, 1, DAY)
    for round_number in range(2, 6):
        answer(heatmap, round_number=round_number)
    strong = heatmap.record(FACT.place)
    assert not spacing.is_due(strong, 6, DAY, TUNING)
    answer(heatmap, helped=True, round_number=6)
    assert spacing.is_due(heatmap.record(FACT.place), 7, DAY, TUNING)


def test_a_slow_confident_fact_comes_back_sooner():
    quick = record_with(5, times=[3, 4, 3])
    slow = record_with(5, times=[8, 9, 7])
    unsure = record_with(2, times=[8, 9, 7])  # not yet confident: no change
    assert not spacing.is_slow(quick, TUNING)
    assert spacing.is_slow(slow, TUNING)
    assert not spacing.is_slow(unsure, TUNING)
    assert spacing.spacing_strength(slow, TUNING) == TUNING.speed_from_strength
    assert due_after(slow, rounds=8, days=1)
    assert not due_after(quick, rounds=8, days=1)
    # Speed never changes the stage.
    assert slow.stage == Stage.KNOWN
    assert spacing.need(slow, 11, DAY, TUNING) > spacing.need(
        quick, 11, DAY, TUNING
    )
