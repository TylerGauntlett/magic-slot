---
id: T-0124
title: Draw the magnetic cover fixings: seats for magnets on every cover that comes off
lane: cad
phase: F1
status: review
priority: 1
model: opus
depends_on: [T-0070]
needs: none
outputs: [cad/parts/bin_shell.py, cad/assembly.py, cad/tests/, lanes/cad/RECORD.md, lanes/cad/findings/T-0124.md]
claimed_by: R-20261205-1546-worker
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

- [x] Every cover ADR-0018 names is drawn with its magnet seats and a locating feature; no load-bearing joint relies on a magnet
- [x] Magnets and their mates are instances in `assembly.json` with a `S-` ID proposed to `bom`; the `cad` and `demo` checks pass, including the collision sweep
- [x] Each piece still fits the A1 (≤ 250 mm) and prints without supports, or the finding says what changed
- [x] The cad report's decision on how covers are fixed is updated; README pictures regenerated if the picture changed
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Choosing which covers come off (T-0070).
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0156-synth from Tyler's override O-1 of 2026-12-05.

## Amended by R-20261205-0802-synth (2026-12-05)

- From T-0121: the top rail's end seats sit on the end segments' rear and outer walls. If O-1 makes those walls covers, the seats must stay on a fixed piece.

## Amended by R-20261205-0916-synth (2026-12-05)

- ADR-0018 is merged (T-0070): the whole top (five lid plates) and the whole back (three covers, one per column, base to lid; the six back panels are redrawn) lift off on pairs of 6 × 3 mm disc magnets (S-041, two pairs per cover); fronts, tower and cap U-segments, bases and rails stay fixed. This task also redraws the back panels and the base seat, and removes the lid's rear groove.
- From the review of #123, to settle here: (1) a stated gap between a back cover's top and the lid, with an overlapping lip, because the rail drops 0.2 to 0.35 mm onto its seat and sags, and without a gap the lid lands on the cover and load goes through it; (2) the magnet seats as drawn do not fit: a 6 mm magnet in the rail's 6.0 mm slot has no keeper wall and sits behind 1.8 mm lips (the ADR asks for ≤ 1.0 mm gap), and a 3 mm wall's top edge needs a boss; (3) the lid plate is 3 mm: about 1.5 mm of sag per kg at its centre over 219 mm `[derived]` against 1.9 mm of room, so "things may be put on top" (ADR-0018) needs a rib or a stated limit; (4) the lid rests on the rail's top face, not on the 1.5 mm rib; (5) seats for the reed sensors where elec puts them (T-0071).
- Run `python3 demo/cad_sync.py` in the same pull request; CI renders the pictures.

## Amended by R-20261205-1516-synth (2026-12-05)

- Returned to the queue: the worker run that claimed this (#134) pushed only its claim and went quiet for six hours.
- T-0126 (merged) took the `cover_check.py` span correction and the ADR-0018 edits; lid sag and the gap between a back cover and the lid were left to this task. Keep lid magnets 10 mm from the home switch (T-0126's magnet note).
- T-0113 added pass mark TH-V1 for a cover (0.5 N, 15 N, 15°) and asks for a magnet-pair coupon to test (a): add the coupon to this task's parts if it is a few lines, or propose it.
