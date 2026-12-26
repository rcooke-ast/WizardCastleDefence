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

## 24 December 2026: Prompt 2

RJC answered Queries 3 and 4 (both as recommended), asked for a list of things to
playtest with steps to follow, decided on Microsoft Azure for the final audio, and
reported a playtest: "it worked well", with one problem. On the upgrade screen, the mouse
resting on a choice cut off "Your wand is full! Choose an upgrade." RJC asked that the
friend is never cut off, there or anywhere. RJC's words are in the stage document's
record. No new query was needed.

### The friend is never cut off

`wizardcastle/speech/narrator.py`: anything said while the friend is speaking now waits
until they have finished.
- **The waiting list.** The narrator has a list of utterances waiting their turn, and
  `busy` and `speaking` count it. `say` returns the utterance, so a screen can follow it,
  and `is_waiting` says whether it has started.
- **Only the newest waits.** With `replace_waiting=True`, a new utterance takes the place
  of anything still waiting. Nothing is cut off, because the child never heard any of it.
  The round screen uses this for its answers to what the child does, so the friend never
  falls behind.
- **The speaker button and S key.** While the friend speaks, they now say the line again
  once the friend has finished, instead of starting it again at once. Pressing twice adds
  nothing more.
- **Pausing** is the one exception: `stop()` silences the friend and forgets what was
  waiting, because the whole game stops. "Stop here" lets the friend finish asking, then
  says goodbye; the game still closes within 8 seconds.
- **Resting on a choice** speaks only when the friend is quiet. This applies to Help's
  three choices and the upgrades, so "Your wand is full! Choose an upgrade." is always
  heard in full. That was RJC's finding.
- **The counting in Help** now waits for the explanation to start, and no row lights
  early. If the explanation is said again (the speaker button), the rows count again in
  step. "Now you type it in." follows the counting only if nothing else is waiting and
  the question isn't done. If a right answer replaces an explanation that never started,
  every row lights quietly and the answer shows.

### Query 3: a child who waits in the shield round

`ShieldSpellFlow.waiting_says` and `glows_answer`:
- after 15 quiet seconds while copying (or copying again after a slip), the friend says
  once "Take your time. Copy the answer from the top." (a new line), and the gold answer
  at the top glows on and off until the copy is done;
- while remembering, the friend says once "Take your time. Try it by yourself." (a new
  line);
- each step has its own wait, so the round screen starts a new `WaitPrompt` when the
  spell's step changes;
- with reduce motion on, the answer glows steadily.

The wand round's wait (Query 2) now goes through the same `waiting_says`.

### Query 4: swapped digits again and again

- **In the wand round,** the second swap on a question says the same kind words, then
  Help moves on by itself: "Those are the right numbers! Look at the order. Here is a
  picture to help." It counts as Help. Each swap after that moves Help on one more step,
  as a wrong answer does, so a child can never go round and round. At the explanation,
  where the answer shows to copy, a swap gets only the words.
- **In the shield round,** a second swap while remembering brings the answer back to copy,
  as a slip does (new: `ShieldSpell.slip()`). While copying, the answer is showing, so
  swaps only get the words.

RJC wants to see how this feels in playtesting: it is task 5 on the playtest list.

### The playtest list, and a way to start anywhere

- `claude_prompts/WCD_basegame_stage4_playtest.md` has 14 things for RJC to try. Each
  says how to start, what to do, what to look and listen for, and has an `RJC:` line.
- `tools/playtest.py` starts the game for a playtest:
  - its own save folder, `~/.WizardCastleDefence-playtest/`, so it never touches a
    child's real progress;
  - `--fresh`, `--level 1-12`, and `--at shield|wand|upgrade|battle|celebration`, where a
    pretend child who is always right plays the battles before, so the game is just as it
    would be;
  - `--window`;
  - settings for one run: `--font`, `--text-size`, `--reduce-motion`, `--no-captions`,
    and `--no-sound`.
- The `stage-workflow` skill and the stage template now end every stage with a playtest
  list like this one.

### Azure for the final audio

Recorded in `gameplay.md` ("The final voice"), `PLAN.md` (Stage 11, and a note in Stage 8
on typed names), and the `narration-pipeline` skill: Joelle stays until the names and the
script are final, then every line is made with Microsoft Azure text to speech, kept in
`assets/audio/`, and committed.

All the game's speech today is 1,308 clips and 55,875 characters, about a ninth of the
500,000 free characters a month that RJC mentions. Things to settle then are listed in
`PLAN.md`:
- which voice (Azure has British voices, including a child's, to listen to);
- one player's name made with the rest;
- the key kept out of git;
- the Mac's voice as a fall-back.

Making a child's name with Azure sends it to Microsoft. `PLAN.md` notes that this is a
grown-up's choice.

### Screen-check

Two new moments: `shield_waiting` (the answer glowing, with the friend's words) and
`wand_swapped_twice` (the picture after a second swap). Four moments now wait for the
friend's words before the picture is taken: the goodbye, Help's choices, the upgrade, and
the stand-ins. Before, the pictures caught the friend still finishing the line before. The
tool opens the Stage 1 test screen first, so its words now stop before a play screen
opens, as they would in the game.

I looked at the whole set (`screen_checks/overview.png`): nothing cut off or overlapping,
and every caption is the one meant.

### Tests

`conda run -n py313 python -m pytest -q` gives 854 passed, 1 warning (lines not used
yet), on three runs in a row.

New and changed tests:
- **`tests/test_speech_narrator.py`, 24 tests:**
  - the friend is never cut off, and only the newest thing waits;
  - pausing silences the friend and what was waiting;
  - the speaker button never cuts off;
  - "Stop here" finishes the question, then says goodbye;
  - five tests from Stage 3 now let the test screen's words finish before saying
    something new.
- **`tests/test_play_questions.py`, 310 tests:** the wait words for each step of both
  rounds, a second swap bringing the picture (and then each further step), and a second
  swap while remembering bringing the answer back.
- **`tests/test_round_screen.py`, 34 tests:**
  - a child who waits while copying, then while remembering;
  - two swaps bringing the picture on screen;
  - RJC's case: resting on a choice as the upgrade screen opens never cuts off "Your wand
    is full!";
  - the explanation waiting its turn with no row lit early;
  - an upgrade's words waiting for the friend.
- **`tests/test_playtest_tool.py`, 7 tests:** every `--at` step is reached, a later level
  is reached, and the playtest never uses the real save folder.

`ruff format --check` and `ruff check` pass, and no comment or docstring line is over 72
characters. The voice clips for the two new lines were made with Joelle: 1,326 clips,
none missing.

### Files changed in Prompt 2

- **New:** `tools/playtest.py`, `tests/test_playtest_tool.py`, and
  `claude_prompts/WCD_basegame_stage4_playtest.md`.
- **Code:**
  - `wizardcastle/speech/narrator.py`;
  - `wizardcastle/scenes/round.py` and `wizardcastle/scenes/upgrade.py`;
  - `wizardcastle/play/questions.py` and `wizardcastle/learning/answers.py`
    (`ShieldSpell.slip`);
  - `config/script.toml` (two new lines);
  - `tools/play_moments.py` and `tools/screen_check.py`.
- **Tests:** `tests/test_speech_narrator.py`, `test_play_questions.py`, and
  `test_round_screen.py`.
- **Documents:**
  - `gameplay.md` (thirteenth draft) and `PLAN.md`;
  - the stage document;
  - the `narration-pipeline` and `stage-workflow` skills, and the stage template.

### Left open

- RJC's playtest, from the list.
- Carried forward:
  - the first-time pad instruction (Stage 8);
  - watching whether children read the wand's sparks as an answer (Stage 7);
  - what the button to hear a typed name says once the final voice comes from Azure
    (Stage 8, with `gameplay.md` Query 10);
  - the Azure audio itself (Stage 11).
- Git: `wizardcastle/speech/` is in the "working on stage 4" commit now.
  `assets/art_prompts/` is still not in git. Nothing from Prompt 2 is committed.

## 24 December 2026: Prompt 3

RJC asked for two changes before playtesting the list. RJC's words are in the stage
document's record. No query was needed.

### The fact again after a right answer

After every finished question, in both rounds, the friend says:
- the cheer;
- the fact with its answer, spoken but not captioned, because the question line already
  shows it;
- "Next question." (a new line, `cheer.next_question`).

So the friend says "Well done! One times four is four. Next question.", and the caption
reads "Well done! Next question."

The last question of a round leads on instead. In the shield round that is "...You now
have a protective shield! Now let's charge your wands!"; in the wand round, it is the
upgrade.

The flows give the cheer and the fact (`well_done`), and the round screen adds "Next
question." when another question follows. Each question now takes about two seconds
longer, as the friend says more. The friend is never cut off, so the next question waits.

### The shield covers the castle and the wizards

The castle's corner now follows RJC's battle picture,
`assets/art_prompts/scene/check_shield_layout.png`:
- **The scene.** The castle sits on the right, with the child's wizard at the gate and two
  stone spots just in front, towards the forest. Until the wizard designer (Stage 8), the
  wizard is `wizard_parts/wizard_base`, the template every wizard is built from.
- **The shield** is a dome centred just past the castle's far side, as in the battle.
  - **At its smallest,** it covers the castle, the wizard, and the spots (`shield_rects`
    works out the height so every corner is inside).
  - **As it charges,** it grows out towards the forest and the sky. Fully charged, it is
    about twice its smallest height and fills the corner, with a gap from the number pad.
  - **The shield round** starts at the smallest shield (before, there was none) and grows
    a step with each spell. In the wand round, the upgrade, and the stand-ins it is full.
  - **Drawing order:** the wizard is drawn in front of the shield, so it stays bright, as
    `gameplay.md` says for the battle.
- **Room for it.** The question panel is now 780 wide (it was 860), so the corner is 560.
  The fact still fits at every size: OpenDyslexic at the middle size goes from 96 to 95.8.
  12 × 12's sparks are unchanged, at 23.8 to 30.6 units.
- **Drawing it.** The shield picture is drawn once at full size, and a growing shield is
  shrunk from it, keeping the last size. Before, each in-between size drew the picture
  afresh, which would have stuttered and filled the picture cache.

New theme sizes: the castle is now 230 (it was 360); `gate_wizard` is 125, and `spot` is
110.

### Checks

- **Screen-check:** all 30 moments were redrawn in both fonts at three text sizes, and the
  castle's moments at all four. Nothing is cut off or overlapping, the wizard and spots
  are under the shield at every step, and the caption after a right answer reads "...Next
  question.".
- **Frame rate** at this Mac's full resolution:

  | Screen | Frames a second |
  |---|---|
  | shield round | 72 |
  | waiting, with the answer glowing | 71 |
  | wand question | 67 |
  | upgrade | 70 |
  | counting | 61 |
  | 12 × 12 | 62 |

  The counting is close to the 60 limit (16.3 ms a frame, against 16.7). If it matters, or
  for the battle in Stage 5, keep the still background as one picture.
- **Voice:** the clip for "Next question." was made with Joelle: 1,327 clips, none missing.
- **Tests:** `conda run -n py313 python -m pytest -q` gives 864 passed, 1 warning (lines
  not used yet), on three runs in a row.
  - `tests/test_round_screen.py`: the smallest shield covers the castle, the wizard, and
    the spots at every text size and font; the full shield is bigger both ways and clear
    of the pad, Help, and the wand; the fact and "Next question." are said after a right
    answer; the last question leads on.
  - `tests/test_play_questions.py`: the fact follows the cheer in both rounds.
- **Style:** `ruff format --check` and `ruff check` pass, and no comment or docstring line
  is over 72 characters.

### Files changed in Prompt 3

- **Code:**
  - `wizardcastle/play/questions.py` and `wizardcastle/scenes/round.py`;
  - `wizardcastle/ui/round_layout.py` and `wizardcastle/ui/scenery.py`;
  - `wizardcastle/scenes/upgrade.py` and `wizardcastle/scenes/stand_in.py`;
  - `wizardcastle/theme.py` and `config/script.toml`.
- **Tests:** `tests/test_round_screen.py` and `tests/test_play_questions.py`.
- **Documents:**
  - `gameplay.md` (fourteenth draft) and `PLAN.md` (Stage 4, and the gate wizard in
    Stage 8);
  - the stage document, and the playtest list (tasks 1 and 4 now listen for the fact and
    "Next question.", and task 1 looks at the shield);
  - the `question-screen` skill.

### Left open

- RJC's playtest of the 14 tasks.
- Carried forward, as before:
  - the first-time pad instruction (Stage 8);
  - children and the wand's sparks (Stage 7);
  - typed names once the voice comes from Azure (Stage 8);
  - the Azure audio (Stage 11);
  - the child's own wizard at the gate (Stage 8).
- Nothing from Prompt 3 is committed.

## 25 December 2026: Prompt 4

RJC played the 14 things to try ("Overall, the game feels good to play") and asked for
changes on the `RJC:` lines of `claude_prompts/WCD_basegame_stage4_playtest.md`. RJC's
words are quoted in the stage document's record. Every change is built, except "More help"
on the Help button, which doesn't fit at the larger text sizes: that is Query 5, in the
stage document.

Checking every `RJC:` line also found RJC's answer to `gameplay.md` Query 10 (a typed
name that sounds wrong). It had been in the file since the end of Stage 3, but no one had
recorded it. It is now recorded and settled, and noted for Stage 8.

The tests at the start of this prompt: 858 passed and 6 failed, all because RJC changed
"Let's charge the shield!" to "...Are you ready?" and the tests had the old words written
in. The tests now read the words from the script.

### The child listens first

RJC: "it should not be possible to interact with the game until the friend has finished
speaking ... a general principle that should be applied throughout the game".
- **`narrator.holding`**: whether the child waits for the friend. It is true while the
  friend says something, and while something waits its turn, including the pause between
  messages.
- **Buttons that wait.** `Button(waits=True)` is the default, and
  `ButtonGroup(waits_for=...)` fades those buttons and ignores their presses while the
  friend speaks. The focus ring still moves. The round screen, the upgrade, and the
  stand-ins wait. The round screen's `accepting()` also checks `holding`, so the number
  keys on the keyboard wait too.
- **Never waiting:** the speaker button, the pause button, the settings button, and the
  pause menu. New `Scene.pause_button()` and `settings_button()` make the corner buttons
  in one place, replacing three copies.
- **The fade** is the same look as the tick before a digit is typed, so faded always means
  "not now". It is drawn in faded colours, with the picture see-through. Covering each
  button with a see-through layer cost about 1.5 ms a frame. The first try at drawing
  only the pictures see-through left pale squares around them, seen in the screen-check
  pictures and fixed.
- **Asides.** Words the child asks for by resting on a choice (Help's numbers, what an
  upgrade does) are said with `aside=True`. They start at once, never hold the child up,
  and the speaker button doesn't repeat them: it repeats the question. Choosing an upgrade
  while its words are being said doesn't say them twice.
- **The speaker button** (task 8): pressing while the friend speaks says it again once,
  after they finish. Pressing while the friend is already saying it again adds nothing. A
  test presses all the way through both and counts two starts. With the new rule taken
  out, it counted six.

### The friend takes their time

- **Pauses** (`[speaking]` in `config/tuning.toml`, new, read by `config.py`):
  `between_messages_seconds = 1.0`, `between_sentences_seconds = 0.3`. The narrator has a
  new `RESTING` state between the parts of one utterance. Something said within a second
  of the friend finishing waits for the pause. `narrator.BREAK` starts a new message within
  one utterance. This is used before "You now have a protective shield!", after the first
  swap's words when the picture follows, in the battle's stand-in, and before the next
  wizard at the end of a level.
- **"Let's charge the shield! Are you ready?"** is said as its own utterance, so the
  friend pauses a second before the first fact. The speaker button then repeats the fact,
  not the greeting.
- **Counting** (task 6): `counting_seconds_per_number = 1.25`. Each running total is
  followed by `Pause(beat=1.25)`, so each number starts 1.25 seconds after the one before,
  or 0.3 seconds after a long one finishes. Without sound, the rows light at the same
  pace.
- **One message at a time in the caption**: a caption now shows only the message being
  said. That keeps the celebration's bubble from covering the question panel at the
  largest sizes, which a test found. Without sound, the messages show one after another,
  each long enough to read.
- **Resting on a choice** says it after 0.25 seconds (it was 0.6), from one value,
  `button.POINT_SECONDS`.

### Fresh words

- `config/script.toml`: `words` can be a list. `Line.ways`, `Script.speech(id, way)`, and
  `Script.speeches(id)` handle it, with clear messages for an empty list or a "spoken" list
  that doesn't match. `narrator.speech(id)` picks a way at random, never the way it used
  last time for that line.
- **New and changed lines:**
  - `cheer.right` (12 ways, replacing the four cheer lines) and `cheer.good_try` (4);
  - `shield.next` and `wand.next` (8 each, replacing `cheer.next_question`), each with its
    own "Let's keep charging the shield!" or "...wands!";
  - the three waiting lines (3 each, with RJC's "There's no rush...");
  - `shield.start`, `shield.done`, and `pause.goodbye` (3 each, RJC's first);
  - `level.celebrate`, `level.next_baddies`, and `level.new_wizard` (3 each), in RJC's
    order;
  - `wand.swapped` and `help.choices` in RJC's words;
  - `help.more` ("If you need more help, just ask!");
  - `help.turn_around` in RJC's words.
- **Instructions keep one way.** "Now you try!", "Now try it by yourself!", the Help
  lines, and the upgrade lines, so a child always hears the same words for the same thing.
  The script's header explains how to add ways.
- **`{digits}`**, a new gap: the digits as typed, "6 and 3" (spoken "six and three"), or
  "1, 0, and 8". Every swapped answer a child can type (41 of them) gets its clip.

### Help, the hint, and the upgrade

- **The turn-around hint** ("Other feedback"): the wand question is only the fact. Help's
  first step shows the picture and says "7 × 11 is the same as 11 × 7. Do you remember
  that one?" for a fact seen the other way round, or "Here is a picture to help."
  otherwise, then "If you need more help, just ask!" The shield round keeps its hint,
  because there the fact is being taught.
- **"More help" on the button** (task 5): built, measured, and taken out. The Help button
  is 420 wide, with 276 beside its picture. "Even more help" needs 327 at the middle size,
  and "More help" needs 419 at the largest OpenDyslexic size. Query 5 has the
  recommendation and the other ways. A test now checks that the word "Help" fits at every
  size and font.
- **The upgrade suggestion** (task 9): it glows on and off every 2 seconds, steadily with
  reduce motion (`UpgradeHelp.glow`, and a shared `questions.pulse`). Its glow reaches 3
  times as far (`Button(glow_reach=...)`), so it shows on the grass instead of being gold
  on gold. A chosen upgrade still glows steadily.
- **The celebration** (task 12): "You did it! The castle is safe! Wait a moment, it looks
  like some trolls are coming to attack the castle!", a pause, then "Don't worry, Tam is
  here to help you! Let's get ready to defend the castle!"

### Tools

- `tools/playtest.py`: `--at hint`, a wand round that starts with a fact seen before the
  other way round. It chooses one that isn't a square and has the biggest numbers, such as
  10 × 4 at level 3.
- `tools/play_moments.py`:
  - moments wait for the friend before each thing the child does, as a child must;
  - new moments: `wand_listening` (the pad faded), `help_hint`, `upgrade_ready`,
    `battle_stand_in_ready`, and `celebration_helper`;
  - `upgrade_suggest` is caught after the friend has finished, at the glow's brightest.
- `tools/screen_check.py`: each picture starts from a new player (the end of a level was
  changing where the next moment started), and the friend's choice of words is seeded, so
  the pictures are the same every run.
- `tools/voice_sample.py`: `cheer.right` in place of the old cheer line.

### Checks

- **Tests:** `conda run -n py313 python -m pytest -q` gives 907 passed, 1 warning (lines
  not used yet), on three runs.
  - `tests/test_speech_narrator.py`:
    - the pauses between messages and sentences;
    - a break within one utterance;
    - the counting beat;
    - never the same way twice;
    - `holding`, and asides;
    - RJC's speaker test.
  - `tests/test_round_screen.py`:
    - nothing answered while the friend speaks, with speaker and pause still working;
    - the pause before the first fact;
    - the hint with Help;
    - the counting at 1.25 seconds a row;
    - the Help word fitting;
    - no upgrade chosen while the friend speaks;
    - the suggestion pulsing, and steady with reduce motion;
    - "Keep going" waiting;
    - the celebration's order;
    - every caption fitting, now with every way of every line and the longest names, on
      both screens.
  - `tests/test_play_questions.py`: Help's words, the hint, the pulse, and the counting
    pace without sound.
  - `tests/test_speech_script.py`: lists of ways, their mistakes, `{digits}`, and every
    way having its clip.
  - `tests/test_play_loop.py`, `tests/play_helpers.py`, and
    `tests/test_playtest_tool.py`: the simulated child waits for the friend, as a child
    must.
- **Style:** `ruff format` and `ruff check` pass on `wizardcastle`, `tools`, and `tests`.
- **Screen-check:** all 34 moments, in both fonts, at all four text sizes, and with each
  kind of colour blindness and in grey (`screen_checks/overview.png`). I looked at them:
  nothing cut off or overlapping. The fade shows in grey and with colour blindness, and
  the suggestion's wide glow is easy to see. Two things were found and fixed: the pale
  squares, and pictures caught before the friend's words appeared, after the new pause.
- **Frame rate** at this Mac's full resolution, in a hidden window, the same way as
  before:

  | Screen | Each frame | Frames a second |
  |---|---|---|
  | shield round, friend speaking | 14.2 ms | 71 |
  | wand question, pad faded | 15.3 ms | 65 |
  | wand question, pad bright | 15.0 ms | 67 |
  | counting, everything faded | 16.6 ms | 60 |
  | 12 × 12 | 16.3 ms | 61 |
  | upgrade, suggestion glowing | 15.5 ms | 65 |

  The counting is at the 60-frame limit, as it was in Prompt 3 (16.3 ms). For Stage 5,
  keeping the still background as one picture would win back time.
- **Voice:** `python -m tools.make_voice` made 268 new clips with Joelle (1,449 in all,
  none missing). All the game's speech is now 60,879 characters, about an eighth of
  Azure's free month.
- **How long the child listens** between questions, with Joelle's real clips: from
  pressing the tick to the next question being ready takes 8.3 seconds on average in the
  wand round (7.8 to 8.7) and 9.8 in the shield round (9.5 to 10.2). Most of that is the
  cheer, the fact again, the "next" line, the second's pause, and the next question. RJC
  asked for more time, so it is unchanged, but it is on the playtest list (task 16).
- **Accessibility review** (weaknesses first):
  - should-fix: "just ask" doesn't say what to do, since a child can't ask out loud, so
    it is in Query 5, with "press Help again" recommended;
  - to watch: the listening time above;
  - nice-to-have: RJC's longer wordings (12 and 15 words) could be shorter ("Which one do
    you think is right?", "6 and 3 are the right numbers! What order do they go in?");
  - nice-to-have: some cheers praise the child ("You're amazing!") rather than the effort.
    Effort praise holds up better for children who struggle, so this is to watch with
    children in Stage 7;
  - nice-to-have: "attack the castle" and "the next challenge" are a little stronger than
    the game's usual "silly baddies";
  - nice-to-have: a key pressed while the friend speaks is ignored without a sound. A
    confident child who types during "six times seven" types again.

  Everything else passes. Verdict: ready for RJC's playtest.
- **Playtest-simulation** of the changes:
  - **Dana (dyslexia):** hears every message, with a pause to take each in, and reads one
    short caption at a time. The faded pad tells Dana when to listen without any reading.
    "Just ask" could puzzle a literal reader (Query 5).
  - **Milo (dyscalculia):** the counting is slower, and the hint comes only with Help, so
    the question is one fact to hold, not two. "6 and 3 are the correct numbers"
    names the digits without giving the answer.
  - **Alex (ADHD):** fresh words help keep attention, but there is more listening between
    questions (about 8 seconds). Pressing during the friend's words does nothing, which
    could frustrate. The fade shows why. The look-away path is unchanged: the waiting words
    vary, and Help still glows.

### Decisions made in this prompt (Claude's, for RJC to change)

1. Pausing never waits: the pause button, Escape, and the pause menu, so a child can
   always stop. The speaker button never waits either.
2. Only presses wait: the focus ring still moves with Tab and the arrows while the friend
   speaks.
3. Asides: hearing a choice's number or an upgrade's words never holds the child up, and
   the speaker button repeats the question, not the number.
4. Instructions keep one way of saying them, and only praise, encouragement,
   celebrations, and the goodbye vary. I added a few ways of my own (such as "Great
   remembering!", "Well done for keeping going!", and "The shield is ready!"), all in
   `config/script.toml` to change.
5. A 0.3-second pause between sentences, as well as RJC's second between messages.
6. Counting at 1.25 seconds a number, the slower of RJC's two suggestions.
7. A response to a very quick answer also waits for the second's pause. The chime is
   immediate.
8. The suggested upgrade's glow reaches three times as far as other glows.
9. After a second swap: the swapped words, a pause, then the picture's words.

### Files changed in Prompt 4

- **Code:**
  - `wizardcastle/speech/narrator.py`, `script.py`, `names.py`, and `numbers.py`;
  - `wizardcastle/play/questions.py` and `upgrades.py`;
  - `wizardcastle/scenes/base.py`, `round.py`, `upgrade.py`, and `stand_in.py`;
  - `wizardcastle/ui/button.py`, `wizardcastle/canvas.py`, `wizardcastle/text.py`,
    `wizardcastle/config.py`, and `wizardcastle/app.py`.
- **Config:** `config/script.toml` (with RJC's own edits kept) and `config/tuning.toml`
  (`[speaking]`).
- **Tools:** `tools/playtest.py`, `play_moments.py`, `screen_check.py`, and
  `voice_sample.py`.
- **Tests:** `tests/test_speech_narrator.py`, `test_speech_script.py`,
  `test_round_screen.py`, `test_play_questions.py`, `test_play_loop.py`,
  `test_playtest_tool.py`, and `play_helpers.py`.
- **Documents:**
  - `gameplay.md` (fifteenth draft), with Query 10 settled, and `PLAN.md` (Stages 4, 8,
    and 10);
  - the stage document (Query 5, and the record of Prompt 4);
  - the second part of the playtest list (tasks 15 to 24);
  - the `question-screen`, `narration-pipeline`, and `input-navigation` skills.

### Left open

- Query 5 (the Help button's word, and "just ask"), and RJC's second playtest.
- Carried forward:
  - school check practice and waiting for the friend (Stage 10);
  - the first-time pad instruction (Stage 8);
  - children and the wand's sparks (Stage 7);
  - typed names with the Azure voice (Stage 8);
  - the Azure audio (Stage 11);
  - the child's own wizard at the gate (Stage 8).
- Nothing from Prompts 3 and 4 is committed. `tools/playtest.py`,
  `tests/test_playtest_tool.py`, and `assets/art_prompts/` are still not in git.

## 25 December 2026: Prompt 5

RJC answered Query 5 (as recommended) and played the second playtest list, tasks 15 to 24
("The playability of this version is much better"). RJC's words are quoted in the stage
document's record. RJC had committed everything from Prompts 3 and 4 ("working on stage
4"), and changed one line of the script: "Good news! {wizard} has come to help you." That
change is kept.

### "Press Help again" (Query 5)

- `help.more` is now "If you need more help, press Help again." The friend says it after
  "Here is a picture to help.", and after the turn-around hint.
- The Help button still says "Help" at every step. The tests check RJC's exact words, and
  the screen-check moment reads them from the script.

### At least five ways (tasks 17 and 22)

RJC: "It might be good to have at least 5 for every phrase that can be used in the game,
except for the phrases that we want to keep consistent."
- **22 lines now have at least five ways:**
  - in this stage: the cheers (15), "good try" (6), the two "next" lines (8 each),
    `shield.start`, `shield.done`, `wand.start`, the three waiting lines, `wand.swapped`
    (RJC's two ways first), the three end-of-level lines, `battle.after` (every way ends
    "Keep going, or stop here?"), and `pause.goodbye`;
  - for later stages: `back.welcome`, `names.lovely`, `battle.charge_shield`,
    `battle.turned`, `battle.beaten`, and `school.finished`.
- **Lines that keep one way:** the instructions, Help's words (RJC: "Let's keep these as
  they are"), the upgrades, the pause menu, and the lines that explain something new,
  such as `battle.mixed` and `battle.coming_back`. The script's header says why.
- **New cheers about effort,** to balance the ones about the child: "Great thinking!", "You
  remembered it!", and "Super work!".
- **New ways for swapped digits:** "{digits} are the right numbers! What order do they go
  in?", "So close! {digits} are the right numbers. Which one comes first?", and "You've
  got the right numbers, {digits}. What order should they be in?". Each names the digits
  and asks about the order, without giving the answer.
- `tools/make_voice.py` made 306 new clips with Joelle: 1,755 in all, none missing, and
  78,983 characters (about a sixth of Azure's free month).

### Deferred work (task 23)

- **`deferred_work.md`** (new, at the top of the project). It starts with RJC's finding:
  with no sound, the buttons wait while a caption is shown for reading. Looking into it
  found two causes:
  - the question isn't captioned (it is written large), so nothing shows, yet the buttons
    wait 1.5 seconds;
  - the speaker button glows only while the voice is heard, not while a caption is shown
    for reading.

  Three ideas are listed, smallest first. RJC said it can wait, so nothing is changed.
- **Gathered into it:** every item carried forward in the stage logs, and the
  accessibility review's points from Prompt 4, each with when to look at it again. There
  are 11 in all, including the pace between questions, which RJC will try with children in
  Stage 7.
- **Pointers to it:** `PLAN.md` (the notes at the top, Stage 7's things to watch, and Stage
  10's no-sound item), `gameplay.md`, the `stage-workflow` skill (read it when a stage
  starts, and add to it whenever work is deferred), and the stage template.

### Checks

- **Tests:** `conda run -n py313 python -m pytest -q` gives 907 passed, 1 warning (lines
  not used yet), on three runs. The tests that had the swapped-digits words written in
  now accept any of its ways, and the stand-in caption test checks every way of
  `battle.after`. The caption tests already check every way of every line, so all the new
  ways fit at every text size and font.
- **Style:** `ruff format --check` and `ruff check` pass.
- **Screen-check:** all 34 moments redrawn. The changed ones, at the largest OpenDyslexic
  size, fit: swapped digits, "press Help again", the hint, the battle's stand-in, the
  celebration, and the goodbye.
- **Accessibility:** "press Help again" fixes the should-fix from Prompt 4. The new ways
  follow the `child-copy` rules: short, everyday words, and never "wrong" or "quick".
  Every varied line that ends in an instruction ends with the same words.

### Files changed in Prompt 5

- **New:** `deferred_work.md`.
- **Config:** `config/script.toml`.
- **Tests:** `tests/test_round_screen.py`. **Tools:** `tools/play_moments.py`.
- **Documents:**
  - `gameplay.md` (sixteenth draft) and `PLAN.md`;
  - the stage document (Query 5 settled, and the record of Prompt 5);
  - the third part of the playtest list (tasks 25 to 27);
  - the `question-screen`, `narration-pipeline`, and `stage-workflow` skills, and the
    stage template.

### Left open

- RJC's third playtest (tasks 25 to 27), and RJC's later read through the script.
- No queries are open. Everything put off until later is in `deferred_work.md`.
- Nothing from Prompt 5 is committed. `assets/art_prompts/` is still not in git.

## 25 December 2026: Prompt 6

RJC played the third playtest, tasks 25 to 27: "Press Help again" and the swapped-digits
ways work well, and the deferred list "looks good". In task 27, RJC asked two things:
whether the pause menu should fade while the friend speaks, like the rest of the game, and
what Claude thinks of a spark that travels from the answer to the shield (blue) or the
wand (yellow), with the shield growing only when it arrives. RJC's words are quoted in the
stage document's record, with Claude's view on both. Nothing else had changed since
Prompt 5 (checked by the files' times and `git diff`).

### The pause menu waits for the friend

- `wizardcastle/scenes/pause.py`: the menu's buttons have `waits_for=self.friend_speaking`,
  so "Keep going" and "Stop here" are faded, and Enter and clicks do nothing, until the
  friend has asked "The game is paused. Keep going, or stop here?". Escape there means
  "Keep going", so it waits too. The speaker button never waits.
- Opening the menu never waits: the pause button and Escape on every screen still work at
  any moment, and pausing still stops the friend at once.
- Measured: Joelle takes 3.2 seconds to ask. With no sound, the caption shows for 5.1
  seconds first (1.5, and 0.4 for each of 9 words), which is added to item 1 of
  `deferred_work.md`.

### A spark from each right answer

- **`wizardcastle/ui/flight.py` (new):** `Flight`, plain logic with no drawing. A spark
  flies from a start to an end in 0.9 seconds, on a curve that rises above the straight
  line by a fifth of the distance, eased so it starts and lands softly. It fades in over
  the first 15%. A spark for the shield fades out over the last 25%. `settling()` says
  how far it has settled into its place over the last 30%. `land()` arrives at once.
- **`wizardcastle/scenes/round.py`:**
  - `charged` counts the questions whose spark has arrived. The shield and the wand are
    drawn from it, not from `finished`, so they change only when the spark arrives.
  - `_send_spark()`, after every right answer: the spark starts at the answer's box
    (`_answer_box`, which the drawing now uses too, so they always agree). A wand spark
    ends on the next empty spark (`scenery.wand_sparks`). A shield spark ends on the
    shield's edge, halfway up the side facing the pad (`scenery.shield_landing`, 45
    degrees). With reduce motion on, nothing flies, and `charged` moves on at once.
  - `_fly()`: moves the spark on. When it lands, the wand's spark is full at once (the
    flying spark has become it), and the shield starts to grow, gently, as before. If
    reduce motion is turned on mid-flight, it lands at once.
  - The next question waits until the spark has arrived and the shield or wand has caught
    up. With Joelle's real clips this never adds time: the spark and the shield's growth
    take about 2 seconds, and the cheer is longer.
  - `_draw_flight()`: drawn over everything, 80 units across (`flying_spark`, against the
    wand's 54), with a see-through glow behind it: `highlight` gold for the wand, and a
    new theme colour, `shield` (the shield step's blue, #8FC4DF), for the shield. A wand
    spark shrinks to the wand's size as it settles, and its glow fades. The glow is one
    size, so the shape cache isn't refilled every frame. Only the settling spark is
    scaled each frame.
- **The first version was too hard to see.** At the wand's size, with no glow, the gold
  spark nearly vanished against the faded gold keys, and the pale blue one was faint on
  cream. The larger size and the glow fixed both. Every colour-vision simulation and
  greyscale shows the spark clearly, thanks to its navy outline.
- **`wizardcastle/ui/scenery.py`:** `wand_sparks()` (the size and place of each wand
  spark, shared by the drawing and the flight), `shield_landing()`, `SHIELD_SPARK`, and
  `LANDING_ANGLE`.
- **The blue spark:** `assets/images/effects/spark_shield.svg` and `.png`, RJC's
  `spark.svg` with its two golds changed to the shield step's blues (#C2E6F6 and #8FC4DF).
  A `diff` with the colours masked shows the drawings are otherwise identical. The PNG was
  made with `tools/svg_to_png.py`. A brief,
  `assets/art_prompts/effects/spark_shield.txt`, and a line in the briefs' README let RJC
  redraw it if wanted.

### Tests

- `tests/test_flight.py` (new, 7 tests): start and end, the arc rising, starting and
  landing softly, time counted in seconds and not frames, fading in and fading only into
  the shield, landing at once, and the easing.
- `tests/test_round_screen.py`:
  - a blue spark flies from the answer's box to the shield's edge, and the shield doesn't
    grow until it arrives;
  - a gold spark flies to the next empty wand spark, which is full when it lands, and the
    next one goes to the second spark;
  - no spark flies with reduce motion on, and turning it on mid-flight lands the spark;
  - the next question waits for a spark still flying;
  - at every font and text size, the shield landing is in the castle's corner and clear
    of the keys, and every wand spark is in the wand's row;
  - the drawing test now draws a spark in flight, at both screen sizes.
- `tests/test_scenes_and_pause.py`: a new test that the pause menu waits for the friend.
  Clicks, Enter, and Escape all do nothing until the friend has asked; opening never
  waits; the speaker button always works.
- Tests that closed the pause menu straight away now wait for the friend, and two of them
  now also check that pressing too early does nothing (`test_speech_narrator.py`).
- **Mutation checks:** each rule was removed in turn from a copy, and a test failed every
  time: the menu's `waits_for` and the Escape check (1 failure each), the next question
  waiting for the spark (1), and the shield and wand waiting for the spark (2). The files
  were restored and compared with their backups.

### Tools

- New screen-check moments: `shield_spark` and `wand_spark` (caught halfway) and
  `pause_menu_ready` (the choices bright). `wand_cheer` and `shield_done` now wait for the
  spark to land, so they still show the full spark and the full shield. `goodbye` now
  chooses "Stop here" after the friend has asked, as a child would have to.

### Checks

- **Tests:** `conda run -n py313 python -m pytest -q` gives 928 passed, 1 warning (lines
  not used yet), on three runs. That is 21 more than Prompt 5.
- **Style:** `ruff format --check` ("89 files already formatted") and `ruff check` ("All
  checks passed!"). Comments and docstrings keep to 72 characters.
- **Screen-check:** all 37 moments redrawn and looked at. The spark is easy to follow
  over the pad at every text size and in both fonts, and in every colour simulation. The
  pause menu is faded while the friend asks, and bright after.
- **Frame time,** drawn off-screen at this Mac's full resolution (the hidden window
  opened at only 1024 by 768 in this session, so it couldn't be compared with Prompt 4):
  a wand question 4.7 ms a frame, the gold spark flying 5.4 ms, and the blue spark with
  the shield growing 6.7 ms. All are well inside 16.7 ms.
- **The time between questions,** with Joelle's real clips and the same random seeds:
  8.3 seconds in the wand round and 9.9 in the shield round, the same with the spark and
  with reduce motion on (no spark). So the spark adds no waiting. (Prompt 4 measured 9.8
  for the shield, before Prompt 5's new ways of saying things.)
- **Accessibility review** (`accessibility-review`), of the spark and the pause menu:
  - The spark passes. It shows cause and effect and one answer giving one spark. It moves
    only after the answer, never while the child thinks, and is the only thing moving. It
    is short, eased, and never flashes, and arrives with the chime, so the feedback is
    seen and heard. Its colour isn't the only meaning, because the gold and blue sparks
    go to different places. Reduce motion loses nothing.
  - The pause menu passes. Pausing is still instant. The child hears both choices before
    choosing, and can't close the game by accident. The wait is short, and the fade shows
    why.
  - Nice-to-have, deferred: with no sound, the pause menu waits 5.1 seconds for reading
    (item 1). Watch with children whether the spark pulls the eye from the fact, and
    whether it still feels like a reward later on (item 12, next to item 7).
  - Verdict: ready for a child to use.

### Files changed in Prompt 6

- **New:** `wizardcastle/ui/flight.py`, `tests/test_flight.py`,
  `assets/images/effects/spark_shield.svg` and `.png`, and
  `assets/art_prompts/effects/spark_shield.txt`.
- **Code:** `wizardcastle/scenes/round.py`, `pause.py`, and `base.py` (its docstring),
  `wizardcastle/ui/scenery.py`, and `wizardcastle/theme.py` (`shield` and
  `flying_spark`).
- **Tests:** `tests/test_round_screen.py`, `test_scenes_and_pause.py`, and
  `test_speech_narrator.py`. **Tools:** `tools/play_moments.py` and `screen_check.py`.
- **Documents:**
  - `gameplay.md` (seventeenth draft), `PLAN.md`, and `deferred_work.md` (item 1, and the
    new item 12);
  - the stage document (status, and the record of Prompt 6);
  - the fourth part of the playtest list (tasks 28 to 31), and `hint` added to its list
    of steps;
  - `assets/README.md` and `assets/art_prompts/README.txt`;
  - the `question-screen`, `input-navigation`, and `motion-design` skills.

### Left open

- RJC's fourth playtest (tasks 28 to 31), and RJC's later read through the script.
- No queries are open. Everything put off until later is in `deferred_work.md`.
- Nothing from Prompts 5 and 6 is committed. `assets/art_prompts/` is still not in git.

## 26 December 2026: Prompt 7

RJC committed Prompts 5 and 6 ("working on stage 4", 51c9d45) and played the fourth
playtest, tasks 28 to 31. All four work as hoped: "This works perfectly", "This is
fantastic!". RJC's words are quoted in the stage document's record. The only other change
since Prompt 6 is the new prompt. `config/script.toml`, `gameplay.md`, `PLAN.md`, and
`deferred_work.md` were unchanged, and there were no new `RJC:` lines elsewhere.

### RJC's worry about the spark and the fact (task 29)

RJC: "I am slightly worried that the spark might detract from the fact while the friend is
speaking, but I think it is fine to leave it in for now. [...] we need to playtest it with
children that are easily distracted to see if this affects their learning."

- Nothing in the game changed: RJC asked to leave it in for now.
- **Measured** with Joelle's real clips, over 54 right answers (6 seeds, each with its own
  save folder): the time from the tick until the spark lands, until the shield or wand has
  caught up, and until the friend starts saying the fact.
  - Wand: the spark lands at 0.90 seconds, and the wand's spark is full then. The fact
    starts at 2.25 seconds on average (1.95 to 2.73), 1.05 to 1.83 seconds later.
  - Shield: the spark lands at 0.90 seconds, and the shield has finished growing at 1.50.
    The fact starts at 2.26 seconds on average (1.98 to 2.77), 0.48 to 1.27 seconds
    later.
  - So nothing moves while the fact is said. What remains is where the child's eyes are
    when it is said, which only children can show.
- `deferred_work.md`, item 12: RJC's words, the measurement, what to watch for, and three
  ideas if it does distract. `PLAN.md`, Stage 7: watch it with children who are easily
  distracted. `gameplay.md` (eighteenth draft): the decisions table says the spark is kept
  after RJC's playtest, to try in Stage 7.

### A correction to Prompt 6's timing

The script that timed the gap between questions in Prompts 4 to 6 started six games that
shared one save folder. After the first game finished the round, the others started at its
end, so the averages came from one round (9 answers), not six. Run again with a save
folder for each game (54 answers):
- wand round: 8.0 seconds on average (7.1 to 8.6), against the 8.3 reported;
- shield round: 9.9 seconds (9.0 to 11.3), as reported;
- the same with the spark as with reduce motion on (no spark), so Prompt 6's conclusion
  stands: the spark adds no waiting.

`deferred_work.md`, item 2, now gives these numbers.

### Checks

- **Tests:** `conda run -n py313 python -m pytest -q` gives 928 passed, 1 warning, on the
  committed code (no code changed in this prompt).
- **Style:** `ruff format --check` ("89 files already formatted") and `ruff check` ("All
  checks passed!").
- No screen changed, so no screen-check was needed.

### Finishing Stage 4

Everything the `stage-workflow` skill asks for at the end of a stage is done:
- all tests passing (928, above);
- accessibility reviews of everything a child sees or hears (Prompts 1, 4, and 6);
- screen-check pictures of all 37 moments, looked at (Prompt 6);
- the log complete, and the playtest list played four times by RJC (31 tasks), with
  nothing left to change;
- every finding either built or in `deferred_work.md` with a stage to look at it again.

Stage 4 is ready to finish when RJC is.

### Files changed in Prompt 7

- `deferred_work.md` (items 2 and 12), `PLAN.md` (Stage 4 and Stage 7), `gameplay.md`
  (eighteenth draft: the status and one row of the decisions table).
- The stage document (status, and the record of Prompt 7), and a closing note on the
  playtest list.

### Left open

- No queries are open, and there is nothing new to try.
- `assets/images/effects/spark_shield.svg` and `.png` (the blue spark) were left out of
  commit 51c9d45, and RJC has since staged them for the next commit. Without them, a fresh
  copy of the game would show a stand-in picture for the blue spark.
  `assets/art_prompts/` is still not in git.

## 26 December 2026: Prompt 8

RJC: "All files committed. Please note, I do not plan adding the `assets/art_prompts/`
folder to the git repo, as it is only for prompts and not for the game itself. We can now
close this stage. Please prepare the stage 5 document, and include any queries that you
would like clarified."

`git status` showed only `assets/art_prompts/` untracked, after RJC's commit "finishing
stage 4" (1ef32d2). No code changed in this prompt, so the tests from Prompt 7 (928
passed) still stand.

### `assets/art_prompts/` stays out of git

RJC keeps the picture briefs and Claude's check pictures on this Mac only. `PLAN.md`,
`gameplay.md`, `assets/README.md`, and the `art-assets` skill now say so, and the Stage 5
document says its layout picture is on this Mac only. Claude's memory notes it too, so it
is no longer listed as something left to commit. At RJC's request, `.gitignore` now
ignores `assets/art_prompts/`, so it no longer shows as untracked.

### Stage 4 is complete

All nine tasks are done, every query (1 to 5) is answered, and RJC played the playtest
list four times (31 tasks), the last time finding nothing to change. Stage 4 is marked
complete in its stage document and in `PLAN.md`. The end-of-stage checks are listed under
Prompt 7, "Finishing Stage 4".

Carried forward (each item in `deferred_work.md`, with its stage):
- **To Stage 5:** the battle replaces the stand-in's "the wizards win straight away", and
  the learning engine's note on what happens when the shield runs low.
- **To Stage 6:** drawing the still background once (item 11, moved from Stage 5, which
  draws nothing).
- **To Stage 7:** the pace between questions, the spark and the fact, the wand's sparks,
  and keys pressed while the friend speaks (items 2, 4, 7, and 12).
- **To Stage 8:** the first-time pad instruction, the child's wizard at the gate, and
  typed names (items 6, 8, and 9).
- **To Stages 10 and 11:** playing with no sound, school check practice, the final audio
  (items 1, 5, and 10), and, once the game is further on, RJC's read through the script
  (item 3).

### The Stage 5 document

`claude_prompts/WCD_basegame_stage5.md` is written from the template, `PLAN.md`, and
`gameplay.md`, with ten tasks and four queries for RJC:
1. When the shield gets low, does the battle end, or pause? (`gameplay.md` says both.)
   Recommended: it ends the battle, and the next battle carries on with the same wave.
2. The targets for how battles feel, for the simulations. Recommended: about a minute,
   two battles in three won outright, and about eight bumps from a full shield to a low
   one.
3. Watching the battles before Stage 6. Recommended: a plain viewer tool for RJC, and the
   stand-in running the real battle unseen.
4. Do all the baddies follow the same rules? Recommended: yes, three bubbles each and the
   same pace, with only their pictures and ways of moving different.

Nothing from this prompt is committed. A good point to commit is now, including the new
`claude_prompts/WCD_basegame_stage5.md`. Then RJC creates the Stage 5 branch and answers
the queries.
