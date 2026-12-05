---
id: T-0102
title: Roll up every part of the finished machine into one total
lane: bom
phase: F1
status: todo
priority: 2
depends_on: [T-0086]
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, lanes/bom/RECORD.md, lanes/bom/findings/T-0102.md]
claimed_by:
---

## Goal

Nobody can say what the finished machine costs: the register prices bench orders, not the machine. Give every machine part a row and a column that says machine, bench only, or owned.

## Context

- `lanes/bom/RECORD.md` decision 3 (the floor of about $380), `lanes/bom/findings/T-0037.md` (the unpriced lines)
- `lanes/cad/findings/T-0067.md` (15 distinct printed pieces, 51 in the MVP, nine clips)
- Findings of T-0077 and T-0086 once merged
- `lanes/bom/LANE.md`, `lanes/bom/INBOX.md`

## Acceptance criteria

- [ ] Each row has a use column (machine / bench only / owned); the script prints one machine total with the unpriced lines named
- [ ] Every price is read on the seller's page by lookup and dated, never recalled; a page a session cannot reach goes through CI (ladder rung 2)
- [ ] The report's cost decision is updated; if the total passes the report's own re-approval line (about $600) it says so at the top
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0037).

## Amended by R-20261205-0802-synth (2026-12-05)

- O-002's rows exist (T-0086). Read OpenBuilds' rail price per length through a GitHub Actions job (ladder rung 2) to decide between hand cuts, the US cutting service and pre-cut pieces. The belt idler has no register row (finding T-0127). Drawn against bought counts differ: S-015 two drawn links against ten bought, S-016 eight drawn against two, S-026 four entries against three. S-024's plate is 3 mm against ADR-0016's 6 mm. The top rail is drawn 808 mm; 800 mm is what is stocked pre-cut.

## Amended by R-20261205-0916-synth (2026-12-05)

- ADR-0018 (T-0070): add S-041 (6 × 3 mm N48 disc magnets, 50 for $10.99, read 2026-12-05 by T-0070 at apexmagnets.com; re-read it) and S-042 (eight reed sensors, once T-0071 names the part). Each new row needs an entry or exclusion in `demo/components.json`.

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0126 (ADR-0016 Amendment 2) adds three bought parts with no row: two MR52ZZ bearings and a 2 × 10 mm dowel pin for the top-rail roller (stock unverified; the ADR says 'a few dollars', the finding 'under $20': read the price). S-023's cut list changes from 808 + 808 + 240 mm to 800 + 800 + 236 mm; 800 mm is sold pre-cut, so re-open C-127 (hand-cut 1.5 m bars against pre-cut pieces) with that.
- The screen is T-0143's row; include it in the total. Tyler owns a 4 GB Pi 4, so no Pi upgrade line.

## Amended by R-20261205-1624-synth (2026-12-05)

- From T-0136 (merged) and its review: re-read S-024 ("Unavailable", third read) and S-020 ("On Demand") first; if S-024 is still unavailable swap to the named plate with wheels and price its M5 screws. Correct `lanes/bom/LANE.md` line 5 (next free IDs are S-043 and F-006) and `human/bench/B-002-pick-rig.md` lines 143 to 144 (S-011 now states 28 in Hg). From T-0124: S-041 is one pack of 50 for 32 magnets; twelve printed keepers need glue (name it). From T-0133: S-016 buys 2 springs where 8 are drawn. The motor page (S-026) and the M3 datasheet could not be re-read in review (fetch refused): read them through CI if a session cannot.
