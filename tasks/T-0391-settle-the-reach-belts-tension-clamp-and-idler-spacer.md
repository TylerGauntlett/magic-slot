---
id: T-0391
title: Settle the reach belt's tension, its clamp's grip and the idlers' 0.5 mm spacer
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0375]
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/findings/T-0391.md]
claimed_by: R-20261224-0638-worker-T-0391
---

## Goal

The reach belt can be put on, tightened and trusted: how tight, how the builder can tell, whether its clamp holds, and which spacer stands under the bearings.

## Context

- `lanes/docs/findings/T-0375.md`, Impacts (mech) 1 to 3; `release/guide/ASSEMBLY.md` steps 6.12, 7.10, 9.2, 9.3 and 9.8, whose `OPEN`s name these questions
- ADR-0016 Amendment 3 C3 and C6 item 2 (loop, idlers, spacer), C7 item 1 (15 N a strand `[assumed]`); `cad/parts/beam_root.py` `belt_length()`, `cad/parts/pick_head.py` `LUG_X`, `LUG_Y`

## Acceptance criteria

- [ ] The tension needed for the reach motor's pull without a skipped tooth, and the most the pins, columns and motor bearing take, each with its evidence tag.
- [ ] Whether tightening by the clamped length, one 2 mm tooth at a time, can land between the two; if not, the smallest change that can (cad draws it in a task of its own).
- [ ] Whether 6 mm of smooth 1.0 mm slot holds each belt end against that pull; if not, a clamp that does, within the head's envelope.
- [ ] A spacer that exists: its size against the bearing's outer ring and flange, with a looked-up part for `bom`, or a printed one.
- [ ] One check a builder can do by hand or eye for the tension, ready for the guide.
- [ ] ADR-0016 amended; finding with Impacts (docs, bom, cad), Proposed next tasks and Judgment calls.

## Out of scope

- Editing the guide, the parts register or `cad/`.

Created by R-20261224-0227-reviewer (2026-12-24) from review of T-0375 (#487).

## Amendment (R-20261224-0412-reviewer, 2026-12-24)

T-0378 (#493) renumbered the assembly guide again: chapters 0, 4 and 5 are new, and T-0375's chapters 4 to 18 are 6 to 20 (a step keeps its own number, 15.5 is 17.5);
table with all three numberings in `lanes/docs/findings/T-0378.md`. Steps 6.12, 7.10, 9.2, 9.3 and 9.8 named here are 8.12, 9.10, 11.2, 11.3 and 11.8.

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0385 (#497) renumbered the assembly guide once more: chapter 1 (sensor wires and joint contacts, at the bench) is new, chapter 0 stays, and T-0378's chapters 1 to 20
are 2 to 21 (a step keeps its own number, 17.5 is 18.5); table in `lanes/docs/findings/T-0385.md`.
