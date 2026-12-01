---
id: T-0056
title: Run SolidCraft headless and report
lane: cad
phase: F1
status: blocked
priority: 3
depends_on: [T-0012]
needs: human:Q-004
outputs: [lanes/cad/findings/T-0056.md]
claimed_by:
---

## Goal

T-0012 could not run SolidCraft: its engine downloads from a GitHub repository agent sessions cannot reach. Once Tyler answers Q-004, run it and report on assembly joints, interference checking, motion study and URDF export, or record that it is dropped.

## Context

- `docs/decisions/ADR-0004-cad-toolchain.md`, `lanes/cad/findings/T-0012.md`
- `human/INBOX.md` Q-004
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] Each of joints, interference, motion study and URDF export run headless with the result shown, or the candidate recorded as dropped on Tyler's answer
- [ ] States whether its design document is diff-friendly text and rebuilds identically
- [ ] Recommendation for the `sim` lane's CAD-to-MuJoCo route
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Replacing build123d for print files (ADR-0004 is accepted)

## Blocked

Created blocked by the synthesizer (R-20261201-2041-synth). This closes the one acceptance criterion of T-0012 that was only partly met. Waiting on Q-004 in `human/INBOX.md`.
