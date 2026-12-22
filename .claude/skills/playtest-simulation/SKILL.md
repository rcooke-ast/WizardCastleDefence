---
name: playtest-simulation
description: Perform a structured, heuristic walkthrough of a Wizard Castle Defence feature or flow from the perspective of a child with dyslexia, dyscalculia, or inattentive ADHD, surfacing friction, confusion, distraction, or anxiety points early. Use to proactively pressure-test a new screen, activity, or flow before it reaches real children — a complement to accessibility-review.
---

# playtest-simulation

Real testing with children is limited, so this skill role-plays a play session to
catch problems early. Where `accessibility-review` checks a change against a
checklist, this **walks the flow step by step as a child would experience it** and
reports where a real child might struggle, disengage, or feel anxious.

## How to run

1. Pick the flow (e.g. "first launch → pick profile → one practice round →
   reward"). If possible, actually drive the game or read the scene code to follow
   the real steps; don't imagine an idealised version.
2. Walk it **one step at a time**, narrating what the child sees, hears, must
   understand, and must do at each step.
3. Simulate from **three personas**, one pass each:
   - **Dyslexia (Dana):** struggles to read; relies on icons, imagery, narration.
     Flag anything that requires reading, dense text, poor typography, or missing
     audio.
   - **Dyscalculia (Milo):** shaky number sense. Flag abstract numbers without a
     consistent visual quantity, too many numbers at once, or a difficulty spike.
   - **Inattentive ADHD (Alex):** attention drifts. Flag clutter, competing motion,
     multi-step instructions, long waits, unclear "what do I do now?", and any
     hard-to-resume moment.
4. Also test the **mistake path** and the **distraction/return path** (child looks
   away, comes back): can they recover easily, with no punishment or lost progress?

## What to report

For each step, note friction points as: **persona → what happens → why it's hard →
concrete fix**. Rate each as blocker / should-fix / nice-to-have. Then give a short
overall read: where in this flow is a child most likely to disengage or feel bad,
and the single highest-value change.

Watch especially for: any time pressure, punished mistakes, reading dependence,
abstract numbers, clutter/competing motion, unclear next action, small/finicky
targets, and no way to pause/resume.

## Relationship to other skills

Turn confirmed issues into fixes via the relevant skill (`child-copy`,
`theme-tokens`, `maths-pedagogy`, `audio-cues`, `motion-design`,
`input-navigation`), then re-run `accessibility-review` before considering it done.
Be honest — if a flow is genuinely solid for all three personas, say so.
