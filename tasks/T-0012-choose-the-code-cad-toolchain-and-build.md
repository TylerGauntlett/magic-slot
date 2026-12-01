---
id: T-0012
title: Choose the code-CAD toolchain and build pipeline
lane: cad
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0004-cad-toolchain.md, cad/README.md]
claimed_by: R-20261201-2022-worker
---

## Goal

Pick a scriptable CAD tool agents can author and CI can build (candidates: build123d, CadQuery, OpenSCAD, SolidCraft via its CLI or MCP server), with a CI job that exports print files and fails any part larger than a 250 mm cube.

## Context

- `docs/decisions/ADR-0007-simulation-stack.md`
- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] A trivial sample part builds in CI and the size check demonstrably fails on an oversize part
- [ ] Each candidate actually run headless in the session; SolidCraft specifically tested for assembly joints, interference checking, motion study and URDF export, with its maturity noted
- [ ] Design source is text in git and rebuilds deterministically
- [ ] Tool choice justified by agent-authoring reliability and export quality
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
