---
id: T-0311
title: Redraw the two deck bases, the joint wall's notch and the screen frame's top bar so they print without supports
lane: cad
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0278]
needs: none
outputs: [cad/parts/, cad/manifest.lock.json, lanes/qa/supports.md, demo/cad_positions.json, human/bench/B-006-base-joint.md, lanes/cad/findings/T-0311.md]
claimed_by:
---

## Goal

`lanes/qa/supports.md` (T-0278) lists the pieces that cannot print bare. `bin_base_pi`, `bin_base_board` and `screen_frame`
account for most of the support plastic, and `bin_tower_base` needs it only at one notch. Shape them so the table says "no supports".

## Context

- `lanes/qa/supports.md` (faces and coordinates), `lanes/qa/findings/T-0278.md` (Proposed next tasks), `lanes/qa/overhang_scan.py`
- `cad/parts/bin_base.py`, `bin_base_board.py`, `bin_base_pi.py`, `bin_tower_base.py`; `cad/parts/screen_frame.py` (`verify()` step 8 says no face overhangs and
  measures only the bounding box)
- **Tyler has printed nothing yet.** B-006 Part A asks him to print `bin_base_board` and `bin_base`: a redraw makes any print
  made before it stale. Read B-006's `Status:` and Results first; if he has printed, leave the B-006 pieces' joint faces as they are.

## Acceptance criteria

- [ ] `bin_base_pi`, `bin_base_board` and `bin_tower_base` read "no supports" in `supports.md`, or the finding says what stops one of
      them (the boards, the cover loop and the retriever's sweep need the room under the deck).
- [ ] `screen_frame` reads "no supports", and its `verify()` checks the overhang it claims.
- [ ] `supports.md` is regenerated and its `REDRAW` notes for the pieces that no longer need them are removed; `cad / build`,
      `cad-positions` and `collide` pass.
- [ ] B-006's support recipe for the board base follows the new shape, without touching `Status:`; the finding says plainly whether Part A's prints changed.
- [ ] Evidence tags on every number that matters; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The small fixes and the coupon (T-0312); the print plan (OP-9)

Created by R-20261222-0802-reviewer (2026-12-22) from T-0278's review.
