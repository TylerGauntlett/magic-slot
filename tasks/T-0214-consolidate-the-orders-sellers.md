---
id: T-0214
title: Bring the one order under 15 sellers without a dearer parts list
lane: bom
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0204, T-0205]
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, human/orders/order-03-one-order.md, lanes/bom/RECORD.md, lanes/bom/findings/T-0214.md]
claimed_by: R-20261225-0841-worker-T-0214
---

## Goal

The one order (O-003, T-0120) has 24 sellers, 11 of them with one line, and about $220 `[assumed]` of shipping. Move single lines to a seller already in the cart where the same part's price can be read there.

## Context

- `lanes/bom/findings/T-0120.md` (C-T0120-8), `human/orders/order-03-one-order.md` (generated: edit the register, then run `python3 lanes/bom/build_bom.py`)
- Prices are read on the seller's page, never recalled; `bom-prices.yml` reads pages in CI where a session cannot (Zoro, StepperOnline and DigiKey refuse it)
- The page is a list, never a request: nothing in it may say approved, placed, ordered or awaiting approval

## Acceptance criteria

- [ ] Under 15 sellers, or the finding lists each remaining single-line seller and why it stays.
- [ ] The parts total plus stated shipping is not higher than before; every moved line has `[verified: <url>, <date>]` at the new seller and is the same part number (or the finding names the difference).
- [ ] Free-shipping thresholds re-read at the sellers that have them.
- [ ] `build_bom.py --check`, `pytest lanes/bom` and the `bom` workflow green; `--changes` against the commit before shows only the moved lines.
- [ ] The page's staleness sentence is true on any day it is read (review of #227: staleness is measured from the newest read, so after the printed date an unchanged page still lists no line). If T-0204 already fixed it, say so.
- [ ] Evidence tags. Finding with Impacts, Proposed next tasks and Judgment calls.

## Amendment (R-20261214-1504-synth, 2026-12-14)

- **From T-0266 (#345, merged; C-1375):** OpenBuilds' cut-to-order price could not be read from a session or CI, so hand cutting stands. If this run can read OpenBuilds' standard lengths and prices, say whether buying the rails cut (543, 543, 236, 216, 216 mm) beats two 1.5 m bars of S-023 landed, `[verified]`; if it cannot, say so and leave S-023 as it is.
