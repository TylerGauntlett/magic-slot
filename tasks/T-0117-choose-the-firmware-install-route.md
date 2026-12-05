---
id: T-0117
title: Choose a firmware install route that needs no compiling, with pinned versions
lane: fw
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [lanes/fw/RECORD.md, lanes/fw/findings/T-0117.md]
claimed_by: R-20261205-1648-worker
---

## Goal

The guides promise the builder never compiles firmware (fw report, docs report), and setup chapter 3 stays empty until a route exists. Choose it: how Klipper and Moonraker get onto the Pi and how the control board gets its firmware, with every version pinned.

## Context

- `lanes/fw/RECORD.md`, `lanes/fw/findings/T-0034.md`, `lanes/docs/findings/T-0038.md`
- `simulation/klipper/` (Klipper v0.14.0 runs in CI, T-0040); a GitHub Actions job can build a board image and attach it as an artifact (PROTOCOL ladder, rung 2)
- Web lookups: search first and fetch only URLs the search returned or that are in the repo; do not fetch a composed URL
- `lanes/fw/LANE.md`, `lanes/fw/INBOX.md`

## Acceptance criteria

- [ ] One route chosen, with the alternative and cost to switch: what the builder downloads, from where, and the exact steps in outline (not guide prose)
- [ ] Versions of Klipper, Moonraker and the Pi image pinned, each `[verified: <url>, <date>]`
- [ ] If the route is a prebuilt board firmware, a CI job builds it reproducibly from the pinned source, or the finding proposes that task with its inputs
- [ ] The fw report's status note items are folded in and the report stays at Proposed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1903-synth from the findings merged on 2026-12-04.
