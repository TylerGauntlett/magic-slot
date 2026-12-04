# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-04, run R-20261204-1828-synth (scheduled).

## Where we are

Phase **F1 Discover**. G0 ticked. The project runs under ADR-0014: agents decide, record judgment calls and keep
going; nobody waits on Tyler except to spend money (orders) and do bench work. G1–G3 are agent gates.

Next gate: **G1 (agent)**. Not met:

| Exit criterion | State |
| --- | --- |
| Incremental ADRs for each major choice | Met (ADR-0001 to 0006, ICD-05 for the data model; ADR-0016 Proposed) |
| Every lane's `RECORD.md` at Proposed | **8 of 12** (app, bom, cad, elec, fw, mech, sys, vision). Open: T-0039 qa (**running**, #82), T-0046 sim (P1), T-0038 docs (P1, now ready), and the new `demo` lane's report, which has no task yet: it follows T-0103 |
| Risk register | Met (`docs/risks.md`, 28 risks, five gaps named) |
| B-001 and B-002 written with a verified parts list | **Partly**: stage 1 parts verified in `release/bom/bom.csv`; B-002 stage 2 (lift axis) has five unpriced parts → T-0077, T-0086. The bench requests still name the old parts → T-0090 |
| Order proposal O-001 | **Met**: `human/orders/order-01-bench.md`, awaiting Tyler |

## What is settled

- Baseline concept: stacked-pocket wall, one suction picker (ADR-0001). MVP is the 3 × 2 wall.
- Speed (Tyler, Q-008): filing 100 cards in about 30 min is fine; an overnight first pull of a new deck is fine.
  Remote access off the MVP (Q-007, ADR-0011).
- CAD toolchain: build123d 0.13.0 (ADR-0004). CI rejects any part over 250 mm or whose geometry drifts from the lock.
- F1 reconciliation (ADR-0012): lights 5 V from the 24 V rail; vacuum sensor on the Pi's I2C; pump in the base;
  design card 63.5 × 88.9 mm until B-004; IDs `S-` bought (S-015 switch, S-016 spring; next free S-036), `P-` printed.
- **Form (Tyler, ADR-0015):** enclosed, stackable bins; feed, retrieved and reject piles on trays that slide out the
  front of one input/output bin; unbroken lid; the user does not reach inside in normal use.
- **Mechanics (ADR-0016, Proposed):** fixed beam over the pockets with the head running along it; lift tower
  (120 mm) at the left end where the retriever changes level, parks and homes; 50 mm end cap; track rail in the
  base; one-piece mast; level pitch 100 mm. The retriever releases a tray's latch (it pops 18 mm); a hand pulls it out.
- **The demo is the blueprint (Tyler, ADR-0017):** geometric and kinematic truth checked in CI, no physics engine,
  no Blender. A change to form or process updates the twin or `demo/` in the same PR.
- **Architecture** (`docs/ARCHITECTURE.md` v1, T-0066): describes the enclosed machine; section 8 lists the 16
  changes since G0. ADR-0003 and ADR-0015 carry dated notes; ADR-0003's geometry tables are superseded by ICD-01.
- **Capacity:** 36 positions, 29 storage pockets: 2,900 cards full, about 2,465 at 85 %. A 3 × 3 wall: 47 pockets,
  about 3,995 at 85 %, nothing to spare against R6's 4,000.
- **Interfaces:** six ICDs at Draft in `docs/interfaces/` (frozen at G2), each with an owner lane; the ICD wins.
  Proposed in the sys report, not yet an ADR (T-0096, ADR-0021): Tyler > bench measurement > ICD > owning lane's
  newest ADR > the rest; the freeze covers names, shapes, frames and pin tables, not assumed values.
- **Firmware** (fw report): stock Klipper and Moonraker on the Pi; nine named commands; the firmware never judges a
  pick; any fault switches everything off, drops the held card and needs `HOME`.
- **Pass thresholds** (`lanes/qa/thresholds.md`, Proposed): silent catalog errors 1 in 10,000 moves, stops needing a
  person 1 in 2,000; 18 s per filed card, 15 s per move; touch repeatability ≤ 0.030 mm (sd). All `[assumed]`.
- **Lift homing (ADR-0020, T-0072):** the lift homes upward on one switch on the beam; zero is the top and heights
  are negative; `HOME` raises the lift before anything else moves. Thirteen commands; a refusal carries an `E_` name
  inside its message, and a failed touch or home returns Klipper's own message (ICD-03 section 3).
- **The blueprint has its own lane (Tyler, ADR-0022):** lane `demo` owns `demo/` and `simulation/blueprint/` and is
  the top of the queue (priority 0). `sim` keeps the twin. No screen on the machine: the app is a web app.
- **Guide format** (`release/guide/STYLE.md`, T-0021): three guides, numbered `chapter.step`, at most 12 steps a
  chapter, pictures generated from the CAD and demo. Skeletons only; `lanes/docs/check_guides.py` checks them.
- Judgment calls C-01 to C-105 are in `human/REVIEW.md`.

## Built and checked

- **Printed shell** (T-0067, `cad/parts/bin_shell.py`): 15 distinct pieces, 51 in the MVP, **818 × 247 × 273 mm**,
  largest piece 247 mm. CI assembles the wall and checks overlap, closure on six sides and the retriever's sweep.
  An upper bin rests on a **front shelf**: a 16 mm lintel and three wedge clips; sag 0.36 mm full, 0.71 mm with
  creep, calculated on `[assumed]` PLA, in 1.9 mm of room. The input/output bin must be on top; no tray push tab.
- **Machine twin** (`simulation/twin`, T-0063): the enclosed machine exists as `ENCLOSED_LAYOUT` (29 storage
  pockets, a station that is not a pocket, three trays with seated switches, `goto_station`, `lights`,
  `tray_release`, power loss, blocked mouth). Tests read ICD-01 and ICD-03 from their text. 82 tests.
  **`Twin()` still defaults to the open wall** (T-0091, T-0092). No `E_HOME_FAILED` or shutdown yet (T-0100).
- **Retriever envelope** (T-0068, `cad/parts/retriever_envelope.py`): every part of the retriever as a named box,
  584 pairs checked at every pocket and the well, no overlap; smallest clearance 0.2 mm (held card past the
  separator lip), 1.0 mm otherwise. Bought-part sizes `[assumed]` (T-0077). Reach limit 108.2 mm with a card held.
- **Demo**: replays only twin commands; `--check` fails on a drawn-only frame; ten photos at the station.
  **It lags the drawn shell** (244 mm, solid sides, tray tab) until T-0080. **Blueprint panel** (T-0084): each
  lane's deliverable, the shared numbers read from their sources at build time, and how settled each part is
  (15 designed, 9 concept, 0 proven of 24); `--check` fails on a lane or number without an owner.
- **Motion macros** (`simulation/klipper/`, T-0072): the command set runs under real Klipper in CI with travel
  limits read from the twin; 12 checks, including the homing order.
- **Run lock** (T-0078): the workflow runs again (trigger moved to `pull_request`); `lock.py` treats a synthesizer
  lock as stale after 3 h, or 1 h if it never got past its lock commit; 9 tests.
- **Pick-and-place state machine** (`software/service`): 12 states, model and ICD-05 checked against each other;
  60 tests. Tested on the open wall only; `IN_MOUTH_MM` moved to 34.15 mm through a twin constant (T-0092).
- **Recognition** (T-0073, `vision real` CI): name right 99.8 %; **confidently wrong printings 0 of 2,800** (was
  9.2 %); 51.5 % of cards come back `name_only`, the true printing in the list 605 of 605 times. Scans on a
  3,478-image sample index, x86. Causes: 388 collector line not read, 188 twins share the line.
- **BOM register** (`release/bom/bom.csv`): 30 rows priced on 2026-12-04. O-001 = $320.67 needed, $398.74 at most
  (Tyler owns the Pi kit), about $90 shipping `[assumed]`. **No total for the machine**: floor about $380, with
  rails, beam guide, belts, chain, switches, regulator, fasteners, panes and filament unpriced (T-0102).
- Demo published by CI (Pages). Recognition report at Proposed (T-0035): no new result.

## What happened this run

- Merged all six PRs in review, in task order: #78 (T-0021 guide format), #81 (T-0035 vision report), #76 (T-0068
  retriever envelope), #68 (T-0072 motion commands and homing), #77 (T-0078 run lock), #73 (T-0084 blueprint
  panel). Checks green on each; three fresh reviewers ran the builds and tests. Five passed outright; T-0078 was
  partly met (GitHub's own reason for the startup failure was never read; the fix is proven) and merged.
- Tyler (human-assist, #75): ADR-0022, lane `demo`, T-0103 at priority 0. Folded into this digest and the review page.
- New tasks T-0104 to T-0109. Amended T-0038, 0046, 0055, 0060, 0069, 0077, 0080, 0085, 0088, 0090, 0094, 0096,
  0097, 0098, 0099, 0100. Calls C-94 to C-105 copied to `human/REVIEW.md`. Status notes on the fw, cad and vision reports.
- No override, order approval, bench result or tick from Tyler is recorded under `human/`. G1 not ticked.

## Ready queue (39 tasks; 2 running)

| Lane | Ready |
| --- | --- |
| demo | T-0103 (**running**, #79, P0). Waiting: T-0080, T-0081 (P0) and T-0083 on cad's T-0079 |
| app | T-0062 (deck planner), T-0085 (file name-only cards), T-0076 (screens). Waiting: T-0105 (motion adapter, P1) on T-0104; T-0092 (enclosed layout, P1) on T-0091 |
| bom | T-0077 (verify ADR-0016 parts and the envelope's assumed sizes). Waiting: T-0086 (O-002) on T-0077; T-0102 on T-0086 |
| cad | T-0079 (meshes, P1: **three demo tasks wait on it**), T-0095 (B-005, P1); T-0056, T-0060, T-0061 |
| docs | T-0038 (report, P1), T-0106 (shell chapters of the assembly guide) |
| elec | T-0052 (board limits), T-0071 (tray switches), T-0087 (wiring), T-0088 (photo station position) |
| fw | T-0098 (calibration, P1), T-0109 (held-card reach limit, bounded touch). Waiting: T-0099 (pin file in CI) on T-0071 |
| mech | T-0093 (what carries an upper level, P1), T-0055, T-0069, T-0070 (**ADR-0018**), T-0089, T-0094 (ICD-01) |
| qa | T-0039 (report, **running**, #82), T-0090 (thresholds and bench requests, P1), T-0107 (harden the run lock) |
| sim | T-0104 (twin to the amended ICD-03), T-0091, T-0046 (report), T-0082, all P1; T-0042, T-0043, T-0100 |
| sys | T-0096 (ADR-0021, interfaces index, P1), T-0097 (risks, audit, tags, architecture figures) |
| vision | T-0074 (full-size index), T-0101 (renumbered sets), T-0108 (index delivery, station background) |

Proposed but not yet tasks: `P-` IDs and a print plan (cad, the lane has five ready); mounts in the bases (cad,
after T-0089); a slicer step in CI (cad); a rail block for the mast (mech, needs a priced part); swap the head and
beam envelopes for drawn parts (cad, after T-0060 and T-0055); user-manual chapters 3 to 8 (docs, after T-0076); one
render per assembly step (demo, after T-0080); the demo lane's report (after T-0103); IDs for tools and fasteners
(bom, with T-0102); consolidation before the machine order (bom); stamped twins by image, collector line at camera
resolution, old frames, capture script (vision); bulk-confirm screen, ICD-05 as a module, sign-in, loader speed on a
Pi (app); the commands through Moonraker in CI, a soak at the threshold rates (sim); firmware install path with
pinned versions, B-002 stage 2 cycle script (fw); commit time with `synchronous = FULL` on an SD card (qa bench).

## Waiting on the physical world (nothing else waits)

- **O-001 awaits Tyler's approval** in `human/REVIEW.md` section 3. Gates B-001 and B-002 stage 1 only. The pump
  and valve set has about two weeks' lead time.
- B-003 (coupon) and B-004 (measure cards) are runnable now with nothing to buy. B-005 (shelf joint) is T-0095.
- O-002 (lift axis, B-002 stage 2) is not written: T-0077 then T-0086.

## Cross-lane watch list

- **`docs/interfaces/README.md` lists 14 conflicts; it is one run behind** (T-0096 updates it). Closed in fact:
  14 (architecture), 10 (ICD-05), 1 and 3 on the twin side. Live:
  - Lift homing in a closed bin (6) and (13): **closed in fact by ADR-0020**; T-0096 updates the index.
  - Photo station in three places (4) → T-0088, before T-0061. Tray switches: one loop or one per tray (5) → T-0071.
  - Tray tolerances ±0.25 against ±0.7 mm (12) → T-0090. Rail of about 750 mm unverified (2) → T-0077.
  - Scratch pockets (9): twin data favours one per level (84 s against 125 s) → T-0062. Jam access (11) → T-0070.
- **New, not yet in the list:**
  - **The twin and the service are behind ICD-03**: the twin raises `E_NO_TOUCH` (gone), lacks four commands, and
    has `TRAVEL_Z_MM` 160 against 141.3 plus margins → T-0104, then T-0105. Do not build on the twin's error names.
  - **ADR-0016 against the retriever envelope**: tray finger 34 mm off centre does not work; reach shaft and pulley
    meet the top guide rail on the top level; umbilical 1.0 mm from the back panel; beam root → T-0055, T-0069.
  - **Review rate 51.5 % against TH-R2's 5 to 10 %**: the rule that makes the camera honest cannot meet it → T-0090.
  - **B-002 puts the lift switch at the bottom; ADR-0020 puts it on the beam** → T-0090.
  - **Calibration offsets**: per pocket in the macros, per column and level in ICD-01 → T-0098.
  - 15 ICD rows carry no evidence tag (shown as "concept" on the panel) → T-0097.
  - **Depth 247 (CAD) against 244** in ADR-0016, ICD-01, the mech report, the architecture, the twin comment and
    `section_check.py` → T-0093, T-0094, T-0097, T-0080.
  - **Tray floor 4.8 mm (CAD, twin) against 9.0 mm (ICD-01, ADR-0016)**; a strict expected-failure test holds it
    open. At 9.0 a tray-mouth jam reads as a stack → T-0094.
  - **Lift tolerance ±2 mm (ICD-01) against 1.9 and 2.0 mm clearances** → T-0094 (masses from T-0068).
  - **ICD-06 `candidates`**: objects in the ICD, bare ids best-first in the code → T-0097, T-0085.
  - **18 s per filed card** is met only on the top level in the twin (23.5 s bottom, about 35 min per 100) → T-0090.
  - **The top guide rail's loads go through the shelf and the 3 mm back panels**; nobody has checked it → T-0093.
  - **Calibration has no owner** though three ICDs lean on it → T-0098.
- The blueprint lags the CAD until T-0079 and T-0080; nothing else may be built on the demo's shell dimensions.
- Reports with a status note at the top: mech, elec, cad, fw, sys, vision. The elec and fw reports say O-001 has a motor;
  it has none (T-0052 fixes elec). The app report's 2,600 cards is about 2,465.
- The 2020 rail's slot (6.2 mm) and lip (1.8 mm) are assumed in the CAD → T-0077.
- A full recognition index built without `LINE_FIELDS` would fail open and bring wrong printings back → T-0074.
- No bench test planned can prove the rate budgets; the MVP's audited running is the evidence (G4 packet).
- The lift must hold unpowered (B-002 steps 19–20); with no stop button (C-46) that is the safety case.
- Agent sessions cannot reach third-party GitHub or Scryfall and some vendors; **CI can** (PROTOCOL ladder, rung 2).
- **ADR numbers**: reserved **0018 → T-0070**, **0019 → T-0087**, **0021 → T-0096**; 0020 and 0022 are taken. Next
  free: 0023. Next bench request: B-006. Next task: T-0110.
- **Runs die silently**: a session that hits its limit leaves its lock. Push early and often. Worker locks clear
  after 6 h. A synthesizer lock is now `STALE` after 3 h, **or after 1 h if it has only its lock commit**: the next
  synthesizer comments, unlabels and closes it (PROTOCOL step 0). **A synthesizer should push a second commit before
  it starts reviewing**, or a slow review reads as dead (T-0107).
- **The `run lock` workflow runs on `pull_request` now**: a branch must contain `main`'s workflow file to get the
  check, and can edit its own copy (T-0097 records it in ADR-0009). Branches `test/lock-dummy*` are leftovers (T-0107).
- `build_bom.py --check` is run by no workflow (T-0086).

## Lane reports

app, bom, cad, elec, fw, mech, sys and vision at Proposed (six carry a status note); demo, docs, qa, sim at Draft.
No lane is complete.
