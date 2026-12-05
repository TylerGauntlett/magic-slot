---
id: T-0143
title: Add the screen to the register: price and stock at two shops, and one alternative from another maker
lane: bom
phase: F1
status: todo
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, demo/components.json, lanes/bom/findings/T-0143.md]
claimed_by:
---

## Goal

ADR-0025 chose the 5-inch Raspberry Pi Touch Display 2 ($40 list). It has no register row, its stock was not read, and both candidates are one maker's. Give it a row so it is in the one order.

## Context

- `docs/decisions/ADR-0025-screen-on-the-machine.md`, `lanes/sys/findings/T-0125.md` (N3)
- `lanes/bom/INBOX.md` line 9: **Tyler owns a 4 GB Pi 4**, so ADR-0025's '2 GB Pi, 4 GB as a +$32.50 fallback' is moot for his build; say so in the row's note and keep the fallback for a builder who owns none
- `meta/PROTOCOL.md` step 5: an order is never shown as awaiting approval

## Acceptance criteria

- [ ] A register row (next free `S-` ID after S-042, which ADR-0018 reserved with S-041) for the display, with price and stock read from the page's own text at two US shops `[verified: url, date]`
- [ ] One DSI alternative from a different maker with its size and price `[verified]`, or the routes tried and why none fits
- [ ] Any cable or fixing the display needs that is not in its box is a row or is named as included `[verified]`
- [ ] `python3 lanes/bom/build_bom.py --check` and the `demo` check pass (entry or exclusion in `demo/components.json`)
- [ ] The finding lists the lines added and the totals before and after, for `human/REVIEW.md` section 3
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The machine total (T-0102)
- Marking anything ordered or approved
