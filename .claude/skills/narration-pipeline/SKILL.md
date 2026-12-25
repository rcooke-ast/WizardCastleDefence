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

**The final voice** (RJC, Stage 4, Prompt 2): Joelle stays for playtesting and
preparation. Once the wizard names are chosen and the script is final (Stage 11), every
line is made with Microsoft Azure text to speech, kept in `assets/audio/`, and committed.
Those files can't say a name typed later, so one player's name is made with them. Keep
the clip names and the narrator as they are, so the Azure files drop in without changing
any screen, and never commit the Azure key.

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
- **Several ways of saying a line** (RJC, Stage 4, Prompt 4): `words` can be a list. The
  narrator's `speech(id)` picks one at random, never the same as last time for that line.
  Give praise, encouragement, greetings, and celebrations at least five ways (RJC, Stage
  4, Prompt 5), for RJC to review. Instructions and explanations keep one way, so a child
  always hears the same words for the same thing, and a varied line that ends with an
  instruction ends with the same words every time.
  `Script.speeches(id)` gives every way, so every way gets its clip and is checked.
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
typed name lets the child hear it (RJC, Stage 3, Prompt 2). If it sounds wrong, the child
can give it a hidden second spelling used only for speaking, "say it like this", as
`sounds_like` works (RJC, `gameplay.md` Query 10; built in Stage 8).

## The narrator, captions, and the speaker button

- Speak through `app.narrator`: `say_line(id, **gaps)`, `say(*speeches)`, and
  `introduce(friend)`. A screen that already shows the words passes
  `show_caption=False`, so they never show twice.
- **The friend takes their time** (RJC, Stage 4, Prompt 4): a short pause between the
  speeches of one `say`, and about a second between messages, including something said
  just after the friend finished. Put `narrator.BREAK` between speeches to start a new
  message within one `say` (the speaker button repeats all of it), and
  `Pause(beat=seconds)` for a steady pace, as in counting. The caption shows one message
  at a time. The timings are `[speaking]` in `config/tuning.toml`.
- **The child listens first** (RJC, Stage 4, Prompt 4): `narrator.holding` is true while
  the friend says something the child should hear before acting, and screens take no
  answers or choices meanwhile. Words the child asks for by resting on a choice are said
  with `aside=True`: they start at once, never hold the child up, and the speaker button
  doesn't repeat them. Pressing the speaker button again and again says the words again
  only once.
- **The friend is never cut off** (RJC, Stage 4, Prompt 2). Anything said while the
  friend is speaking waits until they have finished. Pass `replace_waiting=True` when
  only the newest thing should wait (such as the friend's answer to what the child just
  did), so the friend never falls behind. Speech the child asks for by resting on a
  button waits until the friend is quiet (`narrator.busy`). `say` returns the utterance,
  so a screen can follow it (`narrator.is_waiting`, `narrator.current`). Only pausing
  calls `narrator.stop()`.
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
