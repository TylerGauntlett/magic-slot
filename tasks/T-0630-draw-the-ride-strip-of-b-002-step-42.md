---
id: T-0630
title: Draw the ride strip of B-002 step 42, two bars with a lead-in
lane: cad
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0619]
needs: none
outputs: [cad/parts/, release/print/print-plan.md, human/bench/B-002-pick-rig.md, lanes/cad/findings/T-0630.md]
claimed_by:
---

## Goal

Since T-0619 the ride strip is the only print B-002 asks for that is not drawn: its table says "Not drawn, no P- number yet" and has the reader file a lead-in by hand, on a test whose margin is 0.003 mm on paper. After this task it is in the print set.

## Context

- `human/bench/B-002-pick-rig.md`: `grep -n "ide strip"` (the parts table and step 42); ICD-01 section 4; finding T-0228 (the lead-in)
- `lanes/cad/findings/T-0619.md`: how a bench print is registered (`cad/assembly.py` `NOT_IN_THE_WALL`, `cad/print_set.py`, `lanes/bom/build_bom.py`, `lanes/qa/overhang_scan.py`, `demo/blueprint.json`)

## Acceptance criteria

- [ ] One bar (printed twice), about 100 × 10 × 3 mm, with the 1.0 mm × 45° lead-in of the machine's bins along both edges of one end face, taken from the constant the bins use, not typed again. It has the next free P- number and is marked as a bench part. A test fails when the lead-in differs from the bins'.
- [ ] It prints so that the face the lever rides on is like the bin's underside (the same side on the bed), or the finding says why not.
- [ ] B-002's table and step 42 name it, and no line asks for a file any more. The print plan has it on a plate of the bench (`~` where the figures are scaled by volume).
- [ ] `cad`, `demo`, `bom`, `bench pages`, `release checks` and `board` pass, and what else starts. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Any part of the machine. What step 42 measures.

Created by R-20270102-1802-reviewer (2027-01-02) from the review of T-0619 (#920). A bench print: the order point does not wait for it.
