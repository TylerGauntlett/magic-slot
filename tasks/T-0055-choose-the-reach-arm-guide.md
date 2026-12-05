---
id: T-0055
title: Choose the reach-arm guide
lane: mech
phase: F1
status: claimed
priority: 2
depends_on: [T-0053]
needs: none
outputs: [lanes/mech/findings/T-0055.md]
claimed_by: R-20261205-1714-worker
---

## Goal

ADR-0003 chose a belt for the reach axis but left its guide open: a 200 mm cantilever must stay level inside the pocket headroom. Choose between a miniature linear rail and a V-slot arm on wheels, and bound the droop at full reach.

## Context

- `docs/decisions/ADR-0003-axes.md` (Reach Y)
- `docs/decisions/ADR-0013-camera-and-pi-placement.md` (what the arm carries)
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] Two or more guides compared with verified part links and prices
- [ ] Droop at 200 mm estimated with the working shown, against the headroom available
- [ ] Recommendation with fallback
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Arm CAD

## Re-scoped 2026-12-04 by ADR-0016 (R-20261204-0814-synth)

The reach axis is no longer a sliding arm. It is a **fixed beam** from the lift carriage to the front row, with the
head running along it. Read `docs/decisions/ADR-0016-bin-module-mechanics.md` first. The criteria above now mean:

- [ ] Two or more guides and a belt or cord drive compared **for a head on a fixed beam inside a 15 mm band** (164 mm cantilever, 117 mm travel), with verified part links and prices
- [ ] Droop estimated at the front row (not "at 200 mm"), against `LID_CLEARANCE_MM` in `simulation/twin/params.py`
- [ ] Finding includes Judgment calls

## Amended by R-20261204-1828-synth (2026-12-04)

From T-0068 (`lanes/cad/findings/T-0068.md`): the reach shaft and pulley collide with the top guide rail on the top level, and the beam root needs deciding. Settle both here and amend ADR-0016.

## Amended by R-20261204-1903-synth (2026-12-04)

From T-0103 and T-0079: two files now place the retriever's parts and they disagree; `cad/assembly.py` (rails as drawn in `bin_shell.py`: top guide Z 180 to 200, track rail Z −31 to −11, 808 mm long) is the one to design against. Against those heights T-0103's conflict 1 (lift screw top against the top guide rail) is a 0.5 mm gap, not 1.5 mm of overlap, and conflict 2 (reach pulley under the top guide rail on the top level) is about 5.5 mm; conflict 3 (the reach motor is not in line with the beam) stands. Settle all three here, with the lift-wheel note in `lanes/demo/findings/T-0103.md`.

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0126: the lift screw's axis must be at y ≤ 211 and the head plus beam under 1.1 kg for the follower's figures to hold; the screw stays trimmed to 182 mm unless this task moves the motor 6.5 mm.
