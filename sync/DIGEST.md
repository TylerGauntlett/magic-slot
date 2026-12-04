# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-04, run R-20261204-1503-synth (scheduled, unattended).

## Where we are

Phase **F1 Discover**. G0 ticked. The project runs under ADR-0014: agents decide, record judgment calls and keep
going; nobody waits on Tyler except to spend money (orders) and do bench work. G1–G3 are agent gates.

Next gate: **G1 (agent)**. Not met:

| Exit criterion | State |
| --- | --- |
| Incremental ADRs for each major choice | Met (ADR-0001 to 0006, ICD-05 for the data model; ADR-0016 Proposed) |
| Every lane's `RECORD.md` at Proposed | **4 of 11** (app, cad, elec, mech). Open: T-0030 sys, 0034 fw, 0035 vision, 0037 bom, 0038 docs (after 0021), 0039 qa, 0046 sim |
| Risk register | Met (`docs/risks.md`); T-0066 updates it |
| B-001 and B-002 written with a verified parts list | **Partly**: stage 1 parts verified in `release/bom/bom.csv` (T-0022); B-002 stage 2 (lift axis) has five unpriced parts → T-0077, T-0086. The bench requests still name the old parts → T-0090 |
| Order proposal O-001 | **Met**: `human/orders/order-01-bench.md`, awaiting Tyler |

## What is settled

- Baseline concept: stacked-pocket wall, one suction picker (ADR-0001). MVP is the 3 × 2 wall.
- Speed (Tyler, Q-008): filing 100 cards in about 30 min is fine; an overnight first pull of a new deck is fine.
  Remote access off the MVP (Q-007, ADR-0011).
- CAD toolchain: build123d 0.13.0 (ADR-0004). CI rejects any part over 250 mm or whose geometry drifts from the lock.
- F1 reconciliation (ADR-0012): lights 5 V from the 24 V rail; vacuum sensor on the Pi's I2C; pump in the base;
  design card 63.5 × 88.9 mm until B-004; IDs `S-` bought, `P-` printed, `F-` fasteners, `B-` bench only.
- **Form (Tyler, ADR-0015):** enclosed, stackable bins; feed, retrieved and reject piles on trays that slide out the
  front of one input/output bin; unbroken lid; the user does not reach inside in normal use.
- **Mechanics (ADR-0016, Proposed):** fixed beam over the pockets with the head running along it; lift tower
  (120 mm) at the left end where the retriever changes level, parks and homes; 50 mm end cap; track rail in the
  base; one-piece mast; level pitch 100 mm. The retriever releases a tray's latch (it pops 18 mm); a hand pulls it
  out. MVP outside size about 818 × 250 × 273 mm. `lanes/mech/section_check.py` re-derives every figure.
- **The demo is the blueprint (Tyler, ADR-0017):** `demo/` is the direction and outcome for every lane; its fidelity
  is geometric and kinematic truth checked in CI, no physics engine, no Blender. A change to form or process updates
  the twin or `demo/` in the same PR. T-0079 to T-0084 make it draw the CAD meshes and check collisions.
- **Interfaces:** six ICDs at Draft in `docs/interfaces/` (frozen at G2), each with an owner lane. When two lanes
  disagree the ICD wins. Pocket numbering, two named frames (bin, motion), nine motion commands, a three-way
  recognition outcome (`exact` / `name_only` / `none`).
- **Pass thresholds** (`lanes/qa/thresholds.md`, Proposed): silent catalog errors 1 in 10,000 moves, stops needing a
  person 1 in 2,000, self-recovery 20 % of move time; 18 s per filed card, 15 s per move; touch repeatability
  ≤ 0.030 mm (sd); height mismatch 0.15 mm. All `[assumed]` until B-002.
- Judgment calls C-01 to C-67 are in `human/REVIEW.md`.

## Built and checked

- **Machine twin** (`simulation/twin`): 36 pockets, faults injected; 42 tests. Carries ADR-0016's enclosure and tray
  values; its own travel constants and timing have not followed yet (T-0063, P1).
- **Pick-and-place state machine** (`software/service`, T-0059): 12 states, document and executable model checked
  against each other. **ICD-05 now matches it** (T-0075): service tables in the schema, enforced fault causes,
  a **missing** card, the recovery touch table; `test_icd05.py` fails if model and ICD drift. 102 tests.
- **Recognition on real images** (T-0058, `vision-real` CI): name right 99.8 %, never confidently wrong; printing
  confidently wrong 9.2 %. The fix (T-0073) is half done: code on branch `task/T-0073` at ddc7fb7, no write-up.
- **Printed bin** (T-0065): eight pieces in the lock, all ≤ 250 mm, at the 100 mm level; sides still solid (T-0067).
- **BOM register** (`lanes/bom/build_bom.py` → `release/bom/bom.csv`): 30 rows, each price read on the vendor page
  on 2026-12-04. O-001 = $320.67 needed, $502.19 with everything, about $90 shipping `[assumed]`.
- Klipper in CI (T-0040); demo built from the twin by CI and **published** (Pages is on); risk register (27 risks).

## What happened this run

- Merged #46 (T-0020 thresholds), #48 (T-0022 BOM and O-001), #51 (T-0023 ICDs), #50 (T-0031 mech report),
  #52 (T-0033 elec report), #55 (T-0075 ICD-05). Nothing sent to rework. #48 had a conflict in `human/REVIEW.md`
  and so no CI; the reviewer merged `main` into it, waited for green, then merged.
- **Closed three stale worker locks**: #53 (T-0067) and #57 (T-0034) held only a claim commit; #54 (T-0073) had
  unfinished work, kept on its branch and pointed to from the task. All three tasks are `todo` again.
- New tasks T-0085 to T-0090. Amended T-0030, 0034, 0037, 0039, 0046, 0060, 0062, 0063, 0066, 0067, 0070, 0071,
  0072, 0073. Raised the sys, fw and bom report tasks to P1; removed T-0046's wait on the camera and adapter tasks.
- Ingested the human-assist run of 12:50 (Pages on, ADR-0017, T-0079 to T-0084). No override, approval, bench
  result or tick from Tyler is recorded under `human/`.

## Ready queue (34 tasks)

| Lane | Ready |
| --- | --- |
| app | T-0062 (deck planner), T-0076 (screen sketches). Waiting: T-0085 (file name-only cards) on T-0073 |
| bom | T-0037 (report, P1), T-0077 (verify ADR-0016 parts). Waiting: T-0086 (O-002) on T-0077 |
| cad | T-0067, T-0068 (retriever assembly), T-0079 (meshes for the blueprint), all P1; T-0056, T-0060, T-0061 |
| docs | T-0021 (then T-0038, the report) |
| elec | T-0052 (board limits), T-0071 (tray switches, tower motor), T-0087 (wiring and protection), T-0088 (photo station position) |
| fw | T-0034 (report, P1), T-0072 (commands and safe homing; now owns ICD-03) |
| mech | T-0055 (beam guide), T-0069 (tray latch), T-0070 (jam access, **ADR-0018**), T-0089 (base layout) |
| qa | T-0078 (restore the run-lock workflow, P1), T-0090 (align thresholds, B-001, B-002 with O-001, P1), T-0039 (report) |
| sim | T-0063, T-0084 (blueprint panel), both P1; T-0042, T-0043, T-0046 (report), T-0082. Waiting: T-0080, 0081, 0083 on T-0079 |
| sys | T-0030 (report, P1), T-0066 (ADRs, architecture, risks) |
| vision | T-0073 (P1, start from the branch), T-0035 (report), T-0074 (full-size index) |

Proposed but not yet tasks (create when a lane's queue drops): local double-pick recovery and a soak at the
threshold rates in the twin's reference controller (sim); joint fit coupon and slicer step in CI (cad); ICD-05 as an
importable module, missing-cards UI inside T-0076, sign-in decision, Scryfall loader speed on a Pi (app); commit time
with `synchronous = FULL` on a Pi SD card (qa bench, nothing to buy); BOM consolidation before the MVP order (bom);
lights output and SKR pin map in the Klipper CI check (fw, after ICD-02 settles); refresh the mech report after bench
results; tell stamped twins apart by image, camera at the foot of the well (vision).

## Waiting on the physical world (nothing else waits)

- **O-001 awaits Tyler's approval** in `human/REVIEW.md` section 3. Gates B-001 and B-002 stage 1 only. The pump
  and valve set has about two weeks' lead time.
- B-003 (coupon) and B-004 (measure cards) are runnable now with nothing to buy.
- O-002 (lift axis, B-002 stage 2) is not written: T-0077 then T-0086.

## Cross-lane watch list

- **`docs/interfaces/README.md` lists 14 conflicts, each with an owner.** The live ones:
  - Lift homing with the cup down inside a closed bin: no means chosen (6) → T-0072 (fw, with mech).
  - Photo station in three places in three documents (4) → T-0088 (elec), before T-0061 draws the bin floor.
  - `name_only` cards are rejected by the state machine (7) → T-0073 then T-0085.
  - Tray tolerances: thresholds ±0.25 mm and 1.0 mm droop, ADR-0016 ±0.7 mm and 1.5 mm (12) → T-0090.
  - Tray switches: one loop on Pi GPIO 17 `[assumed]` in ICD-02; no board pin (5) → T-0071.
  - Twin constants stale (`TRAVEL_*`, `POCKET_MOUTH_MM`, `FRONT_POCKET_Y_MM` names the rear row) (1, 3) → T-0063.
  - Rail of about 750 mm unverified (2) → T-0077. Scratch pockets per level or two on top (9) → T-0062.
  - Jam and dropped-card access (11) → T-0070. Architecture document out of date (14) → T-0066.
- Bin sides solid vs open (T-0067); tray rear tab vs travelling card (T-0068); wall depth 244 vs 250 mm (T-0067).
- **Bench requests lag the order**: B-001 and B-002 name parts O-001 replaced (strip, spring, US vacuum parts) and
  the old thresholds; ADR-0012 and B-002 swap S-015 and S-016 (register follows B-002: S-015 switch) → T-0090, T-0066.
- **Reports already behind**: mech (touch ±0.10 mm, UK parts) and elec (board price, "discontinued" adapter) carry a
  status note at the top; cad still describes 90 mm bins (T-0067).
- No bench test planned can prove the rate budgets (500 clean cycles show only below 0.6 %); the MVP's audited
  running is the evidence (TH-S1 to TH-S5, proposed for Tyler's G4 packet).
- Nobody has shown the base's contents fit in 70 mm → T-0089. The 5 V bench source for the strip is unchosen → T-0052.
- **Printing is not trustworthy yet** (RK-14): rely on names. Identification at intake only (C-07).
- The lift must hold unpowered (B-002 steps 19–20); with no stop button (C-46) that is the safety case.
- Agent sessions cannot reach third-party GitHub or Scryfall and some vendors; **CI can** (PROTOCOL ladder, rung 2).
- **ADR numbers**: 0017 is the blueprint. Reserved: **0018 → T-0070** (jam access), **0019 → T-0087** (wiring),
  **0020 → T-0072** (homing, if it needs one). Next free: 0021. Run ids carry the lane.
- **Workers die silently**: three of the 08:30 runs stopped within 15 minutes of claiming and held their lanes for
  six hours. Push early; a synthesizer run clears locks older than 6 h.
- **The `run lock` workflow is still not enforcing anything** (`startup_failure` on every run, last seen on #48
  today). `meta/lock.py` is the only lock until T-0078 (qa, P1): run it before every push.

## Lane reports

app, cad, elec and mech at Proposed (cad partly out of date; elec and mech carry a status note); seven at Draft.
No lane is complete.
