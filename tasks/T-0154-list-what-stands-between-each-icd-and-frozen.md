---
id: T-0154
title: List what stands between each interface document and Frozen
lane: sys
phase: F2
status: claimed
priority: 2
model: fable
depends_on: []
needs: none
outputs: [docs/interfaces/README.md, lanes/sys/findings/T-0154.md]
claimed_by: R-20261205-1845-worker
---

## Goal

G1 is ticked. G2 needs every ICD in `docs/interfaces/` at Frozen and the end-to-end suite green. Six ICDs are at Draft with known conflicts spread over the digest's watch list. Make the freeze plan: per ICD, each open conflict, the task that closes it (or a proposed one), and the order the freezes can happen in.

## Context

- `meta/PHASES.md` (F2), `docs/decisions/ADR-0021*` (what the freeze covers), `sync/DIGEST.md` cross-lane watch list
- `docs/interfaces/`; T-0139 also edits the index: build on it if merged

## Acceptance criteria

- [ ] A table per ICD in the index or the finding: open conflict, evidence (file and line), closing task or proposed task, owner lane
- [ ] A proposed order of freezes and what each needs from T-0045
- [ ] No ICD's status is changed by this task
- [ ] Proposed tasks are one session each and name their lane
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Resolving the conflicts
- Ticking G2
