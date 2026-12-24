"""Whole games played by simulated children (Stage 2, Task 9).

Every rule is checked as they play (see tests/simulated.py): no wand
round asks a new fact, the first spell of a session is known, look-alike
facts are kept apart, and the first battle of a level is never mixed.
"""

import pytest

from tests.simulated import CHILDREN, play
from wizardcastle import config

TUNING = config.load_tuning()
# gameplay.md ("Order"): about how many battles each level takes.
ESTIMATE = [5, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2]


@pytest.mark.parametrize('child', CHILDREN, ids=lambda child: child.name)
@pytest.mark.parametrize('seed', [1, 2, 3])
def test_every_child_finishes_every_level(child, seed):
    # While they play, tests/simulated.py checks that new facts come
    # only while fewer than 5 are still being learned, and that the
    # safety valve stops any child being stuck.
    report = play(child, seed)
    assert report.finished
    # Every fact is taught, even if a level ends at its most battles.
    assert report.stages.get('new', 0) == 0
    for level in range(1, 13):
        if level >= TUNING.mixed_from_level:
            assert report.mixed.get(level), f'no mixed battle in {level}'
        else:
            assert level not in report.mixed


def test_a_child_who_is_always_right_matches_the_estimate():
    report = play(CHILDREN[0])
    assert [report.battles[level] for level in range(1, 13)] == ESTIMATE


def test_a_child_who_is_mostly_right_keeps_about_the_usual_pace():
    child = next(c for c in CHILDREN if c.name == 'mostly right')
    for seed in (1, 2, 3):
        report = play(child, seed)
        for level in range(1, 13):
            assert report.battles[level] <= ESTIMATE[level - 1] + 2


def test_a_struggling_child_moves_on_knowing_more():
    """A struggling child who improves ends knowing most facts.

    That is what the pause on new facts is for.
    """
    child = next(c for c in CHILDREN if c.name == 'struggling but improving')
    report = play(child)
    known = report.stages.get('known', 0) + report.stages.get('remembered', 0)
    assert known >= 60
    assert (
        report.stages.get('learning', 0) + report.stages.get('taught', 0)
        <= TUNING.most_still_learning
    )


@pytest.mark.parametrize('name', ['half right', 'almost never right'])
def test_weak_facts_follow_the_child(name):
    child = next(child for child in CHILDREN if child.name == name)
    assert play(child).weak_facts_followed > 0
