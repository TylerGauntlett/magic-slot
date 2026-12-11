---
id: T-0248
title: Draw the cart bridge and the reach motor mount from ADR-0016 Amendment 3 C6, and check the lift against the cart at the lowest pick
lane: cad
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0246, T-0190]
needs: none
outputs: [cad/parts/retriever_envelope.py, cad/parts/mast_cap.py, cad/manifest.json, cad/tests/, demo/components.json, demo/cad_positions.json, lanes/cad/findings/T-0248.md]
claimed_by:
---

## Goal

The retriever on the blueprint is the one ADR-0016 Amendment 3 C6 decides: the cart plate ends at y 208, a web and a foot carry the mast, the reach motor sits on a drawn mount, and a CI check holds the lift's envelopes clear of the cart's at the lowest pick.

## Context

- ADR-0016 Amendment 3 C6 as T-0246 leaves it; `lanes/mech/findings/T-0203.md` (Impacts, cad); `lanes/mech/section_check.py` block "T-0203": import `S.LIFT_PLATE_TOP`, `S.BRIDGE_WEB_Y`, `S.FOOT_TOP`, `S.MOUNT_LAP`, `S.mount_holes`, `S.MOUNT_T` rather than retyping.
- Today `cad/parts/retriever_envelope.py:133,136,162,165` and `cad/parts/mast_cap.py:36` disagree with the ADR; line 105 still carries a 20-tooth pulley flange `[assumed]` (the pulley is 16 teeth, T-0201). The lift envelopes are never checked against the cart envelopes.
- `mast_cap.py BACKSTOP` 0.2 → 0.3 so the tongue keeps 0.15 mm at the ends of travel after the lip beds in.
- T-0190 draws the track motor on the same retriever: this task waits on it. A PR that moves a cad part must run `python3 demo/cad_sync.py`; the collision sweep's `ACCEPTED` list fails on a listed conflict that stops happening.
- The two new printed parts need `P-` IDs (see T-0202's amendment) and labels in the page.

## Acceptance criteria

- [ ] The cart plate, web, foot (with the mast's socket) and the reach motor mount are drawn as parts or envelopes at C6's figures, read from `section_check.py`'s constants; nothing in `retriever_envelope.py` or `mast_cap.py` disagrees with C6.
- [ ] A test under `cad/tests/` fails if a lift envelope meets a cart envelope at the lowest pick (B_MIN), and fails on the old geometry (cart plate to y 239).
- [ ] `BACKSTOP` is 0.3; the 20-tooth flange is gone.
- [ ] `cad/build.py`, `simulation/blueprint/collide.py`, `python3 demo/cad_sync.py --check` and the page tests pass; every printed part fits 250 mm; the blueprint shows the bridge and mount.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Mechanical decisions (send them back to mech as a proposal).
- The add-on column (T-0191, T-0192).

Created by R-20261210-2205-synth (2026-12-10).

## Amended by R-20261211-0624-synth (2026-12-11)

- T-0190 (merged) made this task the owner of the `lift-nut` against `tower1` line in `ACCEPTED` (`simulation/blueprint/collide.py`): clear it and delete the line here, or say in the finding who must.
- T-0190's `track_motor_mount` arm lands on the drop bracket's face at x 32.5 with no fixings drawn: draw them on the cart bridge and check the arm's sag under the motor (0.28 kg `[assumed]`).
- T-0202 (merged) holds six lift-against-cart interferences at the lowest pick as strict xfails in `cad/tests/test_reach.py` (2,340 to 9,826 mm³); C6's cut clears only the cart-plate pairs. Each xfail is deleted by the change that clears it. Review: an xfail there is also satisfied by a `KeyError` if an envelope is renamed; make it name the assertion.
- Part numbers: motor mount P-029, cart bridge P-030 (reserved by T-0202 in `lanes/cad/RECORD.md`).
- Review of #286: the pinion's hub stands 5 mm up inside the mount's 25 mm hole; check the set screw's position against the shaft flat and that a hex key reaches it, and notch the plate if it does not.
