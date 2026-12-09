---
id: T-0161
title: Add the pump, polarity and firmware checks to the pick-rig bench request
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0161.md, human/bench/B-001-recognition-bench.md, lanes/qa/release_checks.py]
claimed_by: R-20261209-1650-worker-T-0161
---

## Goal

Four merged findings ask B-002 for measurements it does not contain. Add them so one bench session answers them. `Status: requested` stays; nothing here is run by an agent.

## Context

- `lanes/app/findings/T-0149.md` (pump runs with no time limit while a fault holds a card, `[assumed]` continuous duty: C-248); `lanes/elec/findings/T-0052.md`; `lanes/fw/findings/T-0117.md`; `sync/runs/R-20261205-1809-synth.md`
- `human/bench/B-002-pick-rig.md`; `lanes/qa/thresholds.md` (TH-H1, TH-H2)

## Acceptance criteria

- [ ] B-002 gains: a continuous pump-run step (how long, what is read: case temperature, vacuum held; the pass mark `[assumed]`); the FAN output polarity check **in stage 2** (stage 1 uses no control board); the board's hole spacing by calipers; the lowest current at which the lift still lifts; a flash-and-version line in stage 2's setup (the pinned versions in `release/firmware/versions.env`)
- [ ] No step claims to measure an output's current *rating* (a bench cannot)
- [ ] Every new step cites only parts in the register, or names the row that is missing
- [ ] `thresholds.md`: a line checking `samples_tolerance` equals TH-H1 once T-0137's rework merges (write it conditional on that), with nothing restated that T-0137 still owns
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- B-001's three screen checks (T-0146, amended)

## Amendment (R-20261206-1016-synth, 2026-12-06)

- From T-0094 (`lanes/mech/lift_tolerance.py`): add two marks the lift's ±0.5 mm leans on and nothing measures: held-card curl under 1.5 mm below the lip plane (B-002) and lift nut backlash under 0.23 mm (B-002 stage 2). From T-0159: caliper the control board's mounting-hole diameter (M3 `[assumed]`) in B-002 stage 1. From T-0144: a thread-forming M3 in a 2.6 mm pilot through a 3 mm wall and a 1.0 mm held gap are `[assumed]`: propose them for B-003's next coupon, do not edit B-003's Status.

## Amendment (R-20261209-0410-synth, 2026-12-09)

- From T-0099's review: B-002 stage 1 reads the cover loop input (PA0, a thermistor socket with about 4.7 kΩ pull-up `[assumed]`) open and closed, and PA1 at the Z-probe header; stage 2 finds the motor directions (stock Klipper inverts X and Y, `machine.cfg` does not) and **whether the lift reaches 50 mm/s at its starting current** (0.306 A as the file stands, 0.337 A proposed: fw T-0201); this top-speed check has no other owner.
- From T-0168's review: a calliper reading of the MGN7 rail's counterbore depth and the carriage's thread depth, if cad's T-0202 could not read them from a drawing.

## Amendment (R-20261209-0523-synth, 2026-12-09)

- From T-0187: B-006 (the base joint, still unwritten) should test the snap latch and its 2 mm hex-key release, the pins, the leaf (a 10.5 mm one-sided overhang at about 10 degrees, printability doubtful) and the step at the seam.
- From T-0088 and T-0108: B-001 part A rows for the machine's arrangement are T-0208's; do not duplicate them here.

## Amendment (R-20261209-1415-synth, 2026-12-09)

- **From T-0129 (merged): add TH-H6 "home over-travel" and B-002 stage 2 step 29b** as its finding proposes, with one change review requires: **a feeler gauge after the lift has come to rest cannot see the elastic ring-up (0.106 of the 0.199 mm), and part (c) measures after `HOME` has stepped back 1.0 mm.** Use a peak witness at the stop (a contact foil or a continuity check between band and stop, or a wax or modelling-clay dab read afterwards) for (a) and (c). ICD-03 line 178 says "step 29": name the step once and tell fw (T-0210 corrects the ICD).
- **From T-0158 (merged): B-002 stage 2's setup runs `release/firmware/install.sh` with the flashed board plugged in.** It must print `board: /dev/serial/by-id/usb-Klipper_stm32g0b1xx_…`, and `HOME` must report `v0.14.0-0-gc9559fa` on both halves.
- **From T-0120 (merged): B-001 and B-002 say "Delivered by O-001" and "Optional lines of O-001".** They are lines of O-003 now (its bench subset, marked ⚑). Decide whether B-002 uses the machine's sensor S-049 + S-050 in place of S-010 (−$29.95, no header to solder); if so tell bom in the finding (bom drops the line). `human/bench/B-001-recognition-bench.md` is added to this task's outputs.

## Amendment (R-20261209-1540-synth, 2026-12-09)

- From T-0061 (merged): the B-001 stand is drawn (`cad/parts/photo_station.py`, three prints, about 476 cm³). B-001 part A (lines 52, 80, 81, 92) still describes 110 mm and a 95 × 70 window: rewrite it for the stand as drawn (card at 112.8 mm; the machine's strips in the seats at ±29.9 mm behind diffuser and crossed film; then the fallback ledges with `photo_station_frame_wide`; one row for exposure through the film). The four corner tabs show in the picture and the wide rest hides 1.5 mm of each short end: recognition must not depend on them. See `lanes/cad/findings/T-0061.md`.
- From T-0209 (merged): B-001 part B's index has a source now, the release `index-20261204`.
