---
id: T-0127
title: Draw bought parts as they really are: choose the method, do the first family, list the rest
lane: demo
phase: F1
status: claimed
priority: 0
model: fable
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0026-lifelike-parts-in-the-blueprint.md, demo/, cad/parts/, lanes/demo/RECORD.md, lanes/demo/findings/T-0127.md]
claimed_by: R-20261205-0220-worker
---

## Goal

Tyler overrode C-110: "All components should be as visually similar and functional to real life as possible. This is a integration env that shows the real dimensions of the pieces and the functionality." Today 57 bought parts are plain boxes and cylinders. Decide how a bought part gets its real outline at its real size, prove it on one family, and split the rest into tasks.

## Context

- `human/REVIEW.md` section 0 (Tyler's words, O-4) and call C-110
- `docs/decisions/ADR-0017-demo-is-the-blueprint.md` (no Blender, no physics engine: read as standing), `docs/decisions/ADR-0021-authority-order-and-freeze.md` decisions 3 and 4 (cad's manifest states a position once)
- `lanes/demo/findings/T-0080.md` (the page draws any mesh the manifest lists), `lanes/demo/findings/T-0103.md`, `demo/components.json`
- `lanes/bom/findings/T-0077.md` (looked-up sizes); `meta/PROTOCOL.md` ladder rung 2 (a maker's CAD file can be fetched by a GitHub Actions job)
- `lanes/demo/LANE.md`, `lanes/demo/INBOX.md`

## Acceptance criteria

- [ ] ADR-0026 chooses the method (parametric models in `cad/` from datasheet dimensions, against makers' STEP files fetched and converted in CI, or a mix by part family), where the models live and who owns them, their licence position, and the page-size budget; the alternative and cost to switch are a judgment call
- [ ] What "functional" means on the page is stated per kind of part: what turns, slides, lights or switches during the replay, driven by the twin and nothing else
- [ ] One family is done end to end at real size with real outline (suggested: the 2020 V-slot rails and the NEMA 17 motors, whose dimensions are verified), placed by cad's manifest, visible on the page, the `demo` checks and the collision sweep green, README pictures regenerated
- [ ] Every remaining bought part and run is listed by family with the source of its dimensions and a proposed child task; nothing still drawn as a plain box is unlisted
- [ ] The demo report's decision on how bought parts are drawn is rewritten (it is no longer C-110)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- A Blender render or a physics engine.
- T-0110 (one position per part), T-0112 (the retriever's printed parts).
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0156-synth from Tyler's override O-4 of 2026-12-05 (overrides C-110).
