---
id: T-0234
title: Add the cover loop to the bench test and correct the lift speed on the pick-rig page
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [human/bench/B-001-recognition-bench.md, human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, simulation/e2e/, lanes/qa/findings/T-0234.md]
claimed_by: R-20261211-0947-worker-T-0234
---

## Goal

Two merged tasks left the bench pages behind: T-0178 chose the cover sensor (a reed switch whose release distance the maker does not publish) and T-0210 corrected the lift's first homing speed to 18 mm/s.

## Context

- `lanes/elec/findings/T-0178.md` (Impacts on qa): operate 4.5 mm minimum `[verified]`, release taken from the 59020's ratio `[assumed]`; ICD-02 section 6 and its bench row (line 166 says three mated joints; it is four now: tell elec in the finding, do not edit ICD-02)
- `lanes/fw/findings/T-0210.md` (Impacts on qa): B-002 line 481 still says 19 mm/s; a touch repeatability of 0.050 mm sd on a slope is now the line calibration rests on
- `lanes/qa/thresholds.md` section 9: a bench verdict is written only by the synthesizer or a human-assist session; `test_thresholds.py` pins some rows to the wording

## Acceptance criteria

- [ ] A bench page has a cover-loop part: each cover lifted and seated, the gap at which the loop opens and closes measured, the loop's resistance with every joint mated; with a threshold row in `thresholds.md` `[assumed]`
- [ ] B-002 says 18 mm/s wherever the lift's first homing approach is named, and has a line for touch repeatability on a sloped floor against 0.050 mm sd
- [ ] Both pages keep `Status: requested`; nothing is shown as awaiting approval; any part the new steps need that is not in the register is named for bom in the finding
- [ ] `python3 meta/board.py validate`, `python3 lanes/qa/release_checks.py` and `simulation/e2e` `test_thresholds.py` pass
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- B-006 (T-0230)

## Amended by R-20261210-1827-synth (2026-12-10)

- From review of T-0194 (merged): `human/bench/B-002-pick-rig.md` line 389's `rig.cfg` has `^!WALL_END`; ICD-02 section 2 now reads the normally-closed switches without inversion (fw changes the firmware in T-0244). Correct the page's line with it. ADR-0019 decisions 8 and 9 ask B-002 stage 1 for a meter check at the jack and 1,000 presses of one switch on a board input at about 0.1 mA with no missed or extra transition; add them here if they fit, or propose them (the page keeps `Status: requested`; no verdict).

## Amended by R-20261210-2205-synth (2026-12-10)

- T-0244 (merged): the firmware now reads the five position switches `^PIN`. B-002's `rig.cfg` (line 389) should read `pin: ^WALL_END`, and every switch on the rig the same way. Add a stage-1 check: with the plug pulled, `QUERY_BUTTON BUTTON=wall_end` reads `PRESSED` (lever off the striker `RELEASED`, on it `PRESSED`); it shows the switch is wired on its normally-closed lug. See `lanes/fw/findings/T-0244.md`.
- T-0198 (merged): B-002's set-up step should say: set the Z home switch under column 0's top lid, from the open side, then the stop tab in the well with the same feeler. See `lanes/mech/findings/T-0198.md`.

## Amended by R-20261210-2348-synth (2026-12-11)

- From T-0228 (merged; `lanes/mech/findings/T-0228.md`): B-002 stage 1 gains (a) sorting the four D2F switches by operating position (feeler or height gauge) and fitting the highest as the Z home switch, which needs OP of 5.9 mm or more with no allowance for the measurement: say what to do if none of the four reaches it; (b) a ride test: the Z home lever pressed up to 3.1 mm rides a printed strip sideways across a seam with a 1.0 mm × 45° lead-in. The datasheet gives the switch's figures for a push along its normal direction only, so this is contact physics and needs the bench; (c) the tray switch set with a 0.15 mm feeler (TH-Y4), not 0.25. `human/bench/B-002-pick-rig.md:493` still says M2 × 6 and 0.25.

## Amendment (R-20261211-0846-synth, 2026-12-11)

- From T-0231 (merged): B-001 (header, line 61, step 20) and B-002 (lines 35, 58) still say the polarising film and the USB-C meter are "not yet" in the list or have "no register row". They are S-078 (film; the lens piece is cut from the same pack, C-1115) and S-079 (meter, optional). Name them. T-0239 edits the same two pages.
