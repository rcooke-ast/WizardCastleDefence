---
name: pygame-testing
description: Establish and follow testing patterns for Wizard Castle Defence that keep game logic separable from rendering so mastery, question selection, settings, and state can be verified headlessly with pytest, plus smoke tests that the game launches and scenes transition. Use when adding tests, or when structuring code so it can be tested.
---

# pygame-testing

Confident iteration on Wizard Castle Defence depends on being able to test the important
logic **without a display or a human**. The key is architecture: keep decision-
making logic out of the render/draw path so it can be exercised headlessly with
`pytest` (already permitted in this project's settings).

## Design for testability

- Separate **pure logic** (mastery updates, question/fact selection, difficulty
  adaptation, settings/profile loading and saving, reward calculation, scoring
  rules) from **rendering and event polling**.
- Pure logic functions/classes should take inputs and return outputs (or mutate a
  passed-in state object) — no global surface, no direct blitting.
- Injecting the current time / RNG (rather than calling them globally) makes
  scheduling and selection deterministic and testable.

## What to test

- **Mastery & scheduling** (`progress-mastery`): correct answers strengthen a fact
  and push its next-due later; not-quite answers bring it back sooner; selection
  favours due/weak facts while keeping success likely; **speed never locks a level
  or holds a child back**.
- **Question generation** (`maths-pedagogy`): facts stay within the configured
  range, sequencing/commutativity behave as intended, options are plausible.
- **Settings & profiles** (`settings-profiles`): round-trip save/load; missing or
  corrupt files fall back to accessible defaults without raising.
- **Rewards** (`reward-system`): milestones unlock correctly; nothing is ever
  removed by a wrong answer.
- **Smoke tests:** the game initialises, each scene can be constructed and
  transitioned to, and a scripted sequence of events runs without error.

## Running headless

- Run pygame tests without a window using the dummy video/audio drivers
  (e.g. `SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`) so they work in CI and
  in this environment.
- Use `pytest` fixtures for setup/teardown of pygame and temporary profile
  directories; use `tmp_path` for persistence tests.

## Conventions

- Match the project's existing test layout and naming; follow PEP 8.
- Keep tests fast, deterministic, and independent; avoid relying on real sleeps or
  wall-clock time.
