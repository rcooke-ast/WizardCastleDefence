"""Which screen shows each step of the loop (Stage 4, Task 8).

Until the title screens come (Stage 8), the game opens straight into
the child's current step: the shield round, the wand round, the upgrade,
or the battle's stand-in.
"""

from wizardcastle.play.journey import Step
from wizardcastle.scenes.base import Scene
from wizardcastle.scenes.round import SHIELD, WAND, RoundScreen
from wizardcastle.scenes.stand_in import BattleStandIn
from wizardcastle.scenes.upgrade import UpgradeScreen


def screen_for_step(app) -> Scene:
    """The screen for the journey's step. A new battle starts here."""
    journey = app.journey
    if journey.step == Step.NEXT_BATTLE:
        journey.begin_battle()
        app.save()
    step = journey.step
    if step == Step.SHIELD:
        return RoundScreen(app, SHIELD)
    if step == Step.WAND:
        return RoundScreen(app, WAND)
    if step == Step.UPGRADE:
        return UpgradeScreen(app)
    return BattleStandIn(app)
