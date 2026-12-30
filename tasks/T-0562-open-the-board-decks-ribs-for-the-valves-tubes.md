---
id: T-0562
title: Open the board deck's two ribs for the valve's tubes and give its fittings room, before the deck is printed
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0555]
needs: none
outputs: [cad/parts/bin_shell.py, lanes/mech/base_layout.py, demo/components.json, lanes/cad/findings/T-0562.md]
claimed_by: R-20261230-1324-worker-T-0562
---

## Goal

`bin_deck_board` cannot be plumbed as drawn: a rib stands about 4 mm in front of each of the valve's two fittings, at the height of the tube. After this task both tubes lie free, inside the bend their maker allows, and the deck can be printed.

## Context

- `lanes/demo/findings/T-0555.md`, "Do they fit?": ribs at x 285 to 287 and 343.5 to 345.5, tops at z -41; the ports' axis at y 111, z -42.6; a 4 mm tube takes z -44.6 to -40.6; mouths at x 291.0 and 339.0
- The tube S-011 bends to 10 mm `[verified: https://pneumaticdepot.com/u-5-32-2-5-100f-w.html, 2026-12-29]`; the last bend into IN is drawn at 7.3. With the lever connectors' comb 3 mm further left, 10 fits
- Under the fittings the deck is 0.4 mm away with a flat of the nut down, and 0.2 mm too high with a corner down (`cad/bought/kq2h03_32a.py`, `KEEP`)
- The board deck in `cad/parts/bin_shell.py` (T-0541 and T-0552 changed it last), `lanes/mech/base_layout.py` (14 mm kept each side of the valve), ICD-02 section 7 for the comb and the cable coil

## Acceptance criteria

- [ ] Both tubes pass the deck's ribs with a stated clearance, and every bend of the pump's tube is 10 mm or more; what the ribs were there for (stiffness, print) is said to hold still.
- [ ] The fittings' nuts clear the deck at any turn, or the finding says why a fixed turn is kept and the guide's step says it.
- [ ] A check in `cad` or `base_layout.py` holds the tubes' room, bends included, and turns red on the deck as it was.
- [ ] `demo/components.json` draws the tubes where they now lie; the line on the ribs is out of `lanes/demo/RECORD.md`; ICD-02 says where the comb stands if it moved.
- [ ] `cad`, `demo`, `elec cables`, `release checks`, `board` pass, and the print plan is right for the changed deck.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The pump's seat (T-0413). Which way the round or oval fittings are drawn at the head (T-0563).

Created by R-20261230-1001-reviewer (2026-12-30) from the review of T-0555 (#786).
