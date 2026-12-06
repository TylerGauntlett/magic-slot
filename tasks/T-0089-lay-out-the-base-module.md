---
id: T-0089
title: Lay out the base module: show that everything in it fits
lane: mech
phase: F1
status: claimed
priority: 2
depends_on: [T-0166]
needs: none
outputs: [lanes/mech/base_layout.py, lanes/mech/findings/T-0089.md]
claimed_by: R-20261206-0440-worker
---

## Goal

The base is 70 mm high and must hold the track rail and cart, the lift-motor trough, pump, valve, vacuum sensor, control board, Pi, the light regulator and two power entries. No drawing or budget shows they fit. Produce a checked layout (a script in the style of `section_check.py`) with an envelope and position for each part, for `cad` to add mounts and `elec` to route wiring.

## Context

- `docs/interfaces/README.md` ("Not covered by any ICD yet"); `lanes/sys/findings/T-0023.md`, `lanes/elec/findings/T-0033.md` (both proposed this)
- `lanes/mech/section_check.py`, `docs/decisions/ADR-0016-bin-module-mechanics.md`, `lanes/cad/findings/T-0065.md` (base as drawn, side ports)
- `lanes/elec/RECORD.md` decision 2 (board 103.75 × 70.25 mm; adapter stays outside)
- `docs/risks.md` RK-11 (PLA near warm parts)
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] Every part in the base has an envelope with a tagged size and a position; the script asserts no two overlap and none crosses the cart's swept path, and fails if one does
- [ ] Clearance to PLA from the motor, pump and board is stated against RK-11
- [ ] Where the 24 V plug, the Pi's USB-C lead and the camera cable enter or leave is stated
- [ ] If it does not fit in 70 mm, the finding says what grows and by how much, and lists the twin parameter and demo change needed (blueprint rule)
- [ ] Mount positions are listed for `cad` in Impacts
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1503-synth from the findings merged on 2026-12-04 (T-0020, T-0022, T-0023, T-0031, T-0033, T-0075).

## Added by R-20261204-1757-synth

- The base as drawn (T-0067): track rail underside 36 mm above the base floor, cable port 60 × 20 mm in front of the trough, no mounts yet. Give cad an envelope for each item (pump, valve, boards, track motor, belt idler, barrel jack).

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0126: the home switch goes on the tower base. ADR-0025 and T-0142: the Pi must reach both the camera's 150 mm cable and the display's cable; T-0144 (the screen's frame) waits on where this task puts the Pi.

## Amendment (R-20261205-1809-synth, 2026-12-05)

From T-0142 (merged): the Pi's centre must sit inside X 30 to 80, Y 95 to 190, Z -55 `[derived: lanes/elec/scripts/pi_reach.py, on assumed socket positions]` so that both the camera's 150 mm cable and a 457 mm display cable reach; today's drawn spot (36, 72) is outside. Review note: the committed script has no 457 mm row and an unstated X >= 30 limit (T-0159 fixes the script); the reviewer re-ran it at 457 mm and the box held. From T-0052: the control board's envelope is 105.1 x 70.25 x 18.2 mm; hole positions are unread, so plan slotted standoffs.

## Amendment (R-20261205-2131-synth, 2026-12-05)

**Now waits on T-0166.** ADR-0027 (merged) puts every component in the starter's two bases and folds this task's budget into its section 5 (270 cm² of 349 cm², 789 cm³ of 2,336 cm³ `[derived from assumed]`); T-0166 fixes the riding track motor's envelope, the rack curb and the trough the cart sweeps. Lay out against those. Review of #152: the lift screw stays trimmed (Amendment 3 defers it here); the reach NEMA 11 drops into the trough at z −21.2. Review of #157: the 24 V jack as placed is 38 mm into the swept trough.

## Amendment (R-20261206-0334-synth, 2026-12-06)

- T-0166 and T-0071 have merged: the jack is on the tower base's left end wall (−114, 30, −45), the board in base 2's front (360, 41, −54), the Pi on the deck in base 1 (55, 95, −40, rotation 2). Found in review: at that place the Pi spans y 67 to 123 and straddles the front compartment's wall line (y 83 to 85); the X home pair as routed crosses the cable loop's keep-out (y 85 to 153) in the tower base; ICD-02 section 5 still says Z −55 (T-0179 corrects the text; you place the part).
- Trough keep-out: nothing fixed behind y 128 above z −64 (ICD-01 section 6). The track motor parks under bin 1 (x 24.7 to 67 from the mast at home), 3 mm under the bin floor.
