---
id: T-0502
title: Re-read every price that passes 30 days before the order point, and the order page's "Re-read before ordering" list
lane: bom
phase: F3
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [release/bom/bom.csv, lanes/bom/price_urls.txt, human/orders/order-03-one-order.md, lanes/bom/findings/T-0502.md]
claimed_by: R-20261229-1344-worker-T-0502
---

## Goal

Order-point line OP-8 asks for every price read within 30 days at the commit that is declared. The oldest reads are of 2026-12-04 and pass 30 days on 2027-01-03; the reads run to
2026-12-26, so lines go stale one after another through January. Gate G2 is ticked (2026-12-28) and four lines stand before the order point (OP-5, OP-7, OP-9, OP-10). After this task no
line is older than 30 days on the day it merges, the register says which lines will next go stale and when, and a re-read is one dispatch.

## Context

- `meta/order_point.py`, OP-8 (`grep -n "OP-8"`): what it reads from `release/bom/bom.csv` and what counts as stale
- `.github/workflows/bom-prices.yml`, `lanes/bom/read_prices.py`, `lanes/bom/price_urls.txt`: CI reads the sellers' pages a session cannot (ladder rung 2). Search first; fetch only
  URLs a search returned or that are in the repository
- `human/orders/order-03-one-order.md`, "Re-read before ordering": the plug lead's own page, the reed sensor's US price, Mouser's price for the regulator, the idler bearing's flange
  (F623-2RS bought, F623ZZ named by cad and mech), whether the T-nut seats in V-slot, S-084 read on a sister part's page, S-068's strand count, S-024 "Unavailable" (C-974)
- `lanes/bom/findings/T-0204.md` by section: which sellers refuse the automatic reader and how those rows were read
- `python3 lanes/bom/build_bom.py` regenerates the order page; the `bom` workflow holds the page to the register

## Acceptance criteria

- [ ] Every row whose read is older than 21 days on the day of the work is read again on its seller's page, by CI where the session is refused: price, stock, and that the page is still
      the part. Each gets its new `[verified: <url>, <date>]`. A row that cannot be read is listed with the reason and what was tried, never dated anew.
- [ ] Each item of "Re-read before ordering" is settled or stays on the list with what a person must look at.
- [ ] A changed price, a part out of stock or a page gone: the row is corrected or swapped for the named substitute, and the finding lists every line added, dropped or swapped with the
      old and new totals (`build_bom.py --changes`).
- [ ] The finding gives, for the register as merged, the date on which the next row passes 30 days, and the one command or dispatch that re-reads all rows.
- [ ] `bom`, `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Marking anything ordered or approved: Tyler orders once, at the order point, and no page shows an order as awaiting approval. Shipping and tax.

Created by R-20261228-1511-synthesizer (2026-12-28) when gate G2 was ticked: the first task of phase F3.
