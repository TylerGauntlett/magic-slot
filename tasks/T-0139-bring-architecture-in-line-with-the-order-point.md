---
id: T-0139
title: Bring the architecture's build stages and ADR-0014 in line with the one order, and close three index rows
lane: sys
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/ARCHITECTURE.md, docs/decisions/ADR-0014-autonomous-lanes.md, docs/decisions/ADR-0012-f1-reconciliation.md, docs/interfaces/README.md, README.md, human/INBOX.md, lanes/sys/findings/T-0139.md]
claimed_by: R-20261206-1016-worker
---

## Goal

ADR-0023 moved bench proof from G3 to F4 and made G3 the order point. `docs/ARCHITECTURE.md` section 5 still maps B-001 and B-002 to F3 on orders O-001 and O-002, and ADR-0014 decision 5 still says G3 needs bench results. Three small index rows are also open.

## Context

- `docs/decisions/ADR-0023-one-order-at-the-order-point.md`, `meta/PHASES.md`
- `sync/runs/R-20261205-0802-synth.md` (review of #120, the list of stale places)
- `lanes/cad/findings/T-0121.md` (P-011), `lanes/app/findings/T-0092.md` (conflict 10)

## Acceptance criteria

- [ ] `docs/ARCHITECTURE.md` section 5 matches `meta/PHASES.md`; the change is noted in `human/INBOX.md` for the synthesizer to list in `human/REVIEW.md` section 6
- [ ] ADR-0014 decision 5 carries a dated "superseded by ADR-0023" note (the ADR's text is not rewritten)
- [ ] ADR-0012's ID table lists P-011 (assembly prop) and F-002; the docs lane's proposed shell IDs start at P-012
- [ ] `docs/interfaces/README.md` conflict row 10 closed with its evidence (ICD-05 3.6, `software/service/test_icd03.py`)
- [ ] Root `README.md` no longer says Tyler "approves orders" in a way that reads as a pending step; `meta/PHASES.md` says "one order" as the lane's reading of his words, with his sentence quoted
- [ ] `python3 meta/board.py validate` passes
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from the review of T-0118 (#120).

## Amended by R-20261205-0916-synth (2026-12-05)

- ADR-0018 (T-0070): close conflict 11 in `docs/interfaces/README.md`; ICD-01 names the covers.
