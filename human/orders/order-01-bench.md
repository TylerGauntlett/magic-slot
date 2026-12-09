# O-001: bench parts for B-001 and B-002 stage 1 — folded into the one order

**Status: PARTS LIST — not ordered; Tyler orders once, at the order point.** Every line of O-001 is now a line of
**O-003, the one order: [`order-03-one-order.md`](order-03-one-order.md)**, generated from the register by
`lanes/bom/build_bom.py` (T-0120, ADR-0023). Its bench subset (marked ⚑ there) is what O-001 was for: the parts to
run B-001 and B-002 first, should Tyler choose to order them sooner.

This page keeps Tyler's recorded words, which apply to the one order. O-001 was written by T-0022 (run
R-20261204-0808-worker-bom) and brought in line with the register by T-0136; its last full version, with prices by
seller as of 2026-12-05, is in git history (`git log -- human/orders/order-01-bench.md`).

## Tyler's words on this list (recorded 2026-12-04, R-20261204-2310-human-assist)

Tyler: "I approve the parts list at this time. I will not order until all parts have been fully integration tested
and plans finalized. This allows the system to seal parts if it's determined to need different physical requirements"

- **Nothing is ordered**, and Tyler places no order until the design has passed its integration tests and the plans
  are final (the order point, ADR-0023).
- "seal" is read as "swap": agents may change, add or drop lines while the design moves. Since he wrote this, two
  lines changed (T-0086) and one was swapped again (T-0136); every later change is printed by
  `python3 lanes/bom/build_bom.py --changes <ref>` and shown in `human/REVIEW.md` section 3.

## Tyler's notes (recorded 2026-12-04, R-20261204-1525-human-assist)

Tyler: "Pi 4 is already owned" — a **CanaKit Raspberry Pi 4 4GB Starter Kit**, and a **Freenove RFID Starter Kit for
Raspberry Pi**. These notes change which lines are needed.

- **S-001 (Pi 4), S-028 (microSD) and S-029 (Pi supply) are not needed: struck.** The CanaKit kit lists a Pi 4
  Model B, a SanDisk 32 GB Class 10 microSD with NOOBS, a USB card reader and a 3.5 A USB-C supply
  `[verified: https://www.canakit.com/raspberry-pi-4-4gb-starter-kit.html, 2026-12-04]`. The card must be re-imaged
  with Raspberry Pi OS (the reader in the kit does it). 4 GB is more than the 2 GB the design assumes (C-01).
  T-0119 marked the three rows `required: owned` in the register; they are in no total.
- So of O-001's "only if you do not own one" lines, only the mains cord S-032 is left, and only if no desktop-PC
  cord is to hand.
- **Freenove kit: contents not verified** (the Amazon page cannot be read from a session and no other page lists
  the parts). If it has what such kits usually have `[assumed]`: its breadboard, jumper wires and GPIO breakout
  cover bench signal wiring (sensor and switch to the Pi), so the optional wire set S-035 ($25.95) is probably not
  needed for stage 1; its breadboard power module (5 V) could be the still-unchosen 5 V source for the light strip
  and the comparison pump. Nothing in it replaces a needed line of the order. T-0090 and T-0052 confirm against the
  kit's own parts list before the bench requests rely on it.

## What changed when O-001 was folded into O-003 (T-0120, 2026-12-09)

- Every O-001 line keeps its ID, seller, price and read date; only the order name changed (`build_bom.py --changes`).
- Two lines gained one cheap spare each, so a part broken on the bench needs no second parcel: S-014 push-in tee 1 → 2
  (+$3.25), S-030 strip connector 2 → 3 (+$1.29). The lift coupler S-025 (O-002) gained one too.
- The comparison cup, pump and valve (S-006, S-008, S-009), the barbed tees (S-031) and the Wide camera (S-003) are
  marked **alternate**: kept in the one order because they are what the bench chooses between (ADR-0023 decision 7.4).
