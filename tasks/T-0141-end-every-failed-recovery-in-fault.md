---
id: T-0141
title: Make every motion error during recovery, start-up and restart end in FAULT, never a raw exception
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [software/service/, lanes/app/findings/T-0141.md]
claimed_by: R-20261205-1620-worker
---

## Goal

The review of T-0105 (#128) reproduced three ways for a motion error to escape the service as a raw exception, leaving the state machine mid-move with a card held and no `FAULT`. Close them, and decide on purpose what a restart does with a held card.

## Context

- `lanes/app/findings/T-0105.md`, `software/service/STATE_MACHINE.md` section 10, `software/service/motion.py`
- `sync/runs/R-20261205-1516-synth.md` (review of #128)
- `docs/interfaces/ICD-03-motion.md` section 3 (error names), `docs/interfaces/ICD-05-catalog.md` (journal phases)

## Acceptance criteria

- [ ] `_recover` handles any motion error, not only `HomeFailed`: `fault_cleared()` with the switch still broken and a card held ends in `FAULT` with the state consistent (test against the twin)
- [ ] `Machine(twin, db)` constructed in that condition does not raise: it comes up in `FAULT` (test)
- [ ] `HOME` failing at `BOOT` and in `loose_resolved` ends in `FAULT`, not an exception to the caller (tests)
- [ ] A restart while in `FAULT` with a card held and a working switch: either the move finishes only after a person confirms, or the finding states as a judgment call why finishing unprompted is right; the call 'FAULT is not kept across a restart' (T-0105) is confirmed or replaced by a journal phase
- [ ] `STATE_MACHINE.md` line 323 no longer says 'median of three touches' (TH-H2 was restated by T-0113: a three-sample touch, valid only after T-0137)
- [ ] `python3 -m pytest -q software/service` passes
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Sending `TOUCH EXPECT=` (waits for T-0137 and T-0140)
- The cover loop (ADR-0018) in the state machine
