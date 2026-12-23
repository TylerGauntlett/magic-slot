---
id: T-0379
title: Draw the X home switch's bending stem, web and nib, and the stop post, in the tower base
lane: cad
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0373]
needs: none
outputs: [cad/parts/bin_shell.py, cad/tests/test_base_fit.py, cad/, demo/, docs/interfaces/ICD-01-mechanical.md, lanes/cad/findings/T-0379.md]
claimed_by: R-20261223-1711-worker-T-0379
---

## Goal

The machine can home X. The place, the striker and every size are settled (`lanes/mech/findings/T-0373.md`), but `bin_tower_base` has
nothing that holds the switch, so the demo's switch stands in the air and a dead switch ends with the lift motor on the tower's wall.

## Context

- `lanes/mech/findings/T-0373.md`, "The design"; `lanes/mech/section_check.py` block "T-0373" (the `XH_*` names); `lanes/mech/base_layout.py` part 5 (`SEAT`, `POST`)
- `cad/parts/bin_shell.py` (`bin_tower_base`, `XHOME_SWITCH_X`, how the wall-end switch's web is drawn); `cad/bought/d2f.py`

## Acceptance criteria

- [ ] `bin_tower_base` has the two legs, head, web with its two slots, nib and stop post, their sizes read from the `XH_*` names and not copied.
- [ ] It prints without new supports, or `lanes/qa/supports.md` names them; the legs' roots have fillets that leave the wire groove open.
- [ ] A check on the drawn solid shows the switch, its screws and nuts and the wires clear of the cart at the well and with the plate on the post,
      and that a driver and a nut reach both screws; moving the nib 3 mm away from the cart turns it red.
- [ ] `demo` shows the switch on its stem, pressed by the plate; `XHOME_SWITCH_X`'s comment no longer calls the groove's end the switch's place.
- [ ] ICD-01 section 6 has a row for the X striker (the cart plate's left edge) and one for the left hard stop; `cad`, `demo` and `board` are green.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The switch's place and the stem's sizes (mech, T-0373); a size that cannot be printed goes back to mech in the finding

Created by R-20261223-1511-reviewer (2026-12-23) from review of T-0373 (#457).
