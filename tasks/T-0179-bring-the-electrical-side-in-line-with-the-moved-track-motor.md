---
id: T-0179
title: Bring the electrical interface and the cable lengths in line with the track motor's new place and part
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0178]
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, docs/decisions/ADR-0005-controller-and-power.md, lanes/elec/scripts/cable_runs.py, lanes/elec/scripts/lift_current.py, lanes/elec/findings/T-0179.md]
claimed_by: R-20261210-1450-worker-T-0179
---

## Goal

T-0071 and T-0166 were written side by side. ICD-02 and ADR-0005 Amendment 1 still name the track motor as 17HS19-2004S1 (2.0 A) at the old position; ADR-0027 Amendment 1 makes it a 17HS15-1504S1 (1.5 A rated, 39 mm) with its axis at +85.85 from the mast, y 203, and puts the cable loop's moving end on an arm 44 mm toward the cap. Bring the electrical side in line. It waits on T-0178 only because both edit ICD-02.

## Context

- `lanes/mech/findings/T-0166.md`, ADR-0027 Amendment 1, ICD-01 section 6; `lanes/elec/findings/T-0071.md`
- Review of T-0071 (`sync/runs/R-20261206-0334-synth.md`): with the new positions the lift lead becomes 1,200, wall-end switch 1,000, reach 1,600, Y home 1,550, Z home 1,600, cup switch 1,800 mm (reviewer's re-run; redo it)
- The wall-end switch at dx 70 lies inside the motor's span (64.7 to 107 mm): mech places it (T-0180); use its place if merged, else say what you assumed
- ICD-02 names the tray inputs 'Tray 28 / 29 / 30'; by column they are 10, 11, 12 (ICD-01 section 3). ICD-02 section 5 says the Pi lies at Z −55, section 7 at Z −40
- ADR-0016 Amendment 2 as corrected by T-0164: a stalled lift puts 80 N on the follower, not 67 (`lift_current.py` line 5, T-0052's text)

## Acceptance criteria

- [ ] `cable_runs.py` uses the positions of ADR-0027 Amendment 1 and ICD-02 section 4 is regenerated from it
- [ ] Track motor part and current in ICD-02 and ADR-0005 Amendment 1: 17HS15-1504S1, run current chosen against its 1.5 A rating, with the heat of a motor 3 mm under a printed floor considered (hold current) and stated for fw
- [ ] Tray ids by column; one Pi height; the 80 N stall figure in `lift_current.py`
- [ ] What bom must add (three extension leads at the new lengths) as exact figures
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The pin file (T-0099)
- Placing the Pi (T-0089)

Created by R-20261206-0334-synth (2026-12-06).

## Amendment (R-20261206-0448-synth, 2026-12-06)

**T-0089 merged: the base layout gives new places.** ICD-02 section 7 and `lanes/elec/scripts/cable_runs.py` `BOARD` must follow, or say why not: Pi at (60, 98), rotation 0 (USB toward base 2, power plug toward the front), on a shelf, body z -45 to -28; board centre (356, 45.1, -50) on 7 mm standoffs (ICD-02's own (360, 41, -54) fails the layout: it enters the wire lane and stands 3 mm over the floor); the X home pair in a channel in the tower base's floor, not through the loop lanes; the jack body centred (-98, 30, -45) with its panel hole at x -120 (same place as ICD-02's (-114, 30, -45), another reference point). **T-0165 merged:** the beam tube loop is R 12.5, not 15: `cable_runs.py:40` `BEAM_R` and ICD-02 line 94's 249 mm follow (about 8 mm less); the tray switch wires leave the lintel pocket at z 58 to 64 and enter the hollow from z 70. See `lanes/mech/findings/T-0089.md`, `lanes/mech/findings/T-0165.md`.

## Amendment (R-20261206-1016-synth, 2026-12-06)

From the review of T-0159 (merged partly met) and T-0097, all in ICD-02 and the elec scripts:
- `ICD-02` line 141: the 300 mm sentence ("X 30 to 50, Y 80 to 115, fails outright at 1.45") is stale; `pi_reach.py` now gives X 30 to 52.5, Y 70 to 118, with 132 points working at every factor.
- `ICD-02` line 170: the section 7 Pi row (X 55, Y 95, Z −40, rotation 2) contradicts section 5 (60, 98, rotation 0, Z −28).
- `ICD-02` line 133 and `pi_reach.py:48`: "X 31 or more" was rounded to 30, the wrong way for a limit.
- `ICD-02` line 169: `[verified: maker's SIZE drawing, T-0159]` needs its URL and date; line 110's `[verified, ADR-0005]` should cite the page; eight Tag cells are untagged (T-0097's audit, `docs/evidence-audit.md` section 7).
- `lanes/elec/findings/T-0159.md`: "244 openings" is 122 counted on both faces, and four 0.5 × 1.8 slots exceed 1.1 mm: correct by a dated note. `lanes/elec/RECORD.md` line 258 "not assumed": the ratings are the V3.0.1 manual's applied to a V3.0 board, say so.
- Re-run `lift_current.py` with the follower share 80/139 (about 19 N on the follower at the lowest lifting current; the backstop tongue carries it).

## Amendment (R-20261209-0410-synth, 2026-12-09)

- **From T-0099 (merged), proposed to this task:** ICD-02 section 2 lists each motor socket's dir, enable and driver UART pins, not only step (XM PB12/PB14, YM PB2/PB11, ZAM PC5/PB1, UART PC11, TX PC10, addresses XM 0, YM 2, ZAM 1, EM 3: check each against `simulation/klipper/config/mcu-skr-mini-e3-v3.cfg`, which CI holds to Klipper's own board file); **the lift's run current is one number** (section 2 says "per T-0052", section 8 says 0.31 A, T-0159 proposes 0.337 A; Klipper sets 0.306 A for 0.31); the Verification line "To add at F2: a check that every pin…" becomes `check_pins.py`; the Klipper commit cited for PA0 and PC4 (`f7e0207`) is not the pinned tag (`c9559fa`).
- `sim-klipper` and `fw-board` now re-run on any ICD-02 edit.

## Amendment (R-20261209-2207-synth, 2026-12-09)

- **From T-0169's review (#252):** ICD-02 section 8 still gives the track motor 1.0 A and names 17HS19-2004S1; the pin file now sets 0.8 A with no hold current on the 17HS15-1504S1. One number in both places → `lanes/fw/findings/T-0169.md`.
- **From T-0146:** TH-E2 (d) will be the first measurement of section 3a's allowances; name it there.
