---
id: T-0459
title: Run the cover sensor and the cover-hold sums for an N52 magnet, and say whether the magnets may change seller
lane: elec
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/elec/, lanes/elec/findings/T-0459.md]
claimed_by: R-20261228-1512-worker-T-0459
---

## Goal

The 6 × 3 mm disc magnets (S-041, N48, Apex Magnets) are the only line bought from their seller. A seller already in the order has the same size in N52 (`lanes/bom/findings/T-0214.md`, the table of single-line sellers and its [elec] proposal). The cover sensors and the cover and tray holds were computed for N48. Say whether an N52 magnet passes the same checks, so `bom` can drop one parcel.

## Context

- `lanes/bom/findings/T-0214.md`: the row "Apex, S-041 magnets" and call C-2020 (`grep -n 'C-2020' human/calls/CALLS.md`)
- `cover_sensor.py` in `lanes/elec/` (find it with `git ls-files | grep cover_sensor`) and the cover-hold and tray-hold sums it or `lanes/qa/thresholds.md` (TH-V1) rest on; `grep -rn 'N48'` finds every place the grade is typed
- A stronger magnet changes three things: the distance at which a reed switch closes and opens (a lid lifted 15 mm must still be seen, T-0283), the force to lift a lid (TH-V1: at most 15 N) and the pull on a tray's seat
- N52's remanence is a range on makers' sheets: take both ends, with the source

## Acceptance criteria

- [ ] The sensor check and the hold sums are run for N48 and for N52 (both ends of its range), from the scripts, with the results side by side in the finding.
- [ ] The finding says "N52 passes every row", or names each row it fails and by how much. No limit is loosened to make it pass.
- [ ] If it passes, the grade is a parameter the checks read once and `bom`'s inbox gets one line saying S-041 may move; the register is not edited here.
- [ ] `elec`'s workflows for the files changed pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Editing `release/bom/bom.csv` or the order page (bom does that from the finding). A different magnet size.

Created by R-20261225-1850-synthesizer (2026-12-25) from the review note of T-0214 (C-2061).
