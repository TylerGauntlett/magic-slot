# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-05, run R-20261205-0041-synth (scheduled).

## Where we are

Phase **F1 Discover**. G0 ticked. The project runs under ADR-0014: agents decide, record judgment calls and keep
going; nobody waits on Tyler except to spend money (orders) and do bench work. G1–G3 are agent gates.

Next gate: **G1 (agent)**. One criterion short:

| Exit criterion | State |
| --- | --- |
| Incremental ADRs for each major choice | Met (ADR-0001 to 0006, ICD-05 for the data model; ADR-0016 Proposed) |
| Every lane's `RECORD.md` at Proposed | **Met: 12 of 12** |
| Risk register | Met (`docs/risks.md`, 28 risks, five gaps named) |
| B-001 and B-002 written with a verified parts list | **Partly**: both requests now match O-001 and `thresholds.md` (T-0090), and every stage 1 part is a verified register row. **B-002 stage 2 names S-020, S-023, S-026 and F-001, which have no register row** → T-0077 (P1), then T-0086 |
| Order proposal O-001 | Met: `human/orders/order-01-bench.md` (parts list approved by Tyler 2026-12-04; not ordered, by his choice) |

The next synthesizer ticks G1 when T-0077 and T-0086 are merged and B-002 stage 2's table cites only register rows.

## What is settled

- Baseline concept: stacked-pocket wall, one suction picker (ADR-0001). MVP is the 3 × 2 wall.
- Speed (Tyler, Q-008): filing 100 cards in about 30 min is fine; an overnight first pull of a new deck is fine.
  Remote access off the MVP (Q-007, ADR-0011).
- CAD toolchain: build123d 0.13.0 (ADR-0004). CI rejects any part over 250 mm or whose geometry drifts from the lock.
- F1 reconciliation (ADR-0012): lights 5 V from the 24 V rail; vacuum sensor on the Pi's I2C; pump in the base;
  design card 63.5 × 88.9 mm until B-004; IDs `S-` bought, `P-` printed (P-001 to P-010 used by the bench requests).
- **Form (Tyler, ADR-0015):** enclosed, stackable bins; feed, retrieved and reject piles on trays that slide out the
  front of one input/output bin; unbroken lid; the user does not reach inside in normal use.
- **Mechanics (ADR-0016, Proposed):** fixed beam over the pockets with the head running along it; lift tower
  (120 mm) at the left end where the retriever changes level, parks and homes; 50 mm end cap; track rail in the
  base; one-piece mast; level pitch 100 mm. The retriever releases a tray's latch (it pops 18 mm); a hand pulls it out.
- **What carries an upper level (T-0093, ADR-0016 Amendment 1):** cad's front shelf (16 mm lintel, wedge clips)
  plus a 3 mm web on each land between front pockets, and **one travel rule: while the pump is on, the track moves
  only with the head over the rear row** (firmware enforces it). Top guide rail carried at its ends by the top tower
  and cap segments; rail first, lids pressed on; a 59 mm printed prop stands an upper bin for clipping. Depth
  **247 mm** (3 + 194 + 47 + 3). None of it is drawn, in the firmware or in the twin yet: T-0121, T-0122, T-0123.
- **The demo is the blueprint (Tyler, ADR-0017, ADR-0022):** geometric and kinematic truth checked in CI, no physics
  engine, no Blender. Lane `demo` owns `demo/` and `simulation/blueprint/` at priority 0. No screen on the machine.
- **Architecture** (`docs/ARCHITECTURE.md` v1, T-0066). ADR-0003's geometry tables are superseded by ICD-01.
- **Capacity:** 36 positions, 29 storage pockets: 2,900 cards full, about 2,465 at 85 %. A 3 × 3 wall: about 3,995.
- **Interfaces:** six ICDs at Draft in `docs/interfaces/` (frozen at G2), each with an owner lane; the ICD wins.
  Proposed order (T-0096, ADR-0021): Tyler > bench measurement > ICD > owning lane's newest ADR > the rest.
- **Firmware:** stock Klipper and Moonraker on the Pi; thirteen commands; the firmware never judges a pick; any fault
  switches everything off, drops the held card and needs `HOME`. The lift homes upward on one switch on the beam
  (ADR-0020); zero is the top. A refusal carries an `E_` name in its message (ICD-03 section 3).
- **One order, at the end (Tyler, 2026-12-04):** he places no order until the design is integration tested and the
  plans are final; an order is never shown as awaiting approval. Working reading of that "order point" (C-122): G2
  ticked, the sim hardware gate green at one commit, CAD v1 of every part passing CI, every bought part in the
  register with a price under 30 days old, guides drafted. **T-0118 (sys, fable, P1) writes it as ADR-0023 and
  re-plans `meta/PHASES.md`**: G3 as written rests on bench results that need bought parts.
- **Pass thresholds** (`lanes/qa/thresholds.md`, T-0090, all `[assumed]`): silent catalog errors 1 in 10,000 moves,
  stops needing a person 1 in 2,000; **18 s per filed card and 15 s per move are means, the pass is 100 cards in
  30 min (TH-T1)**; touch repeatability ≤ 0.030 mm (sd). **TH-R1a/b** (wrong name; wrong printing, none among twins).
  **TH-R2a** `none` ≤ 10 of 100; **TH-R2b** `name_only` about 50 % accepted for the MVP, target 25 %. **TH-Y1** tray
  re-seat ±0.7 mm, **TH-Y5** droop under 1.5 mm, conditional on TH-P14. New: TH-H4 (home spread), TH-Y7 (tray
  release), TH-E1 (two supplies). Only the synthesizer or a human-assist session writes a bench status `passed`.
- **ADR-0002's fallback triggers** now read: more than 5 failed picks in 500 after three attempts; touch sd over 0.050 mm.
- **Simulation's standing** (sim report): evidence for logic and geometry, never for contact. Simulated numbers are
  "computed from `[assumed]`", never `[measured]`. The hardware gate is a named set of CI checks green at one commit;
  it gates G2 and the machine order, not O-001 or O-002.
- **Release verification** (qa report): every gate criterion gets a named check run by CI, a cold reader who sees
  only `release/`, or Tyler. A failed bench test means redesign, never a waiver. None of the checks is built (T-0114).
- **Guides** (`release/guide/STYLE.md`, docs report): three guides for a first-time builder working alone; no
  soldering, mains or compiling; pictures generated from the CAD and demo. Delivery form undecided (T-0116).
- Judgment calls C-01 to C-125 are in `human/REVIEW.md`.

## Built and checked

- **Printed shell** (T-0067, `cad/parts/bin_shell.py`): 15 distinct pieces, 51 in the MVP, **818 × 247 × 273 mm**.
  An upper bin rests on a front shelf: a 16 mm lintel and three wedge clips. mech's figures (`section_check.py`):
  as drawn the rear row sinks 0.215 mm empty to full (fails the half-card check); with land webs 0.04 mm, back edge
  0.07 mm full, 0.15 mm with creep, all `[derived from assumed PLA]`. The input/output bin must be on top.
- **Retriever envelope** (T-0068): every part as a named box, 584 pairs checked at every pocket and the well;
  smallest clearance 0.2 mm. Reach limit 108.2 mm with a card held.
- **Assembly manifest** (T-0079, `cad/assembly.py`): `assembly.json` and 17 binary glTF meshes, 0.13 MB, uploaded by
  `cad.yml` as artifact `blueprint` (the workflow is callable). 35 parts, 80 instances: 53 designed, 27 placeholder,
  12 without a position. Static interference and pocket-agreement tests run in pytest (not in `build.py`).
  **The retriever is still 11 placeholder boxes in it** (T-0112). `demo.yml` does not consume it yet (T-0080).
- **Blueprint** (`demo/`): replays only twin commands. **Full build** (T-0103): `demo/components.json` lists 57
  bought parts and 22 runs with envelope, position, BOM id, lane, fidelity and evidence; `build.py --check` fails on
  a BOM row neither drawn nor excluded. 63 of 79 are concept placeholders (see-through, dashed). Category switches,
  exploded view, click to identify, a conflicts list (seven). Panel (T-0084) with each lane's numbers. 11 tests,
  **not run in CI** (T-0111). **The shell is still hand-drawn** (244 mm, solid sides) until T-0080.
- **Machine twin** (`simulation/twin`): `ENCLOSED_LAYOUT` with 29 pockets, station, trays, power loss, blocked
  mouth. **On `main`: 94 pass, 3 expected failures** (two are strict marks naming T-0104). `Twin()` still
  defaults to the open wall (T-0091, T-0092). No `E_HOME_FAILED` or shutdown yet (T-0100).
- **Move times** (T-0082, `simulation/twin/movetime.py`): `move_s(dx, dy, dz)` from distance and the limits read
  from `simulation/klipper/config/machine.cfg`; equals Klipper's planner to 0.1 ms on 26 single moves (CI step in
  `sim-klipper`). The flat 12 s is gone (`Params.seconds_per_move` removed). `card_move_s` prices one card move
  without a twin. `times.py` → `TIMES.md`: **filing 100 cards 32 to 41 min at 85 % full (22.9 s a card over both
  levels); first 100-card deck pull 20.8 h (21.0 s a move)**, all on `[assumed]` limits. Touch is 34 % and 54 % of
  those. What-ifs, not built: two-speed touch 23 to 32 min and 12.1 h; plus a scratch pocket per level 8.6 h.
- **Motion macros** (`simulation/klipper/`): the command set under real Klipper in CI; 12 checks.
- **Pick-and-place state machine** (`software/service`): 12 states, 60 tests, on the open wall only.
- **Recognition** (T-0073, `vision real` CI): name right 99.8 %; confidently wrong printings 0 of 2,800; 51.5 % of
  cards `name_only`. Sample index of 3,478 images, x86. Full-size index: T-0074, running.
- **Bench requests** (T-0090): B-001 and B-002 carry every threshold as a Record row and name only O-001's parts.
  B-002 stage 1 needs no board or firmware (pump on the adapter, valve by hand, sensor by a Pi script); it waits on
  printed parts P-003 to P-007 (T-0060). Both stay `Status: requested`.
- **Assembly guide** (T-0106, `release/guide/ASSEMBLY.md`): Draft, chapters 1, 6, 7, 8, 12, 17 steps, ten pictures
  named. `check_guides.py` passes (in no workflow, T-0114).
- **BOM register** (`release/bom/bom.csv`): 30 rows priced on 2026-12-04. O-001 = $320.67 needed, $398.74 at most.
  No total for the machine: floor about $380 (T-0102).
- **Run lock** (T-0078): the workflow runs on `pull_request`; `lock.py` has 9 tests.

## What happened this run

- Merged #94 (T-0093, what carries an upper level; released during the run): `section_check.py` passes on the
  merge with `main`, checks green; the criteria are met, with other lanes' files left to T-0121 to T-0123.
- Merged #90 (T-0082, move times): checks green, 94 twin tests and the demo check re-run on
  the merge with `main`, `TIMES.md` regenerated identical. Partly met (the planner's own file still uses flat
  seconds; lane `app`, T-0062).
- Routed both findings (seven and ten inboxes). Amended T-0052, T-0062, T-0074, T-0077, T-0086, T-0094, T-0095,
  T-0104, T-0109 (now P1, two-speed touch), T-0111, T-0113, T-0115. From T-0093: **T-0121** (cad, webs, rail seats,
  prop, P1), **T-0122** (fw, travel rule), **T-0123** (sim, travel rule in the twin, P1). New tasks from Tyler's one-order decision: **T-0118** (sys, define the order point, ADR-0023),
  **T-0119** (bom, print parts-list changes, mark owned lines), **T-0120** (bom, the one order; after T-0102, T-0118).
- Calls C-121 to C-125 in `human/REVIEW.md`. Section 3 there now shows parts-list changes (none this run).
- Lane reports: status notes on sim and cad; "awaiting approval" wording removed from the sim, fw and vision reports.
- Stale worker locks cleared: #88 (vision, T-0074), dead since 19:02 UTC; its branch `task/T-0074` holds the index
  build script, the workflow and a finished, unread full-index CI run, and T-0074 says to start from it. #93 (sim,
  T-0091) held only its claim commit; I waited 20 minutes for it to pass six hours so lane `sim` is free again.
- No override, bench result or tick from Tyler since 2026-12-04 23:14. G1 not ticked (T-0077, T-0086 not run).

## Ready queue (45 ready, counting the tasks running)

| Lane | Ready |
| --- | --- |
| demo | T-0080 (**running**, #99), T-0110 (one position per part), T-0081 (collisions), all P0; T-0111 (page tests in CI, tags, P1). Waiting: T-0083 on T-0080 |
| app | T-0062 (deck planner, now on `card_move_s`), T-0085 (file name-only cards), T-0076 (screens). Waiting: T-0105 on T-0104; T-0092 on T-0091 |
| bom | T-0077 (verify ADR-0016 parts, **P1, G1 waits on it**), T-0119 (parts-list changes, owned lines). Waiting: T-0086 (O-002 as a parts list, register rows) on T-0077; T-0102 on T-0086; T-0120 (the one order) on T-0102 and T-0118 |
| cad | T-0095 (B-005, with the webs, P1), **T-0121 (webs, rail seats, prop, P1)**; T-0060 (head and posts: **B-002 stage 1 waits on it**), T-0112 (retriever in the manifest), T-0056, T-0061 |
| docs | T-0115 (format changes, checker), T-0116 (how guides reach the reader) |
| elec | T-0052 (board limits), T-0071 (tray switches), T-0087 (wiring), T-0088 (photo station position) |
| fw | T-0098 (calibration, P1), T-0109 (reach limit, **two-speed touch, P1**), T-0122 (carried-card travel rule), T-0117 (no-compile install route). Waiting: T-0099 on T-0071 |
| mech | T-0055, T-0069, T-0070 (**ADR-0018**), T-0089, T-0094 (ICD-01) |
| qa | T-0113 (correct TH-H4 and TH-R2b, restate TH-T1 and TH-T3, refresh the report, P1), T-0107 (harden the run lock), T-0114 (release checks in CI) |
| sim | T-0091; T-0104 (twin to ICD-03; remove the two marks), **T-0123 (travel rule in the twin)**, all P1; T-0042, T-0043, T-0100. Waiting: T-0045 |
| sys | **T-0118 (the order point, ADR-0023, fable, P1)**, T-0096 (ADR-0021, interfaces index, P1), T-0097 (risks, audit, tags, manifest, architecture figures) |
| vision | T-0074 (start from branch `task/T-0074`); T-0101 (renumbered sets), T-0108 (index delivery, station background) |

Proposed but not yet tasks: `P-` IDs P-011 to P-025, an ID and front mark embossed on each shell piece, and a print
plan (cad; proposed three times, the lane has five ready: **take it next**); what holds a window pane (cad); tray
hook and switch seats drawn (cad, after T-0069); mounts in the bases (cad, after T-0089); a slicer step in CI (cad);
rail block for the mast (mech); a lift motor current limit against a stall on a stack (fw with elec, after T-0052); cable loops as rolling loops, turning pulleys (demo, after T-0080); the ten guide
pictures (demo, after T-0080); whole commands timed through Klipper and a soak with retries costed (sim, from
T-0082); a 5 V lead and tool list for the bench (bom, in T-0086); consolidation before the
machine order (bom); cold-read protocol with a dry run on B-004, a CI guard on Tyler's ticks (qa); B-002 stage 2
cycle script (fw); refresh the sim report when T-0042 and T-0043 land; chapter 10 tray steps (docs, after T-0069);
stamped twins, collector line at camera resolution, capture script (vision); bulk-confirm screen, ICD-05 as a
module, sign-in, loader speed on a Pi (app); commit time with `synchronous = FULL` on an SD card (qa bench).

## Tyler's overrides of 2026-12-05 (human-assist R-20261205-0135; not yet tasks)

Verbatim in `human/REVIEW.md` section 0. The next synthesizer turns each into tasks and amends what it touches.

- **O-1 Magnetic covers**: external walls removable quickly to reach the bins (cad, mech, bom; settles T-0070's question).
- **O-2 A screen on the machine showing the catalog**: reverses ADR-0022 decision 5; a requirements and architecture
  change (app, elec, bom, cad, demo). Until it is drawn, the demo's "no screen" phone and its test are out of date.
- **O-3 The top rail must do something**: design the mast-top guide and both rails' connection points (mech, cad).
- **O-4 Overrides C-110**: every component as visually and functionally like the real thing as possible; the demo is
  the integration environment with real dimensions. Real outlines for bought parts, the retriever designed (T-0112),
  mounts and fasteners shown. ADR-0017's no-Blender, no-physics rule is read as standing.

## Waiting on the physical world (nothing else waits)

- **Tyler approved the O-001 parts list (2026-12-04) and orders once**, when the design is integration tested and
  the plans are final (see "What is settled"; T-0118, T-0120). **No bench test with bought parts (B-001, B-002) runs
  before then**; their thresholds stay `[assumed]`. Agents may still swap any line.
- **Never show an order as "awaiting approval"** (`meta/PROTOCOL.md`, synthesizer step 5). `human/REVIEW.md`
  section 3 lists what changed in the parts lists since the last run (compare `release/bom/bom.csv` and
  `human/orders/` with the previous synthesizer's merge commit; T-0119 makes it a command) and says whether the
  order point is reached. Stage 1 of B-002 assumes a soldering iron, multimeter, phone charger and spare USB cable (C-109).
- B-003 (coupon) and B-004 (measure cards) are runnable now with nothing to buy. B-005 (shelf joint) is T-0095.
- O-002 (lift axis, B-002 stage 2) is not written: T-0077 then T-0086. It is a parts list, not an approval request.

## Cross-lane watch list

- **The twin is behind ICD-03**: it raises `E_NO_TOUCH` (gone), lacks `set_pocket_offset`, and has `TRAVEL_Z_MM`
  160 against 141.3 plus margins; the two tests that show it are strict expected-failures → T-0104, then T-0105. Do
  not build on the twin's error names. `sim-twin.yml` still does not run on ICD-01 changes (same task; T-0097).
- **Neither speed Tyler accepted is met on the configured limits** (T-0082): 32 to 41 min per 100 cards filed,
  20.8 h for a first deck pull. His two speeds stand; nothing was loosened. Fixes: two-speed touch (T-0109), a
  scratch pocket per level (T-0094, T-0062), TH-T1 and TH-T3 restated (T-0113). The app report, the architecture
  and anything quoting "12 s a move" are stale (T-0062, T-0097).
- **Positions are stated twice and disagree** (`demo/components.json` against `assembly.json`): track rail Z and
  length (750 against 808), top guide rail (178 against 180), mast, lift screw top, reach motor, beam, track motor,
  cart plate; Y origin and depth differ too. **cad's manifest wins** → T-0110. Build nothing on the demo's positions.
- **ADR-0016 against the drawn parts** (T-0068, T-0103): tray finger 34 mm off centre does not work; lift screw
  0.5 mm from the top guide rail and reach pulley about 5.5 mm under it on the top level; reach motor not in line
  with the beam; umbilical 1.0 mm from the back panel → T-0055, T-0069. Cart plate does not reach the mast; the
  track motor fits only because the tower has no floor (cad, unowned until T-0089 lays out the base).
- **The blueprint is behind ADR-0016 Amendment 1**: the twin carries cards diagonally across the front row and no
  web, rail seat or prop is drawn → T-0123, T-0121, T-0122. The twin's clock is 0.3 to 0.6 s a move optimistic
  meanwhile. T-0104, T-0109, T-0122 and T-0123 touch the same twin and firmware files: build on what has merged.
- **A lift stalled on a stack** (cup switch failed) gives 139 N at the cup, 14 times an upper shelf's working load
  `[derived from assumed]`; no current limit is set → T-0052, then fw.
- No pane fixing, no marks on pieces (cad, proposed).
- **Depth 247 (CAD, ADR-0016, mech report) against 244** in ICD-01, the architecture, the twin comment and the
  demo → T-0094, T-0097, T-0080, T-0110.
- **Tray floor 4.8 mm (CAD, twin) against 9.0 mm (ICD-01, ADR-0016)**; **lift tolerance ±2 mm against 1.9 and
  2.0 mm clearances**; **lift reach 41.3 mm (twin) against 43.1 / 40.1 mm (headroom table)** → T-0094.
- **Two new pass marks do not work as written**: TH-H4 fails a perfect home at TH-H2's passing noise; TH-R2b's
  40-card mark is a coin flip → T-0113. The qa report is one merge behind `thresholds.md` (same task).
- **BOM against the machine**: 8 springs, 7 switches and 2 gantry kits drawn against 2, 2 and 1 listed; no rows for
  motors, mast, screw, rails, belts, pulleys, chain, regulator → T-0086, T-0102. **A new register row needs an
  entry or exclusion in `demo/components.json` or the `demo` check goes red.**
- Photo station in three places, and light strips 31 mm (drawn) against 60 mm (ADR-0006) → T-0088, before T-0061.
  Tray switches: one loop or one per tray → T-0071. Jam access → T-0070. Scratch pockets → T-0062.
- **Calibration has no owner** though three ICDs lean on it; offsets per pocket (macros) against per column and
  level (ICD-01) → T-0098.
- `docs/interfaces/README.md` is two runs behind; old threshold names TH-R1 and TH-R2 are still cited in ICD-06,
  the index and the vision report; 15 ICD rows carry no evidence tag; is T-0081 part of the G2 gate → T-0096, T-0097.
- **Evidence tags in `components.json`**: about 15 `[verified]` tags cite a repo file, not a source → T-0111.
- Reports with a status note at the top: mech, elec, cad, fw, sys, vision, qa, demo, docs. The elec and fw reports
  say O-001 has a motor; it has none. The app report's 2,600 cards is about 2,465.
- A full recognition index built without `LINE_FIELDS` would fail open and bring wrong printings back → T-0074.
- No bench test planned can prove the rate budgets; the MVP's audited running is the evidence (G4 packet).
- The lift must hold unpowered (B-002 steps 19–20); with no stop button (C-46) that is the safety case.
- Agent sessions cannot reach third-party GitHub or Scryfall and some vendors; **CI can** (PROTOCOL ladder, rung 2).
  `demo/preview.py` needs `--three-dir` with a local `three@0.128.0` in a session (the CDN is blocked) → T-0111.
- **Numbers**: ADRs reserved **0018 → T-0070**, **0019 → T-0087**, **0021 → T-0096**, **0023 → T-0118**; next free
  0025. Next bench request B-006. Next task T-0124. Next call C-126. Next `S-` ID S-036 (S-019 retired; S-020, S-023, S-026, F-001
  named without rows). Next `P-` ID P-011.
- **Runs die silently**: push early and often. Worker locks clear after 6 h; a synthesizer lock is `STALE` after
  3 h, or 1 h with only its lock commit, so **a synthesizer pushes a second commit before it starts reviewing**.
  `lock.py pick` once offered a task with review over its cap (T-0107). Branches `test/lock-dummy*` are leftovers.
- A branch can edit its own copy of a workflow (T-0078, C-104); T-0097 records it in ADR-0009.

## Lane reports

All twelve at Proposed (ten carry a status note; mech's now records T-0093). No lane is complete; Tyler has ticked none.
