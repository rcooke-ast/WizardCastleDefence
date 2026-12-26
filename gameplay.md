# Wizard Castle Defence — Gameplay

This is the single source of truth for how the game plays. Other documents, including
`PLAN.md` and the stage documents, point here instead of repeating it. When a gameplay
decision changes, it changes here.

**Status:** eighteenth draft, 26 December 2026, updated with RJC's answers to the Stage
4 queries, Prompts 2 to 7, and RJC's four playtests
(`claude_prompts/WCD_basegame_stage4.md` and
`claude_prompts/WCD_basegame_stage4_playtest.md`), and the rounds as built. Work put off
until later is listed in `deferred_work.md`.
It follows question sessions in Prompts 1, 2, 7, and 8, and RJC's answers and requests in
Prompts 1 to 8. Items under "Decided so far" are agreed. Smaller details elsewhere are
Claude's proposals for RJC to change. No query is open in this file: Query 10 was
answered (see the record). New queries go in "Queries", near the end of this file, just
before "Record of RJC's answers", each with its own heading. A stage's own queries are in
its stage document.

## The game in a few sentences

Baddies are marching on the castle. One magic shield covers the castle and its wizards:
the child's own wizard at the gate, and the wizard of each times table, who is especially
good at beating one kind of baddie. Before each battle, the child charges the shield by
learning facts and charges the wands by remembering them. Then the child places the
level's wizard on a stone spot inside the shield and watches both wizards' spells turn the
baddies into frogs, ducks, and other silly things. Learning a new table brings a new wizard
and a new kind of baddie.

## Decided so far

**The loop and the learning**

- Each level repeats four steps: charge the shield, charge the wands, place the wizard,
  and watch the battle.
- **The shield round is for learning.** It has 4 shield spells. Each fact is shown with
  its answer, the child copies it, and then answers it again without the answer showing.
  New facts are taught only here. A shield round comes before every battle and teaches up
  to 2 new facts (up to 4 in the 1 times table level), but none while the child is still
  learning 5 or more facts (RJC, Stage 2, Query 4).
- **The wand round is for remembering.** It asks the same 4 facts again from memory, in a
  new order, plus the new facts from the shield round before, so there is little to hold
  in mind. The child answers on a number pad, with one Help button. Every question ends
  with the right answer, and every question adds the same charge, whatever the size of the
  answer.
- **Help** goes one step further with each press: the picture, then three answer choices,
  then the friend's explanation, which ends with the answer. A mistake moves to the next
  step by itself.
- **The round screen** (RJC, Stage 4, Query 1): the fact on the left, with the answer box
  in the question itself (`6 × 7 = ?`), the number pad in the middle, and the castle with
  its shield and the wand's sparks on the right, so the eyes move from the question, to
  the pad, to the reward. The child's wizard stands at the castle gate, and the stone
  spots in front of it, as in the battle. The answer to copy is always on the top line, in a gold box, and
  the child's answer on the line below. Nothing moves while the child is thinking. RJC is
  checking the pictures of every step.
- **A child who waits on a question** (RJC, Stage 4, Query 2): after 15 seconds with
  nothing typed, the friend says once, "Take your time. You can press Help if you like.",
  and the Help button glows on and off until it is pressed or the question ends. The
  friend doesn't say it again. With reduce motion on, Help glows steadily instead. The
  shield round has no Help button, so there the friend says the step's own words once:
  "Take your time. Copy the answer from the top.", as the answer to copy glows on and
  off, or "Take your time. Try it by yourself." (RJC, Stage 4, Query 3).
- **Swapped digits twice** (RJC, Stage 4, Query 4): the first time, the friend says the
  digits the child typed, in their order: "6 and 3 are the correct numbers to use, but
  what order should they be in?", or "...but which number comes first?" (RJC's words,
  Stage 4, Prompts 4 and 5), or another way of saying it, and it is not a mistake. The second time on the same question, the friend says it again and Help moves
  on by itself: the picture in the wand round, or the answer back to copy in the shield
  round.
- **No tricks and no split pictures.** Facts are committed to memory through repetition.
  The explanation shows the groups of sparks and counts them up one row at a time.
- When a question is asked, the fact is always spoken as "six times seven". "Six groups of
  seven" is used only in the explanation.
- A child moves on to the next wizard only with a solid grasp of the current table (RJC,
  Stage 2, Query 5). A level ends after the battle in which every new fact has been taught
  and answered in two later wand rounds, at least 10 of the 12 facts in the level's table
  are known (answered right without help last time), and no more than 5 facts are still
  being learned. The goal is not to rush, but to play many battles and grow confident in
  each table. Facts that are still shaky keep coming back in later levels.
- The child is never stuck. Unlocking the next wizard, baddie, and times table is the main
  reason to keep playing, so a level ends anyway after 30 battles, and any facts still
  being learned follow the child into the next level.
- A heatmap of facts records which are strong and which need practice. Once a fact is
  known with some confidence, answer speed helps choose questions, so slow facts get a
  little more practice towards the school check's 6 seconds (RJC, Stage 2, Query 3). Speed
  never locks a level, and the child never sees it.
- The level order follows English schools: 1, 2, 10, 5, 3, 4, 8, 11, 9, 6, 7, 12. The 1
  times table level is the tutorial.

**The battle**

- **One shield** covers the castle and every wizard (RJC, Prompt 6). The child's own
  wizard stands at the castle gate and casts the same spell as the level's wizard. The
  child places only the level's wizard (and the returning wizard in a mixed battle), on a
  stone spot inside the shield. All the wands fill from the same wand round.
- Earlier wizards do not help in later levels, with one exception: **mixed battles**. From
  level 3, every level has at least one mixed battle, and about one battle in three is
  mixed. A mixed battle brings an earlier kind of baddie as well ("The gremlins have
  invited some ogres!"), and that baddie's wizard comes back to deal with them. The earlier table is the one the heatmap shows needs the most practice. Its facts
  are re-taught in the shield round and repeated in the wand round. All the wizards share
  one wand charge.
- Each time a baddie bumps the shield, the shield shrinks a little, from the side facing
  the forest, so it always covers the castle. When it gets close to the wizards, the battle
  pauses and the child charges the shield and the wands again.
  This is the only thing that pauses a battle. Baddies still on the field stay, and when
  the battle starts again the shield grows back and pushes them away.
- A battle is never lost. Over time the baddies should wear the shield down, and wave
  sizes adjust so the battle is neither too easy nor too hard.
- A level is complete when there are no baddies left. The last battle of a level is always
  won, and the level ends with a celebration: the wizards dance and the castle lights up
  with gentle fireworks.
- The battle is like a short film: no questions, no maths, and nothing that needs quick or
  precise hands. Each baddie has up to three bubbles over its head, and each spell pops
  one.
- When the wand is full, the child chooses an upgrade. The friend only helps with the
  choice if the child waits a while.

**Characters, rewards, and the rest**

- There are twelve good wizards and twelve kinds of baddie. Their names and pictures come
  from `config/characters.toml`, which RJC edits, and either can be changed at any time
  without the other. Each character is one picture that the game moves by code, and each
  baddie also has a picture of what it turns into. RJC has made every picture in Claude's
  briefs with an image tool (Prompt 6). RJC has approved the baddies and the friends, to
  be checked again with children.
- Every wizard, including the child's own, is built from parts drawn in the same style as
  the baddies, like a paper doll (RJC, Prompt 4). Claude checked that RJC's parts all line
  up (Prompts 5 and 6). The game sets each wizard's colours, height, and build, so each
  part is drawn only once (agreed in Prompt 7). See "Wizard pictures, built from parts".
- The twelve wizards have simple temporary pictures for now. Once the wizard designer
  works (Stage 8), RJC chooses each wizard's parts (RJC, Prompt 7). They are kept in
  `config/characters.toml`, so they can be adjusted after children's feedback.
- The numbers that set the game's pace go in one tuning file, `config/tuning.toml`, so RJC
  can adjust them without changing code (see "Numbers to tune").
- Everything is spoken. Every screen has a speaker button, always in the same place, that
  repeats the spoken words whenever the child presses it. The mouse comes first: a click
  anywhere in the top left corner counts, the button glows while the friend speaks, and
  the S key does the same (RJC, Stage 3, Query 2).
- One warm voice speaks for every friend (RJC, Prompt 8). It starts as Joelle (Enhanced),
  which RJC chose, and each player can choose another voice in their settings (RJC, Stage
  3, Query 1). Joelle is the clearest child-like voice RJC found, but not perfect, so the
  voice can be changed at any time in `config/tuning.toml`, and recorded voices could
  replace it later (RJC, Stage 3, Prompt 2). Numbers are always said the British way
  ("one hundred and forty-four"), whichever voice speaks.
- **The final voice** (RJC, Stage 4, Prompt 2): Joelle stays for playtesting and
  preparation. Once the wizard names are chosen and `config/script.toml` is final, every
  audio file will be made with Microsoft Azure text to speech, and kept in
  `assets/audio/`. Those files are made ahead of time, so a name typed later can't be
  said in that voice. For now, one player's name will be made with them: the child who
  plays the most.
- **The friend is never cut off** (RJC, Stage 4, Prompt 2). Anything said while the friend
  is speaking waits until they have finished, so the child always hears the whole of what
  to do next. Only the newest thing waits, so the friend never falls behind. Resting the
  mouse on a choice speaks only once the friend is quiet. The one exception is pausing,
  which stops the whole game, the friend included.
- **The child listens first** (RJC, Stage 4, Prompt 4). While the friend is speaking, the
  child can't answer or choose: the number pad, Help, the choices, the upgrades, and
  "Keep going" and "Stop here" are faded and do nothing, and they brighten as soon as the
  friend has finished, so it is clear whose turn it is. The speaker button and the pause
  button always work, so a child can always hear it again, or stop the game at any
  moment. In the pause menu, "Keep going" and "Stop here" (and the Escape key) wait for
  the friend too, as everywhere else, so the child hears the two choices before choosing
  and can't close the game by accident (RJC, Stage 4, Prompt 6). Pressing the speaker
  button again and again while the friend speaks says the
  words again only once, after the friend has finished. Hearing a choice's number or what
  an upgrade does, by resting on it, never makes the child wait. Whether school check
  practice works the same way is to be discussed then (Stage 10).
- **The friend takes their time** (RJC, Stage 4, Prompt 4). There is a pause of about a
  second between two things the friend says, such as "Let's charge the shield! Are you
  ready?" and the first fact, and a short pause between sentences. When counting up in
  Help's explanation, the friend says no more than about one number a second. The
  caption shows one message at a time. All three timings are in the tuning file.
- **Variety** (RJC, Stage 4, Prompts 4 and 5). Praise, encouragement, greetings, and
  celebrations have at least five ways of saying them each, such as "Well done!",
  "Brilliant!", and "What a wizard!", and "Next question.", "Let's try another one!", and
  "Here comes another question!". The friend picks one at random, never the same one twice
  in a row, so the game feels fresh. Instructions, such as "Now try it by yourself!", and
  lines that explain something new, such as what a mixed battle is, always use the same
  words, so a child always knows what is being asked. A varied line that ends with an
  instruction, such as "Keep going, or stop here?", ends with the same words every time.
  RJC will read through every line in `config/script.toml` once the game is further on
  (`deferred_work.md`).
- A friend's own sound plays when the friend introduces itself, not every time it speaks:
  when the child points at it to choose a friend, and when a new friend says hello. The
  friend then says its own word and what it is: "Meow... I'm a cat!" (RJC, Stage 3,
  Prompt 2). Each friend's word is in `config/characters.toml`.
- Nothing is recorded by hand. While the game is being made, a line is spoken by the
  Mac's voice the first time it is needed and then kept, so RJC can change any line, and
  a child's typed name is spoken straight away (RJC, Stage 3, Query 1). The lines are in
  `config/script.toml`.
- Captions show the friend's words in a speech bubble beside the friend, unless a player
  turns them off. Words already on the screen, such as a fact on a question screen, are
  not captioned twice. With the sound off, captions always show (RJC, Stage 3, Query 2).
- The child chooses one of ten animal friends, who guides them through the whole
  game, and designs and names their own wizard. The child can change the wizard's look,
  the friend, and the names at any time with the magic mirror (RJC, Prompts 5 and 7).
  Every player is called a wizard. There is no gender choice, and no pronouns are needed.
- The spell book is the one place progress is shown. There are no wizard stars, coins,
  shops, scores, leaderboards, lives, or speed bonuses.
- There is no separate warm-up or free play. The child can stop after any battle, or at
  any time from the pause menu, and progress is saved after every answer. School
  check practice is a separate mode: optional, off by default, and named neutrally. It is
  a calm practice battle, with the child's own wizard alone (RJC, Prompt 7).
- A grown-ups area sits behind a simple 4-digit passcode that RJC sets in the tuning file.
- Division opens once the spell book is full and every fact has been remembered on a later
  day. A grown-up can open it sooner.
- The game runs full screen on this computer only (a Mac), drawn for its 16:10 screen
  (RJC, Prompt 8). The default font is Andika, with OpenDyslexic as an option.

## The core loop

Each level repeats these steps until it ends.

1. **Charge the shield.** A shield round teaches new facts and re-teaches shaky ones.
2. **Charge the wands.** A wand round asks the same facts again from memory, plus a few
   from the round before. Then the child chooses an upgrade.
3. **Place the wizard.** The child puts the level's wizard on a spot inside the shield.
4. **Watch the battle.** It runs until the shield shrinks close to the wizards, or until
   every baddie in the wave is beaten.

After each battle, the child chooses "stop here" or "keep going". Both are welcome, and
progress is already saved. The pause menu has the same two buttons, so the child can stop
at any time. "Stop here" says goodbye in the friend's voice and closes the game, because it
fills the whole screen (Prompt 8).

A simple picture strip at the top of the screen shows the four steps (a shield, a wand, a
wizard's hat, and a castle), with the current step highlighted. The child always knows
where they are.

## First time playing

Each screen asks for one decision. Everything is spoken, the speaker button repeats it,
and Back always works.

1. **Title screen.** The castle, with the game's name read aloud and one big Play button.
2. **Who is playing?** A picture of each child's wizard, plus a "new player" picture. No
   typing and no reading are needed.
3. **Choose a friend.** The ten animal friends, shown as large pictures in two rows (see
   "The animal friends"). Pointing at one plays its short sound, and the friend
   introduces itself: "Meow... I'm a cat!" "Pick for me" is there too. The friend is the
   child's guide for the whole game: the friend gives instructions, help, and cheers.
4. **Design your wizard.** One choice at a time, with a live picture: skin tone, hair
   (including head coverings), hair colour, height, build, robe colour, hat, and extras (a
   beard, glasses, a hearing aid, a wheelchair). Each choice is shown as pictures of the
   child's own wizard, never as words. Every step starts with a choice already made, so
   the child can press "That's me!" and finish at any step. A "pick for me" button (the
   dice picture, which RJC called "Random") is always there. Nothing is tied to a gender.
   RJC agreed the eight steps in Prompt 7. See "Wizard pictures, built from parts".
5. **Names.** Pick a name for the wizard and the friend from a spoken list of pictures, or
   type one. Typed names are never corrected. A speaker button beside a typed name says it
   aloud at any time while it is typed, so the child can check how it sounds (RJC, Stage
   3, Prompt 2). If it sounds wrong, the child can give it a second spelling, used only
   for speaking: "say it like this" (RJC, Query 10). The name shows as the child spelled
   it everywhere. The second spelling is hidden until it is wanted: after the name is
   said, the friend asks whether it sounds right, and says how to change it with the
   microphone button. The exact words are written in Stage 8, kept short and plain.
6. **The story.** Three short spoken pictures: the castle, the baddies, and "the wizards
   need your help". The child can skip this.
7. **First level.** The 1 times table level teaches each step, one at a time.

The child can change their wizard's look, their friend, and the names at any time with
the magic mirror (see "Coming back").

## Coming back

- "Welcome back" in the friend's voice, with one big Continue button that returns to
  exactly where the child stopped.
- The **castle map** shows the twelve levels as towers along a path. Finished towers show
  their wizard, and the next one glows. Tapping a finished tower shows its wizard and says
  their name. Levels are not replayed.
- **The magic mirror** (RJC, Prompt 5). A mirror button on the castle map, next to the
  spell book, opens the wizard designer with the child's wizard as it is now. The child can
  change anything, such as the hair, the hat, the robe colour, or glasses, as often as they
  like. "That's me!" keeps the changes, and Back leaves the wizard as it was. The new look
  shows straight away everywhere: in battle, on the castle map, and on the "Who is
  playing?" screen.
- The mirror also lets the child choose a different friend, or change the wizard's or the
  friend's name (RJC, Prompt 7). A new friend introduces itself and says hello, and
  nothing else changes.
- The mirror is also in the settings, which are on every screen, so the child can reach it
  at any time. Opening it during a round or a battle pauses it, and the child carries on
  exactly where they were. There is no mirror button on the round and battle screens
  themselves, so it never pulls attention away from the maths.
- Changing the wizard costs nothing, and every choice is open from the start: how the
  child's wizard looks is never a reward to earn.
- There is no separate warm-up. Instead, the first shield spell of every session is a fact
  the child already knows, so the first thing they do is succeed.

## The animal friends

The child chooses one friend, who guides them through the whole game: the friend gives the
instructions, the help, and the cheers. RJC asked for more than four friends, up to ten
(Prompt 5), and approved all ten on Claude's list. The list is in `config/characters.toml`,
where RJC can add, remove, or change a friend at any time, and the game offers every friend
marked "approved". RJC made their pictures (Prompt 6), which are in
`assets/images/friends/`, from the briefs in `assets/art_prompts/friends/`.

| Friend | Look | Sound |
|---|---|---|
| Cat | Ginger, with a long curly tail | A soft purr |
| Bat | Lavender and fluffy, with its wings folded like a cape | A tiny, happy squeak |
| Baby dragon | Mint green, with tiny wings, and no fire | A little puff of warm air |
| Owl | Soft brown and cream, with big round eyes | A soft hoot |
| Dog | A sandy-gold puppy with long, floppy ears | A soft, happy woof |
| Rabbit | Soft grey, with long ears and a fluffy tail | A quick, soft sniff-sniff |
| Unicorn | Cream, with a golden horn and a pink and sky-blue mane | A soft twinkle of little bells |
| Panda | A round cub in cream and soft charcoal | A happy little munch |
| Penguin | Slate blue and cream, with orange feet | A cheerful little honk |
| Elephant | Blue-grey, with big round ears and a curled-up trunk | A gentle, quiet trumpet |

How the six friends added in Prompt 5 were chosen:

- Animals that children aged 6 to 12 are most fond of: two pets (the dog and the rabbit),
  three favourite wild animals (the panda, the penguin, and the elephant), and one more
  magical friend (the unicorn) beside the baby dragon.
- None looks like a baddie or what a baddie turns into, so a friend is never mixed up with
  the battle. That ruled out a frog, a hedgehog, a duck, and a sheep.
- Each has a clearly different shape, so the ten pictures are easy to tell apart, even when
  small. A fox or a tiger cub would look too like the ginger cat.
- Nothing that some children are afraid of, such as spiders, snakes, or rats.
- The quick battle speed button showed a hare, which looks too like the rabbit, so its
  brief now asks for a cheetah. The unicorn's brief asks for a clear horn, so it looks
  nothing like the pony on the normal speed button.
- Every sound is short, soft, and never startling.

Each friend's word, when it introduces itself, is: cat "Meow", bat "Squeak, squeak", baby
dragon "Puff, puff", owl "Hoo, hoo", dog "Woof, woof", rabbit "Sniff, sniff", unicorn
"Neigh", panda "Munch, munch", penguin "Honk, honk", and elephant "Toot, toot". These are
Claude's suggestions, in `config/characters.toml` for RJC to change.

Ten pictures is a lot to choose from for a child with ADHD. The pictures are large, each
friend introduces itself, "pick for me" is always there, and the friend can be changed
later with the magic mirror, so the choice never feels final.

## Levels: the twelve wizards and baddies

### Order

The order follows the times tables taught in English schools in Year 2 (2, 5, 10) and
Year 3 (3, 4, 8) (Department for Education, national curriculum for mathematics). Because
`3 × 4` is the same fact as `4 × 3`, each level has fewer new facts than the one before.
When a turn-around fact comes up, the friend says so: "Remember, `3 × 4` is the same as
`4 × 3`, which you've done before!" In its own level, a fact is written with that level's
table first (`6 × 7` in the 6s level, and `7 × 6` in the 7s level). When it comes back
later, in review or a mixed battle, it is asked either way round, about half the time each.
If its turn-around has been seen before, the friend gives a hint, such as "`6 × 7` is the
same as `7 × 6`, and you've seen that one before! Can you remember it?" (RJC, Stage 2,
Query 1).

| Level | Table | New facts | Already known | Battles (at least) |
|---|---|---|---|---|
| 1 | 1 | 12 | 0 | 5 |
| 2 | 2 | 11 | 1 | 7 |
| 3 | 10 | 10 | 2 | 6 |
| 4 | 5 | 9 | 3 | 6 |
| 5 | 3 | 8 | 4 | 5 |
| 6 | 4 | 7 | 5 | 5 |
| 7 | 8 | 6 | 6 | 4 |
| 8 | 11 | 5 | 7 | 4 |
| 9 | 9 | 4 | 8 | 3 |
| 10 | 6 | 3 | 9 | 3 |
| 11 | 7 | 2 | 10 | 2 |
| 12 | 12 | 1 | 11 | 2 |

There are 78 different facts in all. The battle counts assume up to 4 new facts per shield
round in level 1 and up to 2 in every other level. A level needs one battle for each
shield round that teaches new facts, plus one more, so that the last new facts are
practised in two wand rounds. Level 1 needs one battle more again: a wand round has room
for only 2 of the 4 new facts from the round before, so the others wait a round (found by
the simulated children in Stage 2, playing three battles at a sitting). In one long
sitting, level 1 can take 4 battles, because only a sitting's first shield spell must be a
known fact (found in Stage 4). Mixed battles do not change this, because their shield
rounds still teach new facts. That makes at least 52 battles in the whole game, for a
child who is always right. A child who needs more practice plays more battles in a level
before moving on, by design: in Stage 2's simulations, a child who started weak but
improved with practice played 62 battles in all (RJC, Stage 2, Query 5).

### Wizards and baddies

- The names and pictures are in **`config/characters.toml`**. RJC edits this file, using
  ideas from children, and the game reads every wizard's and baddie's name and picture
  from it. Names and pictures can be changed at any time, separately, including after the
  game is finished. When a name changes, the game makes its new voice clip by itself.
- The pictures are in `assets/images/`, in a folder for each kind. `baddies/` has
  `baddie_01.png` to `baddie_12.png`, and `baddie_01_turned.png` to `baddie_12_turned.png`,
  showing what each baddie turns into. `friends/` has the animal friends, and
  `wizard_parts/`, `scene/`, `effects/`, and `icons/` have the rest. The twelve wizards are
  built from the parts as the game runs (see "Wizard pictures, built from parts"). RJC
  provides the final art, and has made every picture in the briefs (Prompt 6). Claude makes
  simple temporary pictures for anything still missing, so the game always works.
- **Picture briefs.** `assets/art_prompts/` has a plain-text brief for every picture the
  game needs, for RJC to paste into an image tool such as Claude online, with a
  `README.txt` on the order and how to use them. It is kept on this Mac only, not in git
  (RJC, Stage 4, Prompt 8). There are briefs for the 24 baddie
  pictures, the 29 wizard parts, the ten friends, the scenery, the effects (sparks,
  bubbles, the shield, and each wizard's spell symbol), and the button pictures, and RJC
  has made them all. RJC drew Mo's spell symbol (`spell_01`) a second time in Prompt 6,
  because the first one looked like the moon on the child's hat when it was small. Each
  turned picture keeps one
  feature of its baddie (the troll's tuft of purple hair stays on the frog), so children
  can see it is the same creature, changed. A picture that arrives as an SVG drawing, or on
  a plain magenta background, is turned into a PNG with a transparent background by a
  small tool.
- **One picture each, moved by code.** The game makes each picture bob, waddle, sway, or
  squash and stretch, and a beaten baddie changes into its turned picture with a soft
  puff. With reduce motion on, the movement is smaller. Claude cannot draw new poses of
  RJC's pictures, only move and reshape each one, so no animation frames are needed.
- Each wizard's spell is described in the file for development. It will not change once
  the game is finished.
- The wizard names in the file are placeholders. RJC has approved the baddies, but they may
  change after children's feedback in the try-out and the full playtest (Stages 7 and 12).
- Each wizard has their own colours **and** their own shapes (hat, wand or staff, and their
  spell symbol on the hat and robe), so no two wizards differ by colour alone.
- Each level starts with the new wizard saying hello and pointing out the baddies they are
  good at beating.
- Baddies are silly, not scary. Spells turn them into something harmless, and they hop,
  float, or waddle away. The last baddies are bad wizards, who become good when beaten.

### Wizard pictures, built from parts

RJC's idea (Prompt 4): every wizard is built from parts drawn in the same style as the
baddies, like a paper doll. The child designs their own wizard this way, and the twelve
wizards of the times tables are made from the same parts.

- **Layers on one canvas.** The parts are SVG drawings on one shared canvas, so they line
  up when stacked: the body, then the hair, a hat, a wand, and any extras, in a fixed
  order. `assets/art_prompts/wizard_parts/wizard_template.svg` is RJC's `wizard_01.svg`
  split into named layers, with the drawing unchanged. The briefs in that folder describe
  each part, starting with a bald `wizard_base.svg`. RJC made 28 parts in Prompt 5 and the
  half-moon glasses in Prompt 6, and they are in `assets/images/wizard_parts/`. Claude
  stacked each one on `wizard_base.svg`, with and without a hat, and they all line up
  (`assets/art_prompts/wizard_parts/check_parts.png`).
- **The game sets colours, height, and build** (Prompt 7). Each part uses fixed key
  colours, which the game swaps for the child's choices, so one drawing of a hairstyle
  serves every hair colour, and skin tones and robe colours need no pictures at all. The
  game makes a wizard taller, shorter, or broader by stretching the body a little, while
  the head stays the same size. Claude tested both on `wizard_01` in Prompt 4, and they
  looked clean and natural.
- **Skin tone:** about eight swatches, from light to deep, with no names. Every wizard has
  the same friendly face (agreed in Prompt 7).
- **Hair:** short, ponytail, or long, each straight, wavy, or curly (RJC's list), plus two
  puffs (from `wizard_01`), an afro, two plaits, very short hair, a headscarf, and a patka.
  Head coverings take the robe colour.
- **Hair colour:** orange, brown, black, blonde, silver, and grey (RJC's list).
- **Height** (short, regular, tall) and **build** (petite, medium, large), RJC's lists,
  shown as pictures and never named on screen.
- **Robe colour:** the primary colours and black, as RJC suggested. Black is drawn as a
  soft charcoal so the outline still shows. More colours can be added at any time,
  because they need no new pictures.
- **Hat:** six shapes (the bent hat from `wizard_01`, tall, floppy, wide-brimmed, spiral,
  and round), or no hat. The child's hat has the moon from `wizard_01`. Each of the twelve
  wizards has their spell symbol instead.
- **Extras:** a short or long beard (in the hair colour), round, square, or half-moon
  glasses (flat on top, RJC's idea in Prompt 5), a hearing aid, and a wheelchair. They are
  part of the wizard, never a problem to solve. The half-moon glasses have their flat tops
  level with the tops of the eyes: Claude tried them lower, across the eyes, and the wizard
  looked sleepy. All the glasses have clear lenses, so the eyes stay bright (Prompt 6).
- **Spell symbols.** Each of the twelve wizards has one symbol, drawn from their spell
  in `config/characters.toml` (golden sparkles for the 1 times table wizard, a leaf for
  the 3 times table wizard, and so on). The game uses it on the wizard's hat and robe, on
  their tower on the castle map, and as the spell itself in battle.
- **The twelve wizards** have simple temporary pictures for now. Once the wizard designer
  works (Stage 8), RJC makes each of them with it and lists its parts and colours in that
  stage's document. They are then kept in `config/characters.toml`, where RJC can change
  them after children's feedback, and the game builds each wizard from them as it runs,
  just as it builds the child's own wizard (RJC, Prompt 7).
- **Changing the look later.** The magic mirror opens this same designer at any time (see
  "Coming back").
- **Drawn by the game, not by an image tool:** the path across the field, the fireworks
  and glows, the rows of sparks in the help pictures (from one spark picture), the spell
  book's grid, the robe patterns, and the big shield in battle (from RJC's shield
  picture; see "The battle"). The field and map pictures are 16:9, so the game adds a strip
  of plain sky above them to fill this Mac's 16:10 screen.
- **SVG drawings.** pygame's own SVG loader cannot draw the shading in these pictures,
  because it uses clip paths. The game uses a small library, resvg, which draws them
  exactly, taking about 20 milliseconds for each wizard (tested in Prompt 4).

## Charging the shield (learning)

This is where new facts are taught. It follows RJC's design.

- A shield round comes before every battle. The friend says "Let's charge the shield!
  Are you ready?" (RJC's words, Stage 4, Prompt 4), or another way of saying it, and
  pauses for about a second before the first fact.
- A round has **4 shield spells**. Each shield spell is one fact, in three steps:
  1. **See it.** The fact and its answer are shown at the top with their picture:
     `1 × 1 = 1`. The friend says "One times one is one. Now you try!"
  2. **Copy it.** `1 × 1 = ?` appears in the centre, and the child types the answer while
     it is still showing at the top.
  3. **Remember it.** The friend says "Now try it by yourself!" The answer at the top
     disappears, with its picture, and the child answers again.
- If the child slips on step 3, the answer comes back at the top and they copy it again.
  There is never a buzzer, a red cross, or the word "wrong". A copy that doesn't match
  gets "Look at the top. Type the same number."
- A fact seen before the other way round says so after its answer: "Six times seven is
  forty-two. Six times seven is the same as seven times six! Now you try!" Here the fact
  is being taught, so the hint comes straight away. In the wand round, it comes with Help
  (see "Help").
- The shield round has no Help button, because the answer is there to copy. A child who
  waits hears the step's own words once (Query 3), and swapped digits a second time while
  remembering bring the answer back to copy, as a slip does (Query 4).
- Each finished shield spell makes the shield over the castle grow. First a blue spark
  flies from the answer to the shield, and the shield grows when it arrives (RJC, Stage 4,
  Prompt 6; see "A question" below). Even at its smallest,
  the shield covers the castle, the child's wizard at the gate, and the stone spots where
  the other wizards stand, and charging makes it bigger still, out towards the forest and
  the sky, as in the battle (RJC, Stage 4, Prompt 3). When the round is done, the friend
  pauses, then says "You now have a protective shield! Now let's charge your wands!", or
  another way of saying it.
- **Which facts:** up to 2 new facts (4 in the 1 times table level), then facts that needed
  help recently, then facts taught recently, then facts the child knows. Before a mixed
  battle, the spells that are not new facts come from the returning wizard's table.

## Charging the wands (remembering)

This is where facts are practised from memory.

### A round

- A wand round has **6 questions**. Six empty sparks on the wand fill one by one, so the
  child can see how many are left.
- **The same facts again.** Four questions are the facts from the shield round just
  before, in a new order, so the child has little to hold in mind. The other two are the
  new facts from the shield round before that, so each new fact is practised again after
  a gap. If there are not two, facts that need practice fill the gap.
- A wand round has **no new facts**.
- All the wizards in the battle fill their wands together, so there is one row of sparks to
  watch.
- **Every question ends with the child giving the right answer**, with help if needed, so
  every question adds one spark. Facts with bigger answers add the same charge as small
  ones, because every fact matters equally.

### A question

- The fact is written large (`6 × 7`) and spoken by the friend: "Six times seven".
- There is no picture at first, so the child answers from memory. The picture is the first
  step of Help.
- The child answers on a big number pad, laid out like a phone (1, 2, 3 on the top row),
  with "rub out" and a tick to confirm. The typed answer shows large, and the child can
  change it before pressing the tick. Number keys, Backspace, and Enter work too.
- **Swapped digits** (24 for 42) get "2 and 4 are the correct numbers to use, but what
  order should they be in?" (RJC, Stage 4, Prompt 4), or another way of saying it, such
  as "...but which number comes first?" (RJC, Prompt 5): the digits as the child typed
  them, so the answer isn't given away. This does not count as a mistake. The 24 stays in the
  box, paler, to look at, and the next digit typed starts a fresh answer. Swapped digits a
  second time on the same question bring the picture, after a pause, with "Here is a
  picture to help." (Query 4).
- A right answer gets a cheer from the friend ("Well done!", "Brilliant!", "What a
  wizard!", and more) and a soft chime, and one spark on the wand fills. After Help, the
  cheer praises keeping going ("Good try! You got there.", "Well done for keeping
  going!"). Then the friend says the fact with its answer, so the child hears it once
  more, and "Next question." or another way of saying it: "Well done! One times four is
  four. Let's try another one!" (RJC, Stage 4, Prompts 3 and 4). This is the same after
  every finished question in both rounds. After the last question of a round, the friend
  goes on to what comes next instead.
- **The spark you earned** (RJC, Stage 4, Prompt 6). With the chime, a spark leaves the
  answer's box and flies in a gentle arc over the number pad: a gold spark to the next
  empty spark on the wand, or, in the shield round, a blue spark to the shield. The wand's
  spark fills, or the shield grows, only when it arrives, so the child sees their answer
  charge it: one right answer, one spark. It takes under a second and flies while the
  friend cheers, so it adds no waiting, and nothing else moves. With reduce motion on,
  nothing flies, and the wand and the shield change at once.
- Enter means the tick, unless the child has moved round the pad with the keyboard: then
  Enter presses the key with the focus ring.

### Help

There is one Help button. Each press goes one step further, and a mistake moves to the
next step by itself. Help stops as soon as the child gets the answer.

1. **The picture.** Rows of sparks appear: `6 × 7` is six rows of seven. Small gaps after
   every fifth spark and every fifth row show groups of five without counting. The friend
   says "Here is a picture to help. If you need more help, press Help again." (RJC, Stage
   4, Prompt 4, and Query 5). For a fact seen before the other way round, the friend
   gives the turn-around hint here instead of the first sentence: "7 × 11 is the same as
   11 × 7. Do you remember that one? If you need more help, press Help again." So the
   question itself is only the fact, and the hint comes only when it helps (RJC, Stage 4,
   Prompt 4).
2. **Three choices.** Three answers from the same times table replace the number keys (for
   `6 × 7`: 36, 42, and 48). They are never trick answers, such as 24 for 42. The friend
   asks "Which one of these options do you think is the correct answer?" (RJC's words,
   Stage 4, Prompt 4). Pressing one puts it in the answer box, and the tick confirms it,
   as with the number pad. Resting the mouse on a choice, or moving to it with the
   keyboard, says its number straight away.
3. **Please explain.** The friend says "Six times seven means six groups of seven sparks."
   Then: "Let's count up in sevens!" Each row lights up in turn, with its running total
   written beside it, as the friend counts, no faster than about one number a second:
   "Seven... fourteen... twenty-one... twenty-eight... thirty-five... forty-two! Six times
   seven is forty-two." Then `6 × 7 = 42` shows at the top, to copy, and the friend says
   "Now you type it in." Pressing Help again says the explanation again. With reduce
   motion on, the rows light by brightening only.

The Help button says "Help" at every step, so it is easy to recognise for a child who
reads little, and the friend says exactly how to get more help (RJC, Stage 4, Query 5).
"More help" and "Even more help" were tried, but don't fit beside the Help picture at the
larger text sizes.

Help never costs the child anything they can see. The heatmap notes it, so the fact comes
back sooner, later in the same session.

### Choosing an upgrade

- When the wand is full, the child picks one upgrade from three picture buttons: Stronger
  (each spell pops more bubbles), Further (spells reach further), and More often (spells
  are cast more often). Under each picture, three small circles fill as it is chosen in
  the level, so there are no numbers.
- The friend says "Your wand is full! Choose an upgrade." and then stays quiet. If the
  child waits a while (15 seconds), the friend explains the three choices. If they still
  wait (30 seconds), the friend suggests one, chosen least so far, and it glows on and
  off, as Help does, so it stands out (RJC, Stage 4, Prompt 4). Resting the mouse on a
  choice, or moving to it with the keyboard, says what it does. The choices can't be
  chosen until the friend has finished speaking.
- Upgrades apply to all the wizards in the battle and show clearly, but they do not decide
  how the battle goes, because the battle balances itself. They give the child a choice
  and a sense of control.
- Each upgrade can be chosen up to 3 times in a level. When all three are full, the choice
  is skipped. Upgrades start fresh with each new level and wizard.

## Placing the wizard

- The field has a path from the forest on the left to the castle on the right. One magic
  shield covers the castle and the ground in front of it, with every wizard inside (RJC,
  Prompt 6). The child's own wizard stands at the castle gate and does not move.
- The level's wizard waits by the castle. The child clicks one of the round stone
  **spots** inside the shield to place them. A level starts with 3 spots, and from level 3,
  when mixed battles start, there are 4 (agreed in Prompt 7).
- Every spot stays inside the shield even when it is at its smallest, so the battle pauses
  at the same moment wherever the wizard stands, and no spot is a wrong choice. The spots
  are close together, so the choice changes the battle only a little: it gives the child a
  say, and the battle balances itself anyway.
- When a spot is highlighted, a soft glow on the path shows how far the wizard's spells
  will reach. There are no numbers.
- Clicking another spot moves the wizard. Moving is always free. The keyboard can move
  between spots too, and dragging is never required.
- If the child waits a while, the friend lights up a good spot ("Try here!") and a "place
  for me" button appears. The child can never get stuck here.
- In a mixed battle, the returning wizard waits beside the field too, and the child places
  both. "Place for me" places both.
- After the first battle, the wizard stays where they were. The child can move them or
  just press Ready.
- The battle starts only when the child presses Ready.

## The battle

- The battle is like a short film. The child does not need to do anything, and there are
  no questions and no maths on screen.
- A **wave** of baddies walks slowly along the path. Both wizards cast spells by themselves
  at baddies within reach, and their wands run down as they cast. Spells fly out through
  the shield, but baddies cannot get in.
- Each baddie has up to **three bubbles** over its head, and each spell pops one. When the
  last bubble pops, the baddie turns into something silly and hops away. There are no
  health bars and no numbers.
- **A baddie that reaches the shield** bounces off and keeps trying. Each bump shrinks the
  shield a little. It shrinks from the side facing the forest, so it always covers the
  castle, and at its smallest there is still a clear gap between the baddies and the
  nearest wizard.
- **The game draws the shield** at whatever size it needs, with the shape and colours of
  RJC's shield picture and a rim as thick as the characters' outlines. Its tint is a little
  lighter than in the picture, because it covers much of the screen, and the wizards are
  drawn in front of it so they stay bright. See
  `assets/art_prompts/scene/check_shield_layout.png`.
- **When the shield has shrunk close to the wizards,** the battle pauses gently and the
  friend says "We need to charge the shield!" The child charges the shield and the wands
  again. Baddies still on the field stay where they are. When the battle starts again, the
  shield grows back to full size and gently pushes them back.
- Apart from the Pause button, the shield is the only thing that stops a battle. When the
  wands are empty, the wizards stop casting, so baddies reach the shield sooner.
- A battle also ends when every baddie in the wave has been beaten. The next battle brings
  a new wave.
- **Mixed battles:** an earlier kind of baddie walks with the level's baddies, and the
  friend explains: "The gremlins have invited some ogres! Kit has come back to help with
  the ogres!" Each specialist's spells work only on their own kind of baddie, and the
  child's wizard at the gate helps with both. The first battle of a level is never mixed,
  so each level starts with its own baddies. The last battle can be mixed, and is still
  always won, so even the short later levels (two battles) bring back an older table.
- **Balance:** over a battle, the baddies should wear the shield down, but not too
  quickly. After each battle, the next wave changes size: more baddies if the last wave
  was beaten before the shield got low, and fewer if the shield shrank very quickly. A
  battle should last about a minute at normal speed.
- **The last battle of a level** is always won: the shield stops shrinking, no new baddies
  join, and the wizards beat every baddie left. A level is complete when there are no
  baddies left. Then comes the celebration (see "Rewards and progress").
- **Controls:** Pause is always there. Battle speed (slow, normal, or quick) is a setting.
  Skip jumps to the end of the battle. With reduce motion on, the battle uses fewer,
  simpler animations.
- The friend comments now and then ("Hah! The troll turned into a frog!"), but not
  constantly.

## Rewards and progress

- **A level ends with a celebration.** The wizards on the field do a little dance, and the
  castle lights up with fireworks. The fireworks are soft glows that bloom and fade, never
  bright flashes (no more than three a second) and never loud bangs. With reduce motion
  on, the castle simply glows.
- **A new wizard joins** after the celebration. The friend praises the child first, then
  says what comes next, then that help is here (RJC, Stage 4, Prompt 4): "You did it! The
  castle is safe! Wait a moment, it looks like some trolls are coming to attack the
  castle!" Then, after a pause: "Don't worry, Tam is here to help you! Let's get ready to
  defend the castle!" Each part has several ways of saying it.
- **The spell book** is a 12 by 12 times table grid that belongs to the child. Each fact
  lights up as the child gets to know it, and a lit fact never goes out: the book shows the
  best the child has ever reached (RJC, Stage 2, Query 2). Facts not yet known are plain,
  never red or marked as missing. Tapping a fact reads it aloud. The child can open the
  book from the castle map at any time.
- There are no wizard stars, coins, shops, scores, leaderboards, or lives, and no free play
  or replaying of levels.

## How questions are chosen

- Each fact has a place on the child's **heatmap**: new, taught (seen in a shield round),
  learning (answered with help), known (answered without help), or remembered on a later
  day. Turn-around facts (`3 × 4` and `4 × 3`) share one place.
- **Shield rounds:** the first shield spell of a session is a known fact, when there is
  one. Then come up to 2 new facts (4 in the 1 times table level), facts that needed help
  recently, facts taught recently, and known facts.
- **No more than 5 facts are learned at once** (RJC, Stage 2, Query 4). While 5 or more
  facts are still being learned (taught, or needing help last time), no new facts are
  taught, and the shield rounds practise those facts instead. New facts never take the
  number past 5. So that no child is ever stuck, one new fact is taught anyway after 3
  shield rounds in a row with none. This fits the evidence: children learning
  multiplication facts can each take in only a few new facts at a time, about 4 on
  average, and taking in more lowers how many they remember (Burns and others 2016).
  Practice also works best when most of what is practised is already known, about 90%,
  and poorly when under half is (Burns 2004).
- **Wand rounds:** no new facts. The 4 facts from the shield round just before, plus the new
  facts from the shield round before that, or facts that need practice.
- **Mixed battles** bring back the earlier table that needs the most practice, using the
  heatmap. This keeps older tables strong (the 2s while learning the 7s), which also
  prepares children for the mixed questions in the school check. A battle is also mixed
  whenever an earlier table has 2 or more facts still being learned: "Oh no, the trolls
  are coming back! Let's help Tam protect the castle!" (RJC, Stage 2, Query 4).
- Facts come back after longer and longer gaps as they get stronger, and sooner after help
  was used.
- **Weak facts follow the child** into later levels. A child can finish a level without
  knowing every fact, and those facts keep coming back until they are known.
- Look-alike facts, such as `6 × 4 = 24` and `6 × 7 = 42`, are not taught in the same
  shield round or the one after.
- **Answer speed** is recorded privately for every answer given without help, leaving out
  answers that took over 30 seconds (the child may have looked away). Once a fact is known
  and has been answered right without help several times running, a slow average (over 6
  seconds, the school check's pace) brings it back a little sooner, until it is quicker
  (RJC, Stage 2, Query 3). Speed never changes how known a fact is, never locks a level,
  and the child never sees it.
- **How strong each fact is now** is kept privately, separately from the spell book. It
  chooses the facts that need more practice, and the grown-ups area shows it (RJC, Stage
  2, Query 2).

## School check practice

Practice for the multiplication tables check that Year 4 pupils in England take in June.

- It is off by default and turned on in the settings. When it is on, a "Practice room"
  door appears on the castle map.
- It follows the real check's format: 3 practice questions, then 25 questions.
- Pace choices: no timer, then 12 seconds, then 9 seconds, then 6 seconds, as in the real
  check. The child or an adult chooses. Time is shown as a calm, shrinking candle, with no
  ticking sound and no numbers counting down.
- **A practice battle** (RJC, Prompt 7). The child's own wizard is the only wizard, with no
  specialist wizards, and the child chooses which stone spot to stand on. The field, the
  castle, and the shield are the same as in the levels.
- For each question, one baddie walks out of the forest and stops in front of the shield.
  Then the fact, the number pad, and the candle appear. The baddie waits: the candle is the
  only timer, so nothing creeps closer while the child thinks.
- The baddie is the kind from the level that teaches that fact. The 6s level comes before
  the 7s, so `6 × 7` brings a grumpy griffin. If the child has not reached that level yet,
  a baddie they have already met comes instead, so later baddies stay a surprise.
- A right answer casts the spell that beats that baddie (here the child's wizard can cast
  every wizard's spell), and it turns into its silly thing. If the answer is not right, or
  the candle runs out, the baddie bumps the shield gently, shrugs, and wanders back to the
  forest. The shield never shrinks in practice, and there is no "wrong" sound, so nothing
  is lost.
- The field stays still while a question is showing. The spell and the baddie's change
  come after the answer, before the next question, so the movement never pulls attention
  from the fact or uses up the child's time.
- At the end, the child sees "Well done for finishing!" and the facts they answered in
  time, shown as stars, with no score out of 25. The grown-ups area shows the number
  correct and the time taken for each question.
- It never affects the wands, the shield in the levels, rewards, unlocked levels, the
  spell book, or saved progress.

## Settings and grown-ups

- A settings button is in the same corner on every screen, and a speaker button is in the
  same place on every screen. The speaker button repeats what was just said: the
  question, the instruction, or the friend's last words.
- **Settings:** font (Andika or OpenDyslexic), text size, colour theme, separate volumes
  for speech, effects, and music, the friend's voice, words on screen (captions, on to
  start), reduce motion, battle speed, and school check practice on or off. Every change shows and speaks its effect straight away. The magic mirror is here
  too, so the child can change their wizard from any screen.
- **Grown-ups area:** a simple screen, not an account or login. It is behind a 4-digit
  passcode that RJC sets in the tuning file. This only stops children wandering in by
  accident: it is not secure, because anyone who opens the file can read it. It shows each
  child's spell book and school check practice results (the number correct and the time
  for each question), and lets a grown-up manage players, reset progress, and open
  division early. It also shows a private heatmap of how strong each fact is now, with the
  average time of its last 10 answers, so a grown-up can see where a child needs more
  support (RJC, Stage 2, Query 2). Everything stays on this computer.

## Numbers to tune

These values set the game's pace. From Stage 1 they live in `config/tuning.toml`, where
RJC can change them without touching the code. After that, the file holds the live values
and this table only records the starting values.

| What | Starting value |
|---|---|
| Level order | 1, 2, 10, 5, 3, 4, 8, 11, 9, 6, 7, 12 |
| Shield spells in a shield round | 4 |
| New facts in a shield round | 2, or 4 in the 1 times table level |
| Most facts still being learned before new facts pause | 5 |
| Shield rounds without a new fact before one is taught anyway | 3 |
| Questions in a wand round | 6: the 4 shield facts again, plus 2 |
| Mixed battles | from level 3: at least one per level, about one battle in three, never the first |
| Facts still being learned from an earlier table that bring it back | 2 |
| Later wand rounds each new fact needs before a level can end | 2 |
| Facts of the level's table known before moving on | 10 of 12 |
| Most battles in a level, so no child is stuck | 30 |
| Times each upgrade can be chosen in a level | 3 |
| Battle length at normal speed | about 1 minute |
| Baddies in a wave | 6 at first, then between 4 and 10 |
| Stone spots inside the shield | 3, then 4 from level 3 |
| How much each bump shrinks the shield | set in the battle stage |
| Wait before the friend helps with an upgrade or placing | about 15 seconds, then 30 |
| Pause between two things the friend says | 1 second |
| Pause between two sentences | 0.3 seconds |
| Counting up in Help's explanation | 1.25 seconds for each number |
| Pause long enough to be left out of answer speed | 30 seconds |
| School check practice pace steps | no timer, 12, 9, and 6 seconds |
| Division opens | when all 78 facts are remembered on a later day |
| Grown-ups passcode | RJC chooses |

## Division (later)

Division opens once the spell book is full and every fact has been remembered on a later
day. A grown-up can open it sooner from the grown-ups area. The baddies return, for
example: "The baddies are back, and they are trying to divide the sparks into groups! Can
you help us figure out how many groups there are?" The wording will be refined. The
questions use the same pictures the other way round ("42 sparks in rows of 7. How many
rows?"), and missing-number questions (`6 × ? = 42`) connect multiplication and division.

## Suggestions and decisions

Claude's suggestions, and RJC's own ideas marked (RJC).

| Suggestion | Decision |
|---|---|
| Levels in the order English schools teach them | Accepted |
| A trick for each wizard | Rejected in Prompt 1. Facts are learned through repetition, and the explanation counts up |
| Turn-around facts, with the child told about them | Partly accepted. The friend says `3 × 4` is the same as `4 × 3`, but does not count how many facts are already known |
| The animal friend as the child's guide | Accepted |
| Helper wizards from earlier levels | Rejected. An earlier wizard returns only in a mixed battle, for their own baddies |
| Choosing an upgrade | Accepted. The friend helps only if the child waits |
| Spells showing the facts | Rejected. The battle stays separate from the maths |
| The spell book | Accepted |
| A separate warm-up and free play | Rejected. A session's first shield spell is a known fact instead |
| Stopping after any battle | Accepted |
| Wizard stars | Dropped, because the spell book already shows progress |
| One Help button | Accepted |
| Four shield spells, with the wand round repeating their facts (RJC) | Agreed in Prompt 2 |
| Mixed battles with two kinds of baddie (RJC) | Agreed: inside levels, chosen by the heatmap, with one shared wand |
| A celebration at the end of each level (RJC) | Agreed, with gentle fireworks |
| Characters moved by code instead of animation frames | Agreed |
| A speaker button on every screen (RJC, Prompt 3) | Agreed |
| Picture briefs for an image tool (RJC, Prompt 3) | Written for the 24 baddie pictures, which RJC has made |
| Every wizard built from parts in the baddies' style (RJC, Prompt 4) | Agreed. Briefs written for 28 parts, with a layered template made from `wizard_01`. RJC made all 28 in Prompt 5 |
| The game sets colours, height, and build, so each part is drawn once | Agreed in Prompt 7 |
| More hairstyles and head coverings, and skin tones as unnamed swatches | Agreed in Prompt 7 |
| Briefs for the friends, scenery, effects, and buttons (RJC, Prompt 4) | Written: 54 briefs. RJC made them all in Prompt 6 |
| A spell symbol for each wizard, used on the hat, robe, tower, and spell | Accepted: RJC made all twelve in Prompt 6 |
| The path, fireworks, and glows drawn by the game | Proposed in Prompt 4 |
| A folder for each kind of picture (RJC, Prompt 5) | Done: `baddies`, `friends`, `wizard_parts`, `scene`, `effects`, and `icons` (RJC removed `wizards` in Prompt 6) |
| Half-moon glasses (RJC, Prompt 5) | Agreed, with the flat tops level with the tops of the eyes. RJC made them in Prompt 6 |
| Changing the wizard at any time (RJC, Prompt 5) | Agreed: the magic mirror, on the castle map and in the settings. It changes the friend and the names too (Prompt 7) |
| Up to ten animal friends (RJC, Prompt 5) | Agreed: RJC approved all ten and made their pictures |
| Clear lenses for all the glasses | Agreed in Prompt 6, and done |
| One shield over the castle and all the wizards (RJC, Prompt 6) | Agreed. The spots move inside it: 3, then 4 from level 3 (Prompt 7) |
| Mo's spell symbol drawn again, so it does not look like the child's moon | Done by RJC in Prompt 6 |
| Eight design steps, each with "That's me!" and "pick for me" | Agreed in Prompt 7 |
| "Wizard" for everyone, with no gender choice | Agreed in Prompt 7, to check with children |
| The twelve wizards' parts kept in `config/characters.toml` (RJC, Prompt 7) | Agreed. RJC chooses them in Stage 8 |
| A practice battle in school check practice (RJC, Prompt 7) | Agreed: the baddie waits while the candle times, and a miss just wanders off |
| A fact written table first in its own level, either way round later, with a turn-around hint (RJC, Stage 2) | Agreed |
| The spell book never dims, and a private heatmap of current strength and answer times for grown-ups (RJC, Stage 2) | Agreed |
| Answer speed helps choose questions once a fact is known with confidence (RJC, Stage 2) | Agreed |
| No new facts while 5 or more are still being learned, and struggling tables come back (RJC, Stage 2) | Agreed |
| A level waits until its table is known (RJC, Stage 2) | Agreed: 10 of 12 facts known, no more than 5 still being learned, and 30 battles at most |
| The friend's voice: Joelle (Enhanced), and each player can choose another (RJC, Stage 3) | Agreed |
| Lines made when first needed, so text changes and typed names are spoken straight away (RJC, Stage 3) | Agreed |
| Captions on to start, with a setting to turn them off, and the speaker button mouse first (RJC, Stage 3) | Agreed |
| A friend's sound only when it introduces itself: "Meow... I'm a cat!" (RJC, Stage 3) | Agreed |
| The round screen: the fact, then the pad, then the castle, left to right (Stage 4) | Agreed in Stage 4 (Query 1); RJC is checking the pictures |
| One gentle word, and Help glowing on and off, when a child waits on a question (Stage 4) | Agreed in Stage 4 (Query 2) |
| Help's choices and the upgrades spoken when the child rests on them | Proposed in Stage 4 |
| The step's own words, and the answer glowing, for a child who waits in the shield round (Stage 4) | Agreed in Stage 4 (Query 3) |
| Help moving on after swapped digits a second time (Stage 4) | Agreed in Stage 4 (Query 4), to check in playtesting |
| The friend never cut off: new words wait their turn (RJC, Stage 4) | Agreed in Stage 4, Prompt 2 |
| The final audio made with Microsoft Azure, once the script is final (RJC, Stage 4) | Agreed in Stage 4, Prompt 2 |
| A list of things for RJC to playtest at the end of each stage (RJC, Stage 4) | Agreed in Stage 4, Prompt 2 |
| The fact said again after a right answer, then "Next question." (RJC, Stage 4) | Agreed in Stage 4, Prompt 3 |
| The shield, even at its smallest, over the castle and every wizard (RJC, Stage 4) | Agreed in Stage 4, Prompt 3 |
| No answering or choosing while the friend speaks (RJC, Stage 4) | Agreed in Stage 4, Prompt 4. The speaker and pause buttons always work |
| The pause menu's choices waiting for the friend too (RJC, Stage 4) | Agreed in Stage 4, Prompt 6 |
| A spark flying from the answer to the shield or the wand (RJC, Stage 4) | Agreed in Stage 4, Prompt 6, and kept after RJC's playtest (Prompt 7). To try with children who are easily distracted (Stage 7) |
| A pause between messages, and counting no faster than a number a second (RJC, Stage 4) | Agreed in Stage 4, Prompt 4 |
| Several ways of saying praise, never the same twice in a row (RJC, Stage 4) | Agreed in Stage 4, Prompt 4. Instructions keep one way |
| The turn-around hint with Help's first step, not with the question (RJC, Stage 4) | Agreed in Stage 4, Prompt 4 |
| "More help" and "Even more help" on the Help button (RJC, Stage 4) | Didn't fit at the larger text sizes. RJC chose "Help" at every step, with the friend saying "press Help again" (Query 5) |
| At least five ways of saying every line that can vary (RJC, Stage 4) | Agreed in Stage 4, Prompt 5, for RJC to review |
| A list of work put off until later (RJC, Stage 4) | Agreed in Stage 4, Prompt 5: `deferred_work.md` |
| A button to hear a typed name, and change its spelling (RJC, Stage 3) | Agreed. A second spelling for speaking, hidden until the child wants it (Query 10) |
| Full screen, drawn for this Mac's 16:10 screen | Agreed in Prompt 8 |
| "Stop here" in the pause menu too, closing the game after a goodbye | Agreed in Prompt 8 |
| One narrator voice for every friend, with each friend's own sound | Agreed in Prompt 8 |

## Ideas considered and left out

- **Questions during the battle** would be a timer in disguise. RJC agreed. School check
  practice, which is timed anyway, is the one exception: its baddie waits while the
  candle shows the time (Prompt 7).
- **Coins, shops, and prices** would add hidden maths to every choice. RJC agreed.
- **Lives, hearts, castle damage, or "game over"** would punish the children who find maths
  hardest. RJC agreed.
- **Damage numbers and numbered health bars** would add numbers that are not the times
  tables. RJC agreed, and suggested three bubbles over each baddie instead.
- **Aiming spells by hand, placing wizards only by dragging,** or anything else that needs
  quick or precise hands. RJC agreed: the battle should be like a short film.
- **Leaderboards, speed bonuses, and streaks that can be lost** would add competition and
  pressure. RJC agreed.
- **More charge for bigger answers** would make the early tables feel weak. RJC agreed:
  every fact is equally important.
- **Helper wizards** would distract from the level's wizard. Rejected by RJC.
- **Splitting big facts and teaching tricks** (`6 × 7` as `5 × 7` and `1 × 7`). RJC decided
  that children with dyscalculia need each fact committed to long-term memory through
  repetition, and that splitting asks them to hold several numbers in mind. The evidence
  fits this choice. Copy-and-remember practice (cover-copy-compare) and mixing a few new
  facts among known ones (incremental rehearsal) both have good support with children who
  struggle with maths (Joseph and others 2012; Burns 2005). The support for teaching these
  children tricks comes mainly from one small study (Woodward 2006).
- **Showing the facts in the spells** would make the battle too busy. Rejected by RJC.
- **Frame-by-frame animation** would need about five pictures for every one, and Claude
  cannot draw new poses of RJC's art. Each picture is moved by code instead.
- **Mixed battles as a separate mode or as extra levels.** RJC chose to keep them inside the
  normal levels.
- **Wizard looks unlocked as rewards.** Every choice in the wizard designer is open from
  the start. Skin tone, hair, a wheelchair, or a hearing aid must never wait to be earned,
  and locking only the hats would be a shop by another name.
- **A shield for each wizard,** or a small shield at the gate with the placed wizards
  outside it. A small shield has little room to shrink, baddies would walk right past the
  placed wizards, and it would be unclear which shield they should bump. RJC chose one
  shield over the castle and all the wizards (Prompt 6).

## Queries

A new query gets its own heading here, with Claude's recommendation and an RJC line, and
keeps its number until it is settled. Queries 1 to 10 are all settled (see the record
below), and no query is open here. Queries about one stage are in its stage document.

### Record of RJC's answers

These are RJC's words, kept as written. The decisions above come from them.

#### Query 10, answered after Stage 3

Found in Stage 4, Prompt 4: RJC's answer was in the file from the end of Stage 3, and is
recorded here now.

- Query 10, When a typed name sounds wrong. Claude recommended keeping the name as the
  child spells it for everything shown, with a second spelling used only for speaking,
  "say it like this", behind a small button, as `sounds_like` works for the wizards'
  names. RJC: "I agree with your recommendation. But, it should not be displayed by
  default. If the child listens to their name and it sounds wrong to them, the voice over
  can say "Does that sound right? If not, you can change how we say the name by clicking
  on the microphone button, and write a phonetic spelling of the name that sounds right to
  you." The child can then type a second spelling that is used only for speaking, "say it
  like this". This is how `sounds_like` already works for the wizards' names. The second
  spelling sits behind a small "say it like this" button, so the names screen stays
  simple, and the speaker button says the name the new way straight away." (Recorded in
  "First time playing". Stage 8 builds it, and writes the friend's words with the
  child-copy skill: "phonetic spelling" will need plainer words for a child.)

#### Prompt 7

RJC answered every open query in this file.

- Query 1, the game sets colours, height, and build: "I agree with this plan. The player
  should be able to select their own skin tone, hair colour, height and build from a list,
  without having to choose from a limited set of pre-drawn images. The way the svg files
  are stored means that the game can swap colours and stretch the body cleanly, so we can
  keep the number of images to a minimum." (Claude read "from a list" as a row of choices
  shown as pictures of the child's own wizard, as in "First time playing".)
- Query 2, the twelve wizards and `wizard_01`: "For now, we only need placeholders. Once
  the game is working, I will generate combinations of the wizard parts to create the
  twelve wizards, and list them in one of the stage documents. When creating the stage
  documents, please make this one of the steps that I will need to provide the full list of
  12 wizard parts combinations. We can then store these permanently, or add them to the
  `characters.toml` file so that we can make small adjustments if feedback from children
  suggests we need to have different combinations of wizards." (Claude chose
  `config/characters.toml`, for the reason RJC gave: small adjustments after children's
  feedback.)
- Query 3, skin tones and head coverings: "Great idea. Let's just have a variety of skin
  tones and hair styles, without any labels."
- Query 4, eight design steps: "Eight design steps is fine, and the child can change their
  wizard later. The "That's me!" and "Random" buttons are a good idea, so that the child
  can finish at any time." (The "Random" button is the "pick for me" button, with the dice
  picture.)
- Query 5, "Witch" or "wizard": "I agree, let's call everyone a wizard. That sounds fine at
  this stage. If I get feedback from children that we should include witches as well, we
  can consider adding that later."
- Query 7, changing the friend: "I agree. The magic mirror is a great way to let the child
  experiment with different friends and names."
- Query 9, the stone spots inside the shield: "I agree with this approach for now. We will
  also need to consider the best approach for the placement of the wizards and the shield
  when we do the school practice check. My proposal for this part of the game is that the
  player should play by themselves, as the only wizard (no specialist wizards to help out),
  and they can choose which stone to stand on. They will be able to cast any spell that is
  needed to fight against the baddie that is coming towards them. The baddies will be
  determined based on the questions they are asked." (This became the practice battle: see
  "School check practice" and the question session below.)

#### Prompt 8 question session

RJC asked Claude to look through everything before the stage documents are written.

- How should the game fill this Mac's screen? **Full screen.** (The option said it is
  drawn for the 16:10 screen, with a strip of extra sky above the field and map, and that
  "stop here", in the pause menu and after each battle, saves and closes the game.)
- Should all ten friends share one narrator voice? **One voice for all.**

#### Prompt 7 question session

- In school check practice, should the baddie's walk act as the timer? **Baddie waits,
  candle times.**
- What should happen when an answer is wrong, or the candle runs out? **Baddie wanders
  off.**
- Which kind of baddie comes for each question? **Where the fact is taught.**

#### Prompt 6
- On the pictures: "I have now generated all the images needed for the game (although, we
  can always request additional images later if they are needed) and I have placed them in
  the appropriate directories of the assets folder. Please check that everything is there
  that you need for the development as it is currently planned. If there are any missing
  images, please let me know and I will generate them before we finalise the stage
  development." (Claude checked every picture against its brief, and all are there. Mo's
  spell symbol is to be drawn again.)
- On the friends (query 6): RJC changed the six new friends to "approved" in
  `config/characters.toml`, and made all ten pictures.
- On the queries: "In your last response, you mentioned several queries, and I was unable
  to locate them in the Queries section of the `gameplay.md` file. Could you please
  clarify where these queries are located, and provide a summary of the queries that are
  still open? This will help me to ensure that all queries are addressed and resolved."
  (Each query now has its own heading, and keeps its number until it is settled.)
- On the shield: "Finally, I was wondering if the shield will go around the wizards, the
  castle, or both? I have originally envisioned one shield that protects both the castle
  and both wizards at the same time. However, the current shield image looks like each
  wizard will have their own shield. I wonder if this will create issues when the baddie
  crashes into it (e.g. it won't shrink very easily, and it might upset the player that
  the baddies are getting too close to the wizards). Also, it's not clear if a baddie will
  get past the first wizard and shield, and therefore never get to the other shields.
  Please consider the possibility that I proposed, that a single protective shield covers
  all wizards and the castle, and consider if the current scene layout works with this
  intended plan." (This led to one shield over the castle and all the wizards, and to
  query 9.)
- On clear lenses (query 8): "You mentioned to remove the tint from the glasses, and I
  think this is a good idea to remove the tint." (Claude removed the tint from
  `glasses_round.svg` and `glasses_square.svg`.)
- After Claude's reply, in the chat: "Yes, I removed it on purpose. Also, have you checked
  that the half moon glasses have no tint? Finally, I have updated the spell_01 file. I
  will answer your queries next." ("It" is `wizard_01` and the `wizards/` folder. The
  half-moon glasses have no tint, because their lenses have no fill at all. The new
  `spell_01` is three gold sparkles with no band, and no longer looks like the moon.)

#### Prompt 5

- On the wizard parts and the picture folders: "I have generated the pieces of wizard art,
  and placed them in the `assets/` folder. Please check that all pieces are in the folder
  as you expect. If there's anything missing, or if you think it should be organised into
  different subfolders, please move the files into a sensible folder structure." (This
  settled query 5 from Prompt 4. RJC had already moved the baddies into
  `assets/images/baddies/`, so Claude kept that, moved `wizard_01` into
  `assets/images/wizards/`, and added folders for the friends, scenery, effects, and
  buttons.)
- On glasses: "Can we please introduce a new type of glasses, that have semi-circle shapes
  (flat on top)? This will offer a new shape other than just circles and squares."
- On changing the wizard: "Given that players can now design their own wizard, we should
  allow them a menu option to change their wizard's appearance at any time. This will allow
  them to change their wizard's appearance as they wish (e.g. a new hairstyle or a
  different hat)."
- On the friends: "Also, please provide a new list of possible friends that can be chosen.
  I think 4 is a bit too few. Perhaps we can add some more typical friends that children
  are very fond of (e.g. dog). Please suggest up to 10 total friends that can be chosen by
  the player."

#### Prompt 2 answers

1. **How many shield spells in a round?** RJC: "OK, let's try four shield spells first. The only issue with this is that it will take longer to teach all of the facts. It's a delicate balance. One option is to require the shield to charge more often than the wands. That way, we only need to charge the shield sometimes. But, when we charge the wands, it would be good to have a shield charge first, and then the wand charge has the same questions as the shield charge. So they don't need to hold too much in their working memory."
2. **The last battle of each level.** RJC: "Yes, that is right. A level is completed when there are no more baddies left. The last battle of each level should always be won. This will give the child a sense of accomplishment and closure for each level. It may also be helpful to have a small celebration at the end of each level, such as a short animation or sound effect, to reinforce the sense of achievement. For example, all the wizard's on the battlefield could do a little dance, or the castle could light up with fireworks. This will help to keep the child motivated and engaged in the game. Related to this, it may be helpful to have a mode where there are two types of baddies that are coming at the same time. This will allow the child to work towards the school check practice, where they will need to answer questions from different tables quickly and accurately. This will help to prepare them for the real test. So, it would be good to ensure that older tables (e.g. the 2's) are still being retained as the child progresses through the game (e.g. when they're working on the 7's). This will help to ensure that the child is retaining all the multiplication facts, and not just focusing on the new ones. It shouldn't be confusing to the child, so we need to make it clear that the ogres have invited some gremlins to help them, and we need specialist wizards to help us with ogres and gremlins!"
3. **What opens division?** RJC: "I agree with this. Once the spell book is filled, and all facts have been remembered, division can be opened. I would like to have a grown-ups option to open division sooner if needed."
4. **Wizard names and baddies.** RJC: "There's no need for a "colour" and "look" parameters for the wizards (this will be defined by the artwork, and so there's no need to specify them here). I would like to be able to change the names and artwork at different times. The "spell" parameter is good to use as part of the development, but this won't change once the development is finished. The character names might need to change once the development is complete, so it's important to allow that to happen. The baddies are fine, I have approved all of them in the file, but this is subject to possibly change after I receive feedback from children. Please make a note to check this during one of the later stages, where needed, and I will provide this feedback. Please note that the baddie suggestions only have one image. Should these be animated? There's also a proposal for the baddie to change into something else when defeated. This is a good idea, but this will require an additional image for each baddie. Therefore, an extra line is needed in the config file to specify the image of what the baddie changes into when defeated. This will be a separate image, and may need to be animated as well. Please make a note of this for the config file."

#### Prompt 2 question session

- How should shield and wand rounds fit together? **Both, every battle.**
- Where should mixed battles go? **Inside levels.**
- In a mixed battle, how should the wands charge? **One shared wand.**
- Should the baddies be animated? "Option 1 is best. However, if Claude can generate the
  animation frames, then let's go with that as the best option." (Option 1 was one
  picture each, moved by code. Claude cannot draw new poses of RJC's pictures, so Option 1
  stands.)

#### Prompt 1 question session

- When should a shield round come? **Before every wave.**
- How many new facts should one shield round teach? **Up to 2 new.**
- What should end a level? **All new facts practised.**
- Should the 1 times table teach more new facts per shield round? **Up to 6 for the 1s.**
- Where does the child's own wizard stand in battle? "Option 2 is a good idea. That way the
  child's player is the centre of the battle. The specialist wizard can then be placed
  somewhere else. Every time the shield is impacted by a baddie, the shield should shrink a
  little bit. When the shield gets close enough to the player and the specialist wizard,
  the friend says "We need to charge the shield!" and the player goes back to charging the
  shield and their wands for the next battle. Any baddies still on the battlefield remain,
  and when the battle recommences the shield grows in size and pushes any remaining
  baddies back. Overall, there needs to be a balance that the baddies overall reduce the
  shield over time." (Option 2 was: the child's wizard is fixed at the castle gate, casting
  from there.)
- Should a shrinking shield be the only thing that pauses a battle? **Shield only.**
- How many help buttons? **One Help button.**
- On the picture for big facts: "The school check requires children to know every times
  tables within 6 seconds. I really don't think children with dyscalculia will benefit
  from breaking the big number up into smaller parts. Ultimately, they just need to
  memorise the times table, and this can only come through repetition. We need to simply
  get each multiplication committed to long-term memory for children with dyscalculia. I
  think the "explain it to me" section just needs to explain that it's 7 groups of 6
  sparks. Then, count them up in 7s, so in this case, the example will slowly count (and
  light up each row of 7), "7... 14... 21... 28... 35... 42! 6 times 7 is 42."" (Claude
  wrote this as six groups of seven, to match how `6 × 7` is read in this game.)
- Should each wizard still teach a trick? **No tricks.**
- Should wizard stars stay? **Drop the stars.**

#### Notes in the first draft

- On the shield spell: "We cannot expect children to know any times tables before
  starting. I propose that there is a "shield spell" first for protection, and this shield
  spell gives the child the answer to each question. There could be 6 shield spells that
  need to be correctly answered to charge a protective shield. For example, "1 x 1 = 1"
  could be shown at the top of the screen, and the friend could say "1 x 1 = 1. Now you
  try!" and the child is presented with "1 x 1 = ?" near the centre of the screen, and the
  child is expected to answer "1". Then the friend says "Now try it by yourself!" and there
  is no longer a "1 x 1 = 1" hint at the top of the screen (they are expected to remember
  it). The shield spell is a good way to start the game, and it is a good way to introduce
  the child to the game. The shield spell could be used for the first 6 questions, and
  once six questions have been answered correctly, the friend could say "You now have a
  protective shield! Now let's charge your wand!" Then, the child is given questions and
  are expected to answer without any hints. However, if they need a hint, there could be a
  "hint" button. This would be a good way to introduce the child to a new times tables
  that they don't know yet. The hint for the step could offer a multiple choice set of
  options."
- On the split picture: "Does this help children with dyscalculia? They will need to hold
  in memory that 7 = 5 + 2, and then hold in memory that 5x8=40 and 2x8=16, and then add
  40+16=56. This is a lot of memory work for children with dyscalculia. I think it would be
  better to show the picture as 7 rows of 8 sparks, with groups of five marked, and then
  the child can count the sparks in each row and add them together. Please assess what you
  think works best for children with dyscalculia."
- On the wizards and baddies: "A separate ascii file lists the names of the wizards and
  baddies, and their looks and spells. I will then edit the file based on feedback from
  children about the best names for the wizards and the baddies. I will also provide the
  artwork for each wizard, based on feedback from children. Temporary artwork can be
  generated by Claude, to ensure that the game works before the final artwork is ready.
  This should be called `wizard_01.png` (for the 1 times table), `wizard_02.png` (for the 2
  times table), etc. and `baddie_01.png`, `baddie_02.png`, etc. Every time the game
  references a wizard or baddie, it should use the ascii file to get the name and the
  artwork filename."
- On upgrades: "This doesn't really affect the outcome of the battle, but it gives the
  child a choice and a sense of control."

#### Queries from the first draft

1. **What does the child's own wizard do?** RJC: "I agree with this approach, but it might
   be good for the child's character to be more involved in the battle. There shouldn't be
   too much going on in the battle. So, I propose that the child's character does the same
   thing as the level's wizard."
2. **Which wands need charging?** RJC: "I've made changes to the above sections to remove
   the helper wizards. Each wizard should only be used in their own level, and the child
   should not be distracted by helper wizards."
3. **Level order.** RJC: "I agree with this approach."
4. **The wizards and baddies.** RJC: "I think the 1 times table level would be a good
   tutorial, as it introduces the basic concept of multiplication in a simple and
   straightforward way. For now, please generate an ascii file that I can edit with the
   names of the wizards and baddies. Feel free to generate temporary artwork for each
   wizard and baddie, and name the files `wizard_01.png` (to be used for the one times
   tables), `wizard_02.png` (for the two times tables), etc. and `baddie_01.png`,
   `baddie_02.png`, etc. Every time the game references a wizard or baddie, it should use
   the ascii file to get the name and the artwork filename. I will then provide the name
   and artwork for each wizard. Claude can suggest the types of baddies that will be
   included in the game, and I will approve/reject these suggestions. Claude can also
   generate artwork for the baddies."
5. **Is a gender choice needed?** RJC: "I agree, let's avoid gender choices and pronouns.
   The wizard's appearance should be customizable without implying gender."
6. **How are facts spoken?** RJC: "When asked a fact, the child should always here "three
   times four", but perhaps there could be a button that says "Please explain", and the
   friend can show the child that "three times four" is the same thing as three groups of
   four sparks (as an array). If this is a short animation (with voice over), that would
   make it more interactive and engaging for the child. "How many groups of sparks are
   there?" could be asked, and the animation could count each group. Then, the friend
   could ask "How many sparks are in each group?", and the animation could count to four,
   highlighting one spark at a time. Then the friend could say "Well done! Three groups of
   four sparks is the same as three times four!" This would help the child understand the
   concept of multiplication better. While this helps them to get intuition for what
   multiplication is, they also need to be told the answer to this question. So, the
   friend could say "Three groups of four sparks is the same as three times four, which is
   twelve sparks in total!" This would help the child understand the concept of
   multiplication better."
7. **Round length.** RJC: "This sounds like a good starting point. Perhaps we can have an
   ascii file with the relevant settings that I can easily adjust as I playtest the game
   myself and with children. That means that these values can all be adjusted in a single
   place without having to change the code itself. This would make it easier to adjust the
   game very quickly based on feedback from children."
8. **Battle length.** RJC: "This will be tricky to get the balance right, and it needs to
   be dynamic, so that the software considers how quickly the baddies are being defeated,
   and if they are being defeated quickly, then the next wave might contain more baddies.
   We need to find a balance between the protective shield being sometimes impacted by the
   baddies, and the wizards cannot find it too easy to defeat the baddies. We need a
   delicate and dynamic balance to ensure that children are engaged and challenged, but
   not frustrated. The battle length should be dynamic, and the number of baddies in each
   wave should be adjusted based on how quickly the child is defeating them. This will
   ensure that the game remains engaging and challenging for children of different
   abilities."
9. **Upgrades.** RJC: "Upgrades is a great idea, but I don't think the friend should
   suggest one of the upgrades unless the player is taking too long to choose the upgrade.
   The friend could say "You can choose an upgrade for your wand! You can choose to make
   your wand stronger, further, or more often. Which one would you like to choose?" If the
   child still takes too long to choose, then the friend could suggest one of the
   upgrades. This would give the child a sense of control and choice, while also ensuring
   that they are not stuck for too long."
10. **Should spells show the facts?** RJC: "I think this might be a little to busy for the
    child. Let's keep the battle separate from the maths, and not show the facts as rows
    of sparks in battle."
11. **School check practice results.** RJC: "That sounds like a good starting approach, and
    we can test how that works with children. The grown-ups area should show the number of
    correct answers, and the time taken for each question. There could be a grown-ups menu
    item that is hidden behind a passcode. The passcode could be a simple 4 digit number
    that I can set in the ascii settings file. It does not need to be encrypted or secure,
    but it should be a simple check so that children do not wander in by accident."
12. **Is a grown-ups area wanted?** RJC: "Yes, please see my response to Query 11 above.
    The grown-ups area should be a simple screen, not an account or login. It should be
    hidden behind a passcode, and the passcode could be a simple 4 digit number that I can
    set in the ascii settings file. It does not need to be encrypted or secure, but it
    should be a simple check so that children do not wander in by accident."
13. **When does division come?** RJC: "I think we need to focus on the multiplication
    tables first. Once these are mastered and known by heart, then we can introduce
    division. Something like "The baddies are back, and they are trying to divide the
    sparks into groups! Can you help us figure out how many groups there are?" This would
    be a good way to introduce division after the multiplication tables have been
    mastered. We can iterate the wording, but overall, I think this is a good approach. The
    division questions should use the same pictures the other way round, and
    missing-number questions (`3 × ? = 12`) connect the two. That way, the child can see
    the connection between multiplication and division."

### Sources

- Department for Education, national curriculum in England: mathematics programmes of
  study. <https://www.gov.uk/government/publications/national-curriculum-in-england-mathematics-programmes-of-study>
- Joseph, L. M., and others (2012). A meta-analytic review of the cover-copy-compare and
  variations of this self-management procedure. *Psychology in the Schools*, 49(2),
  122–136. <https://doi.org/10.1002/pits.20622>
- Burns, M. K. (2005). Using incremental rehearsal to practice multiplication facts with
  children identified as learning disabled in mathematics computation. *Education and
  Treatment of Children*, 28, 237–249.
- Woodward, J. (2006). Developing automaticity in multiplication facts: integrating
  strategy instruction with timed practice drills. *Learning Disability Quarterly*, 29(4),
  269–289.
- Burns, M. K. (2004). Empirical analysis of drill ratio research: refining the
  instructional level for drill tasks. *Remedial and Special Education*, 25, 167–173.
- Burns, M. K., Zaslofsky, A. F., Maki, K. E., and Kwong, E. (2016). Effect of modifying
  intervention set size with acquisition rate data (single-digit multiplication facts).
  *Assessment for Effective Intervention*, 41(3).
  <https://experts.umn.edu/en/publications/effect-of-modifying-intervention-set-size-with-acquisition-rate-d-3/>

## Prompts

1. I have updated this file and responded to your queries. Please read it and check that you are happy with the changes. If anything in the gameplay plan needs to change, please make the updates. If anything is unclear, please ask further questions. If it helps to run the grill-me skill on this document, please do so, and then we can work through any remaining queries one at a time.
2. I have updated the gameplay plan, filled in the `characters.toml` file, responded to your queries, and added some new suggestions. Please read everything again and check that you are happy with the changes. If anything in the gameplay plan needs to change, please make the updates. If anything is unclear, please ask further questions. If it helps to run the `grill-me` skill on this document, please do so, and then we can work through any remaining queries one at a time.
3. I have responded to the queries in `PLAN.md`. Please read everything again and check that you are happy with the changes. If anything in the gameplay plan needs to change, please make the updates. If anything is unclear, please ask further questions. If it helps to run the `grill-me` skill on this document, please do so, and then we can work through any remaining queries one at a time. Otherwise, make the relevant updates to the `PLAN.md` file and the `gameplay.md` file. I also note that the online version of Claude is able to generate images (and possibly it can draw animations, too). So, if any images need to be generated, please generate ascii text files that describe the images of the baddies (and what they turn into) that I can use as input to the online version of Claude.
4. I have generated all the images for the baddies and what they turn into. These look fantastic, and the art style is great! I've had a great idea, too: The player will need to generate their own witch/wizard using the same art style. So, I propose that we ask the image generation tool to generate each individual piece of hair colour (orange, brown, black, blonde, silver, and possibly grey hair with a beard), hair length (short hair, pony tail, long hair), hair style (straight, curly, wavy), skin tone (fair, white, caucasian, black, asian), height (short, regular, tall), build (petite, medium, large), clothes (a range of colours with different colours. The primary colours together with black are probably best to give an excellent visual difference for the clothes). Then, we can also use these pieces of artwork to generate the twelve wizards. Could you please generate some descriptive text files for the pieces of wizard art? Also, is there anything else that we should generate images for while the style is fresh (e.g. the castle, the protective shield, some sparks, fireworks, etc.)? If there's anything else that we need to generate at this time, please generate these text files as well. I will then use these text files to generate the images.
5. I have generated the pieces of wizard art, and placed them in the `assets/` folder. Please check that all pieces are in the folder as you expect. If there's anything missing, or if you think it should be organised into different subfolders, please move the files into a sensible folder structure. A few extra requests. Can we please introduce a new type of glasses, that have semi-circle shapes (flat on top)? This will offer a new shape other than just circles and squares. Given that players can now design their own wizard, we should allow them a menu option to change their wizard's appearance at any time. This will allow them to change their wizard's appearance as they wish (e.g. a new hairstyle or a different hat). Also, please provide a new list of possible friends that can be chosen. I think 4 is a bit too few. Perhaps we can add some more typical friends that children are very fond of (e.g. dog). Please suggest up to 10 total friends that can be chosen by the player.
6. I have now generated all the images needed for the game (although, we can always request additional images later if they are needed) and I have placed them in the appropriate directories of the assets folder. Please check that everything is there that you need for the development as it is currently planned. If there are any missing images, please let me know and I will generate them before we finalise the stage development. In your last response, you mentioned several queries, and I was unable to locate them in the Queries section of the `gameplay.md` file. Could you please clarify where these queries are located, and provide a summary of the queries that are still open? This will help me to ensure that all queries are addressed and resolved. Finally, I was wondering if the shield will go around the wizards, the castle, or both? I have originally envisioned one shield that protects both the castle and both wizards at the same time. However, the current shield image looks like each wizard will have their own shield. I wonder if this will create issues when the baddie crashes into it (e.g. it won't shrink very easily, and it might upset the player that the baddies are getting too close to the wizards). Also, it's not clear if a baddie will get past the first wizard and shield, and therefore never get to the other shields. Please consider the possibility that I proposed, that a single protective shield covers all wizards and the castle, and consider if the current scene layout works with this intended plan. You mentioned to remove the tint from the glasses, and I think this is a good idea to remove the tint.
7. I have responded to your queries in `gameplay.md`. Please read everything again and check that you are happy with the changes. If anything in the gameplay plan needs to change, please make the updates. If anything is unclear, please ask further questions. If it helps to run the `grill-me` skill on this document, please do so, and then we can work through any remaining queries one at a time. With my responses to these queries, please make the relevant updates to the `PLAN.md` file and the `gameplay.md` file.
8. Please look through everything carefully, and decide if there is anything else that needs to be changed/considered/adjusted before we begin writing the stage development documents and their queries. It's best to make sure as much as possible is settled before we start writing the stage development documents, so that we can avoid having to make changes later. If there is anything else that needs to be changed/considered/adjusted, please make the updates and/or ask further questions. If it helps to run the `grill-me` skill on this document, please do so, and then we can work through any remaining queries one at a time. Are you planning to write the stage development documents one at a time, in case our plan changes based on interim feedback? My plan is to make a new branch for each stage of development, in case we develop a stage and then decide to revert or change it based on feedback.
9. Please create the eight new skills. I have installed the `resvg-py` package. If there's anything else we need to check or clarify before generating the stage 1 document, please do so, or ask further queries. Once everything is clear, please generate the stage 1 document, and then we can work through any queries that arise from it.