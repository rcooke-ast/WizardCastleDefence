"""Tests for the playtest launcher (Stage 4, Prompt 2).

It starts the playtest player at any step, by letting a pretend child
who is always right play the battles before it.
"""

import random
from datetime import date

import pytest

from tools import playtest
from wizardcastle import config
from wizardcastle.learning.heatmap import Stage
from wizardcastle.play.journey import Journey, Step

TUNING = config.load_tuning()


def journey_at(level, at):
    journey = Journey(TUNING, date(2027, 1, 4), rng=random.Random(1))
    playtest.prepare(journey, level, at, random.Random(2))
    return journey


@pytest.mark.parametrize(
    'at, step',
    [
        ('shield', Step.NEXT_BATTLE),
        ('wand', Step.WAND),
        ('hint', Step.WAND),
        ('upgrade', Step.UPGRADE),
        ('battle', Step.BATTLE),
        ('celebration', Step.CELEBRATE),
    ],
)
def test_each_step_can_be_reached(at, step):
    journey = journey_at(1, at)
    assert journey.step == step
    if at != 'celebration':
        assert journey.level == 1
    else:
        assert journey.level == 2  # the level just ended


def test_the_hint_can_be_reached():
    """The first wand question is a fact seen the other way round, so
    the friend gives the hint with Help's first step."""
    journey = journey_at(2, 'hint')
    first = journey.current_question()
    assert first.hint and first.fact.first != first.fact.second


def test_a_later_level_can_be_reached():
    journey = journey_at(12, 'wand')
    assert journey.level == 12 and journey.table == 12
    assert journey.step == Step.WAND
    assert len(journey.learner.round) == TUNING.wand_questions
    # The pretend child learned the earlier tables along the way.
    assert journey.learner.heatmap.stage((2, 7)) != Stage.NEW


def test_the_playtest_never_uses_the_real_save_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(playtest, 'PLAYTEST_DIR', tmp_path / 'playtest')
    started = []

    class Stop(Exception):
        pass

    def create(windowed=False):
        from wizardcastle import paths

        started.append(paths.save_dir())
        raise Stop

    from wizardcastle import app as app_module

    monkeypatch.setattr(app_module.App, 'create', staticmethod(create))
    with pytest.raises(Stop):
        playtest.main(['--level', '2', '--at', 'upgrade', '--no-sound'])
    assert started == [tmp_path / 'playtest']
    profiles = list((tmp_path / 'playtest' / 'profiles').glob('*.json'))
    assert len(profiles) == 1
