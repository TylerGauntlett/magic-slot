---
id: T-0227
title: Sweep the live documents for pocket ids in the old by-row numbering
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0177]
needs: none
outputs: [docs/interfaces/, docs/decisions/, human/bench/, lanes/qa/thresholds.md, lanes/fw/calibration_sim.py, lanes/docs/findings/T-0227.md]
claimed_by: R-20261211-0815-worker-T-0227
---

## Goal

T-0177 (#250) made by-column numbering the only numbering in the twin, ICD-01, `machine.cfg` and the service (trays 10, 11, 12; station 7). Documents it did not own still name old ids. Find and correct every one in a live document, so no reader meets two numberings.

## Context

- `lanes/sim/findings/T-0177.md`: the old-to-new table and the list under "Every lane"
- Named so far: ICD-03 line 193, ICD-06 line 53 ("position 19"), `docs/interfaces/README.md` row 9, ADR-0005, ADR-0013, ADR-0016, B-001, TH-H4 in `lanes/qa/thresholds.md`, `lanes/fw/calibration_sim.py` line 46
- ADR-0021: an ADR is amended with a dated note, not rewritten; findings and run logs are history and stay as written

## Acceptance criteria

- [ ] Every pocket, tray and station id in the ICDs, the interfaces README, the bench pages, `thresholds.md` and `release/` is in the by-column numbering; the finding lists each change (file, line, old, new)
- [ ] ADRs that name an old id carry a one-line dated note giving the new id, without changing the decision
- [ ] `lanes/fw/calibration_sim.py` is moved to the new ids, or retired in favour of `simulation/twin/calibrate.py` with the reason and every reference to it updated
- [ ] A check (a test or a `release_checks.py` rule) fails if a live document names a pocket id outside the wall's range or an id that is a tray or the station in the wrong role; or the finding says why none is practical
- [ ] `simulation/twin/test_icd.py`, `software/recognition/test_icd06.py` and `python3 lanes/qa/release_checks.py` pass
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Moving the scratch pockets (T-0196)
- Findings, run logs and `human/REVIEW.md`'s older calls
