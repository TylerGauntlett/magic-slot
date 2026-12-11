---
id: T-0236
title: Add the photo station's polarising film, lens polariser and grey filament to the parts register
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/bom/, lanes/bom/, human/orders/order-03-one-order.md, lanes/bom/findings/T-0236.md]
claimed_by: R-20261211-1115-worker-T-0236
---

## Goal

T-0208 (merged) specified the photo station's lights: two 75 mm strips under crossed polarisers, a polariser on the lens, and matte mid-grey pocket walls. None of the three is a line in the register.

## Context

- `lanes/vision/findings/T-0208.md` (Impacts on bom), `docs/interfaces/ICD-06-vision.md` section 1, `lanes/vision/station_geometry.py`
- `lanes/bom/build_bom.py`: a new bought row needs `order: O-003` and a `SPARES` entry; regenerate the order page, never edit it by hand
- T-0231 moves two polarising filters into the bench subset: check its branch or `main` first and do not add the same part twice
- Take `S-` IDs last, just before release, and check open pull requests (next free is in `sync/DIGEST.md`)

## Acceptance criteria

- [ ] Rows for linear polarising film (enough for two 75 mm strips, with spare), a polariser that fits the camera's lens, and a matte mid-grey filament spool, each with a price and stock `[verified: <url>, <date>]` from a seller's page read in this run (search first; fetch only URLs the search returned or already in the repo)
- [ ] A line that cannot be read is listed under "Not priced yet" with the reason, not given a recalled price
- [ ] `python3 lanes/bom/build_bom.py --check` passes and the order page is regenerated; no line is marked approved, placed or awaiting approval
- [ ] The finding states the change to each total (all needed lines, the machine itself, the bench subset)
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The three motor cables and the rest of the wiring (T-0204)
- The cover sensors (T-0232)

Created by R-20261210-1539-synth (2026-12-10).

## Amendment (R-20261211-0846-synth, 2026-12-11)

- **T-0231 added the polarising film (S-078, two 3 × 3 in squares; the lens polariser is a piece cut from it).** Do not add them again: only the matte mid-grey filament spool is left for this task. If B-001's rows want a stated-linear film, the substitute is in S-078's row.
