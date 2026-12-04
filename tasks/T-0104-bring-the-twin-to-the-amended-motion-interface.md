---
id: T-0104
title: Bring the twin to the motion interface as amended: new commands, error names and heights
lane: sim
phase: F1
status: todo
priority: 1
depends_on: []
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0104.md]
claimed_by:
---

## Goal

ICD-03 changed under the twin (T-0072): four commands the twin lacks, two error names it still raises that no longer exist, and heights that are now negative from a zero at the top. Make the twin speak the interface as written so the service can be moved to it.

## Context

- `docs/interfaces/ICD-03-motion.md` section 3 and its change log; `docs/decisions/ADR-0020-*.md`
- `lanes/fw/findings/T-0072.md`
- `simulation/twin/twin.py` lines 260 and 267 raise `E_NO_TOUCH`; ICD-03 gives `E_NOT_AT_POCKET` at the station and Klipper's own message otherwise
- `simulation/twin/params.py`: `TRAVEL_Z_MM` 160 is stale (ICD-03: 141.3 plus margins)
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] The twin accepts `LIFT`, `TOUCH SAMPLES=n`, `SET_POCKET_OFFSET` and the idle park, or the finding says why one stays out of the twin
- [ ] No error name exists in the twin that ICD-03 does not list, and the reverse; the ICD-text test enforces both directions
- [ ] `TRAVEL_Z_MM` and the Z sign convention match ICD-03, or the difference is proposed to fw with a reason
- [ ] `simulation/twin/README.md` matches; all twin and service suites pass
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1828-synth from the findings merged on 2026-12-04.
