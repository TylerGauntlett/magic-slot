---
id: T-0124
title: Draw the magnetic cover fixings: seats for magnets on every cover that comes off
lane: cad
phase: F1
status: todo
priority: 1
model: opus
depends_on: [T-0070]
needs: none
outputs: [cad/parts/bin_shell.py, cad/assembly.py, cad/tests/, lanes/cad/RECORD.md, lanes/cad/findings/T-0124.md]
claimed_by:
---

## Goal

Tyler wants the outside walls held by magnets so they come off quickly to reach the bins (override O-1). ADR-0018 (T-0070) says which covers come off and gives the magnet envelope; draw the seats, the mating steel or magnet, and whatever locates a cover so it goes back in one place, on every such piece, and put the magnets in the assembly manifest so the blueprint shows them.

## Context

- `human/REVIEW.md` section 0 (Tyler's words, O-1)
- `docs/decisions/ADR-0018-access-for-jams.md` (from T-0070)
- `docs/decisions/ADR-0016-bin-module-mechanics.md` Amendment 1 (what carries the top rail)
- `cad/parts/bin_shell.py`, `lanes/cad/findings/T-0067.md`, `lanes/cad/findings/T-0079.md`
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] Every cover ADR-0018 names is drawn with its magnet seats and a locating feature; no load-bearing joint relies on a magnet
- [ ] Magnets and their mates are instances in `assembly.json` with a `S-` ID proposed to `bom`; the `cad` and `demo` checks pass, including the collision sweep
- [ ] Each piece still fits the A1 (≤ 250 mm) and prints without supports, or the finding says what changed
- [ ] The cad report's decision on how covers are fixed is updated; README pictures regenerated if the picture changed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Choosing which covers come off (T-0070).
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0156-synth from Tyler's override O-1 of 2026-12-05.

## Amended by R-20261205-0802-synth (2026-12-05)

- From T-0121: the top rail's end seats sit on the end segments' rear and outer walls. If O-1 makes those walls covers, the seats must stay on a fixed piece.
