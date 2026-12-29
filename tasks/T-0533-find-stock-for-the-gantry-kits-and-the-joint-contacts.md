---
id: T-0533
title: Find a source in stock for the lift's gantry kits and the joint contacts, and re-read the rows that pass 30 days by 2027-01-10
lane: bom
phase: F3
status: claimed
priority: 2
model: opus
depends_on: [T-0502]
needs: none
outputs: [release/bom/bom.csv, lanes/bom/build_bom.py, human/orders/order-03-one-order.md, lanes/bom/findings/T-0533.md]
claimed_by: R-20261229-1643-worker-T-0533
---

## Goal

Two lines the machine cannot do without had no US stock on 2026-12-29: S-024 (gantry kits, `Unavailable` on every read since 2026-12-04, its named substitute out too) and S-051 (joint contacts). And 16 rows
no reader could open pass 30 days between 2027-01-03 and 2027-01-10, which turns OP-8 red. After this task both lines can be bought, or the finding says what has to be redesigned, and no row is past 30 days.

## Context

- `lanes/bom/findings/T-0502.md`: "Rows not read again" (what was tried), S-051's five sellers under "Evidence", "To re-read every row" (the one dispatch)
- `lanes/bom/build_bom.py`: the rows S-024, S-051, S-033, S-011, F-004 and their `RECHECK` notes. S-024's row lists the screws and spacers a bare plate needs beside it; RobotShop Canada was not read again
- What each part must keep: ADR-0016 C7 (the carriage rests on the kit's wheels and eccentric spacers), ADR-0027 and ICD-02 section 6 (six pins, one pair at every joint, four in the MVP)
- T-0505 and T-0514 also touch the register: take their rows as they stand on `main`

## Acceptance criteria

- [ ] S-024: a kit, or a plate with every screw, wheel and spacer named and priced as rows, in stock on its seller's page on the day read. A part of another size is not swapped in: it becomes a proposed cad task.
- [ ] S-051: four pairs from a seller that has them or gives a date before the order point, or a named part with the same pins and pitch. If none exists the finding says so and proposes the design change.
- [ ] Each of the 16 rows is read again, or moved to a seller whose page can be read at no more than its price plus a parcel, or listed with what was tried. No row is dated anew without a read.
- [ ] The finding lists every line added, dropped or swapped with old and new totals (`build_bom.py --changes`), and the date the next row passes 30 days.
- [ ] `bom`, `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The pump and valve (S-007): T-0534. Ordering or approving anything: Tyler orders once, at the order point.

Created by R-20261229-1517-reviewer (2026-12-29) from T-0502's finding (#746).
