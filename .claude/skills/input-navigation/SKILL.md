---
name: input-navigation
description: Design forgiving, accessible input and navigation for Wizard Castle Defence — large targets, generous hit areas, clear focus states, undo/retry, full keyboard support alongside mouse/touch, and no reliance on fine motor timing. Use when adding or reviewing buttons, menus, controls, focus handling, or how a child moves between and within screens.
---

# input-navigation

Children with dyscalculia, dyslexia, or inattentive ADHD (and younger children
generally) benefit from input that is **large, forgiving, and predictable**. A
child should rarely feel stuck, and should never be penalised for a slow, imprecise,
or mistaken action.

## Targets and layout

- **Large targets with generous hit areas** — comfortably bigger than the visible
  art; err on the side of too big. Use theme spacing/sizes (`theme-tokens`).
- Ample spacing between interactive elements so a near-miss doesn't hit the wrong
  thing.
- Few choices per screen, laid out simply with one clear focal point.

## Forgiving interaction

- **No reliance on fine motor timing:** no double-taps, drag-only actions,
  press-and-hold timing, or fast repeated presses. A single clear tap/click is the
  default.
- **Undo / back always works** and is always visible; the child can retry freely.
- Ignore or gently absorb accidental extra taps rather than doing something
  surprising.
- **Listen first** (RJC, Stage 4, Prompt 4): while the friend is speaking, buttons that
  answer or choose are faded and do nothing, and they brighten when the friend has
  finished, so the fade itself says "listen, then it's your turn". Give a screen's
  `ButtonGroup` `waits_for=self.friend_speaking`. The speaker, pause, and settings
  buttons (`Scene.speaker_button()`, `pause_button()`, `settings_button()`) never wait,
  so the game can always be paused. The pause menu's "Keep going" and "Stop here", and
  Escape there, wait like everything else (RJC, Stage 4, Prompt 6).
- **No time pressure:** inputs are never expired by a timer.
  The only exception is the optional school check practice mode (see
  `claude_prompts/setup.md`).

## Multiple input methods

- Support **mouse/touch and full keyboard navigation** together; don't assume one.
- Provide clear, high-visibility **focus states** so the keyboard/switch user
  always knows where they are (never rely on colour alone; see `theme-tokens`).
- Keep a logical focus/tab order that matches the visual layout.

## Feedback

- Every input gives immediate, gentle, multi-sensory confirmation (visual + audio;
  see `audio-cues`, `motion-design`), so the child knows the action registered.
- Confirm destructive or hard-to-reverse actions simply, or make them easily
  reversible instead.

## Reviewing

Check for large well-spaced targets, no fine-motor/timing requirements, working
undo/back, full keyboard support with visible focus, and clear feedback on every
input. Keep input handling separable from rendering for testing
(`pygame-testing`). Follow PEP 8.
