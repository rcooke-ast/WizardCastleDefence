"""Choosing the facts for a shield round and a wand round.

The rules are gameplay.md's ("How questions are chosen"):

- A shield round has 4 spells. The first spell of a session is a known
  fact, when there is one. Then come up to 2 new facts (4 in the first
  level), then facts that needed help recently, then facts taught
  recently, then known facts. Look-alike facts are never taught in the
  same shield round or the one after. Before a mixed battle, the spells
  that are not new facts come from the returning wizard's table.
- A wand round has 6 questions: the shield round's facts again, in a new
  order, plus the new facts from the shield round before that, with
  facts that need practice filling any gap. It never asks a new fact.

Which way round a fact is written (RJC, Stage 2, Query 1): with the
level's table first in its own level, and either way round, about half
the time each, when it comes back later.
"""

import random
from dataclasses import dataclass
from datetime import date

from wizardcastle.config import Tuning
from wizardcastle.learning import spacing
from wizardcastle.learning.facts import LOOK_ALIKES, Fact, Place
from wizardcastle.learning.heatmap import Heatmap, Stage


@dataclass(frozen=True)
class Question:
    """One shield spell or wand question, as the child will see it."""

    fact: Fact
    new: bool = False  # a new fact, being taught in this shield spell
    hint: bool = False  # the friend gives the turn-around hint (Query 1)

    def to_list(self) -> list:
        return [self.fact.first, self.fact.second, self.new, self.hint]

    @classmethod
    def from_list(cls, data: list) -> 'Question':
        first, second, new, hint = data
        return cls(Fact(first, second), bool(new), bool(hint))


@dataclass
class RoundContext:
    """What choosing a round depends on."""

    heatmap: Heatmap
    tuning: Tuning
    level: int
    table: int
    level_new_facts: list[Fact]  # facts to teach, in order
    round_number: int
    today: date
    rng: random.Random
    first_of_session: bool = False
    returning_table: int | None = None  # set before a mixed battle
    previous_new: tuple[Place, ...] = ()  # taught in the last shield round
    rounds_without_new: int = 0  # shield rounds in a row with no new fact

    def written(self, place: Place) -> Fact:
        """The way round a place is asked (Query 1)."""
        small, large = place
        if self.table in place:
            other = large if small == self.table else small
            return Fact(self.table, other)
        if self.rng.random() < 0.5:
            return Fact(small, large)
        return Fact(large, small)

    def needs_wand_rounds(self, place: Place) -> bool:
        """Whether one of this level's new facts still needs wand rounds
        before the level can end."""
        record = self.heatmap.record(place)
        return (
            place in {fact.place for fact in self.level_new_facts}
            and record.stage != Stage.NEW
            and record.wand_rounds < self.tuning.wand_rounds_per_new_fact
        )


def _question(context: RoundContext, fact: Fact, new: bool) -> Question:
    return Question(fact, new, context.heatmap.turn_around_hint(fact))


def _review_places(context: RoundContext) -> list[Place]:
    """Taught places that may be reviewed in this round."""
    places = [
        place
        for place, record in context.heatmap.records.items()
        if record.stage != Stage.NEW
    ]
    if context.returning_table is not None:
        places = [p for p in places if context.returning_table in p]
    return places


def new_fact_limit(context: RoundContext) -> int:
    """How many new facts this shield round may teach.

    Up to 2 (4 in the first level), but none while the child is still
    learning 5 or more facts, and never so many that more than 5 are
    being learned at once (RJC, Stage 2, Query 4). So that no child is
    ever stuck, one new fact is taught anyway after 3 shield rounds in a
    row with none. The numbers are in config/tuning.toml.
    """
    tuning = context.tuning
    usual = (
        tuning.shield_new_facts_first_level
        if context.level == 1
        else tuning.shield_new_facts
    )
    learning = len(context.heatmap.still_learning())
    room = max(0, tuning.most_still_learning - learning)
    if room == 0 and (
        context.rounds_without_new >= tuning.one_new_fact_after_rounds
    ):
        room = 1
    return min(usual, room)


def choose_shield_round(context: RoundContext) -> list[Question]:
    heatmap, tuning = context.heatmap, context.tuning
    total = tuning.shield_spells
    chosen: list[Place] = []

    # 1. The first spell of a session is a known fact, when there is
    #    one, so the first thing the child does is succeed.
    if context.first_of_session:
        known = [
            p
            for p in _review_places(context)
            if heatmap.stage(p) >= Stage.KNOWN
        ]
        if known:
            context.rng.shuffle(known)
            known.sort(key=lambda p: -heatmap.record(p).strength)
            chosen.append(known[0])

    # 2. New facts, in order, keeping look-alikes apart.
    limit = new_fact_limit(context)
    new_places = _choose_new(context, limit, total - len(chosen))
    chosen.extend(new_places)

    # 3. Then facts that needed help recently, facts taught recently,
    #    and known facts.
    for place in _fill_order(context, new_places):
        if len(chosen) == total:
            break
        if place not in chosen:
            chosen.append(place)

    # 4. At the very start there may not be enough facts to review:
    #    then any taught fact, and only then a new fact.
    if len(chosen) < total:
        others = [
            p
            for p, r in heatmap.records.items()
            if r.stage != Stage.NEW and p not in chosen
        ]
        others.sort(
            key=lambda p: (
                -spacing.need(
                    heatmap.record(p),
                    context.round_number,
                    context.today,
                    tuning,
                )
            )
        )
        chosen.extend(others[: total - len(chosen)])
    if len(chosen) < total:
        chosen.extend(_choose_new(context, total, total - len(chosen), chosen))

    return [
        _question(context, context.written(p), heatmap.stage(p) == Stage.NEW)
        for p in chosen
    ]


def _choose_new(
    context: RoundContext,
    limit: int,
    room: int,
    already: list[Place] = (),
) -> list[Place]:
    blocked = set()
    for place in context.previous_new:
        blocked |= LOOK_ALIKES[place]
    chosen: list[Place] = []
    for fact in context.level_new_facts:
        if len(chosen) >= min(limit, room):
            break
        place = fact.place
        if context.heatmap.stage(place) != Stage.NEW or place in already:
            continue
        if place in blocked or any(p in LOOK_ALIKES[place] for p in chosen):
            continue
        chosen.append(place)
    return chosen


def _fill_order(context: RoundContext, new_places: list[Place]) -> list[Place]:
    """Review places in the order gameplay.md gives, best first."""
    heatmap, tuning = context.heatmap, context.tuning
    look_alikes = set()
    for place in new_places:
        look_alikes |= LOOK_ALIKES[place]

    def key(place: Place):
        record = heatmap.record(place)
        if record.stage == Stage.LEARNING:
            group, recent = 0, -(record.help_round or 0)
        elif record.stage == Stage.TAUGHT or context.needs_wand_rounds(place):
            group = 1 if context.needs_wand_rounds(place) else 2
            recent = -(record.taught_round or 0)
        else:
            group = (
                3
                if spacing.is_due(
                    record, context.round_number, context.today, tuning
                )
                else 4
            )
            recent = -spacing.need(
                record, context.round_number, context.today, tuning
            )
        # Facts that look like this round's new facts go last.
        return (place in look_alikes, group, recent, context.rng.random())

    return sorted(_review_places(context), key=key)


def choose_wand_round(
    context: RoundContext,
    shield: list[Question],
    earlier_new: list[Question],
) -> list[Question]:
    """The shield round's facts again, in a new order, and more.

    The other questions are the new facts from the shield round before
    that (``earlier_new``), then facts that need practice.
    """
    heatmap, tuning = context.heatmap, context.tuning
    total = tuning.wand_questions
    # The shield round's facts keep the way round they were just seen.
    questions = [_question(context, q.fact, False) for q in shield]
    places = {q.fact.place for q in questions}

    extras = sorted(
        earlier_new, key=lambda q: heatmap.record(q.fact.place).wand_rounds
    )
    for question in extras:
        if len(questions) == total:
            break
        if question.fact.place not in places:
            questions.append(_question(context, question.fact, False))
            places.add(question.fact.place)

    # Facts that need practice fill any gap: first this level's new
    # facts that still need wand rounds, then the facts that need it
    # most.
    candidates = [
        p
        for p, record in heatmap.records.items()
        if record.stage != Stage.NEW and p not in places
    ]
    candidates.sort(
        key=lambda p: (
            not context.needs_wand_rounds(p),
            -spacing.need(
                heatmap.record(p), context.round_number, context.today, tuning
            ),
            context.rng.random(),
        )
    )
    for place in candidates[: total - len(questions)]:
        questions.append(_question(context, context.written(place), False))

    # At the very start of the game there may be too few facts taught:
    # then some of this round's facts are asked a second time.
    repeats = list(shield)
    while len(questions) < total and repeats:
        questions.append(_question(context, repeats.pop(0).fact, False))

    return _new_order(questions, shield, context.rng)


def _new_order(
    questions: list[Question], shield: list[Question], rng: random.Random
) -> list[Question]:
    """Shuffle, so the shield round's facts come in a new order, and the
    same fact is never asked twice in a row."""
    shield_order = [q.fact for q in shield]
    for _ in range(50):
        rng.shuffle(questions)
        facts = [q.fact for q in questions]
        order = [fact for fact in dict.fromkeys(facts) if fact in shield_order]
        twice = any(a == b for a, b in zip(facts, facts[1:]))
        if not twice and (len(shield_order) < 2 or order != shield_order):
            break
    return questions
