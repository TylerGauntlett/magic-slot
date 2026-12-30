---
id: T-0555
title: Draw the valve's two push-in fittings (S-090) at its ports, so every machine row of the parts list has a place in the drawing
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0536]
needs: none
outputs: [cad/bought/, demo/components.json, lanes/demo/RECORD.md, lanes/demo/findings/T-0555.md]
claimed_by: R-20261230-0812-worker-T-0555
---

## Goal

The order point's OP-8 is not met for one row: S-090, the fittings in the valve's two ports, is neither drawn nor exempt. After this task the page shows both, and OP-8 no longer names the row.

## Context

- `lanes/qa/release_checks.py` `EXEMPT` and `blueprint_rows()`: "small part:" does not exempt a row (ADR-0023 Amendment 1), so S-090's entry in `demo/components.json` `excluded` has to give way to two drawn parts. Do not reword it to a word that exempts: a fitting is no fastener
- `cad/bought/kq2.py` and `kq2h04_m5a.py` (T-0536) hold the button and the sister fitting; `cad/bought/ev3.py` has the ports (`PORT_Z`, IN at -x, OUT at +x). SMC's catalogue is already rendered by `demo-datasheets` (`kq2full`); the pages it keeps are chosen by a pattern that does not name KQ2H03-32A
- `release/bom/bom.csv` row S-090 (SMC KQ2H03-32A, #10-32 to 5/32 in tube); finding T-0536 for the tubes that end at the valve now

## Acceptance criteria

- [ ] Two instances with `bom_id` S-090 and a model stand in the valve's ports; sizes `[verified: <url>, <date>]`, or `[assumed]` with the page looked for named in the finding.
- [ ] The tubes at the valve end in the fittings' mouths; `demo/build.py --check` shows no new overlap, misfit or conflict, and no accepted exception is added.
- [ ] `python3 meta/order_point.py` no longer lists S-090 among the rows the blueprint neither draws nor exempts.
- [ ] `lanes/demo/RECORD.md` (the counts, family 7, the detail line about S-090) and `demo/README.md` say what is true; the list under "Part of a headline decision" still opens "None".
- [ ] `cad`, `demo`, `release checks`, `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The valve's screws (T-0541). The sweep at real shapes (T-0554).

Created by R-20261230-0651-reviewer (2026-12-30) from the review of T-0536 (#775).
