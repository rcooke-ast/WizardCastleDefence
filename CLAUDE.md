# CLAUDE.md

This file provides guidance to Claude when working in this repository.

## Project

Wizard Castle Defence is a wizard-themed Castle Defence times tables game for children, with a primary,
foremost focus on accessibility for children with dyslexia and dyscalculia. The
goal is to help children learn the 1–12 times tables by memory in a way that is
fun, engaging, welcoming, and inclusive of all abilities and backgrounds.

The game is written in Python using [pygame](https://www.pygame.org/) as the
primary game engine.

## Git operations

- The user performs **all** git operations themselves.
- Claude must **not** run any state-changing git commands (e.g. `git commit`,
  `git add`, `git push`, `git pull`, `git merge`, `git rebase`, `git reset`,
  `git checkout`/`git switch` that alter working state, `git stash`,
  `git tag`, branch creation/deletion, etc.).
- Read-only git commands for inspection (e.g. `git status`, `git diff`,
  `git log`, `git show`) are fine.

## Language and style

- This is a **Python** project. Follow standard Python conventions
  ([PEP 8](https://peps.python.org/pep-0008/)).
- Match the style, naming, and idioms of the surrounding code. When in doubt,
  prioritise consistency with existing code over personal preference.
- Prefer clear, readable code over cleverness — this project values
  maintainability.

## Tech stack

- **Python** with **pygame** as the game engine.