---
id: T-0239
title: Give the photo station's new bench rows thresholds, and add the restart time and the floor temperature over the track motor
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [human/bench/B-001-recognition-bench.md, human/bench/B-002-pick-rig.md, human/bench/B-005-shelf-joint.md, lanes/qa/thresholds.md, simulation/e2e/, lanes/qa/findings/T-0239.md]
claimed_by: R-20261225-1409-worker-T-0239
---

## Goal

Three merged tasks left lines for the bench pages: T-0208 added B-001 steps 7c and 7d and rows A9 to A11 with no `TH-` row, T-0184 waits an `[assumed]` 30 s for the controller to restart, and T-0179 holds the track motor at 0.4 A under a printed floor.

## Context

- `lanes/vision/findings/T-0208.md`, `lanes/app/findings/T-0184.md`, `lanes/elec/findings/T-0179.md` (each: Impacts on qa)
- `lanes/elec/track_current.py`: 0.73 W standing, 46 °C worst case computed; elec proposes a 45 °C mark, 1 °C under its own model: choose the mark and say why
- `lanes/qa/thresholds.md` section 9: a bench verdict is written only by the synthesizer or a human-assist session; `test_thresholds.py` pins some rows to the wording
- T-0234 edits the same two bench pages: if it is in an open pull request, build on its branch's text or keep to separate sections

## Acceptance criteria

- [ ] `TH-` rows for A9 to A11, and A3 restated as 1.45 mm, all `[assumed]` and tied to ICD-06 section 1 and 1a
- [ ] A bench step that times `FIRMWARE_RESTART` to `ready` on the real board, with a threshold against the service's 30 s wait
- [ ] A bench step for the bin floor's temperature over the standing track motor after 30 min at 0.4 A, with its mark
- [ ] B-002's supports note no longer tells Tyler to turn `pick_head_mount` over: the file prints wide face down since T-0312 (added on its
      review). Say whether B-003's three overhang readings (steps 23 to 25) get `TH-` rows beside TH-C1 and TH-C2, or stay on the page
- [ ] Both pages keep `Status: requested`; nothing is shown as awaiting approval; a tool the steps need that is not in the register (a thermometer is announced in T-0231) is named for bom in the finding
- [ ] `python3 meta/board.py validate`, `python3 lanes/qa/release_checks.py` and `test_thresholds.py` pass
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- B-006 (T-0230)
- The cover loop (T-0234)

Created by R-20261210-1539-synth (2026-12-10).

## Amendment (synthesizer R-20261213-0755-synth, 2026-12-13)

From T-0237 (merged, #316; `lanes/vision/findings/T-0237.md`, Impacts: qa):

- [ ] B-001 Part B (B5, TH-R4) times `identify(..., station=)` with a station calibration taken on the bench (one empty picture, five or more with a card, T-0282), not `identify(picture)`, and records the calibration's place error against the drawn place. CI's 0.41 s a card is the runner's, not a Pi's.

## Amendment (R-20261222-0644-reviewer, 2026-12-22)

From T-0274 (merged, #371; `lanes/cad/findings/T-0274.md`, Impacts: qa):

- [ ] B-001 gains a row for the camera's own flat cable: plugged in along the drawn route with both 45° folds pressed once,
  the camera is found and streams for 10 minutes; the row records which way the contacts face at each socket. It settles
  the 4 mm bend radius, the folds and the contacts' direction, all `[assumed]` in ADR-0013 Amendment 3.

## Amendment (R-20261222-1559-reviewer, 2026-12-22)

From T-0287 (merged, #389; `lanes/mech/findings/T-0287.md`, Impacts: qa):

- [ ] B-002 step 42 rides the seam twice: 1.0 mm short of the lever's trip, as now, and **0.55 mm past it**, the most ICD-01 section 4 lets a
  loaded lid press it (its margin inside the lever's overtravel is 0.003 mm on `[assumed]` terms, and nothing else tests it). The words
  "never as far as its trip" go, and the pass line for the second ride says what a held trip should beep.
- [ ] `human/bench/B-005-shelf-joint.md` (added to this task's outputs) says that a `shelf_lower` printed before the hook slot was cut
  (T-0251) is still usable, with pass lines 0.257, 0.086 and 0.429 mm (TH-J1a to c) for such a print.

From T-0290 (merged, #391; `lanes/mech/findings/T-0290.md`, ADR-0016 Amendment 3 C8):

- [ ] The lift nut is a plain one. TH-H7's reason (`lanes/qa/thresholds.md`) and B-002's nut row stop naming an anti-backlash nut; the 0.23 mm
  limit stays. B-002 gains a caliper check of the nut in hand (flange's diameter and thickness, the barrel on both sides) against C8's
  limits, before the nut arm is printed, and says what a nut outside them means.

## Amendment (R-20261222-1912-reviewer, 2026-12-22)

From T-0296 (merged, #395; `lanes/docs/findings/T-0296.md`, Impacts: qa). This one line of B-006 is in scope here:

- [ ] `human/bench/B-006-*.md` step 4.5 (or a record-only row beside it) also reads the joint the way the first build carries it: two
  rail pieces joined by one frame's snap on a table edge, lifted by both pieces and set down again. Record whether the joint
  opened. The guide's steps 11.6 and 12.2 rest on it, `[assumed]` meanwhile.

From T-0297 (merged, #397; `lanes/mech/findings/T-0297.md`, Impacts: qa):

- [ ] B-002 step 41 also reads the D2F lever's hinge with the calipers, record only: drawn 1.25 mm over the case's lever face and
  1.16 mm in from its end `[assumed]`; under 0.64 mm up the tray seat breaks (ADR-0016 Amendment 4).

## Amendment (R-20261223-0843-reviewer, 2026-12-23)

From T-0346 (merged, #434; `lanes/app/findings/T-0346.md`, Impacts: qa):

- [ ] B-002 gains a row: with the printed tray empty, touch its floor, grip, lift, and read the vacuum after the lift, 20 times; note whether the
      grip lifts or shifts the tray. No vacuum after the lift is what the service assumes `[assumed]`; a seal that lasts costs one more trip a load.

From T-0352 (merged, #439; `lanes/app/findings/T-0352.md`, Impacts: qa):

- [ ] A bench step presses Stop now in the app while the head carries a card: the motors and the pump stop at once and the card falls. It is
      shown on the twin only; it waits for the motion client (T-0353), so the page marks it for a later visit if that is not done.

From T-0342 (merged, #442; `lanes/app/findings/T-0342.md`, Impacts: qa; by R-20261223-0937-reviewer):

- [ ] The row above for the bare floor of the feed tray is done on the retrieved tray too. A vacuum that holds, or a floor that lifts, there means an emptied tray is
      asked about each time and its cards are never checked out.

From T-0357 (merged, #445; ADR-0016 C8 "The arm"; by R-20261223-1141-reviewer):

- [ ] The nut arm is one print with the root block (P-028, T-0365), so the caliper check of the lift nut above comes before P-028 is printed: a nut that does
      not fit costs a reprint of the whole block.

From T-0373 (#457; `lanes/mech/findings/T-0373.md`, Impacts: qa; by R-20261223-1511-reviewer):

- [ ] B-002 step 45 also reads the height of the cart plate's edge over the surface its rail stands on, and its row gives the band: the X home switch wants the plate
      within ±0.3 mm of where it is drawn (`XH_PLATE_Z_TOL` in `lanes/mech/section_check.py`).

From T-0374 (#462; `lanes/mech/findings/T-0374.md`, Impacts: qa; by R-20261223-1711-reviewer):

- [ ] B-002's caliper readings gain the height of the lift motor's raised ring (limit 2.2 mm), the coupler's length (25.0) and its set screws' distance from the ends (3.5),
      all `[assumed]` in ADR-0016 C8 or read from a seller's page. The page says whether the shaft is cut before the rig, and its S-026 row says the machine uses one such motor.

From T-0358 (#472; `lanes/mech/findings/T-0358.md`, "Does B-002 need to read it?"):

- [ ] B-002 step 39 (c) and TH-H8: the limit is **5.8 kg (57 N)**, not 6.1, because `HOME` and `TOUCH` meeting a stop at speed add 2 to 4 N; the formula for a new current uses the
      same figure. A second line at 5.2 kg: over it, the lift's travel speed `_CC.f_z` comes down from 3000 to 1800 (`fw`). TH-H8's text names the lift plate as the first limit once the
      root block has its washers (T-0365).
- [ ] After (c), two quick readings: the coupler's length with calipers (within 0.1 mm of before), and the lift motor's shaft turned by hand with the power off (no grinding).
      Step 39 (c) loads both as a crash does.

## Amendment (R-20261224-0856-reviewer, 2026-12-24)

From T-0396 (merged, #506; `lanes/vision/findings/T-0396.md`):

- [ ] B-001 gains a step: ten pictures through `pi_camera.Picamera2Camera` on the stand, not `rpicam-still`. It records each picture's time (against TH-R4), that red and blue are the right way
      round, and the gain and colour temperature the camera reports. A dark or half-lit picture means `LIGHTS_S` (0.3 s) or `LENS_S` (0.5 s), both `[assumed]`, is too short.

## Amendment (R-20261224-1021-reviewer, 2026-12-24)

From T-0399 (merged, #507; `lanes/docs/findings/T-0399.md`):

- [ ] B-002 step 1 also records the shape of the pump's underside, whether the valve's wires have a plus, and how long the wires of both are. Stage 1 also tries F-006 in the control
      board's four outer holes and F-012 in the vacuum sensor's.

From T-0400 (merged, #512; `lanes/elec/findings/T-0400.md`):

- [ ] B-002 stage 1 also looks at what the control board prints at `POWER` and at the fan sockets, and tries the meter check of ICD-02 section 8 on the real board, adapter unplugged.

From T-0406 (merged, #511; `lanes/cad/findings/T-0406.md`, Impacts: qa; by R-20261224-1219-reviewer):

- [ ] B-002's lift rig also runs the mast loop: the 7 × 7 mm chain T-0423 registers, tied to P-035 and to the reach motor mount's tongue, with its cables and tube in it. Record whether it stands, what
      it rubs on and whether the ties hold, and read the chain's outside, pitch and free length (188 to 195 mm between the end links) with calipers. The page names both prints.

From T-0412 (merged, #523; `lanes/cad/findings/T-0412.md`, "Not certain"; by R-20261224-1615-reviewer):

- [ ] B-002 stage 1 also reads with calipers how thick the control board is (1.0 mm or more needed, or its own screws press on the base's floor), and the Pi supply's USB-C plug (12.4 × 6.5 mm drawn)
      and cord (4 mm drawn), which size the slot in `bin_tower_base` and the bung `bin_cord_bung`.

From T-0395 (merged, #529; `lanes/app/findings/T-0395.md`, Impacts: qa; by R-20261224-1811-reviewer):

- [ ] B-002 no longer calls `adafruit_mprls` "the driver the machine will use": the machine has its own (`software/service/pi_inputs.py`, the method of the page's `vac.py`). Its driver check (B) goes, or reads with the
      machine's file instead, and each of the three tray switches is worked by hand through that file, the bounce recorded (3 looks, 30 ms `[assumed]`).
- [ ] A `TH-` row for "a card is held": 10 kPa under the air as measured with the pump off (`params.vacuum_ok_below_kpa`, `[assumed]`), tied to B-002's readings with the cup open, blocked and holding a card.

## Amendment (R-20261224-1915-reviewer, 2026-12-24)

From T-0411 (merged, #532): B-002's supports note no longer has Tyler turn `pick_head_mount` over, so that half of the fourth criterion is done. What is left of it: B-003's three overhang readings.

## Amendment (R-20261225-0116-reviewer, 2026-12-25)

From T-0428 (merged, #550; `lanes/docs/findings/T-0428.md`, Impacts: qa):

- [ ] B-002 step 31 sets a tray switch by turning the tray's M2 × 8 grub screw against the 0.15 mm feeler (guide steps 15.10 and 15.11; ADR-0016 Amendment 4 D3), not by moving the switch "in its slotted holes".
      It also records whether the switch stays back in its seat without glue while the tray goes in and out, and whether the filament pulls a pair through (guide steps 15.4 and 15.5).

## Amendment (R-20261225-0436-reviewer, 2026-12-25)

- [ ] From T-0196 (merged, #558; `lanes/sim/findings/T-0196.md`): the machine has a scratch pocket on each level. `thresholds.md` section 3's deck-pull row and TH-T5 still treat that as a what-if beside the old layout:
      restate them on the machine as it is, from `simulation/twin/TIMES.md`.
