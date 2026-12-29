---
id: T-0506
title: Count the filament spools from the slicer's grams, so the parts list holds the black PLA the print plan needs
lane: bom
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0473, T-0474]
needs: none
outputs: [release/bom/bom.csv, lanes/bom/build_bom.py, cad/print_set.py, release/print/print-plan.md, lanes/bom/findings/T-0506.md]
claimed_by: R-20261229-0004-worker-T-0506
---

## Goal

The print plan (T-0473) sliced every piece: with a tenth for waste, black PLA (S-086) needs one spool more than the parts list has. Order-point line OP-9 asks that the filament is on the
list, but its check reads only that each piece has a filament row, so it can read met with a spool missing. After this task the list and the plan agree, and a script says so.

## Context

- `release/print/print-plan.md`, "How much filament"; `cad/sliced.json` (grams per piece); `lanes/cad/findings/T-0473.md`, Evidence and the `bom` impact
- `lanes/bom/build_bom.py`: `PRINT_FILL`, `PRINT_WASTE`, `PRINTED_LEFT_OUT` (it puts `photo_station` in the grey spool S-081; B-001 and ICD-06 want it black), and the function that gives
  S-086's kilograms and spools
- `cad/print_set.py` imports `build_bom.py`: do not make the two import each other in a circle; `spools_text` there writes the plan's sentence about a missing spool
- `lanes/qa/release_checks.py`, `print_plan_problems` (OP-9)

## Acceptance criteria

- [ ] S-086, S-081 and S-087 are counted from the slicer's grams (or the finding says why not), `photo_station` under S-086, and the number of spools of each is at least what the plan's
      table asks for; or the finding shows why fewer reach.
- [ ] A check that CI runs fails, by name, when the plan's table asks for more spools of a row than the register has.
- [ ] The register, the order page and the print plan are written again from their scripts and agree; the finding gives the old and new totals (`build_bom.py --changes`).
- [ ] *(Added by review of T-0474, 2026-12-28; the reason for priority 1)* **The grey and the black bin are swapped.** `bin_shell_io` (bin01, position 7's walls round the card) is
      printed in grey S-081 and `bin_shell_cam` (bin00, bay 1 under the card) in black S-086, as ICD-06 section 1a asks: `GREY_IN_MACHINE` and S-081's "used for" in
      `build_bom.py`, plates W5 and W6 and their note in `cad/print_set.py`, the plan written again. A test fails when the grey piece is not the one that holds position 7
      (`station_pockets()` in `cad/parts/bin_shell.py`, or bin01's `part` in `demo/cad_positions.json`).
- [ ] The cost of one more column uses the same grams.
- [ ] `bom`, `cad / build`, `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Marking anything ordered or approved. Reading prices again (T-0502). Changing a part or a plate.

Created by R-20261228-2032-reviewer (2026-12-28) from T-0473's finding (#709).
Amended by R-20261228-2103-reviewer (2026-12-28) from T-0474's finding (#711): the two bins' colours, priority 3 to 1.
