---
id: T-0310
title: Settle the order a column goes on, where ADR-0027 section 3 and the drawing disagree
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0171]
needs: none
outputs: [docs/decisions/ADR-0027-wall-grows-by-columns.md, demo/grow.json, lanes/cad/findings/T-0310.md]
claimed_by: R-20261222-2208-worker-T-0310
---

## Goal

ADR-0027's "Adding a column" describes steps that cannot be done with the parts as drawn (T-0171). Make the decision, the
drawing and the blueprint say the same thing, so the guide (T-0172) and the owner have one order to follow.

## Context

- `lanes/demo/findings/T-0171.md` (Evidence; Impacts: cad, mech); `docs/decisions/ADR-0027-wall-grows-by-columns.md`
  section 3, "Adding a column", steps 2 and 4, and Amendment 1
- `demo/grow.json` (the order the page shows, and `gives`); `simulation/blueprint/join_check.py` and `test_join_check.py`
- The two conflicts: the last joint frame overhangs 10 mm of the next column's bins and hooks the upper one, so it must
  come off first; the end cap's upper segment sits under that frame, so the cap comes off sideways in one piece

## Acceptance criteria

- [ ] Either ADR-0027 gains an amendment with the order the drawing allows, or the frame or cap is redrawn so that the
      ADR's order is clear; the choice is a judgment call with its reason.
- [ ] What holds the starter's top rail while its last frame is off is stated, and the frame's snap being undone once per
      added column is either accepted with a reason or avoided. `mech` is told through Impacts.
- [ ] The prop under the upper bin (step 4) is settled: used when a column is added, or not; `demo/grow.json` agrees.
- [ ] `demo/grow.json` matches the decision; the `demo` / `build` and `collide` checks pass.
- [ ] Evidence tags on every number that matters; finding written with Impacts (docs: T-0172), Proposed next tasks and
      Judgment calls (do not number calls yourself).

## Out of scope

- Whether the joint works in print (B-006)

Created by R-20261222-0644-reviewer (2026-12-22) from T-0171's review.
