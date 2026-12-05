---
id: T-0147
title: Draw ADR-0016 Amendment 2: the roller on the mast cap, the drop-in rail sockets, 800 mm rails and the 236 mm column
lane: cad
phase: F1
status: review
priority: 1
model: opus
depends_on: []
needs: none
outputs: [cad/parts/, cad/bought/, cad/assembly.py, cad/tests/, demo/cad_positions.json, demo/components.json, lanes/cad/RECORD.md, lanes/cad/findings/T-0147.md]
claimed_by: R-20261205-1745-worker-cad
---

## Goal

T-0126 decided what rides the top rail (Tyler's override O-3): a printed mast cap carrying a roller of two MR52ZZ bearings on a 2 × 10 mm pin that bears on the rear lip of the top rail's slot, and both rails dropping into 40 mm open-topped sockets on the fixed tower and cap segments. None of it is drawn: `main` still shows an 808 mm rail, 20 mm seats and a follower box.

## Context

- `docs/decisions/ADR-0016-bin-module-mechanics.md` Amendment 2 (B1 to B5), `lanes/mech/findings/T-0126.md`, `lanes/mech/section_check.py`
- `sync/runs/R-20261205-1516-synth.md` (review of #129): **B5 allows a printing gusset under the tower socket's front web (y 217 to 219); with the mast in the well the lift screw (x about −93, y 213.5 to 221.5, top z 176) passes there, so a gusset deeper than 2 mm hits it**
- T-0112 (the retriever is in the manifest as envelopes), T-0121 (the seats this replaces)

## Acceptance criteria

- [ ] Mast cap with the roller, the two sockets with snap and stop, rails at 800 mm and the column at 236 mm are drawn and in the manifest; T-0121's rear-slot rib is gone; `mast` and `GUIDE_H` agree between `section_check.py` and the CAD
- [ ] The roller's bearings and pin are bought-part models or envelopes with `demo/components.json` entries
- [ ] The follower rides the rail over the whole track travel in the collision sweep with zero interferences; the gusset under the tower socket clears the lift screw (a check that fails if it does not)
- [ ] `shelf_sag()` takes the 1.49 N m moment T-0126 gives; the interference, pocket and completeness checks pass; `python3 demo/cad_sync.py` run
- [ ] The cad report gains a line; the page shows the top rail doing something
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Register rows for the bearings and pin and the S-023 cut list (T-0102)
- The magnetic covers (T-0124)

## Amended by R-20261205-1624-synth (2026-12-05)

- From the review of T-0124 (covers, merged): the lid boss at the tower and the cap (y 195 to 216) ends 1 mm from the socket's front web (y 217 to 219) and the gusset B5 allows; draw both so they clear. The sockets change how the twelve keepers go into the rails (T-0124 assumed T-0121's rear-slot seats): state the assembly order. With T-0126's rail sag (1.13 mm per 5 kg) the 1.0 mm cover-to-lid gap closes near 2.9 kg on a lid's rear edge and the lid's own limit is nearer 2.2 kg than 2.7 `[derived from assumed, reviewer's arithmetic]`: recompute and state one figure (T-0153 puts it in ADR-0018). The keeper has 0.4 mm of floor and about 0.65 mm of wall at the seat: thicken it or add it to the B-003 coupon list.
