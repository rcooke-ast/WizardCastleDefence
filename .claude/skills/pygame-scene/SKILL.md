---
name: pygame-scene
description: Scaffold a new pygame screen/scene for Wizard Castle Defence that is consistent with the game's scene architecture, event loop, and centralised theming, with accessible defaults wired in from the start. Use when adding a new screen, menu, activity, or game state (e.g. a wand-charging round, battle view, settings screen).
---

# pygame-scene

Use this when creating a new screen/state in Wizard Castle Defence. The goal is a scene
that drops into the existing game loop, uses shared theming and settings rather
than hard-coded values, and is accessible by construction.

## Before writing code

1. Read the existing scenes to match the project's actual structure, base class,
   and naming — do not invent a new pattern if one exists. Match the surrounding
   code (PEP 8, per `CLAUDE.md`).
2. Identify the shared modules for theming/tokens, settings/profiles, audio, and
   input, and use them. Never hard-code fonts, colours, spacing, or key mappings.

## Scene responsibilities

A scene should expose (matching whatever the existing base class defines):
- **handle_event(event)** — respond to input; support both mouse/touch and full
  keyboard navigation with visible focus.
- **update(dt)** — advance state using delta time; no logic that depends on frame
  rate. **No countdown timers or speed scoring.**
  The only exception is the optional school check practice mode (see
  `claude_prompts/setup.md`).
- **draw(surface)** — render using theme tokens; one clear focal point; calm,
  uncluttered layout; large targets.
- **enter() / exit()** — set up and tear down cleanly; make the scene easy to
  pause and resume.

## Accessible defaults to wire in

- Pull all fonts, colours, sizes, and spacing from the shared theme (`theme-tokens`).
- Read player options from shared settings (`settings-profiles`): font choice,
  text size, colour theme, audio on/off and volume, difficulty, reduce motion.
- Provide narration hooks for instructions and key content (`audio-cues`); do not
  require reading.
- Keep decorative motion minimal and gate it behind the reduce-motion setting
  (`motion-design`).
- Give feedback that is immediate, positive, and multi-sensory; never punish
  mistakes.
- Large hit areas, clear focus states, and undo/back that always works
  (`input-navigation`).

## After scaffolding

- Register the scene with the game's scene manager / state machine as the existing
  scenes are registered.
- Keep rendering separate from logic so the logic can be tested headlessly
  (`pygame-testing`).
- Run the change through `accessibility-review` before considering it done.
