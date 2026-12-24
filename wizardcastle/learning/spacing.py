"""When a fact comes back, and how much it needs practice.

Facts come back after longer and longer gaps as they get stronger, and
sooner after help (gameplay.md). A fact is due once at least a set
number of rounds and a set number of days have passed since it was last
asked, both set by its strength in config/tuning.toml ([review]).

Answer speed (RJC, Stage 2, Query 3): once a fact is known and strong
enough, a slow average time brings it back as if it were less strong,
until it is quicker than the target. It never changes the fact's stage.
"""

from datetime import date

from wizardcastle.config import Tuning
from wizardcastle.learning.heatmap import Heatmap, Record, Stage


def is_slow(record: Record, tuning: Tuning) -> bool:
    """Whether a confidently known fact is slower than the target."""
    if record.stage < Stage.KNOWN:
        return False
    if record.strength < tuning.speed_from_strength or not record.times:
        return False
    average = sum(record.times) / len(record.times)
    return average > tuning.speed_target_seconds


def spacing_strength(record: Record, tuning: Tuning) -> int:
    """The strength used for spacing.

    A slow fact is spaced as if it were no stronger than the strength
    from which speed counts.
    """
    if is_slow(record, tuning):
        return min(record.strength, tuning.speed_from_strength)
    return record.strength


def is_due(
    record: Record, round_number: int, today: date, tuning: Tuning
) -> bool:
    """Whether a taught fact is ready to come back."""
    if record.stage == Stage.NEW or record.last_round is None:
        return False
    strength = max(spacing_strength(record, tuning), 1)
    rounds = round_number - record.last_round
    days = (today - date.fromisoformat(record.last_date)).days
    return (
        rounds >= tuning.review_round_gaps[strength - 1]
        and days >= tuning.review_day_gaps[strength - 1]
    )


def need(
    record: Record, round_number: int, today: date, tuning: Tuning
) -> float:
    """How much a taught fact needs practice: higher means more."""
    score = 6 - max(spacing_strength(record, tuning), 1)
    if record.stage == Stage.LEARNING:
        score += 2
    if is_due(record, round_number, today, tuning):
        score += 1
    if is_slow(record, tuning):
        score += 0.5
    return score


def table_need(
    heatmap: Heatmap,
    table: int,
    round_number: int,
    today: date,
    tuning: Tuning,
) -> float:
    """How much a whole times table needs practice: the average need of
    its taught places."""
    places = {(min(table, n), max(table, n)) for n in range(1, 13)}
    scores = [
        need(heatmap.record(place), round_number, today, tuning)
        for place in places
        if heatmap.stage(place) != Stage.NEW
    ]
    return sum(scores) / len(scores) if scores else 0.0
