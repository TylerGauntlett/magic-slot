---
id: T-0003
title: Add CI that validates the task board
lane: qa
phase: F0
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [.github/workflows/board.yml]
claimed_by: R-20261201-2112-worker
---

## Goal

A GitHub Action that runs `python3 meta/board.py validate` on every PR so malformed tasks cannot merge.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/qa/LANE.md`, `lanes/qa/INBOX.md`

## Acceptance criteria

- [ ] Workflow runs on pull_request and push to main
- [ ] A deliberately broken task file fails the check (show the run, then revert)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
