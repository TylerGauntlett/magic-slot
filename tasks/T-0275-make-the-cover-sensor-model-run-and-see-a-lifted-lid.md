---
id: T-0275
title: Make the cover sensor's model run again and show a lid lifted 10 mm opens its reed across the pull-in range
lane: elec
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [lanes/elec/scripts/cover_sensor.py, docs/interfaces/ICD-02-electrical.md, lanes/elec/findings/T-0275.md, .github/workflows/]
claimed_by: R-20261213-0720-worker-T-0275
---

## Goal

`python3 lanes/elec/scripts/cover_sensor.py` exits on `main` with "constants copied from bin_shell.py have moved: ['CONTACT_YZ']", and no workflow runs it. T-0234's review reproduced its figures from a snippet: the reed closes between 3.44 and 10.17 mm and opens between 6.91 and 15.39 mm across the pull-in range, so a lid lifted 10 mm opens the reed only if pull-in is about 49 A-turn or more. As placed, the sensor may not see the lift ICD-02 and TH-V2 (a) ask for. cad draws the seats next (T-0270 waits on this task), so the magnet's place must be right first.

## Context

- `lanes/elec/scripts/cover_sensor.py`, `lanes/elec/findings/T-0178.md:53` (where "10 mm" comes from; ICD-02:210 says only "within 0.5 s of any cover lifting")
- `lanes/qa/findings/T-0234.md` (Impacts on elec), `lanes/qa/thresholds.md` TH-V2, B-002 steps 43 and 44
- `cad/parts/bin_shell.py` (`CONTACT_YZ` and the cover geometry), `lanes/bom/findings/T-0232.md` (S-042, the reed bought, with its datasheet range), T-0270

## Acceptance criteria

- [ ] `cover_sensor.py` reads the moved constant from `bin_shell.py` (no copy) and runs; a workflow that already triggers on `lanes/elec/` or `cad/parts/bin_shell.py` runs it, with both `paths` lists updated (`lanes/sys/check_trigger_paths.py` passes).
- [ ] The script prints, for S-042's pull-in and drop-out range as its datasheet gives it `[verified: <url>, <date>]`, the lift at which the reed opens and the gap at which it closes, and asserts: open at or before the lift ICD-02 states, closed with the cover seated at the worst stack-up.
- [ ] If the assertion fails as placed: the magnet is re-placed, re-sized or the stated lift is changed, chosen by cheapest to reverse and recorded as a judgment call; ICD-02 section 6 states the lift as a number with its tag, and T-0270's Context is told the seat and pocket positions in the finding.
- [ ] `check_pins.py` and the `elec` checks pass; merge `main` first if T-0240, T-0243 or T-0272 has edited ICD-02.
- [ ] Every number that matters carries an evidence tag (the reed's switching distance is contact physics: the model is not bench evidence, B-002 step 43 is); finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing the seats (T-0270); the groove's size for the wire (T-0272)
