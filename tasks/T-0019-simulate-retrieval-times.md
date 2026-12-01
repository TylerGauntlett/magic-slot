---
id: T-0019
title: Simulate retrieval times
lane: app
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [software/planner_sim/, lanes/app/findings/T-0019.md]
claimed_by: R-20261201-2040-worker
---

## Goal

A small simulator of pockets and moves that reports single-card and decklist retrieval times across pocket depths (50, 100), wall sizes and placement policies, at several seconds-per-move values.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/app/LANE.md`, `lanes/app/INBOX.md`

## Acceptance criteria

- [ ] Simulator has tests
- [ ] Table of results Tyler can use to answer the 'reasonably fast' question
- [ ] Recommendation on pocket depth fed to mech and cad
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
