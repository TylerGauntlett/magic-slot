---
id: T-0576
title: Hold the calibration's minutes in ICD-04, the state machine page and the user manual to ICD-03, by the same check
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0531]
needs: none
outputs: [lanes/qa/release_checks.py, lanes/qa/findings/T-0576.md]
claimed_by: R-20270101-0822-worker-T-0576
---

## Goal

How long a calibration of the wall takes (two, three and four columns) stands in ICD-04, `STATE_MACHINE.md` and `USER_MANUAL.md` as a copy of ICD-03 section 6 (b). T-0523 had to correct the copies by hand.
A new search then turns `release checks` red until they follow, as T-0531 did for the bench pages.

## Context

- `lanes/qa/findings/T-0531.md`, "Quoted figures that stay unheld" and "Proposed next tasks"
- `MARK_TEXTS` and `expected_marks()` in `lanes/qa/release_checks.py`: `min2`, `min3` and `min4` are read from ICD-03 already
- `docs/interfaces/ICD-04-service-api.md` (`calibration_lost`), `STATE_MACHINE.md`, `release/guide/USER_MANUAL.md` ("Expect about ... minutes")

## Acceptance criteria

- [ ] The check fails, naming the page and the figure, when one of the three times differs between ICD-03 and any of the three pages; the self-test shows each failing.
- [ ] ICD-04's dated change log is history and is not held. The finding says which other copies of these times were looked for and found.
- [ ] No guide's words change (T-0570 reads them), unless a figure is wrong.
- [ ] `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Running the calibration in CI. Moving any time or pass mark.

Created by R-20261230-2320-reviewer (2026-12-30) from T-0531's finding (#810).
