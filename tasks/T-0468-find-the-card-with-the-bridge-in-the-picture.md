---
id: T-0468
title: Check that the card is still found with the bridge across position 7 in the picture
lane: vision
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0464]
needs: none
outputs: [software/recognition/, lanes/vision/findings/T-0468.md]
claimed_by: R-20261226-1015-worker-T-0468
---

## Goal

The bridge under position 7 does not cost a recognised card. It is a straight bar across the picture, parallel to the card's short edge and 8.4 mm past it, and 17 % of the light is gone at that end.

## Context

- ADR-0020 Amendment 1, item 1; `lanes/mech/home_raise.py` `bridge_figures()`; `lanes/mech/findings/T-0464.md`
- `simulation/camera/camera.py` (the synthetic picture; its background is one flat grey); ICD-06 section 1; ADR-0013 Amendment 1. A lasting change to `simulation/camera` is lane `sim`'s: propose it

## Acceptance criteria

- [ ] Pictures with the bridge drawn in (seen from 52.9 to about 58 mm from the axis at the card's height, lighter and darker than the walls, the light lost at that end) go through the same card finding and recognition as pictures without it, on the same cards and seeds.
- [ ] The result is a number with and without, at `expected` and `harsh`. If the bridge costs accuracy, one remedy is chosen (its colour, a crop, a narrower strip) and what it needs from `cad` is written down.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

Created by R-20261226-0223-worker-T-0464 (2026-12-26) from T-0464 (ADR-0020 Amendment 1).
