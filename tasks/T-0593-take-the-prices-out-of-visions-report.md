---
id: T-0593
title: Take the prices out of vision's lane report, and hold it to the register by the check that holds ICD-02
lane: vision
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0543]
needs: none
outputs: [lanes/vision/RECORD.md, lanes/elec/scripts/no_prices.py, lanes/vision/findings/T-0593.md]
claimed_by: R-20270101-2248-worker-T-0593
---

## Goal

`lanes/vision/RECORD.md` still quotes prices beside its parts, and one is already wrong: the fallback camera S-003 stands at $45.05 where the register (`release/bom/bom.csv`) has $38.50.
T-0543 took prices, stock counts and shops out of ICD-02 and elec's report and holds both by `lanes/elec/scripts/no_prices.py` in `elec cables`. After this task vision's report names a part by its
register id, the register alone has the money, and the same check holds it.

## Context

- `sync/reviews` note of T-0543 (#834), folded in by R-20261231-1621-synthesizer; `lanes/elec/findings/T-0543.md`: what the check reads and how its self-test plants faults
- `lanes/vision/RECORD.md`: `grep -n '\$' lanes/vision/RECORD.md` (the camera's row, the fallback's row, the leads' row, "beyond about $50", decision table); read by section
- The report is Proposed and not ticked. Decision 1's "A cost for camera and lights beyond about $50" is a limit Tyler is asked to look at again, like elec's "about $240": keep the limit, say from the register whether it is passed.

## Acceptance criteria

- [ ] The undated text of `lanes/vision/RECORD.md` quotes no price, stock count or shop; each part carries its register id. Dated status notes and the decision log's history stay as they are, as in elec's report.
- [ ] `no_prices.py` reads vision's report too, with its self-test planting a fault there; `elec cables` starts on a change of that file (or the finding says which workflow runs the check instead, and `meta/PROTOCOL.md` "Checks that must be green" agrees).
- [ ] The finding says whether decision 1's limit is passed, with the sum derived from the register.
- [ ] `elec cables`, `release checks` and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The other ten lane reports (propose a task if a `grep` shows the same in one of them; do not edit them here).
- Any headline of the report.

Created by R-20261231-1621-synthesizer (2026-12-31) from the review of T-0543 (#834).
