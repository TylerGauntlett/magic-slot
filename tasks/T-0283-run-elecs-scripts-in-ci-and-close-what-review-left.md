---
id: T-0283
title: Run elec's cable and reach scripts in CI against ICD-02, say what the cover sensor's 14 mm rests on, and close what two reviews left
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/elec/, docs/interfaces/ICD-02-electrical.md, docs/decisions/ADR-0019-wiring-and-protection.md, docs/decisions/ADR-0013-camera-and-pi-placement.md, .github/workflows/, lanes/elec/findings/T-0283.md]
claimed_by: R-20261222-1212-worker-T-0283
---

## Goal

T-0243 (#322) and T-0275 (#320) merged with ICD-02 sections 6 and 7 matching the drawing and the sensor model running in CI. `cable_runs.py` and `pi_reach.py` are still run by nothing, which is how `cover_sensor.py` broke unnoticed, and review left small points in both.

## Context

- `lanes/elec/findings/T-0243.md`, `lanes/elec/findings/T-0275.md`, `lanes/elec/scripts/` (`cable_runs.py`, `pi_reach.py`, `cover_sensor.py`), `.github/workflows/cad.yml` (the step T-0275 added), `lanes/sys/check_trigger_paths.py`
- From T-0275's review:
  1. The "weakest reed" floor of 16.6 A (12.1 A at span 5) comes from the unknown actuator's assumed 0.25 T lower bound (`cover_sensor.py:117, 184`). Reading the class as closing at 10 to 15 A directly, with the same 0.321 release ratio, the reviewer got a lid opening at 12.4 to 14.4 mm (15 A) and 14.4 to 16.6 mm (10 A), a back cover up to 17.2 mm `[reviewer's own integration, not in the repo]`. ICD-02 section 6 should say the 14 mm rests on that assumption and what the other reading gives.
  2. `lift_check()` leaves out the neighbours' field (up to 0.17 A) that the seated check includes; with it the worst case is 13.91 mm, 0.09 mm under the stated 14.
  3. `STATED_LIFT` is a hand copy of ICD-02's number; nothing fails if they drift. The "no place works, best 0.77" search cannot be re-run (`--place` covers part of it).
  4. ICD-02's T-0275 change-log line says "stronger half" (34.5 of 16.6 to 112 A is more than half) and sits before the 12-10 entries; section 6 still quotes 4.9 mm activate where the new source says 4.5.
- From T-0243's review:
  5. ICD-02 section 7 says "the cart passes 2 mm over the floor"; `bin_shell.py`'s comment says the cart keeps 2 mm over z −64, which is 5 mm over the floor top at −67.
  6. ADR-0019 lines 210-211 still say the report's re-approval line "names soldering beyond the three doubtful parts"; T-0243 rewrote that line. `lanes/elec/RECORD.md:173` says the fuse holder is "in the tower base's left wall"; it lies in a cradle on the floor.
  7. ICD-02 section 7 says "This section states no positions" and gives four.
- From T-0237 (vision): ADR-0013 Amendment 1's field "146.6 × 84.1 mm" (line 185, and the ICD-06 summary at line 258) should read 150.0 × 84.3 mm; the 30.7 px/mm beside it is right. ADR-0013 is elec's.
- T-0240 and T-0272 also edit ICD-02 (other sections) and T-0272 and T-0274 touch ADR-0013: merge `main` first if either has merged.

## Acceptance criteria

- [ ] CI runs `cable_runs.py` and `pi_reach.py` on any change to `cad/parts/bin_shell.py`, `cad/parts/photo_station.py`, ICD-02 or the scripts, and fails when a cut length the script prints differs from ICD-02's; `check_trigger_paths.py` passes. Say which workflow and why.
- [ ] Points 1 to 3: ICD-02 section 6 states what the 14 mm assumes and the lift under the other reading (re-derive it in the script; do not copy the reviewer's figures); the lift check includes the neighbours; the stated lift is read from one place or a check fails on drift. If the stated lift changes, say so at the top of the finding: qa's TH-V2 (T-0277) and cad's seats (T-0270) follow it.
- [ ] Points 4 to 7 and the ADR-0013 field figure corrected; ICD-02, ADR-0019 and ADR-0013 each get a change-log line; no decision changes.
- [ ] Every number that matters carries an evidence tag (the model is not bench evidence: B-002 step 43 is); finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Re-placing the lids' magnets from measured gaps (elec, proposed; after B-002 step 43)
- The station's lights (T-0240); the camera cable's length (T-0272)

## Amendment (synthesizer R-20261213-0914-synth, 2026-12-13)

From T-0272's review (#330): `pi_reach.py` reads `photo_station.cable_route()` live and exits 2 without build123d, so its CI step belongs in the `cad` workflow after `cover_sensor.py --test` (`python3 lanes/elec/scripts/pi_reach.py --test`); it is in that workflow's `paths` already but no step runs it. The first criterion above covers it; this says where.
