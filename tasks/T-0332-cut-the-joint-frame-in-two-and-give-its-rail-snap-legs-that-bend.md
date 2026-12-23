---
id: T-0332
title: Cut the joint frame in two so the top rail never hangs free, and give its rail snap legs that can bend
lane: cad
phase: F1
status: review
priority: 2
model: opus
depends_on: [T-0310]
needs: none
outputs: [cad/parts/bin_shell.py, cad/parts/bin_strut.py, demo/grow.json, docs/decisions/ADR-0027-wall-grows-by-columns.md, lanes/cad/findings/T-0332.md]
claimed_by: R-20261223-0311-worker-T-0332
---

## Goal

As drawn, a fourth column opens the finished third one (its lid, back cover and loop wires come off with the frame and its
rail piece), and the snap that holds the rail to a frame would need about 20 % strain where printed PLA takes about 2 %
`[derived from assumed: finding T-0310]`. When this is done every column goes on the same way and the snap can be pressed in.

## Context

- `lanes/cad/findings/T-0310.md` (Evidence, last three rows; Proposed next tasks); ADR-0027 Amendment 3 (the last part) and
  Amendment 2 (the mast's push, 2.74 to 3.68 N)
- `cad/parts/bin_shell.py` `_rail_seat()`, the frame's build function, `frame_channels()`; `lanes/mech/section_check.py` (the give budget)
- `demo/grow.json`, `simulation/blueprint/join_check.py`, `cad/tests/test_units.py` (the T-0310 block)
- T-0308's reed clip: sprung fingers along the slot, a shape that bends enough

## Acceptance criteria

- [x] The post with the rib and the snap stays on the wall; the strut in front lifts out and drops back. The rear part clears
      both new bins on their way in (T-0310: cut at y 195 or further back), or the finding shows a cheaper way that never
      leaves a rail piece on one frame.
- [x] The joint between the halves carries the mast's push with no play backward, and `section_check.py` has a row for it that
      fails on a planted value.
- [x] The frame's snap legs stay at or under the strain limit the finding states with its source; a check fails on today's legs.
- [x] `demo/grow.json` and ADR-0027 Amendment 3 (its steps 4 and 6, and "From three columns to four") say the new order; the
      parts register, print set and kit list carry the new piece.
- [x] `cad`, `demo` / `collide` and the join check pass. No B-006 print changes, or the finding names which and why.
- [x] Evidence tags on every number that matters; finding written with Impacts (docs: T-0172; mech; elec: the loop's wires; bom),
      Proposed next tasks and Judgment calls (do not number calls yourself).

If this is more than one session, do the cut first and leave the snap as a child task.

## Out of scope

- The same legs in the bases' saddles and the tower socket (T-0333)

Created by R-20261222-2311-reviewer (2026-12-22) from T-0310's review.
