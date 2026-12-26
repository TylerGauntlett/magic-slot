---
id: T-0469
title: Price the three decided lines that have no price, and settle F-002 and the plug lead's own page
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/bom/bom.csv, human/orders/order-03-one-order.md, lanes/bom/findings/T-0469.md]
claimed_by: R-20261226-1015-worker-T-0469
---

## Goal

`python3 meta/order_point.py` holds OP-8 "not met" for one reason that is bom's: three decided lines are listed under "Not priced yet" on `human/orders/order-03-one-order.md` (the cord grommet; PLA filament other than the station's grey; one spool of PETG). Give each a part, a seller and a price read by lookup, so the one order is one priced list. Two smaller things ride along because they edit the same register.

## Context

- `human/orders/order-03-one-order.md`, "Not priced yet" and "Re-read before ordering"; `release/bom/bom.csv`; `lanes/bom/build_bom.py` (the page is generated: edit the register, run the script)
- `meta/order_point.py`, the OP-8 check; ADR-0023 Amendment 1 for how OP-8 is read; `lanes/qa/release_checks.py` `blueprint_rows` (T-0452)
- Filament: the print set's mass is not sliced. `human/REVIEW.md` section 3 says about 3 kg of PLA at the assumed fill and under 9 kg solid, and one PETG spool for the cart bridge (113.1 cm³, `lanes/cad/findings/T-0319.md`). Take the mass from cad's volumes (`cad/out` is not needed: `cad/manifest.lock.json` or the finding that states them); tag it `[assumed]` where the fill decides
- bom's inbox: F-002 (M5 x 12, 100 pack) is a machine row no guide names (T-0220); S-084's price was read on its sister part's US page (C-2079)
- Prefer a seller already in the order (27 today). Reach pages by searching first; a page that refuses the reader is said so, not guessed. Next free numbers: S-086, F-029

## Acceptance criteria

- [ ] Each of the three lines has a row with a part number, a seller, a quantity with its reasoning and a price tagged `[verified: <url>, <date>]`, or the finding says which seller pages refused and what the row rests on instead.
- [ ] `python3 meta/order_point.py` no longer names unpriced lines under OP-8; the finding quotes its OP-8 line before and after.
- [ ] F-002: the finding names the step, drawing or decision that uses it, or the row is dropped with its count shown.
- [ ] S-084: its own US page is tried again; the row's tag says which page the price was read on.
- [ ] `python3 lanes/bom/build_bom.py` regenerates the order page; `bom` passes; the finding gives the old and new totals and seller count.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Re-reading the other rows' prices (done before the order, from 2027-01-03). Slicing the print set (OP-9's print plan).

Created by R-20261226-0603-synthesizer (2026-12-26): review note T-0452 names the three unpriced lines as what bom owes OP-8, and no task held them (C-2106).
