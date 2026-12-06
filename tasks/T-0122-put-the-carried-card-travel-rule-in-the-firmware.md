---
id: T-0122
title: Put the carried-card travel rule in the macros and the motion interface
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [simulation/klipper/, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0122.md]
claimed_by: R-20261206-1023-worker
---

## Goal

ADR-0016 Amendment 1 (T-0093) adds one rule the printed shell depends on: while the pump is on, the track moves only with the head over the rear row, because the webs that stiffen an upper bin's shelf stand between the front pockets. Make the firmware enforce it.

## Context

- `docs/decisions/ADR-0016-bin-module-mechanics.md` (Amendment 1), `lanes/mech/findings/T-0093.md` ("What the rule costs")
- `simulation/klipper/config/machine.cfg` (`_GOTO`, `PARK`), `simulation/klipper/test_macros.py`
- `docs/interfaces/ICD-03-motion.md` section 4
- T-0109 edits the same files (reach limit, two-speed touch): whichever runs second builds on the first
- `lanes/fw/LANE.md`, `lanes/fw/INBOX.md`

## Acceptance criteria

- [ ] With the pump on, every travel draws the head back to the rear row before the track moves and reaches out after; with the pump off travel is as today
- [ ] A check in `test_macros.py` fails if any track move happens with the pump on and the head forward of the rear row, across every pocket pair, the station, the trays and `PARK`
- [ ] ICD-03 section 4 states the rule, keyed on the pump, with its change-log line
- [ ] The extra time per carried travel is measured on Klipper's clock and compared with mech's 0.64 s mean `[derived]`
- [ ] The finding tells `sim` exactly what the twin must mirror (T-0123)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- A lift current limit (T-0052 states what the board can do first).
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0041-synth from finding T-0093 merged on 2026-12-05.

## Amended by R-20261205-0802-synth (2026-12-05)

- Use the same line as the CAD checks and the sweep (T-0121): cup at or behind the rear-row centre minus the 0.75 mm placing error while the track moves with a card.

## Amended by R-20261205-0916-synth (2026-12-05)

- ADR-0018 (T-0070): no move starts with the cover loop open and a running move finishes, then everything holds. If the input exists by then (T-0071), add it here and to ICD-03; otherwise say so in the finding.

## Amended by R-20261205-1516-synth (2026-12-05)

- The twin now has the rule (T-0123): `simulation/twin/movetime.travel_path` is the one statement of the path. Make `_GOTO` and `PARK` produce the same corners, including the twin's pump-on `PARK` reaching forward again at the well, or contest that in the finding and change the twin in the same pull request. Add a CI check that the macros' moves equal `travel_path`'s corners.
- ICD-03 does not state the rule yet: state it there (the line is bin y 144.75 = motion Y 10.75; T-0123's finding writes '+ 0.75' in the motion frame where ADR-0016 writes '− 0.75' in the bin frame: same line, say so once).

## Amended by R-20261205-1624-synth (2026-12-05)

- From the review of T-0140: ICD-03 section 3b says everything refuses with `E_NOT_HOMED` after a probe error; `machine.cfg` and the twin leave `GRIP`, `RELEASE`, `LIGHTS` and `SET_POCKET_OFFSET` working (C-240). Make the sentence match, unless T-0137 has already. The twin's `test_icd.py` now reads ICD-03: a changed parameter or bound sentence turns `sim twin` red until the twin follows.

## Amendment (R-20261205-1809-synth, 2026-12-05)

From T-0052 (merged): set the lift's `run_current` to about 0.31 A `[assumed]` with no `hold_current`, and `sense_resistor: 0.110` `[verified in lanes/elec/findings/T-0052.md]`; check the lift still reaches its top speed at that current in the twin's clock. Review correction: at efficiency 0.3 Klipper's real setting is 0.337 A, not 0.326 A (the finding's search included `vsense` codes Klipper never picks), giving about 44 N down, 22 N up and 16 N on the follower. If T-0137's rework has not merged when you start, do not touch `TOUCH`.
