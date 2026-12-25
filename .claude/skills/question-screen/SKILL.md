---
name: question-screen
description: Build and review Wizard Castle Defence's question screens, where most of the learning happens. Covers the shield round (see it, copy it, remember it), the wand round (from memory, on the number pad), the one Help button, the upgrade choice, and the school check practice questions. Each fact is shown and spoken one at a time, an answer can be seen and changed before confirming, swapped digits get a kind second look, and every question ends with the right answer. Use whenever working on anything the child answers, such as the number pad, question flow, Help, feedback after an answer, the wand filling, or practice questions.
---

# question-screen

The question screens are the heart of the game, and a child will see them hundreds of
times. They must behave the same way every time, ask for one thing at a time, and make
a mistake feel completely safe. `gameplay.md` ("Charging the shield", "Charging the
wands", "School check practice") has the agreed rules; read it before changing anything.

## Every question

- One question at a time. The fact is written large (`6 × 7`) and spoken by the friend
  ("six times seven"). The speaker button repeats it whenever the child presses it.
- The child answers on a big number pad laid out like a phone (1, 2, 3 on the top row),
  with "rub out" and a tick. The typed answer shows large in a box in the question itself
  (`6 × 7 = ?`), and can be changed until the tick is pressed. Number keys, Backspace,
  and Enter work too. Enter is the tick, unless the child moved round the pad with the
  keyboard.
- The child listens first (RJC, Stage 4, Prompt 4): while the friend speaks, the pad,
  Help, and the choices are faded and take no answers (`narrator.holding`, and
  `ButtonGroup(waits_for=self.friend_speaking)`). The speaker and pause buttons always
  work. The friend pauses about a second between messages, and counts up no faster than
  about one number a second (`[speaking]` in the tuning file).
- There is no time limit and nothing moves while the child thinks. In the wand round, a
  child who waits 15 quiet seconds hears once "Take your time. You can press Help if you
  like.", and Help glows on and off (RJC, Stage 4, Query 2). A pause is normal.
- The screen layout is shared by both rounds (RJC, Stage 4, Query 1): the fact on the
  left, the pad in the middle, the castle on the right. The answer to copy is always on
  the top line in a gold box, and the child's answer on the line below.
- Progress is saved after every answer, so a child can stop at any moment and return to
  exactly the same question.

## The shield round (learning)

Each shield spell is one fact in three steps: **see it** (the fact and answer at the
top, with their picture), **copy it** (`1 × 1 = ?` in the centre, answer still showing),
and **remember it** (the answer disappears and the child answers again). A slip on the
third step brings the answer back to copy again. The shield grows with each finished
spell, when the blue spark from the answer reaches it (below).

## The wand round (remembering)

After every finished question, in both rounds, the friend says a cheer, the fact with
its answer, and "Next question." or another way of saying it: "Well done! One times four
is four. Let's try another one!" (RJC, Stage 4, Prompts 3 and 4). The cheers and "next"
lines have at least five ways each, chosen at random, never the same twice in a row
(`cheer.right`, `cheer.good_try`, `shield.next`, `wand.next`). Instructions keep one
way. The last question of a round leads into what comes next instead.

With the chime, a spark flies from the answer's box in a gentle arc over the pad (RJC,
Stage 4, Prompt 6): gold to the wand's next empty spark, blue to the shield. The wand's
spark fills, or the shield grows, only when it arrives, and the next question waits for
it, though it lands well within the cheer. With reduce motion on, nothing flies
(`wizardcastle/ui/flight.py`, `RoundScreen._send_spark`).

No picture at first, because this round is about memory. The empty sparks on the wand
fill one per question. **Every question ends with the child giving the right answer**,
with help if needed, and every question adds the same charge, whatever the size of the
answer.

## Mistakes and Help

- Never a buzzer, a red cross, or the word "wrong". A wrong answer moves to the next Help
  step by itself.
- **Swapped digits** (24 for 42) get "2 and 4 are the correct numbers to use, but what
  order should they be in?" (RJC's words, Stage 4, Prompt 4), with the digits as typed,
  from the `{digits}` gap. This is not counted as a mistake.
- **One Help button.** Each press goes one step further: the picture, then three choices
  from the same times table (never trick answers such as swapped digits), then the
  friend's explanation, which counts up to the answer (see `quantity-visuals`). A choice
  goes into the answer box, and the tick confirms it. Resting on a choice says its
  number. The shield round has no Help button: the answer is there to copy. Help
  stops as soon as the child gets the answer. It never costs anything the child can see;
  the heatmap notes it, so the fact comes back sooner (`progress-mastery`).
- For a turn-around fact, the shield round says so as it teaches: "`3 × 4` is the same as
  `4 × 3`!" In the wand round, the question is only the fact, and the hint comes with
  Help's first step: "`7 × 11` is the same as `11 × 7`. Do you remember that one? If you
  need more help, press Help again." (RJC, Stage 4, Prompt 4, and Query 5).
- The Help button says "Help" at every step: "More help" doesn't fit at the larger text
  sizes. After the picture, the friend says how to get more: "If you need more help,
  press Help again." (RJC, Stage 4, Query 5).

## After the wand round

The upgrade choice shows three picture buttons. The friend stays quiet at first,
explains the choices only after a wait, and suggests one after a longer wait, which glows
on and off (steadily with reduce motion). The choices wait for the friend to finish.

## School check practice

Use the same pad and layout, so it feels familiar. A calm candle shows the time (no
ticking, no numbers), and a baddie waits in front of the shield for each question. A
right answer turns it, and otherwise it wanders back to the forest. Results go to the end
screen and the grown-ups area, and never change progress. Whether practice offers Help
is not decided yet: the real check has none, so raise it as a query in Stage 10.

## Build it so it can be tested

Write the question flow as a small state machine with no drawing (showing, answering,
checking, each Help step, done) that reports results to the learning engine. As built in
Stage 4, it is `wizardcastle/play/questions.py` (the spells, the questions, the counting,
and the wait), shown by `wizardcastle/scenes/round.py`, with the loop's place kept in
`wizardcastle/play/journey.py`. Test that
every path ends with the right answer, that swapped digits are handled, that Help goes
in order, and that the child can never get stuck.

Related skills: `maths-pedagogy`, `quantity-visuals`, `progress-mastery`, `child-copy`,
`audio-cues`, `narration-pipeline`, `input-navigation`, `screen-check`. Follow PEP 8.
