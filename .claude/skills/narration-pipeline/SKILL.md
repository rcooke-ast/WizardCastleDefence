---
name: narration-pipeline
description: Produce and manage Wizard Castle Defence's spoken audio offline with one Mac UK voice. Covers one script file of every spoken line, kept in step with the on-screen words; one fixed way of saying each fact; clips made with the Mac's `say` command and cached; new clips made automatically when a name changes in config/characters.toml or a child types a name; and a check that every line, number, and fact has a clip. Use whenever adding or changing any spoken line, caption, name, or voice, or when a screen needs narration, even for a single new sentence.
---

# narration-pipeline

Children who find reading hard play this game by listening, so every word must be
spoken, and spoken the same way each time. pygame plays audio but cannot speak, so
every clip is made in advance: hundreds of them, too many to manage by hand.
`audio-cues` says what is spoken and when; this skill covers how the clips are made and
kept in step.

## One voice

One Mac UK voice speaks for every friend (RJC, Prompt 8). The friend's own little sound
(a purr, a woof) plays as it starts to speak, so it still feels like that friend. RJC
chooses the voice in Stage 3. Keep its name and speaking rate in one setting, not in the
code, so the voice can be changed, or replaced by recorded human voices, without
touching any screen.

## The script

- Keep every spoken line in one data file. Each line has an id, the words shown on
  screen (the caption), and the words spoken, when they differ (`6 × 7` is shown;
  "six times seven" is spoken). Both come from the same entry, so they cannot drift.
- Write lines whole where possible. A sentence stitched from fragments sounds choppy,
  so make a complete clip for each name it needs.
- Check every line with `child-copy` before making it.

## Facts and numbers are always said the same way

- A question: "six times seven". An answer: "six times seven is forty-two".
- The explanation: "six groups of seven sparks", then counting up: "seven... fourteen...
  twenty-one...", with a clip for each total so the rows can light in time (see
  `quantity-visuals`).
- Every number from 0 to 144, for typed answers and counting.
- The sign `×` is always spoken as "times".

## Making the clips

- Use the Mac's built-in `say` command. It can write a WAV file that pygame plays
  directly: `say -v "<voice>" -r <rate> --file-format=WAVE --data-format=LEI16@22050 -o
  clip.wav "text"`. Tested on this Mac: it works offline.
- Even out the loudness, so no clip is suddenly louder than the others.
- Keep a list of clips: id, file, length, and a fingerprint of the voice, rate, and
  words. Then only new or changed lines are remade. Clip lengths let animations keep
  time with speech.
- Generated clips can always be remade, so keep them out of git unless RJC prefers
  otherwise.

## Names

When the game starts, it compares the names in `config/characters.toml`, and any names a
child has typed, with the list of clips, and makes the missing ones. That takes a few
seconds. A typed name is never corrected, only spoken. If a name sounds wrong, fix it
with a spoken spelling in the script, never by changing the name.

## Check

A test fails if:
- the code uses a line id that the script doesn't have;
- a script line has no clip;
- any of the 144 facts is missing its question, answer, or explanation clips.

Warn, without failing, about lines that are never used. Listen to a sample of new clips,
or ask RJC to, especially the facts and numbers.

Related skills: `audio-cues`, `child-copy`, `asset-pipeline`, `settings-profiles`
(volumes), `pygame-testing`. Follow PEP 8.
