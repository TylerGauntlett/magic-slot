---
id: T-0017
title: Prototype recognition offline
lane: vision
phase: F1
status: review
priority: 2
depends_on: []
needs: none
outputs: [software/recognition/, lanes/vision/findings/T-0017.md]
claimed_by: R-20261201-2123-worker
---

## Goal

Build the hash + OCR pipeline against Scryfall bulk data and measure accuracy on degraded reference images, before any hardware exists.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/vision/LANE.md`, `lanes/vision/INBOX.md`

## Acceptance criteria

- [x] Runs from a documented command
- [ ] Reports name accuracy and exact-printing accuracy on a stated test set — **partly**: reported on a stated set of drawn stand-in cards, not on Scryfall images (agent sessions cannot reach Scryfall); see the finding
- [x] Notes Pi 4 performance concerns
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
