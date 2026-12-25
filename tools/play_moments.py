"""The play screens at set moments, for the screen-check tool (Stage 4).

Each moment puts a chosen fact in front of the child and moves the game
on to one step: the shield round's three steps, the wand round, each
step of Help, a child who waits, the upgrade, and the stand-ins. The
facts are chosen to show the picture well: 3 × 4 in the shield round,
6 × 7 in the wand round, and 12 × 12, the biggest picture.

The child can't answer or choose while the friend speaks (RJC, Stage 4,
Prompt 4), so each moment waits for the friend before the next thing
the child does, as a child would.
"""

import pygame

from wizardcastle.app import App
from wizardcastle.learning.facts import Fact
from wizardcastle.learning.rounds import Question
from wizardcastle.play import upgrades
from wizardcastle.play.journey import Step
from wizardcastle.scenes.round import ANSWERING, SHIELD, WAND, RoundScreen
from wizardcastle.scenes.stand_in import BattleStandIn
from wizardcastle.scenes.upgrade import UpgradeScreen

STEP = 1 / 30


def advance(app: App, seconds: float) -> None:
    for _ in range(round(seconds / STEP)):
        app.tick(STEP)


def quiet(app: App) -> None:
    """The tool opens the Stage 1 test screen first: its words stop, so
    the play screen speaks as it would in the game."""
    app.narrator.stop()


def until_caption(app: App, words: str) -> None:
    """Move on until the friend's caption is ``words``."""
    for _ in range(round(30 / STEP)):
        if app.narrator.caption == words:
            return
        app.tick(STEP)


def until_answering(app: App) -> RoundScreen:
    screen = app.scenes.top
    for _ in range(round(30 / STEP)):
        if screen.phase == ANSWERING and not app.narrator.speaking:
            break
        app.tick(STEP)
    return screen


def until_said(app: App) -> None:
    """Until the friend has started saying what is waiting, after the
    pause between messages, with a moment to show its caption."""
    for _ in range(round(30 / STEP)):
        if not app.narrator.waiting:
            break
        app.tick(STEP)
    advance(app, 0.3)


def until_turn(app: App) -> None:
    """Until the friend has finished, and the child can act."""
    for _ in range(round(30 / STEP)):
        if not app.narrator.holding:
            return
        app.tick(STEP)


def halfway(app: App) -> None:
    """Move on until the spark from a right answer is halfway there."""
    screen = app.scenes.top
    for _ in range(round(3 / STEP)):
        if screen.flight is None or screen.flight.progress >= 0.5:
            break
        app.tick(STEP)


def press_help(app: App, times: int) -> RoundScreen:
    """Press Help, waiting for the friend each time, as a child must."""
    screen = app.scenes.top
    for _ in range(times):
        until_turn(app)
        screen.press_help()
    return screen


def round_screen(app: App, kind: str, fact: Fact, done: int) -> RoundScreen:
    """A round with ``done`` questions finished, asking ``fact``."""
    quiet(app)
    journey = app.journey
    journey.begin_battle()
    learner = journey.learner
    count = (
        app.tuning.shield_spells
        if kind == SHIELD
        else (app.tuning.wand_questions)
    )
    learner.round_kind = kind
    learner.round = [Question(fact)] * count
    learner.index = done
    journey.step = Step.SHIELD if kind == SHIELD else Step.WAND
    screen = RoundScreen(app, kind)
    app.scenes.switch(screen)
    return screen


def type_answer(app: App, value: int, confirm: bool = True) -> None:
    for digit in str(value):
        key = getattr(pygame, f'K_{digit}')
        app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0))
    if confirm:
        app.handle_event(
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0)
        )


# --- The shield round -------------------------------------------------


def shield_see(app: App) -> None:
    """See it: 3 × 4 = 12 at the top, with its picture, as the friend
    says it. Two spells are done, so the shield is half grown."""
    round_screen(app, SHIELD, Fact(3, 4), done=2)
    advance(app, 0.5)


def shield_copy(app: App) -> None:
    """Copy it: 3 × 4 = ? below, with the answer still at the top."""
    round_screen(app, SHIELD, Fact(3, 4), done=2)
    until_answering(app)


def shield_remember(app: App) -> None:
    """Remember it: the answer at the top has gone."""
    round_screen(app, SHIELD, Fact(3, 4), done=2)
    until_answering(app)
    type_answer(app, 12)
    advance(app, 0.5)


def shield_slip(app: App) -> None:
    """After a slip: the answer comes back, to copy again."""
    round_screen(app, SHIELD, Fact(3, 4), done=2)
    until_answering(app)
    type_answer(app, 12)
    until_answering(app)
    type_answer(app, 13)
    advance(app, 0.5)


def shield_waiting(app: App) -> None:
    """A child who waits while copying: the friend's words once, and
    the answer to copy glowing (caught at its brightest)."""
    screen = round_screen(app, SHIELD, Fact(3, 4), done=2)
    until_answering(app)
    advance(app, app.tuning.friend_first_wait_seconds + 0.5)
    for _ in range(round(3 / STEP)):
        if screen.answer_glow() > 0.95:
            break
        app.tick(STEP)


def shield_spark(app: App) -> None:
    """A spell is right: a blue spark flies from the answer's box to the
    shield, which grows when it arrives (RJC, Stage 4, Prompt 6). Caught
    halfway."""
    round_screen(app, SHIELD, Fact(3, 4), done=2)
    until_answering(app)
    type_answer(app, 12)
    until_answering(app)
    type_answer(app, 12)
    halfway(app)


def shield_done(app: App) -> None:
    """The last spell is right: the spark has arrived, and the shield
    is full."""
    screen = round_screen(app, SHIELD, Fact(3, 4), done=3)
    until_answering(app)
    type_answer(app, 12)
    until_answering(app)
    type_answer(app, 12)
    for _ in range(round(5 / STEP)):
        if screen.flight is None and screen.shown > 0.99:
            break
        app.tick(STEP)


# --- The wand round ---------------------------------------------------


def wand_question(app: App) -> None:
    """6 × 7, asked from memory, with two sparks on the wand."""
    round_screen(app, WAND, Fact(6, 7), done=2)
    until_answering(app)


def wand_listening(app: App) -> None:
    """While the friend asks the question, the pad and Help are faded:
    the child listens first (RJC, Stage 4, Prompt 4)."""
    round_screen(app, WAND, Fact(6, 7), done=2)
    advance(app, 0.3)


def wand_typed(app: App) -> None:
    """The child has typed 42, ready to press the tick."""
    wand_question(app)
    type_answer(app, 42, confirm=False)


def wand_swapped(app: App) -> None:
    """Swapped digits: a kind second look, with 24 still showing."""
    wand_question(app)
    type_answer(app, 24)
    until_said(app)


def wand_swapped_twice(app: App) -> None:
    """Swapped digits a second time: the picture appears by itself, and
    after a pause, the friend says so."""
    wand_question(app)
    type_answer(app, 24)
    until_turn(app)
    type_answer(app, 24)
    words = app.script.line
    until_caption(
        app, f'{words("help.picture").words} {words("help.more").words}'
    )


def wand_spark(app: App) -> None:
    """A right answer: a gold spark flies from the answer's box to the
    wand's third spark (RJC, Stage 4, Prompt 6). Caught halfway."""
    wand_question(app)
    type_answer(app, 42)
    halfway(app)


def wand_cheer(app: App) -> None:
    """A right answer: a cheer, and the spark has arrived, so the third
    spark on the wand is full."""
    wand_question(app)
    type_answer(app, 42)
    screen = app.scenes.top
    for _ in range(round(3 / STEP)):
        if screen.flight is None:
            break
        app.tick(STEP)


def wand_focus(app: App) -> None:
    """Moving round the pad with the keyboard: the focus ring on 5."""
    wand_question(app)
    for key in (pygame.K_TAB, pygame.K_TAB, pygame.K_DOWN, pygame.K_DOWN):
        app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0))


def wand_waiting(app: App) -> None:
    """A child who waits: the friend's one gentle word, and Help
    glowing (caught at its brightest)."""
    screen = round_screen(app, WAND, Fact(7, 8), done=0)
    until_answering(app)
    advance(app, app.tuning.friend_first_wait_seconds + 0.5)
    for _ in range(round(3 / STEP)):
        if screen.help_button.glow_strength() > 0.95:
            break
        app.tick(STEP)


def help_picture(app: App) -> None:
    """Help, step 1: the picture beside the question."""
    wand_question(app)
    press_help(app, 1)
    until_said(app)


def help_hint(app: App) -> None:
    """Help, step 1, for a fact seen before the other way round: the
    friend's hint comes with the picture (RJC, Stage 4, Prompt 4)."""
    screen = round_screen(app, WAND, Fact(7, 11), done=2)
    learner = app.journey.learner
    learner.round[learner.index] = Question(Fact(7, 11), hint=True)
    screen._start_question(first=False)
    until_answering(app)
    press_help(app, 1)
    until_said(app)


def help_choices(app: App) -> None:
    """Help, step 2: three choices in place of the number keys, with
    one chosen."""
    wand_question(app)
    screen = press_help(app, 2)
    until_turn(app)
    screen.choose(1)


def help_counting(app: App) -> None:
    """Help, step 3: the friend has counted three rows so far."""
    wand_question(app)
    screen = press_help(app, 3)
    for _ in range(round(30 / STEP)):
        if screen.counting.lit >= 3:
            break
        app.tick(STEP)


def help_explained(app: App) -> None:
    """After the counting: 6 × 7 = 42 at the top, to copy."""
    wand_question(app)
    press_help(app, 3)
    advance(app, 25)


def help_biggest(app: App) -> None:
    """The biggest picture, 12 × 12, fully counted."""
    round_screen(app, WAND, Fact(12, 12), done=4)
    until_answering(app)
    press_help(app, 3)
    advance(app, 40)


# --- The upgrade and the stand-ins -----------------------------------


def upgrade(app: App) -> None:
    """The wand is full: three upgrades to choose from."""
    app.journey.begin_battle()
    app.journey.step = Step.UPGRADE
    app.journey.upgrades.choose(upgrades.FURTHER)
    quiet(app)
    app.scenes.switch(UpgradeScreen(app))
    advance(app, 0.5)


def upgrade_ready(app: App) -> None:
    """The friend has finished: the three upgrades brighten, ready to
    choose."""
    upgrade(app)
    until_turn(app)


def upgrade_suggest(app: App) -> None:
    """After a long wait, the friend suggests one, which glows. More
    often has been chosen three times, so it is faded."""
    app.journey.begin_battle()
    app.journey.step = Step.UPGRADE
    for _ in range(3):
        app.journey.upgrades.choose(upgrades.MORE_OFTEN)
    quiet(app)
    screen = UpgradeScreen(app)
    app.scenes.switch(screen)
    for _ in range(round(60 / STEP)):
        if screen.suggested is not None:
            break
        app.tick(STEP)
    # Once the friend has said so, caught at its brightest, as it glows
    # on and off.
    until_turn(app)
    for _ in range(round(3 / STEP)):
        if screen.glow(screen.suggested) > 0.95:
            break
        app.tick(STEP)


def battle_stand_in(app: App) -> None:
    """The battle's stand-in: keep going, or stop here?"""
    app.journey.begin_battle()
    app.journey.step = Step.BATTLE
    quiet(app)
    app.scenes.switch(BattleStandIn(app))
    advance(app, 0.5)


def celebration(app: App) -> None:
    """The level's stand-in celebration, and what comes next."""
    journey = app.journey
    journey.begin_battle()
    journey.learner.battle.last = True
    journey.step = Step.BATTLE
    quiet(app)
    app.scenes.switch(BattleStandIn(app))
    advance(app, 0.5)


def celebration_helper(app: App) -> None:
    """After a pause, the next wizard comes to help."""
    celebration(app)
    narrator = app.narrator
    for _ in range(round(30 / STEP)):
        if narrator.state == 'playing' and narrator.part >= 2:
            break
        app.tick(STEP)
    advance(app, 0.5)


def battle_stand_in_ready(app: App) -> None:
    """The friend has finished: keep going, or stop here?"""
    battle_stand_in(app)
    until_turn(app)


MOMENTS = {
    'shield_see': shield_see,
    'shield_copy': shield_copy,
    'shield_remember': shield_remember,
    'shield_slip': shield_slip,
    'shield_waiting': shield_waiting,
    'shield_spark': shield_spark,
    'shield_done': shield_done,
    'wand_listening': wand_listening,
    'wand_question': wand_question,
    'wand_typed': wand_typed,
    'wand_swapped': wand_swapped,
    'wand_swapped_twice': wand_swapped_twice,
    'wand_spark': wand_spark,
    'wand_cheer': wand_cheer,
    'wand_focus': wand_focus,
    'wand_waiting': wand_waiting,
    'help_picture': help_picture,
    'help_hint': help_hint,
    'help_choices': help_choices,
    'help_counting': help_counting,
    'help_explained': help_explained,
    'help_biggest': help_biggest,
    'upgrade': upgrade,
    'upgrade_ready': upgrade_ready,
    'upgrade_suggest': upgrade_suggest,
    'battle_stand_in': battle_stand_in,
    'battle_stand_in_ready': battle_stand_in_ready,
    'celebration': celebration,
    'celebration_helper': celebration_helper,
}
