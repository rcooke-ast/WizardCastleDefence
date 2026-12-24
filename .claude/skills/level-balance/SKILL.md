---
name: level-balance
description: Simulate Wizard Castle Defence levels and battles without a window, using simulated children of every ability, to prove the game's promises and tune config/tuning.toml. The promises are that every child finishes every level, the last battle is always won, the shield wears down at a steady pace, charging doesn't come round too often, and confident children aren't bored. Use whenever battle rules, wave sizes, shield shrinking, wand charge, upgrades, the level-end rule, or any tuning value changes, and whenever someone asks whether a level is too easy, too hard, too long, or fair.
---

# level-balance

"A battle is never lost" is a promise across twelve levels, about fifty battles, and
every kind of child. It cannot be checked by playing a few times by hand. This skill
checks it by running the real game logic many times, fast, with simulated children.

## Simulate the real game, not a copy

Drive the actual learning engine and battle engine code (Stages 2 and 5), with no
drawing and the dummy SDL drivers. Never re-implement the rules inside the simulation:
a copy can pass while the real game fails. If the engine can't run headless or faster
than real time, fix the engine's design (see `castle-defence-design`, "Build it so it
can be tested").

Each simulated level runs the full loop: shield round, wand round, upgrade choice,
placing, and battle, repeated until the level ends by the rule in `gameplay.md`.

## Simulated children

Use fixed random seeds so every run can be repeated. Include at least:

- **Almost never right** (about 10% correct, uses every Help step).
- **Half right**, **mostly right**, and **always right**.
- **Uses Help on every question** and **never uses Help**.
- **Up and down**: good and bad days, and facts forgotten between sessions.
- Upgrade choices that are random, always the same, or always skipped by waiting.
- Spots chosen at random, always the nearest, and always the furthest.

## What to measure, per level and per kind of child

- Levels completed (must be every level, for every child).
- The last battle won (must be every time).
- Battles and rounds per level, against the "Battles (about)" column in `gameplay.md`.
- Shield pauses per battle, and how often a battle ends with the wave beaten instead.
- Battle length at normal speed (the target is about a minute).
- How wave size changes over a level (it should settle, not climb or fall forever).
- Whether a wrong answer ever reduced charge or power (it must never).

## Turn the promises into tests

The hard promises become `pytest` tests that run in the normal test suite: every child
finishes every level within a sensible cap on battles, the last battle is always won,
and charge never depends on correctness. Keep that suite fast (well under a minute) and
offer a longer "soak" run, with many more seeds, on request. Never loosen a promise test
to make it pass: fix the rules or the tuning instead.

Softer targets, such as battle length and pause frequency, are reported rather than
failed, and RJC agrees the targets (Stage 5).

## Reporting

Give a short table for each kind of child, one row per level, with the measures above,
and mark anything outside its target. Then a plain summary: what is fine, what is
off, and the smallest tuning change that would fix it. Change values only in
`config/tuning.toml`, and record each change and its reason in the stage log.

Related skills: `castle-defence-design`, `progress-mastery`, `maths-pedagogy`,
`pygame-testing`. Follow PEP 8.
