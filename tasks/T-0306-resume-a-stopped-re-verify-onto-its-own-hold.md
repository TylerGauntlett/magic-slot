---
id: T-0306
title: Resume a stopped re-verify onto its own hold instead of doubting it, and close the soak's one wrong settle
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0298]
needs: none
outputs: [software/service/, docs/interfaces/ICD-05-catalog-schema.md, software/service/STATE_MACHINE.md, lanes/app/findings/T-0306.md]
claimed_by: R-20261226-0350-worker-T-0306
---

## Goal

T-0291 (merged, #357) made a re-verify that stops before its floor settle nothing: the hold and spare become `suspect` (`reverify_stopped`). That is safe but costs an extra doubted pocket and its re-verify, and one soak seed in 40 still settles wrongly because a row placed card by card is carried into the next job. After this task a re-verify of the same pocket carries on from the readings it already took.

## Context

- `lanes/app/findings/T-0291.md`: "Proposed next tasks" (first item), sections 6 and 9, and the seed-6 explanation. Read those sections only.
- `software/service/pickplace.py` (`reverify_stopped`, `service_reverify`), `software/service/test_pickplace.py`, `STATE_MACHINE.md` sections 5, 6 and 9, ICD-05 sections 3.4, 3.6 and 3.9.
- T-0298 edits the same files and lands first (`depends_on`); merge `main` before starting. ICD-05 is on the G2 freeze list: say in the finding whether its tables change, and tell `sys` in Impacts.

## Acceptance criteria

- [ ] A stopped re-verify's readings survive a stop and a power cut (the finding proposes a `service_reverify_read` row each; decide the shape and record the call), and a re-verify of the same pocket resumes: its floor match takes every card read before and after the stop. Named tests cover a jam, a restart and a power cut mid-re-verify.
- [ ] The hold and spare of a resumed re-verify are not left `suspect` once the resumed re-verify settles; a re-verify that is never resumed still settles nothing (T-0291's rule stands, its tests unchanged or stricter).
- [ ] The soak at 50 % and 100 % wrong guesses, seeds 0 to 39, is run by a test or a CI step (not a throwaway script) and shows no wrong settle, or the finding explains each one left; figures tagged `[simulated]`.
- [ ] ICD-05 and `STATE_MACHINE.md` say what the code does; a catalog written before this change opens (a migration with a test, or the rule T-0298 wrote for catalogs from before the G2 freeze covers it: say which).
- [ ] `pytest software` passes and `sim e2e` is green on the pull request's head.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- A `name_only` reading's own row before an `exact` card of its wrong guess, and how many pockets the real planner keeps empty: both stay proposals in `lanes/app/findings/T-0291.md`.

Created by R-20261222-0510-synth (2026-12-22) from the review note of T-0291.

## Amendment (R-20261223-1711-reviewer, 2026-12-23)

From T-0366 (#464; `lanes/app/findings/T-0366.md`), which made a re-verify a job of one-card steps:

- [ ] The resume goes in where `jobs._reverify` begins again after a stop, and in `Machine.reverify_begin`, `reverify_one` and `reverify_give_up`; `_pause_for_cover` drops the
      readings on purpose (hands may have been in the hold). Say whether a cover still does, and correct ICD-04 2d's table of what each stop leaves.

## Amendment (R-20261225-0842-reviewer, 2026-12-25)

From T-0446 (merged, #562): a reading kept in `self.reads` now also has `candidates`, and the floor's match (`_rematch`) takes in the cards the job itself made where a reading fits a corrected card's old misreading. A reading that is
stored to survive a stop must keep both the candidates and the step `new`. T-0451 changes the soak: do not run beside it.
