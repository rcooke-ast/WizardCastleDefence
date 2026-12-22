# Wizard Castle Defence — Gameplay

This is the single source of truth for how the game plays. Other documents, including
`PLAN.md` and the stage documents, point here instead of repeating it. When a gameplay
decision changes, it changes here.

**Status:** first draft, 22 December 2026. Only the items under "Decided so far" are
agreed. Everything else is a proposal from Claude for RJC to change. Questions are in the
Queries section at the end.

## The game in a few sentences

Baddies are marching on the castle. The castle's wizards can stop them, but their wands
need charging, and the child charges them by answering times tables questions. Then the
child places the wizards on the field and watches their spells turn the baddies into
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
each level has fewer new facts than the one before. The child is told so: "You already
know 9 of the 7s!"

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

## Charging the wand

This is where most of the learning happens.

### A round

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
often). The friend suggests one based on the last battle, for example: "The trolls are
far away. Shall we make your spells reach further?"

## Placing the wizards

- The field has a path from the forest on the left to the castle on the right, with round
  stone **spots** beside it. A level starts with 3 spots; later levels have up to 6.
- **The team:**
  - **The level's wizard** is the specialist. Only their spells turn this level's
    baddies into silly things, and only their wand needs charging.
  - **Helper wizards** from earlier levels join the team. Their sticky bubble spells
    slow baddies down, giving the specialist more time. Helpers never need charging.
  - **The child's own wizard** stands at the castle gate with a shield spell that baddies
    bounce off (see Query 1).
- **To place a wizard:** click a wizard on the shelf at the bottom, then click a spot.
  Clicking a placed wizard picks it up again. Moving is always free, and there is an Undo
  button. The keyboard can move between spots too. Dragging is never required.
- When a wizard is selected, a soft glow on the path shows how far their spells reach.
  There are no numbers.
- The friend can light up a good spot ("Try here!"), and a "place for me" button places
  everyone. The child can never get stuck here.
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
- **A baddie that reaches the castle** bounces off the shield, sits down, and sulks at the
  gate. Nothing is lost.
- **When the wand runs low,** the battle pauses gently and the wizard asks for help. The
  child charges the wand again and can move the wizards before the battle carries on.
  Sulking baddies are still there, waiting to be beaten.
- **Controls:** Pause is always there. Battle speed (slow, normal, or quick) is a setting.
  Skip finishes the wave straight away. With reduce motion on, the battle uses fewer, simpler
  animations.
- The friend comments now and then ("Look! The troll turned into a frog!"), but not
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
  tables already learned.
- **Turn-around facts** mean fewer new facts in each level, and the child is told so.
- The **animal friend** is the child's guide throughout.
- **Helper wizards** slow baddies down, so earlier wizards stay useful.
- The child **chooses an upgrade** when the wand is full.
- **Spells show the facts** the child just answered.
- The **spell book** turns the heatmap into a times table grid that only ever fills up.
- A **warm-up**, **free play**, and a choice to **stop after each wave**.

## Ideas considered and left out

- **Questions during the battle** would be a timer in disguise.
- **Coins, shops, and prices** would add hidden maths to every choice.
- **Lives, hearts, castle damage, or "game over"** would punish the children who find maths
  hardest.
- **Damage numbers and numbered health bars** would add numbers that are not the times
  tables.
- **Aiming spells by hand, or placing wizards only by dragging,** would depend on precise
  mouse control.
- **Leaderboards, speed bonuses, and streaks that can be lost** would add competition and
  pressure.
- **More charge for bigger answers** would make the early tables feel weak.

## Queries

Each query has Claude's recommendation. RJC's answer goes on the RJC line. We can use the
`grill-me` skill to work through these one at a time.

1. **What does the child's own wizard do?** Recommendation: they stand at the castle gate
   with a shield spell that baddies bounce off, and appear on the charging screen helping
   to fill the wand. This gives them a role without a second wand to charge.

   RJC:

2. **Which wands need charging?** Recommendation: only the level's specialist wizard.
   Helper wizards slow baddies down and never need charging. Charging several wands would
   split the child's attention.

   RJC:

3. **Level order.** Recommendation: the order in the table above, which follows English
   schools and builds each table on earlier ones. The alternative is simply 1 to 12.

   RJC:

4. **The wizards and baddies.** Please add your ideas for the twelve wizards (names, looks,
   spells) and the twelve baddies. Is the 1 times table level a good tutorial?

   RJC:

5. **Is a gender choice needed?** Recommendation: no gender step. The look options cover
   everything, and the friend speaks to the child by their wizard's name or as "you", so
   no pronouns are needed.

   RJC:

6. **How are facts spoken?** The Context says each fact is always said the same way
   ("three groups of four"). Schools also say "three times four". Recommendation: say
   "three times four" when the fact is written, and "three groups of four" when the
   picture is explained. Or should it always be "groups of"?

   RJC:

7. **Round length.** Recommendation: 6 questions a round, with at most two new facts. We
   can adjust this after the first try-out with children.

   RJC:

8. **Battle length.** Recommendation: 3 waves a level, each lasting under about a minute
   at normal speed. Is watching for that long right for the children you have in mind?

   RJC:

9. **Upgrades.** Recommendation: the child picks one upgrade (Stronger, Further, or More
   often) each time the wand is full, with the friend suggesting one. The alternative is
   to apply upgrades automatically, which means one fewer choice.

   RJC:

10. **Should spells show the facts?** Showing each fact as rows of sparks in battle links
    the maths to the magic, but could make the battle busy. Recommendation: try it, and
    keep it only if the first try-out shows it is calm enough.

    RJC:

11. **School check practice results.** Recommendation: the child sees "Well done for
    finishing!" and the facts they answered in time, shown as stars, with no score out of
    25. A grown-up can see the number in the grown-ups area. Are 12, 9, and 6 seconds the
    right steps?

    RJC:

12. **Is a grown-ups area wanted?** Recommendation: yes, for seeing each child's spell
    book, managing players, and resetting progress. It would be a simple screen, not an
    account or login.

    RJC:

13. **When does division come?** Recommendation: after all twelve multiplication levels,
    as the baddies returning. Or should each table's division come straight after its
    multiplication level?

    RJC:

### Source

- Department for Education, national curriculum in England: mathematics programmes of
  study. <https://www.gov.uk/government/publications/national-curriculum-in-england-mathematics-programmes-of-study>
