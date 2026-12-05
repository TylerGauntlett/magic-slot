---
id: T-0136
title: Add the M3 screws to the register, tag two substitute prices, and bring the O-001 page in line with the register
lane: bom
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, human/orders/order-01-bench.md, human/orders/order-02-lift-axis.md, human/bench/B-002-pick-rig.md, demo/components.json, lanes/bom/findings/T-0136.md]
claimed_by: R-20261205-1605-worker
---

## Goal

Gate G1 is one line short: B-002 stage 2 needs M3 screws for the motor and the printed mounts, and they have no register row (T-0086 deferred them to `cad`). The motor's own mounting screws are known from its datasheet; choose a small assortment that covers the mounts. T-0086 also changed two O-001 lines (S-011 tube swapped, S-015 now ten pieces) without touching `human/orders/order-01-bench.md`, whose totals, seller carts and wording are now stale.

## Context

- `lanes/bom/findings/T-0086.md`, `lanes/bom/findings/T-0077.md`; `sync/runs/R-20261205-0802-synth.md` (review of #115)
- `human/bench/B-002-pick-rig.md` stage 2 ("Not in the register yet")
- `human/REVIEW.md` section 3; `meta/PROTOCOL.md` step 5 (an order is never shown as awaiting approval)
- `docs/decisions/ADR-0023-one-order-at-the-order-point.md`

## Acceptance criteria

- [ ] A register row (next free `F-` ID) for the M3 screws: motor mounting screws sized from the motor's datasheet `[verified: url, date]`, plus what the rig's mounts plausibly need as a judgment call; price and stock read on the seller's page, with a substitute
- [ ] B-002 stage 2 cites the row and its "Not in the register yet" paragraph is removed, so every bought part of B-001 and B-002 is a register row
- [ ] F-001's and F-002's substitute prices carry their own source or are removed; the finding rows for S-021, S-022, S-025 cite real URLs
- [ ] S-011 (is $11.47 orderable at Motion, or a quote?), S-020 ("On Demand") and S-024 ("Unavailable" twice): re-read; a line that cannot be bought today is swapped to its substitute or the reason to keep it is a judgment call
- [ ] The motor row names the variant the seller sells now (17HS19-2004S1 or S2)
- [ ] `human/orders/order-01-bench.md` matches the register (S-011, S-015, totals, seller carts, Motion as a seller); its status line and the sentence "Tyler approves by writing approved…" are reworded so nothing asks for approval, **keeping Tyler's recorded words verbatim**; nothing is marked ordered or approved beyond what he said
- [ ] `python3 lanes/bom/build_bom.py --check` and the `demo` check pass (a new row needs an entry or exclusion in `demo/components.json`)
- [ ] The finding lists what changed in each list (lines added, dropped, swapped; totals before and after) for `human/REVIEW.md` section 3
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from the review of T-0086 (#115) and the G1 gate check.
