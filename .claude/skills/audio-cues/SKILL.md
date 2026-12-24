---
name: audio-cues
description: Add consistent, non-startling multi-sensory audio feedback and narration to Wizard Castle Defence — instructions, questions, numbers, correct/incorrect/encouragement cues — with volume and on/off controls, so learning is reinforced without relying on reading. Use when adding or reviewing any sound, voice-over, or audio feedback.
---

# audio-cues

Audio lets children who struggle to read still play fully, and reinforces learning
through more than one sense. In Wizard Castle Defence sound must be **helpful, gentle, and
consistent** — never startling, nagging, or a source of distraction.

## What to voice (narration)

- Instructions, questions, and the numbers involved — so a child can play without
  reading. Pair narration with the matching on-screen text and visual quantity.
- Feedback messages (see `child-copy`), spoken in a warm, calm voice.
- **Every screen has a speaker button**, always in the same place, that repeats the
  spoken words whenever the child presses it: the question, the instruction, or the
  friend's last words (RJC's decision; see `gameplay.md`).
- Keep narration scripts in content/data, separated from game logic, so they are
  easy to review and adjust.

## Feedback cues

- Distinct, gentle cues for **correct**, **not-quite**, and **encouragement**.
- The "not-quite" cue must be **soft and neutral** — never a harsh buzzer or
  anything that sounds like punishment. Mistakes are safe.
- Reward and progress cues should feel celebratory but calm, not overstimulating.
- Pair every audio cue with a matching visual cue (multi-sensory; never audio-only
  or colour-only).

## Consistency and calm

- Use the **same sound for the same meaning** everywhere.
- Keep cues short and low-startle; avoid sudden loud onsets or busy layered sound
  while the child is thinking.
- Avoid continuous or repetitive background audio that competes for attention;
  if background music exists, it must be subtle and easily turned off.

## Controls (required)

- Master volume and separate on/off for **music**, **sound effects**, and
  **narration**, read from shared settings (see `settings-profiles`) — never
  hard-coded.
- The game must be fully playable with all sound off (text/visual fallbacks
  present).
- Respect the child's saved audio preferences on every launch.

## Implementation notes

- Load and cache sounds through the shared asset pipeline (`asset-pipeline`);
  provide a graceful fallback if an asset is missing (log, don't crash).
- Keep audio triggering out of the render path where possible so logic stays
  testable (`pygame-testing`).
- Follow PEP 8 and the surrounding code style.
