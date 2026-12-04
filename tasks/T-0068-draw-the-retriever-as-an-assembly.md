---
id: T-0068
title: Draw the retriever as an assembly and assert its clearances
lane: cad
phase: F1
status: review
priority: 1
depends_on: []
needs: none
outputs: [cad/parts/retriever_envelope.py, lanes/cad/findings/T-0068.md]
claimed_by: R-20261204-1805-worker-cad
---

## Goal

ADR-0016's fit is arithmetic on assumed sizes. Draw the cart, mast, lift carriage, beam and head envelope as simple solids and let CI prove they clear the bins, trays, tower and cap everywhere they travel. It confirms or shrinks the 76.8 mm overhang that sets the tower and cap widths.

## Context

- `docs/decisions/ADR-0016-bin-module-mechanics.md`, `lanes/mech/section_check.py`
- `cad/parts/bin_shell.py`, `lanes/cad/findings/T-0065.md`
- `docs/decisions/ADR-0002-pick-head.md`, `human/bench/B-002-pick-rig.md` (head geometry)
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] Envelope solids take their sizes from `simulation/twin/params.py` and `section_check.py`, not retyped
- [ ] Asserted in the part file: zero overlap between the swept retriever (with and without a held card) and bins, back panels, lid and shut trays, at every pocket and in the well
- [ ] **The tray's rear tab is checked explicitly**: it stands 6 mm above the pocket walls (T-0065) while a held card travels 2.0 mm above them with 1.9 mm to spare (ADR-0016). State whether it collides and, if so, the change (remove or lower the tab, since ADR-0016 no longer pushes the tray)
- [ ] The smallest clearance found and where it is, in the finding; the tower and cap widths confirmed or a smaller value proposed to `mech`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1757-synth

- Re-derive the moving masses for the ADR-0016 retriever and hand the lift tolerance to T-0094 (`lanes/sys/findings/T-0066.md`).
- The shell is drawn (T-0067): the head and beam must stay behind y = 18.5 mm (the lintel), head half-length 20 mm `[assumed]`, track rail underside 36 mm above the base floor; the tray has no push tab.
