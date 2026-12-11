---
id: T-0232
title: Add the cover sensor and what it brings to the parts register
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/bom/bom.csv, lanes/bom/build_bom.py, human/orders/order-03-one-order.md, lanes/bom/RECORD.md, lanes/bom/findings/T-0232.md]
claimed_by: R-20261211-0905-worker-T-0232
---

## Goal

T-0178 (merged, #258) chose the cover sensor and counted what the cover loop needs. Put it in the register so the generated order page carries it.

## Context

- `lanes/elec/findings/T-0178.md` ("How many to buy", Impacts on bom), ADR-0005 Amendment 2, ICD-02 section 6
- `lanes/bom/build_bom.py`: a new bought row needs `order: O-003` and a `SPARES` entry; regenerate the order page, never edit it by hand. Tyler orders once, at the order point: nothing here is shown as awaiting approval
- The review of #258 could not confirm DigiKey's or Mouser's price and stock from a session; Future Electronics showed 0 in stock, a minimum of 500 and a 31-week factory lead time

## Acceptance criteria

- [ ] S-042 (Littelfuse 59010 reed sensor, ten) is a register row with price, seller and stock `[verified: url, date]`, looked up on the day (through the `bom-prices` workflow if a session cannot reach the seller); if it cannot be bought in tens, say what can and what that does to the choice (the finding's alternative is SparkFun COM-10601)
- [ ] S-041 (magnets) counted for the covers at three and at four columns (the review counts about 56 at four: more than one pack of 50); S-051 goes from 3 to 4; the 28 AWG wire and the heat-shrink have rows or a line under what the builder must own
- [ ] `python3 lanes/bom/build_bom.py --check` passes; the finding gives `--changes` against `main` (lines added and changed, new totals)
- [ ] `python3 lanes/qa/release_checks.py` passes
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Drawing the seats (cad, proposed) and pricing the rest of the wiring (T-0204)
