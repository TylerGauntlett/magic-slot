---
id: T-0621
title: Take the prices out of mech's and sys's lane reports, and hold both to the register by the check that holds the others
lane: sys
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0593]
needs: none
outputs: [lanes/mech/RECORD.md, lanes/sys/RECORD.md, lanes/elec/scripts/no_prices.py, lanes/sys/findings/T-0621.md]
claimed_by: R-20270102-1806-worker-T-0621
---

## Goal

ICD-02 and the reports of elec and vision quote no price, stock count or shop: the register (`release/bom/bom.csv`) alone has the money, and `lanes/elec/scripts/no_prices.py` (CI, `elec cables`) fails when a
figure comes back (T-0543, T-0593). T-0593's finding ran the same check by hand on the other reports and found two amounts in mech's and one in sys's. After this task those are gone or named as what they
are, and the check reads both reports, so that no lane report Tyler reads can carry a price the register has since moved.

## Context

- `lanes/vision/findings/T-0593.md`, "Proposed next tasks" (the lines it found: mech's "about $110 cheaper" in the pump-and-valve row and "about $42 `[assumed]`" for the eight cover sensors; sys's
  "$151.68 of today's bench list … prices verified 2026-12-04"); `lanes/elec/findings/T-0543.md` for what the check reads and how its self-test plants faults
- `lanes/elec/scripts/no_prices.py`: `REPORTS`, `Report`, the self-test. Mech's and sys's reports have no cost limit of their own and no decision-1 table of register rows: the script may need a report without either
- `grep -n '\$' lanes/mech/RECORD.md lanes/sys/RECORD.md`; read both reports by section. Dated status notes and the decision logs' history stay as they are, as in elec's and vision's reports
- Both reports are Proposed and not ticked; no headline changes here

## Acceptance criteria

- [ ] The undated text of `lanes/mech/RECORD.md` and `lanes/sys/RECORD.md` quotes no price, stock count or shop. A comparison that mattered to a decision (the cheaper pump pair, the sensors' cost) is kept in words or by
      register id, and the finding says for each amount what became of it.
- [ ] `no_prices.py` reads both reports, its self-test plants a fault in each, and `elec cables` starts on a change of either file (or the finding says which workflow runs the check instead, and `meta/PROTOCOL.md`
      "Checks that must be green" agrees).
- [ ] The finding says whether any other lane report still quotes a price (the same check run by hand on the remaining seven), with file and line, and proposes at most one task for them.
- [ ] While `meta/PROTOCOL.md` is open for the line above, or otherwise in one sentence: "Before every push" names `python3 meta/board.py validate`, which since T-0584 shows a left-over conflict marker before the
      push (`lanes/sys/findings/T-0584.md`).
- [ ] `board`, `elec cables` and what else starts are green. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing a price, a register row or any report's headline. The reports of the other seven lanes (name what you find; do not edit them).

Created by R-20270102-0304-synthesizer (2027-01-02) from the review note of T-0593 (#892) and of T-0584 (#887).
