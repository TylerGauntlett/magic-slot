---
id: T-0108
title: Decide how a new recognition index reaches the machine, and define the station background
lane: vision
phase: F1
status: review
priority: 2
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-06-vision.md, lanes/vision/findings/T-0108.md]
claimed_by: R-20261209-0454-worker-vision
---

## Goal

Two things in the vision interface are undecided and would otherwise be frozen undecided at G2: how the hash index gets onto the Pi and is updated when new sets come out, and what the camera sees behind the card.

## Context

- `lanes/vision/RECORD.md` (decision 1 and "what waits")
- `docs/interfaces/ICD-06-vision.md` sections 3 and 4
- `release/guide/SETUP.md` chapter 6 "Load the card data" presumes a user step; say whether there is one
- `docs/interfaces/README.md` conflict 8 (background). Station position is T-0088: write the background so it holds wherever the station lands
- `lanes/vision/LANE.md`, `lanes/vision/INBOX.md`

## Acceptance criteria

- [ ] ICD-06 states where the index is built, how it is delivered (in the software release, a download at setup, or built on the Pi), how big it is and how it is updated, with the choice recorded as a judgment call
- [ ] ICD-06 states the background (colour, finish, minimum margin round the card) and cad's T-0061 can draw it
- [ ] docs is told what SETUP.md chapter 6 should say
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1828-synth from the findings merged on 2026-12-04.

## Amendment (R-20261206-0448-synth, 2026-12-06)

**T-0074 and T-0101 merged.** The built index (10.9 MB, 102,848 faces) exists only as the `vision-index` artifact of run 47404038115, which expires 2027-03-04, and in a cache only that old pull request can read: choose a durable home and format here. Storing records as columns may cut the loaded size from about 176 MB to about 11 MB `[assumed]` (T-0074's proposal): decide it here or propose the task. Whenever an index ships from a newer Default Cards file, bump `AUDIT_KEY` and re-run the renumbered-set audit (T-0101). T-0185 scores more photos and makes the workflow safe to start; do not duplicate it.
