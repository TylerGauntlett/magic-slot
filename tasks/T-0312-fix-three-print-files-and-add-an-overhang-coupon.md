---
id: T-0312
title: Fix the print files B-001 and B-002 print first, and add a coupon that settles the overhang limits
lane: cad
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0278]
needs: none
outputs: [cad/parts/, cad/coupons/, cad/manifest.lock.json, lanes/qa/supports.md, human/bench/B-003-tolerance-coupon.md, lanes/cad/findings/T-0312.md]
claimed_by: R-20261222-1508-worker-T-0312
---

## Goal

T-0278's scan found print files that differ from what their own comments say, in pieces Tyler prints first. And the scan's three
limits (45 degrees, a 60 mm bridge, a 6 mm one-sided overhang) are `[assumed]` with no early print that settles them.

## Context

- `lanes/qa/findings/T-0278.md` (Evidence; Proposed next tasks), `lanes/qa/supports.md`, `lanes/qa/overhang_scan.py`
- `photo_station_frame`: a 0.01 mm skin closes the card's mouth (`frame()` fills to `CARD_Z + 0.01`, cuts to `CARD_Z`); B-001 step uses it
- `pick_head_mount`: `PIECES` says "carriage face down" and exports it face up
- Comments that do not match the part: `mast_cap.py` (the tongue hangs 15 mm, not 5), `screen_frame.py` (T-0311 redraws it)

## Acceptance criteria

- [ ] `photo_station_frame`'s mouth is open and `pick_head_mount` is exported on its wide face; both read "no supports" in the
      regenerated `supports.md`; the part's own `verify()` fails if either comes back.
- [ ] `mast_cap.py`'s comment says what the part does.
- [ ] A small coupon with graded bridges (about 20 to 70 mm), one-sided shelves (2 to 10 mm) and slopes joins `cad/coupons/`, with
      its step and Record rows in B-003 (never touch `Status:`), and says which constant of `overhang_scan.py` each reading sets.
      B-003 stays within its two hours or says what to leave off the plate.
- [ ] `cad / build` and `release checks` pass; evidence tags on every number that matters; finding written with Impacts (qa: the
      limits; vision: B-001's frame), Proposed next tasks and Judgment calls.

## Out of scope

- Redrawing the bases and the screen frame (T-0311)

Created by R-20261222-0802-reviewer (2026-12-22) from T-0278's review.
