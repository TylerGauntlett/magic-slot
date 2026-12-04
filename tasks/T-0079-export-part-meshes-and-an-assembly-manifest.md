---
id: T-0079
title: Export part meshes and an assembly manifest for the blueprint
lane: cad
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [cad/build.py, cad/assembly.py, .github/workflows/cad.yml, lanes/cad/findings/T-0079.md]
claimed_by: R-20261204-1827-worker-cad
---

## Goal

Give the demo real geometry. `cad/build.py` also writes each part as a web mesh (glTF/GLB, or STL if glTF export is not available in build123d 0.13.0) and one `assembly.json` that places every instance of every part in the 3 × 2 wall: part, position, rotation, which module it belongs to, whether it moves and with which axis, and its fidelity (`designed`, or `placeholder` with a bounding box for parts not drawn yet). Positions are stated once, here.

## Context

- `docs/decisions/ADR-0017-demo-is-the-blueprint.md` (why, and the order of work)
- `cad/README.md`, `cad/parts/` (bin shell, tray, lid, base exist), `docs/decisions/ADR-0016-bin-module-mechanics.md`, `simulation/twin/params.py`
- `demo/README.md`, `demo/template.html` (what is drawn by hand today)
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] CI builds the meshes and `assembly.json` and publishes them where the `demo` job can read them; total mesh size stated and under 10 MB
- [ ] Every printed and bought part in ADR-0016 is in the manifest, drawn or as a marked placeholder; moving parts name their axis
- [ ] A test fails if two static instances in the manifest interfere, or if the manifest's pocket positions disagree with `twin.default_pockets()`
- [ ] `python3 demo/build.py --check` and the `demo` CI job pass; README pictures regenerated if the picture changed
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- A physics engine or a Blender render (ADR-0017, decisions 4 and 5).
- Anything another lane owns: propose it in the finding.

Created by R-20261204-1250-human-assist from ADR-0017 (Tyler's direction, 2026-12-04).
