---
id: T-0163
title: Let the twin run a wall of two, three or four columns, numbered by column
lane: sim
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0163.md]
claimed_by: R-20261205-2316-worker
---

## Goal

ADR-0027 (T-0155, merged) makes the wall a 2 × 2 starter plus 1 × 2 columns that the machine counts at start-up. The twin still has one fixed 3 × 2 wall. After this task the twin takes its column count at run time (2 to 4), numbers pockets by column as ADR-0027 section 7 does, and models a column joining or leaving between runs, so the service (T-0170) and the end-to-end suite (T-0045) can be tested at each width.

## Context

- `docs/decisions/ADR-0027-*.md` sections 6 (counting the columns, the events table) and 7 (17 / 29 / 41 pockets; numbering); `lanes/sys/findings/T-0155.md`
- `simulation/twin/params.py`, `twin.py`, `movetime.py`, `ENCLOSED_ROLES`; `docs/interfaces/ICD-01-*.md` section 3; `lanes/app/findings/T-0062.md` (proposes one scratch pocket per level and named returns pockets: fold in or say why not)
- The track drive becomes a rack and pinion (62.61 mm a turn `[derived]`); do not change `machine.cfg` (fw, T-0169): read it as today
- Review of #157 (`sync/runs/R-20261205-2131-synth.md`): the motor's place is open (T-0166), so keep travel limits a parameter

## Acceptance criteria

- [ ] `Twin` takes the number of columns (2, 3, 4); the default stays the MVP (3 across); pocket numbering per ADR-0027 section 7, with the kept pockets (1, 19, 20, 21, 28 to 30) where the ADR puts them, tested
- [ ] A `measure_wall` command or equivalent returns the travel to the striker for the configured width, with the ADR's formula `N = round((T − 438) / 216) + 2` tested at each width and at ± the seam tolerance
- [ ] The existing twin suite passes unchanged at the default width (330 passed, 2 xfailed on `main`) and a reduced set passes at 2 and 4 columns
- [ ] `TIMES.md` regenerated; say what filing and a deck pull cost at each width
- [ ] The demo and the collision sweep still build (`python3 demo/build.py --check …` as in `.github/workflows/demo.yml`); if they cannot follow a width change yet, say so and propose the demo task rather than editing `demo/`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The service (T-0170), the firmware (T-0169), CAD (T-0167)
- Deleting the open wall (T-0130)
