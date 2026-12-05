---
id: T-0083
title: Show blueprint changes on every pull request
lane: demo
phase: F1
status: claimed
priority: 1
depends_on: [T-0080]
needs: none
outputs: [.github/workflows/demo.yml, demo/preview.py, lanes/sim/findings/T-0083.md]
claimed_by: R-20261205-0624-worker
---

## Goal

Make contract changes visible. On a pull request, CI renders the demo pictures before and after and diffs the shared numbers (`simulation/twin/params.py`, the assembly manifest); if anything changed it posts one comment with the pictures and the table. On `main`, CI regenerates the README pictures itself, so nobody runs `demo/preview.py` by hand.

## Context

- `docs/decisions/ADR-0017-demo-is-the-blueprint.md` (why, and the order of work)
- `demo/preview.py`, `.github/workflows/demo.yml`, `CLAUDE.md` ("Keep the demo truthful")
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] A pull request that changes a shared number gets exactly one comment, updated in place; one that does not gets none
- [ ] README pictures on `main` always match the built demo; the manual step is removed from `CLAUDE.md`
- [ ] `python3 demo/build.py --check` and the `demo` CI job pass; README pictures regenerated if the picture changed
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- A physics engine or a Blender render (ADR-0017, decisions 4 and 5).
- Anything another lane owns: propose it in the finding.

Created by R-20261204-1250-human-assist from ADR-0017 (Tyler's direction, 2026-12-04).

## Amended by R-20261205-0156-synth (2026-12-05)

T-0080 is merged: `demo/dist/trace.json` carries the manifest without mesh buffers (`assembly`), so a diff of two
traces shows parts added, removed or moved. From T-0081: every frame carries the twin's `pose`, and `collide.json`
holds the smallest clearance per move class; show those in the pull request comment and highlight the tightest move
in the replay. Findings go in `lanes/demo/findings/` (the `outputs` line predates the lane).
