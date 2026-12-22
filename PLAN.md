# Wizard Castle Defence — Development plan

The stages below are done in order, and each builds on the ones before. RJC creates a git
branch at the start of each stage. Each stage will get its own document, based on
`claude_prompts/WCD_basegame_stageX.md`, in the next task (Task 5).

- **Gameplay** is described in [`gameplay.md`](gameplay.md), the single source of truth.
  This plan does not repeat it.
- **Background and principles** are in the Context section of
  [`claude_prompts/setup.md`](claude_prompts/setup.md).
- **Technical starting point:** the game runs on this computer only (a Mac), using Python
  3.13 and pygame-ce 2.5.8, which are already installed in the `py313` environment.
  Spoken narration can be made offline with the Mac's built-in UK English voices.

**Before Stage 1:** create the new skills (Prompt 5 in `setup.md`) and the stage documents
(Task 5).

**Every stage ends with:** all tests passing, an `accessibility-review` of anything a child
will see or hear, a stage log in `claude_prompts/logs/`, and a review by RJC.

**RJC input** marks decisions to be made in, or before, that stage.

## Stage 1 — Foundations

An empty but solid game that every later stage builds on.

- Set up the project layout, the main game loop, and switching between screens, with
  pause available everywhere.
- Build the shared theme (fonts, colours, spacing) and one shared text helper that
  handles letter spacing, line spacing, and wrapping.
- Save and load settings and player profiles safely.
- Load images and sounds by name, with safe fallbacks if a file is missing. Give speech,
  effects, and music separate volumes.
- Set up `pytest` tests that run without a window, and the `screen-check` tool that saves
  each screen as an image.

**Skills:** `stage-workflow`, `pygame-scene`, `theme-tokens`, `settings-profiles`,
`asset-pipeline`, `audio-cues`, `pygame-testing`, `screen-check`.

**RJC input:** the name of the code package (suggestion: `wizardcastle`), window size or
full screen, and the starting colour palette.

## Stage 2 — Learning engine

All the maths logic, with no graphics, so it can be fully tested.

- Facts and turn-around facts (78 in total), the heatmap, and saving progress.
- Choosing questions: mostly known facts, a few being learned, at most two new, spaced
  review, look-alike facts kept apart, and a warm-up.
- The level order and each wizard's trick, stored as data.
- The three steps of help after a mistake, and the rule that every completed question
  charges the wand equally.
- Tests that use simulated children of different abilities.

**Skills:** `maths-pedagogy`, `progress-mastery`, `pygame-testing`.

**RJC input:** the level order, round length, and how facts are spoken (`gameplay.md`
Queries 3, 6, and 7).

## Stage 3 — Voice and words

Make every word speakable before the screens are built, so no screen is ever made without
narration.

- One script file holding every spoken line, kept in step with the on-screen text.
- Generate voice clips with a Mac voice, and check that every line has a clip.
- A "hear it again" button and captions.
- Check all wording with `child-copy`.

**Skills:** `narration-pipeline`, `audio-cues`, `child-copy`.

**RJC input:** choose the voice. Recorded human voices could replace it later.

## Stage 4 — Charging the wand (first playable)

The question screen, which is the heart of the learning.

- Facts drawn as rows of sparks, with groups of five and big facts split up.
- Answer buttons first, then the number pad, with swapped digits handled kindly.
- The three steps of help, teaching new facts, the wand filling, and choosing an upgrade.
- The step strip at the top, full keyboard and mouse support, and pausing.
- A `playtest-simulation` walk-through of the finished screen.

**Skills:** `question-screen`, `quantity-visuals`, `input-navigation`, `child-copy`,
`motion-design`, `accessibility-review`, `playtest-simulation`, `screen-check`.

**RJC input:** try it and say how it feels.

## Stage 5 — Battle engine

The battle rules, with no graphics, so the "never lose" promise can be tested.

- The field, path, spots, baddies, and waves.
- Wizards' power, reach, and how often they cast; helpers slowing baddies.
- The shield, sulking baddies, and the wizard asking for more charge.
- `level-balance` simulations showing that every simulated child wins in the end, and that
  no child goes back to charging too often.

**Skills:** `castle-defence-design`, `level-balance`, `pygame-testing`.

**RJC input:** the roles of the specialist, helpers, and the child's own wizard, and wave
sizes (`gameplay.md` Queries 1, 2, and 8).

## Stage 6 — Placing wizards and the battle screen

The full loop of charge, place, and battle, for one level.

- The field screen: click to place, reach shown as a glow, the friend's suggestion, and
  "place for me".
- The battle screen: calm animation, silly transformations, pause, battle speed, skip,
  and reduce motion.
- Going back to charging when the wand runs low, and stopping after each wave.

**Skills:** `castle-defence-design`, `input-navigation`, `motion-design`, `audio-cues`,
`accessibility-review`, `playtest-simulation`, `screen-check`.

**RJC input:** how the battles feel, and whether spells should show the facts
(`gameplay.md` Query 10).

## Stage 7 — First try-out with children

A short try-out of the one-level game, to catch problems before building twelve levels and
the final art.

- Plan the sessions: consent from parents, short sessions, and what to watch for.
- RJC runs one to three short sessions.
- Turn what was learned into fixes, and update `gameplay.md`.

**Skills:** `playtest-session`, `playtest-simulation`.

**RJC input:** which children can try it, getting consent, and running the sessions.

## Stage 8 — Starting the game

Everything a child sees before and between levels.

- The title screen and "who is playing?".
- Choosing a friend, designing a wizard, and choosing names.
- The short story and the tutorial level (the 1 times table).
- The castle map, and continuing exactly where the child stopped.

**Skills:** `pygame-scene`, `art-assets`, `child-copy`, `input-navigation`,
`settings-profiles`, `accessibility-review`.

**RJC input:** the list of friends, the wizard designer's options, and the story
(`gameplay.md` Query 5).

## Stage 9 — Twelve levels and rewards

The full game.

- The twelve wizards and baddies, with each wizard teaching their trick.
- New wizards joining, the spell book, wizard stars, and free play.
- Balancing all twelve levels.

**Skills:** `castle-defence-design`, `reward-system`, `level-balance`, `maths-pedagogy`,
`art-assets`.

**RJC input:** the wizards and baddies (`gameplay.md` Query 4).

## Stage 10 — Settings, grown-ups, and school check practice

- The settings screen: font, text size, colour themes, volumes, reduce motion, and battle
  speed.
- The grown-ups area, if wanted.
- School check practice.

**Skills:** `settings-profiles`, `theme-tokens`, `question-screen`, `accessibility-review`,
`screen-check`.

**RJC input:** the grown-ups area and school check practice results (`gameplay.md`
Queries 11 and 12).

## Stage 11 — Art and sound

- Write briefs for the final art and add it to the game in place of the placeholders.
- Add sound effects and music, and record every source and licence in `CREDITS.md`.
- Check every screen in every colour theme with `screen-check`.

**Skills:** `art-assets`, `asset-pipeline`, `audio-cues`, `screen-check`.

**RJC input:** where the art and music come from (an artist, an image tool, or
openly licensed packs).

## Stage 12 — Full playtest with children

- Sessions with the full game, spread over several days.
- Check that children remember facts on a later day without the picture, not only that
  they enjoy the game.
- Collect findings and agree which to fix.

**Skills:** `playtest-session`, `playtest-simulation`, `accessibility-review`.

**RJC input:** the children, consent, and running the sessions.

## Stage 13 — Fixes and finishing

- Fix what the playtest found.
- Make the game easy to start on this computer.
- Do a final accessibility review, and write a short guide for grown-ups.

**Skills:** `accessibility-review`, `pygame-testing`, `child-copy`.

## Stage 14 — Division

- Division questions using the same pictures, plus missing-number questions.
- The baddies return for a second set of levels.

**Skills:** `maths-pedagogy`, `quantity-visuals`, `question-screen`, `progress-mastery`.

**RJC input:** when division comes (`gameplay.md` Query 13).

## Queries

1. **Is the early try-out worth a stage?** Stage 7 tests the core loop with children before
   twelve levels are built. It costs a little time but could save a lot of rework. Keep it?

   RJC:

2. **Is 14 stages the right size?** Each stage is meant to fit on one branch and be
   reviewable in one go. Stages 10 and 11, or 12 and 13, could be merged if you prefer
   fewer, larger stages.

   RJC:

3. **Voice before screens?** Stage 3 builds narration before any screen, so every screen is
   spoken from the start. The alternative is to add voices after the screens, which is
   quicker at first but risks screens that only work for readers. Keep Stage 3 where it
   is?

   RJC:
