---
id: T-0198
title: Budget the lift's ceiling clearance at home in ICD-01, and close what T-0094 left
lane: mech
phase: F1
status: todo
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-01-mechanical.md, docs/interfaces/README.md, lanes/mech/lift_tolerance.py, lanes/mech/findings/T-0198.md]
claimed_by:
---

## Goal

ICD-01's lift tolerance is shown to hold where the clearance is smallest, at home, or the figure that makes it hold is stated; ICD-01 can then be marked ready on its lift rows.

## Context

- `lanes/mech/findings/T-0094.md` and its review (`sync/runs/R-20261206-1016-synth.md`): T-0094 merged partly met
- **Home is not budgeted.** ICD-01 lines 134-143 and README row 16 budget the ceiling only at travel height. At home the beam is 1.0 mm higher: 0.9 mm nominal, 0.38 mm by T-0081 (amendment R-20261205-0156 on T-0094 named T-0081's 0.20 and 0.38 mm). `lift_tolerance.py`'s own structural terms (0.37 mm) nearly use that up before the Z home switch's hand-set slot of ±1.5 mm (ADR-0016 Amendment 4). T-0129 (fw, ready) budgets the homing over-travel against the 1.9 mm headroom: agree the figures with it, do not duplicate it
- T-0093's items are not in ICD-01 (head and beam behind y 18.5, land webs, the travel rule as an ICD-03 constraint); T-0122 (fw) puts the travel rule in the macros. Say which belong in ICD-01 and add them, or say why not
- `docs/interfaces/README.md:39` says "Open: five" and lists six rows (2, 4, 5, 8, 11, 18); rows 9 and 17 are counted closed with a remainder each. ICD-01 section 3: the 3 × 3 row shows 47 / 3,995 while the text below says 46 / 3,910. ICD-01 has two untagged rows (`docs/evidence-audit.md` section 7). The lift's 0.10 mm backlash rests on an anti-backlash nut ADR-0003 only assumes
- T-0189 also edits ICD-01 (section 6): build on what has merged

## Acceptance criteria

- [ ] `lift_tolerance.py` computes the ceiling clearance at home with every term tagged, and ICD-01 states the result and the value that would break it; if it does not hold, the cheapest change is decided and recorded
- [ ] T-0093's items are in ICD-01 or dismissed with a reason; the README count, the 3 × 3 row and the two untagged rows are corrected
- [ ] `pytest simulation/twin` passes (`test_icd.py` reads ICD-01); ICD-01 stays Draft
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The homing move itself (T-0129); the rack backlash (T-0189); the wall-end switch (T-0180)

Created by R-20261206-1016-synth (2026-12-06).

## Amendment (R-20261209-0410-synth, 2026-12-09)

- **ICD-01 still does not list the covers** (its "Open in this draft" says so; T-0094 merged without them). The interface index's row 11 was closed with this as its named remainder (T-0139): list the top plates and back covers, their magnets and the cover loop's contact places, from ADR-0018 and `lanes/mech/cover_check.py`, and reword row 11's cell in `docs/interfaces/README.md`.

## Amendment (R-20261209-0523-synth, 2026-12-09)

- From T-0088 (merged): ICD-01 lines 96 and 163 still describe the station before ADR-0013 Amendment 1 (pocket 19 over bay 1, card at travel height Z 142.8, lens Z 30.0). Bring them in line.
