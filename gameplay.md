# Wizard Castle Defence — Gameplay

This is the single source of truth for how the game plays. Other documents, including
`PLAN.md` and the stage documents, point here instead of repeating it. When a gameplay
decision changes, it changes here.

**Status:** first draft, 22 December 2026. Only the items under "Decided so far" are
agreed. Everything else is a proposal from Claude for RJC to change. Questions are in the
Queries section at the end.

## The game in a few sentences

Baddies are marching on the castle. The castle's wizards can stop them, but their wands
need charging to shield themselves and to defend the castle. The child charges the wands
by answering times tables questions. Then the
child places the wizard on the field and watches their spells turn the baddies into
frogs, bubbles, and other silly things. Each times table has its own wizard and its own
kind of baddie, so learning a new table brings a new wizard to the team.

## Decided so far

These come from RJC in `claude_prompts/setup.md`.

- Three parts, in order: charge the wand, place the wizards, watch the battle.
- Every correct answer charges the wand. A wand's spells have power, distance, and
  frequency.
- There are twelve good wizards, one for each times table, and twelve kinds of baddie,
  such as dark wizards, trolls, and other magical beasts. For example, trolls attack in
  the 2 times table level, and one wizard is especially good at beating them.
- A battle is never lost. If the baddies are not being beaten, the wizard says "I need to
  charge my wand again, please help me!" and the child goes back to charging.
- Unlocking the next wizard, baddie, and times table is the main reason to keep playing.
  The child is never held back from progressing.
- A heatmap of facts records which facts are strong and which need practice. Answer
  speed may help choose questions, but it never locks a level and the child never sees it.
- The child chooses an animal friend (such as a cat, bat, baby dragon, or owl), designs
  their own wizard, and names both.
- Division comes at a more advanced stage.
- School check practice is optional, off by default, and has a neutral name (see below).
- The game runs on this computer only. There is no browser or Chromebook version.
- The default font is Andika, with OpenDyslexic as an option.

## The core loop

Each level repeats the same three steps until all its baddies are beaten.

1. **Charge the wand.** A short round of questions fills the wand.
2. **Place the wizards.** The child puts the wizards on the field.
3. **Watch the battle.** The wizards cast spells by themselves. When a wand runs low, the
   wizard asks for help, and the loop goes back to step 1. Baddies already beaten stay
   beaten.

A simple picture strip at the top of the screen shows the three steps (a wand, a
wizard's hat, and a castle), with the current step highlighted. The child always knows
where they are.

## First time playing

Each screen asks for one decision. Everything is spoken, and Back always works.

1. **Title screen.** The castle, with the game's name read aloud and one big Play button.
2. **Who is playing?** A picture of each child's wizard, plus a "new player" picture. No
   typing and no reading are needed.
3. **Choose a friend.** Cat, bat, baby dragon, or owl, each with a short sound. The friend
   is the child's guide for the whole game: the friend gives instructions, hints, and
   cheers.
4. **Design your wizard.** One choice at a time, with a live picture: skin tone, hair
   (including head coverings), hair colour, robe colour, hat, and extras (glasses, hearing
   aids, wheelchair). A "pick for me" button is always there. Clothes and hair are not
   tied to a gender choice (see Query 5).
5. **Names.** Pick a name for the wizard and the friend from a spoken list of pictures, or
   type one. Typed names are never corrected.
6. **The story.** Three short spoken pictures: the castle, the baddies, and "the wizards
   need your help". The child can skip this.
7. **First level.** The 1 times table level teaches each step, one at a time.

The child can change their wizard's look and the names later.

## Coming back

- "Welcome back" in the friend's voice, with one big Continue button that returns to
  exactly where the child stopped.
- The **castle map** shows the twelve levels as towers along a path. Finished towers show
  their wizard; the next one glows.
- Every session starts with a **warm-up** of two or three facts the child already knows,
  so the first thing they do is succeed.

## Levels: the twelve wizards and baddies

### Proposed order

The order follows the times tables taught in English schools in Year 2 (2, 5, 10) and
Year 3 (3, 4, 8) (Department for Education, national curriculum for mathematics). Each
later table builds on ones already learned. Because `3 × 4` is the same fact as `4 × 3`,
each level has fewer new facts than the one before. The child is told so:
"Remember, `3 × 4` is the same as `4 × 3`, which you've done before!"

| Level | Table | Wizard's trick (the strategy they teach) | New facts | Already known |
|---|---|---|---|---|
| 1 | 1 | One group of anything is just that thing | 12 | 0 |
| 2 | 2 | Doubles | 11 | 1 |
| 3 | 10 | Count in tens | 10 | 2 |
| 4 | 5 | Half of ten groups | 9 | 3 |
| 5 | 3 | Two groups, then one more group | 8 | 4 |
| 6 | 4 | Double, then double again | 7 | 5 |
| 7 | 8 | Double, double, double | 6 | 6 |
| 8 | 11 | Ten groups, then one more group | 5 | 7 |
| 9 | 9 | Ten groups, then take one group away | 4 | 8 |
| 10 | 6 | Five groups, then one more group | 3 | 9 |
| 11 | 7 | Five groups, then two more groups | 2 | 10 |
| 12 | 12 | Ten groups, then two more groups | 1 | 11 |

There are 78 different facts in all.

### Wizards and baddies

RJC has more detail on these (see Query 4). This draft is only a starting point.

- Each wizard has their own colour **and** their own shape (hat, staff, robe pattern), so
  no two wizards differ by colour alone.
- Each wizard teaches their trick when their level starts, and their spells show it. For
  example, the 9 times table wizard's spell is ten rows of sparks, with one row fading.
- Baddies are silly, not scary. Spells turn them into something harmless, and they hop,
  float, or waddle away. Draft list: puddle slimes, trolls (2 times table), goblins, imps,
  ogres, gremlins, rock golems, bog monsters, storm giants, grumpy griffins, sea serpents,
  and dark wizards last, who become good wizards when beaten.
- A separate ascii file lists the names of the wizards and baddies, and their looks and spells.
  I will then edit the file based on feedback from children about the best names for the
  wizards and the baddies. I will also provide the artwork for each wizard, based on feedback
  from children. Temporary artwork can be generated by Claude, to ensure that the game works
  before the final artwork is ready. This should be called `wizard_01.png` (for the 1 times
  table), `wizard_02.png` (for the 2 times table),  etc. and `baddie_01.png`, `baddie_02.png`, etc.
  Every time the game references a wizard or baddie, it should use the ascii file to get the
  name and the artwork filename.

## Charging the wand

This is where most of the learning happens.

### A round

- We cannot expect children to know any times tables before starting. I propose that there
  is a "shield spell" first for protection, and this shield spell gives the child the answer
  to each question. There could be 6 shield spells that need to be correctly answered to charge a protective shield. For example, "1 x 1 = 1" could be shown at the top of the screen, and the friend could say "1 x 1 = 1. Now you try!" and the child is presented with "1 x 1 = ?" near the centre of the screen, and the child is expected to answer "1". Then the friend says "Now try it by yourself!" and there is no longer a "1 x 1 = 1" hint at the top of the screen (they are expected to remember it). The shield spell is a good way to start the game, and it is a good way to introduce the child to the game. The shield spell could be used for the first 6 questions, and once six questions have been answered correctly, the friend could say "You now have a protective shield! Now let's charge your wand!" Then, the child is given questions and are expected to answer without any hints. However, if they need a hint, there could be a "hint" button. This would be a good way to introduce the child to a new times tables that they don't know yet. The hint for the step could offer a multiple choice set of options.
- A round has **6 questions**. Six empty sparks on the wand fill one by one, so the
  child can see how many are left.
- A round includes at most **two new facts**. The rest are facts the child is learning or
  already knows, so they succeed most of the time.
- **Every question ends with the child giving the right answer**, with help if needed, so
  every question adds one spark. Facts with bigger answers add the same charge as small
  ones, so working on the 2s is as useful as working on the 12s.

### A new fact

The first time a fact appears, it is taught, not tested. The wizard shows the picture,
says the fact, and shows their trick. The child then copies the answer. The fact is asked
properly later in the round.

### A question

- The fact is written large (`3 × 4`) and spoken by the friend: "Three groups of four"
  (see Query 6).
- Beside it is the **picture**: three rows of four sparks, with groups of five marked. For
  big facts the picture is split using the wizard's trick (`7 × 8` as `5 × 8` and `2 × 8`).
  *RJC note:* Does this help children with dyscalculia? They will need to hold in memory that
  7 = 5 + 2, and then hold in memory that 5x8=40 and 2x8=16, and then add 40+16=56. This is a lot of memory work for children with dyscalculia. I think it would be better to show the picture as 7 rows of 8 sparks, with groups of five marked, and then the child can count the sparks in each row and add them together. Please assess what you think works best for children with dyscalculia.
- As a fact gets stronger, the picture fades away. For a fact the child knows well, it is
  hidden behind a "show me" button, so the child answers from memory. Using the button is
  never penalised.

### Answering

- **At first:** three big answer buttons. The choices come from the same times table (for
  `3 × 4`: 8, 12, 16). They are never tricks such as 21 for 12.
- **Later:** a big number pad, laid out like a phone (1, 2, 3 on the top row), with
  "rub out" and a tick to confirm. The typed answer shows large, and the child can change
  it before pressing the tick. Number keys, Backspace, and Enter work too.
- **Swapped digits** (21 for 12) get "Those are the right numbers! Look at the order."
  This does not count as a mistake.

### After a mistake

Help comes in the same three steps every time, and stops as soon as the child gets it.

1. **Look together.** The picture appears (or is highlighted) and the child tries again.
2. **Use the trick.** The wizard's trick is shown step by step, and the child tries again.
3. **See the answer.** The answer is shown and spoken, and the child enters it.

The fact comes back later in the same session. There is never a buzzer, a red cross, or
the word "wrong".

### Choosing an upgrade

When the wand is full, the child picks one upgrade from three picture buttons: Stronger
(bigger spells), Further (spells reach further), and More often (spells are cast more
often). This doesn't really affect the outcome of the battle, but it gives the child a choice and a sense of control.

## Placing the wizards

- The field has a path from the forest on the left to the castle on the right, with round
  stone **spots** beside it. A level starts with 3 spots; later levels have up to 6.
- **The team:**
  - **The level's wizard** is the specialist. Only their spells turn this level's
    baddies into silly things, and only their wand needs charging.
  - **The child's own wizard** also stands at the castle gate with a shield glow around them that baddies
    bounce off (see Query 1).
- **To place a wizard:** click a wizard on the shelf at the bottom, then click a spot.
  Clicking a placed wizard picks it up again. Moving is always free, and there is an Undo
  button. The keyboard can move between spots too. Dragging is never required.
- When a wizard is selected, a soft glow on the path shows how far their spells reach.
  There are no numbers.
- If the player takes too long to decide where to put their wizard, the friend can light up a good spot ("Try here!"), and a "place for me" button places. The child can never get stuck here.
- The battle starts only when the child presses Ready.

## The battle

- A **wave** of 6 to 10 baddies walks slowly along the path. Wizards cast spells by
  themselves at baddies within reach. The child does not need to do anything.
- **Spells show the facts.** Each spell from the specialist is one of the facts the child
  just answered, drawn as its rows of sparks, with the written fact beside it. The child
  sees their own answers do the work (see Query 10).
- A baddie that has been hit enough turns into something silly and hops away. Baddies have
  no health bars and no numbers. Each one has a few small grumpy clouds over its head
  (never more than three) that pop as it is hit.
- **A baddie that reaches the castle** bounces off the shield charm that the player has prepared, the baddies continue to try to walk into the shield and they get bounced back again and again. Nothing is lost.
- **When the wand or shield runs low,** the battle pauses gently and the wizard asks for help. Something like "We need to charge the protective shield again!". The
  child charges the protective shield, or their wand again and can move the wizards before the battle carries on.
  Any remaining baddies are still there, waiting to be beaten.
- **Controls:** Pause is always there. Battle speed (slow, normal, or quick) is a setting.
  Skip finishes the wave straight away. With reduce motion on, the battle uses fewer, simpler
  animations.
- The friend comments now and then ("Hah! The troll turned into a frog!"), but not
  constantly.
- **Length:** each wave lasts under about a minute at normal speed, and a level has 3
  waves (see Query 8).
- After each wave, the child can choose "stop here" or "keep going". Both are welcome,
  and progress is already saved.

## Rewards and progress

- **A new wizard joins** at the end of each level, with a calm celebration. The next baddie
  is shown in a friendly way: "Next time, goblins are coming!"
- **The spell book** is a 12 by 12 times table grid that belongs to the child. Each fact
  lights up as the child gets to know it. Facts not yet known are plain, never red or
  marked as missing. Tapping a fact reads it aloud. The child can open the book from the
  castle map at any time.
- **Wizard stars:** each wizard earns up to three stars as the child gets to know that
  wizard's table without the picture. Stars are a celebration only and are never needed
  to progress.
- **Free play:** the child can replay any unlocked level or practise with any unlocked
  wizard.
- There are no coins, shops, scores, leaderboards, or lives.

## How questions are chosen

- Each fact has a place on the child's **heatmap**: new, learning, known with the picture,
  known without the picture, or remembered on a later day. Turn-around facts (`3 × 4` and
  `4 × 3`) share one place.
- Most questions in a round are facts the child knows, a few are being learned, and at
  most two are new.
- Facts come back after longer and longer gaps as they get stronger, and sooner after a
  mistake.
- **Weak facts follow the child** into later levels. A child can finish a level without
  knowing every fact, and those facts keep coming back until they are known.
- Look-alike facts, such as `6 × 4 = 24` and `6 × 7 = 42`, are not introduced together.
- Answer speed may be recorded privately to help choose questions. It never locks a level,
  and long pauses are ignored.

## School check practice

Practice for the multiplication tables check that Year 4 pupils in England take in June.

- It is off by default and turned on in the settings. When it is on, a "Practice room"
  door appears on the castle map.
- It follows the real check's format: 3 practice questions, then 25 questions.
- Pace choices: no timer, then 12 seconds, then 9 seconds, then 6 seconds, as in the real
  check. The child or an adult chooses. Time is shown as a calm, shrinking candle, with no
  ticking sound and no numbers counting down.
- It never affects the wand, rewards, unlocked levels, spell book, or saved progress.
- What the child sees at the end is still to be decided (see Query 11).

## Settings and grown-ups

- A settings button is in the same corner on every screen.
- **Settings:** font (Andika or OpenDyslexic), text size, colour theme, separate volumes
  for speech, effects, and music, reduce motion, battle speed, and school check practice
  on or off. Every change shows and speaks its effect straight away.
- **Grown-ups area** (see Query 12): each child's spell book, managing players, and
  resetting progress, with a simple check so children do not wander in by accident.

## Division (later)

Proposed for after all twelve multiplication levels. The baddies return, and the
questions use the same pictures the other way round: "12 sparks in rows of 4. How many
rows?" Missing-number questions (`3 × ? = 12`) connect the two. See Query 13.

## What is new compared with RJC's outline

These ideas are Claude's suggestions, collected here so they are easy to accept or
reject.

- Each wizard teaches a **trick**, and the levels are ordered so that each trick builds on
  tables already learned. Accepted by RJC.
- **Turn-around facts** mean fewer new facts in each level, and the child is told so. Partially accepted by RJC. The child can be told that `3 × 4` is the same as `4 × 3`, but they do not need to be told "you know 3 of these facts already!".
- The **animal friend** is the child's guide throughout. Accepted by RJC.
- **Helper wizards** slow baddies down, so earlier wizards stay useful. Rejected by RJC. Each wizard should only be used by their own level, and the child should not be distracted by helper wizards.
- The child **chooses an upgrade** when the wand is full. Accepted by RJC.
- **Spells show the facts** the child just answered. Accepted by RJC.
- The **spell book** turns the heatmap into a times table grid that only ever fills up. Accepted by RJC.
- A **warm-up**, **free play**, and a choice to **stop after each wave**. Rejected by RJC. This should be all built into the main game loop, and not a separate warm-up or free play mode. The child should be able to stop after each wave, but there should not be a separate warm-up or free play mode. There should be a separate "school check practice" mode.

## Ideas considered and left out

- **Questions during the battle** would be a timer in disguise. **RJC:** I agree. There should be no questions during the battle.
- **Coins, shops, and prices** would add hidden maths to every choice. **RJC:** I agree.
- **Lives, hearts, castle damage, or "game over"** would punish the children who find maths
  hardest. **RJC:** I agree.
- **Damage numbers and numbered health bars** would add numbers that are not the times
  tables. **RJC:** I agree, no damage numbers are needed, but we could have three bubbles above the baddies head, and each spell pops one of these bubbles.
- **Aiming spells by hand, or placing wizards only by dragging,** would depend on precise
  mouse control. **RJC:** I agree, we should avoid anything that requires dexterity. The battle should be like a short video of the battle.
- **Leaderboards, speed bonuses, and streaks that can be lost** would add competition and
  pressure. **RJC:** I agree, we should avoid these things.
- **More charge for bigger answers** would make the early tables feel weak. **RJC:** I agree, all tables should be given equal merit/weight. Each question is the same importance, and they all need to be known.

## Queries

Each query has Claude's recommendation. RJC's answer goes on the RJC line. We can use the
`grill-me` skill to work through these one at a time.

1. **What does the child's own wizard do?** Recommendation: they stand at the castle gate
   with a shield spell that baddies bounce off, and appear on the charging screen helping
   to fill the wand. This gives them a role without a second wand to charge.

   RJC: I agree with this approach, but it might be good for the child's character to be more involved in the battle. There shouldn't be too much going on in the battle. So, I propose that the child's character does the same thing as the level's wizard.

2. **Which wands need charging?** Recommendation: only the level's specialist wizard.
   Helper wizards slow baddies down and never need charging. Charging several wands would
   split the child's attention.

   RJC: I've made changes to the above sections to remove the helper wizards. Each wizard should only be used in their own level, and the child should not be distracted by helper wizards.

3. **Level order.** Recommendation: the order in the table above, which follows English
   schools and builds each table on earlier ones. The alternative is simply 1 to 12.

   RJC: I agree with this approach.

4. **The wizards and baddies.** Please add your ideas for the twelve wizards (names, looks,
   spells) and the twelve baddies. Is the 1 times table level a good tutorial?

   RJC: I think the 1 times table level would be a good tutorial, as it introduces the basic concept of multiplication in a simple and straightforward way. For now, please generate an ascii file that I can edit with the names of the wizards and baddies. Feel free to generate temporary artwork for each wizard and baddie, and name the files `wizard_01.png` (to be used for the one times tables), `wizard_02.png` (for the two times tables), etc. and `baddie_01.png`, `baddie_02.png`, etc. Every time the game references a wizard or baddie, it should use the ascii file to get the name and the artwork filename. I will then provide the name and artwork for each wizard. Claude can suggest the types of baddies that will be included in the game, and I will approve/reject these suggestions. Claude can also generate artwork for the baddies.

5. **Is a gender choice needed?** Recommendation: no gender step. The look options cover
   everything, and the friend speaks to the child by their wizard's name or as "you", so
   no pronouns are needed.

   RJC: I agree, let's avoid gender choices and pronouns. The wizard's appearance should be customizable without implying gender.

6. **How are facts spoken?** The Context says each fact is always said the same way
   ("three groups of four"). Schools also say "three times four". Recommendation: say
   "three times four" when the fact is written, and "three groups of four" when the
   picture is explained. Or should it always be "groups of"?

   RJC: When asked a fact, the child should always here "three times four", but perhaps there could be a button that says "Please explain", and the friend can show the child that "three times four" is the same thing as three groups of four sparks (as an array). If this is a short animation (with voice over), that would make it more interactive and engaging for the child. "How many groups of sparks are there?" could be asked, and the animation could count each group. Then, the friend could ask "How many sparks are in each group?", and the animation could count to four, highlighting one spark at a time. Then the friend could say "Well done! Three groups of four sparks is the same as three times four!" This would help the child understand the concept of multiplication better. While this helps them to get intuition for what multiplication is, they also need to be told the answer to this question. So, the friend could say "Three groups of four sparks is the same as three times four, which is twelve sparks in total!" This would help the child understand the concept of multiplication better.

7. **Round length.** Recommendation: 6 questions a round, with at most two new facts. We
   can adjust this after the first try-out with children.

   RJC: This sounds like a good starting point. Perhaps we can have an ascii file with the relevant settings that I can easily adjust as I playtest the game myself and with children. That means that these values can all be adjusted in a single place without having to change the code itself. This would make it easier to adjust the game very quickly based on feedback from children.

8. **Battle length.** Recommendation: 3 waves a level, each lasting under about a minute
   at normal speed. Is watching for that long right for the children you have in mind?

   RJC: This will be tricky to get the balance right, and it needs to be dynamic, so that the software considers how quickly the baddies are being defeated, and if they are being defeated quickly, then the next wave might contain more baddies. We need to find a balance between the protective shield being sometimes impacted by the baddies, and the wizards cannot find it too easy to defeat the baddies. We need a delicate and dynamic balance to ensure that children are engaged and challenged, but not frustrated. The battle length should be dynamic, and the number of baddies in each wave should be adjusted based on how quickly the child is defeating them. This will ensure that the game remains engaging and challenging for children of different abilities.

9. **Upgrades.** Recommendation: the child picks one upgrade (Stronger, Further, or More
   often) each time the wand is full, with the friend suggesting one. The alternative is
   to apply upgrades automatically, which means one fewer choice.

   RJC: Upgrades is a great idea, but I don't think the friend should suggest one of the upgrades unless the player is taking too long to choose the upgrade. The friend could say "You can choose an upgrade for your wand! You can choose to make your wand stronger, further, or more often. Which one would you like to choose?" If the child still takes too long to choose, then the friend could suggest one of the upgrades. This would give the child a sense of control and choice, while also ensuring that they are not stuck for too long.

10. **Should spells show the facts?** Showing each fact as rows of sparks in battle links
    the maths to the magic, but could make the battle busy. Recommendation: try it, and
    keep it only if the first try-out shows it is calm enough.

    RJC: I think this might be a little to busy for the child. Let's keep the battle separate from the maths, and not show the facts as rows of sparks in battle.

11. **School check practice results.** Recommendation: the child sees "Well done for
    finishing!" and the facts they answered in time, shown as stars, with no score out of
    25. A grown-up can see the number in the grown-ups area. Are 12, 9, and 6 seconds the
    right steps?

    RJC: That sounds like a good starting approach, and we can test how that works with children. The grown-ups area should show the number of correct answers, and the time taken for each question. There could be a grown-ups menu item that is hidden behind a passcode. The passcode could be a simple 4 digit number that I can set in the ascii settings file. It does not need to be encrypted or secure, but it should be a simple check so that children do not wander in by accident.

12. **Is a grown-ups area wanted?** Recommendation: yes, for seeing each child's spell
    book, managing players, and resetting progress. It would be a simple screen, not an
    account or login.

    RJC: Yes, please see my response to Query 11 above. The grown-ups area should be a simple screen, not an account or login. It should be hidden behind a passcode, and the passcode could be a simple 4 digit number that I can set in the ascii settings file. It does not need to be encrypted or secure, but it should be a simple check so that children do not wander in by accident.

13. **When does division come?** Recommendation: after all twelve multiplication levels,
    as the baddies returning. Or should each table's division come straight after its
    multiplication level?

    RJC: I think we need to focus on the multiplication tables first. Once these are mastered and known by heart, then we can introduce division. Something like "The baddies are back, and they are trying to divide the sparks into groups! Can you help us figure out how many groups there are?" This would be a good way to introduce division after the multiplication tables have been mastered. We can iterate the wording, but overall, I think this is a good approach. The division questions should use the same pictures the other way round, and missing-number questions (`3 × ? = 12`) connect the two. That way, the child can see the connection between multiplication and division.

### Source

- Department for Education, national curriculum in England: mathematics programmes of
  study. <https://www.gov.uk/government/publications/national-curriculum-in-england-mathematics-programmes-of-study>

## Prompts

1. I have updated this file and responded to your queries. Please read it and check that you are happy with the changes. If anything in the gameplay plan needs to change, please make the updates. If anything is unclear, please ask further questions. If it helps to run the grill-me skill on this document, please do so, and then we can work through any remaining queries one at a time.