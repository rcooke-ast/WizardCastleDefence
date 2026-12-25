"""Play the game for a playtest, from any step (Stage 4, Prompt 2).

The playtest player has its own save folder, ``~/.WizardCastleDefence-
playtest/``, so a playtest never touches a child's real progress. To
reach a later step quickly, a pretend child who is always right plays
the battles before it, so the game is just as it would be.

Run it from the project folder, in the py313 environment (put
``conda run -n py313`` in front of each command):

    python -m tools.playtest              # carry on where you stopped
    python -m tools.playtest --fresh      # a new player, from level 1
    python -m tools.playtest --at wand    # straight to a wand round
    python -m tools.playtest --at hint    # a fact seen the other way
    python -m tools.playtest --level 12 --at wand
    python -m tools.playtest --at celebration --window

Starting anywhere other than where you stopped begins a new playtest
player. The settings options (such as ``--font opendyslexic`` or
``--reduce-motion``) last for one run, to see the game as a child with
those settings would, until the settings screen comes (Stage 10).
"""

import argparse
import os
import random
import sys
from datetime import date
from pathlib import Path

os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

from wizardcastle import config, paths, theme  # noqa: E402
from wizardcastle.learning.rounds import Question  # noqa: E402
from wizardcastle.play import upgrades  # noqa: E402
from wizardcastle.play.journey import Journey, Step  # noqa: E402
from wizardcastle.saves import SaveStore  # noqa: E402
from wizardcastle.settings import Settings  # noqa: E402

PLAYTEST_DIR = Path.home() / '.WizardCastleDefence-playtest'

# Where each --at starts: just before the step, so it plays as normal.
# "hint" is a wand round whose first question is a fact seen before the
# other way round, so Help's first step gives the turn-around hint (RJC,
# Stage 4, Prompt 4).
STEPS = ('shield', 'wand', 'hint', 'upgrade', 'battle', 'celebration')
LEVELS = 12


def play_battle(journey: Journey, rng: random.Random) -> bool:
    """A pretend child who is always right plays one whole battle.
    Returns True if the level ended."""
    journey.begin_battle()
    while journey.step == Step.SHIELD:
        journey.finish_spell(slipped=False)
    while journey.step == Step.WAND:
        journey.finish_wand_question(helped=False, seconds=3.0)
    if journey.step == Step.UPGRADE:
        journey.choose_upgrade(rng.choice(journey.upgrades.available()))
    return journey.finish_battle()


def prepare(journey: Journey, level: int, at: str, rng: random.Random) -> None:
    """Move the playtest player to the start of ``at`` in ``level``."""
    while journey.level < level and not journey.learner.finished_all_levels:
        play_battle(journey, rng)
        journey.keep_going()
    if journey.learner.finished_all_levels:
        return
    if at == 'celebration':
        # Play until the battle that ends the level, and stop at the
        # celebration after it.
        while not play_battle(journey, rng):
            journey.keep_going()
        return
    if at == 'shield':
        return
    journey.begin_battle()
    while journey.step == Step.SHIELD:
        journey.finish_spell(slipped=False)
    if at == 'wand':
        return
    if at == 'hint':
        give_hint_first(journey)
        return
    while journey.step == Step.WAND:
        journey.finish_wand_question(helped=False, seconds=3.0)
    if at == 'battle' and journey.step == Step.UPGRADE:
        journey.choose_upgrade(upgrades.STRONGER)


def give_hint_first(journey: Journey) -> None:
    """Put a fact first in the wand round, marked as seen before the
    other way round: one that isn't a square, with the biggest numbers
    there are, so the hint is a good one to hear."""
    questions = journey.learner.round

    def worth_hearing(number: int) -> tuple[bool, int]:
        fact = questions[number].fact
        return fact.first != fact.second, min(fact.first, fact.second)

    index = max(range(len(questions)), key=worth_hearing)
    questions[0], questions[index] = questions[index], questions[0]
    first = questions[0]
    questions[0] = Question(first.fact, first.new, hint=True)


def new_player(arguments, store: SaveStore):
    """Make a new playtest player at the chosen place."""
    for old in store.profile_ids():
        (store.profiles_folder / f'{old}.json').unlink()
    profile = store.new_profile()
    tuning = config.load_tuning()
    journey = Journey(tuning, date.today(), rng=random.Random(1))
    prepare(journey, arguments.level, arguments.at, random.Random(2))
    profile.progress = journey.progress()
    profile.play = journey.to_dict()
    return profile


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog='python -m tools.playtest',
        description=__doc__.split('\n\n')[0],
    )
    parser.add_argument(
        '--fresh', action='store_true', help='a new player, from level 1'
    )
    parser.add_argument(
        '--level',
        type=int,
        choices=range(1, LEVELS + 1),
        metavar='1-12',
        help='start at the beginning of this level',
    )
    parser.add_argument(
        '--at', choices=STEPS, help='start at this step of a battle'
    )
    parser.add_argument(
        '--window', action='store_true', help='play in a window'
    )
    parser.add_argument('--font', choices=sorted(theme.FONT_FILES))
    parser.add_argument('--text-size', choices=list(theme.TEXT_SIZES))
    parser.add_argument(
        '--reduce-motion', action='store_true', help='turn reduce motion on'
    )
    parser.add_argument(
        '--no-captions', action='store_true', help='turn captions off'
    )
    parser.add_argument(
        '--no-sound',
        action='store_true',
        help='turn the speech off, so captions always show',
    )
    arguments = parser.parse_args(argv)

    # The playtest player's own folder: a child's real progress is
    # never touched.
    os.environ[paths.SAVE_DIR_VARIABLE] = str(PLAYTEST_DIR)
    store = SaveStore()
    starting_over = (
        arguments.fresh
        or arguments.level is not None
        or arguments.at is not None
        or not store.profile_ids()
    )
    if starting_over:
        arguments.level = arguments.level or 1
        arguments.at = arguments.at or 'shield'
        profile = new_player(arguments, store)
    else:
        profile = store.current_profile()
    profile.settings = settings = Settings()
    if arguments.font:
        settings.font = arguments.font
    if arguments.text_size:
        settings.text_size = arguments.text_size
    if arguments.reduce_motion:
        settings.reduce_motion = True
    if arguments.no_captions:
        settings.captions = False
    if arguments.no_sound:
        settings.speech_volume = 0
    store.save_profile(profile)
    store.save_last_profile(profile.id)

    from wizardcastle.app import App

    print(f'Playtest player saved in {PLAYTEST_DIR}')
    app = App.create(windowed=arguments.window)
    try:
        app.run()
    finally:
        app.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
