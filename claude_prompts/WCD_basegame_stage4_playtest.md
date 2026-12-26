# Playtest for RJC -- STAGE 4

RJC asked for a list of things to try, with steps to follow (Stage 4, Prompt 2). Each task
says how to start, what to do, and what to look and listen for. Please write how it felt
on its `RJC:` line, as with the queries. A few words are plenty.

## Starting a playtest

Run these from the project folder. The playtest player has its own save folder
(`~/.WizardCastleDefence-playtest/`), so a playtest never changes a child's real
progress. Escape pauses the game at any time.

```
conda run -n py313 python -m tools.playtest                 # carry on where you stopped
conda run -n py313 python -m tools.playtest --fresh         # a new player, from level 1
conda run -n py313 python -m tools.playtest --at wand       # straight to a wand round
conda run -n py313 python -m tools.playtest --level 12 --at wand
```

- `--at` can be `shield`, `wand`, `hint` (a wand round that starts with a fact seen the
  other way round), `upgrade`, `battle`, or `celebration`. A pretend child who is always
  right plays the battles before it, so the game is just as it would be.
- `--level` starts at the beginning of a level, from 1 to 12.
- `--window` plays in a window instead of full screen.
- Settings, for one run: `--font opendyslexic`, `--text-size extra_large` (or `small`,
  `medium`, `large`), `--reduce-motion`, `--no-captions`, and `--no-sound` (no speech, so
  captions always show).

The game itself, with the real player, is still `conda run -n py313 python -m
wizardcastle`.

## Tasks

### 1. The first shield round

Start: `python -m tools.playtest --fresh`

Do: play the four shield spells. For each, watch the fact and its picture, copy the
answer, then answer again when it has gone.

Look and listen for: whether it is clear what to do at each step without reading; whether
the gold answer at the top and the box below it make sense together. After each spell,
the friend says the cheer, the fact with its answer, and "Next question." (Prompt 3).
The shield covers the castle, your wizard at the gate, and the stone spots even at its
smallest, and grows bigger after each spell (Prompt 3).

RJC: There needs to be slightly more time between the messages spoken by the friend. In this example, I have changed the script.toml file to end by asking a question (this makes it just a little bit softer). Then, there should be a 1s pause between this opening message, and the "1x1=1" question. Related to this, there should be more time between all separate messages spoken by the friend, and it should not be possible to interact with the game until the friend has finished speaking. For example, when selecting the wand upgrade, the player should not be allowed to select an upgrade until the friend has finished speaking. This is a general principle that should be applied throughout the game. We can discuss later if this should be different for the school practice check section.

### 2. A slip, and copying again

Start: `python -m tools.playtest --fresh`

Do: copy the first answer, then type a different number when the answer has gone.

Look and listen for: the answer coming back at the top, "Here it is again. Copy it once
more.", and nothing that feels like being wrong.

RJC: This works well.

### 3. Waiting in the shield round (Query 3)

Start: `python -m tools.playtest --fresh`

Do: when the box says `?` and the answer is at the top, wait without typing for about 20
seconds. Then copy it, and wait again when the answer has gone.

Look and listen for: "Take your time. Copy the answer from the top." said once, with the
gold answer glowing on and off; then "Take your time. Try it by yourself." said once.
Whether the glow is gentle enough, and whether 15 seconds feels right.

RJC: This feels about right. The glow is gentle enough, and the timing is good.

### 4. The wand round

Start: `python -m tools.playtest --at wand`

Do: answer the six questions from memory, some on the screen's number pad and some on the
keyboard (number keys, Backspace, Enter).

Look and listen for: the cheer and the soft chime, then the fact with its answer and "Next
question.", a spark filling on the wand each time, and whether the pad's keys feel big
and easy. Does saying the fact again feel helpful, or slow?

RJC: This is good, but the "Next question." message is a little repetitive. Let's try a few different ways of saying this, and see if we can make it a little more fun. For example, "Let's try another one!" or "Here's the next challenge!" or "Keep going, you're doing great!" or "You're doing fantastic!" or "How about another question?" or "Let's keep charging the wands!" or "Here comes another question!". In general, if there's a bunch of these phrases that can be used at random (and never use the same one twice in a row) then it will keep the game feeling fresh and less robotic. The same is true for the phrases that are used before this, such as "That's right!" or "Well done!" or "You got it!" or "Brilliant!" or "Excellent!" or "Fantastic!" or "You're amazing!" or "What a wizard!" or "Keep up the great work!" or "You're a number ninja!" or "You're a maths wizard!". In general, if there's a bunch of these sorts of phrases that can be used at random (and never use the same one twice in a row) then it will keep the game feeling fresh and less robotic. Overall, try to think of a way that we can incorporate a variety of phrases that can be used at random, so that the game feels more lively and engaging for the player.

### 5. Swapped digits, twice (Query 4)

Start: `python -m tools.playtest --level 12 --at wand` (bigger answers, so it is easy to
swap the digits)

Do: answer with the digits the wrong way round (63 for 36). Then do it again on the same
question.

Look and listen for: the first time, "Those are the right numbers! Look at the order.",
with your answer still showing, paler. The second time, the same words, then the picture
of sparks appears with "Here is a picture to help." Does that feel kind, and is it clear?

RJC: After clicking "Help" the first time, should the button change to "More Help" (and therefore the friend might say "More help is available if you need it."), rather than just saying "Help" again? This might make it clearer that the player has already used the first level of help, and that there is more help available if they need it. The same could be applied to the second level of help, where the button could change to "Even More Help" (and therefore the friend might say "Even more help is available if you need it."). When inputting numbers in the incorrect order, the friend says "Those are the right numbers! Look at the order." which is a little robotic and sharp. I wonder if we should instead say "6 and 3 are the correct numbers to use, but what order should they be in?".

### 6. Help, all three steps

Start: `python -m tools.playtest --level 12 --at wand`

Do: press Help three times on one question, waiting for the friend each time. At the
three choices, rest the mouse on each choice for a moment, then choose one and press the
tick.

Look and listen for: the picture; the three choices in place of the number keys, and each
choice's number said when the mouse rests on it; the explanation, with each row lighting
as its running total is said, and then the answer at the top to copy. Whether the
counting keeps in step with the voice.

RJC: This works well, but the friend says "Which one is right?" which is a little robotic and sharp. I wonder if we should instead say "Which one of these options do you think is the correct answer?". Also, when hovering over the three number choices, the friend says each number but there is a slight delay between hovering over the number before the friend says the number. It would be good if there was no/minimal delay. The counting keeps in step with the voice, but it just goes a bit too fast for a child that is struggling. It would be good to slow this down just a little bit. It should be no faster than about one number per second. We could try something about 1.0s or 1.25s per number.

### 7. Waiting in the wand round (Query 2)

Start: `python -m tools.playtest --at wand`

Do: wait without typing for about 20 seconds, then a while longer.

Look and listen for: "Take your time. You can press Help if you like." said once, and Help
glowing on and off until you press it.

RJC: This works well! Again, it would be good if there were alternative phrases that could be used that are slightly softer as well, such as "There's no rush. You can press the Help button at any time."

### 8. The friend is never cut off (Prompt 2)

Start: `python -m tools.playtest --at wand`

Do: while the friend is still speaking, press the speaker button (top left), type an
answer, or press Help.

Look and listen for: the friend always finishing what they are saying first. The speaker
button says the line again once the friend has finished. Does anything now feel slow to
answer?

RJC: This works well. The friend always finishes speaking before the player can interact with the game, which is good. Also, if I press the speaker button multiple times before the friend finishes talking, they only ever mention the last fact once. This is important, because if the player presses the speaker LOADS of times, it will only ever repeat it once after the player stops pressing the speaker and the friend has finished talking. I've also proposed that we do not allow the player to interact while the friend is speaking, so we should make sure there's a test to keep this current functionality (i.e. if the player continuously presses the speaker key, the friend only mentions the phrase once after the player stops pressing the speaker key.).

### 9. Choosing an upgrade (your playtest find)

Start: `python -m tools.playtest --at upgrade`

Do: as the screen opens, leave the mouse resting on one of the three pictures. Then wait
about 40 seconds without choosing. Then choose one.

Look and listen for: "Your wand is full! Choose an upgrade." said in full, before what the
picture under the mouse does. After about 15 seconds, the friend explains all three; after
about 30, the friend suggests one, which glows. The three small circles under each
picture, one filling as you choose it.

RJC: A yellow outline appears around the upgrade that the friend suggests, but it doesn't glow on and off like the Help button did. I wonder if it would be better if it oscillated with a glow so that it's more obvious than a yellow outline around a box that is already yellow. There just isn't enough different to draw the player's attention to the upgrade that the friend is suggesting.

### 10. The battle's stand-in, and stopping

Start: `python -m tools.playtest --at battle`

Do: listen, then press Stop here. Start again with `python -m tools.playtest` (no
options).

Look and listen for: the goodbye, and the game coming back to the next battle's shield
round.

RJC: This works well. The goodbye is clear and the game comes back to the next battle's shield round.

### 11. Stopping in the middle of a question

Start: `python -m tools.playtest --at wand`

Do: answer two questions, press Help on the third, then press Escape and Stop here (or
just close the game). Start again with `python -m tools.playtest`.

Look and listen for: the same question coming back, with the same Help step showing, and
two sparks on the wand.

RJC: Yes, this worked well. The same question comes back with the same number of stars already charged on the wand. The same Help step is also showing, as expected. The game appears to accurately remember the player's progress and state when they stopped playing.

### 12. The end of a level

Start: `python -m tools.playtest --at celebration`

Do: listen, then press Keep going.

Look and listen for: the stand-in celebration, which names the next wizard and baddies,
then the next level's first shield round.

RJC: This is great! I've made some minor changes to the script to soften the words a little bit. Again, it would be good if there were several alternative phrases here to keep the game fresh. Also, I think it would be better to phrase this in a different order. For example, the entire sentence could read: "You did it! The castle is safe! Wait a moment, it looks like some trolls are coming to attack the castle!" Then the friend could say: "Don't worry, Tam is here to help you! Let's get ready to defend the castle!" This way, the player is first congratulated for their success, then warned about the upcoming challenge, and finally reassured that they have help. This order of information may help to keep the player engaged and motivated.

### 13. Other settings

Start: `python -m tools.playtest --at wand --font opendyslexic --text-size extra_large`,
and then `--reduce-motion`, and then `--no-sound`.

Do: answer a question, press Help three times, and wait for the glow.

Look and listen for: everything still fitting and readable. With reduce motion, Help and
the answer glow steadily instead of on and off, and the rows only brighten. With no sound,
the captions always show, long enough to read.

RJC: This all works well.

### 14. Overall

How does it feel to play? Is anything confusing, slow, or too busy? Anything to try with
children in Stage 7?

RJC: Overall, the game feels good to play. The pacing is appropriate, and the instructions are clear. The use of visual and auditory cues helps to reinforce learning and keeps the player engaged. I've included some other feedback below, and many other additional bits of feedback throughout the tasks above. Please review all of this feedback and implement some changes to make this game clearer, less robotic, and more fresh and engaging for the player.

### Other feedback

When the friend says "You've seen this question before" and it mentions the same question but in reverse, the words are just a little bit too quick. This will need some extra thought so that it doesn't seem like too much information. Maybe if they have trouble with this question, the first help option could mention that they've seen this question before, but with the numbers swapped around. "7 x 11 is the same as 11 x 7. Do you remember that one? If you need more help, just ask!" This way, the player is reminded of the commutative property of multiplication in a gentle way, without overwhelming them with too much information when they first see the question.
## Second playtest: the changes from Prompt 4

Thank you for the feedback above. Every change you asked for is built, apart from "More
help" on the Help button, which doesn't fit at the larger text sizes (Query 5 in the
stage document). These tasks try the changes. `--at hint` is new: a wand round whose
first question is a fact seen before the other way round.

### 15. Listening first, and a pause before the first fact

Start: `python -m tools.playtest --fresh`

Do: as the friend says "Let's charge the shield! Are you ready?", press some number keys
and click the pad. Then wait.

Look and listen for: the pad faded and doing nothing while the friend speaks; a pause of
about a second before "One times one is one. Now you try!"; the pad brightening as soon as
the friend finishes. Is the fading clear, and does it feel like "listen, then it's your
turn"?

RJC: This all works well!

### 16. Fresh words, and the pace of a round

Start: `python -m tools.playtest --at wand`

Do: answer all six questions.

Look and listen for: a different cheer and a different "next question" line each time,
never the same one twice in a row, with a short pause between sentences. From pressing
the tick to the next question being ready now takes about 8 seconds in the wand round
(about 10 in the shield round). Does that feel calm, or too slow? The pauses can be
changed in `config/tuning.toml`, `[speaking]`, and the words in `config/script.toml`.

RJC: This seems about right to me. I'll playtest with children as well to see if they feel it is a bit slow or too fast for them.

### 17. Swapped digits, in your words

Start: `python -m tools.playtest --level 12 --at wand`

Do: answer with the digits the wrong way round, twice.

Look and listen for: "6 and 3 are the correct numbers to use, but what order should they
be in?", with the digits as you typed them; the second time, a pause, then the picture
and "Here is a picture to help. If you need more help, just ask!"

RJC: This works well. Another (additional) phrasing could be: "6 and 3 are the correct numbers to use, but which number comes first?"

### 18. Help's choices and the counting

Start: `python -m tools.playtest --level 12 --at wand`

Do: press Help three times, waiting for the friend each time. At the three choices, move
the mouse across them, then choose one while its number is being said.

Look and listen for: "Which one of these options do you think is the correct answer?";
each number said straight away as the mouse rests on it, and the choice working even
while it is said; then the counting, at about one and a quarter seconds a number. Is that
pace right for a child who is struggling?

RJC: Yes, both of these are excellent. Let's keep these as they are.

### 19. The turn-around hint, with Help

Start: `python -m tools.playtest --level 3 --at hint`

Do: listen to the first question, then press Help.

Look and listen for: the question is only the fact: "ten times four". With Help, the
picture appears and the friend says the hint: "10 × 4 is the same as 4 × 10. Do you
remember that one? If you need more help, just ask!" Does it feel like less to take in?

RJC: This is much better. The hint is clear and concise, and it reinforces the commutative property of multiplication in a gentle way. The player is reminded of the concept without being overwhelmed with too much information.

### 20. The speaker button, pressed again and again

Start: `python -m tools.playtest --at wand`

Do: press the speaker button (top left) many times while the friend is speaking, and keep
pressing while the friend says it again.

Look and listen for: the friend finishing, then saying it again once, and only once.

RJC: The way the code works at the moment is perfect.

### 21. The upgrade: waiting, and the glow

Start: `python -m tools.playtest --at upgrade`

Do: try to choose while "Your wand is full! Choose an upgrade." is being said. Then wait
about 40 seconds.

Look and listen for: nothing chosen until the friend has finished; after about 30 quiet
seconds, "How about...?" and that upgrade glowing on and off with a wide gold glow. Is it
easy to spot now?

RJC: Yes, it is easy to spot the glowing upgrade.

### 22. The end of a level, in your order

Start: `python -m tools.playtest --at celebration`

Do: listen, then try `--at celebration` again (it may choose other words).

Look and listen for: the praise first, then the baddies coming, then after a pause, "Don't
worry, ... is here to help you!", with the caption showing one message at a time. "Keep
going" and "Stop here" wait until the friend has finished.

RJC: Yes, this works well. I made a minor change, but I think this is clear now. I will need to read through all of the `script.toml` file to make several edits to the speech. I will do this once we have a fairly complete and extensive list of phrases that can be used at random, so that the game feels more lively and engaging for the player. This will help to keep the game fresh and less robotic. I will also wait until the game is a little more polished and playtested so that we know what works well and what needs to be updated further. If there are any additional phrases that you think would be good to include, please add them to the list in `script.toml` for me to review. It might be good to have at least 5 for every phrase that can be used in the game, except for the phrases that we want to keep consistent. 

### 23. No sound

Start: `python -m tools.playtest --at wand --no-sound`

Do: answer a question, and press Help three times.

Look and listen for: each message showing in turn, long enough to read, and the pad
waiting until each has gone.

RJC: It's a little bit awkward with no sound, because the buttons are faded and cannot be clicked until the friend has finished speaking (but there is no sound to hear the speaking). The most awkward part is when the question is being read out loud ("1 x 4 is") and the friend isn't obviously speaking, so the player may get confused that they cannot click the buttons or type the answer. I'm not sure how commonly no sound will be used, so it's not very important at this stage, but let's keep it as a potential issue to consider for future development. Please add this to a new `deferred_work.md` file for future consideration. Any other times that we defer work to the future can be included in this document as well.

### 24. Overall, again

Is the game calmer, clearer, and fresher? Anything that now feels too slow, or any words
you'd like to add or change?

RJC: The playability of this version is much better version - thanks!

## Third playtest: the changes from Prompt 5

A short one: your answer to Query 5, and the new ways of saying things.

### 25. "Press Help again"

Start: `python -m tools.playtest --level 12 --at wand`

Do: press Help once, then wait for the friend.

Look and listen for: the picture, and "Here is a picture to help. If you need more help,
press Help again." The button still says "Help".

RJC: Yes, this works well!

### 26. Swapped digits, said different ways

Start: `python -m tools.playtest --level 12 --at wand`

Do: on two or three questions, answer with the digits the wrong way round once.

Look and listen for: a different way each time, such as your "...but which number comes
first?", always naming the digits you typed and never giving the answer away.

RJC: Yes, this works well, too!

### 27. The new ways in the script, and the deferred list

Do: when you have a moment (no need to play), look at `config/script.toml`. Every line
that can vary now has at least five ways (22 lines, including the battle lines for Stage
5), for you to keep, change, or delete. Then look at `deferred_work.md`: is anything
missing?

RJC: The deferred work file looks good to me. I will read the `script.toml` file and make any necessary edits to the speech once we have a more advanced version of the game. Another point to consider, I think the pause menu doesn't fade while the friend is speaking. Should we make this fade so that the player must wait until the friend finishes speaking before they can interact with the pause menu? This would be consistent with the rest of the game, where the player cannot interact with the game until the friend has finished speaking. Finally, I wonder if we should have a visual demonstration that the shield and wand are getting charged. For example, when the `--reduce-motion` flag is not activated, a blue spark could travel from the answer box to the shield when the answer is correct (note, the shield shouldn't grow until the blue spark reaches the shield), and a yellow spark could travel from the answer box (or the green tick button) to the next empty wand spark when the wand is charging and the answer is correct. This would give the player a visual representation of their progress in charging the shield and wand, and might reinforce the learning experience. What do you think about this idea?

## Fourth playtest: the changes from Prompt 6

Your two ideas from task 27: the pause menu waits for the friend, and a spark flies from
each right answer.

### 28. The pause menu waits too

Start: `python -m tools.playtest --at wand`

Do: press pause (or Escape) while the friend is still speaking. Straight away, try "Keep
going", "Stop here", Enter, and Escape. Then wait for the friend, and press "Keep going".

Look and listen for: the pause menu opening at once, every time. "Keep going" and "Stop
here" faded while the friend asks "The game is paused. Keep going, or stop here?" (about
3 seconds), with nothing happening when you press them, and the speaker button still
working. Then both brighten and work, and so does Escape.

RJC: This works perfectly. The pause menu opens immediately, and the player cannot interact with the game until the friend has finished speaking. The speaker button still works while the friend is speaking, which is good. Overall, this is a great improvement to the game.

### 29. A gold spark to the wand

Start: `python -m tools.playtest --level 12 --at wand`

Do: answer three or four questions right, one of them after pressing Help.

Look and listen for: with the chime, a gold spark with a soft glow leaving the answer's
box and flying in a gentle arc over the number pad to the next empty spark on the wand,
which fills only when the spark arrives, by becoming it. It takes under a second, during
the friend's cheer, so the next question shouldn't come any later than before. Is it easy
to follow? Does it pull your eye away from the fact while the friend says it?

RJC: This works really well. I am slightly worried that the spark might detract from the fact while the friend is speaking, but I think it is fine to leave it in for now. The spark is easy to follow and adds a nice visual element to the game. Overall, this is a great addition to the game, but we need to playtest it with children that are easily distracted to see if this affects their learning.

### 30. A blue spark to the shield

Start: `python -m tools.playtest --fresh`

Do: play the first shield round.

Look and listen for: after each "remember it" answer, a blue spark flying to the edge of
the shield, fading into it, and only then the shield growing. Copying an answer doesn't
send a spark, because the shield grows once for each finished spell.

RJC: This is fantastic! The blue spark flying to the edge of the shield is a great visual representation of the player's progress in charging the shield. It reinforces the learning experience and adds an engaging element to the game. The timing of the spark and the shield growing is perfect, and it doesn't detract from the fact while the friend is speaking. Overall, this is a great addition to the game.

### 31. Reduce motion

Start: `python -m tools.playtest --at wand --reduce-motion`

Do: answer two questions right.

Look and listen for: no spark flying, and the wand's spark full at once, as before.

RJC: This works as expected, for both the shield round and the wand round. The wand's spark fills at once, and the shield grows immediately after the spell is finished. This is a good option for players who prefer less motion in the game.

## After the fourth playtest (Prompt 7)

Nothing new to try: the fourth playtest found nothing to change. Your worry about the spark
and the fact (task 29) is saved for the try-out with children in Stage 7, in
`deferred_work.md` (item 12), with a measurement and some ideas.
