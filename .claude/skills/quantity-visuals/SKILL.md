---
name: quantity-visuals
description: Draw multiplication (and later division) as pictures in exactly one consistent way across Wizard Castle Defence. Identical sparks sit in straight rows, small gaps mark groups of five, the written fact sits beside the picture, and the explanation counts up one row at a time with running totals, so even 12 × 12 stays readable. Use whenever a screen shows a quantity or an array of sparks, including the Help picture and explanation, the shield round, the spell book, and division, even if the request just says "show the dots" or "draw the picture for 7 × 8".
---

# quantity-visuals

For a child with dyscalculia, the picture is often the only way into a fact. It only
helps if it is the same picture every time, so that `6 × 7` always looks like `6 × 7`.
`maths-pedagogy` says what to teach; this skill says exactly how to draw it.

## The one picture

- `a × b` is drawn as **a rows of b sparks**: `6 × 7` is six rows of seven. The picture
  follows the fact as written, so `7 × 6` is seven rows of six.
- Every spark is the same picture (`assets/images/effects/spark.png`), the same size, in
  a straight grid. There's no decoration, jitter, or mix of objects, and no dice
  patterns or number lines.
- **Groups of five:** a slightly wider gap after every fifth spark in a row, and after
  every fifth row, so fives can be seen without counting. Mark groups with space only,
  never with colour.
- The written fact always sits beside the picture, in the theme font, with the real
  multiplication sign (`×`, not the letter x): `6 × 7`, or `6 × 7 = 42` once the answer
  is showing.
- Big facts are never split into smaller pictures (`5 × 8` plus `2 × 8`). RJC decided
  each fact is learned whole, by repetition (see `gameplay.md`).

## Fitting every fact

The same layout has to work from `1 × 1` to `12 × 12` (144 sparks). Work out the spark
size from the space available, with one fixed largest size so small facts don't look
enormous. Keep a smallest size at which a spark is still easy to see. Always leave room
on the right of each row for its running total.

## Where the picture appears

- **The shield round:** the fact and its answer at the top, with their picture.
- **Help, step 1:** the picture appears beside the question, with no counting.
- **Help, step 3 (the explanation):** "six groups of seven sparks". Then each row lights
  up in turn, with its running total written beside it, in time with the friend
  counting: "Seven... fourteen... twenty-one..." It ends with the whole fact. With
  reduce motion on, the rows still light in turn, by brightening only, with no movement.
- **Division (Stage 14):** the same array read the other way ("42 sparks in rows of 7.
  How many rows?"), with each row lighting as it is counted.

The wand's row of empty and full sparks shows how many questions are left. It is
progress, not a quantity, so keep it clearly separate in size and place from any fact's
picture. A child must never read it as an answer. Facts never appear in the battle (RJC's
decision).

## Build it once

Write one shared module that works out the layout (each spark's position, the gaps, and
where the totals go) as pure logic, and one function that draws it. Every screen uses
them, so the picture can't drift. Test the layout headlessly: every one of the 144 facts
fits, the gaps fall after every fifth spark and row, and every running total is right.

Related skills: `maths-pedagogy`, `question-screen`, `narration-pipeline` (timing the
counting), `motion-design`, `theme-tokens`. Follow PEP 8.
