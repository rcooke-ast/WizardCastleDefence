# Prompt file for Wizard Castle Defence software generation -- STAGE 1

**Stage 1 — Foundations.** An empty but solid game that every later stage builds on. By
the end of this stage, the game opens full screen on this Mac, shows one simple test
screen made from RJC's pictures, and can be paused and closed safely. Underneath, it has:

- the shared theme and text helper;
- settings and player profiles that save safely;
- pictures and sounds loaded by name, with safe fallbacks;
- the tuning and character files, read and checked;
- tests and screen pictures that run without a window.

There is no gameplay yet: that starts with the learning engine in Stage 2. The plan for
this stage is in `PLAN.md`, "Stage 1 — Foundations".

RJC creates the Stage 1 branch before any code is written. This document is not committed
yet, so it comes along to the new branch.

## Tasks

Do the tasks in order. Keep the log in `claude_prompts/logs/WCD_basegame_stage1_log.md`.
For each task, it records the date, what was done, the files changed, and the tests run
with their results (see the `stage-workflow` skill).

1. **Project layout.** Create the `wizardcastle` package, which starts with
   `python -m wizardcastle`, and `tests/` and `tools/` folders. Add `requirements.txt`
   listing what the game uses from the `py313` environment: pygame-ce 2.5.8, resvg-py
   0.6.0, and numpy 2.4.3, plus pytest 9.0.2 for the tests. Add the `.gitignore` agreed
   in Query 2. Add `assets/README.md`, which `CREDITS.md` already points to, explaining
   the asset folders and how to add a picture or a sound.

   *Done when:* `conda run -n py313 python -m wizardcastle --help` works, and
   `conda run -n py313 python -m pytest` runs.

2. **The configuration files.** Read `config/characters.toml` and `config/tuning.toml`
   into simple objects, and check them. A missing or wrong value gives a clear message
   naming the file, the entry, and what is expected. Create `config/tuning.toml` with the
   starting values from `gameplay.md` ("Numbers to tune"), each with a short comment in
   plain words for RJC. Values marked "set in the battle stage" or "RJC chooses" are
   added in the stage that needs them.

   *Done when:* tests cover a good file, each kind of mistake, and a missing file.

3. **The window and the main loop.** Full screen on this Mac (RJC, Prompt 8), with a
   `--window` option for development.
   - Draw everything on one canvas shaped like this Mac's 16:10 screen (1920 by 1200), and
     scale it to fit, filling any small gap with the background colour.
   - Check whether pictures look sharp on the Retina screen. If they look soft, draw at
     the screen's full resolution instead, using the SVG drawings, and record the choice
     and the frame rate in the log.
   - Updates use a fixed time step, so nothing depends on the frame rate.

   *Done when:* the game opens full screen at a steady frame rate, and a test runs the
   loop for a few seconds with the dummy video driver.

4. **Screens and pause.** A small screen manager (`pygame-scene`): each screen has enter,
   exit, handle_event, update, and draw, and screens can be switched or stacked.
   - The pause menu has "keep going" and "stop here". It opens from every screen, with a
     button or the Escape key.
   - "Stop here" saves and closes the game. The friend's goodbye comes in Stage 3.
   - Closing the game any other way, such as with Cmd+Q, also saves first.

   *Done when:* tests switch screens, pause, resume, and stop, with nothing lost.

5. **The theme.** One theme module (`theme-tokens`) holds every colour, font, size, and
   spacing value as named tokens.
   - The default colours come from RJC's pictures: the navy outline (#2C3B66), the soft
     cream (#FBF3E0), and the sky and grass of the field.
   - Leave room for more colour themes (Stage 10).
   - Fonts: Andika by default, and OpenDyslexic as an option. Claude checked in Prompt 9
     that both have the × and ÷ signs and all the digits.

   *Done when:* a test checks the contrast of every text and background pair (at least
   4.5 to 1 for body text, and 3 to 1 for large text and buttons), and no code uses a
   raw colour or size.

6. **The text helper.** One function draws all text:
   - letter spacing of about 35% of the average letter width, and word spacing at least
     3.5 times the letter spacing;
   - line spacing of about 1.5, left-aligned;
   - wrapped to a given width, with lines no longer than about 60 to 70 characters.

   Emphasis uses bold, size, or a box, never italics or capitals.

   *Done when:* tests check wrapping and spacing in both fonts at every text size.

7. **Settings and player profiles** (`settings-profiles`).
   - Settings, with accessible defaults: font, text size, colour theme, separate volumes
     for speech, effects, and music, reduce motion, battle speed, and school check
     practice (off).
   - Several player profiles, each in its own readable file, saved where Query 1 says.
   - Saving is safe: write to a temporary file, then replace the old one. Files carry a
     version number.
   - A missing or damaged file falls back to the defaults without crashing, keeping a copy
     of the damaged file.

   *Done when:* tests save and reload every setting and profile, and cope with missing,
   empty, and damaged files.

8. **Pictures and sounds by name** (`asset-pipeline`, `audio-cues`).
   - One loader caches each picture and sound by name.
   - PNGs load directly. SVG drawings, such as the wizard parts and the shield, are drawn
     by resvg at the size needed.
   - A missing picture gets a simple temporary one drawn in code, of the right size and
     shape, with no words. This covers the twelve wizards until RJC chooses their parts
     in Stage 8.
   - Sounds play on three channels with separate volumes: speech, effects, and music.
   - A few soft temporary sounds are made in code, such as a button tap and a warm chime,
     until the final sounds arrive in Stage 11.
   - A missing file is logged and never crashes the game.

   *Done when:* tests load every picture in `assets/images/`, every picture named in
   `config/characters.toml`, and a missing one, and check the volumes.

9. **The picture tool.** `tools/svg_to_png.py` turns an SVG drawing, or a picture on a
   plain magenta background, into a PNG with a transparent background, using resvg.

   *Done when:* one of RJC's SVGs converts to match its PNG, and a test picture on
   magenta comes out with a clean transparent background.

10. **The test screen.** One simple screen that proves the foundations:
    - the field with its extra strip of sky, and the castle;
    - a line of text in the theme font;
    - the speaker, settings, and pause buttons, in the places agreed in Query 3, where
      they will stay on every screen. The speaker button is silent until Stage 3.

    Every button works with the mouse and the keyboard, with a clear focus ring
    (`input-navigation`).

    *Done when:* it shows full screen, and the pause menu and "stop here" work.

11. **Tests and screen pictures.** `pytest` runs without a window, using the dummy video
    and audio drivers (`pygame-testing`). Build the screen-check tool,
    `tools/screen_check.py` (`screen-check`). It saves the test screen:
    - in both fonts;
    - at the smallest and largest text sizes;
    - in every colour theme;
    - with colour-vision deficiencies simulated;
    - and as a contact sheet.

    Look at every image.

    *Done when:* all tests pass, and the screen pictures have been looked at and any
    problems fixed.

12. **Finish the stage.**
    - Run the whole test suite.
    - Do an `accessibility-review` and a `playtest-simulation` walk-through of the test
      screen and the pause menu.
    - Complete the log.
    - Write a short summary for RJC's review, with the commands that start the game and
      run the tests.

## Skills to use for this stage

- `stage-workflow`: how the stage runs (the order, the log, the queries, and no git
  changes).
- `pygame-scene`: the screen manager and the test screen.
- `theme-tokens`: the shared theme.
- `settings-profiles`: settings and player profiles.
- `asset-pipeline` and `art-assets`: loading pictures by name, and temporary pictures.
- `audio-cues`: the three volume channels and the temporary sounds.
- `input-navigation`: the buttons, focus, the keyboard, and pause.
- `pygame-testing`: tests without a window.
- `screen-check`: the screen pictures.
- `accessibility-review` and `playtest-simulation`: the final checks.

## Context

- `CLAUDE.md`: the project, PEP 8, and the git rules.
- `PLAN.md`: "Stage 1 — Foundations", and the notes above the stages.
- `gameplay.md`, which wins over every other file:
  - "Decided so far": full screen, the fonts, the speaker button, and saving after every
    answer;
  - "The core loop": "stop here";
  - "Settings and grown-ups";
  - "Numbers to tune".
- The Context section of `claude_prompts/setup.md`, especially:
  - "Supporting dyslexia (difficulty with reading and text)", for the typography;
  - "Cross-cutting principles";
  - "Technical implications for development".
- `config/characters.toml`, and the pictures in `assets/images/`.
  `assets/art_prompts/README.txt` lists the pictures and says which ones the game draws
  itself.
- `assets/fonts/` and `CREDITS.md`.
- `assets/art_prompts/scene/check_shield_layout.png`: a mock-up of the battle screen from
  RJC's pictures, showing the canvas, the buttons, and the step strip together.

## Queries

Each query has Claude's recommendation. Please answer on its RJC line. A query keeps its
number until it is settled.

### Query 1: Where progress and settings are saved

Each child's progress and settings are saved as small text files. Recommendation: the
usual place for a Mac program's own data:
`~/Library/Application Support/WizardCastleDefence/`. It is outside the project folder,
so switching or reverting a branch can never touch a child's progress, and it can never
be committed by mistake.
The grown-ups area (Stage 10) can show where it is. The alternative is a `saves/` folder
inside the project, ignored by git. It is easier to find and back up, but it sits next
to the code.

RJC: Let's instead make a folder in `~/.WizardCastleDefence/` for the saves. It is hidden, so children won't see it, and it is easier to find than `~/Library/Application Support/`. It is also outside the project folder, so switching or reverting a branch can never touch a child's progress, and it can never be committed by mistake. It also won't be in an application bundle folder, so this is preferred.

### Query 2: A `.gitignore` file

There is no `.gitignore` yet, and two `.DS_Store` files (folder settings that Finder
makes) are staged for your next commit: `.claude/skills/.DS_Store` and
`assets/images/.DS_Store`. Recommendation: Claude adds a `.gitignore` for files that
should never be committed:
- `.DS_Store`;
- Python's `__pycache__/` and `.pytest_cache/`;
- the screen-check pictures;
- the voice clips the game makes (Stage 3);
- your editor's `.idea/` folder.

You would then unstage the two `.DS_Store` files with
`git restore --staged .claude/skills/.DS_Store assets/images/.DS_Store`. Say if you
would rather keep `.idea/` in git.

RJC: Yes, please add the `.gitignore` file with the recommended entries, and unstage the two `.DS_Store` files. I prefer to keep `.idea/` out of git.

### Query 3: Where the speaker, settings, and pause buttons go

These three buttons stay in the same place on every screen, so a child always knows
where to find them. Recommendation: the speaker button in the top left corner, where
reading starts; pause and settings in the top right; and the strip of four steps in the
top centre, as in `assets/art_prompts/scene/check_shield_layout.png`. The alternative is
all three buttons together in the top right. That leaves the left side free, but puts
the speaker button further from the words it reads.

RJC: I agree with this plan.

## Prompts

1. I have responded to your queries. Please read my responses to your queries and ask further questions if you need clarification. Then, please implement all tasks in order. There is no need to pause development between tasks, unless there is a query. If you have a query please pause the development, ask the query in the Queries section, and I will respond.