# Prompt file for Wizard Castle Defence software generation -- STAGE 3

**Stage 3 — Voice and words.** Make every word speakable before the screens are built,
so no screen is ever made without narration. By the end of this stage:

- every spoken line is in one script file, with the words shown on screen beside the
  words spoken;
- every line, number, and fact has a voice clip, made offline with one Mac UK voice;
- a changed name in `config/characters.toml` gets its new clips by itself the next time
  the game starts;
- the speaker button works on every screen, repeating the last thing said, and spoken
  words can be shown as captions;
- a test fails if any line, number, or fact is missing its clip.

The question screens come in Stage 4, so most lines are written and spoken here before
the screen that uses them exists. The Stage 1 test screen and pause menu are the first
screens to speak. The plan for this stage is in `PLAN.md`, "Stage 3 — Voice and words".

RJC creates the Stage 3 branch before any code is written. This document is not committed
yet, so it comes along to the new branch.

## Tasks

Do the tasks in order. Keep the log in `claude_prompts/logs/WCD_basegame_stage3_log.md`.
For each task, it records the date, what was done, the files changed, and the tests run
with their results (see the `stage-workflow` skill). Tests never call the real `say`
command, so they stay fast: a stand-in writes short silent clips instead.

1. **The voice setting.** A `[voice]` section in `config/tuning.toml` names the voice
   and its speaking speed (words a minute), so the voice can be changed, or later
   replaced by recorded voices, without touching any screen.
   - When the game starts, check that the voice is on this Mac. If it isn't, use Daniel,
     and say so in the log file. If no voice works, the game carries on with captions
     only, because sound must never stop a child playing.
   - A small tool, `tools/voice_sample.py`, says the same few lines (a welcome, a
     question, an answer, part of an explanation, a cheer, and three names) in every UK
     voice on this Mac, so RJC can compare them by ear.

   *Done when:* the tuning file is checked like the other values, with tests, and the
   sample tool works with the voices on this Mac.

2. **The script.** One file, `config/script.toml`, holds every spoken line. RJC can edit
   the wording there, as they edit the other two files in `config/`.
   - Each line has an id, the caption (the words shown), and the words spoken, when they
     differ (`6 × 7` is shown, and "six times seven" is spoken).
   - A line that names a character (`{wizard}`, `{friend}`, `{baddie}`, or `{player}`) is
     made whole for each name, so it never sounds stitched together.
   - The facts and numbers are made by code, not listed by hand, so they are always said
     the same way: every number from 0 to 144; each of the 144 questions ("six times
     seven"); each answer ("six times seven is forty-two"); and each explanation ("Six
     times seven means six groups of seven sparks.", "Let's count up in sevens!", and the
     running totals).
   - It starts with every line `gameplay.md` already gives, the Stage 1 screens' words,
     and the three lines carried forward from Stage 2:
     - the turn-around hint, in RJC's words: "6 × 7 is the same as 7 × 6! And you've seen
       that one before! Can you remember it?";
     - a struggling table coming back: "Oh no, the trolls are coming back! Let's help Tam
       protect the castle!", with the table's baddie and wizard;
     - the friend's goodbye after "Stop here".

   *Done when:* the script loads with clear messages for mistakes (such as a missing
   caption, or a name that isn't in `config/characters.toml`), with tests, and every line
   has passed a `child-copy` review, recorded in the log.

3. **Making the clips.** The Mac's `say` command makes each clip as a WAV file in
   `assets/audio/voice/`, which git already ignores, because the clips can always be
   remade.
   - Even out the loudness, so no clip is louder than the rest.
   - Keep a list of the clips: id, file, length, and a fingerprint of the voice, speed,
     and words. Only new or changed lines are remade. The lengths let animations keep
     time with speech later.
   - A tool, `tools/make_voice.py`, makes every missing clip, and with `--check` only
     reports what is missing.

   *Done when:* every clip is made on this Mac, a second run makes none, and changing one
   line's words, or the voice, remakes only what changed. Tests cover all three.

4. **Names.** When the game starts, it compares the names in `config/characters.toml`
   with the list of clips, and makes any that are missing, while a calm picture shows.
   Names a child types (Stage 8) will use the same code.
   - An optional `sounds_like` line for any character whose name the voice says wrongly,
     such as `sounds_like = "Roe-an"`. The name itself is never changed, and a typed name
     is never corrected.

   *Done when:* renaming a wizard in a test copy of the file makes exactly that wizard's
   clips, and nothing else.

5. **Speaking, and captions.** One shared object speaks a line by its id.
   - It plays the friend's own little sound, then the clip, on the speech channel, at
     the speech volume. Until the final sounds (Stage 11), each friend's little sound is a
     soft temporary one made in code, like the Stage 1 sounds.
   - A new line stops the one before. Pause stops speech, and "Keep going" does not
     replay it.
   - It remembers the last line, for the speaker button.
   - If a clip is missing or sound is off, the caption still shows, and the game carries
     on.
   - Captions show the words, short and left-aligned, in the theme's font and text size
     (but see Query 2).

   *Done when:* tests cover speaking, stopping, repeating, a missing clip, and sound
   turned off.

6. **The speaker button.** The speaker button, top left on every screen (already placed in
   Stage 1), repeats the last line whenever it is pressed. A key does the same (Query 2
   suggests which). The test screen and the pause menu speak their words when they open.
   Any later screen gets the button from the shared screen code, so no screen can be
   made without it.

   *Done when:* tests check that the button repeats the last line on both screens, and
   `screen-check` pictures in every font, text size, and colour theme show the button and
   the captions with nothing cut off or overlapping.

7. **The check.** Tests fail if:
   - the code uses a line id that the script doesn't have;
   - a script line, or a name, has no clip;
   - any of the 144 facts is missing its question, answer, or explanation clips, or any
     number from 0 to 144 is missing.

   Lines that nothing uses yet give a warning, not a failure, because most screens come
   later. The clip test reads the list of clips, so it runs without making any sound.

   *Done when:* the check passes on this Mac, and fails in a test copy with one clip
   removed.

8. **Listening, and the end of the stage.** Make a short listening list for RJC (some
   facts, the numbers that are easiest to mishear, such as fifteen and fifty, every name,
   and the explanation for `6 × 7`), and listen to a sample. Then the end-of-stage checks:
   - all tests passing;
   - `screen-check` pictures looked at;
   - an `accessibility-review` of everything spoken or captioned;
   - the log complete, and `PLAN.md` and `gameplay.md` updated for RJC's answers.

## Skills to use for this stage

- `stage-workflow`: how the stage runs (the order, the log, the queries, and no git
  changes).
- `narration-pipeline`: the script, making the clips, names, and the check.
- `audio-cues`: what is spoken and when, the friend's little sounds, and volumes.
- `child-copy`: every line's wording.
- `asset-pipeline`: where the clips live, and loading them safely.
- `settings-profiles`: the speech volume, and a caption setting if Query 2 adds one.
- `input-navigation`: the speaker button and its key.
- `pygame-testing`: tests with a stand-in for `say`.
- `screen-check` and `accessibility-review`: the end-of-stage checks.

## Context

- `CLAUDE.md`: the project, PEP 8, and the git rules.
- `PLAN.md`: "Stage 3 — Voice and words", and the notes above the stages.
- `gameplay.md`, which wins over every other file:
  - "Decided so far" (everything is spoken, the speaker button, one voice for every
    friend, and how facts are said);
  - "First time playing" and "Coming back";
  - "The animal friends" (each friend's little sound);
  - "Charging the shield (learning)" and "Charging the wands (remembering)", including
    "Help", for the lines they quote;
  - "How questions are chosen" (the trolls line);
  - "Settings and grown-ups".
- `config/characters.toml`: the names, and each friend's sound.
- The Stage 1 code this builds on: `wizardcastle/audio.py` (the speech channel and
  volumes), `wizardcastle/sounds.py` (sounds made in code), `wizardcastle/ui/layout.py`
  (`SPEAKER_BUTTON`), `wizardcastle/scenes/` (the test screen, whose speaker button is
  silent until now, and the pause menu), and `wizardcastle/text.py`.
- The Stage 2 log, `claude_prompts/logs/WCD_basegame_stage2_log.md`, for the lines
  carried forward.

## Queries

Each query has Claude's recommendation and an RJC line. A query keeps its number until it
is settled.

### Query 1: Which voice, and how fast?

One Mac UK voice speaks every line (RJC, `gameplay.md` Prompt 8). The UK voices on this
Mac now are Daniel, Eddy, Flo, Grandma, Grandpa, Reed, Rocko, Sandy, and Shelley. Daniel
is the most natural of these. The others are a simpler kind of voice, which sounds more
robotic. Clearer, more natural UK voices can be downloaded for free: System Settings,
Accessibility, Spoken Content, System voice, Manage Voices, then English (United
Kingdom). Each voice there has a play button to hear it first, and the larger "Enhanced"
or "Premium" versions sound the most natural.

Recommendation: start building with Daniel, so nothing waits. If RJC downloads one or two
Enhanced or Premium UK voices, Task 1's sample tool says the same lines in each, and RJC
picks one by ear. Changing the voice later only means remaking the clips, which takes a
few minutes, and needs no other change. Speak a little slower than the Mac's usual speed,
starting at 160 words a minute, and adjust after listening. There would be no speed
setting for the child for now, because the speaker button repeats anything they missed.

RJC: I've just downloaded Joelle (Enhanced) which I think works best for the friend. Preferably, we should allow players to choose their preferred voice, but I think this is the best one to use as a default. Is it possible to avoid pre-recording voices, so that we can change the text as needed and it can be spoken immediately? Also, if we need to refer to the child's name in the narration, we will need to be able to generate that dynamically.

### Query 2: Captions, and a key for the speaker button

The plan asks for captions for every spoken line. Showing them helps a child who is hard
of hearing (the wizards can wear hearing aids, so some players will be), a child playing
in a noisy room, and a child reading along. But extra words on screen can distract a child
with ADHD, and every screen already shows little text.

Recommendation:
- Show captions by default, in a speech bubble beside the friend, one short line at a
  time. The bubble goes when the friend finishes speaking, and comes back when the
  speaker button is pressed.
- Add a "words on screen" setting to turn them off. `gameplay.md`, "Settings and
  grown-ups", would list it.
- On question screens, don't caption the fact itself, because it is already written
  large. The friend's other words are still captioned.
- The S key also repeats the last line, like the speaker button, beside the keys that
  already work (numbers, Backspace, Enter, and Escape for pause).

The alternative is captions always on, with no setting.

RJC: I agree with the recommendation. I think we should have captions on by default, but allow players to turn them off if they wish. The S key for repeating the last line is a good idea, but I suspect the main way players will interact with the game is through clicking the speaker button with the mouse, so let's make sure that functionality is preferentially supported.

### Record of RJC's answers

RJC's words, kept as written.

## Prompts

1. I have responded to your queries. Please read my responses to your queries and ask further questions if you need clarification. Then, please implement all tasks in order. There is no need to pause development between tasks, unless there is a query. If you have a query please pause the development, ask the query in the Queries section, and I will respond.