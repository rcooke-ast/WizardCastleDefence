---
name: accessibility-review
description: Review a player-facing change (UI, on-screen text, audio, game flow, or logic) against Wizard Castle Defence's accessibility principles for children with dyslexia, dyscalculia, and inattentive ADHD. Use before merging any change a child will see or hear, or whenever the user asks whether something is accessible, dyslexia/dyscalculia/ADHD-friendly, or too distracting.
---

# Accessibility Review

Wizard Castle Defence is built first and foremost for children (roughly ages 6–12) with
**dyscalculia**, **dyslexia**, and/or **inattentive ADHD**, who often have more
than one of these together. Accessibility is the foundation of the project, not a
later feature. Review every player-facing change against the checklist below and
report what passes, what fails, and a concrete fix for each failure.

Review weaknesses first. Be specific and cite the exact file, line, or asset.

## Checklist

### Dyslexia (reading and text)
- Text is minimal; icons, imagery, and audio are used in preference to words.
- Any text uses a clean **sans-serif** font from the shared theme (never a
  hard-coded font), with generous letter/word spacing, ~1.5× line height, a large
  base size, and **left-aligned** (never justified).
- Language is short, plain, and common-word (see `child-copy`).
- Nothing important depends on the child reading fluently; spoken narration is
  available for instructions, numbers, and questions.

### Dyscalculia (numbers and quantity)
- Numbers are paired with a **consistent** visual quantity (groups/arrays of
  sparks, stars, etc.), and multiplication is shown as groups or rows ×
  columns — not just a symbol.
- Difficulty is adaptive and starts easy; the child succeeds often.
- Only one problem is shown at a time; on-screen options are few.
- No requirement to hold several numbers in working memory at once.

### Inattentive ADHD (attention)
- The screen has a single clear focus; backgrounds are calm and uncluttered.
- No competing or purely decorative motion while the child is thinking (respect
  the reduce-motion setting).
- The task is broken into small steps with one instruction at a time.
- Feedback is immediate, positive, and rewards effort; mistakes are never
  punished.
- The activity can be paused and resumed easily.

### Cross-cutting (always)
- **No time pressure**: no timers, countdowns, or speed-based scoring anywhere.
  The only exception is the optional school check practice mode (see
  `claude_prompts/setup.md`), which must stay off by default and never affect
  the wand, rewards, or saved progress.
- Large targets, obvious affordances, easy navigation, undo/retry — a child
  should rarely feel stuck.
- Colour is never the only carrier of meaning; contrast is adequate but not
  dazzling (no pure-white backgrounds; avoid red/green pairing).
- Feedback is multi-sensory (visual + audio) where practical.
- Relevant options are configurable (sound, font, colour theme, text size,
  difficulty, reduce motion) and read from the shared settings, not hard-coded.

## Output format

For each finding, give: **severity** (blocker / should-fix / nice-to-have), the
**principle** it violates, the **location**, and a **concrete fix**. End with a
one-line verdict: is this change ready for a child to use?

If you genuinely find nothing to improve, say so plainly rather than inventing
issues.
