---
id: T-0466
title: Give the firmware's model the places where the lift's switch has nothing over it
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0464]
needs: none
outputs: [simulation/klipper/test_macros.py, lanes/fw/findings/T-0466.md]
claimed_by: R-20261226-0848-worker-T-0466
---

## Goal

The 2,000 random power cuts show the fault T-0460 found, and its absence once the bridge is there. Today `test_macros.py` `ceiling()` puts a ceiling over every x, so the model cannot see it.

## Context

- ADR-0020 Amendment 1 and its table of places; `lanes/mech/home_raise.py` (needs build123d, so the model takes the figures from ICD-01 section 5, not from the script)
- `simulation/klipper/test_macros.py` `ceiling()`, `home_axis()`, `test_home_is_safe_from_any_position_after_a_power_cut()`; ICD-03 sections 1 and 4. The model's X is the motion frame: X_bin + 37

## Acceptance criteria

- [ ] `home_axis("z")` knows the open places by level and x and ends in a named crash or refusal there; the figures are read from ICD-01 section 5, or a test fails when they differ from it.
- [ ] With the places as drawn before T-0465, the random power cuts fail at the first pocket column; as decided, every power cut at a pocket column passes. Both are tests.
- [ ] The cuts include stops in mid-travel. In the tower crossing on the bottom level `HOME` ends in Klipper's `No trigger on stepper_z after full movement`, motors off, and after the cart is put in the well by hand the next `HOME` passes.
- [ ] How far Klipper drives before it gives up on a home switch (T-0464 took 1.5 times the axis's range from memory) is read from its source in CI or measured in `sim-klipper`, and ADR-0020 Amendment 1 item 3 is corrected if it differs.
- [ ] The twin's `HOME` is looked at: if a scenario can start in the crossing it fails the same way; if none can, the finding says so.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

Created by R-20261226-0223-worker-T-0464 (2026-12-26) from T-0464 (ADR-0020 Amendment 1).
