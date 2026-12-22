---
name: progress-mastery
description: Design and implement Wizard Castle Defence's per-child mastery model and its persistence — track which multiplication facts a child has learned, drive spaced/cumulative review and adaptive difficulty from that data, and safely save/load progress. Use when building or reviewing how the game records learning, chooses what to practise next, or persists player progress.
---

# progress-mastery

This skill turns the `maths-pedagogy` principles into a concrete, testable data
model. Each child's progress is the engine that decides what to show next and how
hard it should be. Keep this logic **separate from rendering** so it can be tested
headlessly (see `pygame-testing`).

## The mastery model

Track mastery **per fact** (e.g. each `a × b`), not just per table. For each fact,
record enough to schedule review and adapt difficulty, for example:
- a mastery/strength estimate (how well it is known),
- recent outcomes (correct / not-quite), and how many times seen,
- when it was last practised and when it is next due.

Prefer a small, well-named data structure over a clever one. Commutativity means
`a × b` and `b × a` should usually share or inform one another's mastery.

## Driving practice from the data

- **Selection:** choose the next fact from those that are *due* or *weak*, blended
  with a little easy, already-known material so the child keeps succeeding.
- **Adaptive difficulty:** keep the child in the zone of proximal development —
  mostly succeeding, gently stretched. On repeated struggle, ease back and
  re-anchor with a visual/quantity representation.
- **Spaced, cumulative review:** increase the interval before a fact returns as its
  strength grows; bring it back sooner after a not-quite. Revisit old facts, don't
  drill one table in isolation.
- **Speed only helps choose questions:** response time may be recorded privately to
  help pick which facts to practise. It never locks or unlocks a level, never lowers
  a fact's mastery on its own, and is never shown to the child. Treat long pauses as
  missing data, not slow answers: the child may have been listening, finding a key,
  or looking away.

## Persistence

- Save/load per-child profiles (see `settings-profiles`) to a simple, human-
  readable format (e.g. JSON) in an appropriate user data location.
- **Never lose progress:** write safely (e.g. write-to-temp then replace), handle
  a missing or corrupt file gracefully by starting fresh without crashing, and
  version the schema so it can evolve.
- Saving is silent and automatic; a child should never see or manage files.

## Reviewing

Check that mastery is tracked per fact, selection favours due/weak facts while
keeping success high, review is genuinely spaced/cumulative, speed never holds a child back,
and persistence cannot lose or corrupt a child's progress. Follow PEP 8.
