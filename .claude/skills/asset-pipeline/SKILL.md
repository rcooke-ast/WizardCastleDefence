---
name: asset-pipeline
description: Organise, load, and manage art and sound assets for Wizard Castle Defence (wizard and baddie sprites, backgrounds, sound effects, voice-over) consistently — clear layout and manifest, correct sizing/scaling, cached loading, graceful fallbacks, and licence/attribution tracking for child-appropriate assets. Use when adding, loading, or reorganising any image or audio asset.
---

# asset-pipeline

Assets are the game's warmth and its wizard-themed identity, but they must be
managed consistently so the game stays maintainable, robust, and legally clean —
and so children never see a crash or a broken image.

## Layout and manifest

- Keep assets under a clear, predictable directory structure, grouped by type. Images
  go in `assets/images/wizards`, `baddies`, `friends`, `wizard_parts`, `scene`,
  `effects`, and `icons` (see `assets/art_prompts/README.txt`); audio in folders such as
  `audio/sfx` and `audio/voice`. Match whatever layout already exists.
- SVG drawings are turned into PNGs with resvg (`resvg-py`), not pygame-ce's own SVG
  loader, which cannot draw the clip-path shading in RJC's pictures.
- Maintain a simple **manifest** (a data file mapping logical names to paths) so
  code refers to assets by name, not by scattered path strings.
- Store copy/narration text as data separate from binaries (see `child-copy`,
  `audio-cues`).

## Loading

- Load through a small central loader that **caches** by name so each asset loads
  once; scenes request assets by logical name.
- Scale/convert images appropriately for display (e.g. `convert()` /
  `convert_alpha()` after the display is initialised) and keep source art at a
  resolution that stays crisp at the sizes used.
- Load audio through the shared audio system (`audio-cues`).

## Robustness (never crash for a child)

- If an asset is **missing or fails to load**, log it and substitute a safe
  placeholder (e.g. a plain coloured surface or silence) so the game keeps running.
- Fail loudly in tests/development but gracefully in the child's session.
- Keep loading off the critical thinking path so it never makes a child wait mid-
  question; preload where sensible.

## Licensing and suitability

- Only use assets that are **licensed for this use**; record the source, licence,
  and required attribution for every third-party asset in a tracked file (e.g.
  `CREDITS`/`ATTRIBUTION`).
- Ensure all art and audio are **child-appropriate**, calm, and inclusive, and fit
  the warm wizard theme.

## Reviewing

Check that new assets are in the right place and manifest, loaded via the cached
loader by name, have safe fallbacks, are correctly sized/converted, and have their
licence/attribution recorded. Follow PEP 8.
