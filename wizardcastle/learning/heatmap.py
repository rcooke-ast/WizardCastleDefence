"""The heatmap: what a child has learned, one record for each place.

Each place moves through five stages (gameplay.md, "How questions are
chosen"): new, taught (seen in a shield round), learning (answered with
help), known (answered without help in a wand round), and remembered
(known, and answered without help again on a later day).

Each record also keeps:
- the best stage it has ever reached, which the spell book shows, so a
  lit fact never goes out (RJC, Stage 2, Query 2);
- how strong it is now (1 to 5), which only chooses questions;
- the times of its last answers without help (Queries 2 and 3);
- which way round it has been seen, for the turn-around hint (Query 1).
"""

from dataclasses import asdict, dataclass, field
from datetime import date
from enum import IntEnum

from wizardcastle.learning.facts import Fact, Place, all_places

STRONGEST = 5


class Stage(IntEnum):
    NEW = 0
    TAUGHT = 1
    LEARNING = 2
    KNOWN = 3
    REMEMBERED = 4


@dataclass
class Record:
    """Everything the heatmap knows about one place."""

    stage: Stage = Stage.NEW
    best: Stage = Stage.NEW
    strength: int = 0  # 0 until taught, then 1 (weakest) to 5
    taught_round: int | None = None
    help_round: int | None = None  # the last round help was used
    last_round: int | None = None  # the last round it was asked in
    last_date: str | None = None  # the last day it was asked
    known_date: str | None = None  # the day it last became known
    with_help: int = 0
    without_help: int = 0
    wand_rounds: int = 0  # wand rounds it was asked in, once taught
    times: list[float] = field(default_factory=list)  # newest last
    seen_small_first: bool = False  # seen written as 3 × 4
    seen_large_first: bool = False  # seen written as 4 × 3

    def to_dict(self) -> dict:
        data = asdict(self)
        data['stage'] = self.stage.name.lower()
        data['best'] = self.best.name.lower()
        return data

    @classmethod
    def from_dict(cls, data: dict) -> 'Record':
        record = cls()
        for name, value in data.items():
            if name in ('stage', 'best'):
                value = Stage[str(value).upper()]
            if hasattr(record, name):
                setattr(record, name, value)
        return record


class Heatmap:
    """The records for all 78 places."""

    def __init__(self, records: dict[Place, Record] | None = None):
        self.records = {place: Record() for place in all_places()}
        if records:
            self.records.update(records)

    def record(self, place: Place) -> Record:
        return self.records[place]

    def stage(self, place: Place) -> Stage:
        return self.records[place].stage

    def still_learning(self) -> list[Place]:
        """The places still being learned: taught, but not yet answered
        without help, or needing help last time."""
        return [
            place
            for place, record in self.records.items()
            if record.stage in (Stage.TAUGHT, Stage.LEARNING)
        ]

    # --- Seeing a fact either way round
    # ---------------------------------

    def has_seen(self, fact: Fact) -> bool:
        record = self.records[fact.place]
        if fact.first <= fact.second:
            return record.seen_small_first
        return record.seen_large_first

    def turn_around_hint(self, fact: Fact) -> bool:
        """Whether the friend should give the turn-around hint.

        The hint is "6 × 7 is the same as 7 × 6, and you've seen that
        one before!" It is given when this way round is new to the
        child, but the other way round is not (Query 1).
        """
        if fact.first == fact.second:
            return False
        return not self.has_seen(fact) and self.has_seen(fact.turned_around())

    def _mark_seen(self, fact: Fact) -> None:
        record = self.records[fact.place]
        if fact.first <= fact.second:
            record.seen_small_first = True
        if fact.first >= fact.second:
            record.seen_large_first = True

    # --- Learning
    # ---------------------------------------------------------

    def teach(self, fact: Fact, round_number: int, today: date) -> None:
        """A new fact has finished its shield spell."""
        record = self.records[fact.place]
        if record.stage == Stage.NEW:
            record.stage = Stage.TAUGHT
            record.strength = 1
            record.taught_round = round_number
        self._asked(record, fact, round_number, today)

    def answered(
        self,
        fact: Fact,
        helped: bool,
        round_number: int,
        today: date,
        in_wand_round: bool,
        seconds: float | None = None,
        longest_seconds: float = 30,
        times_kept: int = 10,
    ) -> None:
        """Record one finished question (every question ends right).

        ``helped`` is true if Help was used, or if the child slipped on
        the third step of a shield spell. A swapped-digit answer that
        the child corrected is not help. Only a wand round, from memory,
        can make a fact known, because in a shield round the answer was
        showing a moment before.
        """
        record = self.records[fact.place]
        if record.stage == Stage.NEW:
            # It was asked before being taught: count it as taught now.
            record.stage = Stage.TAUGHT
            record.strength = 1
            record.taught_round = round_number
        if helped:
            record.with_help += 1
            record.help_round = round_number
            record.strength = 1
            record.stage = Stage.LEARNING
        else:
            record.without_help += 1
            if in_wand_round:
                self._remembered_without_help(record, today)
                # Only wand rounds give a fair time: in a shield round
                # the answer was showing a moment before.
                if seconds is not None and seconds <= longest_seconds:
                    record.times = (record.times + [round(seconds, 2)])[
                        -times_kept:
                    ]
        if in_wand_round:
            record.wand_rounds += 1
        self._asked(record, fact, round_number, today)

    @staticmethod
    def _remembered_without_help(record: Record, today: date) -> None:
        record.strength = min(STRONGEST, record.strength + 1)
        if record.stage in (Stage.TAUGHT, Stage.LEARNING):
            record.stage = Stage.KNOWN
            record.known_date = today.isoformat()
        elif (
            record.stage == Stage.KNOWN
            and record.known_date is not None
            and today.isoformat() > record.known_date
        ):
            record.stage = Stage.REMEMBERED

    def _asked(
        self, record: Record, fact: Fact, round_number: int, today: date
    ) -> None:
        record.last_round = round_number
        record.last_date = today.isoformat()
        record.best = max(record.best, record.stage)
        self._mark_seen(fact)

    # --- For the grown-ups area and for choosing questions
    # ---------------

    def average_time(self, place: Place) -> float | None:
        """The average time of a place's latest answers without help."""
        times = self.records[place].times
        return sum(times) / len(times) if times else None

    def to_dict(self) -> dict:
        return {
            f'{a}x{b}': record.to_dict()
            for (a, b), record in self.records.items()
            if record != Record()
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Heatmap':
        records = {}
        for key, value in (data or {}).items():
            a, b = (int(number) for number in key.split('x'))
            records[(min(a, b), max(a, b))] = Record.from_dict(value)
        return cls(records)
