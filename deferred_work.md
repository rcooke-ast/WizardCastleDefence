# Wizard Castle Defence — Deferred work

Things noticed and put off until later, so none of them is forgotten (RJC, Stage 4,
Prompt 5). Each item says where it came from, why it waits, and when to look at it again.
Whenever work is deferred, it is added here. When it is done, it moves to "Done", with the
stage and prompt that did it. Gameplay decisions still live only in `gameplay.md`, and the
plan for each stage in `PLAN.md`.

## Waiting

### 1. Playing with no sound

**From:** RJC's second playtest, task 23 (Stage 4, Prompt 5). **When:** Stage 10, with the
sound and caption settings, or sooner if RJC wants.

RJC: "It's a little bit awkward with no sound, because the buttons are faded and cannot be
clicked until the friend has finished speaking (but there is no sound to hear the
speaking). The most awkward part is when the question is being read out loud ("1 x 4 is")
and the friend isn't obviously speaking, so the player may get confused that they cannot
click the buttons or type the answer. I'm not sure how commonly no sound will be used, so
it's not very important at this stage, but let's keep it as a potential issue to consider
for future development."

What happens now: with no sound, each message's caption shows for long enough to read
(1.5 seconds, and 0.4 more for each word), and the buttons wait for it, as they wait for
the friend's voice. Two things make it awkward:
- A message with nothing to read still waits. The fact asked ("six times seven") isn't
  captioned, because it is already written large, so with no sound nothing shows, yet the
  buttons wait 1.5 seconds.
- The speaker button glows only while the friend's voice is heard, not while a caption is
  shown for reading, so nothing says "the friend is speaking".

Since Stage 4, Prompt 6, the pause menu waits for the friend too (RJC). With sound, the
child waits while Joelle asks "The game is paused. Keep going, or stop here?" (3.2
seconds). With no sound, the caption shows for 5.1 seconds before "Keep going" works.
Pausing itself never waits.

Ideas, smallest first:
- With no sound, a message with nothing to read doesn't hold the child. This is a small
  change in `wizardcastle/speech/narrator.py`.
- With no sound, the speaker button glows while a caption is shown for reading, so the
  fading has a visible reason.
- With no sound, the buttons don't wait for reading at all, and the caption simply stays
  on screen. The child reads at their own pace.

### 2. How long the child listens between questions

**From:** Stage 4, Prompt 4 (measured), and RJC's second playtest, task 16. **When:**
Stage 7, the first try-out with children.

From pressing the tick to the next question being ready takes about 8 seconds in the wand
round and 10 in the shield round (8.0 seconds, from 7.1 to 8.6, and 9.9, from 9.0 to
11.3, measured over 54 answers with Joelle's voice in Prompt 7). That is the cheer, the
fact again, the "next" line, a second's pause, and the next question. RJC: "This seems about right to me. I'll playtest
with children as well to see if they feel it is a bit slow or too fast for them." The
pauses are `[speaking]` in `config/tuning.toml`, and shorter "next" lines in
`config/script.toml` would help too.

### 3. RJC's read through `config/script.toml`

**From:** RJC's second playtest, task 22 (Stage 4, Prompt 5). **When:** once the game is
more complete and playtested.

RJC will read the whole script and edit the speech "once we have a fairly complete and
extensive list of phrases that can be used at random". Every line that can vary now has
at least five ways for RJC to review. Points from the Stage 4 accessibility review to look
at then:
- some of RJC's wordings are long for a child: "Which one of these options do you think is
  the correct answer?" (12 words), and the first way of `[wand.swapped]`;
- a few cheers praise the child ("You're amazing!", "You're a number ninja!") rather than
  the effort ("Great thinking!", "You remembered it!"). Effort praise holds up better for
  children who find maths hard, so it is worth watching with children;
- "coming to attack the castle" and "the next challenge" are a little stronger than the
  game's usual "silly baddies".

### 4. A key pressed while the friend speaks is ignored without a sound

**From:** the Stage 4 accessibility review (Prompt 4). **When:** Stage 7, watching
children.

The fading shows the child must wait, but a press makes no sound and does nothing. A
confident child who types the answer while the question is still being said has to type
it again. Watch whether children are puzzled or frustrated by this.

### 5. School check practice and waiting for the friend

**From:** RJC's first playtest, task 1 (Stage 4, Prompt 4). **When:** Stage 10.

RJC: "We can discuss later if this should be different for the school practice check
section." In the practice, a candle times each question, so waiting for the friend may need
to work differently there.

### 6. Showing a first-time player how to use the number pad

**From:** the Stage 4 walk-through (Prompt 1). **When:** Stage 8, with the tutorial level.

The first shield spell says only "Now you try!". The first time, the friend should show
how to type an answer on the pad and press the tick.

### 7. Whether children read the wand's sparks as an answer

**From:** the Stage 4 walk-through (Prompt 1). **When:** Stage 7.

The wand's sparks use the same picture as a fact's sparks. They are kept apart and small,
but a child might count them as part of the answer. Watch for it.

### 8. The child's own wizard at the castle gate

**From:** Stage 4, Prompt 3. **When:** Stage 8, with the wizard designer.

Until the child designs their wizard, the gate shows `wizard_parts/wizard_base`, the
template every wizard is built from.

### 9. Typed names and the final voice

**From:** Stage 4, Prompt 2, and `gameplay.md` Query 10. **When:** Stage 8 (the names
screen) and Stage 11 (the Azure audio).

The final clips are made ahead of time with Microsoft Azure, so a name typed later can't
be said in that voice. Stage 8 settles what the button beside a typed name says then, and
writes the friend's words for "say it like this" in plain words (RJC's answer mentions a
"phonetic spelling").

### 10. The final audio, and the friends' own sounds

**From:** Stage 3 and Stage 4, Prompt 2. **When:** Stage 11.

Every line made with Microsoft Azure once the names and the script are final, kept in
`assets/audio/` and committed (about 79,000 characters today, a sixth of the free
month). The friends' sounds, such as the cat's meow, are made in code until then.

### 11. Drawing the still background once

**From:** Stage 4, Prompts 3 and 4 (frame rate). **When:** Stage 6, the battle screen.
(It was due in Stage 5, but that stage draws nothing, so it moved, Stage 4, Prompt 8.)

Help's counting draws at 16.6 ms a frame at this Mac's full resolution, right at the 60
frames a second limit. Drawing the field, the castle, and the shield once and keeping the
picture would win back time before the battle adds more.

### 12. The spark from a right answer, with children

**From:** RJC's third playtest, task 27 (Stage 4, Prompt 6), and fourth playtest, task 29
(Prompt 7). **When:** Stage 7, the first try-out with children, and the art in Stage 11.

After a right answer, a spark flies from the answer's box to the wand or the shield (0.9
seconds, in a gentle arc, with a soft glow). RJC: "I am slightly worried that the spark
might detract from the fact while the friend is speaking, but I think it is fine to leave
it in for now. [...] we need to playtest it with children that are easily distracted to
see if this affects their learning."

Measured with Joelle's voice (54 right answers, Prompt 7): the friend starts saying the
fact about 2.3 seconds after the tick (2.0 to 2.8). By then the spark has always landed,
and the shield has always finished growing: the wand's spark 1.1 to 1.8 seconds before
the fact, and the shield 0.5 to 1.3 seconds before. So nothing moves while the fact is
said. What remains is where the child's eyes are: the spark leads them to the wand or the
shield, on the right, while the fact is written on the left.

Things to watch with children, above all those who are easily distracted: whether their
eyes come back to the fact while the friend says it, whether they can say the fact
afterwards, whether the spark is easy to follow, and whether it still feels like a reward
after a hundred questions.

Ideas, if it does distract, smallest first:
- Start the spark when the friend has said the fact, as the "next" line begins, so the
  eyes stay on the fact while it is said. The reward then comes about 2 seconds later.
- A quicker, smaller spark, or no glow.
- A setting to turn the spark off on its own, as reduce motion already does with
  everything else that moves. It touches item 7: one
spark leaving the answer may make it clearer that the wand's sparks count answers, not
the fact's quantity, or it may not, so watch for both together. Its numbers are at the top
of `wizardcastle/ui/flight.py` and `wizardcastle/scenes/round.py`. The blue spark is
RJC's gold spark in the shield's blues; RJC can redraw it from
`assets/art_prompts/effects/spark_shield.txt`.

## Done

Nothing yet.
