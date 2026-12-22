---
id: T-0308
title: Draw the printed holder that keeps each back cover's reed in the top rail's rear slot
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0270]
needs: none
outputs: [cad/parts/, cad/assembly.py, demo/cad_positions.json, lanes/cad/findings/T-0308.md]
claimed_by: R-20261222-2111-worker-T-0308
---

## Goal

T-0270 drew all eight cover reeds, but the two behind the back covers hang in the top rail's rear slot with nothing
holding them. Draw the piece that does, so every cover sensor can be assembled.

## Context

- `lanes/cad/findings/T-0270.md` (Proposed next tasks; Impacts: elec, on the wires behind the keepers), ICD-02 section 6 ("Places")
- `cad/parts/bin_shell.py`: `cover_sensors()`, `BACK_REED_X`, `BACK_REED_DEPTH`, `KEEPER` and the keeper it draws (same slot, same idea)
- `cad/assembly.py`: `ADDON_KIT`; `cad/tests/test_units.py` and `test_cover_sensors.py` (a back reed is skipped there for want of a holder)

## Acceptance criteria

- [ ] A printed holder in the rail's rear slot at x0 + 108 presses the reed up under the slot's lips with its axis where
      `cover_sensor.py` puts it, and leaves a way out for the two leads; it goes in and comes out by hand with the back
      cover off. It is in the manifest, one a column, and in the add-on's kit.
- [ ] `test_cover_sensors.py` checks the back reeds against the holder instead of skipping them; the way past
      `keeper_back` for the two wires (1.2 mm each) is checked too, or the keeper is relieved for them.
- [ ] `cad/build.py`, the cad tests, `demo/cad_sync.py --check`, the demo check and the collision sweep pass; no bench
      piece changes shape.
- [ ] Evidence tags on every number that matters; finding written with Impacts (bom: a new printed piece), Proposed next
      tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The loop's channels in the bases (T-0309)

Created by R-20261222-0604-reviewer (2026-12-22) from T-0270's review.

## Amendment (R-20261222-0644-reviewer, 2026-12-22)

T-0171 merged: every piece of the add-on unit must also be in a step of `demo/grow.json` (the holder goes with
`reed_back2`, in `frame_on`), or `demo` / `build` and `collide` fail.
