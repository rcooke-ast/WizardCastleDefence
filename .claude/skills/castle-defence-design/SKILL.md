---
name: castle-defence-design
description: Design and review Wizard Castle Defence's battles so they stay calm, readable, and fair. Covers the field, the one shield, stone spots and placing wizards, baddies and waves, spells and upgrades, mixed battles, the end-of-level celebration, and the school check practice battle. A battle is never lost, no questions appear during it, strength is shown with pictures instead of numbers, and nothing needs quick hands. Use whenever working on the battle engine, the placing or battle screens, wave sizes, baddie behaviour, spell reach, the shield, or upgrades, even if the request only mentions one small piece such as "make the trolls slower" or "add a spot".
---

# castle-defence-design

Castle defence games usually run on pressure, losing, and number-heavy choices. All three
work against children with dyscalculia, dyslexia, and inattentive ADHD, so this game has
its own version of the genre. The battle is the reward for the maths, not more maths: it
should feel like a short, funny film that the child set up.

## Read first

The rules live in `gameplay.md`: "Decided so far", "Placing the wizard", "The battle",
"Choosing an upgrade", "Rewards and progress", and "School check practice". Starting
values live in `config/tuning.toml` (listed in "Numbers to tune"). Read the current
versions before designing anything, and never hard-code a value that belongs in the
tuning file. If a design needs a gameplay change, raise it as a query for RJC instead of
changing the rules quietly.

## The promises (check every change against these)

1. **A battle is never lost.** No lives, no castle damage, no "game over", and no way to
   fail a level. The last battle of a level is always won.
2. **No maths and no numbers in the battle.** No questions, timers, damage numbers,
   health bars, prices, or scores. The one exception is the practice battle in school
   check practice, where each baddie stops and waits while its question shows.
3. **Nothing needs quick or precise hands.** Spells cast themselves. Placing is a click
   or the keyboard, never only a drag. Pause is always there, and battle speed (slow,
   normal, quick) and Skip are available.
4. **Strength is shown as pictures.** Each baddie has up to three bubbles, and each spell
   pops one. Upgrades show as a visibly stronger, longer, or more frequent spell.
5. **Mistakes never weaken the wizards.** Every completed question adds the same charge,
   so the child who found the round hardest gets the same battle as everyone else.
6. **Baddies are silly, not scary.** Spells turn them into something harmless (a frog, a
   rubber duck), which hops or floats away with a soft puff.

## The shield and the spots

- One shield covers the castle and every wizard. Baddies walk the path from the forest
  and bump its front edge. Each bump shrinks it a little, from the side facing the
  forest, so it always covers the castle.
- When the edge gets close to the nearest wizard, the battle pauses and the friend says
  "We need to charge the shield!" This is the only thing that pauses a battle, apart
  from the Pause button. Baddies still on the field stay, and the shield grows back and
  gently pushes them away when the battle restarts.
- Spells fly out through the shield, but baddies can never get in. At its smallest there
  is still a clear gap between the baddies and the nearest wizard, so no baddie ever
  seems about to reach a wizard.
- The game draws the shield at any size from the shape and colours of
  `assets/images/effects/shield.svg`, with the rim as thick as the characters' outlines.
- Stone spots sit inside the shield even when it is at its smallest, so the battle
  pauses at the same moment wherever the wizard stands. No spot is ever a wrong choice.
  The choice gives the child a say; the battle balances itself anyway.
- Reach is shown as a soft glow on the path, never as a number. After a wait, the friend
  lights a good spot, and "place for me" appears.

## Waves, balance, and mixed battles

- Wave sizes adjust after each battle, so a battle is neither too easy nor too hard, and
  lasts about a minute at normal speed. Prove this with `level-balance`, not by feel.
- Mixed battles bring back an earlier kind of baddie and its wizard. Each specialist's
  spells work only on their own kind, and the child's wizard helps with both. The first
  battle of a level is never mixed.
- The end of a level is a calm celebration: the wizards dance, and the castle glows with
  soft fireworks (no more than three flashes a second, and no loud bangs).

## Keep it calm

- Limit how many things move at once, and keep the friend's comments occasional.
- Honour reduce motion: fewer, smaller, simpler movements (see `motion-design`).
- Tell friends from enemies by shape and side of the screen, not only by colour.

## Build it so it can be tested

Keep the battle rules (movement, casting, bubbles, the shield, waves) as pure logic with
no drawing, a fixed time step, and an injected random number generator. Then
`level-balance` can run thousands of battles without a window, and `pygame-testing` can
check each promise directly.

## When reviewing

Go through the six promises, then the shield and spot rules, and say plainly which hold
and which don't, with a concrete fix for each gap. Related skills: `level-balance`,
`motion-design`, `input-navigation`, `reward-system`, `audio-cues`,
`accessibility-review`, `screen-check`. Follow PEP 8.
