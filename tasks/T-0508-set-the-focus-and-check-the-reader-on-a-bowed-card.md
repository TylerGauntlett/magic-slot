---
id: T-0508
title: Set the photo station's focus for a card the pick head has bowed, and check the reader on one
lane: vision
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/vision/, software/recognition/, docs/interfaces/ICD-06-vision.md, human/bench/B-001-recognition-bench.md, lanes/vision/findings/T-0508.md]
claimed_by: R-20261229-1941-worker-T-0508
---

## Goal

The camera photographs a card while the head holds it, and the head bends it: the bellows draws its middle up and the peel posts hold its sides down. T-0482 chose the posts and gave the figures: the middle up to
4.0 mm further from the lens than a flat card, the lowest edge up to 0.3 mm nearer `[derived from assumed: lanes/mech/peel_posts.py]`. ADR-0006 asks for ±2.5 mm; focused on a flat card's 112.8 mm the middle is
1.5 mm outside. Nothing has looked at a card bent by the head. Decide where the focus goes, and find out whether the reader minds the bend.

## Context

- `docs/decisions/ADR-0006-camera.md` Amendment 1; `lanes/mech/findings/T-0482.md`; `python3 lanes/mech/peel_posts.py` ("Over the photo station")
- ICD-06 section 1, rows "Lens to card face" and "Focus" (about 8.9 dioptres, found once at calibration, no autofocus per picture). ICD-06 is **Frozen**: a value or a sentence goes in with one change-log line; a new name or field
  needs an ADR (`docs/interfaces/README.md`)
- `lanes/vision/station_geometry.py` (what the camera sees); the simulated camera in `simulation/`; `vision real` for real card pictures

## Acceptance criteria

- [ ] The finding says at which distance (and dioptres) the focus is set, how the machine's own calibration gets there with a card that is bowed when it looks (which part of the card it focuses on), and how sharp the name line, the
      collector line and the middle then are over the whole range from flat to 4.3 mm of bow, together with level 1's offsets. Each input tagged.
- [ ] The reader is tried in CI on pictures of cards bowed by 0, 2 and 4.3 mm across the short side (drawn from the same geometry: scale, foreshortening, blur), against the flat ones. The finding gives the change in names and printings
      read; if it is worse than the marks allow, it says what gives (focus, outline step, posts) and proposes it.
- [ ] ICD-06 section 1 and ADR-0006 say one thing about the focus. If the service or the capture code must change, that is made here when it is a number, else proposed to `app`.
- [ ] B-001 reads flat cards on a stand: either it gains one short step with a card bowed over two sticks, or the finding says why B-002's or B-007's readings are enough. `release checks` stays green.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing the posts (`mech`, after B-002 step 38). Glare on real foil: B-001.

Created by R-20261229-0004-reviewer (2026-12-29) from T-0482 (#718): the proposal kept in `lanes/vision/INBOX.md` until the posts were chosen; the lane had no ready task.
