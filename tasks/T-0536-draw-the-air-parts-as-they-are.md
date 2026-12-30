---
id: T-0536
title: Draw the air parts on the page as they are, with the pump and valve recognisable at their published sizes
lane: demo
phase: F1
status: review
priority: 2
model: opus
depends_on: [T-0524]
needs: none
outputs: [cad/bought/, demo/components.json, lanes/demo/RECORD.md, lanes/demo/findings/T-0536.md]
claimed_by: R-20261230-0348-worker-T-0536
---

## Goal

ADR-0026 (Tyler's O-4) says every bought part is drawn as it is. The six air parts are still boxes and cylinders: the cup, its fitting, the tee, the vacuum sensor, the pump and the valve. After this task the page shows
each as a recognisable part. It is part of what the order point's OP-7 waits for by hand.

## Context

- `lanes/demo/findings/T-0504.md`; `lanes/demo/findings/T-0127.md`, the family table's row 6 and N4
- ADR-0026, decisions 1 to 6; `demo/README.md`, the `model` key; T-0524's finding for the bytes left
- T-0534 changed both parts: the pump is Kamoer's KVP04-1.1-24 (S-007), the valve Clippard's EV-3-24 (S-089, with two fittings S-090); `lanes/mech/findings/T-0534.md` has their pages and sizes. B-002 still measures the pump's ports and underside;
  T-0541 draws the valve's screws. T-0533 moved the tube (S-011) to white, from another seller: `demo/components.json` still cites the old one's page
- T-0535 did the same for the boards: a model may have several bodies, one a colour, 60 kB for all of them together (`demo/README.md`); makers' sheets are rendered in CI by `demo-datasheets`
- Also here, from T-0539 (`lanes/cad/findings/T-0539.md`): the eight V-wheels in `demo/components.json` cite another maker's wheel as `[verified]`; S-024 is VXB's kit now, whose wheel is `[assumed]`

## Acceptance criteria

- [ ] The cup, the fitting, the tee and the vacuum sensor are drawn from models whose dimensions carry `[verified: <url>, <date>]`, or `[assumed]` with the page looked for named in the finding.
- [ ] The pump and the valve are drawn recognisably (body, motor or coil, ports) inside the boxes they have now, published sizes `[verified: <url>, <date>]` and the rest `[assumed]` until B-002; the numbers sit in one place, so B-002's result changes one file.
- [ ] The cup and its fitting still move with the head; no new conflict and no accepted exception in the collision sweep.
- [ ] The eight wheels' `size_tag` says what T-0539 found, and the report's count of `[verified]` envelopes follows.
- [ ] `lanes/demo/RECORD.md`: the family table, the count of models and "What it does not show yet" say what is true; `demo/README.md` agrees.
- [ ] `cad`, `demo`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The boards and the power parts (T-0535). The cup shortening on a pile, or the pump and valve shown running. The pump's seat (T-0413) and the valve's screws (T-0541).

Created by R-20261229-1643-reviewer (2026-12-29) from review of T-0504 (#750).
