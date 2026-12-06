---
id: T-0186
title: Tie the base layout check to its sources: shared constants, the rail saddles, the X home switch and the Pi's real socket positions
lane: mech
phase: F1
status: todo
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/base_layout.py, lanes/mech/section_check.py, lanes/mech/findings/T-0186.md]
claimed_by:
---

## Goal

`base_layout.py` (T-0089) shows the bases fit, but it copies the loop and track-motor constants from `section_check.py`, models no rail saddles (so it did not see the X home channel run through an end stop), leaves out the X home switch and the tray wires, and places the Pi's sockets from memory. Close those gaps so the check fails when its sources move.

## Context

- `lanes/mech/findings/T-0089.md`; `lanes/mech/base_layout.py:53-64, 97, 143, 216, 222`; `cad/parts/bin_shell.py:375` (the end stop)
- The Pi 4 mechanical drawing: search for it and read the GPIO header, USB-C and CSI positions (the reviewer recalls the header centred about 32.5 mm from the SD end; the script has 58)
- The wire lane is y 0 to 6 but ICD-02's notches are at y 20 to 60: the jog between them inside the 12 mm joint reserve is unchecked; the budget row (limit 517 cm2) cannot fail
- T-0183 (cad) draws these features after T-0167; this task is the check they will be held to

## Acceptance criteria

- [ ] Loop and track-motor constants are imported from one place or asserted equal, so a change in `section_check.py` fails `base_layout.py`
- [ ] Rail saddles, the X home switch and the wire lane's jog are boxes or rows; the X home channel's clash with the end stop shows as a FAIL until a route past it is chosen, and the chosen route is stated for cad
- [ ] The Pi's socket positions carry a `[verified]` tag from the drawing; both scripts pass
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Drawing anything in `cad/` (T-0183)
- ICD-02 (T-0179)

Created by R-20261206-0448-synth (2026-12-06).
