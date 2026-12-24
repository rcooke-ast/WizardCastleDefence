# Prompt file for Wizard Castle Defence software generation -- STAGE 2

**Stage 2 — Learning engine.** All the maths logic, with no graphics, so it can be fully
tested. By the end of this stage, the game knows:

- which facts each level teaches;
- what each child has learned (the heatmap), saved after every answer;
- which facts each shield round and each wand round asks;
- whether an answer is right, has swapped digits, or is not right yet, and which three
  choices Help offers;
- when a battle is mixed, and which earlier table comes back;
- when a level can end, and when division opens.

There are no new screens. The question screens come in Stage 4, and the battles in
Stages 5 and 6. Everything here is proved by tests, including whole levels played by
simulated children. The plan for this stage is in `PLAN.md`, "Stage 2 — Learning
engine".

RJC creates the Stage 2 branch before any code is written. This document is not committed
yet, so it comes along to the new branch.

## Tasks

Do the tasks in order. Keep the log in `claude_prompts/logs/WCD_basegame_stage2_log.md`.
For each task, it records the date, what was done, the files changed, and the tests run
with their results (see the `stage-workflow` skill). The learning engine goes in a new
package, `wizardcastle/learning/`, in plain Python with no pygame, so it can be tested on
its own.

1. **Facts.** The 144 facts from `1 × 1` to `12 × 12`, and the 78 places on the heatmap:
   a fact and its turn-around share one place.
   - From the level order in the tuning file, find each level's new facts, and the facts
     it already knows from earlier levels.
   - Find the look-alike facts: facts whose answers have the same digits in a different
     order, such as `6 × 4 = 24` and `6 × 7 = 42`.

   *Done when:* tests check the 78 places, the new and already-known facts for all twelve
   levels against the table in `gameplay.md` ("Order"), and the look-alike pairs.

2. **The heatmap.** Each place records:
   - its stage: new, taught, learning, known, or remembered on a later day;
   - how strong it is now, and when it is next due (Task 3);
   - how often it was answered with and without help;
   - recent answer times (see Query 3).

   It moves from stage to stage like this:
   - **taught:** after its shield spell;
   - **learning:** answered with help;
   - **known:** answered without help in a wand round. The third step of a shield spell
     doesn't count, because the answer was showing a moment before;
   - **remembered:** known, and answered without help again on a later day.

   A swapped-digit answer that the child then corrects counts as answered without help,
   because it is not a mistake (`gameplay.md`). A known fact that needs help again goes
   back to learning; Query 2 asks what the spell book shows when that happens.

   *Done when:* tests walk a fact through every stage and back.

3. **Spacing.** Facts come back after longer and longer gaps as they get stronger, and
   sooner after Help (`gameplay.md`, "How questions are chosen").
   - Each fact has a strength from 1 to 5. A right answer without help moves it up one,
     and an answer with help moves it back to 1.
   - Within a session, the gaps are counted in rounds. Between sessions, they are counted
     in days (for example 1, 2, 4, 7, then 14 days).
   - The gaps go in a new `[review]` section of `config/tuning.toml`, with plain comments
     for RJC, and are checked like the other values.
   - Today's date is passed in, not read from the clock inside the engine, so tests can
     move time on.

   *Done when:* tests show the gaps growing as a fact gets stronger, and shrinking after
   Help.

4. **Choosing a shield round.** Four spells, chosen as `gameplay.md` says:
   - the first spell of a session is a known fact, when there is one;
   - then up to 2 new facts (4 in the first level);
   - then facts that needed help recently, then facts taught recently, then known facts;
   - look-alike facts are never taught in the same shield round or the one after;
   - before a mixed battle, the spells that are not new facts come from the returning
     wizard's table.

   *Done when:* tests check each rule, including a first session with nothing known yet.

5. **Choosing a wand round.** Six questions:
   - the 4 facts from the shield round just before, in a new order;
   - plus the new facts from the shield round before that;
   - with facts that need practice filling any gap;
   - and never a new fact.

   Which way round each question is written follows Query 1.

   *Done when:* tests check the mix and the new order, and that no wand round ever asks a
   new fact.

6. **Answers and Help.** The logic the question screens (Stage 4) will use:
   - an answer is right, has swapped digits (24 for 42, which is not a mistake), or is
     not right yet;
   - Help goes one step at a time: the picture, then three choices, then the explanation.
     A mistake moves it on one step;
   - the three choices are the right answer and its neighbours in the same times table
     (36, 42, and 48 for `6 × 7`), smallest first. They never include a swapped-digit
     answer: for `9 × 6 = 54`, 45 is skipped and the next one out is used instead
     (36, 54, and 63);
   - every question ends with the right answer and adds the same charge, whatever the
     answer's size.

   *Done when:* tests check the three choices for all 144 facts, the swapped digits, and
   the order of the Help steps.

7. **Mixed battles, the end of a level, and division.**
   - From level 3, about one battle in three is mixed, never the first battle of a
     level, and every level has at least one. A short level's last battle is mixed if
     none has been yet.
   - The returning table is the earlier table that needs the most practice on the
     heatmap. If two are equal, the one that came back least recently returns.
   - A level is ready to end after the battle in which every new fact has been taught and
     then answered in 2 later wand rounds, with or without help.
   - Division opens when all 78 facts are remembered on a later day, or when a grown-up
     opens it.
   - Until the battles exist (Stage 5), one battle here means one shield round and one
     wand round. Stage 5 adds the extra rounds when the shield runs low.

   *Done when:* tests check the mixed-battle rule for every level, and the level-end and
   division rules.

8. **Saving progress.**
   - The heatmap, and where the child is in the level (down to the question), are saved
     in the player's profile after every answer. Saving uses Stage 1's safe saving.
   - The profile's version becomes 2. A Stage 1 profile (version 1) is upgraded with
     nothing lost.

   *Done when:* tests stop and reload in the middle of a round and carry on at the same
   question, and upgrade a Stage 1 profile.

9. **Simulated children.** Tests that play whole levels, using fixed random seeds, with
   children who are:
   - always right, mostly right, half right, or almost never right;
   - using Help on every question;
   - forgetting between sessions.

   The tests check that:
   - every child finishes every level;
   - weak facts keep coming back in later levels;
   - no wand round asks a new fact;
   - the first spell of every session is known;
   - look-alike facts are kept apart;
   - a child who is always right takes about as many rounds per level as `gameplay.md`
     estimates.

   *Done when:* they all pass, and a table of rounds per level for each kind of child is
   in the log.

10. **Finish the stage.**
    - Run the whole test suite, `ruff format`, and `ruff check`.
    - Do a `maths-pedagogy` review of the rules as built.
    - Nothing a child sees or hears changes in this stage, so the accessibility review
      is brief and says so.
    - Complete the log, and write a short summary for RJC.

## Skills to use for this stage

- `stage-workflow`: how the stage runs (the order, the log, the queries, and no git
  changes).
- `maths-pedagogy`: how facts are taught, chosen, and spaced.
- `progress-mastery`: the heatmap, spacing, and saving progress safely.
- `pygame-testing`: tests that run on their own, with injected dates and random numbers.
- `level-balance`: the simulated children (here for the learning only; battles come in
  Stage 5).

## Context

- `CLAUDE.md`: the project, PEP 8, and the git rules.
- `PLAN.md`: "Stage 2 — Learning engine", and the notes above the stages.
- `gameplay.md`, which wins over every other file:
  - "Decided so far" ("The loop and the learning");
  - "Levels: the twelve wizards and baddies" ("Order", with the table of new facts);
  - "Charging the shield (learning)";
  - "Charging the wands (remembering)", including "Help";
  - "How questions are chosen";
  - "Numbers to tune";
  - "Division (later)".
- The Context section of `claude_prompts/setup.md`, especially "Supporting dyscalculia"
  and RJC's decisions at its end (no tricks or splitting, and see it, copy it, remember
  it).
- `config/tuning.toml`, and the Stage 1 code it builds on: `wizardcastle/config.py`,
  `wizardcastle/saves.py`, and `wizardcastle/settings.py`.
- The Stage 1 log, `claude_prompts/logs/WCD_basegame_stage1_log.md`.

## Queries

Each query has Claude's recommendation. Please answer on its RJC line. A query keeps its
number until it is settled.

### Query 1: Which way round a fact is asked

`6 × 7` and `7 × 6` share one place on the heatmap, but a child needs to know both: the
school check asks either. Recommendation: in its own level, a fact is written with that
level's table first (in the 6s level, `6 × 7`; in the 7s level, `7 × 6`, with the friend
pointing out the turn-around), so each level's facts look like one family. When a fact
comes back later, in review or a mixed battle, it is asked either way round, about half
the time each. The alternative is to always ask it the way it was first taught. That is
more predictable, but leaves the other order unpractised until school check practice.

RJC: I agree with the recommended approach. In its own level, a fact is written with that level's table first, and when a fact comes back later, it is asked either way round, about half the time each. If a fact has been seen before, the friend could give the hint, "6 × 7 is the same as 7 × 6! and you've seen that one before! Can you remember it?" to help the child recall the turn-around.

### Query 2: Can a lit fact in the spell book go out?

A known fact that needs help again goes back to learning, so it comes back sooner.
Recommendation: the spell book (Stage 9) shows the best a child has ever reached for each
fact, so a lit fact never goes out and a reward is never taken away. The heatmap privately
keeps how strong each fact is now, and uses that only to choose questions. The
alternative is for the spell book to show how strong each fact is now. That is more
accurate, but a lit fact could fade after a hard day.

RJC: I agree with the recommended approach. The spell book should only ever display the best a child has ever reached for each fact, so a lit fact never goes out and a reward is never taken away. A secret heatmap (visible in the grown-ups section) can keep track of how strong each fact is now. How strong each fact is now should be used to choose questions that need more practice, and also show the grown up where more support is required for the child. The grown up should also be able to see the average answer speed for the past 10 questions of that fact, so they can see if the child is struggling with that fact, and can get an idea of which facts need a little more practice to get the child's times below the 6 seconds per question required for the school practice check.

### Query 3: Does answer speed help choose questions yet?

`gameplay.md` says answer speed "may" be recorded privately to help choose questions.
Recommendation: record how long each answer takes from now on, leaving out pauses over
30 seconds, but don't use it to choose questions yet. A child who listens first, finds
the keys slowly, or reads slowly would otherwise look as if they didn't know a fact. Look
at the times after the try-out (Stage 7), and decide then. The alternative is to use it
now, for example by bringing a slow right answer back a little sooner.

RJC: I think it is OK to record how long each answer takes, particularly for the school practice check. The most important thing is that the child knows the answer, and can answer it correctly. Once they know the facts with some confidence, we should then use the answer speed to help choose questions. This will help the child to get their times below the 6 seconds per question required for the school practice check.

## Prompts

1. I have responded to your queries. Please read my responses to your queries and ask further questions if you need clarification. Then, please implement all tasks in order. There is no need to pause development between tasks, unless there is a query. If you have a query please pause the development, ask the query in the Queries section, and I will respond.
