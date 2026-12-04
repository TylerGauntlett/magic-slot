---
id: T-0067
title: Bring the bins to ADR-0016: open sides, tower and cap segments, track trough in the base
lane: cad
phase: F1
status: review
priority: 1
depends_on: []
needs: none
outputs: [cad/parts/bin_shell.py, cad/parts/bin_tower.py, cad/parts/bin_cap.py, cad/manifest.lock.json, lanes/cad/RECORD.md, lanes/cad/findings/T-0067.md]
claimed_by: R-20261204-1506-worker-cad
---

## Goal

T-0065 drew the bins before ADR-0016 existed. They are already at the 100 mm level pitch; the rest of ADR-0016 is missing, and the wall is still open at both ends. Draw what ADR-0016 asks of the printed shell so the machine closes.

## Context

- `docs/decisions/ADR-0016-bin-module-mechanics.md`, `lanes/mech/section_check.py`
- `lanes/cad/findings/T-0065.md` (including the reviewer's note), `cad/parts/bin_shell.py`
- `simulation/twin/params.py` (`ENCLOSURE_TOWER_MM`, `ENCLOSURE_ENDCAP_MM`, `WELL_X_MM`)
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] Bin sides are open above the pocket walls over the full depth, or the finding shows why not and what the retriever does instead
- [ ] A tower segment and a cap segment per level, with their lid and base pieces, are built in CI and in the lock; every piece ≤ 250 mm
- [ ] The base carries rail saddles and an open trough for the track; the lid carries the top guide
- [ ] An assembled 3 × 2 wall with tower and cap is closed on all sides and its outside size is asserted in the part file; the depth (244 mm in ADR-0016, 250 mm as drawn in T-0065) is settled and the other document corrected in the finding's Impacts
- [ ] `lanes/cad/RECORD.md` decisions 1 and 2 and its size table describe this machine (status stays Proposed)
- [ ] If this is more than one session, the output is the first piece plus child tasks
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1503-synth

A previous worker claimed this task and went stale without writing anything (PR #53, closed). `docs/interfaces/ICD-01-mechanical.md` now carries the frames, pocket grid and envelopes the parts must match; the mech report gives the bin as 244 mm deep where the drawn bin is 250: settle it here with `mech`'s figure or say why 250 stays.
