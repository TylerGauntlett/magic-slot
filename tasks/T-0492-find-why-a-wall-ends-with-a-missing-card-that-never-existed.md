---
id: T-0492
title: Find why one wall in 300 ends with a missing card that never existed, at a touch noise the design accepts
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [simulation/e2e/, lanes/sim/findings/T-0492.md]
claimed_by: R-20261228-0508-worker-T-0492
---

## Goal

T-0420's study found one wall in 300 that ends wrong while its cards are filed, with or without a stalled motor: two pockets read a
height that does not match, and the repair leaves the catalog with a card in `missing` that never existed. The touch noise was
0.030 mm `[assumed]`, below the 0.050 mm the project names as the known limit (C-1848). A catalog that is silently wrong is the
failure the design works hardest to rule out, so the cause is found and named before more is built on it.

## Context

- `lanes/sim/findings/T-0420.md`: line "One wall in 300 …" under Evidence, and "Proposed next tasks" (`World`, three columns, `as_built.ASSUMED` build 4, seed 42, 60 cards filed)
- `simulation/e2e/stall_study.py` (run by hand, not in CI) and `simulation/e2e/test_stalled_track.py`
- `software/service/pickplace.py`: the height check after a placement and the repair it starts; `STATE_MACHINE.md`, the sections on a height that does not match
- `human/calls/CALLS.md`: `grep C-1848` (the limit named at 0.050 mm)
- G2's first criterion: `sim e2e` holds no expected failure. Do not merge a test that fails or is marked to fail.

## Acceptance criteria

- [ ] The case is reproduced from its seed without a stall, in a script or test short enough to run by hand in a few minutes, and the finding gives the command.
- [ ] The finding names the cause, step by step from the two readings to the row in `missing`: which reading was wrong and by how much against which mark, what the repair concluded, and which step made a card out of nothing. It says whether the fault is in the service's rule, in the twin's model of a touch, or in the study's own bookkeeping.
- [ ] The finding says how often: the share of walls among at least the 300 of the study at 0.030 mm, and at 0.020 and 0.050 mm, `[computed from assumed]`.
- [ ] If the fault is the twin's or the study's, it is put right here and `sim e2e` passes. If it is the service's and the change is a few lines with an obvious right answer, it is made here together with a test that fails without it, and `service` and `sim e2e` pass. Otherwise the finding proposes the `app` task with the failing scenario written out, and nothing red is merged.
- [ ] The digest's line "Known limits in the service" is given its new wording in the finding's Impacts (the synthesizer copies it).
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Choosing another touch-noise limit or pass mark (qa, after B-002).
- How a motor stalls (T-0420, `[assumed]` until B-002).

Created by R-20261228-0458-synthesizer (2026-12-28) from the review note of T-0420 (#672): "it deserves the lane's next free place".
