---
id: T-0314
title: Make the twin's GOTO_STATION apply the station's stored offset, and compare positions with it set
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0279]
needs: none
outputs: [simulation/twin/, simulation/klipper/test_macros.py, lanes/sim/findings/T-0314.md]
claimed_by: R-20261222-2219-worker-T-0314
---

## Goal

`machine.cfg`'s `GOTO_STATION` applies the station's stored offset (`p7_dx`, `p7_dy`); the twin's `goto_station` goes to the drawn
centre. Calibration stores that offset and nothing checks that it is used, because the replay compares answers, not positions.

## Context

- `lanes/sim/findings/T-0279.md` (Surprises, second point: read from the code, not run); `simulation/twin/twin.py` `goto_station`
- `simulation/klipper/test_macros.py` (the macro model, which does compare positions)

## Acceptance criteria

- [ ] With an offset stored for the station, the twin and the macro model stop at the same X and Y; the test fails on today's twin.
- [ ] The picture's error in the twin follows the offset the way a pocket's placing error does, or the finding says why not.
- [ ] CI is green on the pull request; evidence tags on every number that matters; finding written with Impacts, Proposed next
      tasks and Judgment calls.

## Out of scope

- Refusing `GOTO_POCKET` 7 and 1 (T-0313)

Created by R-20261222-0802-reviewer (2026-12-22) from T-0279's review.

## Amended by the reviewer (R-20261222-2007-reviewer, 2026-12-22)

From T-0298 (merged), the same twin file and the same kind of gap (where the head is):

- [ ] When the cover loop opens, the twin keeps the head's physical place (`_open_cover_now` sets `at` to None today; ICD-03
      section 4 says the head holds there), so a `GRIP` or `RELEASE` sent next does what the machine would do. The exception for
      this in `test_covers_lifted_at_random_drop_nothing_and_lose_nothing` (`software/service/test_pickplace.py`) is dropped.
- [ ] The cover loop row of `simulation/e2e/coverage.py` says the service also reads the loop (`cover_open`, since T-0298);
      `COVERAGE.md` is regenerated.
