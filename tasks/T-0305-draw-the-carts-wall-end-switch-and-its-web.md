---
id: T-0305
title: Draw the cart's wall-end switch and its web on the track motor mount, against the cap's striker
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0192]
needs: none
outputs: [cad/parts/, cad/assembly.py, demo/cad_positions.json, lanes/cad/findings/T-0305.md]
claimed_by: R-20261222-1930-worker-T-0305
---

## Goal

The cap's striker is drawn, but the switch on the cart that meets it is not (T-0191's finding; named again as the one
open item of T-0167's criterion 1 in `lanes/cad/findings/T-0192.md`). Draw it so the blueprint shows how the cart
knows it has reached the wall's end.

## Context

- `lanes/cad/findings/T-0191.md`, `lanes/cad/findings/T-0192.md`; `lanes/mech/findings/T-0180.md` and `T-0255.md`
  (the wall-end leaf, re-sized for the lever as read); ICD-01 section 6
- T-0254 seats the D2F switches as the datasheet reads; use the same seat if it has merged
- `tasks/T-0270-*.md` lists this as proposed; its cover-sensor wire channels may share the web

## Acceptance criteria

- [ ] The wall-end switch and its web on the track motor mount are in the manifest; the striker closes the lever
      inside its travel at the cart's last position, and no interference with the cap or the rails
      `[measured in CAD]`; `assembly.py --check` and `pytest cad/tests` pass
- [ ] Every printed piece ≤ 250 mm; `demo/cad_sync.py --check` matches and the demo check passes
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Wiring the switch (elec); bench steps

Created by R-20261214-1535-reviewer (2026-12-14) from T-0192's review.
