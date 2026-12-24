---
id: T-0406
title: Draw the two cable chains as the bought part, with what holds each end, so the wires' way from the cart and the mast to the board is in the blueprint
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/parts/, cad/assembly.py, cad/manifest.lock.json, demo/cad_positions.json, lanes/cad/findings/T-0406.md]
claimed_by: R-20261224-0856-worker-T-0406
---

## Goal

The track loop and the mast loop of S-039 (the 10 × 10 mm cable chain) stand in `cad/` and the blueprint at their real size, each with a drawn fixed end and moving end, so the collision sweep sees them, the order point's "no part is a box, every bought part is drawn" can be judged for them, and the assembly guide has something to write its steps from.

## Context

- `lanes/docs/findings/T-0378.md`, "Left open": `W11` to `W14`, the motor leads and the air tube reach the board through cable chains that no step or drawing lays (the line in `lanes/cad/INBOX.md` "from T-0378")
- ICD-02 section 6, rows "Track loop" and "Mast loop" (fixed end, lanes, moving end, radius, the 600 mm length for every width); read those rows and the paragraph under them only
- `release/bom/bom.csv` row S-039 (one metre, R18); ADR-0016 for the corridor behind the lift screw
- `lanes/mech/base_layout.py` (the wire lane and its jogs in the tower base), `simulation/blueprint/collide.py` (`ACCEPTED` is empty and stays so)
- Read the bench pages' `Status:` first: say in the finding whether any bench print changes

## Acceptance criteria

- [ ] Each loop is a part or an assembly of links in `cad/`, named with its `S-` row, at ICD-02's fixed end, lane and moving end, drawn at home and at the far end of its travel; `demo/build.py --check` passes and the demo shows both.
- [ ] What holds each of the four ends is drawn: a printed seat, screw holes in a piece that exists, or the chain's own end bracket with its screws named from the register. A new printed piece gets its `P-` row in ADR-0012 section 7 and its row in `release/guide/ASSEMBLY.md`'s parts table in this pull request (PROTOCOL, T-0370).
- [ ] The sweep runs with both chains as obstacles through the whole travel at 2, 3 and 4 columns with no accepted conflict; if the chain as bought (R18, 1 m cut in two) cannot follow ICD-02's route, the finding says what must change and routes it to `elec` and `bom`.
- [ ] The 600 mm and 333 mm lengths are checked against the drawn route; a difference goes to `elec` (ICD-02) as an impact, and `elec cables` stays green.
- [ ] Finding with evidence tags, Impacts (docs: the steps that lay the chains; bom: any screw or bracket), Proposed next tasks and Judgment calls.

## Out of scope

- The guide's steps; the wires inside the chain as separate bodies; the channels in the bases (T-0309).

Created by R-20261224-0734-synthesizer (2026-12-24) from the review note of T-0378 (#493): a part the one order buys had no drawing and no place, and the lane had room.
