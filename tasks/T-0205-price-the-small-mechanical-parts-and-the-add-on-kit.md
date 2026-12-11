---
id: T-0205
title: Price the small mechanical parts and total the add-on column kit
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0204]
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, lanes/bom/RECORD.md, lanes/bom/findings/T-0205.md, human/orders/order-03-one-order.md]
claimed_by: R-20261211-0757-worker-T-0205
---

## Goal

The other half of T-0102's unpriced list: pins, shim, M2 screws, grub screws, the M5 tap, rubber feet, standoffs, belt, glue, and a cheaper flat for the reach beam. Also the figure Tyler's O-5 asks for and nobody has: what one more 1 × 2 column costs.

Waits on T-0204 because both edit `lanes/bom/build_bom.py`.

## Context

- `lanes/bom/findings/T-0102.md` (its amendments list in `tasks/T-0102-*.md` says where each part was decided), ADR-0027 + Amendment 1, `lanes/cad/findings/T-0168.md`, `lanes/cad/findings/T-0187.md`
- `lanes/docs/findings/T-0115.md`: the guide now assumes rails bought cut to length (S-023, S-020) and names tools, magnets, glue and an 800 mm rail with no row

## Acceptance criteria

- [ ] Each mechanical line left in `UNPRICED` has a row with a price read on a page and dated, or stays there with the reason.
- [ ] A cold-rolled or mild-steel flat for the reach beam is priced beside S-046 ($38.11) and the choice is a judgment call.
- [ ] Cut-to-length against hand-cut for S-023 and S-020 is decided with prices (the guide says no saw: T-0115), as a judgment call.
- [ ] The add-on column kit (rail pieces, joint contacts, magnets, printed mass as `[assumed]` until a slicer run) has a total, printed by `build_bom.py` and written into `lanes/bom/RECORD.md`.
- [ ] `lanes/bom/RECORD.md` decisions 1 and 2 no longer describe buying in stages (one order at the order point, ADR-0023). Nothing is worded as ordered, approved or awaiting approval.
- [ ] `--check`, the unit tests and `python3 lanes/qa/release_checks.py` pass. Evidence tags. Finding with Impacts, Proposed next tasks and Judgment calls, and the parts-list change as `--changes` prints it.

## Out of scope

- Filament mass from a slicer (cad, proposed). The one order page (T-0120).

## Amendment (R-20261209-1415-synth, 2026-12-09)

- **T-0120 is merged: there is one order, O-003.** New rows carry `order: O-003` and a `SPARES` entry; regenerate `human/orders/order-03-one-order.md` with `python3 lanes/bom/build_bom.py` (added to this task's outputs). The criterion on RECORD decision 1 (one order, not stages) is already met by T-0120: check it still reads true after your rows.
- T-0120 found the assembly guide says rails arrive cut while S-023 is two 1.5 m bars cut by hand: settle which here, as this task already prices the pre-cut route.

## Amendment (R-20261209-1540-synth, 2026-12-09)

- From T-0134 (merged): the dowel pins the reach and roller use (3 × 10, 3 × 16 and 2 × 10 mm) are drawn by cad and have no register row, so the page shows no ID for them: add the rows here. Drawn against bought, for information: S-015 seven drawn of ten bought (eight uses with the wall-end switch, two spares); S-016 two drawn, two bought; S-023 two bars; S-039 one chain drawn as two loops.

## Amendment (R-20261209-2207-synth, 2026-12-09)

- **From T-0182 (#242, merged):** register rows wanted, with `order: O-003`, a `SPARES` entry and a looked-up price each: three M2 × 6 cup-point grub screws (ISO 4029; the manifest's `tray_nose`, `bom_id` "none yet"), two M2 button-head screws about 10 mm and two M2 nuts for the Z home cradle. `bin_plug` is a new printed part, three per machine: add it to the print set's count. Tell demo the row ids so `tray_nose` gets its `bom_id` → `lanes/cad/findings/T-0182.md`.

## Amended by R-20261210-2205-synth (2026-12-10)

- T-0203 (merged; ADR-0016 Amendment 3 C6) adds for the reach motor mount: four M2.5 × 6 countersunk screws (DIN 965, length `[assumed]`), two M3 countersunk screws and two M3 nuts, and one small bottle of cylindrical retaining compound (bearing-mount grade) for the idler pins. Rows with `order: O-003` and `SPARES` entries. See `lanes/mech/findings/T-0203.md`. mech's T-0246 may change the screws' heads (review found the countersinks too near the plate's edge): price what `main` says when you start.

## Amended by R-20261210-2348-synth (2026-12-11)

- T-0204 merged (register 68 rows, O-003 65 lines, 12 lines unpriced). Its review left for this task: **S-047** was not re-read (its page refused both routes; read it through another seller or CI and re-date it); three generated "Re-read before ordering" lines contradict their rows: S-051 says "3 are needed" (4), S-024 says "three reads" (four), S-020 still says "On Demand" though it now reads "In stock, 4 units"; the order page shows three-decimal unit prices to the cent (S-058 reads 30 × $0.46 = $13.89; S-062 and S-063 likewise): print the unit price as read. S-035's move from machine to bench only is not shown by `--changes` (a `use` change should print).
- Rows T-0204 did not reach: T-0183's (PETG for `bin_board_tray`, M3 and M2.5 thread-forming screws, cable ties, four rubber feet). From T-0228: the three tray-lip grub screws are **M2 × 8**, not M2 × 6 (ADR-0016 lines 751 to 782 still say 6 until T-0255). From T-0206: the guide's tools table gained a multimeter and three feeler gauges (0.15, 0.25, 0.9 mm are used); S-023's "cut by hand" contradicts the guide's "never cut metal".
- Adafruit showed 2 of the 4 S-051 pairs in stock; the second seller named is in the UK. The cord grommet stays unpriced until cad makes the hole round (cad, proposed).

## Amended by R-20261211-0624-synth (2026-12-11)

- T-0202 (merged) decided the reach rail's ten screws and the carriage's four are M2 × 5, not M2 × 6 (`lanes/bom/build_bom.py:281` and the `UNPRICED` line still say M2 × 6).
- `cad/assembly.py` now names S-052 for the reach pulley; that row is a ZYLtech listing while cad's model takes its sizes from the Solarbotics part (flange may be 15 mm, not 13). Make row and model the same part, or say why not.
- T-0190 (merged) adds one printed part (`track_motor_mount`, 17.1 cm³) and four M3 × 8 screws `[assumed]` with no row.
