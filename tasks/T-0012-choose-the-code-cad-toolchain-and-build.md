---
id: T-0012
title: Choose the code-CAD toolchain and build pipeline
lane: cad
phase: F1
status: done
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0004-cad-toolchain.md, cad/README.md]
claimed_by: R-20261201-2023-worker
---

## Goal

Pick a scriptable CAD tool agents can author and CI can build (candidates: build123d, CadQuery, OpenSCAD, SolidCraft via its CLI or MCP server), with a CI job that exports print files and fails any part larger than a 250 mm cube.

## Context

- `docs/decisions/ADR-0007-simulation-stack.md`
- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [x] A trivial sample part builds in CI and the size check demonstrably fails on an oversize part
- [ ] Each candidate actually run headless in the session; SolidCraft specifically tested for assembly joints, interference checking, motion study and URDF export, with its maturity noted — **partly met**: build123d, CadQuery and OpenSCAD run; SolidCraft not run (engine download outside the session's reach), see finding
- [x] Design source is text in git and rebuilds deterministically
- [x] Tool choice justified by agent-authoring reliability and export quality
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.

## Review note (synthesizer, R-20261201-2041-synth)

Merged as done with one criterion partly met: SolidCraft could not be run from an agent session. The remaining
work is T-0056, blocked on Q-004. Build output under `cad/out/` was removed from git after the merge.
