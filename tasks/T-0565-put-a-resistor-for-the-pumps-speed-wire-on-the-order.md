---
id: T-0565
title: Put a 10 kΩ resistor for the pump's speed wire into the register, before the one order
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0556]
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, human/orders/order-03-one-order.md, lanes/bom/findings/T-0565.md]
claimed_by: R-20261230-1337-worker-T-0565
---

## Goal

B-002 step 3 may have to join the pump's `PWM` wire to plus through a 10 kΩ resistor (state C). B-002 comes after the one order, and no resistor is in it, so without this task Tyler would have to stop there and order one part. After this task it comes with the order.

## Context

- `lanes/elec/findings/T-0556.md`, Impacts and "Why open, then minus, then plus"; ICD-02 section 8, "The pump's five wires" (state C); B-002 "What you need" and step 3
- `lanes/bom/RECORD.md`: free IDs, and the sellers already in the order (a seller already there costs no second shipping)
- The third 221-413 (S-060) is no longer only a spare: states B and C use it. Its text in `build_bom.py` says "1 spare"

## Acceptance criteria

- [ ] One row: 10 kΩ, leaded, 1/4 W or more, the smallest pack, from a seller already in the order if one has it; price and stock `[verified: <url>, <date>]`. It is a proposal like every row; nothing is marked approved.
- [ ] It counts as needed for the bench (B-002 lists it, step 3 names its ID) and the text of S-060 says what the third one is for. If both the resistor and a join need a second connector, the count says so.
- [ ] ICD-02 section 8's "has no register row yet" is replaced by the ID (one change-log line).
- [ ] `bom`, `release checks`, `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Which state the pump needs: B-002 step 3. Any other row's price.

Created by R-20261230-1158-reviewer (2026-12-30) from the review of T-0556 (#785).
