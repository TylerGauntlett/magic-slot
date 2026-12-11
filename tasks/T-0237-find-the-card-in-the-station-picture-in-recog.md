---
id: T-0237
title: Find the card in the station picture in the recognition code, as ICD-06 section 1a now says, and correct the field figure
lane: vision
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/recognition/, docs/interfaces/ICD-06-vision.md, lanes/vision/, lanes/vision/findings/T-0237.md]
claimed_by: R-20261211-1119-worker-T-0237
---

## Goal

T-0208 (merged) decided that the card stays at travel height for its picture and software finds it from its calibrated place and an empty-station picture (99 % confident on stand-ins against 8 % with today's code). ICD-06 is marked ready to freeze while that method exists only in `lanes/vision/BACKGROUND-SWEEP.md`'s sweep, not in `recog`.

## Context

- `lanes/vision/findings/T-0208.md`, `lanes/vision/BACKGROUND-SWEEP.md` (sections 7 to 9), `lanes/vision/station_geometry.py`, `docs/interfaces/ICD-06-vision.md` sections 1, 1a and 5
- `software/recognition/` and `test_icd06.py` (19 tests hold section 2 to the code; nothing holds section 1a)
- Review found: the field "146.6 × 84.1 mm" at ICD-06 line 29 and `lanes/vision/RECORD.md` line 76 does not fit 30.7 px/mm with square pixels (150.0 × 84.4 from the 41° field); the tag `[measured: BACKGROUND-SWEEP.md]` at ICD-06 line 50 is a desktop timing, not a bench result; the Finish row (line 48) still says the head is printed the walls' grey though the gap's brightness is now unspecified; `BACKGROUND-SWEEP.md:118` writes the gap 2.62 / 3.37 against 2.63 / 3.38 elsewhere
- From T-0185: ICD-06 line 165 says "the 1,200 test photos" (1,500 now) and does not name the workflow's `action` input

## Acceptance criteria

- [ ] `recog` finds the card from a stored station calibration (the 25 places and the empty-station difference, or a better method with its numbers) and the result is measured on the stand-in photos T-0208 used: confident share and confident-and-wrong, beside T-0208's 99 %
- [ ] A calibration record's shape is stated in ICD-06 (what is stored, when it is retaken) and a test holds section 1a to the code as `test_icd06.py` holds section 2
- [ ] Time per card on the full index is measured in CI and stated against the cycle's budget
- [ ] The five wording and figure defects above are corrected in ICD-06, `RECORD.md` and `BACKGROUND-SWEEP.md`; the same figure in ADR-0013 Amendment 1 line 182 is named for elec in the finding, not edited
- [ ] ICD-06 stays or stops being "ready to freeze" on what the code now does; say which
- [ ] `pytest software/recognition` and the `vision real` workflow pass
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The service storing and retaking the calibration (app, proposed, after this)
- The synthetic camera at the decided station (sim, proposed)

Created by R-20261210-1539-synth (2026-12-10).
