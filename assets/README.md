# Assets

The pictures, sounds, and fonts for Wizard Castle Defence. RJC makes the
pictures from the briefs in `art_prompts/` (see `art_prompts/README.txt`).

## Folders

| Folder | What is in it |
|---|---|
| `images/baddies/` | The twelve baddies, and what each one turns into |
| `images/friends/` | The ten animal friends |
| `images/wizard_parts/` | The parts every wizard is built from, like a paper doll |
| `images/scene/` | The castle, the field, the map, and other scenery |
| `images/effects/` | Sparks (gold, and a blue one for the shield), bubbles, the puff, the shield, and the spell symbols |
| `images/icons/` | The pictures on the buttons |
| `fonts/` | Andika (the default) and OpenDyslexic, with their licences |
| `audio/sfx/` | Sound effects (from Stage 11) |
| `audio/voice/` | Voice clips the game makes itself (Stage 3), not kept in git |
| `art_prompts/` | The picture briefs, and Claude's check pictures, on this Mac only: RJC keeps them out of git (Stage 4, Prompt 8) |

The twelve wizards have no folder: the game builds them from the wizard
parts (Stage 8). Until then, each has a simple temporary picture.

## How the game finds a picture

Each picture has a name: its folder and its file name without the ending.
For example, `images/scene/castle.svg` is called `scene/castle`. The game
asks for pictures only by name, so a file can be replaced without changing
any code.

If a picture has both an SVG drawing and a PNG, the game uses the drawing,
because it stays sharp at any size on the Retina screen. A picture with
only a PNG is scaled from the PNG.

## Adding or replacing a picture

1. Make it from its brief in `art_prompts/`, which gives the file name and
   the folder.
2. Save the SVG drawing (and the PNG too, if there is one) in that folder,
   with exactly the file name the brief gives.
3. The background must be transparent. A picture made on a plain magenta
   background can be cleaned up with the picture tool:
   `conda run -n py313 python -m tools.svg_to_png picture.png`
4. Look at it in the game's screens with the screen-check tool:
   `conda run -n py313 python -m tools.screen_check`
5. Record where it came from in `CREDITS.md`.

A missing picture never stops the game: it shows a simple temporary picture
instead, and notes it in the log (`~/.WizardCastleDefence/logs/game.log`).

## Sounds

Until the final sounds arrive (Stage 11), the game makes soft temporary
sounds in code. To replace one, put a WAV or OGG file with the sound's name
in `audio/sfx/` (for example `audio/sfx/tap.wav`). The names in use now are
`tap`, `chime`, and `celebrate`. Every sound must be short, soft, and never
startling, and its source and licence go in `CREDITS.md`.
