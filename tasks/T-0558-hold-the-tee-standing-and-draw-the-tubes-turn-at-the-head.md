---
id: T-0558
title: Hold the vacuum tee standing on the deck, and draw how the tube turns into the fitting at the head
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0541, T-0557]
needs: none
outputs: [cad/parts/bin_shell.py, cad/parts/pick_head.py, lanes/cad/findings/T-0558.md]
claimed_by: R-20261231-0418-worker-T-0558
---

## Goal

Two ends of the vacuum line are not designed. The deck keeps room for a tee lying down, where its third tube has no way out; and cad does not draw how the tube comes back from the beam into the fitting. After this task both can be built as drawn.

## Context

- `lanes/demo/findings/T-0536.md`: the tee is 30.6 long, 8.2 thick, 20.3 tall when standing, with two 3.2 mm holes 11.4 apart `[verified: SMC's catalogue p. 19]`; 20 mm are left under the bins; the page draws it standing, the slots in the deck are for one tie along it
- `STRAPS` in `cad/parts/bin_shell.py`, the tee's 37 x 25 x 10 in `lanes/mech/base_layout.py`; the tube bends at 10 mm (S-011)
- T-0541 works on the same deck and T-0557 on the same head: start from both

## Acceptance criteria

- [ ] The tee is held standing by the deck (its two holes, or ties across it), with nothing added to the order unless the finding proposes the row; its room in `STRAPS` and `base_layout.py` is the real tee's.
- [ ] The tube's way from the beam's flat to the fitting is drawn or guided at no less than its bend radius, and clears the wall, the bins and the cage over the head's whole travel.
- [ ] `demo/components.json` follows (the tee's box, the tube's last points), and the report's detail lines about both go.
- [ ] `cad`, `demo`, `release checks`, `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The guide's text (docs).

Created by R-20261230-0651-reviewer (2026-12-30) from the review of T-0536 (#775).
