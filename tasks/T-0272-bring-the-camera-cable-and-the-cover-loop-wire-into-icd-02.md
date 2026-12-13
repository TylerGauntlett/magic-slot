---
id: T-0272
title: Measure the camera cable along its drawn route and size the cover loop's groove for the wire in the register
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0269]
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, lanes/elec/, lanes/elec/findings/T-0272.md]
claimed_by: R-20261213-0849-worker-T-0272
---

## Goal

Two drawn or bought facts are ahead of the electrical interface. The camera's 200 mm flat cable no longer runs straight (T-0217 measured 123 to 137 mm on its route, and T-0269 moves the route again); and the cover loop's wire is 1.2 mm over its insulation (T-0232), so the 1.5 mm groove in ICD-02 section 6 takes one wire, not the two that go out and back.

## Context

- `lanes/cad/findings/T-0217.md`, `lanes/cad/findings/T-0269.md` (when merged), `lanes/elec/pi_reach.py` (stale against the drawn station)
- `lanes/bom/findings/T-0232.md` (Impacts on elec and cad), ICD-02 sections 6 and 8, T-0270 (cad draws the channels)

## Acceptance criteria

- [ ] `pi_reach.py` measures the camera cable along the route as drawn after T-0269 and the result, with its slack, is in ICD-02; if 200 mm does not reach with slack, the finding proposes the cable to bom.
- [ ] ICD-02 section 6 states a groove that takes the wires sharing it, or one wire a groove, with the wire's size tagged.
- [ ] `check_pins.py` and the `elec` checks pass; this task merges `main` first if T-0240 or T-0243 has edited ICD-02.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The station's lights (T-0240); the bases as drawn (T-0243)

## Amendment (synthesizer R-20261213-0606-synth, 2026-12-13)

T-0269 is merged (#313). From its review:

- The script is at `lanes/elec/scripts/pi_reach.py` (not `lanes/elec/pi_reach.py`); line 31 still measures a straight line from the camera.
- The route to wire to is `photo_station.cable_route()`: the bay run is 55.61 mm from the socket's edge to the floor's underside at (52, 116.5, 0); from there to the Pi's socket at (64, 81.5, −28) review got 125.0 / 131.9 / 138.9 mm in all at routing factors 1.15 / 1.3 / 1.45, with 16 mm of fold allowance `[assumed]`, against the 150 mm limit and the 200 mm cable. Re-derive, do not copy.
- [ ] ADR-0013 Amendment 2 (line 299) cites "ICD-02 section 5" for the 150 mm limit and `pi_reach.py:40` says section 3: the finding says which is right (T-0274 corrects the ADR).
- T-0274 (cad) looks up the flat cable's bend limit; if this task runs first, look it up here and tag it.
