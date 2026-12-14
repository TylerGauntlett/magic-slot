---
id: T-0291
title: Settle nothing wrongly when a re-verify stops: the card in flight after a jam or a restart, and tests that hold the floor match
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0281]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, software/service/STATE_MACHINE.md, software/service/soak_report.py, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0291.md]
claimed_by: R-20261214-1504-worker-T-0291
---

## Goal

A re-verify stopped by a jam, a fault or a power cut settles no card as the wrong printing, the documents say what the code does, and the floor match's rules are each held by a test.

## Context

- `lanes/app/findings/T-0280.md`, its "Review note", and `sync/runs/R-20261213-1623-synth.md`: T-0280 matches a re-verify's readings as a whole at the floor; wrong settles fell from 1.15 to 0.03 a run at 50 % wrong guesses `[reviewer's measurement, seeds 0 to 39]`. Seed 38 still settles one.
- The cause as review read it: `reverify`'s `finally` sets `self.reads = None`; the jammed or journalled card is then logged through `_log_found`, card by card, after `jam_cleared` or after `Machine(twin, m.db)`; the hold pocket is left wrong and unmarked.
- `STATE_MACHINE.md` section 6 item 5 and section 9, and ICD-05 3.4, were corrected on review to say this; bring them back to "settles nothing" only when it is true.
- T-0281 (same files, merged before this starts) changes the restart path.

## Acceptance criteria

- [ ] A test that jams the second card of the task's own two-card pocket, answers `jam_cleared`, and finds `wrong_settles == 0`; the same through a power cut and `Machine(twin, m.db)`. Both fail on `main` as of T-0280.
- [ ] `soak_report.py physical --seeds 40` at 0, 50 and 100 %: wrong settles reported; if any is left, each is explained by seed and cause.
- [ ] `test_a_reverify_stopped_before_its_floor_settles_nothing` asserts after the restart, with readings that can show the defect.
- [ ] Tests that go red on each of review's surviving mutations: no own-card tie-break, `LOST_COST` 0, `PASS_COST` 0, decided at `> 0`, displaced cards not sent `missing`, linear instead of squared distance; or the finding says why one is equivalent.
- [ ] The case "top card taken by hand, both guesses wrong, the one exact read settles the other row" and "both guesses right, nothing settles and the best guess shown is wrong" are each decided and tested or written down as accepted.
- [ ] `STATE_MACHINE.md` sections 6 and 9 and ICD-05 3.4 state what the code now does; the 0.15 / 0.25 wrong pockets left at 50 / 100 % are explained.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- New-card and other-suspect readings in the floor match (app, proposed); the review screen.

Created by R-20261213-1623-synth (2026-12-13).
