# Prompt file for Wizard Castle Defence software generation -- STAGE 3

**Status:** complete, 24 December 2026 (Prompt 2). The log is
`claude_prompts/logs/WCD_basegame_stage3_log.md`.

**Stage 3 — Voice and words.** Make every word speakable before the screens are built,
so no screen is ever made without narration. By the end of this stage:

- every spoken line is in one script file, with the words shown on screen beside the
  words spoken. RJC can change any line, and the new words are spoken the next time the
  line is needed (Query 1);
- the friend speaks with Joelle (Enhanced), the voice RJC chose, and each player can
  choose another voice in their settings (Query 1);
- names, including the name a child gives their wizard, are spoken whatever they are;
- the speaker button works on every screen, best of all with a mouse, repeating the last
  thing said, and captions show the words, unless a player turns them off (Query 2).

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

**How speech works, after Query 1.** Nothing is recorded by hand. The first time a line is
needed, the Mac's voice makes it (about half a second), and the game keeps the clip, so
it plays at once from then on. A clip is kept under a fingerprint of its voice, speed,
and words, so a changed line, a new name, or another voice is simply made afresh. When
the game starts, it makes any missing clips in the background, so a child rarely waits.
If a clip isn't ready, the caption shows straight away and the words follow when ready.

1. **The voice.** A `[voice]` section in `config/tuning.toml`: the default voice, Joelle
   (Enhanced); the voices a player may choose from; the speaking speed (160 words a
   minute to start); and Daniel to fall back on.
   - Each player's settings keep their own voice, so a player can choose another (the
     settings screen comes in Stage 10).
   - When the game starts, check which voices are on this Mac. A voice that isn't there
     falls back to the next one, with a note in the log file. If no voice works, the game
     carries on with captions only, because sound must never stop a child playing.
   - A tool, `tools/voice_sample.py`, says the same few lines in each voice to choose
     from, so RJC can compare them by ear.

   *Done when:* the tuning file is checked like the other values, the settings keep a
   voice, and tests cover the fall-backs.

2. **The script.** One file, `config/script.toml`, holds every spoken line, grouped by
   screen. RJC can edit the wording there, as they edit the other two files in `config/`.
   - Each line has an id, its words, and the words spoken, when they differ (`6 × 7` is
     shown, and "six times seven" is spoken).
   - Names fill gaps in a line: `{my_wizard}` (the name the child gives their wizard),
     `{my_friend}`, and a level's `{wizard}`, `{baddie}`, and `{baddies}`.
   - The facts and numbers are made by code, not listed by hand, so they are always said
     the same way: every number from 0 to 144, written out in words so every voice says
     them the British way ("one hundred and forty-four"); each question ("six times
     seven"); each answer ("six times seven is forty-two"); and each explanation ("Six
     times seven means six groups of seven sparks.", "Let's count up in sevens!", and the
     running totals).
   - It starts with every line `gameplay.md` already gives, the Stage 1 screens' words,
     and the three lines carried forward from Stage 2: the turn-around hint, a struggling
     table coming back ("Oh no, the trolls are coming back! Let's help Tam protect the
     castle!"), and the friend's goodbye after "Stop here".

   *Done when:* the script loads with clear messages for mistakes (such as a missing
   line, or a gap for a name the game doesn't know), with tests, and every line has
   passed a `child-copy` review, recorded in the log.

3. **Making the clips.** The Mac's `say` command makes each clip as a WAV file in
   `assets/audio/voice/`, which git already ignores, because clips can always be remade.
   - Even out the loudness, so no clip is louder than the rest, and trim the silence at
     each end, so the friend answers promptly.
   - Make clips in the background, without slowing the game, and make a clip that is
     needed now before the rest.
   - A tool, `tools/make_voice.py`, makes every clip ahead of time, and with `--check`
     only reports what is missing.

   *Done when:* tests show that a clip is made once and then kept, that changing a
   line's words or the voice makes a new clip, and that a clip needed now jumps the
   queue. The tool makes every clip on this Mac.

4. **Names.** Any name is spoken: the names in `config/characters.toml`, and names a child
   types (Stage 8), which are never corrected.
   - An optional `sounds_like` line for any character whose name the voice says wrongly,
     such as `sounds_like = "Roe-an"`. The name itself is never changed.
   - When the game starts, the background making includes the lines with the current
     names.

   *Done when:* tests show a renamed wizard, and a typed name, being spoken in a line,
   and `sounds_like` changing only what is said.

5. **Speaking, and captions.** One shared object, the narrator, speaks a line by its id.
   - The friend's own little sound plays as it starts to speak after a quiet moment, but
     not before every sentence in a row. Until the final sounds (Stage 11), each friend's
     little sound is a soft temporary one made in code.
   - A new line stops the one before. Pause stops speech, and "Keep going" does not
     replay it.
   - It remembers the last line, for the speaker button.
   - Captions show by default, in a speech bubble beside the friend, one short line at a
     time, left-aligned, in the theme's font and text size. The bubble stays a moment
     after the friend finishes, for slower readers. A "words on screen" setting turns
     captions off (Query 2).
   - If a clip is missing or sound is off, the caption still shows, for long enough to
     read.

   *Done when:* tests cover speaking, stopping, repeating, captions on and off, a clip
   that isn't ready yet, and sound turned off.

6. **The speaker button.** The speaker button, top left on every screen (already placed in
   Stage 1), repeats the last line whenever it is pressed. The mouse comes first (RJC,
   Query 2):
   - a click anywhere in the top left corner counts, right up to the screen's edges, so
     it is very easy to hit;
   - the button glows softly while the friend is speaking, so the child can see where
     the words come from;
   - pressing it while the friend speaks starts the line again.

   The S key does the same, and so do Tab and Enter, as for every button. The test screen
   and the pause menu speak their words when they open, and the pause menu gets its own
   speaker button. Any later screen gets the button from the shared screen code, so no
   screen can be made without it.

   *Done when:* tests check the corner clicks, the glow, and repeating on both screens,
   and `screen-check` pictures in every font, text size, and colour theme show the button
   and the captions with nothing cut off or overlapping.

7. **The check.** Tests fail if:
   - the code uses a line id that the script doesn't have;
   - a script line can't be filled in for every wizard, baddie, and friend;
   - any of the 144 facts is missing its question, answer, or explanation words, or any
     number from 0 to 144 is missing its words.

   Lines that nothing uses yet give a warning, not a failure, because most screens come
   later. Missing clips are no longer a failure, because the game makes them when
   needed; `tools/make_voice.py --check` lists them instead.

   *Done when:* the check passes, and fails in a test copy with a broken line.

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

No queries are open. A new query gets its own heading here, with Claude's
recommendation and an RJC line, and keeps its number until it is settled. Queries 1 and
2 were settled in Prompt 1, and RJC's Prompt 2 needed no new query (see the record
below).

### Record of RJC's answers

RJC's words, kept as written.

#### Prompt 2

- "Joelle sounds good, and is the closest and clearest child-like voice that I could find.
  It's not perfect, so it would be good to leave open the possibility to have a different
  voice in the future. We don't need to have the animal noise (e.g. the cat 'meowing')
  every time something is spoken, but the noise could be made when the player is selecting
  their friend to reinforce the idea of the animal, and the animal could say "meow... I'm a
  cat!". Also, I've added all files to the git repository. Shall I add all the audio
  assets, as well, or could these change during the development? I presume that I can make
  changes to the `script.toml` file to change the text that is spoken, and the audio will
  be regenerated  from this file. Is that correct? We should avoid committing audio files
  to the repository until we have a final version of the game and the audio files are
  finalised. When a child enters their name, we should make sure that there is a button for
  the child to hear their name as they type it in, so that they can check that it is
  pronounced correctly, and change it if they want to provide a more phonetic way of
  spelling their name. If this is all clear, and nothing else needs to change at this
  point, we can close the stage and generate the stage 4 document. If there is anything
  else that needs to be clarified, please let me know before closing this stage." (What
  changed: a friend's own sound now plays only when it introduces itself, with its word and
  what it is ("Meow... I'm a cat!"), and each friend's word is "says" in
  `config/characters.toml`. Answers: the voice clips should not be added to git, and git
  already ignores them, because they are made on this Mac from `config/script.toml`; but
  the code folder `wizardcastle/speech/` is not audio and still needs adding. Yes, a
  changed line in `config/script.toml` is spoken with its new words the next time the game
  starts and the line comes up, and `python -m tools.make_voice --tidy` deletes the old
  clips. The button to hear a typed name is in `gameplay.md` and Stage 8 of `PLAN.md`; how
  a child changes how it sounds is `gameplay.md` Query 10, needed before Stage 8.)

#### Prompt 1

- Query 1, Which voice, and how fast? "I've just downloaded Joelle (Enhanced) which I think
  works best for the friend. Preferably, we should allow players to choose their preferred
  voice, but I think this is the best one to use as a default. Is it possible to avoid
  pre-recording voices, so that we can change the text as needed and it can be spoken
  immediately? Also, if we need to refer to the child's name in the narration, we will need
  to be able to generate that dynamically." (Joelle (Enhanced) is the default voice, at 160
  words a minute to start, and each player can choose another in their settings. Joelle is
  a US English voice, so numbers are written out in words before they are spoken, and every
  voice says them the British way ("one hundred and forty-four"). Nothing is recorded by
  hand: a line is made by the voice the first time it is needed, in about half a second,
  and kept, so a changed line is spoken straight away with its new words. Names, including
  the name a child gives their wizard, are made the same way. A voice speaking straight
  from the Mac, with no clip at all, was also possible, but it would lose the separate
  speech volume, a clean stop on pause, and the length of each line, which the counting in
  Help needs so each row lights as its number is said.)
- Query 2, Captions, and a key for the speaker button "I agree with the recommendation. I
  think we should have captions on by default, but allow players to turn them off if they
  wish. The S key for repeating the last line is a good idea, but I suspect the main way
  players will interact with the game is through clicking the speaker button with the
  mouse, so let's make sure that functionality is preferentially supported." (Captions show
  by default, with a "words on screen" setting to turn them off. The mouse comes first: a
  click anywhere in the top left corner counts, the button glows while the friend speaks,
  and pressing it again starts the line again. The S key also repeats the last line.)

## Prompts

1. I have responded to your queries. Please read my responses to your queries and ask further questions if you need clarification. Then, please implement all tasks in order. There is no need to pause development between tasks, unless there is a query. If you have a query please pause the development, ask the query in the Queries section, and I will respond.
2. Joelle sounds good, and is the closest and clearest child-like voice that I could find. It's not perfect, so it would be good to leave open the possibility to have a different voice in the future. We don't need to have the animal noise (e.g. the cat 'meowing') every time something is spoken, but the noise could be made when the player is selecting their friend to reinforce the idea of the animal, and the animal could say "meow... I'm a cat!". Also, I've added all files to the git repository. Shall I add all the audio assets, as well, or could these change during the development? I presume that I can make changes to the `script.toml` file to change the text that is spoken, and the audio will be regenerated  from this file. Is that correct? We should avoid committing audio files to the repository until we have a final version of the game and the audio files are finalised. When a child enters their name, we should make sure that there is a button for the child to hear their name as they type it in, so that they can check that it is pronounced correctly, and change it if they want to provide a more phonetic way of spelling their name. If this is all clear, and nothing else needs to change at this point, we can close the stage and generate the stage 4 document. If there is anything else that needs to be clarified, please let me know before closing this stage.