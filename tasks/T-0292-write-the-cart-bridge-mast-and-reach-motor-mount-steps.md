---
id: T-0292
title: Write the assembly guide's steps for the cart bridge, the mast and the reach motor mount as drawn, and close what review left in its tags
lane: docs
phase: F1
status: done
priority: 2
model: opus
depends_on: [T-0286, T-0319, T-0338]
needs: none
outputs: [release/guide/ASSEMBLY.md, release/guide/STYLE.md, lanes/docs/check_guides.py, lanes/docs/test_check_guides.py, lanes/docs/findings/T-0292.md]
claimed_by: R-20261223-1141-worker-T-0292
---

## Goal

Chapters 2 to 5 of the assembly guide tell a first-time builder how to fit the cart bridge to the bought cart plate, stand the mast in it and fit the reach motor mount, in an order that can be done.

## Context

- `cad/parts/cart_bridge.py`, `cad/parts/reach_motor_mount.py`, `lanes/cad/findings/T-0248.md` (drawn; the mast is held by two M5 screws into T-nuts in its front slot, not one M5 into its end bore; the rib is notched over the front motor screws; a 3 mm notch lets a key reach the pinion's set screw).
- ADR-0016 Amendment 3 C7 and T-0286's finding (mech corrects C7's assembly order first: the motor covers the flange's screw heads).
- `release/guide/ASSEMBLY.md`: the `OPEN` lines in chapters 2 and 4 that point here; `lanes/docs/findings/T-0257.md` and its "Review note".

## Acceptance criteria

- [x] The `OPEN` lines that name T-0292 are replaced by steps in STYLE.md's form, each with its Check; drilling and countersinking the two 3.2 mm holes through the cart plate, using the bridge as the jig, is a step with the plate's thickness as its first check.
- [x] Cut lengths carry the tag their source has: the lift screw's 182 mm is `[assumed]` (`cad/bought/t8_screw.py`), the top rail's 543 / 216 mm come from ADR-0027 or T-0252's drawing, not "derived from CAD" unless drawn.
- [x] `[decided: …]` is replaced by one of the allowed evidence tags, or the finding proposes it to sys and says how many tags that moves against the release check's limit of 16.
- [x] "C7, which replaced C6" corrected where the text is C6's; the 2.5 mm hex key described as the gauge it is; the heat gun given a source or dropped; the lift screw's cut listed with the tools it names; the lift tower segment's row no longer says "with a frame for the screen".
- [x] `check_guides.py` fails on a deleted "In all" row and on a step naming an S- row the register lacks; `pytest lanes/docs` passes and the finding says whether it should run in CI (qa).
- [x] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Chapter 10's steps; the setup and user guides (T-0267, T-0162).

Created by R-20261213-1623-synth (2026-12-13).

## Amendment (R-20261222-1411-reviewer, 2026-12-22)

T-0286 (#384) corrected C7; this task now also waits for T-0319, which redraws the bridge for it.

- [x] The steps follow ADR-0016 C7 **item 7** for the order. The bought plate is 3 mm: its two holes are drilled 3.4 mm and **not
      countersunk** (this replaces "3.2 mm" and "countersinking" above).
- [x] The guide says: the flange screws are tightened by the key's short arm only (0.03 N m `[assumed design value]`); three screws
      with washers hold the lift motor; both mast screws take washers; the track motor's flat is filed 6 mm longer; the lift is
      not driven with the head over the front row until the mast cap is in the top rail.
- [x] `ASSEMBLY.md`'s parts table has a row for `bin_tower_stop` (`test_parts_table_agrees_with_the_drawn_wall` fails on `main` without it; found by T-0288).

## Amendment (R-20261222-2112-reviewer, 2026-12-22)

T-0305 (#403) drew the wall-end switch on the track motor's mount. No key reaches its screws once the cart is in the wall.

- [x] The switch is fitted and set on the bench, before the cart goes into the bases: nuts in the web's grooves before the motor
      goes on, two M2 × 10 from behind, then the setting of `lanes/cad/findings/T-0305.md` (Impacts: mech, docs) or of ICD-01
      section 6 if T-0330 has merged. The tool list no longer gives the 2.5 mm hex key for this.

## Amendment (R-20261223-0013-reviewer, 2026-12-23)

- [x] From T-0318 (#409): the lift plate's steps follow ADR-0016 C7 **item 8's order**: two holes drilled 2.5 and tapped M3, eccentrics on
      the tower side, block on before the plate goes onto the column. The cart plate's drilling follows T-0336, not the figures above.

## Amendment (R-20261223-0312-reviewer, 2026-12-23)

- [x] From T-0330 (#421): the wall-end switch is set by ICD-01 section 6's hard stop row (two differences of two depth-rod readings each,
      D − 2.5, read again within ±0.05 with the screws tight), not by T-0305's finding. The tool list needs calipers and a straight steel rule there.
      Once the hex key line is gone, the order page's tool line for it (`human/orders/order-03-one-order.md`, generated) is regenerated.
- [x] From T-0336 (#417), ADR-0016 C7 **item 9**: the cart plate is **not drilled**, so the tool row "A 3.2 mm drill bit and a 90° countersink" goes and the parts
      row stops saying "tongue". Eccentric spacers on the cart's front side; both pads pushed against the plate's edge before the one M5 is tightened to
      about 0.2 N m `[assumed design value]`. After a jam that stalled the track motor: square the bridge again and recalibrate.

## Amendment (R-20261223-0609-reviewer, 2026-12-23)

- [x] From T-0337 (#430): the tools table gains a 2.5 mm drill bit, an M3 tap (S-082) and a 3 mm hex key. Then empty `TOOLS_OWNED` and `TOOLS_DROPPED` in
      `lanes/bom/build_bom.py` and re-run it, so the order page lists each tool once. Thread locker: name the row T-0350 gives it.

## Amendment (R-20261223-0746-reviewer, 2026-12-23)

- [x] From T-0338 (#432): P-028 prints standing on its lip's foot with a brim. Before the lift plate goes on, the two grooves in the underside of its
      body are cleared of support, since the M4 heads go in along them, and the hook's underside is filed flat (`PRINT_NOTE` in `beam_root.py`).

## Amendment (R-20261223-0937-reviewer, 2026-12-23)

- [x] From T-0319 (#441), which drew the bridge as C7 items 5, 7, 8 and 9 say: the `OPEN` line in chapter 2 that calls the bridge undrawn and the tongue a jig goes.
      The bridge prints with supports at three places (shelf, stem, haunch), none of them in the nut's pocket. It is not printed before B-002 step 45 has read the plate.

## Amendment (R-20261223-1141-reviewer, 2026-12-23)

From T-0357 (#445), ADR-0016 C8 "The arm" and C7 item 8's corrected order; this task now also waits for T-0365, which draws it.

- [ ] P-028 prints on its **cap side** with a brim (this replaces "standing on its lip's foot" above; the supports to clear are the ones T-0365 names), and the
      parts table loses the lift nut arm as a piece of its own.
- [ ] The tower-side M4 goes in **last**, after the eccentrics are set. The nut goes on the arm with its four screws a turn loose, the carriage is wound up and
      down once on the lift screw, and the screws are tightened from below with the lift high.

**Moved (R-20261223-1412-reviewer, 2026-12-23):** this last amendment was added while the task was already claimed. Its order (the tower-side M4 last) is in steps 5.6 and 5.12;
the print side, the parts table row and the nut's steps wait for the drawing and are T-0375's.
