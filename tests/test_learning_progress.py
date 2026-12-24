"""Tests for saving progress and carrying on (Task 8)."""

import json
import random
from datetime import date

from wizardcastle import config
from wizardcastle.learning.learner import Learner
from wizardcastle.saves import Profile, SaveStore

TUNING = config.load_tuning()
DAY = date(2027, 1, 4)


def test_stopping_mid_round_carries_on_at_the_same_question(save_dir):
    store = SaveStore()
    profile = store.new_profile()
    learner = Learner(TUNING, DAY, random.Random(1), profile.progress)
    learner.start_battle()
    spells = learner.start_shield_round()
    learner.finish_question(helped=False)
    learner.finish_question(helped=True)
    profile.progress = learner.to_dict()
    store.save_profile(profile)  # saved after every answer

    again = SaveStore().load_profile(profile.id)
    resumed = Learner(TUNING, DAY, random.Random(2), again.progress)
    assert resumed.current_question() == spells[2]
    assert resumed.index == 2
    assert resumed.heatmap.to_dict() == learner.heatmap.to_dict()
    resumed.finish_question(helped=False)
    assert resumed.finish_question(helped=False)  # the round is done
    wand = resumed.start_wand_round()
    assert {q.fact for q in spells} <= {q.fact for q in wand}


def test_a_whole_learner_saves_and_loads_unchanged():
    learner = Learner(TUNING, DAY, random.Random(3))
    for _ in range(3):
        learner.start_battle()
        for _ in learner.start_shield_round():
            learner.finish_question(helped=False)
        for _ in learner.start_wand_round():
            learner.finish_question(helped=False, seconds=4)
        learner.finish_battle()
    data = learner.to_dict()
    assert Learner(TUNING, DAY, progress=data).to_dict() == data
    json.dumps(data)  # it can be written to a file


def test_a_stage_1_profile_is_upgraded_with_nothing_lost(save_dir):
    store = SaveStore()
    path = store.profiles_folder / 'abcd1234.json'
    path.parent.mkdir(parents=True)
    path.write_text(
        json.dumps(
            {
                'version': 1,
                'id': 'abcd1234',
                'created': '2026-12-24',
                'settings': {'font': 'opendyslexic', 'reduce_motion': True},
            }
        )
    )
    profile = store.load_profile('abcd1234')
    assert profile.settings.font == 'opendyslexic'
    assert profile.settings.reduce_motion is True
    assert profile.created == '2026-12-24'
    assert profile.progress == {}
    assert profile.play == {}
    store.save_profile(profile)
    assert json.loads(path.read_text())['version'] == 3


def test_a_new_profile_starts_at_the_first_level():
    learner = Learner(TUNING, DAY, progress=Profile(id='x').progress)
    assert learner.level == 1
    assert learner.table == 1
