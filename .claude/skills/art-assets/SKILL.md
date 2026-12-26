---
name: art-assets
description: Specify, source, and integrate wizard, baddie, animal-friend, and scene artwork for Wizard Castle Defence — the sprite specification, naming/manifest conventions, the placeholder→final swap process, and licence tracking. Use when adding or replacing art, briefing an external image tool, or defining what a sprite must look like. This skill documents and integrates art; it does not generate raster images.
---

# art-assets

Claude Code cannot render raster artwork (PNGs) in this environment — it writes
code and text. This skill therefore covers **specifying, integrating, and tracking**
art, and **briefing a dedicated image tool/artist**, not generating images here.
Until final art exists, the game uses **procedural placeholders** drawn in code.

## Sprite specification

- **Format:** PNG with transparency (RGBA), or an SVG drawing turned into a PNG with
  resvg (`resvg-py`). pygame-ce's own SVG loader cannot draw the clip-path shading these
  pictures use. One subject per file, trimmed, centred.
- **Style:** simple, cartoonish, warm, and calm — friendly to young children;
  no busy detail, no harsh contrast, nothing that competes for attention.
- **Colour:** harmonise with the theme palette (see `theme-tokens`); avoid
  pure white; never rely on colour alone to convey meaning; steer clear of
  red/green as a sole distinction.
- **No text baked into art** (labels are rendered from the theme font so they stay
  legible, translatable, and dyslexia-friendly).
- **Resolution:** author larger than displayed and let the asset pipeline scale
  down (it caches per size). RJC's pictures are SVG drawings, most with a PNG too:
  characters 1024×1024, icons and effects 512×512, and backgrounds 1920×1080 (see the
  briefs in `assets/art_prompts/`, which RJC keeps on this Mac only, out of git).
- **Consistency:** a shared eye level, line weight, and lighting across a set so
  wizards, baddies, and animal friends read as one family. Baddies are silly, not
  scary, and differ from wizards by shape, not only colour.

## Wizards and baddies

- Their names and pictures come from `config/characters.toml`, which RJC edits; never
  hard-code a wizard's or baddie's name or file name. Names and pictures can change
  separately at any time.
- Each character is **one picture**, moved by code (bob, waddle, sway, squash and
  stretch; smaller with reduce motion). There are no animation frames. Each baddie also
  has a `baddie_XX_turned.png` picture of what a spell turns it into.
- See `gameplay.md` for the full rules.

## House style and wizard parts

- **House style** (from RJC's baddie pictures; every brief in `assets/art_prompts/`
  repeats it): a navy outline `#2C3B66`, about 22 px on a 1024 px canvas, with round
  ends and joins; each shape filled with its shade colour, then a copy in its light
  colour, offset up and left, clipped to the shape (light from the top left); no
  gradients; no text. Backgrounds are calmer: paler, with a thinner green-grey outline.
- **Wizards are layered from SVG parts** on one 1024 px canvas.
  `assets/art_prompts/wizard_parts/wizard_template.svg` is `wizard_01.svg` split into named
  groups, with the drawing unchanged. Its comment lists the layer order and the key
  colours. Part files hold only their own groups (for example, `hair_back` and
  `hair_front`).
- **Colours, height, and build are set in code.** Swap the key colours in the SVG text
  before rendering. For height and build, scale the body groups from the feet and move
  the head groups by the change in neck height, without scaling the head. Render on a
  taller canvas so a tall wizard's hat is not cut off.
- When stacking part files into one SVG, namespace every `id` and `url(#...)` by part,
  even though the briefs ask for prefixed ids, so that clip paths never clash.
- Render with resvg (about 20 ms for a whole wizard) and cache the result for each
  design. Never re-render every frame.
- Each wizard's spell symbol (`effects/spell_XX`) goes on their hat (at the hat's
  `emblem_spot` circle), their robe pattern, their castle-map tower flag, and their spell.

## Naming & manifest

- Store under `assets/images/{wizards,baddies,friends,wizard_parts,scene,effects,icons}/`
  (see `assets/art_prompts/README.txt` and `asset-pipeline`).
- Register each file under a stable **logical name** in `assets/manifest.json`
  (e.g. `"friend.owl": "images/friends/friend_owl.png"`), and load it via
  `AssetManager` by that name — never by a scattered path.
- Keep logical names aligned with the customisation option keys where relevant
  (e.g. hair, clothes, and animal-friend keys).

## Placeholder → final swap

1. Add the real file(s) under `assets/images/...`.
2. Add/point the logical name(s) in `assets/manifest.json`.
3. Replace the procedural drawing call with `AssetManager.image()/scaled_image()`.
   The pipeline already falls back safely if a file is missing, so partial art is
   fine during a transition.

## Briefing an external image tool

Give the tool: subject, the style/colour rules above, the transparent-PNG +
source-size requirements, the option variants needed (list the keys), and that no
text should be in the image. Review results against this spec before adding them.

## Licence & attribution

Record every third-party or generated asset's source and licence in `CREDITS.md`.
Ensure all art is child-appropriate and cleared for use.
