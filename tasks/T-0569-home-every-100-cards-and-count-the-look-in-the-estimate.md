---
id: T-0569
title: Let a long job HOME every 100 cards, not 50, and count the look at the track in a list's estimated time
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0520]
needs: none
outputs: [software/service/pickplace.py, software/service/retrieval.py, software/service/STATE_MACHINE.md, docs/interfaces/ICD-03-motion.md, lanes/app/findings/T-0569.md]
claimed_by: R-20270101-0816-worker-T-0569
---

## Goal

The firmware's own look at the track finds a stall within 12 cards of a filing, so the service's `HOME` after 50 cards buys next to nothing there and costs 14 to 21 s of every 100 cards filed `[computed from assumed: finding T-0520]`.
After this task the service sends it after every 100 cards, still at every job's start, and the estimate of a list has the looks in it.

## Context

- `lanes/sim/findings/T-0520.md`: the three tables, "Read together" (why 100 and not never), Impacts
- `software/service/pickplace.py`, `HOME_EVERY`; `software/service/retrieval.py`, where it reads `HOME_EVERY` and `movetime`; `simulation/twin/movetime.py`, `look_s`; `simulation/twin/twin.py`, `_look` (when a level change counts)
- `software/service/STATE_MACHINE.md` section 15; ICD-03 section 4, "A stalled track motor" (both say "up to 36 of a list")

## Acceptance criteria

- [ ] `HOME_EVERY` is 100, its comment names T-0520, and it stays `[assumed]` until B-002 step 58 and B-007 step 4.3, which settle it together (T-0525); both pages and section 15 say so with the new number. `STATE_MACHINE.md` section 15 says why it is not dropped: a list on one level can go long without a look.
- [ ] The estimate of a list adds `movetime.look_s()` for each look the firmware will make, or the finding says why a simpler rule is near enough; a test holds the estimate against the twin's clock for a list with looks in it, and one for a list from the top level alone.
- [ ] "Up to 36 of a list" is corrected in `STATE_MACHINE.md` and ICD-03 (with a change-log line) to T-0520's figures, tag kept.
- [ ] Any other page or test that says 50 cards between two `HOME`s says the new number (`grep`).
- [ ] `service`, `sim e2e` and `board` pass; `simulation/e2e/COVERAGE.md` is right.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- `look_every` (the same two bench steps settle both numbers). The firmware's macros.

Created by R-20261230-1517-reviewer (2026-12-30) from the review of T-0520 (#796).

## Amendment (R-20261230-1704-synthesizer, 2026-12-30)

From the review of T-0520: `TIMES.md` reads 31 min, not 30, for 100 cards onto both levels of an 85 % full three-column wall (the firmware's look at the track was missing from the figure). If this task changes that time again, correct every page that quotes it (`human/REVIEW.md` is the synthesizer's; B-002's TH-T1 text stands).
