# Prompt file for Wizard Castle Defence software generation -- STAGE 4

**Stage 4 — Charging the shield and the wands (first playable).** The question screens,
which are the heart of the learning. A child will see them hundreds of times, so they
must behave the same way every time, ask for one thing at a time, and make a mistake feel
completely safe. By the end of this stage, a child can:

- charge the shield: see a fact with its picture, copy it, then remember it, while the
  shield grows over the castle;
- charge the wands: answer facts from memory on a big number pad, while the wand's sparks
  fill one by one;
- press Help for the picture, then three choices, then the friend's explanation, which
  counts up one row at a time;
- choose an upgrade when the wand is full;
- keep playing round after round, pause at any moment, stop, and come back to exactly
  the same question.

The battles come in Stages 5 and 6, so after the upgrade a short stand-in screen takes
the battle's place for now. The learning engine from Stage 2 chooses every question and
records every answer, and the friend speaks every step through the Stage 3 narrator. The
plan for this stage is in `PLAN.md`, "Stage 4 — Charging the shield and the wands".

RJC creates the Stage 4 branch before any code is written. This document is not committed
yet, so it comes along to the new branch.

## Tasks

Do the tasks in order. Keep the log in `claude_prompts/logs/WCD_basegame_stage4_log.md`.
For each task, it records the date, what was done, the files changed, and the tests run
with their results (see the `stage-workflow` skill). Each screen's rules go in plain
classes that can be tested without a window (`pygame-testing`), and each screen is drawn
with `screen-check` in both fonts, every text size, and every colour simulation.

1. **The sparks picture** (`quantity-visuals`). One shared module that works out where
   every spark goes, as plain logic, and one function that draws it.
   - `a × b` is a rows of b sparks, using `assets/images/effects/spark.png`, with a wider
     gap after every fifth spark and every fifth row.
   - The written fact sits beside it, with the real sign `×`.
   - Room on the right of each row for its running total.
   - A row can be lit, for the counting in Help. With reduce motion on, rows light by
     brightening only, with no movement.

   *Done when:* tests show that all 144 facts fit the space they are given, that the gaps
   fall after every fifth spark and row, and that every running total is right.

2. **The number pad** (`input-navigation`). A big pad laid out like a phone (1, 2, 3 on
   the top row), with "rub out" and a tick, and the typed answer shown large above it.
   - Number keys, Backspace, and Enter work too, and so do Tab and the arrow keys.
   - An answer has at most three digits, and the tick does nothing until a digit is typed.
   - The answer can be changed until the tick is pressed.

   *Done when:* tests cover typing, rubbing out, the three-digit limit, an empty answer,
   and the keyboard, and the pad's keys are at least as big as the corner buttons.

3. **The round screen.** One screen shape shared by both rounds (see Query 1 for the
   layout): the fact and its picture, the typed answer, the pad, the castle and its
   shield, the wand's row of sparks, the strip of four steps with the current step lit,
   and the speaker, pause, and settings buttons.
   - Nothing moves while the child is thinking.
   - The friend and its caption keep the bottom left corner (carried forward from Stage
     3). The fact itself is never captioned, because it is already written large.
   - Pause works at every moment, and the time paused never counts as answer time.

   *Done when:* `screen-check` pictures of each step, at every text size, show nothing
   cut off, overlapping, or hidden by the caption.

4. **The shield round.** Four shield spells, each in the three steps from `gameplay.md`,
   using `ShieldSpell` from Stage 2 (`wizardcastle/learning/answers.py`):
   - **See it:** the fact and its answer at the top, with the picture. The friend says
     "One times one is one. Now you try!"
   - **Copy it:** `1 × 1 = ?` in the centre, with the answer still showing at the top.
   - **Remember it:** the friend says "Now try it by yourself!", the answer at the top
     goes, and the child answers again.

   A slip on the last step brings the answer back to copy again. There is never a buzzer,
   a red cross, or the word "wrong". Each finished spell makes the shield grow, and the
   round ends with "You now have a protective shield! Now let's charge your wands!"

   *Done when:* tests walk every path through a shield spell, and every finished spell
   reaches the learning engine.

5. **The wand round.** Six questions from memory, using `WandQuestion`:
   - The fact is written large and spoken: "six times seven". There is no picture at
     first.
   - A right answer gets a cheer, from the cheers in `config/script.toml`, and a soft
     chime, and one spark on the wand fills. Every question adds the same charge.
   - Swapped digits get "Those are the right numbers! Look at the order.", and do not
     count as a mistake.
   - A wrong answer moves to the next step of Help by itself. Every question ends with
     the child giving the right answer.
   - Each answer's time goes to the learning engine, leaving out time paused, and
     leaving out an answer that took longer than the tuning file allows.

   *Done when:* tests show every question ends with the right answer, swapped digits are
   kind, and answer times leave out pauses.

6. **Help.** One Help button. Each press, or a wrong answer, goes one step further, and
   Help stops as soon as the child gets the answer:
   1. **The picture:** the rows of sparks appear beside the question.
   2. **Three choices** from the same times table replace the pad (never trick answers).
   3. **The explanation:** "Six times seven means six groups of seven sparks. Let's count
      up in sevens!" Each row lights as its running total is said, in time with the
      friend's voice, and it ends "Six times seven is forty-two." Then the child types
      42.

   For a fact seen before the other way round, the friend first gives RJC's hint: "6 × 7
   is the same as 7 × 6! And you've seen that one before! Can you remember it?" Help
   never costs anything the child can see. The learning engine notes it.

   *Done when:* tests show Help goes in order, the rows light in step with the counting,
   and the child can never get stuck.

7. **Choosing an upgrade.** When the wand is full, three picture buttons: Stronger,
   Further, and More often.
   - The friend stays quiet at first. After a wait it explains the choices, and after a
     longer wait it suggests one (`[friend_help]` in the tuning file).
   - Each upgrade can be chosen up to 3 times in a level, and when all three are full the
     choice is skipped. Upgrades start fresh with each new level.
   - The choices are saved, ready for the battles in Stage 5.

   *Done when:* tests cover the waits, the limit, and skipping the choice when all three
   are full.

8. **The first playable loop.** Until the title screens come (Stage 8), the game opens
   straight into the child's current round:
   - shield round, then wand round, then the upgrade, then a short stand-in for the
     battle, then "Keep going" or "Stop here", then the next battle's shield round;
   - the learning engine plans each battle, and the level ends by its rules, with a
     simple stand-in for the celebration;
   - progress is saved after every answer, so after stopping, or even closing the window,
     the game comes back to exactly the same question.

   *Done when:* a test plays a whole level with a simulated child through the real
   screens, without a window, and a test stops and restarts the game in the middle of a
   question.

9. **Checks, and the end of the stage.**
   - A `playtest-simulation` walk-through of the whole loop, for each of the three
     personas, including the mistake path and the look-away path.
   - An `accessibility-review` of everything a child sees and hears.
   - `screen-check` pictures of every step looked at, and the frame rate measured.
   - All tests passing, the log complete, and `PLAN.md` and `gameplay.md` updated for
     RJC's answers.
   - RJC tries it and says how it feels.

## Skills to use for this stage

- `stage-workflow`: how the stage runs (the order, the log, the queries, and no git
  changes).
- `question-screen`: the rounds, the pad, Help, the upgrade choice, and the question flow
  as plain logic.
- `quantity-visuals`: the sparks picture and the counting.
- `input-navigation`: the pad, the buttons, and the keyboard.
- `child-copy` and `narration-pipeline`: every word, spoken and captioned.
- `audio-cues`: the cheers and the soft chime.
- `motion-design`: the shield growing, the wand filling, and the rows lighting, gently.
- `maths-pedagogy` and `progress-mastery`: what is asked, and what is recorded.
- `pygame-scene` and `pygame-testing`: the screens, and tests without a window.
- `screen-check`, `accessibility-review`, and `playtest-simulation`: the checks.

## Context

- `CLAUDE.md`: the project, PEP 8, and the git rules.
- `PLAN.md`: "Stage 4 — Charging the shield and the wands", and the notes above the
  stages.
- `gameplay.md`, which wins over every other file:
  - "Decided so far";
  - "The core loop";
  - "Charging the shield (learning)";
  - "Charging the wands (remembering)", with "A round", "A question", "Help", and
    "Choosing an upgrade";
  - "How questions are chosen";
  - "Settings and grown-ups";
  - "Numbers to tune".
- The Stage 2 learning engine, `wizardcastle/learning/`: `learner.py` (planning battles,
  starting rounds, and `finish_question`), `answers.py` (`ShieldSpell`, `WandQuestion`,
  Help's steps, and the three choices), and `heatmap.py` (the turn-around hint).
- The Stage 3 speech, `wizardcastle/speech/`, and `config/script.toml`, which already has
  the lines for both rounds, Help, the cheers, and the upgrades.
- The Stage 1 screens and helpers: `wizardcastle/scenes/`, `wizardcastle/ui/` (layout,
  buttons, captions), the theme, and the text helper.
- The pictures in `assets/images/`: `effects/` (spark, empty spark, shield) and `icons/`
  (help, rub out, tick, the upgrades, and the steps).
- The Stage 3 log, `claude_prompts/logs/WCD_basegame_stage3_log.md`, for what it carried
  forward.

## Queries

Each query has Claude's recommendation and an RJC line. A query keeps its number until it
is settled.

### Query 1: How the round screen is laid out

The question screens are where children spend most of their time, so their layout matters
more than any other. `gameplay.md` says the shield grows over the castle as each shield
spell is finished, so the castle needs to be in view.

Recommendation, on the same calm field as the Stage 1 test screen, with nothing moving:
- **On the left,** a large panel with the fact (with its answer and picture when they
  show) and the typed answer below it. Help's picture appears here too.
- **In the middle,** the number pad, or Help's three choices in its place.
- **On the right,** the castle with its shield, and the wand's row of sparks beneath it.
- **Along the top,** the speaker, the strip of steps, pause, and settings, as now.
- **In the bottom left corner,** the friend and its caption.

The child's eyes move left to right: the question, then the pad, then the reward. The
alternative is the question alone on a plain background, with a small castle in a corner,
which is calmer still but shows the shield growing less clearly. Either way, Claude will
send `screen-check` pictures of each step for RJC to look at before the stage ends.

RJC: This sounds good, but we need to see the views to make sure they don't look too cluttered, everything should look simple and in a logical place. Please do send `screen-check` pictures that I can offer feedback on to ensure that the layout is clear and simple for children to understand.

### Query 2: A child who waits on a question

`gameplay.md` says what the friend does when a child waits while choosing an upgrade or
placing a wizard, but not when a child waits on a question. A child with ADHD may have
drifted off, and a child with dyscalculia may be stuck but not want to press Help. But a
prompt must never feel like being hurried.

Recommendation: if nothing has been typed after 15 seconds (the tuning file's
`first_wait_seconds`), the friend says once, "Take your time. You can press Help if you
like.", and the Help button glows softly. Nothing more after that, however long the child
waits: no repeats and no countdown. Waiting is never counted against the child, and an
answer that took over 30 seconds is already left out of answer speed.

The alternative is no prompt at all, because the Help button is always there.

RJC: I agree, after 15s of no response, the friend mentions exactly the phrase you have written, and the help button glows on and off. After that, the friend does not speak but the help button continues to glow on and off. 

### Record of RJC's answers

RJC's words, kept as written.

## Prompts

1. I have responded to your queries. Please read my responses to your queries and ask further questions if you need clarification. Then, please implement all tasks in order. There is no need to pause development between tasks, unless there is a query. If you have a query please pause the development, ask the query in the Queries section, and I will respond.