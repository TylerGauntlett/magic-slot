---
id: T-0617
title: Say in the user manual how to find a break in the cover loop
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0583, T-0614]
needs: none
outputs: [release/guide/USER_MANUAL.md, software/app/web/app.js, software/app/wireframes.html, docs/interfaces/ICD-04-service-api.md, lanes/docs/test_check_guides.py, lanes/docs/findings/T-0617.md]
claimed_by: R-20270102-0738-worker-T-0617
---

## Goal

When every lid, back cover, column and the end cap is on and the app still says that one is open, a wire, a contact or a sensor in the cover loop may be broken, and the
machine starts no move until it is mended. No guide says how to find it. After this task chapter 8 of the user manual does, and the app's line sends the person there.

## Context

- `lanes/app/findings/T-0583.md`, Proposed next tasks: the app's line (`LOOP` in `software/app/web/app.js`) names no book because none helps
- `release/guide/USER_MANUAL.md`: chapter 8, its second paragraph (the same three checks, and it stops there); `grep -n 'beeps\|one long loop'` for the meter-and-magnet test of one column in the add-a-column chapters
- ICD-02 section 6 (cover loop) and section 7 (what a person reaches)
- `lanes/docs/test_check_guides.py`, `NAMED`: a row for each chapter the app names, one entry for each thing it is named for

## Acceptance criteria

- [ ] A part of chapter 8 finds which column, joint or cover breaks the loop, with the plugs out and the tools the machine's owner already has (or it names the tool). Each step says what a good and a bad result look like. No chapter is renumbered.
- [ ] It says what to do with what it finds, or names the chapter that does. What nobody can know before a machine is built is an `OPEN` with its owner.
- [ ] The app's line on a loop that stays open names the user manual, chapter 8; the wireframes, if they show the line, and ICD-04 carry the same words (with a change-log line), and `NAMED` has the entry.
- [ ] `guide pages`, `service` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- A change to the loop's wiring, or an app that names the column by itself: propose it to `elec` or `app`.

Created by R-20270101-1838-reviewer (2027-01-01) from the review of T-0583 (#880). It edits a guide, so the second cold read (T-0616) and the pin (T-0571) wait for it.
