---
id: T-0016
title: Choose camera and lighting geometry; design the recognition bench
lane: vision
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0006-camera.md, human/bench/B-001-recognition-bench.md]
claimed_by: R-20261201-2035-worker
---

## Goal

Pick a Pi camera that focuses on a full card at the distance the carriage allows, define lighting, and write bench test B-001 (hand-fed cards, no mechanics).

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/vision/LANE.md`, `lanes/vision/INBOX.md`

## Acceptance criteria

- [ ] Minimum focus distance and field of view verified from the datasheet, with the geometry worked
- [ ] B-001 lists parts and the accuracy measurements to record
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
