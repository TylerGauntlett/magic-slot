---
id: T-0114
title: Run the first release checks in CI: assumed values, unknown part IDs, the register and the guides
lane: qa
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [.github/workflows/, lanes/qa/release_checks.py, lanes/qa/findings/T-0114.md]
claimed_by: R-20261209-0449-worker-T-0114
---

## Goal

The qa report's third decision is that every gate criterion gets a named check. None is built. Build the first set, reporting but not yet failing where the release is honestly unfinished.

## Context

- `lanes/qa/RECORD.md` (decision 3), `lanes/qa/findings/T-0039.md` (proposed next tasks 1 and 4)
- `release/bom/build_bom.py --check` and `lanes/docs/check_guides.py` are run by no workflow; `check_guides.py` has three known gaps that T-0115 fixes in lane `docs`
- A workflow file on a branch can be edited by that branch (T-0078, C-104): say what that means for these checks
- `lanes/qa/LANE.md`, `lanes/qa/INBOX.md`

## Acceptance criteria

- [ ] A workflow runs `build_bom.py --check` and `check_guides.py` on every pull request and fails when they fail
- [ ] A script lists every `[assumed]` under `release/` and every `S-`, `P-` or `F-` ID used anywhere under `release/` or `human/bench/` that has no register row; CI prints the list and fails only on a count higher than a committed baseline
- [ ] `board.py validate` (or the new script) rejects a task at `review` or `done` with no finding or no run log, and a duplicate run id; existing tasks pass or are listed as exceptions with the reason
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1903-synth from the findings merged on 2026-12-04.

## Amended by R-20261205-0802-synth (2026-12-05)

- ADR-0023 lines OP-8 to OP-11 point at these checks: print, per OP line, met or not (T-0138 builds the whole fourteen-line report on top).
