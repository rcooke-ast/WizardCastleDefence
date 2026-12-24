# Stage 4 log: charging the shield and the wands (first playable)

The stage document is `claude_prompts/WCD_basegame_stage4.md`. This log records each
task: the date, what was done, the files changed, the tests run, the checks done, and
anything left open (see the `stage-workflow` skill).

## 24 December 2026: Prompt 1

The branch is `basegame_stage4`. RJC answered both queries. Their words are in the stage
document's record.

- **Query 1, the layout.** RJC agreed, and asked for `screen-check` pictures of every
  step, to check that nothing looks cluttered and everything is in a logical place.
- **Query 2, a child who waits.** RJC agreed, and asked for Help to glow on and off, and
  to keep glowing after the friend has spoken once.

No further query was needed to start. All nine tasks were done in order. The checks at
the end raised two new queries (3 and 4), which hold nothing up.

### Task 1: the sparks picture

`wizardcastle/ui/sparks.py`: `layout_sparks` works out where every spark and running
total goes, as plain logic, and `draw_sparks` draws it.
- `a × b` is a rows of b sparks, all the same picture (`effects/spark`), with a wider gap
  after every fifth spark and every fifth row.
- The spark size comes from the space, between 22 (smallest) and 64 (largest) logical
  units, so small facts don't look enormous.
- Each row has room on its right for its running total. The totals are in one straight
  column, at the body text size, but never taller than a row.
- `lit_rows` lights the counted rows, with their totals, and leaves the rest faint. A
  row grows a little for a moment as it lights, except with reduce motion on, when it
  only brightens.

`wizardcastle/ui/fact.py` writes a fact with the real sign `×`, its parts spaced like a
sum. (The text helper's wide word spacing, right for sentences, spread `1 × 1 =` far
apart in the first picture.)

`wizardcastle/text.py` gained `px`, an exact text size in place of a role's, for the fact
and the totals.

Tests: `tests/test_sparks.py`, 39 tests:
- all 144 facts fit the picture's space at every text size, in both fonts, with sparks
  from 22 to 64 units (at the largest text, 12 × 12's sparks are 23.8);
- the gaps fall after every fifth spark and row, and nowhere else;
- every running total is right, beside its row, in one column, and never touching;
- `6 × 7` is six rows of seven, and `7 × 6` is seven rows of six;
- the sign is `×`, and lit rows are brighter than unlit ones.

### Task 2: the number pad

`wizardcastle/ui/number_pad.py`:
- `AnswerEntry` is the typed answer, as plain logic: at most three digits, no answer
  starting with 0, rub out, a whole answer put in (one of Help's choices), and "tried" (an
  answer kept on show, such as swapped digits, which the next digit replaces).
- `NumberPad` makes the keys as buttons, laid out like a phone. Number keys, the
  keyboard's number pad, Backspace, Delete, and Enter work too.
- The tick does nothing, and looks faded, until a digit is typed.

`wizardcastle/ui/button.py` gained:
- big centred text on a button (the digits);
- hidden buttons (the number keys while Help's choices show);
- buttons that are switched off (faded, and doing nothing);
- a glow from 0 to 1, for Help glowing on and off;
- arrow keys that move to the nearest button that way on a grid, while Tab still goes in
  order;
- labels that wrap onto a second line when a button is too narrow;
- a picture beside its word on a wide button (Help);
- `Dwell`, which notices when the child rests on a button;
- `focus_from_keys` and `moved_by_keys`, so the game knows whether the mouse or the
  keyboard was used last.

`wizardcastle/canvas.py` gained `draw_soft_rect`, for see-through glows and faded buttons.

Tests: `tests/test_number_pad.py`, 21 tests: typing, rubbing out, the three-digit limit,
an empty answer, a tried answer, the keyboard, the phone layout, the arrow keys, hidden
keys, and keys at least as big as the corner buttons (128 units, against 96) at every
text size and font.

### Task 3: the round screen

`wizardcastle/ui/round_layout.py` works out every place on the screen from the theme, as
in Query 1:
- **the panel** on the left (860 wide): the fact with its answer to copy on the top line,
  in a gold box; the question with the answer box on the line below; the picture below
  that;
- **Help and the pad** in the middle;
- **the castle** on the right, with the shield and the wand's row of sparks.

Everything stays above the room the caption needs: three lines of caption at the chosen
text size. So the panel reaches down to 969 at the smallest text and 861 at the largest.
The fact is written at up to 96 units, the same size for every fact, and smaller only if
12 × 12 and its answer wouldn't fit.

`wizardcastle/ui/scenery.py` draws what the play screens share: the field, the strip of
steps, the castle with its shield, and the wand. The shield grows from 40% of its full
size to full, from the ground up, as spells are finished. The Stage 1 test screen now
uses it too.

`wizardcastle/scenes/round.py` is the round screen, for both rounds:
- nothing moves while the child is thinking; the shield and the wand catch up gently
  after a right answer, or at once with reduce motion on;
- the fact is spoken but never captioned;
- the friend and caption keep the bottom left corner;
- pause works at every moment, and the screen stops moving while paused.

New theme tokens: the `key` text role (1.6 times body text, for the digits and choices),
and `fact_largest`, `pad_key`, `pad_gap`, `castle`, `wand_spark`, and `upgrade_button`.

### Task 4: the shield round

`wizardcastle/play/questions.py`, `ShieldSpellFlow`, uses `ShieldSpell` from Stage 2:
- **see it:** the friend says the answer (not captioned) and "Now you try!", and the
  question appears when the friend finishes, or as soon as the child types;
- **copy it:** a right copy gives "Now try it by yourself!", and a copy that doesn't
  match gives "Look at the top. Type the same number." (a new line);
- **remember it:** the answer at the top goes, with its picture. A slip brings both back
  with "Here it is again. Copy it once more.", and counts as needing help;
- each finished spell gets a cheer and a soft chime, reaches the learning engine, is
  saved, and grows the shield. The last one adds "You now have a protective shield! Now
  let's charge your wands!", and the wand round follows;
- a fact seen before the other way round adds "6 × 7 is the same as 7 × 6!" after its
  answer (`gameplay.md`, "Order"; a new line, `shield.turn_around`).

There is never a buzzer, a red cross, or the word "wrong".

### Task 5: the wand round

`WandQuestionFlow`, using `WandQuestion`:
- the fact is spoken, "six times seven", with RJC's turn-around hint when the learning
  engine marks it;
- a right answer gets a cheer from the script (or "Good try! You got there." after Help),
  a soft chime, and one spark;
- swapped digits get the kind line, stay in the box (paler) to look at, and don't count
  as a mistake;
- a wrong answer clears the box and moves Help on one step by itself;
- the answer time runs from when the question shows, and stops while paused (the screen
  doesn't move under the pause menu). It goes to the learning engine only without Help,
  and the engine leaves out answers over 30 seconds.

### Task 6: Help

One Help button, above the pad:
1. **The picture**, in the panel, below the question.
2. **Three choices** in place of the number keys. "Rub out" and the tick stay where they
   always are. A choice goes into the answer box, and the tick confirms it.
3. **The explanation.** The first two sentences are captioned. Then each running total is
   its own clip, and `Counting` lights each row as its total starts to be said, using the
   narrator's `part`. Without sound, the rows light one a second, after time to read the
   caption. Then `6 × 7 = 42` shows at the top to copy, and the friend says "Now you type
   it in." Pressing Help again says the explanation again. A wrong answer after it says
   the answer again.

A question can't get stuck: every path ends with a right answer (tested). Help and slips
are saved as they happen, so a child who stops comes back to the same Help step.

### Query 2 as built

`WaitPrompt`:
- after 15 quiet seconds on a wand question (`first_wait_seconds`), the friend says once
  "Take your time. You can press Help if you like.", a new line in RJC's words;
- Help then glows on and off, once every 2 seconds, until it is pressed or the question
  ends;
- only quiet time counts: not while the friend speaks, and anything typed starts the wait
  again;
- with reduce motion on, Help glows steadily.

### Task 7: choosing an upgrade

`wizardcastle/play/upgrades.py` and `wizardcastle/scenes/upgrade.py`:
- three picture buttons, with three small circles under each, filled as it is chosen in
  the level;
- the friend says "Your wand is full! Choose an upgrade.", then explains after 15 quiet
  seconds, and suggests one after 30, chosen least so far, which glows;
- resting on a choice says what it does;
- each upgrade can be chosen 3 times in a level; a full one is faded, and when all three
  are full the screen is skipped;
- upgrades are saved, and start fresh at each new level;
- the labels ("Stronger", "Further", "More often") are new lines in the script. At the
  largest OpenDyslexic text, "More often" wraps onto two lines.

### Task 8: the first playable loop

`wizardcastle/play/journey.py` (`Journey`) keeps the child's place in the loop: the shield
round, the wand round, the upgrade, the battle, after the battle, the celebration, and
every level finished. It agrees with the learning engine on resuming, and damaged data
falls back safely.

`wizardcastle/scenes/play.py` picks the screen for each step. `App.create` now opens
straight into it.

`wizardcastle/scenes/stand_in.py` stands in for the battle (the wizards win straight
away, then "Keep going" or "Stop here") and for the celebration (the friend celebrates,
and names the next wizard and baddies).

Saving happens:
- after every answer, every Help step and slip, every upgrade, and every battle;
- on "Stop here" and on closing the window.

The profile is now version 3, with a `play` field. Older profiles are upgraded with
nothing lost.

`App.tick` moves the game on one step without drawing, so tests can play quickly.

Tests:
- `tests/test_play_questions.py`, 306 tests (most are every path through a spell, and 200
  random children on wand questions): every path ends right, Help in order, the counting,
  the wait, and the upgrades;
- `tests/test_round_screen.py`, 31 tests, through the real screens with keys and clicks:
  - the game opens into the shield round;
  - spells reach the learning engine and are saved, and slips work;
  - the wand round follows, with the chime and the spark;
  - answer times leave out a 20-second pause;
  - swapped digits are kind, Help goes in order on screen, and the rows light in step
    with the voice;
  - the wait prompt is said once, glows on and off, and glows steadily with reduce motion;
  - the keyboard works, and pause works mid-sentence and mid-cheer;
  - the caption never hides anything, for every round line at every text size and font;
  - the upgrade screen, and choices and upgrades are spoken when the child rests on them;
- `tests/test_play_loop.py`, 10 tests:
  - the journey's steps and saving;
  - a simulated child plays the whole of level 1 through the real screens, with slips,
    Help, choices, and swapped digits, until the celebration and level 2's first round;
  - a child who is never right still finishes every question;
  - stopping mid-question (closing the window), mid-spell ("Stop here"), and after a
    battle, then starting again, comes back to the same place;
  - the celebration comes back if the window closes during it.

**The simulated level.** Three children played level 1 through the screens:
- right 70% of the time: 5 battles, 222 seconds of game time;
- right 95% of the time: 4 battles;
- right 40% of the time: 7 battles.

Each took under a second, because nothing is drawn. Level 1 in 4 battles looked lower than
`gameplay.md`'s "at least 5". Stage 2's simulation confirms both: with three battles at a
sitting, level 1 takes 5 battles; in one long sitting, 4, because only a sitting's first
shield spell must be a known fact. `gameplay.md` now says so.

### Task 9: the checks

**Screen-check.** `tools/play_moments.py` adds 20 moments, and `tools/screen_check.py`
gained `--only` and `screen_checks/overview.png`, which has every moment at the usual
settings on one sheet. The moments:
- the shield round: see it, copy it, remember it, after a slip, and the last spell;
- the wand round: the question, typed, swapped digits, the cheer, keyboard focus, and
  the wait;
- Help: the picture, the choices, the counting, the explanation, and 12 × 12;
- the upgrade, and its suggestion;
- the battle and celebration stand-ins;
- the pause menu over a question.

All were drawn in both fonts at three text sizes, the counting and 12 × 12 at all four,
with the colour-blindness views and grey. I looked at every sheet. What I found and fixed:
- the fact's parts spread too far apart (fixed with the fact's own spacing);
- at the largest OpenDyslexic text, the upgrade labels overlapped (they now wrap, and the
  buttons grow as far as there is room), and the question mark stuck out of its box (the
  box is now 1.4 times the fact's height);
- 12 × 12's sparks were 20.6 units at the largest text, under the smallest allowed
  (the panel's padding and the fact's size now leave room: 23.8).

After the fixes, nothing is cut off, overlapping, or under the caption, and the gold and
cream boxes, the lit rows, and the faded tick are all clear in grey and with each kind of
colour blindness.

**Frame rate** at this Mac's full resolution (3456 by 2160), in a hidden window:

| Screen | Each frame | Frames a second |
|---|---|---|
| shield round | 14.1 ms | 71 |
| wand question | 14.3 ms | 70 |
| counting | 15.8 ms | 63 |
| 12 × 12 | 15.3 ms | 65 |
| the wait, with Help glowing | 15.0 ms | 66 |
| upgrade | 13.8 ms | 72 |

The first frame takes about 0.8 seconds, while every picture is drawn for the first time.
All are inside the 16.7 ms a frame that 60 frames a second needs, but the counting is
close. If a later stage adds to these screens, keeping the still background as a picture
would win back a few milliseconds.

**Playtest-simulation** (the whole loop, three personas, the mistake path, and the
look-away path):

- **Dana (dyslexia).** Every instruction is spoken and captioned, and the fact is spoken.
  Digits and pictures carry the rest.
  - Should-fix, done: Help's three choices were only written. Resting on one now says its
    number.
  - Carried to Stage 8: the very first "Now you try!" doesn't say to use the number pad,
    so the tutorial level should show it once (now in `PLAN.md`, Stage 8).
- **Milo (dyscalculia).** The picture comes with every taught fact and with Help, always
  the same, with groups of five. The counting is in step with the voice and written
  beside each row, and the three choices are close together.
  - Should-fix, raised as Query 4: a child who swaps the digits again and again hears the
    same words each time, and Help never moves on by itself.
- **Alex (ADHD).** One focus (the panel). Nothing moves while thinking, except Help's glow
  after a long wait, which RJC chose. Feedback is immediate, and pause and coming back
  are safe.
  - Should-fix, raised as Query 3: in the shield round, a child who drifts off gets no
    prompt, because RJC's words mention Help, which the shield round doesn't have.
- **Mistake path:** no buzzer, no "wrong". A wrong answer clears quietly and Help steps in.
- **Look-away path:** in the wand round, one gentle word and a glow. In the shield round,
  nothing yet (Query 3). Pausing, stopping, or closing the window always comes back to the
  same question.

The single most valuable change was the spoken choices, which is done.

**Accessibility review** of everything a child sees and hears:
- **Dyslexia:** pass. Text is minimal, in the theme's font, left-aligned. Captions show
  the friend's words but not the fact, and every instruction is spoken.
- **Dyscalculia:** pass. One problem at a time, a consistent picture, at most three
  choices, and nothing to hold in mind.
- **ADHD:** pass. One focus, no motion while thinking, and immediate kind feedback.
- **Cross-cutting:** pass.
  - No timers: the answer time is never shown.
  - Keys of 128 units.
  - Colour is never the only signal: lit rows also have totals, the answer to copy also
    sits on the top line, and a switched-off tick also does nothing.
  - Contrast: the pale `?` and tried digits use `text_soft`, which passes 4.5 to 1.
  - Reduce motion: the shield and wand change at once, rows only brighten, and Help glows
    steadily.
- Nice-to-have, not done:
  - the wand's sparks use the same picture as a fact's sparks. They are kept apart, small,
    in their own box on the right, with a wand picture, but children should be watched in
    Stage 7 to check none reads them as an answer;
  - a cloud in the field picture peeks out behind Help.

Verdict: ready for RJC to try, with Queries 3 and 4 to settle.

**Voice.** `python -m tools.make_voice` made the 140 new clips with Joelle (Enhanced) in 45
seconds. `--check` shows 1,324 clips and none missing.

**All tests:** `conda run -n py313 python -m pytest -q` gives 836 passed and 1 warning (58
lines in the script are not used yet: later screens use them), on three runs in a row.

Before Stage 4 there were 429 tests. The two that checked the profile version now expect
version 3.

`ruff format --check` gives "85 files already formatted", and `ruff check` gives "All
checks passed!". No comment or docstring line is over 72 characters.

### Decisions made in this prompt (Claude's, for RJC to change)

- **The remember step** hides the picture as well as the answer, because the picture
  shows the answer to anyone who counts it.
- **A choice from Help** goes into the answer box, and the tick confirms it, so every
  answer is confirmed the same way.
- **Enter** is the tick, unless the child moved round the pad with the keyboard. (Found
  in testing: after clicking 4 and 2, Enter pressed 2 again.)
- **The answer time** runs from when the question shows, as in the school check.
- **The stand-ins' words:** "The battle is coming soon. This time, the wizards win
  straight away!", and "You have finished every level! Well done!" after level 12.
- **The upgrade the friend suggests** is the one chosen least so far.

### Files changed

New:
- `wizardcastle/play/` (`__init__.py`, `questions.py`, `upgrades.py`, `journey.py`);
- `wizardcastle/scenes/round.py`, `upgrade.py`, `stand_in.py`, and `play.py`;
- `wizardcastle/ui/sparks.py`, `fact.py`, `number_pad.py`, `round_layout.py`, and
  `scenery.py`;
- `tools/play_moments.py`;
- `tests/play_helpers.py`, `test_sparks.py`, `test_number_pad.py`,
  `test_play_questions.py`, `test_round_screen.py`, and `test_play_loop.py`.

Changed:
- `wizardcastle/app.py`, `canvas.py`, `saves.py`, `text.py`, and `theme.py`;
- `wizardcastle/ui/button.py` and `wizardcastle/scenes/foundations.py`;
- `tools/screen_check.py`;
- `tests/helpers.py`, `test_saves.py`, and `test_learning_progress.py`;
- `config/script.toml`: new lines `shield.copy_this`, `shield.turn_around`,
  `wand.take_your_time`, `help.button`, the three `upgrade.label_*`, and
  `stand_in.battle` and `stand_in.all_done`;
- `gameplay.md` (twelfth draft), `PLAN.md`, the stage document, and the `question-screen`
  skill.

### Left open

- **Queries 3 and 4,** in the stage document.
- **RJC's look at the pictures,** `screen_checks/overview.png` first, and RJC trying the
  game: `conda run -n py313 python -m wizardcastle` (Escape pauses).
- **Carried forward:** the first-time pad instruction (Stage 8), and watching whether
  children read the wand's sparks as an answer (Stage 7).
- **Git:** `wizardcastle/speech/` (six files from Stage 3) is still not in git, although
  the committed game imports it. `assets/art_prompts/` is not in git either. Nothing in
  this stage is committed.
