# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-04, run R-20261204-1757-synth (scheduled; finished
live after Tyler cleared a dead synthesizer lock).

## Where we are

Phase **F1 Discover**. G0 ticked. The project runs under ADR-0014: agents decide, record judgment calls and keep
going; nobody waits on Tyler except to spend money (orders) and do bench work. G1–G3 are agent gates.

Next gate: **G1 (agent)**. Not met:

| Exit criterion | State |
| --- | --- |
| Incremental ADRs for each major choice | Met (ADR-0001 to 0006, ICD-05 for the data model; ADR-0016 Proposed) |
| Every lane's `RECORD.md` at Proposed | **7 of 11** (app, bom, cad, elec, fw, mech, sys). Open, all P1: T-0035 vision, T-0039 qa, T-0046 sim, T-0021 then T-0038 docs |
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
- Judgment calls C-01 to C-93 are in `human/REVIEW.md`.

## Built and checked

- **Printed shell** (T-0067, `cad/parts/bin_shell.py`): 15 distinct pieces, 51 in the MVP, **818 × 247 × 273 mm**,
  largest piece 247 mm. CI assembles the wall and checks overlap, closure on six sides and the retriever's sweep.
  An upper bin rests on a **front shelf**: a 16 mm lintel and three wedge clips; sag 0.36 mm full, 0.71 mm with
  creep, calculated on `[assumed]` PLA, in 1.9 mm of room. The input/output bin must be on top; no tray push tab.
- **Machine twin** (`simulation/twin`, T-0063): the enclosed machine exists as `ENCLOSED_LAYOUT` (29 storage
  pockets, a station that is not a pocket, three trays with seated switches, `goto_station`, `lights`,
  `tray_release`, power loss, blocked mouth). Tests read ICD-01 and ICD-03 from their text. 82 tests.
  **`Twin()` still defaults to the open wall** (T-0091, T-0092). No `E_HOME_FAILED` or shutdown yet (T-0100).
- **Demo**: replays only twin commands; `--check` fails on a drawn-only frame; ten photos at the station.
  **It lags the drawn shell** (244 mm, solid sides, tray tab) until T-0080.
- **Pick-and-place state machine** (`software/service`): 12 states, model and ICD-05 checked against each other;
  60 tests. Tested on the open wall only; `IN_MOUTH_MM` moved to 34.15 mm through a twin constant (T-0092).
- **Recognition** (T-0073, `vision real` CI): name right 99.8 %; **confidently wrong printings 0 of 2,800** (was
  9.2 %); 51.5 % of cards come back `name_only`, the true printing in the list 605 of 605 times. Scans on a
  3,478-image sample index, x86. Causes: 388 collector line not read, 188 twins share the line.
- **BOM register** (`release/bom/bom.csv`): 30 rows priced on 2026-12-04. O-001 = $320.67 needed, $398.74 at most
  (Tyler owns the Pi kit), about $90 shipping `[assumed]`. **No total for the machine**: floor about $380, with
  rails, beam guide, belts, chain, switches, regulator, fasteners, panes and filament unpriced (T-0102).
- Klipper in CI (T-0040; its `machine.cfg` has old limits and no commands); demo published by CI (Pages).

## What happened this run

- The 15:58 synthesizer run (#72) died at its session limit holding the lock; seven PRs waited two hours. Tyler
  said to remove it; closed with a comment. **`lock.py` never frees a stale synthesizer lock** → added to T-0078.
- Merged #62 (T-0030), #60 (T-0067), #66 (T-0034), #67 (T-0037), #70 (T-0063), #64 (T-0066), #61 (T-0073). T-0073
  passed; the other six were partly met with the gap stated, and each gap has a task. Nothing sent to rework.
- New tasks T-0091 to T-0102. Amended T-0035, 0046, 0052, 0062, 0068, 0069, 0074, 0076, 0077, 0078, 0080, 0085,
  0086, 0089, 0090. Raised T-0021, 0035, 0039, 0046 to P1 (G1 waits on four reports).
- Status notes added to the cad, fw and sys reports. Calls C-68 to C-93 copied to `human/REVIEW.md`.
- No override, approval, bench result or tick from Tyler is recorded under `human/` since the Pi kit note.

## Ready queue (37 tasks)

| Lane | Ready |
| --- | --- |
| app | T-0062 (deck planner), T-0085 (file name-only cards), T-0076 (screens). Waiting: T-0092 (enclosed layout, P1) on T-0091 |
| bom | T-0077 (verify ADR-0016 parts). Waiting: T-0086 (O-002) on T-0077; T-0102 (machine roll-up) on T-0086 |
| cad | T-0068 (retriever), T-0079 (meshes), T-0095 (bench request B-005), all P1; T-0056, T-0060, T-0061 |
| docs | T-0021 (P1; then T-0038, the report) |
| elec | T-0052 (board limits), T-0071 (tray switches), T-0087 (wiring), T-0088 (photo station position) |
| fw | T-0072 (**running**, #68), T-0098 (calibration, P1). Waiting: T-0099 (pin file) on T-0071, T-0072 |
| mech | T-0093 (what carries an upper level, P1), T-0055, T-0069, T-0070 (**ADR-0018**), T-0089, T-0094 (ICD-01) |
| qa | T-0078 (run-lock workflow and stale synthesizer rule), T-0090, T-0039 (report), all P1 |
| sim | T-0084 (**running**, #73), T-0091 (twin tests to enclosed layout), T-0046 (report), all P1; T-0042, T-0043, T-0082. Waiting: T-0080, 0081, 0083 on T-0079; T-0100 on T-0072 |
| sys | T-0096 (ADR-0021, interfaces index, P1), T-0097 (risks, audit, architecture figures) |
| vision | T-0035 (report, P1), T-0074 (full-size index), T-0101 (renumbered sets) |

Proposed but not yet tasks: mounts in the bases (cad, after T-0089 gives envelopes); slicer step in CI for filament
and print time, and a longer `cad` job limit (cad); consolidation before the machine order (bom); stamped twins by
image, collector line at camera resolution, old frames (vision); bulk-confirm review screen after T-0076, ICD-05
as a module, sign-in, Scryfall loader speed on a Pi (app); the nine commands through Moonraker in CI, a soak at the
threshold rates (sim); firmware install path with pinned versions, B-002 stage 2 cycle script (fw); two
`release/MANIFEST.md` rows at F3 (sys); commit time with `synchronous = FULL` on an SD card (qa bench).

## Waiting on the physical world (nothing else waits)

- **O-001 awaits Tyler's approval** in `human/REVIEW.md` section 3. Gates B-001 and B-002 stage 1 only. The pump
  and valve set has about two weeks' lead time.
- B-003 (coupon) and B-004 (measure cards) are runnable now with nothing to buy. B-005 (shelf joint) is T-0095.
- O-002 (lift axis, B-002 stage 2) is not written: T-0077 then T-0086.

## Cross-lane watch list

- **`docs/interfaces/README.md` lists 14 conflicts; it is one run behind** (T-0096 updates it). Closed in fact:
  14 (architecture), 10 (ICD-05), 1 and 3 on the twin side. Live:
  - Lift homing with the cup down inside a closed bin (6) → T-0072 (running). The twin expects
    `TRAY_RELEASE POCKET=<id>`; `sim twin` goes red if ICD-03 names it differently (in fw's inbox).
  - Photo station in three places (4) → T-0088, before T-0061. Tray switches: one loop or one per tray (5) → T-0071.
  - Tray tolerances ±0.25 against ±0.7 mm (12) → T-0090. Rail of about 750 mm unverified (2) → T-0077.
  - Scratch pockets (9): twin data favours one per level (84 s against 125 s) → T-0062. Jam access (11) → T-0070.
- **New, not yet in the list:**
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
- Reports with a status note at the top: mech, elec, cad, fw, sys. The elec and fw reports say O-001 has a motor;
  it has none (T-0052 fixes elec). The app report's 2,600 cards is about 2,465.
- The 2020 rail's slot (6.2 mm) and lip (1.8 mm) are assumed in the CAD → T-0077.
- A full recognition index built without `LINE_FIELDS` would fail open and bring wrong printings back → T-0074.
- No bench test planned can prove the rate budgets; the MVP's audited running is the evidence (G4 packet).
- The lift must hold unpowered (B-002 steps 19–20); with no stop button (C-46) that is the safety case.
- Agent sessions cannot reach third-party GitHub or Scryfall and some vendors; **CI can** (PROTOCOL ladder, rung 2).
- **ADR numbers**: reserved **0018 → T-0070**, **0019 → T-0087**, **0020 → T-0072**, **0021 → T-0096**, **0022 → demo lane (taken)**. Next free:
  0023. Next bench request: B-006.
- **Runs die silently**: a session that hits its limit leaves its lock. Push early. Worker locks clear after 6 h;
  **a synthesizer lock never clears by itself** until T-0078 lands: close it by hand if `capacity` shows it idle.
- **The `run lock` workflow still fails at startup** on every push; `meta/lock.py` is the only lock (T-0078).
- `build_bom.py --check` is run by no workflow (T-0086).

## Lane reports

app, bom, cad, elec, fw, mech and sys at Proposed (five carry a status note); docs, qa, sim, vision at Draft.
No lane is complete.
