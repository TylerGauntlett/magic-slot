---
id: T-0600
title: Draw the pick head with a short barb fitting and a silicone link, or show what stops it, before the mount plate is sliced
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0594]
needs: none
outputs: [cad/parts/_head_tube.py, cad/parts/pick_head.py, lanes/cad/findings/T-0600.md]
claimed_by: R-20270101-0302-worker-T-0600
---

## Goal

By calculation the head with its 4 mm air tube misses B-002's TH-P10 (106 g at the trip against 80, 229 g at full travel against 150, T-0586), and no silicone link fits behind the bought fitting S-012 (T-0594). With a barb fitting SMC M-5AU-4 in the same port a link would have 1.37 mm of air and come to 75 g and 110 g `[derived from assumed]`. That is the tube's way only. After this task the head is drawn with it, or the finding names what stops it.

## Context

- `lanes/cad/findings/T-0594.md`: the last row of the table, "The barb row is a calculation of the tube's way only", the evidence on M-5AU-4; `lanes/cad/tube_ways.py` `LINKS`, `sloped()`, `BARB_X`
- `lanes/cad/findings/T-0586.md`; `cad/parts/pick_head.py` `tube_guide()`, `TG_CLIP`, the cage's slot for the fitting's button
- `release/bom/bom.csv` S-011, S-012 (two, so look up where the other one goes), S-013

## Acceptance criteria

- [ ] The barb's outside size and its length over the seat are read from SMC's own drawing (`demo-datasheets` renders such pages) or stay `[assumed]` with the reason; whether a 3 mm bore goes on and holds is said.
- [ ] The sloped clip, the cage's slot, the fitting's seat and the turn behind the clip are checked on the solids: `check_bow()`, `check_wall()` and `check_guide()` or their like, held by tests.
- [ ] A judgment call: the barb and link as the machine's first way, as a second way the same print takes, or not at all. A head that only passes by calculation is no proof: B-002's scale still decides.
- [ ] If drawn: parts, register row, order page, blueprint and the sizes other lanes read (`cable_runs.py` `head_tube()`) agree. No order is placed or marked approved. If the assembly guide's steps at the head change, a docs task for them is made and joins T-0570's `depends_on`. If not drawn, no piece changes.
- [ ] `cad`, `demo`, `bom`, `elec cables`, `release checks`, `board` pass where they start. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- An elbow fitting with a new cage. The guide's text: T-0588 (#851, in review) writes it for the head as it is now. The bench page (T-0589).

Created by R-20270101-0058-reviewer (2027-01-01) from the review of T-0594 (#846). T-0572 (the slicer's figures) and T-0570 (the cold read of the guides) wait for it, since both would be done twice.
