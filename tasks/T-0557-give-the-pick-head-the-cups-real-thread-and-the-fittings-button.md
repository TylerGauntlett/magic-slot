---
id: T-0557
title: Give the pick head the cup's real 5 mm thread and room for the fitting's 10 mm release button, before the head is printed
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0536]
needs: none
outputs: [cad/parts/pick_head.py, lanes/cad/findings/T-0557.md]
claimed_by: R-20261230-0812-worker-T-0557
---

## Goal

The cup's thread is 5.0 mm long and cad draws 4.0, so a cup screwed home has its lip 1 mm higher than every figure that rests on it. At the hard stop the fitting's release button meets the slot in the cage. After this task the printed head fits the parts that are bought.

## Context

- `lanes/demo/findings/T-0536.md`, "Do the real shapes fit?": thread 5.0 and height 21.0 to the shoulder `[verified: Schmalz' sheet, 2026-12-30]`; button 7.7 x 10; 0.08 mm a side and 0.12 mm³ at 4 mm of rise
- `cad/parts/pick_head.py` (`CUP_THREAD`, `CUP_TOP`, `HUB_X`, `PORT_Z`), `cad/bought/fsga11.py`, `kq2h04_m5a.py`; the peel posts' height is set against the lip; P-003 is the piece B-002 prints

## Acceptance criteria

- [ ] `CUP_THREAD` and `CUP_TOP` carry the verified figures, and the lip stands where the twin and the peel posts want it; the finding says which side moved and why.
- [ ] The fitting's real shape, button included, clears the cage at every height of the plunger, by a clearance the finding states with its tag; a check in `cad` holds it.
- [ ] Every figure elsewhere that rests on the lip's height or the thread (twin, ICD-01, B-002, demo's 1 mm gap) is updated here or named under Impacts.
- [ ] `cad`, `demo`, `sim twin`, `release checks`, `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The tube's turn at the head and the tee (T-0558). Where the page draws the cup switch and springs (T-0559).

Created by R-20261230-0651-reviewer (2026-12-30) from the review of T-0536 (#775).
