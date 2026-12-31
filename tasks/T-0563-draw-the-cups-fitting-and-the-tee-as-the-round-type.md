---
id: T-0563
title: Draw the cup's fitting and the tee as SMC's round type, which is the type on the order
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0555, T-0557]
needs: none
outputs: [cad/bought/, lanes/demo/RECORD.md, lanes/demo/findings/T-0563.md]
claimed_by: R-20261231-1100-worker-T-0563
---

## Goal

T-0536 drew S-012 (KQ2H04-M5A) and S-014 (KQ2T04-00A) from the catalogue's oval pages. T-0555 found that a number without a `1` at its end is the round type. After this task both are drawn as the type that is bought.

## Context

- `lanes/demo/findings/T-0555.md`, "Round, not oval": pages 105 and 120 of the catalogue for the round type, 9 and 19 for the oval; `cad/bought/kq2.py`, `kq2h04_m5a.py`, `kq2t04.py`; `kq2h03_32a.py` is drawn round already
- `release/bom/bom.csv` rows S-012 and S-014: the sellers' pages, to confirm the type of each number
- T-0557 gave the cage's slot room for a 10 mm oval button. A smaller round one fits there too: do not narrow the slot

## Acceptance criteria

- [ ] Both models carry the round type's sizes, `[verified: <url>, <date>]` with the page number, and the finding says what confirms that the numbers on the order are round.
- [ ] `cad/tests/test_head_fitting.py` (T-0557) still holds the fitting clear of the cage with the new shape; its counter-example is kept or replaced with a reason.
- [ ] The line on the oval buttons is out of `lanes/demo/RECORD.md`.
- [ ] `cad`, `demo`, `release checks`, `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The head's printed parts. The tubes' check (T-0564).

Created by R-20261230-1001-reviewer (2026-12-30) from the review of T-0555 (#786).
