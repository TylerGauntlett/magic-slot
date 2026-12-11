---
id: T-0219
title: Close ICD-04's review defects and write its OpenAPI file, checked in CI
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-04-service-api.md, software/app/openapi.yaml, software/app/wireframes.html, .github/workflows/service.yml, lanes/app/findings/T-0219.md]
claimed_by: R-20261211-0023-worker-T-0219
---

## Goal

T-0150 brought ICD-04 up to the screens. Review of #238 found the contract disagreeing with itself in ten places, and no test reads it. Fix them and state the contract once as an OpenAPI file that CI checks against the document, so the app shell and the service are built against one thing and the owner can mark ICD-04 ready for the G2 freeze.

## Context

- `sync/runs/R-20261209-1540-synth.md` (review of #238: the ten defects)
- `lanes/app/findings/T-0150.md`, `docs/interfaces/README.md` (the freeze plan), `lanes/sys/findings/T-0154.md` (ICD-04 rows)
- `docs/interfaces/ICD-02-electrical.md` section 6 (what opens the cover loop), `docs/interfaces/ICD-06-vision.md` (intake results)

## Acceptance criteria

- [ ] `409 cover_open` is in the error table; `detail.cause` (line 179) refers to a field the job object has; `level` / `row` have one type in the attention item and `/pockets`; the tray rule cites `STATE_MACHINE.md` section 4; the intake result `rejected` agrees with ICD-06's `none` or the difference is stated
- [ ] `covers.closed` and the "put the cover back" prompt say what else opens the loop (a column joint, the end cap, a broken wire: ICD-02 section 6)
- [ ] Every endpoint has method, path, request, response body and its own errors, including `POST /stop`, write-off, `/pockets/{id}/suspect` and `PUT /settings`; `busy` is stated at the job level and squared with `pickplace.py`'s per-cycle refusal
- [ ] The wireframe no longer says `image_url` or `POST /review/{card_id}` (lines 476, 479); the page's tap-target claim covers list rows (34 to 35 px today) or they are made taller; "three times" (ICD line 146) and the 1 s hold carry tags
- [ ] `software/app/openapi.yaml` states every endpoint, and a CI test fails when an endpoint, field or error code is in one of the document and the file and not the other
- [ ] ICD-04 stays at Draft; the finding says which of T-0154's ICD-04 rows are still open and whether the document is ready to freeze
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Building the app shell (proposed, next)
- Columns and capacity in the API (T-0170)
- Anything another lane owns: propose it in the finding.

Created by R-20261209-1540-synth from the review of T-0150 (#238).
