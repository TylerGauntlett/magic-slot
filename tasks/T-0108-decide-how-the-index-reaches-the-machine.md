---
id: T-0108
title: Decide how a new recognition index reaches the machine, and define the station background
lane: vision
phase: F1
status: todo
priority: 2
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-06-vision.md, lanes/vision/findings/T-0108.md]
claimed_by:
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
