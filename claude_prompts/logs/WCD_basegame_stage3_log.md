# Stage 3 log: voice and words

The stage document is `claude_prompts/WCD_basegame_stage3.md`. This log records each
task: the date, what was done, the files changed, the tests run, the checks done, and
anything left open (see the `stage-workflow` skill).

## 24 December 2026: Prompt 1

The branch is `basegame_stage3`. RJC answered both queries. Their words are recorded in
the stage document, which also has the tasks, rewritten for the answers.

- **Query 1, the voice.** RJC chose Joelle (Enhanced), wants each player to be able to
  choose a voice, and asked whether lines could be spoken without recording them first,
  so the words can be changed and spoken straight away, and so a child's name can be
  spoken whatever it is.
- **Query 2, captions.** RJC agreed: captions on to start, with a setting to turn them
  off, and the S key. They asked for the mouse to come first for the speaker button.

No further query was needed.

### How speech works, after Query 1

Yes, nothing needs recording first. The first time a line is needed, the Mac's voice makes
it, in about half a second, and the game keeps the clip, so it plays at once from then on.
Each clip is kept under a fingerprint of its voice, speed, and words. So a changed line, a
renamed character, a typed name, or another voice simply gets a new clip the next time it
is needed. When the game starts, it makes any missing clips in the background. If a clip
isn't ready, the caption shows at once and the words follow.

Speaking straight from the Mac, with no clip at all, was also possible, but it loses three
things the game needs:
- the separate speech volume;
- a clean stop when the child pauses;
- the length of each line, which Help's counting needs so each row lights up as its
  number is said (Stage 4).

**Joelle is a US English voice.** So numbers are written out in words before they are
spoken, and every voice says them the British way, as children hear them at school: "one
hundred and forty-four", not "one hundred forty-four". Captions keep British spelling.
Daniel, a UK voice, is the other choice in the tuning file, and is also used if a
player's voice is missing.

Timings measured on this Mac, for "Six times seven is forty-two.": Daniel 0.45 to 0.69
seconds, Joelle (Enhanced) 0.55 to 0.64 seconds.

### Task 1: the voice

- A `[voice]` section in `config/tuning.toml`:
  - `default = "Joelle (Enhanced)"`;
  - `choices = ["Joelle (Enhanced)", "Daniel"]`, the voices a player can choose from;
  - `fall_back = "Daniel"`;
  - `words_per_minute = 160`.

  `wizardcastle/config.py` checks them all, with plain messages. The default must be one
  of the choices.
- Each player's settings (`wizardcastle/settings.py`) keep `voice` (empty means the
  default) and `captions` (on by default). The settings screen comes in Stage 10.
- `wizardcastle/speech/voice.py` reads the voices on this Mac once, from `say -v ?`. It
  chooses the player's voice, then the default, then the fall-back, and writes a note in
  the log file when it falls back. With no voice at all, the game shows captions only.
- `tools/voice_sample.py` says the same six lines in each voice to choose from, or in every
  English voice with `--all`, so voices can be compared by ear.

### Task 2: the script

- `config/script.toml` has 91 lines, grouped by screen, with a header that explains how to
  edit it, like the other two files in `config/`. Each line has its words, and "spoken"
  when the voice should say something different.
- Gaps fill in names and facts:
  - `{my_wizard}` and `{my_friend}`, the names the child gives them;
  - `{friend_kind}`, such as "Cat";
  - a level's `{wizard}`, `{baddie}`, `{baddies}`, and `{turns_into}`;
  - an earlier table's `{old_wizard}` and `{old_baddies}`;
  - `{fact}` and `{turned}`.

  Until the child names their wizard and friend (Stage 8), the friend calls them "Wizard"
  and its own kind.
- `wizardcastle/speech/script.py` reads and checks the file. A mistake gets a plain
  message: a missing "words", an unknown key, a gap the game doesn't know, a stray curly
  bracket, or a hidden character.
- The facts and numbers are made by code, in `wizardcastle/speech/numbers.py` and
  `script.py`:
  - every number from 0 to 144, the British way;
  - each of the 144 questions ("six times seven") and answers ("Six times seven is
    forty-two.");
  - each explanation ("Six times seven means six groups of seven sparks.", "Let's count up
    in sevens!", each running total as its own clip, and the answer). One group, one
    spark, and "sixes" are handled.

  A caption shows a fact with digits, `6 × 7 = 42`.
- The lines from `gameplay.md` are all there, and so are the Stage 1 screens' words (the
  test screen, and the pause menu's heading, words, and buttons, which now come from the
  script). The three lines carried forward from Stage 2 are there too:
  - the turn-around hint, in RJC's words;
  - "Oh no, the {old_baddies} are coming back! Let's help {old_wizard} protect the
    castle!", which gives "Oh no, the trolls are coming back! Let's help Tam protect the
    castle!";
  - the goodbye, "Well done today! See you next time."

**The `child-copy` review of every line.** Weaknesses first:
- **Two lines changed.** "Who is playing? Press your wizard." became "Choose your
  wizard.", to match "Choose" everywhere else. "Change anything you like. Press That's me!
  to keep it." became "Change anything you like, then press That's me!", so the button's
  name ends the sentence.
- **Two lines are long, for RJC to look at.** Both are kept for now, because `gameplay.md`
  gives them.
  - The mixed battle line is 18 words: "The gremlins have invited some ogres! Kit has come
    back to help with the ogres!" It could end "Kit has come back to help!".
  - "You now have a protective shield!" uses the longest word in the script. It is RJC's
    own wording, and "Your shield is ready!" would be shorter.
- **Nothing else needed changing.** No line uses "wrong", "hurry", "quick", or "fast", and
  every cheer praises effort. "Good try! You got there." follows an answer found with
  Help. Labels match the buttons ("Keep going", "Stop here", "Pick for me", "That's me!").

### Task 3: making the clips

- `wizardcastle/speech/voice.py` has the `ClipMaker`:
  - Each clip is made by the Mac's `say` command as a WAV file in `assets/audio/voice/`,
    which git ignores.
  - Each clip is made under a name of its own first, so a half-made clip is never played.
  - The silence at each end is trimmed, so the friend answers promptly, and the loudness
    is evened out, so no clip is louder than the rest.
  - Two background threads make clips, the most urgent first, so a line needed now jumps
    ahead of the rest.
  - A clip the voice can't make is noted, and not tried again.
- **Safety.** The words go to the voice through its input, never on its command line, and
  square brackets are taken out, because the voice would read them as instructions. So
  any name a child types is only ever spoken.
- `tools/make_voice.py` makes every clip ahead of time (1,174 clips for one voice), and
  `--check` counts what is missing. It is never needed, because the game makes clips by
  itself, but it saves the friend a pause the first time each line comes up.

**Made for real with Joelle.** `python -m tools.make_voice` made all 1,174 clips in 354
seconds, with none failing; they take 139 MB. Measured from the clips:
- they last from 0.28 to 6.78 seconds (2.10 in the middle);
- their loudness is from 0.101 to 0.108, so evening out works;
- their loudest moment is at most 0.66, so none clips;
- none is silent;
- every clip's sound starts within 25 milliseconds.

**The game keeps its speed while clips are made.** Started with an empty voice folder, the
game ran at 55.4 frames a second while its two threads made about 2.5 clips a second. With
every clip already made, it ran at 55.5. So on its very first start, the game makes
everything in about 8 minutes without slowing down, and the friend may pause for about
half a second before a line not yet made.

### Task 4: names

- An optional `sounds_like` line for wizards and friends in `config/characters.toml`,
  checked like the other values, with a note in the file's header. The name still shows
  as written. Baddies' names are everyday words, so they don't have one.
- `wizardcastle/speech/names.py` fills the gaps from the characters. It also lists every
  line filled in every way it can be (for each level, each pair of tables, and each fact)
  for making clips ahead of time, and for the check.
- When the game starts, the background making covers the lines with the current names, the
  facts, and then every filled-in line.

### Task 5: speaking, and captions

- `wizardcastle/speech/narrator.py` has the narrator. Every screen speaks through it.
  - It plays the friend's little sound, then each clip, on the speech channel, at the
    speech volume.
  - It keeps its own time, so tests follow it exactly.
  - A new line stops the one before, and it remembers the last line for the speaker
    button.
- **The friend's little sound** plays when the friend starts to speak after at least 4
  quiet seconds, but not before every sentence in a row. Before every line, a purr or a
  woof would soon be tiring, and would make a child wait. `gameplay.md` now says this.
  - The ten temporary sounds, made in code in `wizardcastle/sounds.py` until Stage 11,
    are short and soft: a purr, a squeak, a puff of air, a hoot, a woof, a sniff, little
    bells, a munch, a honk, and a gentle trumpet.
  - Their loudest moments are within 0.12 to 0.23 (out of 1), like the Stage 1 sounds.
- **Captions.** `wizardcastle/ui/caption.py` draws the friend's words in a speech bubble
  beside the friend, in the bottom left corner, over every screen.
  - The words are left-aligned in the theme's font and size.
  - The bubble is 36 text sizes wide, up to 1,500, so bigger text wraps onto fewer lines.
  - It stays 2 seconds after the friend finishes, or longer if it needs more time to read.
  - Words already on the screen aren't captioned twice, so the test screen's message has
    no caption.
- **No sound.** If the friend can't be heard (speech volume at 0, no sound device, or no
  voice), the caption always shows, even with captions turned off, for long enough to
  read. If a clip isn't made within 3 seconds, the caption stays for reading instead.
- **Pause and stop.**
  - Pause stops the friend, and the pause menu says "The game is paused. Keep going, or
    stop here?"
  - "Keep going" replays nothing, but the speaker button still repeats what the friend
    said on the screen below.
  - "Stop here" saves at once, then closes after the goodbye (8 seconds at most), and
    nothing can be pressed meanwhile.
  - Closing the window, or Cmd+Q, still saves and closes at once, with no goodbye.

### Task 6: the speaker button

- Every screen gets the same button from the shared screen code (`Scene.speaker_button`
  in `wizardcastle/scenes/base.py`). The test screen and the pause menu use it, and the
  pause menu now has its own, top left.
- **Mouse first** (RJC, Query 2):
  - A click anywhere in the top left corner counts, right up to the screen's edges and
    the gaps beyond them. That is 144 by 144 on the canvas: on this Mac's 16-inch screen,
    about 2.6 cm square, against the button's own 1.7 cm.
  - The button glows softly while the friend speaks, so the child sees where the words
    come from. The glow is still, never pulsing, and when the button also has the
    keyboard's focus ring, the glow sits outside the ring, so both show.
  - A press while the friend speaks starts the line again.
  - The button makes no tap sound, because the friend's voice answers.
- **Keyboard.** The S key does the same on every screen, except one that takes letters,
  such as typing a name (`Scene.uses_letter_keys`). Tab reaches the button as usual. On
  the pause menu the button comes after the two choices, so "Keep going" keeps the focus.

### Task 7: the check

Tests now fail if:
- the code uses a line id the script doesn't have;
- a line can't be filled for every wizard, baddie, and friend, or leaves a gap unfilled;
- any of the 144 facts is missing its question, answer, or explanation words;
- any number from 0 to 144 is missing its words.

The 85 lines nothing uses yet give one warning, because most screens come later. Missing
clips are not a failure, because the game makes them when needed;
`tools/make_voice.py --check` counts them instead.

### Tests

New test files:
- `tests/test_speech_voice.py`: the voices, the fall-backs, the tuning and settings
  values, making a clip once and keeping it, new clips for changed words or voices, a
  clip needed now jumping the queue, a clip the voice can't make, trimming and evening
  out, and the words never reaching the command line.
- `tests/test_speech_script.py`: the numbers, the facts, the explanation, the script's
  mistakes, names and `sounds_like`, a typed name, and the check.
- `tests/test_speech_narrator.py`:
  - speaking, the friend's sound, one speech after another;
  - the speaker button from the start, the corner clicks, the S key, the glow;
  - the caption staying for reading, captions off, no sound, no voice;
  - every screen drawing the caption, the longest caption fitting at every text size;
  - a clip that is slow or never comes;
  - pause, "Stop here", and closing the window.

Changed:
- `tests/conftest.py`: every test pretends to have the voices and makes silent clips in
  its own folder, so no test uses the Mac's voice.
- `tests/test_foundations_screen.py`: the speaker button makes no tap now.

`conda run -n py313 python -m pytest` gives 426 passed, with one warning (the lines not
used yet). `ruff check` passes, and `ruff format --check` reports nothing to change. Code
lines are within 79 characters, and comments and docstrings within 72.

### Screen check

`tools/screen_check.py` now pretends to have the voices too, and has three new moments:
- the test screen once the friend has finished (`test_screen_quiet`);
- the goodbye after "Stop here" (`goodbye`);
- the longest caption in the script (`long_caption`).

`python -m tools.screen_check --full` drew every moment in both fonts, every text size, and
every colour simulation. Claude looked at:
- the test screen (the glow, and no caption);
- the quiet screen;
- the focus ring with the glow, enlarged;
- the pause menu and goodbye at the largest text;
- the long caption contact sheet.

What it showed, weaknesses first:
- **The longest caption is tall at the largest sizes.** At OpenDyslexic extra large it
  takes four lines, and the bubble covers the bottom half of the test screen's message
  panel. The test screen is temporary, but the screens to come need room for the
  caption: see "Carried forward".
- **The glow hid the focus ring.** Fixed, as above.
- **The test screen showed its message twice,** in its panel and in the caption. Fixed:
  words already on the screen aren't captioned.
- **Everything else fits.** Nothing is cut off, the bubble's tail points at the friend,
  and the bubble fits the screen at every size.

### Accessibility review

The `accessibility-review` skill's checklist, for everything spoken or captioned,
weaknesses first:
- **Should-fix, in Stage 4: room for the caption.** Captions cover what is beneath them
  while they show. Each question screen should keep the bottom left corner clear, or
  choose where its caption goes (the layout has one place for it now, `CAPTION_FRIEND`).
- **For RJC to judge: Joelle's accent.** Children in England will hear a US voice. The
  numbers are said the British way, and Claude found no word in the script that a US
  voice says differently, but RJC should listen. Daniel is one setting away.
- **Nice-to-have, later: highlighting each word as it is spoken,** to help reading along.
  The Mac's `say` command doesn't report when each word starts, so it would need
  estimating. Left out for now.
- **Passes:**
  - Everything is spoken. Captions are on to start and can be turned off, and they always
    show when the friend can't be heard.
  - The friend's little sound is short and soft. Nothing is startling.
  - Pause stops the friend, so no voice talks over the pause menu.
  - The speaker button is very easy to hit with the mouse, works with the keyboard, and
    is in the same place on every screen.
  - Captions use the theme's font, size, colours, and spacing, left-aligned, and wrap at a
    readable width.
  - No line uses pressure words, and mistakes are never called wrong.
  - Nothing is recorded by hand, so a name a child types is spoken at once, and never
    corrected.

Verdict: ready for a child to hear, on the two screens that exist so far.

### Task 8: listening, and the end of the stage

- `python -m tools.voice_sample --listening` made the listening list in
  `assets/audio/voice/listening/Joelle_Enhanced/`: 50 numbered clips, to open in Finder.
  - five facts with their answers (1 × 1, 6 × 7, 7 × 8, 9 × 6, and 12 × 12);
  - the numbers easiest to mishear (13 and 30, 14 and 40, 15 and 50, 16 and 60, 18 and
    80), and 144;
  - every wizard's name and every friend's kind;
  - the whole explanation for 6 × 7, one clip for each step of the counting;
  - the trolls coming back, the turn-around hint, and the goodbye.
- `python -m tools.voice_sample` made the six sample lines in Joelle and in Daniel, in
  `assets/audio/voice/samples/`. With `--play`, either tool plays its clips aloud.
- **Claude cannot listen.** The clips were checked by measuring them (above), but whether
  they sound right needs RJC's ears, especially the numbers, the names, and the counting.
- `gameplay.md` (the tenth draft) now has RJC's answers:
  - "Decided so far": the speaker button mouse first; one voice, Joelle to start, with a
    choice for each player; the friend's little sound after a quiet moment; numbers said
    the British way; lines made when first needed; and captions;
  - "Settings and grown-ups": the friend's voice, and words on screen;
  - three rows in "Suggestions and decisions".
- `PLAN.md`: Stage 3's list and RJC input, and the voice and caption settings in Stage 10.

### Carried forward

- **To Stage 4 (the question screens):**
  - Leave room for the caption in the bottom left corner, or choose where each screen's
    caption goes.
  - Say each fact with the caption off, because it is already written large
    (`say_line(..., show_caption=False)`, or `say(..., show_caption=False)`).
  - Light each row of the Help picture as its running total is said: the narrator's
    `part` says which clip is playing.
- **To Stage 8 (names):** set the player's `{my_wizard}` and `{my_friend}` from the names
  the child chooses or types, and the friend's sound from the friend they choose. Typing a
  name sets `uses_letter_keys`.
- **To Stage 10 (settings):** the voice choice speaks `settings.voice` in each voice as it
  is chosen, and "words on screen" speaks `settings.captions_on` or `captions_off`.
- **To RJC:** two long lines (the mixed battle line, and "a protective shield"), and
  whether Joelle's accent suits children in England.

### Is Stage 3 complete?

All eight tasks are done. Both queries are answered, all 426 tests pass, and the checks
pass. The one thing left is RJC's listening: the stage closes once RJC has listened to
the clips and tried the game. Running `python -m wizardcastle` now speaks the test
screen's message, and the pause menu speaks and says goodbye.

Nothing is committed. A good point to commit is now. `.claude/settings.local.json` also
shows as changed, by Claude Code's own settings rather than by this stage. It holds local
settings, so it should not be committed.

## 24 December 2026: Prompt 2

RJC listened to Joelle and kept her, and answered with five points. Their words are
recorded in the stage document. No new query was needed for this stage.

### What changed

- **The friend's sound.** RJC: "We don't need to have the animal noise ... every time
  something is spoken." A friend's own sound now plays only when the friend introduces
  itself, followed by its word and what it is: "Meow... I'm a cat!"
  - The narrator no longer plays a sound before speaking. `say(..., sound=...)` plays one
    when asked, and `narrator.introduce(friend)` does both.
  - Each friend has a `says` word in `config/characters.toml`, Claude's suggestions for
    RJC to change: cat "Meow", bat "Squeak, squeak", baby dragon "Puff, puff", owl
    "Hoo, hoo", dog "Woof, woof", rabbit "Sniff, sniff", unicorn "Neigh", panda "Munch,
    munch", penguin "Honk, honk", and elephant "Toot, toot".
  - Two lines in the script: `friends.introduce`, "{friend_says}... I'm {friend_a_kind}!",
    and `friends.introduce_plain`, for a friend with no word. The gap `{friend_a_kind}`
    adds "a" or "an": "an owl", "an elephant", but "a unicorn".
  - It will be used when the child points at a friend to choose one, and when a new
    friend says hello (Stage 8). The cat's temporary sound is still a purr; the final
    sounds come in Stage 11.
- **Tidying old clips.** `python -m tools.make_voice --tidy` deletes every clip that no
  line needs now, in any voice a player can choose. Run for real, it left 1,188 clips
  (Joelle's 1,184, and 4 of Daniel's samples that the game also uses), and none missing.
- **Typed names.** RJC asked for a button to hear a typed name while it is typed, so the
  child can check how it sounds and change it. That is now in `gameplay.md` ("First time
  playing", step 5) and in Stage 8 of `PLAN.md`. Whether the change replaces the name
  shown, or is kept as a second spelling used only for speaking, is `gameplay.md` Query
  10. Stage 8 builds the names screen, so it does not hold up Stage 4. The speech code
  already supports either answer.
- **Documents.**
  - `gameplay.md`, the eleventh draft:
    - "Decided so far": the friend's sound, and that the voice can change later;
    - "First time playing" and "Coming back": the friend introducing itself, and the
      button to hear a typed name;
    - each friend's word;
    - two rows in "Suggestions and decisions";
    - Query 10.
  - `PLAN.md`: Stage 3 marked Done; the friend's sound; voice clips not committed; and
    Stage 8's names.
  - The `narration-pipeline` skill was rewritten to match what was built: clips made
    when first needed, the friend's sound only on introductions, the narrator, and the
    check.

### RJC's questions, answered

- **Should the audio be added to git?** No. The voice clips are made on this Mac from
  `config/script.toml`, and git already ignores `assets/audio/voice/`, as RJC wants until
  the game is finished. Whether to add them then is worth deciding later: another Mac
  would need Joelle downloaded to make them itself. The friends' sounds and the chimes
  are made in code, so there are no other sound files yet.
- **Does changing `config/script.toml` change what is spoken?** Yes. The game reads the
  script when it starts, so a changed line is spoken with its new words the next time
  the game starts and the line comes up. Its new clip is made then, in about half a
  second. Old clips stay in the folder until `--tidy` deletes them.
- **Not audio, but missing from git:** the code folder `wizardcastle/speech/` (six
  files) is not in the "finalise stage 3" commit, though the committed `app.py` needs
  it. Nothing ignores it. RJC will need to add it, or the game in the commit will not
  start.

### Tests and checks

New tests:
- no animal sound before the friend speaks;
- a friend introducing itself with its own sound first;
- every friend's introduction, with "a" and "an";
- tidying clips.

`conda run -n py313 python -m pytest` gives 429 passed, with one warning (the lines not
used yet), three runs in a row. `ruff check` passes, `ruff format --check` reports nothing
to change, and lines are within the limits.

### Stage 3 is complete

All eight tasks are done, both queries are answered, and RJC has listened to the voice and
accepted it. Stage 3 is marked complete in its stage document and in `PLAN.md`. Nothing a
child sees changed in Prompt 2, so the screen-check pictures and the accessibility review
from Prompt 1 still stand. The introduction is spoken and captioned like every other line.

Carried forward:
- **To Stage 4:** the caption's corner, facts not captioned, and the counting in step with
  the voice (see Prompt 1's "Carried forward").
- **To Stage 8:** each friend introducing itself; the button to hear a typed name; and
  `gameplay.md` Query 10.
- **To Stage 10:** the voice and caption settings.
- **To Stage 11:** the final friends' sounds, such as the cat's meow.

The Stage 4 document is `claude_prompts/WCD_basegame_stage4.md`, with two queries for RJC:
how the round screen is laid out, and what the friend does when a child waits on a
question.

Nothing is committed. A good point to commit is now, including `wizardcastle/speech/`.
