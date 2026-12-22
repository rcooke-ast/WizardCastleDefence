---
name: settings-profiles
description: Build and maintain Wizard Castle Defence's accessibility settings and per-child profile system — font, text size, colour theme, audio/narration, difficulty pacing, reduce motion — as first-class, persistent, easily discoverable options. Use when adding a new configurable option, building the settings UI, or managing per-child profiles and their storage.
---

# settings-profiles

Configurability is core to Wizard Castle Defence: children have different needs, and each
should be able to tailor the experience. Settings and per-child profiles must be
**first-class, persistent, and easy to find** — never buried, never hard-coded at
call sites.

## Options to support (at minimum)

- **Font** choice and **text size** (dyslexia-friendly options; see `theme-tokens`).
- **Colour theme** (all themes must pass contrast/non-dazzle checks).
- **Audio**: master volume plus separate on/off for music, sound effects, and
  narration (see `audio-cues`).
- **Difficulty / pacing** (feeds `maths-pedagogy` and `progress-mastery`).
- **Reduce motion** (see `motion-design`).
- **School check practice**: an optional timed mode, off by default (see
  `claude_prompts/setup.md`).

Every one of these must be the single source of truth that scenes and widgets read
from — grep for hard-coded values and route them through settings instead.

## Per-child profiles

- Support multiple named profiles so siblings/classmates each keep their own
  settings and learning progress (`progress-mastery`).
- Profile selection should be simple and child-friendly: pick by a picture/avatar
  (e.g. a wizard or animal friend) rather than typing, since reading and typing are hard.
- Persist each profile to a simple, human-readable format (e.g. JSON) in an
  appropriate user data directory.

## Persistence & robustness

- Load settings on launch and apply them everywhere before the first screen shows.
- Save changes immediately and silently; write safely (temp then replace).
- Handle missing/corrupt files by falling back to safe, accessible **defaults**
  without crashing — the defaults themselves must be dyslexia/dyscalculia/ADHD
  friendly.
- Version the schema so it can evolve without losing data.

## Settings UI

- Reachable in one or two clear steps; large targets, icons over text, with
  narration (see `input-navigation`, `child-copy`).
- Show the effect of a change immediately (e.g. preview the font/theme).
- No option should be able to put the game into an inaccessible state.

## Reviewing

Check that new options are read from shared settings (not hard-coded), persist
robustly, fall back to accessible defaults, and are discoverable and child-
friendly to change. Follow PEP 8.
