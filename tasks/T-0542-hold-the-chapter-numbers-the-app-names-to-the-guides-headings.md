---
id: T-0542
title: Hold the chapter numbers the app names to the guides' headings, by a check
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0510]
needs: none
outputs: [software/app/web/, lanes/docs/, release/guide/, lanes/docs/findings/T-0542.md]
claimed_by: R-20261231-0413-worker-T-0542
---

## Goal

The app sends a person to the guides by number ("the manual's chapter 10", "`SETUP.md` step 6.2"). The guides have been renumbered three times since 2026-12-27 and nothing fails when a number the app
prints no longer names the chapter it means. After this task a test does.

## Context

- `sync/reviews` note of T-0500 (in git: `git log -- sync/reviews/T-0500.md`) and `lanes/app/findings/T-0500.md`, Proposed next tasks
- `software/app/web/app.js`: every place that names a chapter or step of `USER_MANUAL.md`, `SETUP.md` or `ASSEMBLY.md` (`grep -n 'chapter\|step [0-9]'`)
- `test_check_guides.py` (T-0449) already holds the manual's chapters 2 to 10 to the app's screens: extend it, do not write a second reader
- Runs after T-0510, which edits the assembly guide's steps (never two tasks on one guide's steps at once)

## Acceptance criteria

- [ ] A test lists every guide chapter or step number the app's text names, and fails when that chapter or step is missing or its heading no longer holds the word the app's sentence is about; a planted renumbering fails it.
- [ ] Every number the app names today is right, or corrected here (app text or guide heading, whichever is wrong).
- [ ] `guide pages`, `service` and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Rewording chapters. The firmware's and the install's messages (fw). The guide's pin (OP-10).

Created by R-20261229-2135-synthesizer (2026-12-29) from the review note of T-0500 (#755).
