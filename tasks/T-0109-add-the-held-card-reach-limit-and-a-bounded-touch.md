---
id: T-0109
title: Add the held-card reach limit and a bounded touch to the motion commands
lane: fw
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [simulation/klipper/, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0109.md]
claimed_by: R-20261205-0251-worker
---

## Goal

Two gaps in the command set found on review. With a card held the reach must stop at 108.2 mm or the card meets the front wall (T-0068). And a `TOUCH` with a stuck switch on the top level drives the head to the end of the lift's travel.

## Context

- `lanes/cad/findings/T-0068.md` (judgment call 5; `cad/parts/retriever_envelope.py`)
- `lanes/fw/findings/T-0072.md` (the stuck-switch case is disclosed there)
- `simulation/klipper/machine.cfg`, `simulation/klipper/test_macros.py`
- `lanes/fw/LANE.md`, `lanes/fw/INBOX.md`

## Acceptance criteria

- [ ] A reach move past the held-card limit is refused with a named error while the grip flag is set; the limit is read from the CAD or twin constant, not retyped; a CI test shows it
- [ ] `TOUCH` never travels more than a stated distance below the expected stack top for the pocket it is over, with a CI test for a switch that never trips
- [ ] ICD-03 section 3 lists the new refusals
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1828-synth from the findings merged on 2026-12-04.

## Amended by R-20261205-0041-synth (2026-12-05)

Raised to priority 1. From T-0082 (`lanes/sim/findings/T-0082.md`): `TOUCH` going down the whole plunge at 5 mm/s is 34 % of filing time and 54 % of a first deck pull on the configured limits, and neither speed Tyler accepted is met because of it (32 to 41 min per 100 cards against about 30; 20.8 h against overnight). Make the bounded touch a **two-speed touch**: `TOUCH EXPECT=<mm>` comes down at the lift's normal speed to a stated margin above the expected height, then at the touch speed. The firmware still does not judge the pick. Added criteria:

- [ ] `TOUCH EXPECT=` is in ICD-03 and the macros, with a CI test; a touch with no `EXPECT` behaves as today
- [ ] `simulation/twin/check_klipper_clock.py` or the finding gives the time of one touch onto an empty floor and onto a full pocket, before and after
- [ ] The finding says what the twin must change (`movetime.touch_s`) as a proposal to `sim`; the margin carries an evidence tag and names the bench step that sets it
