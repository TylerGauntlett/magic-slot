---
id: T-0282
title: Hold the station's 25-place grid with a test, say what the 100 % assumes, and make the CI timing step fail when it should
lane: vision
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/recognition/, docs/interfaces/ICD-06-vision.md, lanes/vision/, .github/workflows/vision-index.yml, lanes/vision/findings/T-0282.md]
claimed_by: R-20261222-0710-worker-T-0282
---

## Goal

T-0237 (merged, #316) put the card-finding method into `recog` with a stored station calibration. Its review passed it and left four gaps between what ICD-06 says and what the tests and CI hold.

## Context

- `lanes/vision/findings/T-0237.md`, `software/recognition/recog.py` (`StationCalibration.candidates`, `calibrate`, `locate_on_difference`), `software/recognition/test_station.py:41-54`, `lanes/vision/background_sweep.py:211-216`, `software/recognition/RESULTS-station.md`, `.github/workflows/vision-index.yml:106-112`, ICD-06 line 58 and "The station calibration record"
- What review found:
  1. With `candidates` returning only the difference outlines (the grid dropped), `test_station.py` stays green (29 passed). Half of the documented method can be deleted unnoticed.
  2. The sweep's 100 % (black) uses a calibration built by hand from the drawn place and the exact empty picture, not through `recog.calibrate()`. The one measurement through a real three-card calibration is CI's 39 of 40, where the place came out 1.76 mm off at the worst corner, more than the ±1.45 mm the grid spans. ICD-06 does not say the 100 % assumes a perfect calibration, and in practice the method leans on the difference picture.
  3. The CI step prints the timing and the confident count and fails on neither; `RESULTS-station.md` is a hand copy; the step's `apt-get install tesseract-ocr` turns the job red on a mirror outage.
  4. Tags outside the allowed forms in the finding's evidence (`[verified: this run, local]`, a run number with no URL or date); "about three times faster" for `hamming` has no measurement.

## Acceptance criteria

- [ ] A test in which the difference picture fails (say, a card the colour of the station's floor) and the grid must carry; it fails when the grid is dropped.
- [ ] The sweep (or a test) measures the method through `recog.calibrate()` on three or more stand-in cards, and ICD-06 states both figures and what each assumes; if the calibrated place can be more than the grid's span off, say whether the grid widens, more cards are used, or the difference picture is the method, and record it as a judgment call.
- [ ] The CI step fails when the mean time per card passes a stated limit or a confident answer is wrong, and writes its figures to the job summary; `RESULTS-station.md` says which run it copies or is removed. The step does not fail on a package mirror outage alone.
- [ ] Point 4 corrected where the files are vision's.
- [ ] `pytest software/recognition` and `vision real` pass; ICD-06 says whether it is still ready to freeze, with a change-log line; every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The service taking, storing and retaking the calibration (app, proposed)
- Hashing fewer places first (vision, proposed; only if B-001 Part B finds the Pi over TH-R4)
