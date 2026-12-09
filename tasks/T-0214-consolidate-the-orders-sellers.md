---
id: T-0214
title: Bring the one order under 15 sellers without a dearer parts list
lane: bom
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0204, T-0205]
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, human/orders/order-03-one-order.md, lanes/bom/RECORD.md, lanes/bom/findings/T-0214.md]
claimed_by:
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
