# Prompt file for Wizard Castle Defence software generation -- STAGE 4

**Status:** all nine tasks done, 24 December 2026 (Prompt 1). Waiting for RJC to try it,
to look at the screen-check pictures, and to answer Queries 3 and 4. The log is
`claude_prompts/logs/WCD_basegame_stage4_log.md`.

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
is settled. Queries 1 and 2 were settled in Prompt 1 (see the record below). Queries 3 and
4 came from the checks at the end of Prompt 1. Neither holds anything up: until RJC
answers, the game works as it does now, and the speaker button and Help are always there.

### Query 3: A child who waits in the shield round

RJC's answer to Query 2 covers the wand round, where the friend says "Take your time. You
can press Help if you like." and Help glows on and off. The shield round has no Help
button, because the answer is shown to copy, so those words don't fit there. At the
moment, the friend says nothing in the shield round however long a child waits, and the
speaker button repeats the last thing said.

Recommendation: after the same quiet wait (15 seconds, `first_wait_seconds`), the friend
says the step's instruction once more, and nothing after that:
- **copying** (and copying again after a slip): "Take your time. Copy the answer from the
  top.", and the gold answer at the top glows on and off, as Help does in the wand round;
- **remembering:** "Take your time. Try it by yourself."

The alternative is to say nothing in the shield round.

RJC: I agree with your recommendation.

### Query 4: Swapped digits again and again

Swapped digits (24 for 42) get "Those are the right numbers! Look at the order." and don't
count as a mistake, so Help doesn't move on (`gameplay.md`, "A question"). A child who
doesn't understand "the order" could type 24 again and again, and hear the same words each
time. Help is always there, but the child might not think of it.

Recommendation: the first swap on a question works as now. If the same question gets
swapped digits a second time, the friend says the same words, and the picture (Help's
first step) appears by itself. That counts as Help, so the fact comes back a little
sooner, but the child never sees it as a mistake.

The alternative is to leave it as it is: a swap never moves Help on.

RJC: I agree with your recommendation. Let's see how it feels in playtesting. Eventually, it would be useful to write a list of tasks that you would like me to playtest, so that I can focus on those tasks and give you direct feedback on them. If there was a way to run the game, and you provide instructions for me to follow, I could give you feedback. This sounds like an example that needs to be playtested.

### Record of RJC's answers

RJC's words, kept as written.

#### Prompt 1

- Query 1, How the round screen is laid out: "This sounds good, but we need to see the
  views to make sure they don't look too cluttered, everything should look simple and in a
  logical place. Please do send `screen-check` pictures that I can offer feedback on to
  ensure that the layout is clear and simple for children to understand." (Built as
  recommended. The answer box is part of the question, `6 × 7 = ?`, so the typed answer
  is where the child is already looking. In both rounds, the fact with its answer to copy
  is always on the top line, in a gold box, and the child's answer is always on the line
  below, so nothing moves between the steps. In the wand round, the top line stays empty
  until Help's explanation shows the answer. The pictures of every step are in
  `screen_checks/overview.png`, with each step at every text size and font, and as seen
  with colour blindness, in its own folder.)
- Query 2, A child who waits on a question: "I agree, after 15s of no response, the friend
  mentions exactly the phrase you have written, and the help button glows on and off. After
  that, the friend does not speak but the help button continues to glow on and off." (Only
  quiet time counts: not while the friend is speaking, and anything the child types or
  presses starts the wait again. The glow goes on and off once every 2 seconds, slowly
  enough never to flash, until Help is pressed or the question ends. With reduce motion on,
  Help glows steadily instead. The shield round has no Help button, so what happens there
  became Query 3.)

## Prompts

1. I have responded to your queries. Please read my responses to your queries and ask further questions if you need clarification. Then, please implement all tasks in order. There is no need to pause development between tasks, unless there is a query. If you have a query please pause the development, ask the query in the Queries section, and I will respond.
2. For now, let's keep with Joelle for the playtesting and preparation. However, I have discovered that Microsoft Azure text to speech is an excellent utility to generate high quality audio files for the game, eventually. We would be allowed to generate 500000 characters per month for free. Perhaps, once we've decided on the wizard names to use and finalised the `script.toml` file, we can generate the audio files using Microsoft Azure and use them in the game. Please make a note that we will use Microsoft Azure to generate all the audio files for the game, and store them in the `assets/audio/` folder. The only issue with this is that the player's name cannot be made dynamically. It's OK, because I can just save one player name for the moment, as this will be the child that uses the game the most. Also, I have responded to query 3 and query 4, so please read my responses to those queries and implement them in the game. I have also playtested the game, and it worked well. There is a good variety of "Well done!" and "Good job!" cheers, and the friend is very encouraging. The only issue I encountered was when I fully charged the wand. The screen went to the upgrade screen, and my mouse hovered over one of the options and it cut off the explanation of what the player needs to do now, so it's not clear what the upgrade does. It would be good to make sure that no speech can be spoken while another speech is being spoken. That way, the player can hear the full explanation of what to do next. Please make sure that no speech can be spoken while another speech is being spoken, both for this example and for other instances of this during other parts of the game.