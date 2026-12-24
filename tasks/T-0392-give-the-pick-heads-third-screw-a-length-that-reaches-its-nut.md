---
id: T-0392
title: Give the pick head's third screw a length that reaches its nut, and the beam's three screws a head that clears the air tube
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0375]
needs: none
outputs: [cad/parts/pick_head.py, cad/parts/beam_root.py, lanes/cad/findings/T-0392.md]
claimed_by: R-20261224-0638-worker-T-0392
---

## Goal

Every screw that holds the pick head's cage and the beam is drawn at a length that can be bought and that works, and a check in `cad` says so.

## Context

- `lanes/docs/findings/T-0375.md`, Evidence and Impacts (cad): the cage's M2 screw starts at z 26 and its nut lies at 38.2 to 39.8; the M2 × 12 drawn ends at 38.0,
  the M2 × 10 bought (F-008) at 36. The beam's right-hand rear screw (12.5, 190) lies under the air tube's right leg
- `cad/parts/pick_head.py` `CAGE_SCREWS`, `LIP_Z`, `mount()`; `cad/parts/beam_root.py` `FLAT_SCREWS`; `release/bom/bom.csv` F-006, F-008; `release/guide/ASSEMBLY.md` steps 9.5, 9.9
- B-002's rig uses the same head: read the bench page's `Status:` and say in the finding whether its prints changed

## Acceptance criteria

- [ ] The third screw reaches through its nut, by a longer screw or a counterbore in the cage, or it is shown not to be needed and its hole goes.
- [ ] A check in the part's own `check()` or `cad/tests` fails for a cage or beam screw that ends short of its nut or its thread; it is shown red on today's M2 × 12.
- [ ] The beam's three screws have a drawn length, engagement and head, and the head stays clear of the air tube with a stated gap.
- [ ] `cad`, `demo` (its positions and `collide`) and `elec cables` stay green.
- [ ] Finding with Impacts (bom: the screws' rows; docs: steps 9.5 and 9.9 and their `OPEN`s; qa: B-002), Proposed next tasks and Judgment calls.

## Out of scope

- The reach belt's clamp and tension (T-0391).

Created by R-20261224-0227-reviewer (2026-12-24) from review of T-0375 (#487).

## Amendment (R-20261224-0412-reviewer, 2026-12-24)

T-0378 (#493) renumbered the assembly guide again: chapters 0, 4 and 5 are new, and T-0375's chapters 4 to 18 are 6 to 20 (a step keeps its own number, 15.5 is 17.5);
table with all three numberings in `lanes/docs/findings/T-0378.md`. Steps 9.5 and 9.9 named here are 11.5 and 11.9.

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0385 (#497) renumbered the assembly guide once more: chapter 1 (sensor wires and joint contacts, at the bench) is new, chapter 0 stays, and T-0378's chapters 1 to 20
are 2 to 21 (a step keeps its own number, 17.5 is 18.5); table in `lanes/docs/findings/T-0385.md`.
