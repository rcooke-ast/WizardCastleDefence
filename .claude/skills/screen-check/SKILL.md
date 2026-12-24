---
name: screen-check
description: Render Wizard Castle Defence screens to PNG images without opening a window, in every font, text size, and colour theme, with colour-vision deficiencies simulated, then look at the images to catch cut-off or overlapping text, clutter, small targets, and poor contrast that unit tests cannot see. Use after building or changing any screen, layout, theme, font, wording, or picture, before any accessibility-review of something a child will see, and whenever someone asks how a screen looks.
---

# screen-check

Tests can prove the logic is right, but not that the words fit, that the screen is calm,
or that a colour-blind child can tell two things apart. This skill makes pictures of the
screens so they can be looked at, by Claude and by RJC.

## The tool

Stage 1 builds a small tool (for example `tools/screen_check.py`; use whatever path the
code base settled on). If it doesn't exist yet, build it to this description:

- It uses the dummy SDL video driver, so no window opens.
- For each screen, it draws one or more named moments, such as "question showing",
  "Help step 3", or "battle, shield half size", using a fixed seed and a fixed
  animation time so the same moment looks the same every run.
- It draws on the game's full-screen canvas (16:10, set in Stage 1) and saves one PNG per
  screen, moment, and setting, plus a contact sheet per screen.
- It writes to a folder that git ignores, so the images never clutter a commit.

## What to vary

By default: the default settings, plus the extremes most likely to break a layout. That
means both fonts (Andika and OpenDyslexic), the smallest and largest text sizes, and
every colour theme. On request, run the full combination. For colour vision, make a copy
of each default image simulating protanopia, deuteranopia, and tritanopia (a standard
matrix such as Machado and others, 2009, applied with numpy), and a greyscale copy.

## Look at every image

The check is only done once the images have been looked at. Open them (the Read tool
shows images) and check each one for:

- Text that is cut off, overlapping, badly wrapped, or over a busy background. Lines
  should stay under about 60 to 70 characters.
- More than one thing competing for attention. Each screen needs one clear focus.
- Buttons smaller than about 44 by 44 pixels at real screen size (bigger is better).
- The speaker and settings buttons out of their usual places.
- Meaning carried by colour alone (look at the simulated copies), pure white
  backgrounds, or harsh contrast.

Also check contrast in code: compute the WCAG contrast ratio for each text and
background pair the theme uses (at least 4.5 to 1 for body text, and 3 to 1 for large
text and buttons), so a new colour theme can't quietly fail.

## Reporting

List the problems for each screen, with the image path and a concrete fix. Give RJC the
contact sheet paths so they can look too. If a screen is genuinely fine in every
setting, say so. When a screen has changed, compare with the previous images and point
out any change that wasn't intended.

Related skills: `theme-tokens`, `accessibility-review`, `pygame-testing`, `art-assets`,
`input-navigation`. Follow PEP 8.
