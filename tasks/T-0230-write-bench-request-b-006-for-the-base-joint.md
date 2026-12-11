---
id: T-0230
title: Write bench request B-006 for the base joint and the rack across it
lane: qa
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [human/bench/B-006-base-joint.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0230.md]
claimed_by: R-20261211-0917-worker-T-0230
---

## Goal

Six findings point at a bench request for the base joint that is reserved but unwritten. Write B-006 so one session with prints and no purchase beyond what it names answers them, including the two figures T-0177 showed the calibration depends on.

## Context

- `meta/templates/bench.md`; `lanes/qa/thresholds.md` section 9 (only the synthesizer or a human-assist session writes a verdict)
- Asks: T-0187 (snap latch and 2 mm hex release, pins, leaf overhang, seam step), T-0167 (rack roots and tips), T-0155 and T-0166 (backlash, track force, tilted top-rail fit), T-0071 (joint loop under 100 Ω over 20 mate cycles), T-0170 (`REMAINDER_MM` 10 mm `[assumed]`)
- `lanes/sim/findings/T-0177.md`: at ±0.45 mm a joint `[assumed]`, calibration stops on 5 to 18 of 24 simulated four-column walls; measure the gap between bases and the tooth spacing across the joint separately
- `lanes/qa/findings/T-0161.md` (two small asks still outside B-002: T-0164's carriage lift and idler-pin hold, T-0165's TH-Y7 restatement)

## Acceptance criteria

- [x] `human/bench/B-006-base-joint.md` exists with `Status: requested`, in `release/guide/STYLE.md`'s step form, and says for each step what is printed, what must be owned or bought (register row), and the pass mark with its TH row
- [x] The gap between two joined bases and the tooth spacing across the joint are two separate readings, each with the value at which calibration at four columns starts to stop (from T-0177's sweep)
- [x] Steps that need nothing bought are grouped first and named as runnable now
- [x] New TH rows are `[assumed]` and named in `thresholds.md`; `python3 meta/order_point.py` still reads OP-13 correctly with the new file
- [x] Every number that matters carries an evidence tag in one of the allowed forms
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Changing any design figure
- B-002 and B-001

## Amendment (R-20261211-0846-synth, 2026-12-11)

- **Sent back by review (#303, closed).** Start a fresh branch from `task/T-0230`; everything on it stands except what follows. (1) The page asks for two `bin_base` prints as "columns 0 and 1": the machine has one plain `bin_base`, at column 2; columns 0 and 1 are `bin_base_pi` and `bin_base_board`. Ask for `bin_base_board` + `bin_base` (columns 1 and 2, the real rail seam at x 432) and recompute volume, mass and time. (2) Step 2.5's strap bears on the latch arm, pins and tongue of base B: say where it may bear, or squeeze by hand. (3) The rack teeth face backward: the rods stand in vertical grooves and are pinched in. (4) Step 3.4's "If not" contradicts T-0187 (a leaf under a rail folds flat). (5) TH-J2j: four joints, 25 Ω, not three and 33 Ω. (6) Add the `Stages:` line of `thresholds.md` section 9; `[measured: cad/manifest.lock.json]` is not an allowed tag form. The gap and spacing split in the twin is already proposed by T-0177: do not propose it again.
