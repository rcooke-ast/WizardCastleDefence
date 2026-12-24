# Prompt file for Wizard Castle Defence software generation -- STAGE 2

**Status:** complete, 24 December 2026 (Prompt 3). The log is
`claude_prompts/logs/WCD_basegame_stage2_log.md`.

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
   - the best stage it has ever reached, which the spell book shows, so a lit fact
     never goes out (Query 2);
   - the times of its last 10 answers without help, leaving out answers over 30
     seconds (Queries 2 and 3);
   - which way round it has been seen, for the turn-around hint (Query 1).

   It moves from stage to stage like this:
   - **taught:** after its shield spell;
   - **learning:** answered with help;
   - **known:** answered without help in a wand round. The third step of a shield spell
     doesn't count, because the answer was showing a moment before;
   - **remembered:** known, and answered without help again on a later day.

   A swapped-digit answer that the child then corrects counts as answered without help,
   because it is not a mistake (`gameplay.md`). A known fact that needs help again goes
   back to learning, but its best stage stays where it was (Query 2).

   *Done when:* tests walk a fact through every stage and back.

3. **Spacing.** Facts come back after longer and longer gaps as they get stronger, and
   sooner after Help (`gameplay.md`, "How questions are chosen").
   - Each fact has a strength from 1 to 5. A right answer without help moves it up one,
     and an answer with help moves it back to 1.
   - Within a session, the gaps are counted in rounds. Between sessions, they are counted
     in days (for example 1, 2, 4, 7, then 14 days).
   - The gaps go in a new `[review]` section of `config/tuning.toml`, with plain comments
     for RJC, and are checked like the other values.
   - **Answer speed** (Query 3): once a fact is known and answered right without help
     several times running, a slow average (over 6 seconds, the school check's pace)
     brings it back sooner, until it is quicker. Speed never changes a fact's stage,
     never locks a level, and is never shown to the child. Its values go in the tuning
     file too.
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

   Which way round each question is written (Query 1): with the level's table first in
   its own level, and either way round, about half the time each, when a fact comes back
   from review or in a mixed battle. A fact keeps the same order in the wand round as in
   its shield spell. A question whose turn-around has been seen before, but not itself, is
   marked, so the friend can give the hint.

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

No queries are open. A new query gets its own heading here, with Claude's
recommendation and an RJC line, and keeps its number until it is settled. Queries 1 to 5
were all settled (see the record below).

### Record of RJC's answers

RJC's words, kept as written.

#### Prompt 3

- When can a level end?: "For now, I'd encourage a slightly stricter rule. For a child to
  get to the next wizard they need to know at least 10 of the 12 facts in the current
  wizard's table. This means that a child can move on to the next wizard when they have
  learned at least 10 of the 12 facts in the current wizard's table, and no more than 5
  facts are still being learned. The goal is not to rush through the game, but to play many
  battles to gain confidence in each of the times tables. As you would have read in the
  online material. Children spend year 2 learning some times tables facts, then year 3 they
  learn more times tables, and then year 4 they learn the remaining times tables. So, it is
  more important that a child has a really solid grasp of their current times tables before
  moving on to new challenges. This will ensure that children have a good grasp of most
  facts before moving on to any new facts, while still allowing them to progress through
  the game." (Built as RJC asked. A level ends once every new fact is taught and has had
  its 2 wand rounds, at least 10 of the 12 facts in the table are known, and no more than 5
  facts are still being learned. So that no child is stuck, a level ends anyway after 30
  battles, and the facts still being learned follow the child; any facts not yet taught are
  taught first in the next level. The numbers are in the tuning file. See the Stage 2 log
  for the simulations.)

#### Prompt 2

- Fewer new facts when a child is struggling: "I agree with the recommendation, but it is
  better to make sure that the child has a good grasp on most facts before moving on to any
  new facts. If they are struggling with more than 5 facts, then we should not move onto
  learning new facts. For this reason, there should be a maximum number of facts that the
  child is still learning before moving on to learning any new facts. I suggest that if the
  child is still learning 5 or more facts, then we should not move onto learning any new
  facts. We should focus on getting these 5 facts more familiar before moving on to any new
  facts. Remember, they will also need to remember all the facts from a previously learned
  times table while they start learning a new set of times tables. For example, the player
  may need to return back to previously learned tables to make sure these stay in their
  memory as well. For example, if they are struggling to recall the 2x tables, then we
  might be able to say "Oh no, the trolls are coming back, let's help <wizard_02_name>
  protect the castle!". By makign sure a child has a firm grip on the Times Tables they are
  currently learning, will ensure they don't get overwhelmed or confused, and this is so
  important for children with dyscalculia and issues with retaining things in working
  memory. Please consider this with evidence available online to ensure that we are not
  overloading the children that this game is designed for. We should try to find a balance,
  and my feeling is the 5 facts in the learning stage is probably as high as we want to go.
  Ideally, we shouldn't be moving onto new times tables until the child has a good grasp of
  all the current times tables. This will ensure that the child has a good grasp on most
  facts before moving on to any new facts." (No new facts are taught while 5 or more facts
  are still being learned (taught, or needing help last time), and new facts never take the
  number past 5. So that no child is stuck, one new fact is taught anyway after 3 shield
  rounds in a row with none. A battle is also mixed when an earlier table has 2 or more
  facts still being learned, so its baddies come back and its wizard helps. All three
  numbers are in the tuning file. The evidence Claude found supports a limit of about 5
  (see `gameplay.md`, "How questions are chosen", and the Stage 2 log). Whether a level
  should also wait until its table is known became Query 5.)

#### Prompt 1

- Query 1: Which way round a fact is asked: "I agree with the recommended approach. In its
  own level, a fact is written with that level's table first, and when a fact comes back
  later, it is asked either way round, about half the time each. If a fact has been seen
  before, the friend could give the hint, "6 × 7 is the same as 7 × 6! and you've seen that
  one before! Can you remember it?" to help the child recall the turn-around." (Written
  with the level's table first in its own level, and either way round, about half the time
  each, when it comes back later. The engine marks a question whose turn-around has been
  seen before, so the friend can give the hint. The hint's wording goes into the script in
  Stage 3.)
- Query 2: Can a lit fact in the spell book go out?: "I agree with the recommended
  approach. The spell book should only ever display the best a child has ever reached for
  each fact, so a lit fact never goes out and a reward is never taken away. A secret
  heatmap (visible in the grown-ups section) can keep track of how strong each fact is now.
  How strong each fact is now should be used to choose questions that need more practice,
  and also show the grown up where more support is required for the child. The grown up
  should also be able to see the average answer speed for the past 10 questions of that
  fact, so they can see if the child is struggling with that fact, and can get an idea of
  which facts need a little more practice to get the child's times below the 6 seconds per
  question required for the school practice check." (The heatmap keeps the best stage each
  fact has ever reached, for the spell book (Stage 9), and how strong it is now, for
  choosing questions and for the grown-ups area (Stage 10). It keeps the times of the last
  10 answers to each fact, so the grown-ups area can show their average.)
- Query 3: Does answer speed help choose questions yet?: "I think it is OK to record how
  long each answer takes, particularly for the school practice check. The most important
  thing is that the child knows the answer, and can answer it correctly. Once they know the
  facts with some confidence, we should then use the answer speed to help choose questions.
  This will help the child to get their times below the 6 seconds per question required for
  the school practice check." (Times are recorded from now on. Once a fact is known with
  some confidence (known, and answered right without help several times running), a slow
  average brings it back sooner, until it is quicker than 6 seconds. Speed never changes a
  fact's stage, never locks a level, and is never shown to the child.)

## Prompts

1. I have responded to your queries. Please read my responses to your queries and ask further questions if you need clarification. Then, please implement all tasks in order. There is no need to pause development between tasks, unless there is a query. If you have a query please pause the development, ask the query in the Queries section, and I will respond.
2. I have responded to your latest query, and suggested that we need a little more evidence or careful thought about how many facts we should allow to be "still learning" before we try to move on to the next levels or introducing new facts. Please read my responses to your query and ask further questions if you need clarification. Then, please implement any changes that are needed to complete this stage, and update any of the `gameplay.md` or `PLAN.md` files to account for my responses to the queries. There is no need to pause development between tasks, unless there is a query. If you have a query please pause the development, ask the query in the Queries section, and I will respond. Please assess if we have now completed the tasks for Stage 2, and if so, please finalise the log, close the stage, and write the stage 3 document. Otherwise, if there are still some tasks that we need to complete, or queries that need to be resolved before these tasks can be completed, please ask your queries in the Queries section.
3. I have responded to query 5. Please read my response to your query and ask further questions if you need clarification. Then, please implement any changes that are needed to complete this stage, and update any of the `gameplay.md` or `PLAN.md` files to account for my responses to the queries. There is no need to pause development between tasks, unless there is a query. If you have a query please pause the development, ask the query in the Queries section, and I will respond. Please assess if we have now completed the tasks for Stage 2, and if so, please finalise the log, close the stage, and write the stage 3 document. Otherwise, if there are still some tasks that we need to complete, or queries that need to be resolved before these tasks can be completed, please ask your queries in the Queries section.