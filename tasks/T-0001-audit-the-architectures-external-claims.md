---
id: T-0001
title: Audit the architecture's external claims
lane: sys
phase: F0
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/evidence-audit.md]
claimed_by: R-20261201-2014-worker
---

## Goal

Check every externally sourced figure in docs/ARCHITECTURE.md and the source spec (card dimensions, A1 build volume, commercial machine speeds, component capabilities) and tag each verified or assumed.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/sys/LANE.md`, `lanes/sys/INBOX.md`

## Acceptance criteria

- [ ] Table of every claim with evidence tag and source link
- [ ] Anything that could not be verified is listed as an open item for the owning lane
- [ ] Corrections applied to ARCHITECTURE.md and noted in human/INBOX.md
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
