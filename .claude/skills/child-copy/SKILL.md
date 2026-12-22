---
name: child-copy
description: Write or review any on-screen text or voice-over narration in Wizard Castle Defence so it is warm, plain, encouraging, and low-anxiety for children with dyslexia. Use whenever wording is added or changed — instructions, button labels, feedback messages, hints, menus, or narration scripts.
---

# child-copy

Every word a child reads or hears in Wizard Castle Defence should be short, plain, warm,
and reassuring. The players include children with dyslexia who find reading hard,
and children with dyscalculia or inattentive ADHD who are easily discouraged or
distracted. Words carry emotional tone as much as information — keep it kind.

## Rules for writing

- **Short.** One idea per sentence. Prefer 3–8 words. Cut every word you can.
- **Common words.** Everyday vocabulary a young child knows; no jargon, no
  figures of speech, no sarcasm.
- **Concrete and direct.** Say exactly what to do: "Tap a wizard." not "Please
  make a selection."
- **Positive framing.** Encourage effort and progress, not just correctness.
- **Mistakes are safe.** Never blame or use negative words for a wrong answer.
  Prefer "Not quite — let's try again." or "Good try! The answer is …" over
  "Wrong" or "Incorrect."
- **No pressure language.** Never mention speed, timers, being quick, or "hurry".
  The only exception is the optional school check practice mode (see
  `claude_prompts/setup.md`).
- **Consistent labels.** Use the same word for the same thing everywhere (don't
  alternate "start / play / go").
- **Warm, wizard-themed voice** where it fits, but clarity always wins over cuteness.

## Formatting for readability

- Assume dyslexia-friendly typography from the theme (sans-serif, generous
  spacing, left-aligned) — write for it: avoid ALL CAPS, avoid dense blocks, and
  break steps onto separate lines.
- Anything important should also be available as narration (see `audio-cues`);
  write copy that reads naturally aloud.

## Reviewing existing copy

For each string, check: Is it short? Common words? Positive? Free of time
pressure? Consistent with other labels? Natural read aloud? Suggest a concrete
rewrite for anything that fails, and keep the child's feelings first.

## Examples

- Instead of "Incorrect, please try again." → "Not quite — try again."
- Instead of "You must answer within 10 seconds." → (remove entirely; no timers)
- Instead of "Proceed to the next activity." → "Next"
- Instead of "Excellent computational performance!" → "Great work!"
