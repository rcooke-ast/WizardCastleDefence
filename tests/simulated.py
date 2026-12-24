"""Simulated children who play every level (Stage 2, Task 9).

Each child plays the real learning engine: a shield round and a wand
round for every battle, with three battles a session and each session on
a new day. While they play, every rule is checked, and the number of
battles in each level is counted.

To see the table of battles for each kind of child:

    conda run -n py313 python -m tests.simulated
"""

import random
from dataclasses import dataclass, field
from datetime import date, timedelta

from wizardcastle import config
from wizardcastle.learning.facts import LOOK_ALIKES, first_level
from wizardcastle.learning.heatmap import Stage
from wizardcastle.learning import levels
from wizardcastle.learning.learner import Learner

BATTLES_PER_SESSION = 3
MOST_BATTLES = 1000


@dataclass(frozen=True)
class Child:
    name: str
    accuracy: float  # how often a wand question is right without help
    always_helped: bool = False
    forgets: bool = False  # much less accurate in a session's first round
    # A child who gets better at each fact as they practise it: each
    # time a fact is asked makes it more likely to be right next time.
    improves: bool = False

    def chance(self, accuracy: float, practised: int) -> float:
        """How likely a fact is to be right without help."""
        if self.improves:
            return min(0.95, accuracy + 0.12 * practised)
        return accuracy


CHILDREN = (
    Child('always right', 1.0),
    Child('mostly right', 0.8),
    Child('half right', 0.5),
    Child('almost never right', 0.1),
    Child('uses Help every time', 0.0, always_helped=True),
    Child('forgets between sessions', 0.8, forgets=True),
    Child('struggling but improving', 0.2, improves=True),
)


@dataclass
class Report:
    battles: dict[int, int] = field(default_factory=dict)  # level -> count
    mixed: dict[int, list[int]] = field(default_factory=dict)
    weak_facts_followed: int = 0  # weak facts asked again in later levels
    finished: bool = False
    stages: dict[str, int] = field(default_factory=dict)  # at the end


def play(child: Child, seed: int = 1) -> Report:
    """Play the whole game, checking every rule as it goes."""
    tuning = config.load_tuning()
    rng = random.Random(seed)
    day = date(2027, 1, 4)
    learner = Learner(tuning, day, random.Random(seed + 100))
    report = Report()
    battles = 0
    last_new: set = set()
    while not learner.finished_all_levels and battles < MOST_BATTLES:
        first_round_of_session = battles % BATTLES_PER_SESSION == 0
        if first_round_of_session:
            day += timedelta(days=1)
            learner.start_session(day)
        level = learner.level
        plan = learner.start_battle()
        if plan.mixed:
            report.mixed.setdefault(level, []).append(plan.number)
            assert plan.number > 1, 'the first battle is never mixed'

        accuracy = child.accuracy
        if child.forgets and first_round_of_session:
            accuracy = 0.3

        known_before = _known_places(learner, plan.returning_table)
        learning_before = len(learner.heatmap.still_learning())
        waited = learner.rounds_without_new
        left_to_teach = any(
            learner.heatmap.stage(f.place) == Stage.NEW
            for f in learner.new_facts
        )
        spells = learner.start_shield_round()
        assert len(spells) == tuning.shield_spells
        if first_round_of_session and known_before:
            assert learner.heatmap.stage(spells[0].fact.place) >= Stage.KNOWN
        new = {q.fact.place for q in spells if q.new}
        # New facts come only while fewer than 5 are still being
        # learned, never taking the number past 5, or once the safety
        # valve opens (RJC, Stage 2, Query 4).
        if new and waited < tuning.one_new_fact_after_rounds:
            assert learning_before + len(new) <= tuning.most_still_learning
        if waited >= tuning.one_new_fact_after_rounds and left_to_teach:
            assert new, 'a child was stuck with no new facts'
        for place in new:
            assert not (LOOK_ALIKES[place] & (new | last_new)), place
        last_new = new
        for spell in spells:
            practised = _practised(learner, spell.fact.place)
            chance = child.chance(accuracy, practised)
            slipped = child.always_helped or rng.random() > (1 + chance) / 2
            learner.finish_question(helped=slipped)

        wand = learner.start_wand_round()
        assert len(wand) == tuning.wand_questions
        for question in wand:
            record = learner.heatmap.record(question.fact.place)
            assert record.stage != Stage.NEW, 'a wand round asked a new fact'
            taught_in = first_level(question.fact.place, tuning.level_order)
            if taught_in < level and record.stage == Stage.LEARNING:
                report.weak_facts_followed += 1
            practised = _practised(learner, question.fact.place)
            chance = child.chance(accuracy, practised)
            helped = child.always_helped or rng.random() > chance
            seconds = None if helped else rng.uniform(2, 10)
            learner.finish_question(helped=helped, seconds=seconds)

        report.battles[level] = report.battles.get(level, 0) + 1
        battles += 1
        if learner.finish_battle():
            # A child moves on only knowing 10 of the table's 12 facts,
            # with no more than 5 still being learned, unless the level
            # reached its most battles (RJC, Stage 2, Query 5).
            table = tuning.level_order[level - 1]
            known = levels.table_facts_known(table, learner.heatmap)
            learning = len(learner.heatmap.still_learning())
            assert (
                known >= tuning.facts_known_to_move_on
                and learning <= tuning.most_still_learning
            ) or plan.number >= tuning.ends_anyway_after_battles
    report.finished = learner.finished_all_levels
    for record in learner.heatmap.records.values():
        name = record.stage.name.lower()
        report.stages[name] = report.stages.get(name, 0) + 1
    return report


def _practised(learner: Learner, place) -> int:
    record = learner.heatmap.record(place)
    return record.with_help + record.without_help


def _known_places(learner: Learner, returning_table: int | None) -> bool:
    for place, record in learner.heatmap.records.items():
        if returning_table is not None and returning_table not in place:
            continue
        if record.stage >= Stage.KNOWN:
            return True
    return False


if __name__ == '__main__':
    reports = [(child, play(child)) for child in CHILDREN]
    print('Battles in each level:\n')
    print(
        '| Child | ' + ' | '.join(f'L{n}' for n in range(1, 13)) + ' | All |'
    )
    print('|---' * 14 + '|')
    for child, report in reports:
        counts = [report.battles.get(n, 0) for n in range(1, 13)]
        print(
            f'| {child.name} | '
            + ' | '.join(map(str, counts))
            + f' | {sum(counts)} |'
        )
    stages = [stage.name.lower() for stage in Stage][1:]
    print('\nThe 78 places at the end of the game:\n')
    print('| Child | ' + ' | '.join(stages) + ' | weak facts asked later |')
    print('|---' * (len(stages) + 2) + '|')
    for child, report in reports:
        cells = [str(report.stages.get(stage, 0)) for stage in stages]
        print(
            f'| {child.name} | '
            + ' | '.join(cells)
            + f' | {report.weak_facts_followed} |'
        )
