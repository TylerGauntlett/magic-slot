---
id: T-0022
title: Build the bench-parts BOM and order proposal
lane: bom
phase: F1
status: claimed
priority: 2
depends_on: [T-0010, T-0014, T-0016]
needs: none
outputs: [release/bom/bom.csv, human/orders/order-01-bench.md]
claimed_by: R-20261204-0808-worker-bom
---

## Goal

Collect the parts chosen for B-001 and B-002 into the BOM format with part IDs, verified links and prices, and propose order 1 for approval at G1.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/bom/LANE.md`, `lanes/bom/INBOX.md`

## Acceptance criteria

- [ ] Every row has link, price and date verified
- [ ] Total stated; cheapest adequate option chosen for each part, with the alternative considered
- [ ] Order file is a proposal only
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.

## Since ADR-0014

Call the order proposal **O-001** and add one line for it to `human/REVIEW.md` → "Orders awaiting your approval"
(total, link, what it unblocks). Use the judgment calls C-02, C-03, C-05 and C-08 in `human/REVIEW.md` instead of
waiting for answers. Tyler approves the order there; nothing else waits for it.
