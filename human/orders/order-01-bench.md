# O-001: bench parts for B-001 (recognition) and B-002 stage 1 (hand pick rig)

**Status: PARTS LIST APPROVED by Tyler 2026-12-04 — nothing ordered; ordering deferred by Tyler (see his notes below).** Written by T-0022 (run R-20261204-0808-worker-bom).

> **Note (R-20261205-0802-synth, 2026-12-05).** The register changed two lines of this list after this page was
> written (T-0086): S-011 is now SMC TU0425 from Motion at $11.47 (was Zoro, $13.95) and S-015 is ten pieces at
> $2.96 (was two at $3.57). Needed lines now total **$340.65**, not $320.67; the seller tables below are behind.
> `release/bom/bom.csv` is right; T-0136 brings this page in line. Nothing here asks for approval and nothing is
> ordered: Tyler orders once, at the order point (ADR-0023).

Tyler approves by writing "approved" beside O-001 in `human/REVIEW.md`, section 3. Strike any line first.

Every price below was read on the vendor's page on **2026-12-04**; the link, part number, stock note and a
substitute for each line are in `release/bom/bom.csv` (built by `lanes/bom/build_bom.py`), tagged
`[verified: <url in bom.csv>, 2026-12-04]`. Prices are single-unit list prices in USD before shipping and sales tax.
Ships to the US, 120 V (C-02).

## Tyler's approval (recorded 2026-12-04, R-20261204-2310-human-assist)

Tyler: "I approve the parts list at this time. I will not order until all parts have been fully integration tested
and plans finalized. This allows the system to seal parts if it's determined to need different physical requirements"

- The **list** is approved as it stands today. **Nothing is ordered**, and Tyler places no order until the design
  has passed its integration tests and the plans are final.
- "seal" is read as "swap": agents may change, add or drop lines while the design moves. A changed list is shown to
  him in `human/REVIEW.md`; he sees the final one when he orders.
- The sentence further down, "The order is still not approved", is superseded by this section.

## Tyler's notes (recorded 2026-12-04, R-20261204-1525-human-assist)

Tyler: "Pi 4 is already owned" — a **CanaKit Raspberry Pi 4 4GB Starter Kit**, and a **Freenove RFID Starter Kit for
Raspberry Pi**. The order is **still not approved**; these notes only change which lines are needed.

- **S-001 (Pi 4), S-028 (microSD) and S-029 (Pi supply) are not needed: struck.** The CanaKit kit lists a Pi 4
  Model B, a SanDisk 32 GB Class 10 microSD with NOOBS, a USB card reader and a 3.5 A USB-C supply
  `[verified: https://www.canakit.com/raspberry-pi-4-4gb-starter-kit.html, 2026-12-04]`. The card must be re-imaged
  with Raspberry Pi OS (the reader in the kit does it). 4 GB is more than the 2 GB the design assumes (C-01).
- Group B falls from $109.31 to **$5.86** (the mains cord S-032, only if no desktop-PC cord is to hand).
  Everything with all optional lines: **$398.74** `[derived: 320.67 + 5.86 + 72.21]`, was $502.19. PiShop.us drops
  out as a seller.
- **Freenove kit: contents not verified** (the Amazon page cannot be read from a session and no other page lists
  the parts). If it has what such kits usually have `[assumed]`: its breadboard, jumper wires and GPIO breakout
  cover bench signal wiring (sensor and switch to the Pi), so the optional wire set S-035 ($25.95) is probably not
  needed for stage 1; its breadboard power module (5 V) could be the still-unchosen 5 V source for the light strip
  and the comparison pump. Nothing in it replaces a needed line of group A. T-0090 and T-0052 confirm against the
  kit's own parts list before the bench requests rely on it.

## What it costs

| Group | Parts total | What it is |
| --- | --- | --- |
| A. Needed | **$320.67** | Both cameras, lights, the vacuum head parts, sensor, control board, 24 V adapter |
| B. Needed only if you do not own one | $109.31 | Raspberry Pi 4 (2 GB), microSD card, Pi power supply, a desktop-PC mains cord |
| C. Optional | $72.21 | Comparison arm (C-03) $26.31, calipers (C-08) $19.95, hook-up wire $25.95 |
| **Everything** | **$502.19** | |
| Shipping | about $90 `[assumed]` | 9 to 12 sellers. Only three rates could be read (below); the rest are shown only in the cart. Allowance: $10 per paid parcel |
| Sales tax | not included | |

So: **$320.67 to $502.19 in parts, about $410 to $590 delivered `[assumed shipping]`**, before tax.

What it unblocks: bench tests **B-001** (which camera, and how accurate recognition is on real cards) and **B-002
stage 1** (does the suction cup lift exactly one card). Nothing else in the project waits for it.

## By seller (one cart each)

Qty × unit price. "(own?)" = strike it if you already have one. "(opt)" = optional.

| Seller | Lines | Parts total |
| --- | --- | --- |
| **SparkFun** | S-002 Camera Module 3, 1 × $32.95 · S-003 Camera Module 3 Wide, 1 × $45.05 · S-029 Pi USB-C supply, 1 × $16.00 (own?) · S-034 calipers, 1 × $19.95 (opt) · S-035 22 AWG wire set, 1 × $25.95 (opt) | $78.00 needed, $139.90 with all |
| **Zoro** | S-005 Schmalz bellows cup, 2 × $15.19 · S-011 4 mm tube 100 ft, 1 × $13.95 · S-012 M5 push-in fitting, 2 × $1.79 · S-014 4 mm push-in tee, 1 × $3.25 · S-031 barbed tee assortment, 1 × $7.15 | $58.31 |
| **Opulo** | S-007 24 V pump and valve set, 1 × $40.00 (about 2 weeks' lead time) | $40.00 |
| **Mouser** | S-018 Mean Well 24 V adapter, 1 × $30.80 · S-015 contact switch D2F-01FL-D, 2 × $3.57 · S-032 mains cord, 1 × $5.86 (own?) | $37.94 needed, $43.80 with cord |
| **ZYLtech** | S-017 SKR Mini E3 V3.0 control board, 1 × $35.95 | $35.95 |
| **Adafruit** | S-010 MPRLS pressure sensor, 1 × $29.95 · S-013 silicone tube 1 m, 2 × $2.50 · S-008 comparison pump, 1 × $7.95 (opt) | $34.95 needed, $42.90 with pump |
| **Lee Spring** | S-016 plunger spring CI 010D 13 S316, 2 × $9.21 | $18.42 |
| **superlightingled** | S-004 5 V COB strip, 4000 K, 5 m roll, 1 × $12.98 (choose "Natural White 4000K") · S-030 5 mm strip connector with lead, 2 × $1.29 | $15.56 |
| **Parts Express** | S-033 2.5 × 5.5 mm power jack to screw terminals, 2 × $0.77 | $1.54 |
| **PiShop.us** | S-001 Raspberry Pi 4 2 GB, 1 × $67.50 (own?) · S-028 32 GB microSD with Pi OS, 1 × $19.95 (own?) | $87.45 |
| **SMC Pneumatics** | S-006 comparison cup ZPT16BS-B5, 1 × $14.36 (opt) | $14.36 |
| **DFRobot** | S-009 comparison valve DFR0866, 1 × $4.00 (opt) | $4.00 |

Shipping that could be read: Zoro is free over $50 after sign-in `[verified: zoro.com product pages, 2026-12-04]`;
SparkFun is free at a $100 subtotal in the contiguous US `[verified: https://www.sparkfun.com/shipping-policy, 2026-12-04]`
(so adding the calipers costs less than it looks: $94.00 becomes $113.95 and ships free); superlightingled air mail
is "from $10.00 to the US", 7–12 days, from China `[verified: https://www.superlightingled.com/shippinginfo.html, 2026-12-04]`.

## Check in the cart before paying

1. **Zoro shows no stock on its pages.** If the Schmalz cup (S-005) shows a long lead time, tell a chat session; the
   substitute seller is in `bom.csv`.
2. **Pi 4 2 GB**: PiShop.us was the only approved reseller with stock (limit one). If it is gone, any Pi 4 with more
   memory works (C-01); 4 GB is $100.00 at the same shop.
3. **Calipers and wire at SparkFun** showed both "In stock" and "Backorder" on the same page.
4. **LED strip**: pick 4000 K. It is a 5 m roll because that is the only length sold; about 0.2 m is used.

## Not in this order, and why

- **Lift axis and motors (B-002 stage 2)**: the mast is being redesigned (ADR-0015, T-0064), and three of its
  prices could not be read today. Four lines are already priced in `bom.csv` (marked `later`, $63.88). Becomes O-002.
- **Short alternative spring (S-019)**: no US seller with a price was found.
- **USB cable for the control board**: one seller's box list says a cable is included and calls it Mini-B; the
  project's documents say Micro-B. Not worth buying until the board is in hand.
- **A 5 V source for the strip and for the comparison pump and valve**: not chosen yet (see the finding).

## Changes from what the bench requests listed

- UK-supplier parts are re-sourced in the US (C-02): tube, fitting, switch, 16 mm cup, spring.
- **Spring** is a Lee Spring part close to, not identical to, T-0054's RS PRO 821-251 (3.05 mm OD × 38.1 mm,
  0.07 N/mm against 3.45 mm × 34.1 mm, 0.06 N/mm). The head bore and seat follow the Lee part.
- **LED strip** is a different listing from the same seller: the one in B-001 can only be cut every 50 cm; this one
  cuts every 25 mm.
- **Splitter (S-014)** is now two cheap parts that cover both possible port sizes, instead of waiting for a measurement.
- **Control board** $35.95 from a US warehouse (was $44.99); **adapter** is listed as active stock at Mouser.
