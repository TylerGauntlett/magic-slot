---
id: T-0539
title: Draw the gantry plate of the kit that is bought, with its two middle-row holes, and have B-002 step 45 measure what its page leaves out
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0533]
needs: none
outputs: [cad/parts/retriever_envelope.py, cad/bought/v_wheel.py, cad/assembly.py, human/bench/B-002-pick-rig.md, lanes/cad/findings/T-0539.md]
claimed_by: R-20261229-2327-worker-T-0539
---

## Goal

S-024 is VXB's gantry kit since T-0533. The model and its labels still name OpenBuilds' 1195-Set, and the seller's pictures show two more holes in the plate's middle row, about 10 mm either side of the centre,
that `lift_plate()` does not draw. After this task the drawing shows the plate that is bought, and it is known whether anything we print or screw to it lands on those holes.

## Context

- `lanes/bom/findings/T-0533.md`, "Evidence" (what VXB's page gives: plate 3 × 65.5 × 65.5 mm, spacers, screws; no wheel size, no wheel material, no hole places) and "Impacts"
- `lift_plate()` in `cad/parts/retriever_envelope.py`; the labels in `cad/assembly.py` (`grep -n 1195-Set`); `KIT` in `cad/bought/v_wheel.py`; `KP_*` in `lanes/mech/section_check.py`
- ADR-0016 C7 (the root block's screws into the lift plate, the cart bridge's stem and M5 screw); B-002 step 45, whose readings (a) to (e) name the plate and the wheels

## Acceptance criteria

- [ ] `lift_plate()` draws the two holes, places and size `[assumed: read off the seller's pictures]`; the lift carriage and the track cart both show them.
- [ ] The finding says for the root block, the cart bridge and every screw into either plate whether a hole now lies under it, with the clearance; if one does, the part moves or the finding proposes how.
- [ ] No label, `KIT` or evidence string names a kit that is not bought; sizes VXB does not publish carry `[assumed]`.
- [ ] B-002 step 45 also calipers a wheel's thickness (10.2 mm drawn), notes the wheel's material and the two extra holes, and quotes the side as VXB's page gives it.
- [ ] `cad`, `demo` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Another kit or another seller (bom). Drilling a plate: nothing is drilled.

Created by R-20261229-1941-reviewer (2026-12-29) from review of T-0533 (#753).
