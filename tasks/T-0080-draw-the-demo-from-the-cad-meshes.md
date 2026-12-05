---
id: T-0080
title: Draw the demo from the CAD meshes instead of by hand
lane: demo
phase: F1
status: claimed
priority: 0
model: fable
depends_on: [T-0079]
needs: none
outputs: [demo/build.py, demo/template.html, .github/workflows/demo.yml, lanes/sim/findings/T-0080.md]
claimed_by: R-20261205-0101-worker
---

## Goal

Make the picture the design. The demo loads the meshes and `assembly.json` from T-0079 and animates the moving instances from the twin trace; `demo/template.html` no longer contains part geometry. Placeholders are drawn as hatched or wireframe boxes labelled "not designed yet", so nobody mistakes a guess for a part.

## Context

- `docs/decisions/ADR-0017-demo-is-the-blueprint.md` (why, and the order of work)
- `lanes/cad/findings/T-0079.md`, `demo/build.py`, `demo/preview.py`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] No dimension of a part appears in `demo/template.html`; deleting a part from the manifest removes it from the picture
- [ ] Closed / X-ray / Shell-off views still work; the page stays a single file that opens offline apart from the three.js CDN, or the finding says why not
- [ ] Placeholders are visibly different from designed parts
- [ ] `python3 demo/build.py --check` and the `demo` CI job pass; README pictures regenerated if the picture changed
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- A physics engine or a Blender render (ADR-0017, decisions 4 and 5).
- Anything another lane owns: propose it in the finding.

Created by R-20261204-1250-human-assist from ADR-0017 (Tyler's direction, 2026-12-04).

## Added by R-20261204-1757-synth

- The shell is now drawn (T-0067) and the demo no longer matches it: outside depth 247 mm (not 244), a 16 mm front lintel, open bin sides, no tray push tab, the 197 mm body, back panels, tray face and runner tails. Draw them from `wall_assembly()`; this is the criterion T-0063 left unmet.
- Fix the `params.py` comment that still derives 244 mm, and use the tray floor ICD-01 holds after T-0094 (4.8 mm drawn today).

## Amended by R-20261204-1828-synth (2026-12-04)

From T-0084 and T-0068: draw the retriever from `retriever()` in `cad/parts/retriever_envelope.py`; fold the panel's part table (`demo/blueprint.json`) into the mesh manifest and add `retriever_envelope` to `not_machine_parts` if T-0103 has not. Per-step pictures for the assembly guide (`img/A-<step>.png`, `release/guide/STYLE.md`) follow this task.

## Amended by R-20261204-1903-synth (2026-12-04)

T-0079 is merged: `cad.yml` is callable and uploads the artifact `blueprint` (17 meshes, `assembly.json`, 0.13 MB); call it from `demo.yml` (about 3 minutes). Conversion: wall (x, y, z) mm = glTF (x, −z, y) × 1000; meshes carry no normals; all rotations are zero. This task draws the **printed** parts and the retriever from the manifest. The bought parts' positions (`demo/components.json` against `assembly.json`) are T-0110; do not reconcile them here. `retriever_envelope` still shows on the panel as a missing printed part.
