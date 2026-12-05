# O-001: bench parts for B-001 (recognition) and B-002 stage 1 (hand pick rig)

**Status: PARTS LIST — nothing ordered. Tyler orders once, at the order point (ADR-0023); this page asks nothing of
him until then.** Written by T-0022 (run R-20261204-0808-worker-bom); brought in line with the register by T-0136
(run R-20261205-1605-worker, 2026-12-05). T-0120 folds O-001 and O-002 into that one order.

Agents may change, add or drop lines while the design moves (Tyler's words below). Each change is listed in
`human/REVIEW.md` section 3, and Tyler sees the final list when he orders. To strike a line (because you own the part,
say), write so in `human/REVIEW.md`; nothing else is needed from you before the order point.

Prices were read on the vendor's page on **2026-12-04**, or on **2026-12-05** for the lines re-read since (S-011,
S-015); each line's link, part number, stock note, read date and a substitute are in `release/bom/bom.csv` (built by
`lanes/bom/build_bom.py`), tagged `[verified: <url in bom.csv>, <date_verified in bom.csv>]`. Prices are single-unit
list prices in USD before shipping and sales tax. Ships to the US, 120 V (C-02).

## Tyler's words on this list (recorded 2026-12-04, R-20261204-2310-human-assist)

Tyler: "I approve the parts list at this time. I will not order until all parts have been fully integration tested
and plans finalized. This allows the system to seal parts if it's determined to need different physical requirements"

- **Nothing is ordered**, and Tyler places no order until the design has passed its integration tests and the plans
  are final (the order point, ADR-0023).
- "seal" is read as "swap": agents may change, add or drop lines while the design moves. Since he wrote this, two
  lines changed (T-0086) and one was swapped again (T-0136); see "Changes since 2026-12-04" below.

## Tyler's notes (recorded 2026-12-04, R-20261204-1525-human-assist)

Tyler: "Pi 4 is already owned" — a **CanaKit Raspberry Pi 4 4GB Starter Kit**, and a **Freenove RFID Starter Kit for
Raspberry Pi**. These notes change which lines are needed.

- **S-001 (Pi 4), S-028 (microSD) and S-029 (Pi supply) are not needed: struck.** The CanaKit kit lists a Pi 4
  Model B, a SanDisk 32 GB Class 10 microSD with NOOBS, a USB card reader and a 3.5 A USB-C supply
  `[verified: https://www.canakit.com/raspberry-pi-4-4gb-starter-kit.html, 2026-12-04]`. The card must be re-imaged
  with Raspberry Pi OS (the reader in the kit does it). 4 GB is more than the 2 GB the design assumes (C-01).
  The register still carries the three rows as `if-not-owned`; marking them owned is T-0119.
- So group B is only the mains cord S-032 ($5.86), and only if no desktop-PC cord is to hand. PiShop.us drops out
  as a seller.
- **Freenove kit: contents not verified** (the Amazon page cannot be read from a session and no other page lists
  the parts). If it has what such kits usually have `[assumed]`: its breadboard, jumper wires and GPIO breakout
  cover bench signal wiring (sensor and switch to the Pi), so the optional wire set S-035 ($25.95) is probably not
  needed for stage 1; its breadboard power module (5 V) could be the still-unchosen 5 V source for the light strip
  and the comparison pump. Nothing in it replaces a needed line of group A. T-0090 and T-0052 confirm against the
  kit's own parts list before the bench requests rely on it.

## What it costs

| Group | Parts total | What it is |
| --- | --- | --- |
| A. Needed | **$357.77** | Both cameras, lights, the vacuum head parts, sensor, ten switches, control board, 24 V adapter |
| B. Needed only if you do not own one | $5.86 | A desktop-PC mains cord (S-032). The Pi, its card and its supply ($103.45) are struck: Tyler owns them |
| C. Optional | $72.21 | Comparison arm (C-03) $26.31, calipers (C-08) $19.95, hook-up wire $25.95 |
| **Everything** | **$435.84** | A + B + C `[derived: build_bom.py summary, less the three struck rows]` |
| Shipping | about $90 `[assumed]` | 9 sellers for the needed lines, 11 with the optional ones. Only three rates could be read (below); the rest are shown only in the cart. Allowance: $10 per paid parcel |
| Sales tax | not included | |

So: **$357.77 to $435.84 in parts, about $450 to $530 delivered `[assumed shipping]`**, before tax. If none of the
struck lines were owned, everything would be $539.29 `[derived: build_bom.py summary]`.

What it unblocks: bench tests **B-001** (which camera, and how accurate recognition is on real cards) and **B-002
stage 1** (does the suction cup lift exactly one card). Seven of the ten switches and the 100 ft of tube also serve
the machine.

## By seller (one cart each)

Qty × unit price. "(own?)" = strike it if you already have one. "(opt)" = optional.

| Seller | Lines | Parts total |
| --- | --- | --- |
| **SparkFun** | S-002 Camera Module 3, 1 × $32.95 · S-003 Camera Module 3 Wide, 1 × $45.05 · S-034 calipers, 1 × $19.95 (opt) · S-035 22 AWG wire set, 1 × $25.95 (opt) | $78.00 needed, $123.90 with all |
| **Zoro** | S-005 Schmalz bellows cup, 2 × $15.19 · **S-011 4 mm PU tube 100 ft (Zoro Select PU04MAR), 1 × $28.59** · S-012 M5 push-in fitting, 2 × $1.79 · S-014 4 mm push-in tee, 1 × $3.25 · S-031 barbed tee assortment, 1 × $7.15 | $72.95 |
| **Mouser** | S-018 Mean Well 24 V adapter, 1 × $30.80 · **S-015 contact switch D2F-01FL-D, 10 × $2.96** · S-032 mains cord, 1 × $5.86 (own?) | $60.40 needed, $66.26 with cord |
| **Opulo** | S-007 24 V pump and valve set, 1 × $40.00 (about 2 weeks' lead time) | $40.00 |
| **ZYLtech** | S-017 SKR Mini E3 V3.0 control board, 1 × $35.95 | $35.95 |
| **Adafruit** | S-010 MPRLS pressure sensor, 1 × $29.95 · S-013 silicone tube 1 m, 2 × $2.50 · S-008 comparison pump, 1 × $7.95 (opt) | $34.95 needed, $42.90 with pump |
| **Lee Spring** | S-016 plunger spring CI 010D 13 S316, 2 × $9.21 | $18.42 |
| **superlightingled** | S-004 5 V COB strip, 4000 K, 5 m roll, 1 × $12.98 (choose "Natural White 4000K") · S-030 5 mm strip connector with lead, 2 × $1.29 | $15.56 |
| **Parts Express** | S-033 2.5 × 5.5 mm power jack to screw terminals, 2 × $0.77 | $1.54 |
| **SMC Pneumatics** | S-006 comparison cup ZPT16BS-B5, 1 × $14.36 (opt) | $14.36 |
| **DFRobot** | S-009 comparison valve DFR0866, 1 × $4.00 (opt) | $4.00 |

Needed lines sum to $357.77 `[derived: 78.00 + 72.95 + 60.40 + 40.00 + 35.95 + 34.95 + 18.42 + 15.56 + 1.54]`.
Struck, Tyler owns them: S-001 Pi 4 2 GB $67.50 and S-028 microSD $19.95 (PiShop.us), S-029 Pi supply $16.00
(SparkFun).

Shipping that could be read: Zoro is free over $50 after sign-in `[verified: zoro.com product pages, 2026-12-04]`
(O-001's Zoro cart is now $72.95, and O-002 adds $18.86 there); SparkFun is free at a $100 subtotal in the contiguous
US `[verified: https://www.sparkfun.com/shipping-policy, 2026-12-04]` ($78.00 needed; $97.95 with the calipers, just
short; $123.90 with calipers and wire); superlightingled air mail is "from $10.00 to the US", 7–12 days, from China
`[verified: https://www.superlightingled.com/shippinginfo.html, 2026-12-04]`.

## Check in the cart at the order point

1. **Zoro shows no stock on its pages.** If the Schmalz cup (S-005) or the tube (S-011) shows a long lead time, use
   the substitute in `bom.csv` (for the tube: SMC TU0425 from Motion, quote-only on 2026-12-05).
2. **Calipers and wire at SparkFun** showed both "In stock" and "Backorder" on the same page.
3. **LED strip**: pick 4000 K. It is a 5 m roll because that is the only length sold; about 0.2 m is used.
4. **Prices older than 30 days** are re-read before the order (ADR-0023).

## Changes since 2026-12-04 (when Tyler wrote the words above)

| Line | Change | By | Effect on needed total |
| --- | --- | --- | --- |
| S-011 tube | Zoro 1PBR3 100 ft $13.95 → SMC TU0425 20 m at Motion $11.47 (the Zoro tube is rated 15.9 mm bend radius and "Not Rated for Vacuum", which fails ADR-0016's 15 mm loop) | T-0086 | −$2.48 |
| S-015 switches | 2 × $3.57 → 10 × $2.96: the machine uses seven (cup, three home switches, three tray switches), plus three spares | T-0086 | +$22.46 |
| S-011 tube | SMC TU0425 at Motion → **Zoro Select PU04MAR, 100 ft, $28.59**: Motion's page reads "This product requires a Quote Request", so it cannot be bought at the listed price; the Zoro tube states a 1/4 in (6.4 mm) bend radius and a 28 in Hg vacuum rating `[verified: https://www.zoro.com/zoro-select-tubing-poly-4mm-od-200-psi-red-pu04mar/i/G0334485/, 2026-12-05]` (C-219) | T-0136 | +$17.12 |
| | Needed total: $320.67 → $340.65 (T-0086) → **$357.77** (T-0136) `[derived: build_bom.py summary]` | | **+$37.10** |

Motion is no longer a seller; Zoro's cart rises from $44.36 to $72.95.

## Not in this list, and why

- **Lift axis, motors, rails and the M3 and M5 fasteners (B-002 stage 2)**: in O-002,
  `human/orders/order-02-lift-axis.md`.
- **Short alternative spring (S-019)**: no US seller with a price was found; not used.
- **USB cable for the control board**: one seller's box list says a cable is included and calls it Mini-B; the
  project's documents say Micro-B. Not worth buying until the board is in hand.
- **A 5 V source for the strip and for the comparison pump and valve**: not chosen yet (T-0052).

## Changes from what the bench requests first listed

- UK-supplier parts are re-sourced in the US (C-02): tube, fitting, switch, 16 mm cup, spring.
- **Spring** is a Lee Spring part close to, not identical to, T-0054's RS PRO 821-251 (3.05 mm OD × 38.1 mm,
  0.07 N/mm against 3.45 mm × 34.1 mm, 0.06 N/mm). The head bore and seat follow the Lee part.
- **LED strip** is a different listing from the same seller: the one in B-001 can only be cut every 50 cm; this one
  cuts every 25 mm.
- **Splitter (S-014)** is two cheap parts that cover both possible port sizes, instead of waiting for a measurement.
- **Control board** $35.95 from a US warehouse (was $44.99); **adapter** is listed as active stock at Mouser.
