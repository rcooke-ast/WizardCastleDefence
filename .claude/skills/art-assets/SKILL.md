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

- **Format:** PNG with transparency (RGBA). One subject per file, trimmed, centred.
- **Style:** simple, cartoonish, warm, and calm — friendly to young children;
  no busy detail, no harsh contrast, nothing that competes for attention.
- **Colour:** harmonise with the theme palette (see `theme-tokens`); avoid
  pure white; never rely on colour alone to convey meaning; steer clear of
  red/green as a sole distinction.
- **No text baked into art** (labels are rendered from the theme font so they stay
  legible, translatable, and dyslexia-friendly).
- **Resolution:** author larger than displayed and let the asset pipeline scale
  down (it caches per size). Suggested source sizes: wizards and baddies ~512×512;
  icons ~256×256; backgrounds 1280×720.
- **Consistency:** a shared eye level, line weight, and lighting across a set so
  wizards, baddies, and animal friends read as one family. Baddies are silly, not
  scary, and differ from wizards by shape, not only colour.

## Naming & manifest

- Store under `assets/images/{sprites,backgrounds,icons}/` (see `asset-pipeline`).
- Register each file under a stable **logical name** in `assets/manifest.json`
  (e.g. `"friend.owl": "images/sprites/friend_owl.png"`), and load it via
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
