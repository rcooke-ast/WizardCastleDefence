# Stage 1 log: Foundations

Branch: `basegame_stage1`. Stage document: `claude_prompts/WCD_basegame_stage1.md`.

## 24 December 2026: Prompt 1

RJC answered the three queries:
- **Saves:** in `~/.WizardCastleDefence/`.
- **`.gitignore`:** with the recommended entries, and `.idea/` kept out of git.
- **Buttons:** the speaker at top left, pause and settings at top right.

The answers are recorded word for word in the stage document. RJC asked for the two
staged `.DS_Store` files to be unstaged. That is a git operation, so it is left for RJC
(`CLAUDE.md`): `git restore --staged .claude/skills/.DS_Store assets/images/.DS_Store`.

### Checks before starting

- pygame-ce 2.5.8, resvg-py 0.6.0, numpy 2.4.3, and pytest 9.0.2 are all in `py313`.
- This Mac's screen is 1728 by 1117 points, or 3456 by 2234 pixels (Retina). A
  `pygame.Window` with `allow_high_dpi=True` gives a surface at the full pixel size.
  `pygame.display.set_mode` does not, so the game uses `pygame.Window`.
- Pictures can only be converted once a window's surface exists. The off-screen display
  for tests and screen pictures makes a tiny hidden window first.

### Task 1: Project layout

Done:
- the `wizardcastle` package, started with `python -m wizardcastle` (with `--help` and
  `--window`);
- `tests/` and `tools/`;
- `requirements.txt`, and `pyproject.toml` (pytest and ruff settings);
- `.gitignore` (Query 2);
- `assets/README.md`.

Files: `wizardcastle/__init__.py`, `wizardcastle/__main__.py`, `wizardcastle/paths.py`,
`requirements.txt`, `pyproject.toml`, `.gitignore`, `assets/README.md`,
`tools/__init__.py`, `tests/__init__.py`, `tests/conftest.py`, `tests/helpers.py`.

Checked: `conda run -n py313 python -m wizardcastle --help` prints the help, and
`conda run -n py313 python -m pytest` runs.

Decision: pictures are found by their folder and file name (such as `scene/castle`).
The folders are the list, so there is no separate manifest file to keep in step. This
differs slightly from the asset-pipeline skill, which suggests a manifest, but serves
the same purpose: code asks for pictures by name, never by path.

### Task 2: The configuration files

Done:
- `wizardcastle/config.py` reads and checks both files;
- `config/tuning.toml`, with the starting values from `gameplay.md` and a plain comment
  for each.

The shield's shrink (Stage 5) and the passcode (Stage 10) are left for their stages.
Misspelt sections and keys are caught, so a typo can never be silently ignored. Every
message names the file, the entry, and what is expected.

Tests: `tests/test_config.py` (26 tests) covers:
- both real files;
- each kind of mistake, such as wrong types, out-of-range values, a misspelling, a
  missing value, values that don't fit together, and a TOML syntax error;
- a missing file.

### Task 3: The window and the main loop

Done: `wizardcastle/display.py` and `wizardcastle/canvas.py`.
- The game opens full screen (`fullscreen_desktop`), or in a 1440 by 900 window with
  `--window`.
- Everything is drawn on a logical 1920 by 1200 canvas, which is scaled to fit and
  centred. On this Mac it is 3456 by 2160 pixels (a scale of 1.8), with a 37-pixel gap
  above and below, filled with the background colour.
- Updates use a fixed time step of 1/60 of a second. After a very long frame the game
  catches up by at most a quarter of a second.

**Sharpness (decision):** the game draws at the screen's full resolution, not at 1920 by
1200 scaled up. Each picture is drawn at its exact pixel size from its SVG drawing, and
text at its exact pixel size. In a side-by-side comparison, scaling up was clearly
softer, especially the text.

**Frame rate** at the full Retina size, measured in a hidden window:
- test screen: about 11 ms a frame (about 90 frames a second);
- pause menu: about 11 ms a frame, after a fix (see Task 4);
- first frame: about 0.8 seconds, while every picture is drawn for the first time.

Tests: `tests/test_display_and_loop.py`:
- the canvas fits and is centred at three sizes, including this Mac's;
- mouse positions become canvas positions;
- three seconds of game time run with the dummy driver;
- the loop keeps real time;
- a long frame doesn't race ahead;
- the game starts from its own start-up.

Not done: the game was not opened full screen on RJC's screen, which would take over
the screen. RJC should start it once (see "Summary").

### Task 4: Screens and pause

Done:
- `wizardcastle/scenes/base.py`, `manager.py`, and `pause.py`, and
  `wizardcastle/app.py`;
- Escape or the pause button opens the pause menu, with "Keep going" (focused when it
  opens) and "Stop here";
- "Stop here" saves and closes the game. The friend's goodbye comes in Stage 3;
- Cmd+Q, or closing the window, also saves first.

Fixes made along the way:
- **The pause menu's buttons were too small for their words.** They now grow to fit
  their labels at every text size.
- **The pause menu ran at only 46 frames a second on the Retina screen,** because it
  covered the whole screen with a see-through layer every frame. Nothing behind the
  menu moves while the game is paused, so the softened screen is now drawn once and
  kept. It runs at about 94 frames a second.

Tests: `tests/test_scenes_and_pause.py` covers:
- switching, stacking, and closing screens;
- only the front screen moving;
- Escape opening and closing the menu;
- the pause button, and the keyboard;
- nothing moving underneath the menu;
- "Stop here", and closing the window, saving the settings;
- the same player coming back;
- the screen behind the menu being drawn only once.

### Task 5: The theme

Done: `wizardcastle/theme.py`.
- One colour theme ("meadow"), from RJC's pictures:
  - navy (#2C3B66) text and outlines;
  - cream (#FBF3E0) backgrounds, never pure white;
  - soft gold buttons;
  - a teal focus ring;
  - the field's own sky and grass colours.
- Fonts: Andika by default, and OpenDyslexic as an option.
- Four text sizes, plus the spacing and the sizes of buttons and the step strip.

Tests: `tests/test_theme_and_text.py`:
- all 14 text and background pairs pass WCAG contrast (4.5 to 1 for text, 3 to 1 for
  focus rings and outlines);
- no pure white;
- no raw colours in code outside the theme and the temporary pictures;
- fonts are loaded only by the text helper;
- both fonts have × and ÷ and every digit.

### Task 6: The text helper

Done: `wizardcastle/text.py`. Text is drawn one letter at a time:
- BDA spacing;
- a line height of 1.5;
- left-aligned;
- wrapped to a width;
- at most 65 characters a line.

Bold is available, and italics deliberately are not.

**Finding (fixed):** the first version added 35% of a letter's width on top of each
font's own spacing, and OpenDyslexic became far too spread out. The British Dyslexia
Association's 35% is the whole gap between letters, and every font already leaves some
gap of its own (Andika about 17%, OpenDyslexic about 58%). The helper now only tops the
gap up to 35%, so Andika gets a little more space and OpenDyslexic keeps its own. The
gap between words is at least 3.5 times the gap between letters.

Tests:
- wrapping in both fonts at every text size;
- the character limit, and new lines;
- the spacing rules for both fonts;
- text taking the same logical size at any screen resolution.

### Task 7: Settings and player profiles

Done: `wizardcastle/settings.py` and `wizardcastle/saves.py`.
- Settings, with kind defaults: font, text size, colour theme, three volumes, reduce
  motion, battle speed, and school check practice (off).
- One readable JSON file for each player in `~/.WizardCastleDefence/profiles/`, with a
  version number. `game.json` remembers the last player.
- Saving is safe: each file is written to a temporary file first, then moved into place.
- A missing, empty, or damaged file falls back to the defaults, and a damaged file is
  kept as a copy. A value that isn't allowed keeps its default.
- The first time the game starts, it makes a player, until "Who is playing?" arrives in
  Stage 8.

Tests: `tests/test_saves.py` covers:
- the hidden save folder;
- the defaults;
- every setting saving and loading;
- the files being readable and versioned;
- no half-written files;
- missing, empty, and damaged files;
- values that aren't allowed;
- the last player being remembered;
- a damaged `game.json`.

### Task 8: Pictures and sounds by name

Done: `wizardcastle/assets.py`, `wizardcastle/placeholders.py`, `wizardcastle/audio.py`,
and `wizardcastle/sounds.py`.
- Pictures are cached by name and size. The SVG drawing is used when there is one,
  drawn by resvg at the exact size; otherwise the PNG is scaled.
- A missing picture gets a temporary one with the right size and no words: a plain
  wizard for the twelve wizards, and a soft card with a sparkle for anything else. It is
  logged once.
- Sound plays on three channels with separate volumes. There are three soft temporary
  sounds made in code: tap, chime, and celebrate. A WAV or OGG in `assets/audio/sfx/`
  replaces a temporary sound. With no sound device, the game is silent and never
  crashes.

Tests: `tests/test_assets_and_audio.py` covers:
- all 114 pictures loading in strict mode;
- SVGs keeping their shape;
- caching;
- every picture named in `config/characters.toml` (the twelve wizards get temporary
  pictures);
- a missing picture being logged once, and raising in strict mode;
- a damaged SVG;
- volumes;
- the temporary sounds being short, soft, and click-free;
- a sound file replacing a temporary sound;
- no sound device.

### Task 9: The picture tool

Done: `tools/svg_to_png.py`, which turns an SVG, or a picture on magenta, into a PNG
with a transparent background.

Tests: `tests/test_svg_to_png.py`:
- `baddie_02.svg` matches RJC's `baddie_02.png`;
- a soft-edged navy circle on magenta comes out with clear corners, a solid middle, and
  no pink fringe;
- the command line works.

### Task 10: The test screen

Done: `wizardcastle/scenes/foundations.py` and `wizardcastle/ui/`. It shows:
- the field with its 120-unit strip of sky, and the castle;
- a line of text in a panel;
- the strip of four steps, with the battle step lit;
- the speaker, pause, and settings buttons, where Query 3 put them.

Buttons work with the mouse (a press counts only if released on the same button) and
with the keyboard (Tab, the arrow keys, Enter, and Space), with a teal focus ring. The
speaker and settings buttons only tap for now (Stages 3 and 10).

Tests: `tests/test_foundations_screen.py`:
- the button places and sizes (96 units is about 86 points on this Mac);
- the field and sky filling the canvas;
- drawing at both sizes;
- the keyboard reaching every button;
- clicks;
- a slip off a button not pressing it;
- the focus ring showing.

### Task 11: Tests and screen pictures

Done: `tools/screen_check.py`. It draws three moments: the test screen, the test screen
with keyboard focus, and the pause menu. Each is drawn in both fonts, at the smallest,
middle, and largest text sizes, plus protanopia, deuteranopia, tritanopia, and grey
copies. There is a contact sheet for each moment, saved in `screen_checks/`, which git
ignores. `--retina` draws at 3456 by 2234, and `--full` draws every text size.

Looked at every picture:
- **Text:** it fits in every font and size. The panel and the pause buttons grow with
  the text, and OpenDyslexic wraps cleanly.
- **Colour:** the focus ring and the lit step stay visible in all three colour-blind
  views and in grey, because they are shapes (a ring and a circle), not just colours.
- **Calm:** each screen has one clear focus, and the pause menu softens everything
  behind it.

**Style (decision):** CLAUDE.md asks for PEP 8. The code is formatted with
`ruff format`, with single quotes, and checked with `ruff check`. Both were already
installed in `py313`, and the settings are in `pyproject.toml`. Code lines are at most
79 characters, and comments and docstrings at most 72. A line on this was added to the
`stage-workflow` skill, so later stages keep it.

### Task 12: Finishing the stage

**Tests:** `conda run -n py313 python -m pytest` gives 112 passed. `ruff check` passes,
and `ruff format --check` reports nothing to change.

**Accessibility review** (the `accessibility-review` skill), of the test screen and the
pause menu. Weaknesses first:

- **Should-fix (Stage 3): nothing is spoken yet.** The speaker button is silent, and the
  words on the pause menu are not read aloud. A child who can't read relies on the
  pictures alone (a boot with sparkles, and a door with a moon). Stage 3 adds the
  narration. When a button gets the keyboard focus, it should also say its name.
- **Should-fix (Stage 3): "Stop here" closes the game at once,** with no goodbye. Nothing
  is lost, because the game has already saved. But to a child who pressed it by
  mistake, the game simply vanishes. Stage 3's goodbye from the friend should give a
  moment to change their mind, with "Keep going" still there.
- **Nice-to-have: the speaker and settings buttons only tap for now** (the test screen
  is for development, not for children). Each will do its job from Stage 3 and Stage 10.
- **Nice-to-have: rounded outlines are not anti-aliased** (pygame's own drawing). At the
  Retina screen's density this is hard to see. It could be improved when the real
  screens are built.
- **Nice-to-have: the first frame takes about 0.8 seconds** while the pictures are
  drawn. The title screen (Stage 8) can prepare its pictures while it shows.
- **Passes:**
  - text: Andika by default, BDA spacing, 1.5 line height, left-aligned, large sizes,
    and short lines;
  - colour: no pure white, every contrast pair passes, and meaning is never carried by
    colour alone;
  - calm: no motion and no timers;
  - buttons: big targets, a slip of the hand forgiven, the keyboard everywhere, and a
    clear focus ring;
  - pause: it works everywhere, and every way out saves.

**Verdict:** the foundations are ready to build on, and for RJC to try. The screens are
not meant for children yet: they need the narration from Stage 3.

**Walk-through** (the `playtest-simulation` skill): the game opens, the child pauses,
keeps going, and then stops.

- **Dana (dyslexia)** sees the castle and a box of words she can't read. The speaker
  button only taps. In the pause menu she has to rely on the two pictures. *Stage 3
  narration fixes this.*
- **Milo (dyscalculia):** there are no numbers anywhere, and nothing to worry about.
- **Alex (ADHD)**, on the test screen, has nothing to do, which is expected for a test
  screen (the real title screen has one big Play button). The settings button does
  nothing yet. The pause menu is calm, with two big choices and the one to keep going
  already lit. "Stop here" ends at once, which may surprise him (see the goodbye
  above).
- **Mistakes and coming back:** pausing by accident is undone with one press (Escape or
  "Keep going"). Sliding off a button doesn't press it. Nothing moves while the menu is
  open, and closing the window by any route saves.

The most valuable change is Stage 3's narration, including the friend's goodbye with a
chance to keep going.

## 24 December 2026: Prompt 2

RJC: "I have tried the game (it works well!). I've unstaged the two .DS_Store files,
and restaged/committed everything else that is needed. If Stage 1 is now complete,
please finalise the log, close the stage, and write the stage 2 document."

Final checks, on the committed code (`8ae1f88`, "completed stage 1"):
- `conda run -n py313 python -m pytest`: 112 passed;
- `ruff check`: all checks passed;
- `ruff format --check`: nothing to change.

The two things left open after Prompt 1 are done: RJC unstaged the `.DS_Store` files,
and tried the game full screen. Nothing else is open.

**Stage 1 is complete.** It was marked complete in its stage document and in
`PLAN.md`. Two points carry forward to Stage 3, from the review above:
- narration for the speaker button and the button names;
- the friend's goodbye after "Stop here", with a chance to keep going.

The Stage 2 document is `claude_prompts/WCD_basegame_stage2.md`.
