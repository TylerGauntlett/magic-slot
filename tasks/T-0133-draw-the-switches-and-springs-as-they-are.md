---
id: T-0133
title: Draw the micro switches and springs as they really are, and let a part only the demo places carry a model
lane: demo
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [cad/bought/, demo/build.py, demo/template.html, demo/components.json, demo/tests/, lanes/demo/RECORD.md, lanes/demo/findings/T-0133.md]
claimed_by: R-20261205-1524-worker
---

## Goal

Tyler (O-4): every component as lifelike and functional as possible, at real dimensions. ADR-0026 chose the method and T-0127 did the motors and rails. 26 bought parts have no place in cad's manifest, only in `demo/components.json`, and cannot carry a model yet. Add that path (a `model` key and the part's rotation on the page), then use it for the next family: the seven D2F switches (lever as its own body, pressed when the twin reads it closed where the frames say so) and the eight S-016 springs (length follows plunger travel and tray slide).

## Context

- `docs/decisions/ADR-0026-lifelike-parts-in-the-blueprint.md` (decisions 1, 5 to 8)
- `lanes/demo/findings/T-0127.md` (family table rows 1 and 2; proposed task N1)
- `cad/bought/nema17.py` (the pattern), `lanes/bom/findings/T-0077.md` (switch body 12.8 × 6.5 mm)
- `lanes/demo/LANE.md`, `lanes/demo/INBOX.md`

## Acceptance criteria

- [ ] A component in `demo/components.json` can name a `model`; the page draws it at the component's place and rotation; `demo/build.py --check` fails on an unknown model or one over the size budget
- [ ] The D2F-01FL switch and the S-016 spring are models in `cad/bought/`, every dimension tagged `[verified: url, date]` from the maker's or seller's page (search first, fetch what the search returns; ladder rung 2 if a page is out of reach) or `[assumed]`
- [ ] All 15 instances are drawn from the models; the family table in the demo report is updated and nothing else changes category silently
- [ ] What moves: springs change length with their axis; a switch lever is pressed only where the replay's frames carry that state, and the finding says which states are missing (sim N8)
- [ ] `demo/build.py --check`, `pytest demo/tests cad/tests` and the `demo` workflow pass; CI renders the pictures (do not commit any)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from finding T-0127 (N1), Tyler's override O-4.
