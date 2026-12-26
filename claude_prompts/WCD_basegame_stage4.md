# Prompt file for Wizard Castle Defence software generation -- STAGE 4

**Status:** complete, 26 December 2026 (Prompt 8). All nine tasks were done on 24
December (Prompt 1), with RJC's answers and four playtests built in (Prompts 2 to 7). The
last playtest found nothing to change: "This works perfectly", and "This is fantastic!".
Work put off until later is in `deferred_work.md`. The playtest list is
`claude_prompts/WCD_basegame_stage4_playtest.md`, and the log is
`claude_prompts/logs/WCD_basegame_stage4_log.md`. The next stage's document is
`claude_prompts/WCD_basegame_stage5.md`.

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

No queries are open. A new query gets its own heading here, with Claude's recommendation
and an RJC line, and keeps its number until it is settled. Queries 1 and 2 were settled in
Prompt 1, Queries 3 and 4 in Prompt 2, and Query 5 in Prompt 5 (see the record below).

### Record of RJC's answers

RJC's words, kept as written.

#### Prompt 8

RJC: "All files committed. Please note, I do not plan adding the `assets/art_prompts/`
folder to the git repo, as it is only for prompts and not for the game itself. We can now
close this stage. Please prepare the stage 5 document, and include any queries that you
would like clarified."

What was done:
- Stage 4 is closed, here, in `PLAN.md`, and in the log.
- `assets/art_prompts/` stays out of git, as RJC chose. It is no longer mentioned as
  something left to commit. `PLAN.md`, `gameplay.md`, `assets/README.md`, and the
  `art-assets` skill now say it is kept on this Mac only.
- `claude_prompts/WCD_basegame_stage5.md` is written, with four queries for RJC.

#### Prompt 7

RJC's fourth playtest, on the `RJC:` lines of tasks 28 to 31 of the playtest list, where
they are kept as written:

- Task 28, the pause menu waits too: "This works perfectly. The pause menu opens
  immediately, and the player cannot interact with the game until the friend has finished
  speaking. The speaker button still works while the friend is speaking, which is good.
  Overall, this is a great improvement to the game."
- Task 29, a gold spark to the wand: "This works really well. I am slightly worried that
  the spark might detract from the fact while the friend is speaking, but I think it is
  fine to leave it in for now. The spark is easy to follow and adds a nice visual element
  to the game. Overall, this is a great addition to the game, but we need to playtest it
  with children that are easily distracted to see if this affects their learning."
- Task 30, a blue spark to the shield: "This is fantastic! The blue spark flying to the
  edge of the shield is a great visual representation of the player's progress in
  charging the shield. It reinforces the learning experience and adds an engaging element
  to the game. The timing of the spark and the shield growing is perfect, and it doesn't
  detract from the fact while the friend is speaking. Overall, this is a great addition to
  the game."
- Task 31, reduce motion: "This works as expected, for both the shield round and the wand
  round. The wand's spark fills at once, and the shield grows immediately after the spell
  is finished. This is a good option for players who prefer less motion in the game."

What was done:

- Nothing in the game needed to change. The spark stays as it is, as RJC asked.
- **RJC's worry about the fact (task 29), measured:** with Joelle's voice, over 54 right
  answers, the friend starts saying the fact about 2.3 seconds after the tick. By then the
  spark has always landed and the shield has always finished growing: the wand's spark
  1.1 to 1.8 seconds before the fact, and the shield 0.5 to 1.3 seconds before. So
  nothing moves while the fact is said. What could still distract is where the eyes are:
  the spark leads them to the right, while the fact is written on the left. That is the
  thing to watch with children who are easily distracted.
- `deferred_work.md`, item 12, now has RJC's words, the measurement, what to watch for in
  Stage 7, and three ideas if it does distract, smallest first: start the spark once the
  fact has been said, make it quicker and smaller, or let a setting turn it off on its own.
  Stage 7 in `PLAN.md` says to watch it with children who are easily distracted.
- Stage 4 is ready to finish: every task is done, every playtest finding is built or
  deferred with a stage to look at it again, and the end-of-stage checks are done (see the
  log).

RJC's third playtest, on the `RJC:` lines of tasks 25 to 27 of the playtest list, where
they are kept as written:

- Task 25, "press Help again": "Yes, this works well!"
- Task 26, swapped digits said different ways: "Yes, this works well, too!"
- Task 27, the new ways in the script and the deferred list: "The deferred work file looks
  good to me. I will read the `script.toml` file and make any necessary edits to the
  speech once we have a more advanced version of the game. Another point to consider, I
  think the pause menu doesn't fade while the friend is speaking. Should we make this fade
  so that the player must wait until the friend finishes speaking before they can interact
  with the pause menu? This would be consistent with the rest of the game, where the
  player cannot interact with the game until the friend has finished speaking. Finally, I
  wonder if we should have a visual demonstration that the shield and wand are getting
  charged. For example, when the `--reduce-motion` flag is not activated, a blue spark
  could travel from the answer box to the shield when the answer is correct (note, the
  shield shouldn't grow until the blue spark reaches the shield), and a yellow spark could
  travel from the answer box (or the green tick button) to the next empty wand spark when
  the wand is charging and the answer is correct. This would give the player a visual
  representation of their progress in charging the shield and wand, and might reinforce
  the learning experience. What do you think about this idea?"

What Claude thinks, and what was done:

- **The pause menu: yes.** In Prompt 4, Claude left the pause menu out of the waiting, so
  a child could always stop. But stopping the game is the pause button's job, and that
  still never waits. Inside the menu, the same rule as everywhere else is easier to learn,
  and it means a child hears what the two choices are before choosing. That matters most
  for "Stop here", which closes the game. The wait is short: Joelle takes 3.2 seconds to
  ask "The game is paused. Keep going, or stop here?" (Done: "Keep going", "Stop here",
  Enter, and Escape all wait for the friend. The pause button, Escape on the game screens,
  and the speaker button never wait. With no sound, the caption shows for 5.1 seconds
  first, which is added to item 1 of `deferred_work.md`.)
- **The spark: a good idea, built as described.** It is motion with a purpose, in the
  `motion-design` sense: it shows cause and effect ("my answer did that"), and it makes
  one right answer equal one spark, which is a clear one-to-one link for a child with
  dyscalculia. It happens after the answer, so nothing moves while the child is thinking.
  What was built:
  - With the chime, a spark leaves the answer's box (the same place in both rounds, and
    where the right answer is, so it starts there rather than at the tick). It flies in a
    gentle arc over the number pad, eased so it starts and lands softly, in 0.9 seconds.
  - **Wand:** a gold spark, larger than the wand's sparks and with a soft gold glow, so it
    is easy to follow across the faded pad. It shrinks into the next empty spark as it
    arrives, and the wand's spark is full the moment it lands.
  - **Shield:** a blue spark with a soft blue glow, which fades into the shield's edge. The
    shield grows only once it has arrived, as RJC asked. Copying an answer sends no
    spark: the shield grows once for each finished spell.
  - It flies during the friend's cheer, so it adds no waiting. Measured with Joelle: 8.3
    seconds from the tick to the next question in the wand round and 9.9 in the shield
    round, the same with the spark as without it.
  - With reduce motion on, nothing flies, and the wand and the shield change at once, as
    before.
  - The blue spark is RJC's gold spark drawn in the shield's blues (from the shield step's
    picture), with a brief in `assets/art_prompts/effects/spark_shield.txt` for RJC to
    redraw it if wanted.
  - Two things to watch with children, added to `deferred_work.md` (item 12) and to Stage
    7 in `PLAN.md`: whether the spark pulls the eye away from the fact while the friend
    says it, and whether it still feels like a reward after many questions.
- RJC's read through the script stays in `deferred_work.md` (item 3).

#### Prompt 5

- Query 5, The word on the Help button, and "just ask". Claude recommended keeping the one
  word "Help" at every step, with the friend saying "If you need more help, press Help
  again." RJC: "I agree with your recommendation. Let's keep the Help button the same at
  every step, and have the friend say exactly what to do: "Here is a picture to help. If
  you need more help, press Help again." This will make it clear for children who read
  little, and they will know there is more help available." (Done: the friend's words
  after the picture, and after the turn-around hint, are now "If you need more help, press
  Help again.")
- RJC's second playtest, on the `RJC:` lines of tasks 15 to 24 of the playtest list,
  where they are kept as written:
  - Tasks 15, 18, 19, 20, and 21: "This all works well!", "Yes, both of these are
    excellent. Let's keep these as they are.", "This is much better. [...]", "The way the
    code works at the moment is perfect.", and "Yes, it is easy to spot the glowing
    upgrade." (Nothing to change. The three choices' words and the counting stay as they
    are.)
  - Task 16, the pace of a round: "This seems about right to me. I'll playtest with
    children as well to see if they feel it is a bit slow or too fast for them." (Noted for
    Stage 7, in `deferred_work.md` and `PLAN.md`.)
  - Task 17, swapped digits: "This works well. Another (additional) phrasing could be: "6
    and 3 are the correct numbers to use, but which number comes first?"" (Done: it is the
    second of five ways.)
  - Task 22, the end of a level: "Yes, this works well. I made a minor change, but I think
    this is clear now. I will need to read through all of the `script.toml` file to make
    several edits to the speech. [...] If there are any additional phrases that you think
    would be good to include, please add them to the list in `script.toml` for me to
    review. It might be good to have at least 5 for every phrase that can be used in the
    game, except for the phrases that we want to keep consistent." (RJC's change, "Good
    news! {wizard} has come to help you.", is kept. Every line that can vary now has at
    least five ways: 22 lines, including the battle lines for Stage 5. Instructions and
    explanations keep one way. RJC's read through the script is in `deferred_work.md`.)
  - Task 23, no sound: "It's a little bit awkward with no sound, because the buttons are
    faded and cannot be clicked until the friend has finished speaking [...] Please add
    this to a new `deferred_work.md` file for future consideration. Any other times that
    we defer work to the future can be included in this document as well." (Done:
    `deferred_work.md`, with this as its first item and the ideas for it, and every item
    carried forward from earlier stages. The `stage-workflow` skill and the stage template
    now add to it.)
  - Task 24, overall: "The playability of this version is much better version - thanks!"

#### Prompt 4

RJC's playtest of the 14 things to try, on the `RJC:` lines of
`claude_prompts/WCD_basegame_stage4_playtest.md`, where they are kept as written. The
prompt itself is under "Prompts" below. What each asked for, and what was done:

- Task 1, the first shield round: "There needs to be slightly more time between the
  messages spoken by the friend. In this example, I have changed the script.toml file to
  end by asking a question (this makes it just a little bit softer). Then, there should be
  a 1s pause between this opening message, and the "1x1=1" question. Related to this,
  there should be more time between all separate messages spoken by the friend, and it
  should not be possible to interact with the game until the friend has finished
  speaking. For example, when selecting the wand upgrade, the player should not be allowed
  to select an upgrade until the friend has finished speaking. This is a general principle
  that should be applied throughout the game. We can discuss later if this should be
  different for the school practice check section." (Done. "Let's charge the shield! Are
  you ready?" is a message of its own, and the friend pauses a second before the first
  fact. There is a second's pause between any two messages, and 0.3 seconds between
  sentences. While the friend speaks, the pad, Help, the choices, the upgrades, and "Keep
  going" and "Stop here" are faded and do nothing, and they brighten when the friend has
  finished. The speaker and pause buttons, and the pause menu, always work. School check
  practice is noted in `PLAN.md`, Stage 10.)
- Tasks 2, 3, 10, 11, and 13: "This works well." and the like. (Nothing to change.)
- Task 4, the wand round: "This is good, but the "Next question." message is a little
  repetitive. [...] In general, if there's a bunch of these phrases that can be used at
  random (and never use the same one twice in a row) then it will keep the game feeling
  fresh and less robotic. [...] Overall, try to think of a way that we can incorporate a
  variety of phrases that can be used at random, so that the game feels more lively and
  engaging for the player." (Done. A line in `config/script.toml` can have a list of ways
  of saying it, and the friend says one at random, never the same one twice in a row. The
  cheers, the "next question" lines, the waiting words, the celebrations, and the goodbye
  have RJC's phrases and a few more. Instructions keep one way.)
- Task 5, swapped digits: "After clicking "Help" the first time, should the button change
  to "More Help" [...] I wonder if we should instead say "6 and 3 are the correct numbers
  to use, but what order should they be in?"." (The swapped digits line is RJC's, with the
  digits as the child typed them. "More help" doesn't fit: Query 5.)
- Task 6, Help: "the friend says "Which one is right?" which is a little robotic and
  sharp. I wonder if we should instead say "Which one of these options do you think is the
  correct answer?". Also, when hovering over the three number choices [...] there is a
  slight delay [...] It would be good if there was no/minimal delay. The counting keeps in
  step with the voice, but it just goes a bit too fast for a child that is struggling.
  [...] We could try something about 1.0s or 1.25s per number." (Done: RJC's words; the
  number is said 0.25 seconds after resting on it (it was 0.6); the counting goes at 1.25
  seconds a number.)
- Task 7, waiting in the wand round: "it would be good if there were alternative phrases
  that could be used that are slightly softer as well, such as "There's no rush. You can
  press the Help button at any time."" (Done, for both rounds' waiting words.)
- Task 8, the friend is never cut off: "[...] we should make sure there's a test to keep
  this current functionality (i.e. if the player continuously presses the speaker key,
  the friend only mentions the phrase once after the player stops pressing the speaker
  key.)." (Done: a test presses the speaker button all through the friend's words and the
  repeat, and the friend says it again only once. Pressing while the friend is already
  saying it again now adds nothing.)
- Task 9, the upgrade: "A yellow outline appears around the upgrade that the friend
  suggests, but it doesn't glow on and off like the Help button did. [...]" (Done: it
  glows on and off, and the glow reaches three times as far, so it shows against the
  grass.)
- Task 12, the end of a level: "it would be good if there were several alternative
  phrases here to keep the game fresh. Also, I think it would be better to phrase this in
  a different order. [...]" (Done, in RJC's order: "You did it! The castle is safe! Wait
  a moment, it looks like some trolls are coming to attack the castle!" Then, after a
  pause: "Don't worry, Tam is here to help you! Let's get ready to defend the castle!")
- Task 14, overall: "Overall, the game feels good to play. The pacing is appropriate, and
  the instructions are clear. [...] Please review all of this feedback and implement some
  changes to make this game clearer, less robotic, and more fresh and engaging for the
  player."
- Other feedback: "When the friend says "You've seen this question before" [...] the
  words are just a little bit too quick. [...] Maybe if they have trouble with this
  question, the first help option could mention that they've seen this question before,
  but with the numbers swapped around. "7 x 11 is the same as 11 x 7. Do you remember that
  one? If you need more help, just ask!"" (Done: the wand question is just the fact, and
  the hint comes with Help's first step, in RJC's words.)
- `gameplay.md` Query 10 had RJC's answer from the end of Stage 3, not recorded until now.
  It is recorded there, settled, and noted for Stage 8.

#### Prompt 3

- "One more suggestion. After the friend says "Now you try" and the player then enters the
  correct answer, it says "Well done!" or something similar. I think it should also speak
  the times table that was correct, so the player hears the answer as well. For example,
  it might say: "Well done! 1 x 4 = 4. Next question." And then the screen moves to the
  next question. Also, the minimum sized shield should really encompass the castle and
  the wizard's standing outside the castle. When the shield is charging, it should get
  even bigger than that, so we need for the minimum size of the shield to be bigger than
  the castle and the player + wizard specialists. Once these are implemented, I will
  playtest the 14 things to try, and send some feedback for further editting." (Done.
  After every finished question in both rounds, the friend says the cheer, the fact with
  its answer, and "Next question.": "Well done! One times four is four. Next question."
  The fact is on the screen, so the caption shows "Well done! Next question." After the
  last question of a round, the friend goes on to what comes next instead. The castle's
  corner of the screen now follows the battle picture
  (`assets/art_prompts/scene/check_shield_layout.png`): the child's wizard at the gate,
  and the stone spots where the other wizards stand, in front of the castle. The shield is
  a dome centred just past the castle. At its smallest, it covers the castle, the wizard,
  and the spots. As it charges, it grows out towards the forest and the sky, to about
  twice its smallest height, and fills the corner. The question panel is a little
  narrower, so the corner has room.)

#### Prompt 2

- Query 3, A child who waits in the shield round: "I agree with your recommendation."
  (After 15 quiet seconds, the friend says once "Take your time. Copy the answer from the
  top." while copying, and the gold answer at the top glows on and off until the copy is
  done; or "Take your time. Try it by yourself." while remembering. Each step has its own
  wait, and with reduce motion on the answer glows steadily.)
- Query 4, Swapped digits again and again: "I agree with your recommendation. Let's see
  how it feels in playtesting. Eventually, it would be useful to write a list of tasks
  that you would like me to playtest, so that I can focus on those tasks and give you
  direct feedback on them. If there was a way to run the game, and you provide
  instructions for me to follow, I could give you feedback. This sounds like an example
  that needs to be playtested." (The second swap on a wand question says the same kind
  words, and the picture appears with "Here is a picture to help.", counting as Help. Each
  swap after that moves Help on one more step, as a wrong answer does, so a child can
  never go round and round. While remembering in the shield round, a second swap brings
  the answer back to copy, as a slip does. The list of things to try is
  `claude_prompts/WCD_basegame_stage4_playtest.md`, and `python -m tools.playtest` starts
  the game at any step, with its own save folder, so a playtest never changes a child's
  real progress. Every stage will end with a list like it.)
- Prompt 2: "For now, let's keep with Joelle for the playtesting and preparation. However,
  I have discovered that Microsoft Azure text to speech is an excellent utility to
  generate high quality audio files for the game, eventually. We would be allowed to
  generate 500000 characters per month for free. Perhaps, once we've decided on the wizard
  names to use and finalised the `script.toml` file, we can generate the audio files using
  Microsoft Azure and use them in the game. Please make a note that we will use Microsoft
  Azure to generate all the audio files for the game, and store them in the
  `assets/audio/` folder. The only issue with this is that the player's name cannot be
  made dynamically. It's OK, because I can just save one player name for the moment, as
  this will be the child that uses the game the most. [...] I have also playtested the
  game, and it worked well. There is a good variety of "Well done!" and "Good job!"
  cheers, and the friend is very encouraging. The only issue I encountered was when I
  fully charged the wand. The screen went to the upgrade screen, and my mouse hovered over
  one of the options and it cut off the explanation of what the player needs to do now,
  so it's not clear what the upgrade does. It would be good to make sure that no speech
  can be spoken while another speech is being spoken. That way, the player can hear the
  full explanation of what to do next. Please make sure that no speech can be spoken while
  another speech is being spoken, both for this example and for other instances of this
  during other parts of the game." (The full prompt is under "Prompts" below. Joelle stays
  until the script and the names are final, and the final clips are then made with
  Microsoft Azure, kept in `assets/audio/`, and committed: this is in `gameplay.md`,
  `PLAN.md` (Stage 11), and the `narration-pipeline` skill. All the game's speech is about
  56,000 characters, about a ninth of the free month. The friend is now never cut off:
  anything said while the friend is speaking waits until they have finished, and only the
  newest thing waits. Resting on a choice waits too, so "Your wand is full! Choose an
  upgrade." is always heard in full. The one exception is pausing, which stops the whole
  game, the friend included.)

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
3. One more suggestion. After the friend says "Now you try" and the player then enters the correct answer, it says "Well done!" or something similar. I think it should also speak the times table that was correct, so the player hears the answer as well. For example, it might say: "Well done! 1 x 4 = 4. Next question." And then the screen moves to the next question. Also, the minimum sized shield should really encompass the castle and the wizard's standing outside the castle. When the shield is charging, it should get even bigger than that, so we need for the minimum size of the shield to be bigger than the castle and the player + wizard specialists. Once these are implemented, I will playtest the 14 things to try, and send some feedback for further editting.
4. I have responded to the feedback in the file `claude_prompts/WCD_basegame_stage4_playtest.md`. Please read my responses and implement any changes to the game based on this feedback. I have also playtested the game, and it worked well. If you have any further queries/questions about the feedback, please ask them in the Queries section of this document and I will respond.
5. I have responded to your Query 5, and I have also responded to the playtest feedback in the file `claude_prompts/WCD_basegame_stage4_playtest.md`. Please read my responses and implement any changes to the game based on this feedback. I have also playtested the game, and it worked well overall so far. If you have any further queries/questions about the feedback, please ask them in the Queries section of this document and I will respond.
6. I have provided some additional feedback in the file `claude_prompts/WCD_basegame_stage4_playtest.md`. Please read my responses and implement any changes to the game based on this feedback. I have also playtested the game, and it worked well overall so far. If you have any further queries/questions about the feedback, or would like me to try out the game again, please ask queries in the Queries section of this document and I will respond or request additional feedback in the playtest document and I will fill it in.
7. I have provided some additional feedback in the file `claude_prompts/WCD_basegame_stage4_playtest.md`. Please read my responses and implement any changes to the game based on this feedback. I have also playtested the game, and it worked well overall so far. If you have any further queries/questions about the feedback, or would like me to try out the game again, please ask queries in the Queries section of this document and I will respond or you can request additional feedback in the playtest document and I will fill it in.
8. All files committed. Please note, I do not plan adding the `assets/art_prompts/` folder to the git repo, as it is only for prompts and not for the game itself. We can now close this stage. Please prepare the stage 5 document, and include any queries that you would like clarified.