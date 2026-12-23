---
id: T-0365
title: Draw the lift nut's arm on the root block and print the block cap side down
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0357, T-0374]
needs: none
outputs: [cad/parts/beam_root.py, cad/parts/retriever_envelope.py, cad/assembly.py, cad/, demo/, lanes/mech/section_check.py, lanes/cad/findings/T-0365.md]
claimed_by: R-20261223-2021-worker-T-0365
---

## Goal

The part that carries the lift nut is drawn as ADR-0016 C8 "The arm" settles it: arm, neck and root are one print with the root block, printed on the
cap side. The envelope's box that nothing holds goes. **Nobody prints P-028 before this is done.**

## Context

- ADR-0016 Amendment 3 C8 "The arm" and C7 item 8; `lanes/mech/findings/T-0357.md` (Evidence, Impacts: cad, demo, qa, bom)
- `lanes/mech/section_check.py` block "T-0357", names `NA_*` and `NA_BLOCK`; `cad/parts/beam_root.py`; `"lift nut arm"` in `cad/parts/retriever_envelope.py` and
  `cad/assembly.py`; `cad/bought/t8_nut.py` (T-0322)
- `test_the_root_block_only_touches_the_lift_plate` and `BY_DESIGN` in `cad/tests/test_reach.py` name the arm as a piece of its own

## Acceptance criteria

- [ ] `beam_root.py` has the arm, neck, root and gusset with the M4's groove, the axle head's pocket and the 4 mm key way cut through the root, the nut's hole and
      its four counterbored holes at 45 degrees, every figure from C8. The part stays under 250 mm and is one solid.
- [ ] It is printed cap side down: `PRINT_NOTE`, `SUPPORTED` and the `beam_root` row of `lanes/qa/supports.md` say so, with the supports measured again on the
      drawn part (T-0357's 342 mm² and 5.2 cm³ come from a trial solid that is not in the repo).
- [ ] The separate `lift_nut_arm` piece is gone from the envelopes, `assembly.py`, `demo/` and the guide's parts table; the nut sits in a real hole in the blueprint.
- [ ] `section_check.py` reads the drawing's figures, or a test compares them; the reach tests still hold the block 2 mm from the cart's pieces and from the bins' backs.
- [ ] `cad`, `cad-positions`, `collide`, `demo`, `bom` and `release checks` are green, with nothing newly accepted in the sweep.
- [ ] Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guide's steps (T-0375); the nut's caliper check (T-0239).

Created by R-20261223-1141-reviewer (2026-12-23) from review of T-0357 (#445).

## Amendment (R-20261223-1412-reviewer, 2026-12-23)

- [ ] From T-0292 (#453): the lift coupler stands on the motor's 2 mm raised ring, which takes 2 of the 2.50 mm under the arm. T-0374 settles the coupler's or the
      arm's height; draw the figures it leaves in ADR-0016 C8, and place the coupler in the envelopes and the blueprint at the height it settles.

## Amendment (R-20261223-1711-reviewer, 2026-12-23)

From T-0374 (#462; ADR-0016 C8 as amended; `lanes/mech/findings/T-0374.md`, Impacts: cad), in place of the figures above where they differ:

- [ ] The arm is b − 28 to b − 18 from x −66.65 to −43.5, the neck b − 30 to b − 18 from there on, the nut's counterbores 3.5 mm deep (`ARM_Z`, `NA_STEP_X`, `NA_NECK_Z`,
      `NUT_CB`). The second, old value goes from the two "T-0290 … as retriever_envelope.py has it" rows of `section_check.py`.
- [ ] The coupler stands at z −13.7 to 11.3, the lift motor's shaft is drawn cut to 15.5 mm from its face, the lift screw is 175 mm, z −0.5 to 174.5. `SCREW_Z0` no longer
      comes from the 182 of `section_check.py`'s `lift[..]["screw"]`; that figure is corrected or explained too. Shaft and screw no longer share a place in the blueprint.
- [ ] `cad/bought/coupler_5x8.py` says set screws, two an end, not clamp screws.

## Amendment (R-20261223-1910-reviewer, 2026-12-23)

From T-0358 (#472; ADR-0016 C8 as amended; `lanes/mech/findings/T-0358.md`, Impacts: cad):

- [ ] The root block's two M3s get an M3 washer (F-022, 7 mm) each, in counterbores **7.5 mm across and 6.0 deep** (`PLATE_BOLT_CB` is 6.2 × 5.5 today). The nut screws'
      counterbores (`NA_CB_D` in `section_check.py` reads the same name) stay 6.2. Without the washers a head caught while rising at 50 mm/s reaches the seats' limit.
- [ ] The washers are in the blueprint and the guide's parts table counts them; T-0358's row for the seats then reads the drawn counterbore, not its own 7.5.
