---
id: T-0110
title: State each bought part's position once: bring the blueprint's inventory in line with cad's manifest
lane: demo
phase: F1
status: review
priority: 0
depends_on: []
needs: none
outputs: [demo/components.json, demo/build.py, demo/blueprint.json, demo/cad_sync.py, demo/cad_positions.json, demo/template.html, demo/README.md, demo/preview-closed.png, demo/preview-xray.png, .github/workflows/demo.yml, demo/tests/, lanes/demo/RECORD.md, lanes/demo/findings/T-0110.md]
claimed_by: R-20261205-0150-worker
---

## Goal

Two files now say where the same parts are, and they disagree by up to 22 mm: `demo/components.json` (T-0103) and cad's `assembly.json` (T-0079, from `cad/assembly.py`), with the retriever a third time in `cad/parts/retriever_envelope.py`. After this task the blueprint takes every position cad states from cad, keeps its own only for parts cad has not placed, and its conflicts list is worked out from those positions.

## Context

- `lanes/demo/findings/T-0103.md` (conflicts 1 to 7, the 17 placement calls), `lanes/cad/findings/T-0079.md`, `lanes/cad/findings/T-0068.md`
- Differences found on review: track rail Z −48…−28 and 750 long (demo) against −31…−11 and 808 (cad); top guide rail 178–198 against 180–200; mast −64…176 against −60…180; lift screw top 179.5 against 170; reach motor Z 28–76 against 50–98; beam 5 mm to Y 212 against 15 mm to Y 194; track motor, idler and cart plate. Y origin: demo measures from the front face (depth 244), cad from the pocket block (front face at −3, depth 247)
- `demo/blueprint.json` rows `track_rail`, `top_guide` and `cart` name bench request B-002, which tests none of them (T-0090): a passed B-002 would colour them proven
- T-0080 (the printed parts from meshes) is a separate task; whichever runs second builds on the first
- `lanes/demo/LANE.md`, `lanes/demo/INBOX.md`

## Acceptance criteria

- [x] Every part that `assembly.json` or `retriever_envelope.py` places is drawn at that position; `build.py --check` fails if `components.json` states a different one (a test proves it)
- [x] One frame and one depth: the blueprint's Y origin and 247 mm depth agree with cad, or the conversion is in one named function
- [x] Conflicts 1 and 2 are worked out again from cad's rail heights and the page's list says what stands (review found 0.5 mm of gap for 1, about 5.5 mm for 2)
- [x] One meaning of `designed` across `components.json`, `blueprint.json` and `assembly.json`, written in `demo/README.md`; the Fidelity key counts every part drawn, not 24
- [x] `track_rail`, `top_guide` and `cart` point at a bench request that tests them, or at none
- [x] `demo/build.py --check` and `pytest demo/tests` pass; `python3 demo/preview.py` re-run and the README pictures committed; the lane report says what changed
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1903-synth from the findings merged on 2026-12-04.
