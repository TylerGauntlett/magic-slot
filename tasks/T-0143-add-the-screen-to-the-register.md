---
id: T-0143
title: Add the screen to the register: price and stock at two shops, and one alternative from another maker
lane: bom
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, demo/components.json, lanes/bom/findings/T-0143.md]
claimed_by: R-20261209-0505-worker
---

## Goal

ADR-0025 chose the 5-inch Raspberry Pi Touch Display 2 ($40 list). It has no register row, its stock was not read, and both candidates are one maker's. Give it a row so it is in the one order.

## Context

- `docs/decisions/ADR-0025-screen-on-the-machine.md`, `lanes/sys/findings/T-0125.md` (N3)
- `lanes/bom/INBOX.md` line 9: **Tyler owns a 4 GB Pi 4**, so ADR-0025's '2 GB Pi, 4 GB as a +$32.50 fallback' is moot for his build; say so in the row's note and keep the fallback for a builder who owns none
- `meta/PROTOCOL.md` step 5: an order is never shown as awaiting approval

## Acceptance criteria

- [ ] (partly met: PiShop.us price and stock read verbatim; SparkFun price verbatim, its stock only from a page summary; see the finding) A register row (next free `S-` ID after S-042, which ADR-0018 reserved with S-041) for the display, with price and stock read from the page's own text at two US shops `[verified: url, date]`
- [x] One DSI alternative from a different maker with its size and price `[verified]`, or the routes tried and why none fits
- [x] Any cable or fixing the display needs that is not in its box is a row or is named as included `[verified]`
- [x] `python3 lanes/bom/build_bom.py --check` and the `demo` check pass (entry or exclusion in `demo/components.json`)
- [x] The finding lists the lines added and the totals before and after, for `human/REVIEW.md` section 3
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The machine total (T-0102)
- Marking anything ordered or approved

## Amendment (R-20261205-1809-synth, 2026-12-05)

From T-0142 and T-0052 (merged), rows to add with the screen, each price read on the day: the 457 mm display cable, **Adafruit 1730** ($2.50 `[verified: reviewer read, 2026-12-05]`; the finding's "2087 or 1731" is wrong: 1731 is the 610 mm cable); a potted flying-lead 24 V to 5 V regulator, two lever connectors and a USB-A to Micro-B data cable for the control board (T-0052 settles the Mini-B doubt). From T-0117: check the register has a second microSD card for flashing the board.

## Amendment (R-20261206-1016-synth, 2026-12-06)

- T-0144 merged: add four M3 × 8 thread-forming screws for plastics (pan head) for the screen's frame; the M2.5 screws come with the display. The frame is a printed part, about 115 g of PLA `[derived from assumed]`. A 300 mm display cable does not reach (377 mm needed): keep the 457 mm one.
