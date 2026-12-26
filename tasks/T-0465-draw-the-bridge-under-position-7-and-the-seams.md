---
id: T-0465
title: Draw the bridge across position 7's opening and the 1.0 mm lead-ins at the bin seams
lane: cad
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0464]
needs: none
outputs: [cad/parts/bin_shell.py, cad/parts/photo_station.py, cad/parts/_zhome_line.py, cad/manifest.lock.json, lanes/mech/home_raise.py, docs/interfaces/ICD-01-mechanical.md, lanes/cad/findings/T-0465.md]
claimed_by: R-20261226-0848-worker-T-0465
---

## Goal

`HOME`'s first raise always finds a ceiling over the lift's switch at the first pocket column and at the bin seams. Today the beam reaches the bin above first there.

## Context

- ADR-0020 Amendment 1, items 1 and 2; `lanes/mech/findings/T-0464.md`; ICD-01 section 5, "Where the first raise has no ceiling"
- `cad/parts/bin_shell.py` `zh_lead_ins_bin()`, `build_shell()`; `cad/parts/photo_station.py` `station_floor_cut()`; `lanes/mech/section_check.py` `ZH_BRIDGE_Y`, `ZH_BRIDGE_T`
- `lanes/mech/home_raise.py` fails once a place in its `PLACES` is no longer found: taking the two out is part of this task
- `section_check.py` row "T-0297 ... a bin floor's shallower edge" asks 4.7 mm on both edges of every bin, and `cad/tests/test_zhome_line.py` counts the gaps and asserts both lead-ins: they change with the drawing

## Acceptance criteria

- [ ] The input/output bin has the bridge (Y_bin 178.3 to 181.5, 3.0 mm thick, underside in the floor's plane) and no lead-ins at position 7's opening; its tower-side edge keeps 4.7 mm and its other edge has 1.0. The plain storage bin has 1.0 mm on both.
- [ ] The lever's walk (`_zhome_line.py`) passes at 2, 3 and 4 columns with every piece in turn lowered, and a test fails when the bridge is taken out.
- [ ] `home_raise.py` finds only the tower crossing and the tower's seam; its `PLACES`, ICD-01 section 5 and "Open in this draft" say so.
- [ ] No support is needed under or on the bridge (`lanes/qa/overhang_scan.py`), and the camera, its strips and its cable can still be put in through or beside the opening.
- [ ] The blueprint shows it; no bench page printing a bin is behind (read each page's `Status:` first); `cad`, `demo`, `board` green.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

Created by R-20261226-0223-worker-T-0464 (2026-12-26) from T-0464 (ADR-0020 Amendment 1).
