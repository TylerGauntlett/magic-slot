---
id: T-0619
title: Draw P-009, the shuttle of B-002's lift rig, with its spacers
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0580]
needs: none
outputs: [cad/parts/, release/print/print-plan.md, human/bench/B-002-pick-rig.md, lanes/cad/findings/T-0619.md]
claimed_by: R-20270102-1346-worker-T-0619
---

## Goal

The shuttle is the last printed part of B-002 that is not drawn. Without it steps 12 to 17, 21, 22 and 58 do not run, and the rig's deck should not be printed, because how the shuttle is led may still
change it. After this task every print B-002 names exists.

## Context

- `human/bench/B-002-pick-rig.md`: `grep -n "P-009\|shuttle"`, and "Printed for the lift rig" in the stage 2 parts
- `lanes/cad/findings/T-0528.md`, "What P-009, the shuttle, must know"; `lanes/cad/findings/T-0579.md` (its face at the insert's slot); `lanes/cad/findings/T-0580.md`, Proposed next tasks
- `cad/parts/_rig_column.py`: `SHUTTLE_T`, `deck()`, `verify()` part 5 (the lift over the pockets on the deck)

## Acceptance criteria

- [ ] The shuttle and its spacers (1.0, 1.5, 2.0 and 2.5 mm) are parts in `cad/`, in the print set as P-009 and marked as bench parts, each at most 250 mm. It slides by hand on `rig_deck` between two stops, and one pocket lifts out for step 11b.
- [ ] A check holds that at both stops a pocket's middle stands under the cup, its floor as high as in the machine's bottom bins, and that the lift stays clear of shuttle and pockets; a wrong drawing fails it by name.
- [ ] B-002 steps 23 to 25: how a bay of `bin_shell_io` stands on the deck at the same height and is held there, drawn or said in words.
- [ ] B-002 no longer says that a print is missing or that the deck waits. If the deck changed, its new hash and figures are in the print plan (`~` where they are scaled by volume), and the spools still reach.
- [ ] `cad`, `demo`, `bom`, `bench pages`, `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

`rig.cfg` and the cycle script (T-0596), any part of the machine.

Created by R-20270101-2330-reviewer (2027-01-01) from the review of T-0580 (#889). A bench print: the order point does not wait for it.
