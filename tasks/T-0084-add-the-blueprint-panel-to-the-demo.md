---
id: T-0084
title: Add the blueprint panel: each lane's outcome, shared numbers and how settled they are
lane: sim
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [demo/build.py, demo/template.html, demo/blueprint.json, lanes/sim/findings/T-0084.md]
claimed_by: R-20261204-1558-worker-sim
---

## Goal

Make the demo read as a blueprint for every lane. Add a panel (replacing "Lanes & reports") with, per lane: what it delivers in one line, the shared numbers it owns and the ones it consumes, with evidence tags, and links to its report and open tasks. Colour every part and number by fidelity: concept (assumed), designed (in `cad/`, checks pass), proven (bench-measured). Clicking a part shows which lane owns it and its source file. Until T-0080 lands, part fidelity comes from a small table in `demo/blueprint.json`.

## Context

- `docs/decisions/ADR-0017-demo-is-the-blueprint.md` (why, and the order of work)
- `demo/template.html` (the lanes drawer), `lanes/*/RECORD.md`, `docs/interfaces/`, `simulation/twin/params.py`, `human/GATES.md`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] All eleven lanes appear with a deliverable, owned numbers and consumed numbers; nothing is typed twice (values are read from params, ICDs and reports at build time)
- [ ] A legend explains concept / designed / proven, and the page states what share of parts is at each level
- [ ] `build.py --check` fails if a lane has no entry or a shared number has no owner
- [ ] `python3 demo/build.py --check` and the `demo` CI job pass; README pictures regenerated if the picture changed
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- A physics engine or a Blender render (ADR-0017, decisions 4 and 5).
- Anything another lane owns: propose it in the finding.

Created by R-20261204-1250-human-assist from ADR-0017 (Tyler's direction, 2026-12-04).
