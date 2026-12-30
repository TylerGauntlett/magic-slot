---
id: T-0528
title: Draw P-005, the pick rig's test pocket for 100 cards with the machine's lead-in
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0517]
needs: none
outputs: [cad/parts/, release/print/print-plan.md, lanes/cad/findings/T-0528.md]
claimed_by: R-20261230-2215-worker-T-0528
---

## Goal

B-002 can be printed for: its touches on a slope and its picks from a pocket need P-005, which the print plan lists as "Not drawn yet; for B-002 only".

## Context

- `cad/parts/pocket_study.py`: the machine's pocket (width, length, lead-in, height, floor). Take the figures from there, type none
- `cad/parts/pick_head.py` `RIG_OUT_X` (40.0 mm) and `rig_reach()`; `lanes/cad/findings/T-0517.md`, "The bench rig"
- `human/bench/B-002-pick-rig.md`: `grep -n "P-005\|P-009\|11b"`. P-009, the shuttle that holds two of them side by side at the machine's pitch, is not drawn either: P-005 must leave it room

## Acceptance criteria

- [ ] P-005 is a part in `cad/`, exported and in the print set with its settings, marked as a bench part that the machine does not contain. Its inside is the machine's pocket, lead-in included.
- [ ] A check holds its long sides within `RIG_OUT_X` of its middle, and holds that two of them fit side by side at the pitch B-002 asks for, or the finding says what P-009 must do instead.
- [ ] `print-plan.md` (its row and the counts that include it), and any list of printed pieces a check compares with it, agree.
- [ ] `cad`, `demo`, `bom` and `release checks` pass. Finding with evidence tags, Impacts, Proposed next tasks (what else of P-006 to P-010 B-002 cannot start without) and Judgment calls (do not number calls yourself).

## Out of scope

- The shuttle, the bracket and the rig column (P-008 to P-010). B-002's wording (T-0527).

Created by R-20261229-1240-reviewer (2026-12-29) from T-0517's finding (#742).
