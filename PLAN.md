# Wizard Castle Defence — Development plan

The stages below are done in order, and each builds on the ones before. RJC creates a git
branch at the start of each stage. Each stage will get its own document, based on
`claude_prompts/WCD_basegame_stageX.md`, in the next task (Task 5).

- **Gameplay** is described in [`gameplay.md`](gameplay.md), the single source of truth.
  This plan does not repeat it.
- **Background and principles** are in the Context section of
  [`claude_prompts/setup.md`](claude_prompts/setup.md).
- **Work put off until later** is listed in [`deferred_work.md`](deferred_work.md), each
  item with the stage to look at it again (RJC, Stage 4, Prompt 5).
- **Technical starting point:** the game runs on this computer only (a Mac), using Python
  3.13 and pygame-ce 2.5.8, which are already installed in the `py313` environment.
  Spoken narration can be made offline with the Mac's built-in UK English voices.
- **Files RJC edits:** `config/tuning.toml` holds every number that sets the game's pace
  (the "Numbers to tune" list in `gameplay.md`), and `config/characters.toml` holds the
  wizards', baddies', and animal friends' names and pictures. Both can be changed without
  touching the code.
- **Picture briefs:** `assets/art_prompts/` has a plain-text brief for every picture the
  game needs, for RJC to give to an image tool such as Claude online, with a `README.txt`
  on the order. It is kept on this Mac only, not in git, because it is for making the
  pictures and not part of the game (RJC, Stage 4, Prompt 8). The briefs for the wizard
  parts, the friends, the scenery, the effects, and the buttons were written in Prompt 4,
  and Prompt 5 added the half-moon glasses, six more friends, and the mirror button. By
  Prompt 6, RJC had made every picture in the briefs, including a second try at Mo's spell
  symbol.

**Before Stage 1:** the eight new skills listed in the Skills section of
`claude_prompts/setup.md` were created in Prompt 9, because every stage document names
the skills it uses. The stage documents are `claude_prompts/WCD_basegame_stageN.md`.

**Stage documents (Task 5) are written one at a time** (RJC, Prompt 8). At the start of
each stage, RJC creates the stage's branch. Claude then writes that stage's document from
`claude_prompts/WCD_basegame_stageX.md` and the latest `PLAN.md` and `gameplay.md`, and
RJC answers its queries before development starts. A stage that is changed or reverted
then never leaves later stage documents out of date.

**Every stage ends with:** all tests passing, an `accessibility-review` of anything a child
will see or hear, a stage log in `claude_prompts/logs/`, and a review by RJC.

**RJC input** marks decisions to be made in, or before, that stage.

## Stage 1 — Foundations

**Done** (24 December 2026): see `claude_prompts/WCD_basegame_stage1.md` and its log.

An empty but solid game that every later stage builds on.

- Set up the project layout, the main game loop, and switching between screens, with
  pause available everywhere. The pause menu has "keep going" and "stop here", which saves
  and closes the game.
- Full screen, drawn for this Mac's 16:10 screen and scaled to fit (RJC, Prompt 8). Check
  that pictures look sharp on the Retina screen. The SVG drawings can be drawn at the
  screen's full resolution if needed.
- Build the shared theme (fonts, colours, spacing) and one shared text helper that
  handles letter spacing, line spacing, and wrapping.
- Save and load settings and player profiles safely.
- Load images and sounds by name, with safe fallbacks if a file is missing. Give speech,
  effects, and music separate volumes.
- Read `config/tuning.toml` and `config/characters.toml`, with a clear message if a value
  is missing or wrong. Create the tuning file with the starting values from `gameplay.md`.
- Draw a simple temporary picture for any picture that is missing, such as the twelve
  wizards until RJC chooses their parts (Stage 8), and make soft temporary sounds in code
  until the final sounds arrive (Stage 11), so every later stage has something to show
  and play.
- The picture folders are set up: `baddies`, `friends`, `wizard_parts`, `scene`,
  `effects`, and `icons` in `assets/images/`. The twelve wizards are built from the parts,
  so they need no folder.
- A small tool that turns a picture made as an SVG drawing, or on a plain magenta
  background, into a PNG with a transparent background. It uses resvg (the `resvg-py`
  package), because pygame-ce's own SVG loader cannot draw the clip-path shading in RJC's
  pictures. Claude tested both in Prompt 4: resvg drew `wizard_01.svg` exactly, in about
  20 milliseconds.
- Set up `pytest` tests that run without a window, and the `screen-check` tool that saves
  each screen as an image.

**Skills:** `stage-workflow`, `pygame-scene`, `theme-tokens`, `settings-profiles`,
`asset-pipeline`, `art-assets`, `audio-cues`, `input-navigation`, `pygame-testing`,
`screen-check`.

**RJC input:** agreement to install `resvg-py` in the `py313` environment (`pytest` is
already there). Unless RJC prefers otherwise, the code package is called `wizardcastle`,
and the starting colours are taken from RJC's pictures (the navy outline, cream, sky, and
grass).

## Stage 2 — Learning engine

**Done** (24 December 2026): see `claude_prompts/WCD_basegame_stage2.md` and its log.

All the maths logic, with no graphics, so it can be fully tested.

- Facts and turn-around facts (78 in total), the heatmap, and saving progress.
- Choosing questions for shield rounds (4 spells: new facts and shaky facts) and wand
  rounds (the same 4 facts again, plus the new facts from the round before), with spaced
  review and look-alike facts kept apart. No new facts while 5 or more are still being
  learned (RJC, Stage 2, Query 4).
- Choosing the earlier table for a mixed battle from the heatmap.
- The rule for ending a level (10 of the table's 12 facts known, and no more than 5 still
  being learned, RJC, Stage 2, Query 5), the rule for opening division, and the level
  order read from the tuning file.
- Recording when Help was used, and the rule that every completed question charges the
  wand equally.
- Tests that use simulated children of different abilities.

**Skills:** `stage-workflow`, `maths-pedagogy`, `progress-mastery`, `pygame-testing`,
`level-balance` (the simulated children).

**RJC input:** the five queries in `claude_prompts/WCD_basegame_stage2.md`, all
answered.

## Stage 3 — Voice and words

**Done** (24 December 2026): see `claude_prompts/WCD_basegame_stage3.md` and its log.

Make every word speakable before the screens are built, so no screen is ever made without
narration.

- One script file, `config/script.toml`, holding every spoken line, kept in step with the
  on-screen text. RJC can change any line at any time.
- Nothing recorded by hand (RJC, Stage 3, Query 1): the Mac's voice makes each line the
  first time it is needed, and the clip is kept. So a changed line, a renamed character,
  or a name a child types is spoken straight away.
- One voice for every friend (RJC, Prompt 8): Joelle (Enhanced) to start, and each player
  can choose another. A friend's own sound plays only when it introduces itself: "Meow...
  I'm a cat!" (RJC, Stage 3, Prompt 2).
- Voice clips are never committed to git while the game is being made (RJC, Stage 3,
  Prompt 2). They are made on this Mac from the script, and can be remade at any time.
- A speaker button on every screen, always in the same place, that repeats the spoken
  words whenever the child presses it, mouse first, and captions that a player can turn
  off (RJC, Stage 3, Query 2).
- Check all wording with `child-copy`.

**Skills:** `narration-pipeline`, `audio-cues`, `child-copy`.

**RJC input:** the two queries in `claude_prompts/WCD_basegame_stage3.md`, both
answered: the voice (Joelle (Enhanced), with a choice for each player), and captions (on
to start, with a setting). Recorded human voices could replace the voice later.

## Stage 4 — Charging the shield and the wands (first playable)

**Done** (26 December 2026): see `claude_prompts/WCD_basegame_stage4.md` and its log.
Built on 24 December, then changed after RJC's answers and four playtests (Prompts 2 to
7). The last playtest found nothing to change.

The question screens, which are the heart of the learning.

- The shield round: see it, copy it, and remember it, with the shield growing.
- The wand round: the number pad, swapped digits handled kindly, and the wand filling.
- The Help button: the picture, then three choices, then the explanation that counts up
  one row at a time, in step with the friend's voice.
- Facts drawn as rows of sparks with groups of five, and choosing an upgrade.
- The step strip at the top, full keyboard and mouse support, and pausing.
- One screen shape for both rounds: the fact, then the pad, then the castle, left to
  right (RJC, Stage 4, Query 1). A child who waits is helped once, gently, and Help glows
  (RJC, Stage 4, Query 2).
- The first playable loop: the game opens straight into the child's current round, with
  stand-ins for the battle and the celebration until Stages 5 and 9, and comes back to
  the same question after stopping.
- The friend is never cut off: new words wait until the friend has finished (RJC, Stage 4,
  Prompt 2). A child who waits in the shield round hears the step's words once (Query 3),
  and swapped digits twice move Help on (Query 4).
- `python -m tools.playtest` starts the game at any step, with its own save folder, for
  RJC's playtests.
- After a right answer, the friend says the fact with its answer and "Next question.", and
  the shield, even at its smallest, covers the castle, the child's wizard at the gate,
  and the stone spots (RJC, Stage 4, Prompt 3).
- After RJC's playtest (Prompt 4): the child can't answer or choose while the friend
  speaks, and the buttons fade to show it; the friend pauses between messages and counts
  no faster than a number a second; praise and celebrations have several ways of saying
  them, never the same twice in a row; RJC's words for swapped digits and the three
  choices; the turn-around hint with Help's first step; the upgrade suggestion glowing on
  and off; and the celebration in RJC's order. The Help button says "Help" at every step,
  and the friend says "If you need more help, press Help again." (Query 5).
- After RJC's second playtest (Prompt 5): at least five ways of saying every line that
  can vary, for RJC to review, and `deferred_work.md`, the list of work put off until
  later, starting with playing with no sound.
- After RJC's third playtest (Prompt 6): the pause menu's choices wait for the friend, as
  everywhere else, and a spark flies from each right answer to the wand (gold) or the
  shield (blue), which changes only when it arrives.
- A `playtest-simulation` walk-through of the finished screen.

**Skills:** `question-screen`, `quantity-visuals`, `input-navigation`, `child-copy`,
`motion-design`, `accessibility-review`, `playtest-simulation`, `screen-check`.

**RJC input:** Queries 1 to 4 are answered. RJC played it in Prompt 2 ("it worked
well"), and found the friend's words being cut off on the upgrade screen, now fixed. RJC
played the list of 14 things to try in Prompt 4 ("the game feels good to play"), and the
changes asked for are built. RJC tried the changes in Prompt 5 ("much better"),
answered Query 5, and asked for more ways of saying things and a list of deferred work,
now done. RJC tried those in Prompt 6 ("this works well") and asked for the pause menu to
wait and for a spark to fly to the shield and the wand, now built. RJC tried those in
Prompt 7 ("This works perfectly", "This is fantastic!"), with one worry to check with
children: whether the spark draws attention from the fact. RJC will read through the
whole script later, once the game is further on.

## Stage 5 — Battle engine

**Stage document written** (26 December 2026): `claude_prompts/WCD_basegame_stage5.md`,
with four queries for RJC: whether a low shield ends a battle or pauses it, the targets
for how battles feel, watching battles before Stage 6, and whether every baddie follows
the same rules.

The battle rules, with no graphics, so the "never lose" promise can be tested.

- The field, path, spots, baddies, and waves.
- One shield over the castle and every wizard (RJC, Prompt 6). The child's wizard at the
  gate and the level's wizard on a spot inside the shield, sharing one wand charge, with
  their power, reach, and how often they cast.
- The shield shrinking from the front with each bump, so it always covers the castle,
  pausing the battle when it gets close to the wizards, and growing back to push the
  baddies away.
- Wave sizes that change after each battle, and a last battle that is always won.
- Mixed battles: an earlier kind of baddie and its wizard return, each specialist beats
  only their own kind of baddie, and all the wizards share one wand charge.
- `level-balance` simulations showing that every simulated child finishes every level, and
  that the shield wears down at a steady pace.

**Skills:** `castle-defence-design`, `level-balance`, `pygame-testing`.

**RJC input:** how quickly the shield shrinks and the waves grow (values in the tuning
file).

## Stage 6 — Placing wizards and the battle screen

The full loop of charge, place, and battle, for one level.

- The field screen: click a spot inside the shield to place the level's wizard (and the
  returning wizard in a mixed battle), reach shown as a glow, and the friend's help after
  a wait.
- The battle screen: each character's picture moved by code, bubbles popping, baddies
  turning into their turned pictures with a puff, the shield shrinking and growing, pause,
  battle speed, skip, and reduce motion.
- RJC's field, castle, spot, shield, bubble, puff, and spell symbol pictures. The game
  draws the path itself, and draws the big shield from RJC's shield picture (see
  `assets/art_prompts/scene/check_shield_layout.png`).
- The end-of-level celebration: the wizards dance and the castle lights up with gentle
  fireworks, with no bright flashes or loud bangs.
- Going back to charging when the shield is low, and stopping after each battle.
- Drawing the still background once and keeping it, so the battle stays at 60 frames a
  second at full resolution (`deferred_work.md`, item 11).

**Skills:** `castle-defence-design`, `input-navigation`, `motion-design`, `audio-cues`,
`accessibility-review`, `playtest-simulation`, `screen-check`.

**RJC input:** how the battles feel.

## Stage 7 — First try-out with children

A short try-out of the one-level game, to catch problems before building twelve levels and
the final art.

- Plan the sessions: consent from parents, short sessions, and what to watch for.
- RJC plays the game first, then runs one to three short sessions with children if
  possible, and asks them about the baddies, the wizard names, and whether every player
  being called a wizard feels right, or some would like to be a witch (RJC, Prompt 7).
- Turn what was learned into fixes, and update `gameplay.md`.
- Watch for the things `deferred_work.md` saves for this try-out: whether the pauses
  between questions feel too slow or too fast (RJC will ask), whether children are
  puzzled when a key does nothing while the friend speaks, whether they count the
  wand's sparks as part of the answer, and whether the spark that flies from a right
  answer is easy to follow, still feels like a reward, and leaves the eyes free for the
  fact, above all for children who are easily distracted (RJC, Stage 4, Prompt 7).

**Skills:** `playtest-session`, `playtest-simulation`.

**RJC input:** playing the game, and, if children can take part, getting consent and
running the sessions.

## Stage 8 — Starting the game

Everything a child sees before and between levels.

- The title screen and "who is playing?".
- Choosing a friend (every friend marked "approved" in `config/characters.toml`), each
  one introducing itself as the child points at it ("Meow... I'm a cat!"), designing a
  wizard, and choosing names. A speaker button beside a typed name says it aloud, so the
  child can check how it sounds and change it (RJC, Stage 3, Prompt 2). RJC answered
  `gameplay.md` Query 10: a second spelling used only for speaking, "say it like this",
  hidden until the child wants it. After the name is said, the friend asks whether it
  sounds right, and says how to change it with a microphone button. Once the final
  voice is made with Azure (Stage 11), a name typed later can't be said in that voice
  (RJC, Stage 4, Prompt 2), so this stage also settles what the button says then.
- The short story and the tutorial level (the 1 times table). The first time, the friend
  shows how to type an answer on the number pad and press the tick: in Stage 4, the first
  shield spell only says "Now you try!" (found in the Stage 4 walk-through).
- The wizard designer. It stacks RJC's SVG wizard parts in layers, swaps their key
  colours for the child's choices, stretches the body for height and build, and draws the
  result with resvg (`gameplay.md`, "Wizard pictures, built from parts"). The briefs and
  the layered template, made from `wizard_01`, were written in Prompt 4. RJC made the 28
  parts and the half-moon glasses, and Claude checked in Prompts 5 and 6 that they all
  line up.
- The magic mirror: the same designer, opened from the castle map or the settings at any
  time, so the child can change their wizard's look (RJC, Prompt 5), and also their friend
  and the names (RJC, Prompt 7).
- **A step for RJC: the twelve wizards** (RJC, Prompt 7). Once the designer works, RJC
  makes each of the twelve wizards with it and lists each one's parts and colours in this
  stage's document. They are then added to `config/characters.toml`, so they can be
  adjusted after children's feedback, and the game builds each wizard from them. Until
  then, each has a simple temporary picture.
- The castle map, and continuing exactly where the child stopped.
- The child's own wizard at the castle gate on the round screens. Until this stage it is
  the template wizard, `wizard_parts/wizard_base` (Stage 4, Prompt 3).

**Skills:** `pygame-scene`, `art-assets`, `child-copy`, `input-navigation`,
`settings-profiles`, `accessibility-review`.

**RJC input:** the wizard designer's options; the parts and colours of the twelve
wizards; the story; and the list of names offered for the wizard and the friend, which
Claude drafts (short names with regular spelling, avoiding names that start with b, d, p,
or q).

## Stage 9 — Twelve levels and rewards

The full game.

- The twelve wizards and baddies, read from `config/characters.toml`.
- New wizards joining, the castle map, and the spell book.
- Balancing all twelve levels.

**Skills:** `castle-defence-design`, `reward-system`, `level-balance`, `maths-pedagogy`,
`art-assets`.

**RJC input:** the wizards' names in `config/characters.toml`, and any changes to the
baddies after the try-out in Stage 7.

## Stage 10 — Settings, grown-ups, and school check practice

- The settings screen: font, text size, colour themes, volumes, the friend's voice (each
  one speaking a sample as it is chosen), words on screen, reduce motion, and battle speed
  (RJC, Stage 3).
- The grown-ups area, behind the passcode in the tuning file: spell books, school check
  practice results, managing players, resetting progress, and opening division early. It
  also shows the private heatmap of how strong each fact is now, with the average time of
  its last 10 answers (RJC, Stage 2, Query 2).
- School check practice, as a calm practice battle (RJC, Prompt 7): the child's own wizard
  alone on a stone spot of their choice, and for each question one baddie, from the level
  that teaches that fact, which waits while the candle shows the time. A right answer
  turns it, and otherwise it wanders back to the forest. See `gameplay.md`, "School check
  practice".
- To discuss with RJC: whether the child waits for the friend to finish speaking before
  answering in school check practice, as everywhere else (RJC, Stage 4, Prompt 4), since
  the candle times each question.
- Playing with no sound: the buttons wait while a caption is shown for reading, which RJC
  found awkward, most of all when the question itself isn't captioned (RJC, Stage 4,
  Prompt 5). See `deferred_work.md` for ideas.

**Skills:** `settings-profiles`, `theme-tokens`, `question-screen`, `castle-defence-design`,
`motion-design`, `accessibility-review`, `screen-check`.

**RJC input:** the passcode, and how the practice battle and its results feel once tried.

## Stage 11 — Art and sound

- Add RJC's final pictures in place of any temporary files, with no code changes. RJC
  made every picture in the briefs in Prompt 6, so most are in place from the start.
  Write briefs for anything still missing.
- Add sound effects and music, and record every source and licence in `CREDITS.md`.
- **The final voice** (RJC, Stage 4, Prompt 2): once the wizard names are chosen and
  `config/script.toml` is final, make every spoken line with Microsoft Azure text to
  speech, keep the files in `assets/audio/`, and commit them. RJC notes that 500,000
  characters a month are free; all the game's speech is about 56,000 characters (counted
  in Stage 4), so each voice offered in the settings fits easily. Things to settle then:
  - the voice to use (Azure has British English voices, including a child's, worth
    listening to);
  - one player's name made with the rest (RJC: the child who plays the most), because a
    name typed later can't be said in that voice. Making a name with Azure sends it to
    Microsoft, which is a grown-up's choice;
  - the Azure key stays out of git, like any secret;
  - the game then plays the files, and the Mac's voice is only a fall-back.
- Check every screen in every colour theme with `screen-check`.

**Skills:** `art-assets`, `asset-pipeline`, `audio-cues`, `screen-check`.

**RJC input:** any pictures still missing (made with an image tool from the briefs), and
where the sound effects and music come from.

## Stage 12 — Full playtest with children

- Sessions with the full game, spread over several days.
- Check that children remember facts on a later day without the picture, not only that
  they enjoy the game.
- Ask the children about the baddies and the wizard names again, for RJC's final choice,
  and whether "wizard" suits everyone.
- If possible, check the headscarf, patka, wheelchair, and hearing aid pictures with
  children and families who use them (`gameplay.md`, Prompt 7).
- Collect findings and agree which to fix.

**Skills:** `playtest-session`, `playtest-simulation`, `accessibility-review`.

**RJC input:** the children, consent, and running the sessions.

## Stage 13 — Fixes and finishing

- Fix what the playtest found.
- Make the game easy to start on this computer.
- Do a final accessibility review, and write a short guide for grown-ups, including how
  to change names and pictures in `config/characters.toml`.

**Skills:** `accessibility-review`, `pygame-testing`, `child-copy`.

## Stage 14 — Division

- Division questions using the same pictures, plus missing-number questions.
- The baddies return for a second set of levels. Division opens once the spell book is
  full and every fact has been remembered on a later day, or sooner if a grown-up opens
  it.

**Skills:** `maths-pedagogy`, `quantity-visuals`, `question-screen`, `progress-mastery`.

**RJC input:** the wording of the division story, and the division levels themselves.

## Queries

All three were answered in Prompt 3, and the stages above now follow the answers. No
queries are open here. Queries for RJC go in `gameplay.md`, under "Queries" near the end,
with a heading for each. None are open after Prompt 8.

1. **Is the early try-out worth a stage?** Stage 7 tests the core loop with children before
   twelve levels are built. It costs a little time but could save a lot of rework. Keep it?

   RJC: Yes, this will be a good chance for me to play the game and see what it's like. I may also be able to get children to play the game and offer some feedback.

2. **Is 14 stages the right size?** Each stage is meant to fit on one branch and be
   reviewable in one go. Stages 10 and 11, or 12 and 13, could be merged if you prefer
   fewer, larger stages.

   RJC: I think 14 stages is a good size. It allows for a good balance between detail and manageability.

3. **Voice before screens?** Stage 3 builds narration before any screen, so every screen is
   spoken from the start. The alternative is to add voices after the screens, which is
   quicker at first but risks screens that only work for readers. Keep Stage 3 where it
   is?

   RJC: Yes, I think it's important to have the voice before the screens. This will ensure that every screen is accessible to children who may have difficulty reading. Every screen should have a speaker button that repeats the spoken words on demand by the child.
