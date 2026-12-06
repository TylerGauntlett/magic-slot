---
id: T-0056
title: Run SolidCraft headless and report
lane: cad
phase: F1
status: claimed
priority: 2
depends_on: [T-0012]
needs: none
outputs: [lanes/cad/findings/T-0056.md, .github/workflows/solidcraft.yml]
claimed_by: R-20261206-0407-worker
---

## Goal

T-0012 could not run SolidCraft: its engine downloads from a GitHub repository agent sessions cannot reach. GitHub Actions runners can reach it (T-0040 ran Klipper the same way), so run SolidCraft in a workflow job and report on assembly joints, interference checking, motion study and URDF export. If it cannot run headless even there, record it as dropped (a judgment call) and say what the `sim` lane uses instead.

## Context

- `docs/decisions/ADR-0004-cad-toolchain.md`, `lanes/cad/findings/T-0012.md`
- `meta/PROTOCOL.md` "self-unblock ladder", rung 2; `simulation/klipper/` and `.github/workflows/sim-klipper.yml` as the worked example
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] Each of joints, interference, motion study and URDF export run headless with the result shown, from a GitHub Actions run linked in the finding, or SolidCraft recorded as dropped with the reason
- [ ] States whether its design document is diff-friendly text and rebuilds identically
- [ ] Recommendation for the `sim` lane's CAD-to-MuJoCo route
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Replacing build123d for print files (ADR-0004 is accepted)

## History

Created blocked on Q-004 by R-20261201-2041-synth. Unblocked by R-20261204-0545-synth under ADR-0014: Q-004 is closed by
the judgment call "run it in CI" (`human/REVIEW.md`).
