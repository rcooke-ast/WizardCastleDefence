"""Where the child is in the loop, and what is next (Stage 4, Task 8).

Each battle has the same steps: the shield round, the wand round, the
upgrade, then the battle (a stand-in until Stage 5), then "Keep going"
or "Stop here". The learning engine plans each battle and chooses every
question, and the level ends by its rules, with a celebration (a
stand-in until Stage 9).

Everything is saved after every answer: the learning engine's progress,
and this step, the upgrades, and how far the current question has got.
So after stopping, or even closing the window, the child comes back to
exactly the same question.
"""

import random
from datetime import date
from enum import StrEnum

from wizardcastle.config import Tuning
from wizardcastle.learning.learner import Learner
from wizardcastle.learning.rounds import Question
from wizardcastle.play.upgrades import Upgrades

PLAY_VERSION = 1


class Step(StrEnum):
    NEXT_BATTLE = 'next_battle'  # a new battle starts with its shield round
    SHIELD = 'shield'
    WAND = 'wand'
    UPGRADE = 'upgrade'
    BATTLE = 'battle'
    AFTER_BATTLE = 'after_battle'  # "Keep going, or stop here?"
    CELEBRATE = 'celebrate'  # the level has ended
    FINISHED = 'finished'  # every level is done


class Journey:
    """The child's place in the loop, with the learning engine."""

    def __init__(
        self,
        tuning: Tuning,
        today: date,
        progress: dict | None = None,
        play: dict | None = None,
        rng: random.Random | None = None,
    ):
        self.tuning = tuning
        self.rng = rng or random.Random()
        self.learner = Learner(tuning, today, self.rng, progress or {})
        play = play if isinstance(play, dict) else {}
        self.upgrades = Upgrades.from_dict(
            play.get('upgrades'), tuning.upgrade_times_per_level
        )
        try:
            self.step = Step(play.get('step', Step.NEXT_BATTLE))
        except ValueError:
            self.step = Step.NEXT_BATTLE
        question = play.get('question')
        self.question_state = question if isinstance(question, dict) else {}
        ended = play.get('ended_level')
        self.ended_level = ended if isinstance(ended, int) else None
        self._settle()

    def _settle(self) -> None:
        """Make the step agree with the learning engine, which knows
        best whether a round is under way."""
        kind = self.learner.round_kind
        if kind == 'shield':
            self.step = Step.SHIELD
        elif kind == 'wand':
            self.step = Step.WAND
        elif self.step in (Step.SHIELD, Step.WAND):
            self.step = Step.NEXT_BATTLE
        if self.step == Step.CELEBRATE and self.ended_level is None:
            self.step = Step.NEXT_BATTLE
        if self.learner.finished_all_levels and self.step != Step.CELEBRATE:
            self.step = Step.FINISHED

    # --- Where the child is
    # ---------------------------------------------

    @property
    def level(self) -> int:
        return self.learner.level

    @property
    def table(self) -> int:
        return self.learner.table

    def current_question(self) -> Question | None:
        return self.learner.current_question()

    @property
    def question_number(self) -> int:
        """How many questions of this round are finished."""
        return self.learner.index

    @property
    def round_length(self) -> int:
        return len(self.learner.round or [])

    def start_session(self, today: date) -> None:
        self.learner.start_session(today)

    def resume(self) -> Step:
        """The step to show when the game starts again. After "Keep
        going, or stop here?" the child goes on to the next battle."""
        if self.step == Step.AFTER_BATTLE:
            self.step = Step.NEXT_BATTLE
        return self.step

    # --- Moving on
    # -------------------------------------------------------

    def begin_battle(self) -> None:
        """Plan the next battle, and start its shield round."""
        if self.learner.finished_all_levels:
            self.step = Step.FINISHED
            return
        self.learner.start_battle()
        self.learner.start_shield_round()
        self.question_state = {}
        self.step = Step.SHIELD

    def keep_state(self, state: dict) -> None:
        """How far the current question has got (Help, or a slip)."""
        self.question_state = dict(state)

    def finish_spell(self, slipped: bool) -> bool:
        """A shield spell is done. Returns True when the round is, and
        the wand round starts."""
        done = self.learner.finish_question(helped=slipped)
        self.question_state = {}
        if done:
            self.learner.start_wand_round()
            self.step = Step.WAND
        return done

    def finish_wand_question(
        self, helped: bool, seconds: float | None
    ) -> bool:
        """A wand question is done. Returns True when the round is."""
        done = self.learner.finish_question(helped=helped, seconds=seconds)
        self.question_state = {}
        if done:
            self.step = Step.BATTLE if self.upgrades.all_full else Step.UPGRADE
        return done

    def choose_upgrade(self, kind: str) -> bool:
        chosen = self.upgrades.choose(kind)
        if chosen or self.upgrades.all_full:
            self.step = Step.BATTLE
        return chosen

    def finish_battle(self) -> bool:
        """The battle is over (won straight away until Stage 5). Returns
        True if the level ended too."""
        level = self.learner.level
        ended = self.learner.finish_battle()
        if ended:
            self.upgrades.reset()
            self.ended_level = level
            self.step = Step.CELEBRATE
        else:
            self.step = Step.AFTER_BATTLE
        return ended

    def keep_going(self) -> None:
        """After a battle, or a celebration: on to the next battle."""
        self.ended_level = None
        self.step = (
            Step.FINISHED
            if self.learner.finished_all_levels
            else Step.NEXT_BATTLE
        )

    # --- Saving
    # -----------------------------------------------------------

    def progress(self) -> dict:
        """The learning engine's progress, for the profile."""
        return self.learner.to_dict()

    def to_dict(self) -> dict:
        return {
            'version': PLAY_VERSION,
            'step': str(self.step),
            'upgrades': self.upgrades.to_dict(),
            'question': dict(self.question_state),
            'ended_level': self.ended_level,
        }
