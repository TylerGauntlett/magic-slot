---
id: T-0287
title: Pin the hinge sweep, re-check the shelf joint with the hook slots, and bring ICD-01's lid row to the drawn lids
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/, docs/interfaces/ICD-01-mechanical.md, docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/findings/T-0287.md]
claimed_by: R-20261222-1508-worker-T-0287
---

## Goal

Two merges left mech work: T-0255 (#329, the Z home ride and the wall-end leaf) passed review with a check that cannot catch a drift, and T-0251 (#327, cad's joint frames) cut two slots in every bin's lintel and changed the lids ICD-01 describes.

## Context

- `lanes/mech/findings/T-0255.md`, `lanes/cad/findings/T-0251.md` (Impacts: mech, and "Added on review"), `lanes/mech/section_check.py`, `lanes/mech/lift_tolerance.py`, `lanes/mech/cover_check.py`, ICD-01 sections 4 to 6, ADR-0016 Amendment 1, `cad/coupons/_shelf.py`, `human/bench/B-005-shelf-joint.md`
- From T-0255's review:
  1. The hinge sweep's lower bound is computed as "the first height that holds", so the row cannot fail: with `SW_LEVER_T` 0.9 the break moved from 0.64 to 2.00 and the script still passed while ICD-01 and ADR-0016 say 0.64.
  2. The ride's overtravel margin is 0.003 mm at 0.53 kg (0.04 mm at 0.45 kg) on a stack of `[assumed]` terms; lid flatness 0.14 instead of 0.10 breaks it. It is disclosed; say in ICD-01 which bench step decides it (B-002 step 42).
  3. qa's question in this lane's inbox (from T-0276): the stiffness point is now stated (the lever's tip, 51.05 mm over the floor), but the point where "4.2 mm short of the cap's wall" is taken is not; the reviewer computes the free end bends 0.61 mm more, leaving about 3.6 mm there `[reviewer's figure]`. State it once in ICD-01 section 6.
  4. Small: `lanes/mech/RECORD.md:196` says the search must stop within 0.98 mm (now 0.74); the `ZH_LID_KG` comment says 0.51 kg (now 0.53); ADR-0016:751 keeps `[verified: cad/bought/d2f.py]` on an edited row; the finding uses `[verified: same sheet, …]` and `[measured: this session]`, which are not allowed tags; the `lift_tolerance.py` comment near line 134 reads "y 179.85 (T-0228) to 194"; fw's review asks that `lift_tolerance.py`'s "fw assumed 0 to {FW_RELIEF}" line be reworded or dropped (it now prints mech's own 0.371). **Keep `RELIEF_BIN` and `BAND_Y` as top-level literal assignments: fw's `home_overtravel.py` reads them by `ast`.**
- From T-0251:
  5. Every bin's lintel top plate (4 mm) now has two slots through it, x 2 to 10.2 and 205.8 to 214, y 10.4 to 14.4. The shelf joint's arithmetic (ADR-0016 Amendment 1) was done on a whole lintel. The reviewer: the upper piece loses 32.8 of 1,304 mm² of bearing and the lintel's section is 11 % smaller over 8.2 mm of 72 `[reviewer's figures]`.
  6. ICD-01 section 5's lid row says a 216 mm lid of 332 g; drawn: 195.6 mm, and 205.8 in the starter's first column; 316 g for the heavier, 8.6 N to lift (`cover_check.py`). `lift_tolerance.py` `LID_W` is 196.0.
- T-0247 edits the same lid row for the 0.45 kg and T-0196 edits ICD-01: merge `main` first and keep both sides. T-0286 edits other rows of `section_check.py`.

## Acceptance criteria

- [ ] The hinge sweep asserts where the seat stops holding (0.64 and 2.66, or what the script now finds) so that a changed lever fails the script; mutating `SW_LEVER_T` to 0.9 goes red.
- [ ] ICD-01 section 6 says at which point the leaf's clearance to the cap's wall is taken and what it is at the free end; a line in qa's inbox says so (T-0278 writes B-006 from it).
- [ ] The shelf joint is re-checked with the slotted lintel, in a script, and ADR-0016 Amendment 1 says what changed; if a margin fails, say so at the top of the finding and propose the cad change. Say whether a B-005 coupon printed without the slot is still a fair test.
- [ ] ICD-01's lid row and `LID_W` follow the drawn lids (both widths), with a change-log line; point 2's sentence and point 4's corrections are made.
- [ ] `python3 lanes/mech/section_check.py`, `lift_tolerance.py`, `cover_check.py` and `pytest simulation/twin` pass (`sim-klipper` reads `lift_tolerance.py`). Allowed evidence tags only; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The 2 kg sentences and the tower standing low (T-0247); drawing the leaf (T-0254)

## Amended by the synthesizer (R-20261213-1623-synth, 2026-12-13)

Review of T-0248: ICD-01 lines 203, 231 and 304 give the head's overhang as 62.7 mm; as drawn it is 64.2 (`lanes/cad/findings/T-0248.md`). Correct them with the lid row.
