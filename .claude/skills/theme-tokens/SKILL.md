---
name: theme-tokens
description: Add or modify Wizard Castle Defence's centralised visual theme — fonts, colours, spacing, and sizes — so accessible, dyslexia-friendly defaults are applied consistently and remain configurable in one place. Use whenever a colour, font, spacing, or size value is introduced or changed, or when adding/adjusting a colour theme.
---

# theme-tokens

All visual styling in Wizard Castle Defence must flow from a single shared theme so that
accessible defaults are consistent everywhere and can be changed in one place.
Never hard-code a font, colour, spacing, or size in a scene or widget — add or
reference a token instead.

## Before changing anything

Read the existing theme module to match its structure and naming. Extend it;
don't create a parallel system. Follow PEP 8 and the surrounding style.

## Token guidelines (dyslexia- and attention-friendly defaults)

### Fonts
- The default is **Andika**, a plain **sans-serif** face. **OpenDyslexic** is an
  option the child can choose. Both are bundled in `assets/fonts/`.
- Generous letter spacing (about 35% of the average letter width), with word spacing
  at least 3.5 times the letter spacing.
- Line spacing around **1.5×**.
- A large base size; headings at least ~20% larger than body text.
- Text is **left-aligned**, never justified.
- Expose font choice and text size as configurable options (see
  `settings-profiles`).

### Colours
- Provide named, semantic tokens (background, surface, text, primary, success,
  gentle-error, focus) rather than raw values scattered in code.
- **Avoid pure-white backgrounds** — prefer cream or a soft pastel to reduce
  dazzle.
- Ensure adequate text/background contrast, but not harsh.
- **Never rely on colour alone** to convey meaning — pair it with an icon,
  shape, or label.
- Avoid red/green as the sole distinction (colour-vision deficiency); prefer
  distinguishable, calm hues.
- Support multiple selectable colour themes; every theme must pass the same
  contrast and non-dazzle checks.

### Spacing & sizing
- Define a consistent spacing scale and generous default padding so layouts feel
  calm and uncluttered.
- Interactive targets must be large with generous hit areas (see
  `input-navigation`).

## After changing tokens

- Confirm all consumers read the token (grep for any lingering hard-coded values
  and replace them).
- Verify each colour theme still meets contrast and non-dazzle requirements.
- Run affected screens through `accessibility-review`.
