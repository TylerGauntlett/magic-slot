---
id: T-0524
title: Make room in the walk-through's page before the next piece makes it too large
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/assembly.py, demo/build.py, demo/tests/, lanes/demo/findings/T-0524.md]
claimed_by: R-20261229-2327-worker-T-0524
---

## Goal

`demo/build.py --check` fails when the walk-through's page passes 3,000,000 bytes (ADR-0026 decision 6). T-0501 measured 2,982,035: 18 KB are left, less than one bought part's allowance of 60 KB. The next piece
cad adds turns `demo`, a required check, red on a pull request that did nothing wrong. After this task there is room for several more pieces.

## Context

- `lanes/demo/findings/T-0501.md`, the size table and "Proposed next tasks"; T-0444 and T-0453 made room before
- `cad/assembly.py`: `COARSE_TOL`, `LINEAR_TOL_MM`, `ANGULAR_TOL`; `demo/build.py`: `PAGE_MAX_BYTES`, `MODEL_MAX_BYTES`, `MESH_TOL_MM` and how a mesh is written into the page
- T-0309 (wire channels) and T-0413 (the pump's seat) will add geometry once their bench results are in

## Acceptance criteria

- [ ] The finding lists what the page's bytes are spent on: the largest meshes, the text, the libraries, measured on a real build.
- [ ] The page is at most 2,800,000 bytes, by packing the meshes tighter or coarsening the largest ones. No piece or feature that meets another part disappears, and `--check`'s mesh tolerance is not loosened.
- [ ] The build says how many bytes are left, so the next pull request sees it coming.
- [ ] The before/after pictures on the pull request show no visible change, or the finding says what changed.
- [ ] `cad`, `demo` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Raising the 3 MB limit (ADR-0026 decision 6). The playground's own page (3.23 of 3.5 MB), beyond what it gains from the same meshes.

Created by R-20261229-1003-reviewer (2026-12-29) from review of T-0501 (#739).
