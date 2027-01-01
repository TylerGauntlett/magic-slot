---
id: T-0583
title: Name the user manual by its title and chapter in the app's stop messages
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0542]
needs: none
outputs: [software/app/web/app.js, software/app/wireframes.html, software/app/test_app_in_browser.py, lanes/docs/test_check_guides.py, lanes/app/findings/T-0583.md]
claimed_by: R-20270101-1525-worker-T-0583
---

## Goal

When the machine stops, `app.js` sends the person to "the user guide" or "the guide". No book has that title: it is the "User manual", and it has more than 20 chapters. After this task each of those messages names
the user manual and the chapter that helps, and the check of T-0542 holds the number.

## Context

- `lanes/docs/findings/T-0542.md`, Impacts and Proposed next tasks
- `software/app/web/app.js`: `grep -n 'user guide\|the guide'` (`home_failed`, `link_lost`, `shutdown`, `sensor_failed`, and `LOOP`); `software/app/wireframes.html` repeats the sentences
- `release/guide/USER_MANUAL.md`: `grep -n '^## '` (chapters 19 and 20 open column 2)
- `lanes/docs/test_check_guides.py`, `NAMED`: one row for each number, with the word the sentence and the heading share

## Acceptance criteria

- [ ] No text of the app says "user guide" or "the guide"; each pointer names the user manual and its chapter, or the finding says which message has no chapter to name.
- [ ] Each chapter named has a row in `NAMED`, and the wireframes and `test_app_in_browser.py` carry the same words.
- [ ] `guide pages`, `service`, `demo` and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guides' text. If a message has no chapter to point to, propose the chapter to `docs`.

Created by R-20261231-0547-reviewer (2026-12-31) from the review of T-0542 (#820).
