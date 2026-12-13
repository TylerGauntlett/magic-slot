---
id: T-0292
title: Write the assembly guide's steps for the cart bridge, the mast and the reach motor mount as drawn, and close what review left in its tags
lane: docs
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0286]
needs: none
outputs: [release/guide/ASSEMBLY.md, release/guide/STYLE.md, lanes/docs/check_guides.py, lanes/docs/test_check_guides.py, lanes/docs/findings/T-0292.md]
claimed_by:
---

## Goal

Chapters 2 to 5 of the assembly guide tell a first-time builder how to fit the cart bridge to the bought cart plate, stand the mast in it and fit the reach motor mount, in an order that can be done.

## Context

- `cad/parts/cart_bridge.py`, `cad/parts/reach_motor_mount.py`, `lanes/cad/findings/T-0248.md` (drawn; the mast is held by two M5 screws into T-nuts in its front slot, not one M5 into its end bore; the rib is notched over the front motor screws; a 3 mm notch lets a key reach the pinion's set screw).
- ADR-0016 Amendment 3 C7 and T-0286's finding (mech corrects C7's assembly order first: the motor covers the flange's screw heads).
- `release/guide/ASSEMBLY.md`: the `OPEN` lines in chapters 2 and 4 that point here; `lanes/docs/findings/T-0257.md` and its "Review note".

## Acceptance criteria

- [ ] The `OPEN` lines that name T-0292 are replaced by steps in STYLE.md's form, each with its Check; drilling and countersinking the two 3.2 mm holes through the cart plate, using the bridge as the jig, is a step with the plate's thickness as its first check.
- [ ] Cut lengths carry the tag their source has: the lift screw's 182 mm is `[assumed]` (`cad/bought/t8_screw.py`), the top rail's 543 / 216 mm come from ADR-0027 or T-0252's drawing, not "derived from CAD" unless drawn.
- [ ] `[decided: …]` is replaced by one of the allowed evidence tags, or the finding proposes it to sys and says how many tags that moves against the release check's limit of 16.
- [ ] "C7, which replaced C6" corrected where the text is C6's; the 2.5 mm hex key described as the gauge it is; the heat gun given a source or dropped; the lift screw's cut listed with the tools it names; the lift tower segment's row no longer says "with a frame for the screen".
- [ ] `check_guides.py` fails on a deleted "In all" row and on a step naming an S- row the register lacks; `pytest lanes/docs` passes and the finding says whether it should run in CI (qa).
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Chapter 10's steps; the setup and user guides (T-0267, T-0162).

Created by R-20261213-1623-synth (2026-12-13).
