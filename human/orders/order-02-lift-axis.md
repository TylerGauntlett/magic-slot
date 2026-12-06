# O-002: lift axis, motors and rails (B-002 stage 2 and the machine's three axes)

**Status: PARTS LIST — not ordered; Tyler orders once, at the order point.** Written by T-0086 (run
R-20261205-0239-worker). Nothing here asks for approval: Tyler places one order, after the design is integration
tested and the plans are final (his words of 2026-12-04, in `human/orders/order-01-bench.md`). T-0120 folds O-001 and
O-002 into that one order; until then agents may change, add or drop lines, and `human/REVIEW.md` section 3 shows
what changed.

Every price below was read on the vendor's page on **2026-12-05**, by T-0077, T-0086 or T-0136 (S-021, S-022 and
S-025 were first read on 2026-12-04 by T-0022 and re-read by T-0136; the M3 fasteners F-003 to F-005 were added by
T-0136). The link, part number,
stock note and a substitute for each line are in `release/bom/bom.csv` (built by `lanes/bom/build_bom.py`), tagged
`[verified: <url in bom.csv>, <date_verified in bom.csv>]`. Single-unit list prices in USD before shipping and tax;
ships to the US (C-02).

## What it costs

| Group | Parts total | What it is |
| --- | --- | --- |
| Needed | **$242.17** | Lead screw and nut, coupler, three motors, two 1.5 m rail bars, two gantry kits, cable chain, tee nuts, M5 screws, M3 screws and nuts |
| Optional | $19.99 | S-022, the 2 mm-lead screw: the fallback only if B-002 steps 19–20 fail |
| **Everything** | **$262.16** | `[derived: build_bom.py summary]` |
| Shipping | about $60 `[assumed]` | Six sellers not already in O-001 (OpenBuilds, Printed Solid, Rat Rig, RobotShop, StepperOnline, VXB) at $10 a parcel; Adafruit, ZYLtech and Zoro share O-001's carts |
| Sales tax | not included | |

What it unblocks: **B-002 stage 2** (the head on the real lift axis: touch repeatability, the 500-cycle run) and the
machine's three axes (track, lift, reach) with their rails, mast and cable chain. It is not a whole machine: belts,
pulleys, idlers, the beam, the light regulator and the USB cable have no rows yet (T-0102, the machine roll-up).

## By seller (one cart each)

Qty × unit price.

| Seller | Lines | Parts total |
| --- | --- | --- |
| **OpenBuilds** | S-024 V-slot gantry kit 20 mm (plate, 4 V-wheels, spacers, screws), 2 × $31.99: lift carriage and track cart | $63.98 |
| **VXB** | S-039 cable chain 10 × 10 mm, 1 m, R18, 1 × $49.93 · S-022 T8 2 mm-lead screw 400 mm with nut, 1 × $19.99 (opt) | $49.93, $69.92 with S-022 |
| **Printed Solid** | S-023 2020 V-slot 1.5 m bar, 2 × $22.00 (end-of-life, "Last Chance") | $44.00 |
| **StepperOnline** | S-026 NEMA 17 motor 17HS19-2004S1, 3 × $13.09 ($9.62 + $3.47 US-warehouse surcharge) | $39.27 |
| **Zoro** | F-002 M5 × 12 low-profile socket screws, 100 pack, 1 × $8.39 · F-003 M3 × 10 socket screws, 50 pack, 1 × $3.89 · F-004 M3 × 16 socket screws, 50 pack, 1 × $3.39 · F-005 M3 thin hex nuts, 100 pack, 1 × $4.19 | $19.86 |
| **RobotShop** | S-020 T8 lead screw, 8 mm lead, 4-start, 200 mm (ServoCity 3501-0804-0200), 1 × $7.99 | $7.99 |
| **ZYLtech** | S-021 anti-backlash brass nut T8×8, 1 × $6.95 | $6.95 |
| **Rat Rig (US store)** | F-001 M5 drop-in tee nuts, 25 pack, 1 × $5.24 | $5.24 |
| **Adafruit** | S-025 flexible coupler 5 to 8 mm, 1 × $4.95 | $4.95 |

## Check before paying (at the order point, not now)

1. **S-024 gantry kit is "Unavailable"** at OpenBuilds on both days it was read. The named substitute (3D Printing
   Canada/USA plate with 24 mm POM wheels, RobotShop, "In stock (3 units)") showed $32.95 on the Canadian page with no
   currency stated. Re-read both; the plate must take four 24 mm V-wheels on 20 mm V-slot.
2. **S-020 lead screw is "On Demand"** at RobotShop (ordered from ServoCity when they next restock), though T-0077 read
   "In stock, 5 units" a few hours earlier. Allow for a wait.
3. **S-023 rail bar is end-of-life.** If it is gone, the pre-cut route in `bom.csv` (800, 800 and 250 mm from a China
   eBay seller, about $45 for three, no sawing) replaces it; OpenBuilds also cuts V-slot to length in the US, price
   not read.
4. **Hand cuts.** As listed, the rails and mast are cut by hand from the two bars (track rail 808 mm and mast 240 mm
   from one bar; top guide rail 808 mm from the other) and the screw is trimmed from 200 to 182 mm. A hacksaw and a
   mitre box are not in the register: `docs` (T-0115) decides whether the guides may ask for cutting; if not, the
   pre-cut route is the one to buy.
5. **Fastener counts** come with `cad`'s brackets; one pack of each fastener is a floor `[assumed]`. The M3 sizes
   follow the motor's "4-M3 DEPTH 4.5MIN" holes and a 6 mm printed motor flange (C-220); if `cad` draws a thinner
   flange, swap F-003 for the 8 mm substitute in `bom.csv`.
6. **Zoro shows no stock on its pages** (F-002 to F-005, and O-001's lines there). Its cart, O-001 and O-002
   together, is $92.81 and ships free over $50.

## Changes made by T-0136 (2026-12-05)

- **F-003, F-004, F-005 added**: M3 × 10 and M3 × 16 socket screws and M3 thin nuts, Zoro, $11.47 together. O-002
  needed: **$230.70 → $242.17** `[derived: build_bom.py summary]`.
- S-020 still reads "On Demand", S-024 still "Unavailable" (third read), S-026 is still sold as 17HS19-2004S1;
  nothing swapped (C-221). See `lanes/bom/findings/T-0136.md`.

## Changes T-0086 made to O-001's lines (shown in `human/REVIEW.md` section 3)

- **S-011 swapped**: SMC TU0425 tube, 20 m, $11.47 at Motion, rated 10 mm bend radius (C-126), replaces the Zoro
  1PBR3 tube ($13.95), rated 15.9 mm and "Not Rated for Vacuum", which fails ADR-0016's 15 mm loop. Zoro's cart falls
  to $44.36 and Motion becomes a seller.
- **S-015 switches: 2 → 10** at the 10-off price $2.96: the machine uses seven (cup, three home switches, three tray
  switches), plus three spares. Mouser's cart rises by $22.46.
- O-001 needed: **$320.67 → $340.65** `[derived: build_bom.py summary]`. T-0136 then swapped S-011 again (Motion is
  quote-only) to Zoro Select PU04MAR, 100 ft, $28.59: O-001 needed **$357.77**; see `human/orders/order-01-bench.md`.

## Not in this list, and why

- Belts, pulleys, idlers, the beam, the 5 V light regulator, the control board's USB cable: no verified rows yet
  (T-0102 rolls up the whole machine).
- Magnets and reed sensors (Tyler's override O-1; S-041, S-042, rows in T-0102) and the screen (O-2, ADR-0025; row in
  T-0143): decided, no register rows yet.
