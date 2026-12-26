---
id: T-0333
title: Give the rail snaps in the bases' saddles and the tower socket legs that can bend
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0332]
needs: none
outputs: [cad/parts/bin_shell.py, lanes/cad/findings/T-0333.md]
claimed_by: R-20261226-1744-worker-T-0333
---

## Goal

Every `_rail_seat()` with a snap has the same short legs as the joint frame's (about 20 % strain needed, printed PLA takes about
2 %, `[derived from assumed: finding T-0310]`). Bring the bases and the tower socket to the shape T-0332 settles.

## Context

- `lanes/cad/findings/T-0310.md` (Evidence, last row) and `lanes/cad/findings/T-0332.md`; `cad/parts/bin_shell.py` `_rail_seat()`
- `human/bench/B-006-*.md`: read its `Status:` line first. It has Tyler print two bases; if he has printed and not yet reported,
  a base redraw makes those prints stale. Then change only the socket, and leave the bases to the redraw that follows B-006
  (T-0309 waits on the same result). If nothing is printed yet, change both and bring the page's print list in line.

## Acceptance criteria

- [ ] Each snap changed stays at or under the strain limit T-0332 states; the check from T-0332 covers every seat with a snap,
      and names any left as it was.
- [ ] The rail pieces still go in the way `demo/grow.json` and the assembly guide say, and are held as firmly as `section_check.py` needs.
- [ ] `cad`, `demo` / `collide` pass; B-006 names the prints as drawn.
- [ ] Evidence tags on every number that matters; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The joint frame (T-0332); the tower socket's rear pad (T-0328)

Created by R-20261222-2311-reviewer (2026-12-22) from T-0310's review.

## Amendment (R-20261223-0414-reviewer, 2026-12-23)

T-0332 (#425) merged: the limit is `SNAP_STRAIN_MAX` (1.74 %) and the formula `snap_leg_strain()` in `cad/parts/bin_shell.py`. The 2.9 % yield behind it is a
tentative reading of a badly extracted table; if a second source is found, correct it there.
