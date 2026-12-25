---
name: stage-workflow
description: How Claude works within a Wizard Castle Defence development stage. Covers writing the stage document from the template when a stage starts, reading it with gameplay.md and PLAN.md first, doing the tasks in order, keeping the stage log in claude_prompts/logs/, putting questions in the stage document's Queries section, recording gameplay decisions only in gameplay.md, running the end-of-stage checks, and never running git commands that change anything. Use at the start of every stage, whenever RJC asks to execute a Prompt in a stage document, and before finishing any piece of stage work.
---

# stage-workflow

The game is built in fourteen stages (`PLAN.md`), each on its own git branch that RJC
creates. RJC reviews everything in the files rather than in chat, and does all git
operations. Working the same way in every stage keeps the work easy to review, and easy
to undo if a stage is reverted.

## Starting a stage

1. Check where you are with read-only git (`git branch --show-current`, `git status`).
   If the branch is still `main`, say so and ask RJC to create the stage's branch
   before any code changes.
2. Read the stage in `PLAN.md`, the parts of `gameplay.md` it depends on, the Context
   in `claude_prompts/setup.md`, the stage before's log, and anything due in
   `deferred_work.md`.
3. Write `claude_prompts/WCD_basegame_stageN.md` from `WCD_basegame_stageX.md`, keeping
   its headings:
   - **the general description;**
   - **Tasks:** in order, each small enough to review on its own, with what "done" means;
   - **the skills to use;**
   - **Context:** the files and sections that apply;
   - **Queries;**
   - **Prompts:** leave this section empty, because it is RJC's.
4. Stage documents are written one at a time, at the start of their stage, never in
   advance (RJC, Prompt 8).

## Queries and answers

- Each query has its own heading ("Query N: ..."), Claude's recommendation, and an empty
  `RJC:` line. A query keeps its number until it is settled, and numbers are not reused.
- At the start of every prompt, check every `RJC:` line, and any file a query points to,
  for new answers. Quote RJC's answers word for word in a record section. Settled
  queries leave the open list.
- When RJC asks for `grill-me`, ask one question at a time, with the recommended option
  first.

## Where decisions live

- **Gameplay:** only `gameplay.md`, which wins over every other file. If the code seems
  to need a gameplay change, raise a query instead of changing the rules quietly.
- **The plan:** `PLAN.md`, updated when the plan changes.
- **Numbers that set the pace:** `config/tuning.toml`. Names and pictures:
  `config/characters.toml`, which RJC edits.
- **Work put off until later:** `deferred_work.md` (RJC, Stage 4, Prompt 5). Whenever
  something is deferred, by RJC or by Claude, add it there, with where it came from, why
  it waits, and when to look at it again. When starting a stage, read it for anything
  due, and when an item is done, move it to "Done", saying where.

## Doing the work

- Do the tasks in order, using the skills the stage document lists.
- Match the existing code and keep logic testable (`pygame-testing`). Follow PEP 8:
  code lines of at most 79 characters, and comments and docstrings of at most 72.
  Before finishing a task, run `conda run -n py313 ruff format` and
  `conda run -n py313 ruff check` on `wizardcastle`, `tools`, and `tests` (the
  settings are in `pyproject.toml`).
- Python is in the `py313` conda environment (`conda run -n py313 ...`). Ask before
  installing anything new.
- Suggest a good point to commit when a task is done, but never commit.

## Git

Use read-only commands only: `git status`, `git diff`, `git log`, `git show`, `git
branch --show-current`. Never add, commit, push, pull, merge, rebase, reset, check out,
switch, stash, tag, or create or delete branches (`CLAUDE.md`).

## The stage log

Keep `claude_prompts/logs/WCD_basegame_stageN_log.md`, adding to it as you go:
- the date and the task;
- what was done, and the files changed;
- the tests run, with their results;
- the checks done;
- decisions made, and anything left open (anything deferred to a later stage also goes
  in `deferred_work.md`).

## Finishing a stage

Every stage ends with:
- all tests passing (give the command and the result);
- an `accessibility-review` of anything a child will see or hear;
- `screen-check` images looked at;
- the log complete;
- **a playtest list for RJC** (RJC, Stage 4, Prompt 2):
  `claude_prompts/WCD_basegame_stageN_playtest.md`, with numbered things to try. Each
  says how to start (`python -m tools.playtest`, which can start at any step with its own
  save folder), what to do, and what to look and listen for, with an `RJC:` line for
  feedback. Add a `--at` step to `tools/playtest.py` for anything new that is slow to
  reach;
- a short summary for RJC's review.

Report honestly: if a test fails or a step was skipped, say so plainly.

Related skills: `grill-me`, `pygame-testing`, `accessibility-review`, `screen-check`,
`critical-partner`.
