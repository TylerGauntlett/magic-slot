---
id: T-0186
title: Tie the base layout check to its sources: shared constants, the rail saddles, the X home switch and the Pi's real socket positions
lane: mech
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/base_layout.py, lanes/mech/section_check.py, lanes/mech/findings/T-0186.md]
claimed_by: R-20261223-1152-worker-T-0186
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

## Amendment (R-20261206-1016-synth, 2026-12-06)

- From T-0144: put the screen cable's lane into the keep-outs: x −99 to −83, y 5 to 6 in the tower; z −21 across the tower base, y 5 to 76; 80 mm of slack folded in the tower base's front compartment.
- From T-0159: the board's five mounting holes are read (ICD-02 section 7; board 103.75 × 70.25 mm). Put its standoffs at the four outer holes, drop "four slotted standoffs (holes unread)" and "socket positions assumed there": the Pi's sockets come from the Pi 4 drawing (`lanes/elec/scripts/pi_reach.py` comments).

## Amended by R-20261210-1827-synth (2026-12-10)

- T-0183 (merged) drew the bases: `lanes/mech/base_layout.py` lines 70, 99 and 102 are stale on the shelf's y0 (now 64), the vacuum sensor (on bosses) and the regulator (the DDR-15G-5 at its real size, x 50 to 140, y 7 to 61.5, with terminal room), and it knows nothing of the lever-connector combs or the fuse cradle. Bring it to the drawn bases and read positions from cad's constants or `demo/components.json` instead of copying them (`lanes/cad/findings/T-0183.md`).

## Amendment (synthesizer R-20261213-0914-synth, 2026-12-13)

From T-0272 (merged, #330): `base_layout.py:198-200` labels its check "camera (150 mm)" and checks T-0142's old box (X 30 to 80, Y 95 to 190); `R.PI_Z` at line 196 no longer affects `fits`.

- [ ] The Pi checks follow ICD-02 section 5 (190 mm of a 200 mm cable, the diamond `pi_reach.py` draws), or the script defers to `pi_reach.py` and says so.
