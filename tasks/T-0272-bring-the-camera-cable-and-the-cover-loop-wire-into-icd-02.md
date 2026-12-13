---
id: T-0272
title: Measure the camera cable along its drawn route and size the cover loop's groove for the wire in the register
lane: elec
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0269]
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, lanes/elec/, lanes/elec/findings/T-0272.md]
claimed_by:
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
