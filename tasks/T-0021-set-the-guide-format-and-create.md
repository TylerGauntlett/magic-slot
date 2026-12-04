---
id: T-0021
title: Set the guide format and create skeletons
lane: docs
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [release/guide/STYLE.md, release/guide/ASSEMBLY.md, release/guide/SETUP.md, release/guide/USER_MANUAL.md]
claimed_by: R-20261204-1812-worker
---

## Goal

Define the step format (one action, part IDs, tools, check) and create the three guide skeletons with section headings only.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/docs/LANE.md`, `lanes/docs/INBOX.md`

## Acceptance criteria

- [ ] Style guide includes one worked example step
- [ ] Skeletons contain no invented content
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
