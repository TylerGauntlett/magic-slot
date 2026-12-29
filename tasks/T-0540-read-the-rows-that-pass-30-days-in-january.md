---
id: T-0540
title: Read the four rows that pass 30 days by 2027-01-10 and those due by 2027-01-25, or move them to pages that can be read
lane: bom
phase: F3
status: claimed
priority: 2
model: opus
depends_on: [T-0533, T-0534]
needs: none
outputs: [release/bom/bom.csv, lanes/bom/build_bom.py, human/orders/order-03-one-order.md, lanes/bom/findings/T-0540.md]
claimed_by: R-20261229-2327-worker-T-0540
---

## Goal

After T-0533 four rows still carry reads of 2026-12-10 and 12-11 and turn OP-8 red on 2027-01-09: S-069 (eBay sheets) and the dowel pins F-014, F-015 and F-016. S-064 follows on 2027-01-18 and twelve Zoro rows on
2027-01-21. After this task no row passes 30 days before 2027-01-25, or the finding names each that does and what a person would have to do.

## Context

- `lanes/bom/findings/T-0533.md`, "The 16 rows" (what was tried for the four, and what other sellers ask) and "Evidence"
- `lanes/bom/build_bom.py` `READ_ON` and `RECHECK`; `lanes/bom/price_urls.txt` (the one `bom prices` dispatch); `read_prices.py` lists every pack of a Shopify page since T-0533
- `cad/bought/dowel.py` holds the pins' three addresses and must change with them
- `lanes/mech/findings/T-0534.md`: the pump's one readable seller asks $75.20; other shops list the same part number

## Acceptance criteria

- [ ] S-069 and F-014 to F-016 are read again or moved. The three pins may go together to one seller; weigh all three plus one parcel against the Zoro total, not pin by pin.
- [ ] Every other row that passes 30 days by 2027-01-25 is read again, moved, or listed with what was tried. No row is dated anew without a read.
- [ ] One look for a cheaper readable listing of the pump KVP04-1.1-24 (S-007); the row moves only on the exact part number, 24 V, and a read price.
- [ ] The finding lists every line changed with old and new totals (`build_bom.py --changes`), and the date the next row passes 30 days.
- [ ] `bom`, `cad` (if `dowel.py` changed), `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- S-041's seller (T-0514). Ordering or approving anything.

Created by R-20261229-1941-reviewer (2026-12-29) from review of T-0533 (#753).
