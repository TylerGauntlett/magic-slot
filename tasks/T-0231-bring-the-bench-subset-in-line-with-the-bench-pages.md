---
id: T-0231
title: Bring the order page's bench subset in line with what the bench pages now use
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, human/orders/order-03-one-order.md, lanes/bom/RECORD.md, lanes/bom/findings/T-0231.md]
claimed_by: R-20261211-0840-worker-T-0231
---

## Goal

T-0161 and T-0146 (both merged) changed what B-001 and B-002 use. Make the register's `used_in` and the generated order page's bench subset say the same, with prices looked up.

## Context

- `lanes/qa/findings/T-0161.md` and `lanes/qa/findings/T-0146.md` (Impacts on bom)
- `human/bench/B-001-recognition-bench.md` (Part C), `human/bench/B-002-pick-rig.md`
- `lanes/bom/build_bom.py`: a new bought row needs `order: O-003` and a `SPARES` entry; regenerate the order page, never edit it by hand. Tyler orders once, at the order point: nothing here is shown as awaiting approval

## Acceptance criteria

- [ ] S-049 and S-050 are in B-002's bench subset and S-010 is dropped from it (or kept as `optional` with the reason); S-043 and S-056 are in B-001 Part C's subset
- [ ] Rows, each `[verified: url, date]` for price and stock: a surface thermometer (B-002 step 35) or a line under what the builder must own; a USB-C inline meter that shows peak current (B-001 step 20); the stand's polarising film and lens polariser (agree the part with vision's T-0208 if merged, else `[assumed]` and say so)
- [ ] `python3 lanes/bom/build_bom.py --check` passes; the finding gives the bench subset's lines and total before and after
- [ ] `python3 lanes/qa/release_checks.py` passes
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Pricing the wiring (T-0204) and the small mechanical parts (T-0205)
