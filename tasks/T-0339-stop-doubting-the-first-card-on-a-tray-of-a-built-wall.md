---
id: T-0339
title: Stop doubting the first card set down on a tray, or taken off one, of a wall built off its drawing
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0323]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0339.md]
claimed_by: R-20261223-0312-worker-T-0339
---

## Goal

A correct retrieve on a calibrated wall whose bins stand a little high or low marks nothing `suspect`.

## Context

- `lanes/app/findings/T-0323.md`, "Proposed next tasks", first item: on a built wall (seed 1), calibrated, one `retrieve` marks the retrieved
  tray and the source pocket `suspect` (`height_mismatch`) with nothing wrong. A tray with no stored height is expected at the drawn floor, but
  the assumed level error (±0.8 mm) is past the 0.15 mm limit. It was so before T-0323; not re-run at review.
- ICD-03 section 6 row f (a tray's baseline is taken again by the first touch after "seated"); ICD-05 sections 3.8 and 3.11;
  `lanes/qa/thresholds.md` TH-H1, TH-Y3. `test_pickplace.py`'s `calibrated_wall` (T-0323) builds such a wall.

## Acceptance criteria

- [ ] The false doubt is reproduced by a test that fails on `main` before the change: a calibrated built wall, one `retrieve`, nothing wrong.
- [ ] After the change that test passes on several seeds and at 2, 3 and 4 columns, for the feed, retrieved and reject trays, and after a tray is
      taken out and seated again; `suspect` stays empty and `catalog.diff` is `{}`.
- [ ] A real mismatch is still caught: a card too many or too few on a tray or in the source pocket is still marked. If the first touch becomes the
      baseline, the finding says what a card left on the tray then does, and a test holds it.
- [ ] ICD-05 (and ICD-03 row f if it changes) says where a tray's floor comes from; `simulation/twin/test_icd.py` still passes.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The storage pockets' floors (T-0226, T-0265, T-0268), and TH-H1 itself (qa).

Created by R-20261223-0109-reviewer (2026-12-22) from review of T-0323 (#416).
