# Stage 2 log: Learning engine

Branch: `basegame_stage2`. Stage document: `claude_prompts/WCD_basegame_stage2.md`.

## 24 December 2026: Prompt 1

RJC answered the three queries. Their words are recorded in the stage document:

- **Query 1:** a fact is written with the level's table first in its own level, and
  either way round, about half the time each, when it comes back later. The friend gives
  a hint when the child has seen the fact only the other way round.
- **Query 2:** the spell book never dims. A private heatmap of how strong each fact is now
  chooses questions and is shown in the grown-ups area, with the average time of the
  fact's last 10 answers.
- **Query 3:** answer times are recorded. Once a fact is known with some confidence, speed
  helps choose questions, so slow facts get more practice towards 6 seconds.

These decisions were written into `gameplay.md`: "Decided so far", "Order", "Rewards and
progress", "How questions are chosen", "Settings and grown-ups", and the suggestions
table. Stage 10 in `PLAN.md` now includes the grown-ups heatmap.

The engine is a new package, `wizardcastle/learning/`, in plain Python with no pygame.

### Task 1: Facts

Done: `wizardcastle/learning/facts.py`.
- The 144 facts, and the 78 places on the heatmap. A fact and its turn-around share one
  place.
- Each level's new facts and already-known facts, from the level order, written with the
  level's table first.
- The look-alike facts: answers with the same digits in a different order, such as 24
  and 42. Facts with the same answer, such as `3 × 8` and `4 × 6`, are not counted as
  look-alikes, because `gameplay.md` only describes digit swaps.

Tests: `tests/test_learning_facts.py` (17 passed):
- the 78 places;
- the new and already-known counts for all twelve levels, against `gameplay.md`;
- every place being new in exactly one level;
- facts being written table first;
- the look-alikes.

### Task 2: The heatmap

Done: `wizardcastle/learning/heatmap.py`. Each place keeps:
- its stage, and the best stage it has ever reached (for the spell book, Query 2);
- its strength from 1 to 5, and when it was last asked;
- how often it was answered with and without help;
- its wand rounds since it was taught (for the end of the level);
- the times of its last 10 answers without help;
- which way round it has been seen (for the hint, Query 1).

Decisions:
- **Known** needs a right answer without help in a wand round. The third step of a
  shield spell doesn't count, because the answer was showing a moment before.
- **Remembered** means right again without help in a wand round, on a later day.
- A slip on a shield spell's third step counts as needing help.
- Answer times are kept only from wand rounds, and answers over 30 seconds are left out.
- Places never touched are not written to the save file, which keeps it small.

Tests: `tests/test_learning_heatmap.py` (8 tests, with Task 3's):
- a fact going through every stage and back, while its best stage stays;
- only a wand round making a fact known;
- the last 10 times kept, leaving out long, helped, and shield-round answers;
- the turn-around hint;
- saving and loading.

### Task 3: Spacing

Done: `wizardcastle/learning/spacing.py`, and new `[review]` and `[answer_speed]` values
in `config/tuning.toml`, each with a plain comment. `config.py` checks them, and
`load_tuning` reads them.
- A right answer without help in a wand round makes a fact one stronger. Help makes it 1
  again.
- A fact is due once enough rounds and enough days have passed for its strength. The
  starting gaps are 1, 2, 4, 6, and 8 rounds, and 0, 0, 1, 3, and 7 days.
- **Speed (Query 3):** once a fact is known and has strength 3 or more (right without
  help at least twice running), an average over 6 seconds spaces it as if it were
  strength 3, so it comes back sooner, until it is quicker. Speed never changes a fact's
  stage.

Tests:
- the gaps growing with strength and matching the tuning file;
- Help bringing a fact back the very next round;
- a slow, confident fact coming back sooner, while an unsure one is unchanged;
- speed never changing the stage.

### Task 4: Choosing a shield round

Done: `choose_shield_round` in `wizardcastle/learning/rounds.py`. The order:
1. A known fact first in a session: the strongest, so the child succeeds.
2. Then new facts, in order (2, or 4 in level 1), skipping look-alikes of this round's and
   the last round's new facts.
3. Then facts that needed help, most recent first.
4. Then this level's new facts that still need wand rounds.
5. Then other taught facts.
6. Then known facts: due ones first, then slow ones, then the weakest.

In a mixed battle, the review spells come only from the returning table. A fact that
looks like one of this round's new facts goes last.

Tests (`tests/test_learning_rounds.py`, 10 tests, with Task 5's):
- the first ever round;
- the first spell of a session;
- two new facts at most;
- help before taught before known;
- the 3s level's look-alikes (`3 × 4 = 12` and `3 × 7 = 21`);
- a mixed battle's review coming from the returning table;
- the way round, which is about half and half for review facts;
- the hint.

### Task 5: Choosing a wand round

Done: `choose_wand_round`. A wand round holds:
- the shield round's 4 facts, the same way round as their spells;
- the new facts from the shield round before;
- facts that need practice, this level's unfinished new facts first.

It never asks a new fact, and is shuffled so the shield facts come in a new order and no
fact comes twice in a row.

**Finding (fixed):** at the very start of the game, only the first 4 facts have ever been
taught, so a wand round couldn't find 6 different facts. Two of that round's facts are now
asked a second time, never twice in a row. Nothing else in the game is affected.

Tests: the mix, the new order, no new facts, the gap filling, and the hint.

### Task 6: Answers and Help

Done: `wizardcastle/learning/answers.py`.
- An answer is right, swapped (the same digits in a different order, so `21` for 12 or
  `123` for 132), or not yet.
- **The three choices** are the right answer and its nearest neighbours in the same times
  table, smallest first. A look-alike is skipped (for `9 × 6` they are 36, 54, and 63).
- **`WandQuestion`:** Help goes picture, choices, then explanation, and a mistake moves
  on one step. Swapped digits don't count as a mistake.
- **`ShieldSpell`:** see it, copy it, then remember it. A slip brings the answer back to
  copy, and that finishes the spell, so a child can never be stuck in a loop.
- Every question adds the same charge.

Tests (`tests/test_learning_answers.py`, 151 passed):
- the three choices for all 144 facts;
- the examples in `gameplay.md`;
- the Help steps;
- swapped digits;
- a shield spell, with and without a slip;
- equal charge.

### Task 7: Mixed battles, the end of a level, and division

Done: `wizardcastle/learning/levels.py`.
- **Mixed battles:** from level 3, battles 3 and 6 are mixed, never the first battle, and
  a level's last battle is mixed if none has been yet.
- **The returning table:** the earlier table that needs the most practice, by the average
  need of its places. A tie goes to the table that came back least recently.
- **The end of a level:** once every new fact is taught and has been in 2 wand rounds, the
  battle after that wand round is the level's last (always won, from Stage 5).
- **Division:** opens when all 78 places are remembered, or a grown-up opens it.

Tests (`tests/test_learning_levels.py`, 16 passed):
- the mixed-battle rule, for every level and every length;
- the returning table, and taking turns;
- the level-end rule, with and without help;
- division.

### Task 8: Saving progress

Done: `wizardcastle/learning/learner.py`, which brings it all together. It keeps the
heatmap, the level, the battle plan, the current round and question, and the earlier
rounds' new facts. All of that goes into the player's profile (`Profile.progress`).

Profiles are now version 2: a version 1 profile from Stage 1 is upgraded, keeping its
settings and its date. The screens (from Stage 4) save after every answer.

Tests (`tests/test_learning_progress.py`, 4 passed):
- stopping in the middle of a shield round and carrying on at the same question;
- a whole learner saving and loading unchanged;
- a Stage 1 profile being upgraded;
- a new profile starting at level 1.

### Task 9: Simulated children

Done: `tests/simulated.py` and `tests/test_learning_simulated.py` (21 passed). Six kinds
of child play the whole game three times each (three seeds), checking every rule as they
go. Each session is 3 battles, and each session is on a new day. To see the tables:
`conda run -n py313 python -m tests.simulated`.

Battles in each level:

| Child | L1 | L2 | L3 | L4 | L5 | L6 | L7 | L8 | L9 | L10 | L11 | L12 | All |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| always right | 5 | 7 | 6 | 6 | 5 | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 52 |
| mostly right | 5 | 7 | 6 | 6 | 5 | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 52 |
| half right | 5 | 7 | 6 | 6 | 5 | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 52 |
| almost never right | 5 | 7 | 6 | 6 | 5 | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 52 |
| uses Help every time | 5 | 7 | 6 | 6 | 5 | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 52 |
| forgets between sessions | 6 | 7 | 6 | 6 | 5 | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 53 |

The 78 places at the end of the game:

| Child | taught | learning | known | remembered | weak facts asked later |
|---|---|---|---|---|---|
| always right | 0 | 0 | 24 | 54 | 0 |
| mostly right | 0 | 2 | 27 | 49 | 42 |
| half right | 0 | 4 | 67 | 7 | 100 |
| almost never right | 0 | 72 | 6 | 0 | 126 |
| uses Help every time | 0 | 78 | 0 | 0 | 129 |
| forgets between sessions | 0 | 3 | 48 | 27 | 85 |

What this shows:
- **Every child finishes every level, at the same pace,** because a level ends once each
  new fact has had its wand rounds, with or without help. No child is ever held back.
- **The difference shows in what they have learned,** and weak facts keep coming back in
  later levels ("weak facts asked later").
- **Level 1 takes 5 battles, not about 4.** A wand round has room for only 2 of the 4 new
  facts from the round before. The table in `gameplay.md` is updated to 5, and its total
  to about 52.
- **The struggling child is the open question:** see the review below, and Query 4.

### Fixes to Stage 1 code found along the way

- **An occasional crash in the tests** (a segmentation fault, in about 1 run in 3). The
  tests stopped and restarted pygame between tests, which left windows behind that later
  crashed `test_the_game_starts_from_its_own_start_up`. The game itself starts pygame
  only once. Now:
  - the tests start pygame once (`tests/conftest.py`);
  - off-screen displays share one hidden window (`wizardcastle/display.py`);
  - that test no longer stops pygame.
- **A real fault in the text helper.** Its spacing and letter caches were keyed by each
  font's id. Python can reuse an id once a font is gone, so a new font could be given
  another font's spacing: OpenDyslexic got Andika's in one test run. The caches now use
  the font itself as the key, which keeps it alive (`wizardcastle/text.py`). In the game,
  fonts are kept for good, so this could only have shown up with fonts made outside the
  cache, but it is fixed either way.
- After both fixes, the whole suite was run 12 times in a row, and passed every time.

### Task 10: Finishing the stage

**Tests:** `conda run -n py313 python -m pytest` gives 339 passed (112 from Stage 1 and
227 new). `ruff check` passes, and `ruff format --check` reports nothing to change. Code
lines are within 79 characters, and comments and docstrings within 72.

**Accessibility:** nothing a child sees or hears changes in this stage. The engine only
chooses questions. The screen-check tool was run again after the text helper fix, and
the screens are unchanged.

**Maths-pedagogy review** (the `maths-pedagogy` skill), weaknesses first:

- **Should-fix, for RJC to decide (Query 4): new facts keep coming at the same pace for a
  child who is struggling.** Every shield round teaches up to 2 new facts. The child who
  was almost never right ended with 72 of 78 facts still "learning", meeting 2 new facts
  every round on top of the pile. The skill asks for difficulty to respond to the child's
  mastery. `gameplay.md` says "up to 2", so teaching 1 when many facts need help fits the
  rules, but it would make a struggling child's levels a little longer, so it is RJC's
  call.
- **Nice-to-have: the longest gap is 7 days.** For memory over months, longer gaps (14 or
  30 days) may help. These are tuning values, and can wait for the playtest (Stage 12).
- **Nice-to-have: facts with the same answer** (`3 × 8` and `4 × 6`) are not kept apart.
  Only digit swaps are, as `gameplay.md` says. The evidence for either is thin.
- **Passes:**
  - sequencing: the level order, a few new facts at a time, and see it, copy it,
    remember it;
  - turn-around facts: shared, either way round later, with a hint;
  - no tricks and no splitting;
  - spaced, cumulative review, with help bringing a fact back sooner and weak facts
    following the child;
  - retrieval mixed with recognition (Help's three choices);
  - the first spell of a session is a success;
  - no time pressure: speed is private and only nudges review for confident facts;
  - every question ends with the right answer, and adds the same charge.

**Verdict:** the engine follows `gameplay.md`. One question for RJC (Query 4) would make
it kinder to children who are struggling.

### Left open

- **Query 4** in the stage document. If RJC agrees, it is a small change: one tuning value
  and one rule in `choose_shield_round`, with a test.
- A good point to commit is now.

## 24 December 2026: Prompt 2

RJC answered Query 4. Their words are recorded in the stage document. In short:
- no new facts while the child is still learning 5 or more facts;
- earlier tables come back when the child struggles with them ("Oh no, the trolls are
  coming back!");
- ideally, no new times table until the current one is firmly held;
- check the evidence, and find a balance.

### The evidence

- **A limit on new facts at a time:** each child has an "acquisition rate", the number of
  new facts they can take in at once. Teaching more than that lowers how many they
  remember. For multiplication facts it averaged about 4 (Burns, Zaslofsky, Maki, and
  Kwong 2016, in *Assessment for Effective Intervention*; a related study, Haegele and
  Burns, looked at children with a learning disability).
- **Mostly known material:** a review of 13 studies of drill found practice worked best
  when about 90% of the items were already known, and poorly when under half were (Burns
  2004, *Remedial and Special Education*).
- **Working memory:** children with mathematical learning difficulties have weaker working
  memory and find it harder to retrieve facts. Retrieving a fact from memory frees
  working memory that counting would use up.
- **Fadeout:** gains often fade after practice stops, so earlier tables need to keep coming
  back.

RJC's limit of 5 fits this well: just above the average limit of about 4, and it keeps
most of each round's facts known.

These sources were found with a web search; only their summaries were read, not the full
papers. The two Burns studies are listed in `gameplay.md`, "Sources".

### What changed

- **The pause on new facts.** No new facts are taught while 5 or more are still being
  learned, and new facts never take the number past 5 (`new_fact_limit` in
  `wizardcastle/learning/rounds.py`). "Still being learned" means taught but not yet
  answered right without help, or needing help last time, in any table
  (`Heatmap.still_learning`).
- **The safety valve.** One new fact is taught anyway after 3 shield rounds in a row with
  none, so no child is ever stuck on the same facts for good. The learner counts the
  rounds without a new fact, and saves the count.
- **Struggling tables come back.** A battle is also mixed when an earlier table has 2 or
  more facts still being learned. The returning table is chosen from those tables
  (`struggling_tables` in `wizardcastle/learning/levels.py`). It is still never the
  first battle of a level.
- **The tuning file** has the three new values (`most_still_learning = 5`,
  `one_new_fact_after_rounds = 3`, and `bring_back_when_still_learning = 2`), each with a
  comment, and `config.py` checks them.
- **`gameplay.md`:** "Decided so far", "How questions are chosen" (with the evidence),
  "Numbers to tune", the suggestions table, and "Sources".
- **`PLAN.md`:** Stage 2.

### Tests

New tests:
- the pause with 5 facts still being learned;
- one new fact with 4, and two with 3;
- the safety valve;
- a struggling earlier table coming back (and this level's own facts not counting);
- a new simulated child, "struggling but improving", who gets better at each fact as they
  practise it.

The simulated children now check, as they play, that new facts only come while fewer than
5 are still being learned or once the valve opens, and that no child is ever stuck. The
old test that every level finishes within 2 battles of the estimate no longer fits the
rule for struggling children. It was replaced by:
- every child finishing;
- a child who is always right matching the estimate exactly;
- a child who is mostly right staying within 2 battles of it in every level;
- the improving child ending with at least 60 facts known.

`conda run -n py313 python -m pytest` gives 348 passed, five runs in a row. `ruff check`
passes, and `ruff format --check` reports nothing to change. Lines are within the limits.

### Simulated children, with the pause

| Child | L1 | L2 | L3 | L4 | L5 | L6 | L7 | L8 | L9 | L10 | L11 | L12 | All |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| always right | 5 | 7 | 6 | 6 | 5 | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 52 |
| mostly right | 5 | 7 | 7 | 6 | 5 | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 53 |
| half right | 6 | 12 | 7 | 13 | 10 | 7 | 5 | 4 | 3 | 7 | 2 | 3 | 79 |
| almost never right | 26 | 44 | 40 | 36 | 32 | 28 | 24 | 20 | 16 | 12 | 8 | 4 | 290 |
| uses Help every time | 31 | 44 | 40 | 36 | 32 | 28 | 24 | 20 | 16 | 12 | 8 | 4 | 295 |
| forgets between sessions | 6 | 8 | 9 | 8 | 7 | 6 | 5 | 6 | 4 | 4 | 2 | 2 | 67 |
| struggling but improving | 7 | 7 | 7 | 7 | 6 | 5 | 6 | 4 | 3 | 3 | 2 | 2 | 59 |

The 78 places at the end of the game:

| Child | taught | learning | known | remembered | weak facts asked later |
|---|---|---|---|---|---|
| always right | 0 | 0 | 24 | 54 | 0 |
| mostly right | 0 | 0 | 24 | 54 | 46 |
| half right | 0 | 3 | 57 | 18 | 180 |
| almost never right | 0 | 19 | 58 | 1 | 1302 |
| uses Help every time | 0 | 78 | 0 | 0 | 1332 |
| forgets between sessions | 0 | 6 | 28 | 44 | 115 |
| struggling but improving | 0 | 4 | 11 | 63 | 45 |

What this shows:
- **Children who mostly get it right are barely affected.**
- **Struggling children learn far more before moving on.** The half-right child ends with
  75 facts known or remembered, against 74 before, and only 3 still being learned
  instead of 4; more of their facts are now remembered (18 instead of 7). The child who
  is almost never right ends with 59 known instead of 6. That child now takes 290
  battles instead of 52, but these simulated children never improve, so that is a worst
  case.
- **The child who struggles but improves,** more like a real child, takes 59 battles (7
  more than a child who is always right), and ends with 74 facts known or remembered.
- **The child who always needs Help still finishes,** slowly, thanks to the safety valve.

### Query 5: when can a level end?

RJC's wish that ideally a new times table waits until the current one is firmly held
pulls against "the child is never held back" in `gameplay.md`. Claude tried a stricter
rule in a scratch copy, without changing the game: a level waits until every new fact is
known, and ends anyway after 4 battles more than usual. It made struggling children wait
8 to 19 more battles for a few more facts known by the end. Both tables are in Query 5,
in the stage document. Claude recommends keeping the current rule, because the pause
already keeps every child to 5 facts on the go.

### Is Stage 2 complete?

Not yet at the end of Prompt 2: Query 5 was open. See Prompt 3, below.

## 24 December 2026: Prompt 3

RJC answered Query 5, choosing a stricter rule. A child moves on to the next wizard only
when at least 10 of the 12 facts in the current wizard's table are known, and no more
than 5 facts are still being learned: "The goal is not to rush through the game, but to
play many battles to gain confidence in each of the times tables." Their words are
recorded in the stage document.

### What changed

- **The level-end rule** (`is_ready_to_end` in `wizardcastle/learning/levels.py`). A level
  is ready to end once:
  - every new fact is taught and has had its 2 wand rounds;
  - at least 10 of the table's 12 facts are known now (`table_facts_known`);
  - no more than 5 facts are still being learned.
- **A safety net, which Claude added.** A level ends anyway after 30 battles, so that a
  child who keeps needing help is never stuck. The facts still being learned follow the
  child. The 30 is a tuning value (`ends_anyway_after_battles`), so RJC can raise it.
- **A gap the safety net opened, now fixed.** New facts were only ever taught in their own
  level, so a level that ended at 30 battles could leave facts that were never taught at
  all (8 for the two weakest simulated children). Any facts left untaught from earlier
  levels are now taught first in the next level (`Learner.facts_to_teach`), so no fact is
  ever skipped.
- **The tuning file** has `facts_known_to_move_on = 10` and
  `ends_anyway_after_battles = 30`, each with a comment, and `config.py` checks them.
- **`gameplay.md`:**
  - "Decided so far": the new level-end rule, and "never stuck" in place of "never held
    back";
  - the estimates table now says "Battles (at least)", with a note that children who need
    more practice play more battles, by design;
  - "Numbers to tune", and the suggestions table.
- **`PLAN.md`:** Stage 2.

### Tests

New tests:
- a level ending with 12 or 10 known facts but not 9;
- no more than 5 still being learned;
- the 2 wand rounds still being needed;
- an untaught fact keeping a level going;
- the safety net at 30 battles.

The simulated children now also check, whenever a level ends, that the rule held (or that
the level reached 30 battles), and that by the end every fact has been taught.

`conda run -n py313 python -m pytest` gives 349 passed, five runs in a row. `ruff check`
passes, `ruff format --check` reports nothing to change, and lines are within the limits.

### Simulated children, with both rules

| Child | L1 | L2 | L3 | L4 | L5 | L6 | L7 | L8 | L9 | L10 | L11 | L12 | All |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| always right | 5 | 7 | 6 | 6 | 5 | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 52 |
| mostly right | 5 | 7 | 7 | 6 | 5 | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 53 |
| half right | 11 | 9 | 10 | 9 | 10 | 6 | 6 | 7 | 6 | 4 | 3 | 2 | 83 |
| almost never right | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 15 | 345 |
| uses Help every time | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 360 |
| forgets between sessions | 6 | 9 | 8 | 7 | 8 | 6 | 5 | 6 | 5 | 3 | 2 | 3 | 68 |
| struggling but improving | 8 | 7 | 7 | 7 | 6 | 6 | 6 | 4 | 4 | 3 | 2 | 2 | 62 |

The 78 places at the end of the game:

| Child | taught | learning | known | remembered | weak facts asked later |
|---|---|---|---|---|---|
| always right | 0 | 0 | 24 | 54 | 0 |
| mostly right | 0 | 0 | 24 | 54 | 46 |
| half right | 0 | 3 | 50 | 25 | 156 |
| almost never right | 0 | 5 | 73 | 0 | 1681 |
| uses Help every time | 0 | 78 | 0 | 0 | 1897 |
| forgets between sessions | 0 | 0 | 35 | 43 | 112 |
| struggling but improving | 0 | 1 | 10 | 67 | 33 |

What this shows:
- **Children who mostly get it right are not slowed at all.**
- **The child who struggles but improves,** the most realistic, plays 62 battles instead of
  52 and ends with 77 of 78 facts known or remembered.
- **The child who forgets between sessions** ends with every fact known or remembered.
- **The two children who never improve** reach the 30-battle safety net in nearly every
  level, which is what it is for. The one who is almost never right still ends with 73
  facts known.

### Stage 2 is complete

- **Tasks:** all ten are done.
- **Queries:** all five are answered. RJC's decisions are in `gameplay.md` and `PLAN.md`.
- **Tests:** all 349 pass.

Nothing a child sees or hears changed in Prompts 2 and 3, so no new accessibility review
or screen-check pictures were needed: the words these rules will speak (the trolls
coming back) are reviewed in Stage 3, when they are written.

Stage 2 is marked complete in its stage document and in `PLAN.md`.

Carried forward:
- **To Stage 3:** the wording of the turn-around hint, of "Oh no, the trolls are coming
  back!", and of the friend's goodbye after "Stop here".
- **To Stage 4:** the question screens use `ShieldSpell`, `WandQuestion`, and the learner.
- **To Stage 5:** the battles add the extra shield and wand rounds when the shield runs
  low.
- **To Stage 10:** the grown-ups area shows the private heatmap, with each fact's average
  time.
- **To RJC:** the 30-battle safety net can be raised in the tuning file if it feels too
  soon.

The Stage 3 document is `claude_prompts/WCD_basegame_stage3.md`.
