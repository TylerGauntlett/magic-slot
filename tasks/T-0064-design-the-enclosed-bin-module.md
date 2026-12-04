---
id: T-0064
title: Design the enclosed bin module: corridor, rail per bin, mast
lane: mech
phase: F1
status: todo
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, simulation/twin/params.py, lanes/mech/findings/T-0064.md]
claimed_by:
---

## Goal

ADR-0015 makes the machine closed, stackable bins with the track and retriever inside a back corridor and the feed and retrieved piles on top. Decide the mechanics: corridor depth, how each bin carries its length of X rail and how segments join, the mast (segmented per level or one piece), where the arm retracts, where tube and cables run, and whether the feed pile sits in a plain top pocket or is raised. Take the next free ADR number.

## Context

- `docs/decisions/ADR-0015-enclosed-modular-bins.md` (requirements and open questions), `docs/decisions/ADR-0003-axes.md`, `docs/decisions/ADR-0002-pick-head.md`
- `lanes/cad/findings/T-0057.md` (49.2 mm headroom), `human/bench/B-002-pick-rig.md` (head geometry), `demo/README.md`
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] Each open question in ADR-0015 that names T-0064 is decided, with the alternative and the cost to switch
- [ ] A section drawing or dimension table shows mast, carriage, retracted head, tube and cables fitting the corridor, bin ≤ 250 mm in every direction
- [ ] Adding a bin sideways and adding a level are each described step by step, with what must be re-calibrated
- [ ] Enclosure values in `simulation/twin/params.py` updated; `python3 demo/build.py --check` passes
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0625-human-assist from ADR-0015 (Tyler's direction, 2026-12-04).

## Added 2026-12-04: caddies (ADR-0015 addendum)

Tyler chose lift-out caddies for the feed, retrieved and reject piles, with the retriever-raised version as an
upgrade the caddy is shaped for. Also decide and record:

- [ ] How a caddy seats within ±0.7 mm every time (features, and how the machine detects a missing or unseated caddy)
- [ ] The hook lip and detent, the usable raise (≤ about 45 mm inside the headroom) and the arm load for a full caddy; a step proposed for B-002 that measures arm deflection and lift force with 250 g at full reach
- [ ] `CADDY_*` values in `simulation/twin/params.py` updated
