---
id: T-0178
title: Choose the cover sensor and place it on every cover
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, docs/decisions/ADR-0005-controller-and-power.md, lanes/elec/findings/T-0178.md]
claimed_by: R-20261210-0648-worker-T-0178
---

## Goal

T-0071 settled the pins, the tray inputs, the cable lengths and the cover loop's input, and decided only that the cover sensor is a two-wire reed. The part, its sensing magnet, its place on each of the eight covers and the wire's way past the magnet keepers were left for this task.

## Context

- `lanes/elec/findings/T-0071.md`; ICD-02 sections 2, 6 and 7; ADR-0018 Amendment 1 (the reed beside a fixed magnet pair cannot work; lids 5 mm, pairs 2.1 mm apart, 1.0 mm at the tower lid)
- `lanes/cad/magnet_pull.py` and T-0126's neighbour-magnet check; ADR-0027 (lids 196 mm, one per column; the loop passes through two contacts at each joint)
- Prices and stock by lookup: search first, fetch only URLs the search returned or that are in the repo

## Acceptance criteria

- [ ] One sensor part and one sensing magnet chosen, with operate and release distance read from the maker's page, price and stock read
- [ ] A place for the sensor and magnet on each cover (five lids, three back covers; and per add-on column), each shown not to be switched by the holding magnets next to it, with the working
- [ ] The wire's path from each sensor to the loop, past the keepers, with lengths added to `lanes/elec/scripts/cable_runs.py`
- [ ] What cad must draw (seats) and what bom must add, as exact figures
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Drawing the seats (cad)
- Re-running the cable lengths for the moved track motor (T-0179)

Created by R-20261206-0334-synth (2026-12-06).
