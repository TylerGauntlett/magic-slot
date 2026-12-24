---
id: T-0423
title: Put cable chains that open in the register, one for each loop, with the screws and ties that hold them
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0406]
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/, human/orders/order-03-one-order.md, cad/bought/drag_chain.py, demo/components.json, lanes/bom/findings/T-0423.md]
claimed_by: R-20261224-2012-worker-T-0423
---

## Goal

S-039 is one metre of a closed 10 × 10 mm chain, meant for both loops. A motor's cable with its plug on does not go through closed links, and the mast loop needs a smaller chain (T-0406). The one
order buys chains the machine can be built with.

## Context

- `lanes/cad/findings/T-0406.md` (Evidence, with the pages read; Impacts: bom); `cad/bought/drag_chain.py` (the two sizes as drawn, pitch and outline `[assumed]`)
- `release/bom/bom.csv` rows S-039 and S-076, F-004, F-005, F-008, F-009; `demo/components.json` (`w-loop-mast` has no register row) and `demo/tests/test_components.py`, which holds that as None
- Candidates named there: igus E2i.10.10.018.0 (track), E04.07.015.0 (mast). Prices and stock are looked up, never recalled

## Acceptance criteria

- [ ] The track loop's row is a 10 × 10 mm chain whose links open, bend R18 or tighter down to the tube's own limit, at least 600 mm, with price, stock and date read on the seller's page.
- [ ] A new row for the mast loop: 7 × 7 mm inside, R15, at least 225 mm, openable if one is on sale; if only a closed one is, the finding says how a plugged cable gets in.
- [ ] Outside size and pitch of both are read where a page gives them and put in `drag_chain.py`; if a figure differs from the drawn one, the finding says whether the drawn slots, sole, foot and lane
      still take it, and what cad must change if not.
- [ ] The counts of S-076, F-004, F-005, F-008 and F-009 include the loops (8 ties, 2 screws and 2 nuts of each size) and still fit the packs bought.
- [ ] `w-loop-mast` names its row. The order page is generated again and nothing on it is shown as approved or as awaiting approval. `bom`, `demo` and `cad` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The wires' cut lengths (T-0422); fewer sellers (T-0214).

Created by R-20261224-1219-reviewer (2026-12-24) from review of T-0406 (#511).
