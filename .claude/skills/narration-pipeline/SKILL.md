---
name: narration-pipeline
description: Produce and manage Wizard Castle Defence's spoken audio offline with the Mac's own voice (Joelle (Enhanced) to start). Covers the script file of every spoken line (config/script.toml), kept in step with the on-screen words; one fixed way of saying each fact and number; clips made by the Mac's `say` command the first time they are needed and kept, so changed lines, renamed characters, and typed names are spoken straight away; the narrator, captions, and the speaker button; and the check that every line used exists and every fact and number has its words. Use whenever adding or changing any spoken line, caption, name, or voice, or when a screen needs narration, even for a single new sentence.
---

# narration-pipeline

Children who find reading hard play this game by listening, so every word must be
spoken, and spoken the same way each time. pygame plays audio but cannot speak, so the
Mac's voice makes each clip. `audio-cues` says what is spoken and when; this skill covers
how the clips are made and kept in step. The code is in `wizardcastle/speech/`, built in
Stage 3 (see its stage document and log).

## One voice

One voice speaks for every friend (RJC, Prompt 8): Joelle (Enhanced) to start, chosen by
RJC (Stage 3, Query 1), with Daniel to fall back on. Each player can choose another voice
in their settings. The voice and its speaking speed are in the `[voice]` section of
`config/tuning.toml`, never in the code, so the voice can be changed, or replaced by
recorded voices later, without touching any screen.

A friend's own sound plays only when the friend introduces itself, not every time it
speaks: "Meow... I'm a cat!" (RJC, Stage 3, Prompt 2). Use `narrator.introduce(friend)`.
Each friend's word ("Meow") is `says` in `config/characters.toml`.

## The script

- Every spoken line is in `config/script.toml`, which RJC edits. Each line has an id (the
  name in square brackets, such as `[shield.start]`), its words, which show as the
  caption, and "spoken" when the voice should say something different.
- Gaps such as `{wizard}` or `{my_wizard}` are filled with names when the line is spoken.
  The gaps are listed in `wizardcastle/speech/script.py` (`GAPS`). A new gap needs adding
  there, and to the fillings in `wizardcastle/speech/names.py`.
- Lines are spoken whole, never stitched from fragments, because each filled-in line gets
  its own clip.
- Show on-screen words from the script too (`app.script.line(id).words`), so the words
  shown and the words spoken cannot drift apart.
- Check every line with `child-copy` before adding it.

## Facts and numbers are always said the same way

They are made by code in `wizardcastle/speech/numbers.py` and `script.py`, never written
in the script:
- A question: "six times seven". An answer: "Six times seven is forty-two." Captions show
  digits: `6 × 7 = 42`.
- The explanation: "Six times seven means six groups of seven sparks.", "Let's count up in
  sevens!", then each running total as its own clip ("Seven...", "Fourteen...", up to
  "Forty-two!"), so each row can light up as it is said (see `quantity-visuals`), then
  the answer.
- Every number from 0 to 144 is written out in words before it is spoken, the British
  way ("one hundred and forty-four"), whichever voice speaks.
- The sign `×` is always spoken as "times".

## Making the clips

- Nothing is recorded by hand (RJC, Stage 3, Query 1). The `ClipMaker` in
  `wizardcastle/speech/voice.py` makes a clip with `say` the first time it is needed,
  in about half a second, and keeps it in `assets/audio/voice/` under a fingerprint of
  the voice, speed, and words. A changed line or another voice simply gets a new clip.
- The words go to `say` through its input, never on its command line, with square
  brackets removed, so a name a child types is only ever spoken.
- Each clip's silence is trimmed and its loudness evened out.
- When the game starts, it makes missing clips in background threads, without slowing
  the game. If a clip isn't ready, the caption shows at once and the words follow.
- `tools/make_voice.py` makes every clip ahead of time, `--check` counts what is missing,
  and `--tidy` deletes clips no line needs now. `tools/voice_sample.py` makes samples and
  a listening list.
- Never commit voice clips to git while the game is being made (RJC, Stage 3, Prompt 2).
  The folder is ignored, and can be emptied at any time.

## Names

Any name is spoken: the names in `config/characters.toml`, and names a child types, which
are never corrected. A wizard's name or a friend's kind that the voice says wrongly gets
a `sounds_like` spelling, which changes only what is said. A speaker button beside a
typed name lets the child hear it (RJC, Stage 3, Prompt 2); how a child changes how it
sounds is `gameplay.md` Query 10.

## The narrator, captions, and the speaker button

- Speak through `app.narrator`: `say_line(id, **gaps)`, `say(*speeches)`, and
  `introduce(friend)`. A screen that already shows the words passes
  `show_caption=False`, so they never show twice.
- Captions show in a speech bubble beside the friend, unless a player turns them off. With
  no sound, they always show, for long enough to read.
- Every screen gets its speaker button from `Scene.speaker_button()`. The S key does the
  same, except on a screen that takes letters (`uses_letter_keys`).

## Check

Tests fail if:
- the code uses a line id that the script doesn't have;
- a line can't be filled for every wizard, baddie, and friend;
- any of the 144 facts is missing its question, answer, or explanation words, or any
  number from 0 to 144 is missing.

Lines not used yet give one warning. Tests never use the real voice: `tests/conftest.py`
sets a pretend voice that makes silent clips. Listen to new clips, or ask RJC to,
especially facts, numbers, and names.

Related skills: `audio-cues`, `child-copy`, `asset-pipeline`, `settings-profiles`
(volumes, voice, and captions), `pygame-testing`. Follow PEP 8.
