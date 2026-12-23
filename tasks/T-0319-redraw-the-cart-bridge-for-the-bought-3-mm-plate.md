---
id: T-0319
title: Redraw the cart bridge for the bought 3 mm plate, with the whole rib, three motor screws and the washers
lane: cad
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0286, T-0318, T-0336, T-0338]
needs: none
outputs: [cad/parts/cart_bridge.py, cad/parts/retriever_envelope.py, lanes/mech/section_check.py, cad/, lanes/cad/findings/T-0319.md]
claimed_by:
---

## Goal

The cart bridge as drawn grips a 6 mm plate that is not sold, and its rib is notched where a lift stall would break it. The
drawing follows ADR-0016 C7 as T-0286 corrected it. **Nobody prints P-030 before this is done.**

## Context

- ADR-0016 Amendment 3 C7 items 3, 4, 5 and 7, the parts marked T-0286; `lanes/mech/findings/T-0286.md` (Impacts: cad); T-0318's finding
- `cad/parts/cart_bridge.py` (`RIB_NOTCH`, `M5_Z`, `BR_SCREWS`), `cad/parts/retriever_envelope.py` (`CART_Z`, the cart's sweep),
  `lanes/mech/section_check.py` (`CART_PLATE_Z`; block "T-0286" also reads `beam_root.py`'s slot loop and `mast_cap.py`'s `BACKSTOP`)
- `human/bench/B-002-pick-rig.md` step 45 holds the plate's drilling until the bridge is drawn for the plate as measured.

## Acceptance criteria

- [ ] The bridge follows C7: ledge from z −6.5, tongue's top at −9.5 with its nuts at −12, plain screw holes, no notch and no
      screw hole at x −40.15, the outer notch 8 mm, the M5 counterbores 10.5 mm. `CART_Z` and `CART_PLATE_Z` move together to −9.5 to −6.5.
- [ ] T-0318's result is drawn: the lift plate at its real place, and the root block or spacers that meet it.
- [ ] The wheel axle and bridge screw heads are in the model and clear the bins by 2 mm or more; the check reported by T-0248 now holds.
- [ ] The cart's sweep runs from homing's farthest to the hard stop (x −40 to 619.5), not from the well to the last column.
- [ ] The rows of `section_check.py` that say "does NOT hold" only because of the old drawing are retired or turned into rows that hold.
- [ ] Prints without supports or `lanes/qa/supports.md` says otherwise; the lock, the demo's pictures and positions are regenerated; CI is green.
- [ ] Allowed evidence tags only; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The screws' register rows (T-0320); the guide's steps (T-0292)

Created by R-20261222-1411-reviewer (2026-12-22) from T-0286's review.

## Amendment (R-20261223-0013-reviewer, 2026-12-23)

From T-0318 (#409): the grip in C7 item 4 does not fit between the wheels, so this task waits for **T-0336**, and the lift side is **T-0338**.

- [ ] The second criterion above is T-0338's now. This task lowers the foot's top to z −35.7 (`FOOT_TOP`, item 8).
- [ ] The grip follows T-0336, which replaces the tongue's and screws' figures in the first criterion wherever they differ; the cart plate is drawn with
      its wheels at x ±20.0 and its side 65.5, the web and face staying ±32.5.

From T-0320 (#412; `lanes/bom/findings/T-0320.md`, Impacts: cad):

- [ ] The mast's M5 washer (F-023) is 0.9 to 1.1 mm thick, so the M5 × 20 goes 3.95 to 4.15 mm past the column's face, against the 4 to 6
      `cart_bridge.py` asserts without a washer. The counterbores go about 1 mm deeper with the print left under them checked (or the finding asks bom for
      an M5 × 22), and the assert counts the washer.
