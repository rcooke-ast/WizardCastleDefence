# Setting up the Claude experience for developing a wizard-themed Castle Defence Times Tables game for children with dyslexia and dyscalculia.

Children are all expected to learn the 1-12 times tables by memory, and there are
many games and software packages that work well for neurotypical individuals.
There are relatively limited resources for children with dyslexia and dyscalculia.
Therefore, the primary, foremost and most important goal of this software development
is to develop a game that is accessible to children with dyslexia and dyscalculia, and that
will help them learn the 1-12 times tables by memory.  The game will be
wizard-themed, and will be designed to be fun and engaging for children.
We are using Claude to assist with development of this software package. This document
outlines the setup for using Claude in this context.

## Tasks

For all tasks, if you have any queries, please write them in the Queries section
below, and I will provide responses to them.

1. Based on your understanding of dyscalculia, dyslexia, and inattentive ADHD,
suggest additional context for the project below that will help Claude to
understand the needs of the target audience and to develop a game that is
accessible and engaging for children with these conditions. For example, you
might suggest that the game should have a simple and intuitive user interface,
use clear and legible fonts, provide audio feedback, and include visual aids
to support learning. There should also be a focus on minimizing distractions
and providing a structured learning environment within the game. The user
should be rewarded for their effort and progress, and there should be no
timed challenges or pressure to perform quickly. The game should also be designed to be
inclusive and welcoming to all children, regardless of their abilities or backgrounds.
Please read further about dyscalculia, dyslexia, and inattentive ADHD from reputable
online sources to provide additional relevant context for the project.

2. Given your understanding of the code to be developed, and the Context provided above,
provide a list of suggested skills to add for Claude. Provide the list in the Skills
section above and include URLs to their locations on GitHub. I have included multiple skills
already as examples. See if you agree with this list of skills.

3. Please consider more deeply if there are additional skills that would be useful for
Claude to have in order to assist with the development of Wizard Castle Defence. If so, please
add them to the Skills section, following the same format as the existing skills.
Really focus on skills that would benefit the development of a game that is accessible
and engaging for children with dyslexia, dyscalculia, and inattentive ADHD. Consider
skills that would help with UI/UX design, game mechanics, feedback systems, and any
other areas that would enhance the learning experience for the target audience. Please
also consider anything else that you think would be beneficial, based on your learning
about the target audience and the context of the project. Please provide a list of any
additional skills you suggest, along with their descriptions and URLs to their locations on GitHub.

4. Before developing Wizard Castle Defence, let's start by drawing up a plan for the stages
of the game development.  Please provide a list of stages, with a brief description
of each stage, and the tasks to be performed in each stage.  The stages should be
designed to be completed in order, and should build upon each other. Each stage will
have its own development document, following the same format as the template provided
in `claude_prompts/WCD_basegame_stageX.md`, where the `X` will be replaced by the stage
number. Each stage will be developed on a separate git branch that RJC will create at
the beginning of each stage. A future task will generate each stage document, but for
now, please generate a short summary of the stage plan, written in a file called PLAN.md
in the parent directory. RJC will edit this to ensure the development plan is clear
and complete. Also, we should make a list of the gameplay. For example, the opening
screen should allow the child to choose their character and their friend (an animal friend,
such as a cat, bat, baby dragon, owl, etc.). The child
can choose the design of their own character (gender, hair colour, clothes),
set their character name, and choose the name of their friend. The general format is a classic Castle Defence game,
I propose that the game should have three separate parts:
   (1) The first part involves charging their wand (they do this by answering times tables questions).
   (2) The second part is them choosing where to place their wizards on the field.
   (3) The third part is to watch a battle between their characters and the oncoming enemy characters.
When the user is playing the game they will be presented with a series of multiplication
(and at a more advanced stage, division) questions, and every correct answer will charge their wand.
Furthermore, one of the stages should allow for playtesting and feedback, that can
ensure the gameplay is accessible and engaging for children with dyslexia, dyscalculia, and inattentive ADHD.
Please suggest alternatives or additions to the gameplay, and any other features that you think would be
beneficial for the game, especially in the context of children with dyslexia, dyscalculia, and inattentive ADHD.
Please provide a list of the stages, with a brief description of each stage, and the tasks to be performed in each stage.
If user input is required as part of the stage design (e.g. specific design decisions, or specific gameplay features),
please indicate this in the stage description. During the next Task, we will generate the stage documents.
For now, based on the above description, please generate a `gameplay.md` document that outlines the gameplay in detail, including the opening screen, character selection, wand charging, wizard placement, and battle mechanics. Please ensure that the gameplay is accessible and engaging for children with dyslexia, dyscalculia, and inattentive ADHD. Include any additional features or mechanics that you think would enhance the learning experience for the target audience. Please ask questions in the Queries section of the `gameplay.md` document and we can iterate about the best gameplay plan. This document will represent all aspects of the gameplay, ensuring that there is only one document that lists the key gameplay attributes.

5. Based on the context provided in this document, and the stage plan provided in `PLAN.md`, please
generate each of the stage documents, following the same format as the template provided in
`claude_prompts/WCD_basegame_stageX.md`, where the `X` will be replaced by the stage number.
Each stage document should include an ordered list of the development tasks to be performed in that stage,
and any relevant context or skills that will be used for that stage. Please ensure that each stage document
is clear and complete, and that it provides enough information for RJC to understand what needs to be done
in that stage. If further context or clarifications are required, please ask teh relevant questions in the
Queries section of the stage document.

## Context

Claude and the user will be working together to develop a wizard-themed times tables
game called Wizard Castle Defence. Claude will assist with code generation, refactoring, and
documentation. This should be a fun and engaging game for children with dyslexia and
dyscalculia to learn the 1-12 times tables by memory. The game will be developed in
Python using the pygame engine.

### Target audience and design philosophy

The primary users are children (roughly ages 6–12) who have **dyscalculia**,
**dyslexia**, and/or **inattentive ADHD**. Many children have more than one of
these together, so the game must work well for overlapping needs. Every design
and implementation decision should be weighed against a single question: *does
this make the game more accessible and more encouraging for these children?*
Accessibility is not a feature to add later — it is the foundation of the project.

The overarching approach follows **Universal Design for Learning (UDL)**:
provide multiple means of *representation* (show the same idea in more than one
way), *engagement* (more than one way to stay motivated), and *action/expression*
(more than one way to answer). Designing for these children benefits all
children, so features should never be gated behind an "accessibility mode".

Expect these needs to overlap. A specific learning difficulty in maths frequently
co-occurs with ADHD, dyslexia, developmental language disorder, and developmental
coordination disorder, which affects movement (SASC 2025). One child may find
numbers, reading, attention, and precise mouse control hard all at once. Around 1 in
4 people have difficulty learning maths and about 6% have dyscalculia (BDA 2025), and
many children have no diagnosis, so the game should never ask for one or assume one.

### Supporting dyscalculia (difficulty with numbers and quantity)

- **Ground numbers in visible quantity.** Pair every abstract number with a
  concrete, consistent visual representation of quantity (e.g. groups of sparks,
  stars, potions, or magic orbs). Multiplication should be shown as
  repeated groups or as rows × columns (an array), so `3 × 4` is seen as three
  groups of four, not just a symbol to memorise.
- **Keep number representations consistent** across the whole game so children
  build stable mental models rather than re-learning each screen.
- **Adaptive difficulty within the zone of proximal development.** Introduce
  facts gradually (easier tables and smaller numbers first), and adjust the
  challenge so the child succeeds often while still being gently stretched.
  Minimise failure; never present a wall of hard problems.
- **Use spaced, cumulative practice** of previously learned facts rather than
  drilling one table in isolation.
- **Reduce working-memory load.** Present one problem at a time, keep the number
  of on-screen options small, and avoid requiring the child to hold several
  numbers in mind at once.
- **Know what is hard.** The most common difficulty in dyscalculia is with the size of
  numbers: naming, ordering, comparing, and estimating quantities (SASC 2025).
  Children may have to count every object to know how many there are (BDA 2025).
- **Make quantities easy to see, not just present.** A large array becomes a counting
  chore (`12 × 12` is 144 objects). Keep objects identical and in straight rows, and mark
  off groups of five. Show the written fact next to the picture so the two are linked
  (WWC 2021). The research also suggests splitting big facts into easier ones, but RJC
  decided against it for this game (see the last point in this section).
- **Teach before expecting recall.** Introduce each new fact with its answer and its
  picture, and mention its turn-around fact (`3 × 4 = 4 × 3`). Practise recall only after
  the child has seen and copied the fact.
- **Keep look-alike facts apart.** Facts that share digits, such as `6 × 4 = 24` and
  `6 × 7 = 42`, can interfere with each other in memory. Avoid introducing them
  together. The evidence is limited (a single-person study, Dotan & Friedmann 2019),
  but this costs nothing to follow.
- **Build towards recall.** Choosing from options is easier than remembering. Offer
  choices as early support, then move to the child giving the answer themselves. Do
  not use trick options.
- **Turn a mistake into teaching.** Show the picture and the explanation, help the child
  fix the answer, then bring the fact back later in the same session.
- **Say each fact the same way every time.** `3 × 4` is always spoken as "three times
  four" and always drawn as three rows of four.
- **RJC's decisions for this game** (see `gameplay.md`, which takes precedence): big facts
  are not split and wizards do not teach tricks. Each fact is committed to memory through
  repetition: the child sees it with its answer, copies it, then remembers it, and
  practises it again over time. The explanation shows the groups of sparks and counts
  them up one row at a time. A question is always spoken as "three times four", and
  "three groups of four" is used only in the explanation.

### Supporting dyslexia (difficulty with reading and text)

- **Minimise reliance on reading.** Prefer icons, imagery, and audio to text.
  Where text is needed, keep it short, simple, and in plain language.
- **Dyslexia-friendly typography** (per the British Dyslexia Association style
  guide): use a clean **sans-serif** font; generous letter spacing (about 35% of the
  average letter width), with word spacing at least 3.5 times the letter spacing; line
  spacing around 1.5×; a large base font size; and **left-aligned** text (never
  justified). Users should be allowed to choose their preferred font from a small set of
  dyslexia-friendly options. The default is Andika, a plain sans-serif designed for
  people learning to read, with OpenDyslexic as an option. Both are in the
  `assets/fonts` folder and are free to use.
- **Audio support.** Provide clear spoken narration/voice-over for instructions,
  numbers, and questions so a child can play without needing to read, and so
  they hear and see facts together (multi-sensory learning).
- **High-contrast but non-dazzling colours.** Avoid pure-white backgrounds
  (prefer cream or a soft pastel), and do not rely on colour alone to convey
  meaning. Avoid red/green combinations, which are hard for colour-vision
  deficiencies.
- **Treat specialist fonts as a choice, not a fix.** A meta-analysis of 15 studies
  found no reliable effect of dyslexia fonts on reading speed or accuracy (Azzarello et
  al. 2026). Some children will still prefer OpenDyslexic, so it is offered as an
  option. Good size and spacing matter whichever font is chosen.
- **Emphasise with bold, size, or a box.** Avoid italics, underlining, and block
  capitals, and keep lines under about 60–70 characters (BDA style guide).
- **Take care with digits as well as letters.** Choose fonts where 6/9 and 1/7 are easy
  to tell apart. Let the child see and change an answer before confirming it. If the
  digits are swapped (21 for 12), invite another look rather than marking it wrong.
- **Never make spelling a barrier.** Offer a list of names, read aloud, for the wizard
  and their friend. Accept any typed name without correcting it.
- **Make speech replayable, and never rely on sound alone.** Give every instruction a
  "hear it again" button and matching text or pictures. Provide separate volume
  controls for speech, effects, and music (Game Accessibility Guidelines).

### Supporting inattentive ADHD (difficulty sustaining attention)

- **Minimise distractions.** Keep each screen calm and uncluttered, with a
  single clear focus. Avoid busy backgrounds, competing animations, or
  unnecessary decorative movement while the child is thinking.
- **Short, structured activities** with clear, predictable steps. Break tasks
  into small, manageable chunks and give one instruction at a time.
- **Frequent, immediate, positive feedback.** Reward effort and progress (not
  just correctness), with encouraging responses to mistakes and no punishment.
  Gamified rewards (such as charging the wizard's wand, e.g. spell power,
  spell frequency, and how much distance the spell can reach) to reinforce sustained engagement.
- **Support flow and re-engagement.** Make it easy to pause and resume, and
  gently redirect attention back to the task rather than penalising a lapse.
- **Know what to expect.** A child may find it hard to finish a task, notice details, or
  follow instructions, and may be easily distracted (CDC 2026). None of this is a lack
  of effort, and the game should never imply that it is.
- **Always answer "where am I?"** Keep a simple picture strip on screen showing the
  four steps (charge the shield, charge the wands, place the wizard, battle), with the
  current one highlighted. Show how many questions are left, never how much time.
- **Reward at the moment of effort.** Children with ADHD are thought to favour small,
  immediate rewards over larger, later ones (PMC5054232). The wand should visibly
  charge after every question, not only when the battle starts.
- **Save after every answer,** so a child can stop at any point and return to exactly
  the same place.
- **Treat a pause as normal.** Nothing bad happens while the child is away or
  daydreaming. One quiet, friendly prompt is enough; do not repeat it.
- **Offer natural stopping points.** At the end of each round, make "stop here" feel as
  welcome as "play again".

### Cross-cutting principles

- **No time pressure.** There are **no timers, no countdowns, and no speed-based
  scoring or challenges.** Children work at their own pace; accuracy and
  confidence matter, not speed. The only exception is the optional school check
  practice mode described below.
- **Simple, intuitive, and forgiving UI.** Large touch/click targets, obvious
  affordances, easy navigation, and the ability to undo or retry. A child should
  rarely feel "stuck" or lost.
- **Multi-sensory feedback.** Combine visual, audio, and (where possible)
  animated feedback so learning is reinforced through more than one channel.
- **Encouraging, low-anxiety tone throughout.** Mistakes are a normal part of
  learning. Framing, language, and imagery should always be warm, patient, and
  supportive.
- **Inclusive and welcoming to all children,** regardless of ability or
  background. Offer configurable options (e.g. sound on/off, font choice,
  colour theme, difficulty) so each child can tailor the experience.
- **Expect maths anxiety.** It commonly occurs alongside a specific learning difficulty
  in maths (SASC 2025). Start each session with facts the child already knows. Avoid
  surprise tests, red crosses, and comparisons with other children.
- **Let every child see themselves in their wizard.** Offer a range of skin tones, hair
  types and head coverings, glasses, hearing aids, and wheelchairs. Do not tie hair or
  clothes to a gender choice.

### Keeping castle defence accessible

Castle defence games usually rely on pressure, losing, and number-heavy choices. All
three work against the principles above, so this game needs its own version of the genre.

- **Keep thinking and action separate.** Ask questions only while the shield and the
  wands are charging, with nothing approaching the castle. An enemy walking closer while a
  question is on screen is a timer in disguise. The battle starts only when the child
  chooses. The one exception is school check practice, which is timed anyway: there, each
  baddie stops and waits while its question is showing (`gameplay.md`).
- **A wrong answer must never weaken the child.** If charge comes only from correct
  answers, the children who find maths hardest get the weakest wand and lose the most.
  Every completed round should give enough charge to make real progress in the battle.
  Extra practice can add range, power, or new spell effects. Mistakes never drain charge.
- **A battle is never lost.** The castle is never destroyed. When the shield has shrunk
  close to the wizards, the friend asks for help ("We need to charge the shield!") and the
  child charges the shield and the wands again. Enemies already beaten stay beaten, so
  every return to the battle starts closer to winning.
- **Put the maths inside the magic.** Primary-school children learned more when maths was
  the main action of a game than when it was a quiz between levels (Habgood & Ainsworth
  2011). For example, `3 × 4` could load three rows of four sparks into the wand, and
  the spell could then fire those same three rows in battle. RJC decided against showing
  the facts in the spells, because it would make the battle too busy (`gameplay.md`).
- **Keep hidden maths out of the strategy.** Avoid prices, hit points, and damage
  numbers. Show power, speed, and range as pictures: a bigger glow, more sparks, a
  longer beam.
- **Offer few choices, all reversible.** Start with about three places and one or two
  kinds of wizard. Moving a wizard is always free, and the animal friend can suggest a
  spot.
- **Place wizards by clicking, not dragging.** Click a wizard, then click a place.
  Dragging can be an extra option but never the only way (WCAG 2.5.7). Make targets at
  least 44 × 44 pixels, and preferably larger.
- **Keep battles short and calm.** The child can pause, slow, or skip a battle at any
  time. Limit how much moves at once and avoid sudden loud sounds. Never flash more than
  three times in a second (WCAG 2.3.1), and aim for no flashing at all.
- **Make enemies silly, not scary.** Spells turn them into frogs or bubbles rather than
  hurting them. Tell friends from enemies by shape and side of the screen, not only by
  colour.

### Gameplay direction so far

These ideas come from RJC. The full gameplay is in `gameplay.md`, which is the single
source of truth for gameplay and takes precedence over this summary.

- **Twelve wizards and twelve kinds of baddie,** one pair for each times table. Baddies
  can be dark wizards, trolls, and other magical beasts. For example, trolls attack in
  the 2 times table level, and one wizard is especially good at beating them.
- **The child helps the wizards.** Answering questions charges the shield, which
  protects the castle and the wizards, and the wands, which power their spells. When the
  shield has shrunk close to the wizards, the friend asks the child to help charge it
  again.
- **Unlocking the next wizard, baddie, and times table is the reason to keep playing.**
  The child is never held back from progressing. The exact unlock rule will be set in
  `gameplay.md`.
- **Answer speed may only help choose questions.** It never locks or unlocks a level and
  is never shown to the child.
- **A "heatmap" of facts for each child** records which facts are strong and which need
  more practice, and the game uses it to choose the next questions. The child never sees
  it as a score.

### School check practice

Year 4 pupils in England take a multiplication tables check in June. It has 25
questions, 6 seconds for each, and no pass mark (GOV.UK 2025). The game offers optional
practice for it:

- It is off by default and turned on in the settings menu. It has a neutral name, such as
  "School check practice", so that speed never looks like the main goal of the game.
- It uses the same 25-question format. The child or adult chooses the pace: no timer
  first, then longer times, then 6 seconds.
- It never affects the wand, rewards, unlocked levels, or saved progress. It is a calm
  practice battle, in which each baddie waits while the candle shows the time
  (`gameplay.md`).

### Technical implications for development

- Build the UI with accessibility settings as first-class, configurable options
  (font, text size, colour theme, audio volume/narration, difficulty pacing).
- Centralise theming (fonts, colours, spacing) so accessible defaults are applied
  consistently and can be adjusted in one place.
- Keep game content (questions, feedback text, audio cues) separated from game
  logic so it is easy to review, adjust, and localise.
- Favour clarity and maintainability over cleverness, in keeping with `CLAUDE.md`.
- The game runs on this computer only (a Mac), using Python 3.13 and pygame-ce 2.5.8.
  There is no browser or Chromebook version.
- Draw all text through one shared helper. pygame has no built-in letter-spacing
  option, so the helper must handle letter spacing, line spacing, and wrapping.
- Bundle every font with the game rather than relying on fonts installed on the
  computer. Check that each one includes `×` and `÷` (the OpenDyslexic files do).
- Keep the rules for wand charge and battle results separate from drawing, so tests can
  check promises such as "a child who gets many answers wrong still wins in the end".

### What the evidence does and does not support

- **Having no timers is our design choice, not a settled research finding.** A major US
  practice guide recommends short timed activities to build fluency and rates the
  evidence as strong (WWC 2021). It limits them to topics already learned, and its
  studies tested whole teaching packages, so the effect of timing alone is unknown. We
  keep the other useful parts (short, regular practice of known facts, accuracy first,
  immediate correction, visible progress) and leave out the clock to avoid adding
  anxiety.
- **Enjoying the game is not proof of learning.** The real test is whether a child
  remembers a fact days later without the picture. Progress tracking and playtesting
  should both check this.
- **Our search found no research on castle defence games for these children.** The advice
  in that section is reasoned from more general findings, so playtesting with real
  children matters most there.

### Sources

- **Azzarello et al. 2026** — meta-analysis of dyslexia fonts, *Annals of Dyslexia*.
  <https://strathprints.strath.ac.uk/97732/>
- **BDA 2025** — British Dyslexia Association, dyscalculia briefing note.
  <https://cdn.bdadyslexia.org.uk/uploads/documents/Dyscalculia-Briefing-Note-May-2025.pdf>
- **BDA style guide** — British Dyslexia Association, older edition hosted by Wigan
  Council (the 2023 edition could not be downloaded).
  <https://www.wigan.gov.uk/Docs/PDF/Business/Professionals/SEN/HEFA/Dyslexia-Style-Guide.pdf>
- **CDC 2026** — signs and symptoms of ADHD.
  <https://www.cdc.gov/adhd/signs-symptoms/index.html>
- **Dotan & Friedmann 2019** — learning similar and dissimilar multiplication facts,
  *Journal of Numerical Cognition* (abstract only).
  <https://jnc.psychopen.eu/index.php/jnc/article/view/5879>
- **Font sources** — [Andika](https://software.sil.org/andika/) and
  [OpenDyslexic](https://opendyslexic.org/). The letter and word spacing figures are the
  BDA's 2018 guide as quoted by
  [Smashing Magazine](https://www.smashingmagazine.com/2021/11/dyslexia-friendly-mode-website/).
- **Game Accessibility Guidelines** — full list.
  <https://gameaccessibilityguidelines.com/full-list/>
- **GOV.UK 2025** — multiplication tables check, information for parents.
  <https://www.gov.uk/government/publications/multiplication-tables-check-information-for-parents>
- **Habgood & Ainsworth 2011** — maths as the core of a game. Read through the summary in
  Cutting & Iacovides 2022, whose own study was with adults.
  <https://eprints.whiterose.ac.uk/189921/>
- **PMC5054232** — study of reward preference in children with ADHD (search extract only).
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC5054232>
- **SASC 2025** — definition of a specific learning difficulty in mathematics.
  <https://www.bdadyslexia.org.uk/dyscalculia/sasc-definition-of-a-specific-learning-difficulty-in-mathematics-2025>
- **WCAG 2.2** — [2.3.1 flashing](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html),
  [2.5.7 dragging](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html),
  [2.5.8 target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).
- **WWC 2021** — What Works Clearinghouse, *Assisting Students Struggling with
  Mathematics*. <https://ies.ed.gov/ncee/WWC/Docs/PracticeGuide/WWC2021006-Math-PG.pdf>

## Skills

Suggested [Claude Code skills](https://docs.claude.com/en/docs/claude-code/skills)
to add for Wizard Castle Defence development. All skills should be prepared according to the
structure: `.claude/skills/<name>/SKILL.md`.

Multiple skills are already included as examples of the expected format. For example:

- **critical-partner** — Constructive-disagreement thinking partner that
  stress-tests ideas rather than affirming them.
  [`.claude/skills/critical-partner/SKILL.md`](https://github.com/rcooke-ast/WizardCastleDefence/blob/main/.claude/skills/critical-partner/SKILL.md)
- **grill-me** — Interviews the user relentlessly about a plan or design until
  reaching shared understanding.
  [`.claude/skills/grill-me/SKILL.md`](https://github.com/rcooke-ast/WizardCastleDefence/blob/main/.claude/skills/grill-me/SKILL.md)

### Review of the existing skills

I agree with the list: all 17 existing skills are worth keeping. They were written for
Time Stables, so they cover accessibility, teaching, and pygame well, but nothing covers
the castle defence game itself. These need more than the renaming already done:

- **reward-system** — the horse-care loop is gone. I have added an outline based on
  charging the wand and unlocking wizards, which needs your fuller gameplay detail.
- **progress-mastery** — add the heatmap of facts for each times table. Its rule on answer
  speed now follows your answer to Query 1 from Prompt 2.
- **maths-pedagogy** — add the newer points from the Context: groups of five, keeping
  look-alike facts apart, and RJC's see, copy, and remember approach (no splitting or
  tricks; see `gameplay.md`).
- **art-assets** and **asset-pipeline** — both describe the manifest, placeholders, and
  licences. Keep those rules in `asset-pipeline` only, and point to it from `art-assets`.

### Suggested skills to add

These custom skills were written in this repository in Prompt 9 of `gameplay.md`. Each
link works once they are pushed.

1. **castle-defence-design** — Design and review levels, baddies, wizard placement, spells,
   and battles so they stay calm, readable, and fair: battles are never lost, questions
   never appear during a battle, strength is shown with pictures instead of numbers, and
   the battle stays free of maths (RJC's decision in `gameplay.md`). This is the biggest gap in the current
   list, because it is the core of the game.
   [`.claude/skills/castle-defence-design/SKILL.md`](https://github.com/rcooke-ast/WizardCastleDefence/blob/main/.claude/skills/castle-defence-design/SKILL.md)

2. **level-balance** — Play each level many times in code, without graphics, using
   simulated children who answer anywhere from almost none to all of the questions
   correctly. Check that every one of them wins in the end, that nobody repeats the
   charging step too often, and that confident children are not bored. "Never lose" is a
   promise across 12 levels that cannot be checked reliably by hand.
   [`.claude/skills/level-balance/SKILL.md`](https://github.com/rcooke-ast/WizardCastleDefence/blob/main/.claude/skills/level-balance/SKILL.md)

3. **screen-check** — Draw each screen to an image without opening a window, then look at
   it in every font, text size, and colour theme, and with colour blindness simulated.
   This catches cut-off text, clutter, and poor contrast, which the tests in
   `pygame-testing` cannot see.
   [`.claude/skills/screen-check/SKILL.md`](https://github.com/rcooke-ast/WizardCastleDefence/blob/main/.claude/skills/screen-check/SKILL.md)

School check practice does not need its own skill. It is a single feature, and the skills
that forbid timers now name it as the only exception.

### Further suggested skills (Prompt 3)

Looking more closely at the children's needs, the existing skills set out good principles
but leave four practical gaps. Nothing covers how the maths is drawn, how a question
screen behaves, how hundreds of spoken clips are made, or how to run playtests with real
children. A fifth skill would keep Claude's working process the same in every stage.

4. **quantity-visuals** — Draw multiplication as pictures the same way everywhere in the
   game. Objects are identical and in straight rows, with groups of five marked. Big facts
   are not split: the explanation counts up one row at a time, with each running total
   beside its row, and the written fact always sits beside the picture. This covers
   how pictures scale up to `12 × 12` without becoming a counting chore, and how division
   will be shown later. `maths-pedagogy` says *what* to show; this skill says *how* to draw
   it. It matters most for dyscalculia, where the picture is often the only way into a
   fact.
   [`.claude/skills/quantity-visuals/SKILL.md`](https://github.com/rcooke-ast/WizardCastleDefence/blob/main/.claude/skills/quantity-visuals/SKILL.md)

5. **question-screen** — The wand-charging question, which is where most of the learning
   happens. It covers both the shield round (see it, copy it, remember it) and the wand
   round (from memory). Each question is shown and spoken, one at a time. The child answers
   on a number pad and can see and change an answer before confirming it. Swapped digits
   get "look again". One Help button gives help in a fixed order, and a mistake moves to
   the next step: the picture, then three choices, then an explanation that counts up to
   the answer, with the fact returning later. Rounds are short, with a visible count of questions left. This keeps
   the screen the same in normal play and in school check practice, and covers the
   feedback a child gets on each answer.
   [`.claude/skills/question-screen/SKILL.md`](https://github.com/rcooke-ast/WizardCastleDefence/blob/main/.claude/skills/question-screen/SKILL.md)

6. **narration-pipeline** — Produce and manage the spoken audio that lets a child play
   without reading. It covers one consistent voice and one fixed way of saying each fact.
   It also covers a script file kept in step with the on-screen text, clips listed in the
   asset manifest, and a check that every instruction, number, and fact has a clip. pygame
   plays audio files but cannot produce speech itself, so every clip must be made in
   advance. The 144 facts alone need hundreds of clips, which is too many to manage by
   hand. `audio-cues` says what should be spoken; this skill covers how to produce it.
   [`.claude/skills/narration-pipeline/SKILL.md`](https://github.com/rcooke-ast/WizardCastleDefence/blob/main/.claude/skills/narration-pipeline/SKILL.md)

7. **playtest-session** — Plan, run, and learn from playtests with real children. It covers
   parental consent and short sessions. It covers what to watch for: where a child hesitates,
   guesses, drifts off, or looks worried. Children give feedback in simple ways, such as
   pointing at faces instead of writing. Notes contain no names, and findings are turned
   into fixes. `playtest-simulation` imagines a child; this skill prepares for real ones,
   and the plan will include a playtesting stage.
   [`.claude/skills/playtest-session/SKILL.md`](https://github.com/rcooke-ast/WizardCastleDefence/blob/main/.claude/skills/playtest-session/SKILL.md)

8. **stage-workflow** — How Claude works within a development stage. Claude reads the
   stage document and `gameplay.md` first, does the tasks in order, and keeps the stage log
   in `claude_prompts/logs/`. Questions go in the stage document's Queries section, and
   gameplay decisions go only in `gameplay.md`. Claude never runs git commands that change
   anything. This keeps every stage consistent with the process set out in this file.
   [`.claude/skills/stage-workflow/SKILL.md`](https://github.com/rcooke-ast/WizardCastleDefence/blob/main/.claude/skills/stage-workflow/SKILL.md)

### Considered but not suggested

- **attention-pacing** — Round length, breaks, and coming back after a pause matter a lot
  for inattentive ADHD. They belong in `castle-defence-design` and `question-screen`,
  where the rounds are designed, so a separate skill would overlap.
- **character-creator** — The creator is built once, so it belongs in a stage rather than
  a skill. `art-assets`, `child-copy`, and `input-navigation` already cover how it should
  look, read, and behave.
- **child-privacy** — The game runs on the computer and stores only progress. Keeping data
  on the device belongs in `settings-profiles`, and keeping playtest notes anonymous
  belongs in `playtest-session`.
- **build-release** — Packaging the game for families and schools. Not needed, because RJC
  confirmed the game is for this computer only (Query 1 from Prompt 3).
- **Anthropic's public skills** — Of those in [anthropics/skills](https://github.com/anthropics/skills),
  only `skill-creator` is relevant, and it is already available. It is designed for
  Prompt 5: it helps write each skill and checks that Claude uses the skill when it
  should.

### Other suggestions

- **Keep an eye on how many skills there are.** Claude reads every skill's description in
  every session, so overlapping skills make it less likely the right one is used. With the
  eight suggested here, the project would have 25. If that feels like too many,
  `stage-workflow` could become a section of `CLAUDE.md`, and `question-screen` could be
  merged into `maths-pedagogy`.

## Queries

This is the section where Claude and RJC can ask questions and clarify any ambiguities in
the tasks to be performed. RJC will answer these questions and provide clarifications.

### Queries from Prompt 1

1. **Can a child lose a battle?** I have written the Context so that they cannot, because
   losing would fall hardest on the children who find maths hardest. Are you happy with
   that?

   RJC (answered in chat, summarised by Claude): Agreed, never lose, but there must be
   motivation to keep playing. See "Gameplay direction so far" in the Context.

2. **Letter spacing.** The Context says "roughly 30–35% of font size" and credits the
   British Dyslexia Association. Their 2018 guide is quoted as saying about 35% of the
   *average letter width*, which is roughly half as wide, with word spacing at least 3.5
   times the letter spacing. Shall I correct this here and in the `theme-tokens` skill?

   RJC: Yes, thanks!

3. **Default font.** Only OpenDyslexic is bundled so far. I suggest adding a plain, openly
   licensed sans-serif such as Andika or Atkinson Hyperlegible as the default, with
   OpenDyslexic as an option. I would check the licence first. Do you agree?

   RJC: I agree, let's have the default font as a plain sans-serif, and OpenDyslexic as an option.

4. **Timed school tests.** Year 4 pupils in England take a times tables check with 6
   seconds per question. I recommend keeping the game free of timers even so. Is
   preparing for that check outside the scope of this game?

   RJC: I think we should prepare for this check, but as an option in the menu. This could be the "ultimate challenge mode"

   RJC (answered in chat, summarised by Claude): Build up to 6 seconds, kept separate with
   a neutral name. See "School check practice" in the Context.

5. **Measuring answer time silently.** A slow answer can mean the child is counting rather
   than remembering. The game could record this privately to choose the next question,
   without showing it. I suggest starting without it, and using correct answers and hints
   instead. Do you agree?

   RJC: Yes, I agree.

6. **Leftover TimeStables text.** The first dyscalculia point in the Context still uses
   horses and horseshoes, Task 6 points to `TimeStables_stageX.md`, and most of the skills
   and asset READMEs still describe Time Stables. Shall I update them all?

   RJC: Yes, please update them all to Wizard Castle Defence.

7. **Missing Task 5.** The Tasks go from 4 to 6, but Prompt 6 asks for Step 5. Was a task
   removed, or should Prompts 6 and 8 be changed?

   RJC: I removed the original Task 5, and have now renumbered stage 6 to stage 5.

### Queries from Prompt 2

1. **Should answer speed decide when a level unlocks?** You suggested secretly measuring
   speed and unlocking the next level once it falls below 6 seconds per question. I agree
   with the heatmap, but I recommend against using speed as the lock:

   - It is a hidden timer. A child could answer everything correctly, see no progress, and
     have no way of knowing why.
   - It measures more than memory. Listening to the question, finding the right key, or
     drifting off for a moment all look like a slow answer. Those are the very
     difficulties this game is meant to support.
   - Some children may never reach 6 seconds, so they could stay on one table for good.

   Instead, I suggest unlocking a level when the child can answer most of its facts
   correctly without the picture or a hint. Facts that are still weak come back in later
   levels. If you want to record speed, it could privately help choose which facts to
   practise, but never hold a child back. This would change your answer to Query 5 above.
   Which would you prefer: no speed at all, speed only for choosing questions, or speed as
   the lock?

   RJC: Speed only for choosing the questions, not as the lock. The child should never be held back from progressing.

2. **When should we discuss the gameplay in detail?** Just before Prompt 4 would help most,
   because `PLAN.md` depends on it. I suggest running the `grill-me` skill at that point.
   It asks one question at a time, with a suggested answer for each. Questions to settle
   include:

   - What order should the levels go in? Starting with 1, 2, 5, and 10 is easier than going
     from 1 to 12.
   - How does the child's own wizard fit with the 12 table wizards?
   - If each level has one special wizard, what does the child choose when placing wizards?
   - How are facts from earlier tables mixed into later levels?

   RJC: I think we should have a dedicated `gameplay.md` document that we can refer to in `PLAN.md`. This will help us to clarify the gameplay and ensure that it is accessible and engaging for children with dyslexia, dyscalculia, and inattentive ADHD. It will also allow all the gameplay decisions to be documented in one place, rather than scattered across multiple documents. We can run the `grill-me` skill on this document to ensure that all questions are answered and that the gameplay is clear and complete. We can answer these questions, and more, in that document.

3. **Prompt numbering.** Now that Task 6 has become Task 5, Prompt 8 points to a step that no
   longer exists, and Prompt 6 would write the stage documents before you review `PLAN.md`
   in Prompt 7. Should Prompt 6 be removed and Prompt 8 changed to Step 5? I have left
   the Prompts section alone because it is yours.

   RJC: I have updated the prompts section, and will build this at each new step.

### Queries from Prompt 3

1. **Which devices should the game run on?** Many primary schools use Chromebooks or
   iPads, which cannot run a pygame program installed on the computer. A tool called
   [pygbag](https://github.com/pygame-web/pygbag) can package a pygame game to run in a web
   browser. It needs the main game loop written in a particular way (using `asyncio`) and
   has limits on audio formats, so this is much easier to decide before any code exists.
   Should the game be for Windows and Mac computers only, or also run in a browser? If it
   should run in a browser, I would add a `build-release` skill.

   RJC: We should only build it on this computer at this stage. I don't intend for it to appear in a browser or a chromebook.

## Prompts

1. Perform Step 1 under Tasks.

2. I have responded to your queries. Please read my responses and if you have further questions, please let me know. Once everything is clear, perform Step 2 under Tasks.

3. Perform Step 3 under Tasks.

4. I have responded to your recent queries, please read my response and ask further questions if anything is unclear. Then, perform Step 4 under Tasks.