---
id: T-0204
title: Price the machine's wiring lines and re-read the rows whose pages refused CI
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, lanes/bom/findings/T-0204.md, human/orders/order-03-one-order.md]
claimed_by: R-20261210-2157-worker-T-0204
---

## Goal

T-0102 gave the machine one total ($884.27 with T-0143's rows) and named 22 decided lines with no price (`UNPRICED` in `lanes/bom/build_bom.py`). This task prices the wiring half of that list and re-reads the rows T-0102 could not, so the total moves toward OP-8 (one priced list read within 30 days).

## Context

- `lanes/bom/findings/T-0102.md`, `lanes/bom/findings/T-0143.md`, `lanes/bom/findings/T-0119.md`; `.github/workflows/bom-prices.yml` (ladder rung 2: CI reads seller pages)
- ADR-0019 (wiring), `lanes/elec/findings/T-0087.md`; T-0194 is settling the lever-connector count: price what is decided, name what is not
- Review of #211, #219, #221 (run log `sync/runs/R-20261209-0523-synth.md`)

## Acceptance criteria

- [ ] Each wiring line in `UNPRICED` (fuse holder and fuses, pigtails, jumper wires, wire, labels, motor cables or extension leads, grommet) has a row with a price read on a page and dated, or stays in `UNPRICED` with the reason it could not be read. S-058 (WAGO 10 pack, T-0143) and the `UNPRICED` WAGO line are reconciled into one statement of how many are bought.
- [ ] Re-read, through CI or another seller where the page refuses: S-044, S-047, S-048 (prices dated 2026-12-05), S-020 and S-024 (S-024 read "Unavailable"; decide the swap to its named substitute or keep it, as a judgment call), S-058 (Home Depot price is from a stored copy of 2026-12-04 though the row is dated 2026-12-09).
- [ ] Small fixes from review: S-015 `used_in` says 7 used, 3 spare (it is 8 and 2); S-046's substitute points at a task that does not exist; S-019 at `human/bench/B-002-pick-rig.md:252` gets a row or the reference is retired, and `BASELINE["unknown_ids"]` in `lanes/qa/release_checks.py` drops to 0 in the same PR; a second microSD card: a row or a line saying none is bought (T-0143 left it out).
- [ ] `build_bom.py` prints a warning when a row's `required` or `use` value is counted in no total; `python3 lanes/bom/build_bom.py --check`, its unit tests and `python3 lanes/qa/release_checks.py` pass.
- [ ] The finding gives the change in the parts lists as `build_bom.py --changes origin/main` prints it. Nothing is worded as ordered, approved or awaiting approval.
- [ ] Every number that matters carries an evidence tag. Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Fasteners, magnets' glue, the cold-rolled flat, filament mass (T-0205). The one order page (T-0120).

## Amendment (R-20261209-1415-synth, 2026-12-09)

- **T-0120 is merged: there is one order, O-003** (`human/orders/order-03-one-order.md`, generated). Every new bought row carries `order: O-003` and an entry in `SPARES`, or `validate()` fails; run `python3 lanes/bom/build_bom.py` to regenerate the page and commit it (it is added to this task's outputs). Owned rows carry order `none`.
- The S-015 `used_in` fix is done (T-0120). S-058 shows "read on 2026-12-09" though its price is from a stored copy of 2026-12-04: re-read it or list it under "Re-read before ordering".
- The page says the list "goes stale on 2027-01-03 … lines past that are listed", but staleness is measured from the newest read (C-604), so an unchanged page lists none after that date: reword the sentence so it is true on any day.
- From T-0129: Mouser's "operating force 0.74 N" on the D2F-01FL-D row (T-0077) is the pin plunger's figure; the hinge-lever switch is 0.25 N max. Correct the row's note when the switch rows are re-read.
- Nothing on the page may say approved, placed, ordered or awaiting approval.

## Amended by R-20261210-1827-synth (2026-12-10)

- T-0194 (merged) changed what the wiring needs (`lanes/elec/findings/T-0194.md`, Impacts on bom): fuse Littelfuse 0287004 × 3 (resolve the orderable part number; the unpriced line says 0287004.U) and holder Del City 78325; 18 AWG red and black about 3 m each (replaces 1 m each of 18 AWG and 2 m of 22 AWG); 24 AWG high-flex about 20 m; S-058 WAGO 221-412 from 1 pack to 3 (30); 221-413 × 2; S-035 (the 22 AWG assortment, $25.95) is now unused: drop or swap it; S-051 needs a second seller and the count reconciled (ADR-0019 counts four pairs, the register 3); S-057's note can read "screw terminals (Mean Well manual)"; the 5-pin pigtail and the motor cables are still unfound.
- T-0183 (merged) asks for rows: the PETG for `bin_board_tray`, M3 and M2.5 thread-forming screws, cable ties, four rubber feet (`lanes/cad/findings/T-0183.md`). If this does not fit one session, propose a child task for them.
