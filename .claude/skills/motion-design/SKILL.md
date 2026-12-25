---
name: motion-design
description: Add gentle, purposeful animation and screen transitions to Wizard Castle Defence that guide attention rather than compete for it, keep decorative motion minimal, and honour a reduce-motion setting. Use when adding or reviewing any animation, transition, sprite movement, or visual effect.
---

# motion-design

Movement is powerful for children with inattentive ADHD — it can direct attention
or steal it. In Wizard Castle Defence, motion must always **serve the task**: guide the eye,
confirm an action, or gently celebrate. Purely decorative motion is a distraction.

## Principles

- **Purposeful only.** Animate to show cause and effect (a tap landed, an answer
  was accepted, a reward earned) or to guide the eye to what matters next. The
  model is the spark that flies from a right answer to the wand or the shield (RJC,
  Stage 4, Prompt 6): short, eased, during the friend's cheer, and the thing it
  charges changes only when it arrives.
- **No competing motion while the child is thinking.** When a question is on
  screen, keep everything else still. One thing moves at a time.
- **Gentle and calm.** Prefer slow, soft easing and modest movement over fast,
  bouncy, or flashy effects. Never flash or strobe.
- **Short.** Transitions and feedback animations should be brief so they never
  make the child wait or lose focus.
- **Respect reduce-motion.** A "reduce motion" setting (see `settings-profiles`)
  must replace non-essential animation with instant or minimal transitions.
  Essential information must never depend on motion the child has turned off.

## Implementation

- Drive animation with **delta time**, not frame counts, so it is consistent
  across frame rates.
- Read a single reduce-motion flag from shared settings and branch on it; don't
  scatter motion decisions through the code.
- Keep animation state out of core game logic so logic stays testable
  (`pygame-testing`); use theme tokens for any colours/sizes (`theme-tokens`).
- Pair meaningful motion with matching audio/visual cues where helpful
  (`audio-cues`), but never rely on motion alone to convey meaning.

## Reviewing

Check that each animation has a clear purpose, nothing distracts during thinking,
motion is gentle/short/non-flashing, reduce-motion fully works with no loss of
information, and timing uses delta time. Follow PEP 8.
