---
id: T-0511
title: Bring the release manifest's status column up to date, and hold it by a check so it cannot go stale before the order point
lane: sys
phase: F1
status: review
priority: 3
model: opus
depends_on: []
needs: none
outputs: [release/MANIFEST.md, lanes/sys/check_manifest.py, .github/workflows/release-checks.yml, lanes/sys/findings/T-0511.md]
claimed_by: R-20261230-0017-worker-T-0511
---

## Goal

`release/MANIFEST.md` is the index of the final deliverable, and its status column is behind: the parts row still says 39 rows and no machine total, and the introduction says only the firmware row is in CI.
Tyler reads this page at the order point. Bring it up to date and make the figures it states impossible to leave stale.

## Context

- `lanes/sys/findings/T-0470.md`, Proposed next tasks (first bullet)
- `release/MANIFEST.md`; rows added since by T-0473 (print plan, print set) and the firmware row
- `lanes/qa/release_checks.py` (the form of a check), `release/bom/bom.csv` and `lanes/bom/build_bom.py`, `release/print/print-plan.md`, `meta/order_point.py` (what OP-8 to OP-10 already read)

## Acceptance criteria

- [x] Every row's status says what is in the folder today and which workflow holds it; the introduction names the rows CI checks.
- [x] A figure the page states (row counts, totals, plates) is either generated or compared by `release checks` against its source, with a test that plants a stale figure. Prefer pointing at the source over copying the number (as T-0470 did for the architecture's cost).
- [x] `board`, `release checks` and `bom` pass.
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Whether a cancelled `run lock` run can leave a claim unchecked (kept as a proposal). Publishing a release.

Created by R-20261229-0122-synthesizer (2026-12-29) from the review of T-0470 (#708).
