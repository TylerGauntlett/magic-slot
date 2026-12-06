---
id: T-0176
title: Say what the end-to-end suite covers of each interface document, and add the suspect-pocket path, the missing commands and one refusal
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [simulation/e2e/, .github/workflows/sim-e2e.yml, lanes/sim/findings/T-0176.md]
claimed_by: R-20261206-0906-worker
---

## Goal

Review of T-0045 found the suite proves 'the catalog is right' but hardly 'a mismatch is reported': with suspect-marking disabled 17 of 18 tests still pass, and no pocket is re-verified in any of 20 runs. It calls 8 of ICD-03's 11 commands and none of its seven refusals, and the FAULT state is never entered. Close those holes and write the coverage down.

## Context

- `sync/runs/R-20261206-0334-synth.md` (review of T-0045: mutation A, the instrumented call counts, coverage by ICD)
- `lanes/sys/findings/T-0154.md` (the 'needs from the suite' column of the freeze plan); `lanes/qa/thresholds.md`
- T-0100 (in review as #176 when this was written) lets the twin fail a command on demand: use it if merged instead of monkeypatching
- `TRAY_RELEASE` is going away (ADR-0016 Amendment 4, T-0165): do not add a scenario for it

## Acceptance criteria

- [ ] `simulation/e2e/COVERAGE.md`: one table per ICD (01 to 06) saying what the suite exercises, generated or checked by a script
- [ ] Scenarios that force a real suspect pocket (unclear source, unresolved double, jam) with the repair path run; the suite fails when `Machine._mark` is made a no-op (show the mutation result)
- [ ] `PARK` and `SET_POCKET_OFFSET` are called and at least one `E_` refusal and one FAULT with recovery occur in a scenario
- [ ] The double count for any remaining expected failure covers the pulls only
- [ ] `sim-e2e.yml` path filters include ICD-01, ICD-04, ICD-06 and `lanes/qa/thresholds.md`; the rates in `harness.py` are read from, or asserted equal to, `thresholds.md`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Klipper in the loop (T-0175)
- An HTTP service for ICD-04 (app)

Created by R-20261206-0334-synth (2026-12-06).
