---
id: T-0373
title: Give the X home switch a place, a seat and something on the cart that presses it
lane: mech
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0186]
needs: none
outputs: [lanes/mech/base_layout.py, lanes/mech/section_check.py, demo/components.json, lanes/mech/findings/T-0373.md]
claimed_by: R-20261223-1412-worker-T-0373
---

## Goal

The machine cannot home X as designed: nothing on the cart reaches the X home switch's lever, a rear wheel meets its case at the
end of homing's overtravel, and no printed part holds it (`lanes/mech/findings/T-0186.md`). Settle where the switch goes, what
presses it and what holds it, so cad can draw the seat and the checks lose their KNOWN rows.

## Context

- `lanes/mech/findings/T-0186.md` (Evidence, "The routes", Impacts); `lanes/mech/base_layout.py` part 5 (the rows with `accept=OWNER`, and
  `SW_ROOM`: x −91 to −72.75, y 179 to 194.35, floor to z −6.5, the cart plate's left edge as striker) `[derived from assumed]`
- `lanes/mech/section_check.py`: `HOME_OVER` (3.0 mm `[assumed]`), `SW_OP`, `CART_PLATE_Z`, the wall-end switch and how it was seated (T-0305)
- `lanes/fw/home_overtravel.py` and `simulation/klipper/config/machine.cfg` (X homing speed and acceleration); `cad/bought/d2f.py`
- ICD-02 section 2 states the switch at (−77.5, 186, −20); `cad/parts/bin_shell.py` `XHOME_SWITCH_X` is where the wire groove ends

## Acceptance criteria

- [ ] One place, one striker and one way of holding the switch are chosen, with the alternative stated. The switch trips before any
      hard contact, and nothing on the cart touches its case, over the operating point's spread and the stop distance at the
      homing speed; the lever's overtravel is not exceeded, or what takes up the rest (a bent leaf, a cam, a slower second pass) is named.
- [ ] `base_layout.py` passes with no KNOWN row about this switch, and its `accept=` arguments for it are gone; a one-line change
      that puts the striker out of reach turns it red.
- [ ] `demo/components.json` has the switch at its new place, pressed at home by the part that really presses it; `demo` is green.
- [ ] The wire still reaches: the groove's end (`XHOME_SWITCH_X`) and ICD-02 section 2's row are corrected, or named for the task that does.
- [ ] A child task for `cad` to draw the seat (and a striker, if the cart plate needs one) is proposed with its dimensions.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing the seat in `cad/`; the screen cable's `PI_SOCKET` (T-0197)

Created by R-20261223-1316-reviewer (2026-12-23), from the review of #454.
