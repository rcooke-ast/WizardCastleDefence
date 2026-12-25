# Prompt file for Wizard Castle Defence software generation -- STAGE 4

**Status:** all nine tasks done, 24 December 2026 (Prompt 1), with RJC's answers and
playtest findings built in (Prompts 2 and 3). RJC played the 14 things to try, and the
changes asked for are built (Prompt 4, 25 December 2026). One query is open: Query 5,
below. Next, RJC tries the changes: the second part of
`claude_prompts/WCD_basegame_stage4_playtest.md`, from task 15. The log is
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

Query 5 is open. A new query gets its own heading here, with Claude's recommendation and
an RJC line, and keeps its number until it is settled. Queries 1 and 2 were settled in
Prompt 1, and Queries 3 and 4 in Prompt 2 (see the record below).

### Query 5: The word on the Help button, and "just ask"

RJC asked (playtest task 5) whether the Help button should change to "More help" after
the first step, and "Even more help" after the second, so a child knows there is more,
with the friend saying so too. I built it, and it doesn't fit. The Help button is as wide
as the number pad, with its picture beside the word:
- "Even more help" is wider than the room beside the picture from the middle text size
  up, in both fonts;
- at the largest size in OpenDyslexic, even "More help" (419 units) is wider than the
  whole button (416).

So the button still says "Help" at every step, and after the picture the friend says RJC's
words from the other feedback: "If you need more help, just ask!" A child can't ask out
loud, though, and a child who takes words literally may try to.

Recommendation: keep the one word "Help", the same at every step, and have the friend say
exactly what to do: "Here is a picture to help. If you need more help, press Help again."
The same word on the same button every time is easy to recognise for a child who reads
little, and the friend's words say there is more.

The other ways:
- Make the Help button two rows high, with "More help" or "Even more help" under its
  picture. The number keys would get smaller to make room (they must stay at least as big
  as the corner buttons), and every size would need checking again.
- Show "More help" only where it fits, and "Help" at the larger text sizes. Then the
  button would say different things to different children.

RJC: I agree with your recommendation. Let's keep the Help button the same at every step, and have the friend say exactly what to do: "Here is a picture to help. If you need more help, press Help again." This will make it clear for children who read little, and they will know there is more help available.

### Record of RJC's answers

RJC's words, kept as written.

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