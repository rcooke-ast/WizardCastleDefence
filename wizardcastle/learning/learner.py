"""One child's learning: the heatmap, where they are, and what is next.

The screens (from Stage 4) use the learner like this, for each battle:

    plan = learner.start_battle()
    for question in learner.start_shield_round():
        ...  # the child does the spell
        learner.finish_question(helped=spell.slipped)
    for question in learner.start_wand_round():
        ...  # the child answers
        learner.finish_question(helped=question.helped, seconds=...)
    learner.finish_battle()

If the shield runs low in a battle (Stage 5), the screens start another
shield round and wand round before the battle carries on.

Everything is saved in the player's profile after every answer: call
``to_dict`` and save. A child who stops in the middle of a round carries
on at the same question (``current_question``).
"""

import random
from dataclasses import dataclass
from datetime import date

from wizardcastle.config import Tuning
from wizardcastle.learning import levels
from wizardcastle.learning.facts import Fact, level_facts, level_table
from wizardcastle.learning.heatmap import Heatmap, Stage
from wizardcastle.learning.rounds import (
    Question,
    RoundContext,
    choose_shield_round,
    choose_wand_round,
)

PROGRESS_VERSION = 1
LEVELS = 12


@dataclass
class BattlePlan:
    number: int  # the battle's number in its level, from 1
    mixed: bool
    returning_table: int | None
    last: bool = False  # set once the level is ready to end

    def to_dict(self) -> dict:
        return {
            'number': self.number,
            'mixed': self.mixed,
            'returning_table': self.returning_table,
            'last': self.last,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'BattlePlan':
        return cls(
            data['number'],
            data['mixed'],
            data['returning_table'],
            data['last'],
        )


class Learner:
    """Chooses every question for a child, and keeps their progress."""

    def __init__(
        self,
        tuning: Tuning,
        today: date,
        rng: random.Random | None = None,
        progress: dict | None = None,
    ):
        self.tuning = tuning
        self.today = today
        self.rng = rng or random.Random()
        self._load(progress or {})

    # --- Where the child is
    # ---------------------------------------------

    @property
    def table(self) -> int:
        return level_table(self.level, self.tuning.level_order)

    @property
    def new_facts(self) -> list[Fact]:
        return level_facts(self.level, self.tuning.level_order)[0]

    @property
    def facts_to_teach(self) -> list[Fact]:
        """New facts to teach, in order: any left untaught from earlier
        levels (when a level ended after its most battles), then this
        level's. No fact is ever skipped."""
        order = self.tuning.level_order
        left_over = [
            fact
            for level in range(1, self.level)
            for fact in level_facts(level, order)[0]
            if self.heatmap.stage(fact.place) == Stage.NEW
        ]
        return left_over + self.new_facts

    @property
    def finished_all_levels(self) -> bool:
        return self.level > LEVELS

    def current_question(self) -> Question | None:
        if self.round is None or self.index >= len(self.round):
            return None
        return self.round[self.index]

    def division_open(self) -> bool:
        return levels.division_open(self.heatmap, self.division_by_grown_up)

    # --- Sessions and battles
    # ------------------------------------------

    def start_session(self, today: date) -> None:
        """The game has started again: the first spell will be known."""
        self.today = today
        self.first_of_session = True

    def start_battle(self) -> BattlePlan:
        number = self.battle.number + 1 if self.battle else 1
        will_be_last = levels.will_end_after_next_round(
            self.new_facts, self.heatmap, self.tuning, self.table, number
        )
        struggling = levels.struggling_tables(
            self.level, self.tuning.level_order, self.heatmap, self.tuning
        )
        mixed = levels.is_mixed(
            self.level,
            number,
            self.mixed_this_level,
            will_be_last,
            self.tuning,
            struggling=bool(struggling),
        )
        table = None
        if mixed:
            table = levels.returning_table(
                self.level,
                self.tuning.level_order,
                self.heatmap,
                self.last_returned,
                self.round_number,
                self.today,
                self.tuning,
                choose_from=struggling,
            )
            self.mixed_this_level += 1
            self.last_returned[table] = self.round_number
        self.battle = BattlePlan(number, mixed, table)
        return self.battle

    def finish_battle(self) -> bool:
        """The battle is over. Returns True if the level ended too."""
        ended = self.battle is not None and self.battle.last
        if ended:
            self.level += 1
            self.mixed_this_level = 0
            self.previous_new = []
            self.earlier_new = []
            self.last_shield = []
            self.battle = None
        return ended

    # --- Rounds
    # ---------------------------------------------------------

    def _context(self) -> RoundContext:
        return RoundContext(
            heatmap=self.heatmap,
            tuning=self.tuning,
            level=self.level,
            table=self.table,
            level_new_facts=self.facts_to_teach,
            round_number=self.round_number,
            today=self.today,
            rng=self.rng,
            first_of_session=self.first_of_session,
            returning_table=self.battle.returning_table
            if self.battle
            else None,
            previous_new=tuple(q.fact.place for q in self.previous_new),
            rounds_without_new=self.rounds_without_new,
        )

    def start_shield_round(self) -> list[Question]:
        if self.battle is None:
            self.start_battle()
        self.round_number += 1
        spells = choose_shield_round(self._context())
        self.first_of_session = False
        self._begin('shield', spells)
        return spells

    def start_wand_round(self) -> list[Question]:
        questions = choose_wand_round(
            self._context(), self.last_shield, self.earlier_new
        )
        self._begin('wand', questions)
        return questions

    def _begin(self, kind: str, questions: list[Question]) -> None:
        self.round_kind = kind
        self.round = questions
        self.index = 0

    def finish_question(
        self, helped: bool, seconds: float | None = None
    ) -> bool:
        """Record the current question. Returns True when the round is
        done."""
        question = self.current_question()
        if question is None:
            return True
        in_wand_round = self.round_kind == 'wand'
        if question.new:
            self.heatmap.teach(question.fact, self.round_number, self.today)
        if not question.new or helped:
            self.heatmap.answered(
                question.fact,
                helped=helped,
                round_number=self.round_number,
                today=self.today,
                in_wand_round=in_wand_round,
                seconds=seconds,
                longest_seconds=self.tuning.ignore_pauses_over_seconds,
                times_kept=self.tuning.speed_last_answers,
            )
        self.index += 1
        if self.index < len(self.round):
            return False
        self._round_done()
        return True

    def _round_done(self) -> None:
        if self.round_kind == 'shield':
            # The new facts of the shield round before this one are
            # asked again in this wand round; the newest wait for the
            # next.
            self.earlier_new = self.previous_new
            self.previous_new = [q for q in self.round if q.new]
            self.last_shield = list(self.round)
            if self.previous_new:
                self.rounds_without_new = 0
            else:
                self.rounds_without_new += 1
        else:
            if self.battle is not None and levels.is_ready_to_end(
                self.new_facts,
                self.heatmap,
                self.tuning,
                self.table,
                self.battle.number,
            ):
                self.battle.last = True
        self.round = None
        self.round_kind = None
        self.index = 0

    # --- Saving
    # -----------------------------------------------------------

    def to_dict(self) -> dict:
        def questions(items):
            return [q.to_list() for q in items] if items is not None else None

        return {
            'version': PROGRESS_VERSION,
            'level': self.level,
            'round_number': self.round_number,
            'mixed_this_level': self.mixed_this_level,
            'rounds_without_new': self.rounds_without_new,
            'last_returned': {
                str(k): v for k, v in self.last_returned.items()
            },
            'division_by_grown_up': self.division_by_grown_up,
            'battle': self.battle.to_dict() if self.battle else None,
            'round_kind': self.round_kind,
            'round': questions(self.round),
            'index': self.index,
            'last_shield': questions(self.last_shield),
            'previous_new': questions(self.previous_new),
            'earlier_new': questions(self.earlier_new),
            'heatmap': self.heatmap.to_dict(),
        }

    def _load(self, data: dict) -> None:
        def questions(items):
            if items is None:
                return None
            return [Question.from_list(item) for item in items]

        self.level = data.get('level', 1)
        self.round_number = data.get('round_number', 0)
        self.mixed_this_level = data.get('mixed_this_level', 0)
        self.rounds_without_new = data.get('rounds_without_new', 0)
        self.last_returned = {
            int(k): v for k, v in data.get('last_returned', {}).items()
        }
        self.division_by_grown_up = data.get('division_by_grown_up', False)
        battle = data.get('battle')
        self.battle = BattlePlan.from_dict(battle) if battle else None
        self.round_kind = data.get('round_kind')
        self.round = questions(data.get('round'))
        self.index = data.get('index', 0)
        self.last_shield = questions(data.get('last_shield')) or []
        self.previous_new = questions(data.get('previous_new')) or []
        self.earlier_new = questions(data.get('earlier_new')) or []
        self.heatmap = Heatmap.from_dict(data.get('heatmap', {}))
        self.first_of_session = True
