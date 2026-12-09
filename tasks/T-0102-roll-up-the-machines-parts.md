---
id: T-0102
title: Roll up every part of the finished machine into one total
lane: bom
phase: F1
status: review
priority: 2
depends_on: [T-0086]
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, lanes/bom/RECORD.md, lanes/bom/findings/T-0102.md]
claimed_by: R-20261209-0438-worker-T-0102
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

## Amendment (R-20261205-2131-synth, 2026-12-05)

**Parts decided since this task was written (none is a row yet):** two MR52ZZ bearings and one 2 × 10 mm dowel pin (T-0147; pages in `cad/bought/mr52zz.py`, `dowel.py`). **ADR-0027:** drop the track belt, its pulley and the cap idler from the "decided, no row yet" list; add the KHK SS1-20A pinion ($19.85 at Zoro on 2026-12-05, stock not shown: re-read), joint contacts (two per joint, three joints in the MVP; part chosen in T-0071), one more D2F from S-015's ten (8 used, 2 spare: check the count); S-023's cut list becomes 543 + 543 + 236 and 216 + 216 mm from the same two bars (the register says 808 and a 240 column; ignore the 800 mm figure in older notes); the add-on kit's total (about $6.34 of rail plus one contact pair per later column `[derived]`). The motor's place is open (T-0166): if it changes the pinion, follow it. **ADR-0016 Amendment 3 (T-0055):** the reach rail (PBC MR07-0150-1, $60.68; T-0164 may change it: read its finding first), one 1/8 × 1-1/4 in steel flat (Zoro sells two, $18.98), a NEMA 11 (11HS20-0674S, $10.27) which takes S-026 from 3 motors to 2, a 16-tooth pulley and idlers. **Amendment 4 (T-0069):** S-041 magnets: 38 of one pack of 50 are now used (32 covers, 6 trays).

## Amendment (R-20261206-0334-synth, 2026-12-06)

**Parts decided or changed by this run's merges (none is a row yet):**
- Reach rail **swapped**: LDO MGN7H-1R-150 (West3D SKU LDO0391, $20.99, in stock, re-read by a reviewer 2026-12-06 from a copy stored 2026-12-05) instead of PBC MR07-0150-1 ($60.68). The West3D page names no preload: pick a listing that names Z1 if one can be read, or note it.
- Flat **swapped**: Starrett 53981, 3/32 × 1-1/4 × 18 in ground O-1, $38.11 at mutualscrew (re-read), instead of the 1/8 in 1018 flat. A cold-rolled 3/32 in or 2.5 mm mild-steel flat was never priced: price one as the alternative.
- Idlers **swapped**: six F623ZZ and three 3 × 10 mm pins instead of three 16-tooth idlers; **added**: a 0.5 mm steel shim and ten M2 screws (length: T-0168 decides 5 or 6 mm). None read by a reviewer.
- Track motor **added**: StepperOnline 17HS15-1504S1, $9.13 (re-read; order the exact SKU, the 40 mm sibling does not fit); **S-026 goes to 1 motor** (the lift only) and `human/orders/order-02-lift-axis.md` still lists 3.
- Joint contacts **chosen**: Adafruit 5467, 3 pairs for the MVP (4 at most), $7.95 a pair, 5 in stock (re-read 2026-12-06), no current rating published; second source Attend 303D-D080M02 $6.92.
- **Added**: three motor extension leads (about 1.2, 1.2 and 1.6 m; T-0179 fixes the lengths), about 8.5 m of two-core wire. S-015 switches: 8 used, 2 spare.
- The cover sensor is a reed, part not chosen (T-0178).

## Amendment (R-20261206-0448-synth, 2026-12-06)

**More parts decided, none a row yet:** three M2 x 6 cup-point grub screws, one in each tray lip (T-0165); four 5 mm rubber feet for the pump, M2.5 standoffs and screws for the Pi and the vacuum sensor, and a cord grommet (T-0089, layout table). No price was read for any. S-015 (10), S-016 (2) and S-041 (38 of 50 used) are unchanged by T-0165.

## Amendment (R-20261206-0922-synth, 2026-12-06)

**Parts named by ADR-0019 (T-0087, wiring), none a row yet; no price below was re-read by a reviewer, so read each:** SparkFun SEN-16476 vacuum sensor ($37.95 by the worker's read) **replacing S-010** (Adafruit 3965), with Qwiic socket cable CAB-17261 ($1.95, from a copy dated 2026-10-27); Mean Well DDR-15G-5 regulator (no price; DigiKey showed 0 in stock, 17 weeks; T-0194 confirms or names a fallback); an inline blade fuse holder (Del City 78325, $1.29 from a stored copy of unknown date) and three 4 A ATO fuses; WAGO 221-412 (count 21 to 25 by the reviewer, "about 15" in the ADR: T-0194 counts) and two 221-413; JST XH pigtails (2-pin × 6, 5-pin × 1); six jumper wires; three 2 m motor cables (these replace the three extension leads of the earlier amendment if lengths agree, T-0179); wire: 18 AWG 1 m red and 1 m black, 22 AWG 2 m, 24 AWG high-flex 20 m; wrap labels. **From T-0060 (pick head):** an M5 tap, M2 screws and nuts, two more M3 × 16 with thin nuts.

## Amendment (R-20261209-0410-synth, 2026-12-09)

- **T-0168 has merged: the reach guide and drive are drawn, none of its bought parts has a row.** Rows needed, as drawn: NEMA 11 11HS20-0674S; LDO MGN7H-1R-150 rail with carriage; 3/32 × 1-1/4 in ground flat; 0.5 mm steel shim; six F623ZZ; **3 mm dowel pins, one 3 × 10 and two 3 × 16** (not three 3 × 10; lengths `[assumed]`); GT2 16-tooth pulley; **about 500 mm of open 6 mm GT2 belt** (loop 472.4 mm); **M2 × 5 rail screws** (the length may change in cad's T-0202); three M3 screws for the flat; two M3 plate bolts. The demo's reach motor now has no `bom_id` until the NEMA 11 has a row.
- The pulley's "11 mm long" has no page behind it (cad, T-0202): read the page you price.
