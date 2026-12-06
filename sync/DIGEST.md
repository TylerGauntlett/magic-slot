# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-06, run R-20261206-0334-synth (**eight merges: T-0045,
T-0071, T-0153, T-0154, T-0156, T-0163, T-0164, T-0166**; none sent back; a stale synthesizer lock #173 and a stale
worker lock #160 cleared). **#176 (T-0100, sim) entered review during the run and was not read.**

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met.** Its two criteria, and what stands between each and met:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* The suite exists
   (`simulation/e2e`, T-0045) and is green in CI, but: it excuses a known service defect with three xfails
   (**T-0174, app, P1**); Klipper is not in the loop, which the sim report's decision 3 requires (**T-0175, sim,
   P1**); the suspect-pocket path, `PARK`, `SET_POCKET_OFFSET` and every `E_` refusal are unexercised (T-0176); it
   runs at three columns only (T-0177). The synthesizer judged this "not yet" (C-372).
2. *All six ICDs at Frozen.* All Draft. The freeze plan is `docs/interfaces/README.md` "Freeze plan" with the rows in
   `lanes/sys/findings/T-0154.md`: 39 frozen-type rows open when counted, 14 with no task. **Owners mark a document
   "ready"; the synthesizer freezes all six in one commit at G2.** Order: ICD-01 (T-0180, T-0094, T-0177), ICD-02
   (T-0178, T-0179, T-0099), ICD-03 (T-0122, T-0128, T-0169), ICD-06 beside them (T-0181), ICD-05 (T-0085, T-0170),
   ICD-04 last (T-0150, T-0170). Re-count the rows when T-0139 edits the index.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main`. F4 is "order, bench, build" (Tyler's G4). Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 6 and 7)

| | Override | State |
| --- | --- | --- |
| O-1 | Outside walls held by magnets | Drawn (T-0124). **ADR-0018 Amendment 1 (T-0153) matches the drawing: top load 2 kg, not 5.** Left: cover sensor (reed; part and places T-0178, then cad seats), the page showing covers come off (T-0152), lids 196 mm one per column and their thickness (T-0167) |
| O-2 | A screen showing the catalog | ADR-0025; wired in ICD-02 (T-0142). Left: T-0143 (bom), T-0144 (cad; waits on T-0089), T-0145 (demo), T-0146 (qa), T-0150 (ICD-04) |
| O-3 | The top rail must do something | Drawn (T-0147): roller on the mast cap. ADR-0027 cuts the rails per column (543 and 216 mm): T-0167 |
| O-4 | Every component lifelike, real dimensions | ADR-0026. 21 of 57 bought parts are models; belt drives next (T-0151) |
| O-5 | The wall grows one 1 × 2 column at a time | ADR-0027 **plus Amendment 1 (T-0166, merged): the track motor fits.** Nothing drawn: T-0167 (cad, P1, ready), then T-0171 (demo) |

## What is settled

- Baseline: stacked-pocket wall, one suction picker (ADR-0001). MVP: a 2 × 2 starter plus one column. Speeds
  (Q-008): 100 cards filed in about 30 min; an overnight first pull. Remote access off the MVP (ADR-0011).
- CAD: build123d 0.13.0 (ADR-0004); CI rejects a part over 250 mm, drift from the lock, an unlisted part file.
- **Form (ADR-0015, ADR-0018 + Amendment 1, ADR-0025):** enclosed stackable bins, trays out the front, top and back
  lift off on magnets, a touch screen on the tower front. Drawn 275 mm tall, 5 mm lids (332 g, 8.8 N to lift).
  **Top load 2 kg anywhere `[derived from assumed]`** (centre of a lid 2.28 kg, rear edge 3.52 kg); 7 mm lids give
  about 5.8 kg. Magnet pull is modelled: 2.76 N a pair at 2.1 mm, 5.18 N at 1.0 mm (scaled at a 0.1 mm gap; at
  contact 2.37 and 4.44 N).
- **Mechanics (ADR-0016 + Amendments 1 to 4):** fixed beam, lift tower at the left, track rail in the base, one-piece
  mast (236 mm), level pitch 100 mm, depth 247 mm, a roller follower in the top rail. Held card: the track moves
  only with the cup at or behind bin y 144.75; in the CAD checks and the twin, **not in firmware or ICD-03 (T-0122).**
- **Reach (Amendment 3 as corrected by T-0164):** LDO MGN7H-1R-150 ball rail (West3D $20.99; Z1 preload `[assumed]`
  for that SKU) at x −4.5 on a 0.5 mm shim under a 3/32 in O-1 flat (Starrett 53981, $38.11); stack 14.88 of 15 mm;
  NEMA 11; idlers of two F623ZZ at (12.5, 24.5), (12.5, 209.5), (23.88, 199.32). Not drawn: T-0168.
- **Top-rail figures (Amendment 2 as corrected):** lever 202.6 mm; give 16.1 µm repeatable, 1.07 µm scatter;
  follower 1.98 to 3.14 N (without the riding track motor's +0.5 N); **80 N at a lift stall, not 67**.
- **Trays (Amendment 4):** magnet pair and a lip, no hook, spring or pop; three seated switches. Four placements
  fail review: **T-0165 (mech, P1, ready).**
- **The growing wall (ADR-0027 + Amendment 1, ICD-01 sections 2, 3, 6):** printed rack in every base (curb y 180 to
  194, z −67 to −54, 69 teeth per 216 mm), a KHK SS1-20A pinion on a **17HS15-1504S1** (39 mm, 1.5 A, 45 N cm; not
  S-026) riding the cart, axis +85.85 from the mast, y 203, body z −42 to −3. `rotation_distance` 62.61; backlash
  0.45 (0.20 to 0.70), **one-sided arrival required**. **End cap 82 mm with a 22-tooth rack stub; widths 634 / 850 /
  1,066 mm** for 2 / 3 / 4 columns (storage 17 / 29 / 41 pockets). Travel 216 N + 1; striker at 216 N + 6 (438 /
  654 / 870). Joint frame 249 × 205 × 20 with a post 3 mm proud (250 mm deep at a seam), sized for 5 kg. The top rail
  piece of a new column is placed by hand. Numbering by column: trays 10, 11, 12; scratch 8, 9; station 7 over bay 1.
- **Electrical (ICD-02, ADR-0005 Amendment 1; T-0071):** trays are three Pi inputs, GPIO 17 / 27 / 22 (pins 11, 13,
  15), low = seated; wall end `^!PA1`; cover loop `^PA0`, read by Klipper; reach 0.5 A; 24 V budget about 46 W, 49 %
  spare; S-015 8 used, 2 spare. Places: board in base 2 front (360, 41, −54), Pi on the deck in base 1 (55, 95, −40),
  jack on the tower base's left end wall. Joint contact Adafruit 5467 (no rating published). No motor's 1 m lead
  reaches (`lanes/elec/scripts/cable_runs.py`).
- **Which document wins (ADR-0021):** Tyler > bench > ICD > owning lane's newest ADR > the rest. A part's position
  is stated once, in cad's manifest. Only the synthesizer or a human-assist session writes a bench verdict.
- **The demo is the blueprint (ADR-0017, ADR-0022).** Lane `demo` owns `demo/`, `simulation/blueprint/`, `cad/bought/`.
- **One order, at the order point (Tyler 2026-12-04; ADR-0023).** Never shown as awaiting approval. **Today: OP-13
  met (emptily), OP-14 partly, OP-1 to OP-12 unmet.**
- **Interfaces:** six ICDs at Draft. ADR-0008 defines the hardware ports (specification only; **its `Inputs` still
  reads one tray bit and "the covers": must become `tray_seated(pocket_id)`, covers through Klipper; app, no task**).
- **Firmware:** stock Klipper and Moonraker; any fault switches everything off and needs `HOME`; guarded two-step
  touch (T-0137). Versions pinned in `release/firmware/versions.env`; install script T-0158.
- **Service:** 125 tests (`pytest software`: 170). **FAULT has six causes:** `switch_failed`, `home_failed`,
  `recovery_failed`, `link_lost`, `sensor_failed`, `cancelled` (T-0156). `motion.Link` wraps commands and the reads
  `homed`, `last_probe_z` as `link_lost`, the sensors `vacuum_ok`, `tray_seated`, `visible_printing` as
  `sensor_failed`. A cancel ends in FAULT, journal kept, the same `CancelledError` re-raised. The model is
  synchronous: the real async service must keep the catch at every await.
- **Planner (T-0062):** `software/planner_sim/decks.py`; repeat pull 43 min, first pull about 5.5 h; not in the service.
- **Pass thresholds** (`lanes/qa/thresholds.md`, all `[assumed]`). Simulation is evidence for logic and geometry,
  never contact.
- Judgment calls C-01 to C-378 are in `human/REVIEW.md`.

## Built and checked

- **Blueprint:** 137 instances of 56 parts, 49 meshes; unchanged this run. A PR that moves a cad part must run
  `python3 demo/cad_sync.py`. Page tests: 57 in `demo/tests` (`npm ci --prefix demo` first). Never commit PNGs.
- **Collision sweep:** 5,663 moves, no interference, on the machine as drawn. Reads `retriever_envelope`, not the
  manifest (T-0135).
- **End-to-end suite (`simulation/e2e`, T-0045):** 21 tests, 18 pass, 3 xfail; the real `pickplace.Machine` on the
  enclosed twin through `motion.Link` with `TwinCamera`; workflow `sim e2e` (**its check-run is named `test`**), also
  in `sim pi parity`. `REPORT.md` is regenerated by `report.py`. **Known defect, xfailed: `Machine.retrieve`
  (`pickplace.py` 616 to 632) delivers a wrong or extra card after a double, 5 of 10 twelve-card pulls at threshold
  rates.** Trap: with suspect-marking disabled 17 of 18 still pass.
- **Twin** (`simulation/twin`): **424 pass, 2 xfail.** `Twin(wall=P.Wall(n, "column"))` for n = 2, 3, 4;
  **`Twin()` is still the MVP numbered by row**; `measure_wall`, `add_column`, `remove_column`;
  `P.columns_from_travel` raises `ValueError`. `RACK_BACKLASH_MM` is 0.25 and `ENCLOSURE_ENDCAP_MM` 50, both behind
  Amendment 1 (T-0177, T-0167). `test_icd.py` reads ICD-01 and ICD-03: change document and twin together. Times in
  `TIMES.md` (`times.py`, about 13 min): at 85 % full, filing 30 / 31 / 32 min, first deck pull 9.1 / 14.9 / 18.1 h.
- **Synthetic camera:** 19 tests in CI. **Firmware macros** under real Klipper: 22 checks. **Recognition:** name
  right 99.8 %; full index T-0074 (claimed, #177).
- **Mech checks:** `lanes/mech/section_check.py` (52 "0027" rows) and `cover_check.py` (asserts `LID_T == 5.0`,
  height 275; needs build123d). `cad/tests/test_covers.py` asserts lid load under 2.5 kg.
- **Bench requests:** B-001 to B-005, all `Status: requested`. B-006 (base joint) reserved, not written.
- **BOM register: 39 rows; O-001 needed $357.77; O-002 needed $242.17. Parts lists unchanged this run.** No machine
  total (T-0102, then T-0120). **Decided, no row yet (all in T-0102's amendments):** the screen (T-0143); roller
  bearings and pin; S-023 cut per column; KHK pinion ($19.85); **LDO rail ($20.99) and Starrett flat ($38.11) in
  place of the PBC rail and 1/8 in flat; six F623ZZ, three pins, a shim, ten M2 screws; 17HS15-1504S1 ($9.13) and
  S-026 from 3 to 1 (`order-02` still lists 3); Adafruit 5467 × 3 pairs ($7.95); three motor extension leads**;
  NEMA 11; S-041 magnets; cover reed (T-0178); panes. S-024 reads Unavailable, S-020 On Demand (C-221).

## What happened this run

- Cleared stale synthesizer lock #173 (lock commit only) and stale worker lock #160 (T-0056: probes on branch
  `task/T-0056`, no report; the next worker starts from that branch).
- Merged eight PRs, each read by a fresh reviewer in its own worktree: #165 T-0045 (partly), #174 T-0071 (partly),
  #171 T-0153, #163 T-0154, #166 T-0156, #168 T-0163, #167 T-0164, #170 T-0166.
- Reviewers' fixes on workers' branches: T-0154's list brought up to `main` after ADR-0027; ICD-02 and ADR-0005
  figures (T-0071); ADR-0018's 0.06 mm rail sag (T-0153); two evidence tags (T-0164); ICD-01 and ADR-0027 lines that
  contradicted Amendment 1 (T-0166). The synthesizer resolved the mech report's conflict between T-0164 and T-0166.
- Before merging, all eight were merged into one worktree: board ok; twin 424 + 2 xfail; `pytest software` 170;
  e2e and camera 37 + 3 xfail; both mech scripts; `cable_runs.py`. **The CAD build, `pytest cad/tests`, the sweep
  and the demo tests were not re-run locally** (no merge touched `cad/` or `demo/`; each PR's own CI ran them, and
  `main` was checked after).
- New tasks T-0174 to T-0181; amended T-0089, T-0094, T-0102, T-0167, T-0168, T-0169, T-0170; 49 inbox lines;
  calls C-331 to C-378; notes on the app, elec, mech, sim and sys reports.

## Ready queue

| Lane | Ready |
| --- | --- |
| app | **T-0174 (retrieve delivers the right card), P1**; T-0085, T-0150, T-0170 |
| bom | T-0102 (read all its amendments), T-0119, T-0143. Waiting: T-0120 |
| cad | **T-0167 (starter and add-on), P1**; T-0056 (from branch `task/T-0056`), T-0060, T-0061, T-0168. Waiting: T-0144 |
| demo | T-0134, T-0135, T-0151, T-0148. Waiting: T-0152, T-0145, **T-0171 on T-0167** |
| docs | T-0115, T-0116. Waiting: T-0162, T-0172 |
| elec | **T-0178 (cover sensor)**, T-0087, T-0088, T-0159. Waiting: T-0179 on T-0178 |
| fw | T-0122, T-0129, T-0158, T-0099, **T-0169 (rack drive, MEASURE_WALL; amended)**. Waiting: T-0128 |
| mech | **T-0165 (trays and Z switch), P1**; T-0180 (switch, striker, three figures), T-0089, T-0094 |
| qa | T-0107, T-0114, T-0146, T-0161. Waiting: T-0138 |
| sim | **T-0175 (Klipper in the e2e check), P1**; T-0176, T-0177 (fable), T-0130. T-0100 in review (#176). Waiting: T-0131 |
| sys | T-0097, T-0139, T-0173 |
| vision | T-0074 (claimed, #177), T-0101, T-0108, T-0160, T-0181 |

Lanes at 4 or more ready: **create no task there until they drain.** Proposed, not yet tasks: qa: write B-006;
B-002 lines (carriage lift at a touch, tip idler pin, PA1 and TH0, joint loop resistance); a 1.0 mm magnet-coupon
mark; TH-Y7 and TH-Y4; a Pi bring-up checklist. cad: magnet-pair coupon for B-003; calibrate `magnet_pull.py` at
contact; draw Amendment 4 (after T-0165); cover sensor seats (after T-0178); `P-012` for the mast cap. mech:
restate the lid load on the drawn 196 mm lids with a point load and the tower and cap lids (after T-0167); belt
tension and a tensioner for the L loop (after T-0168); free x +34.5 to +76.8 so the cap returns to about 52 mm (only
if 32 mm matters). app: ADR-0008 to three tray bits; `hardware.py` ports and `Machine(hw)`; bounded waits on Pi
sensor reads; the planner in the service; ICD-04 rows without a task and an OpenAPI contract test (after T-0150);
ICD-05 calibration tables; where the returns pockets live at every width. fw: ICD-03's three rows without a task
(after T-0122); reach `rotation_distance` 32 (after T-0168); a firmware-side pump limit. sim: three tray signals
and no pop (after T-0165); a cover-loop input; `test_icd.py` reading ICD-03 3(b); idle timeouts and blocked mouths at
threshold rates; one layout file shared by twin and service. bom: rows for contacts and extension leads (in T-0102).
demo: families N3 to N7, moving bodies in the interference check. sys: a repo-wide evidence-tag check (in T-0097).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003 (tolerance coupon), B-004 (measure cards), B-005 (shelf joint).**
- B-001 and B-002 need bought parts; Tyler orders once, at the order point.
- **Never show an order as "awaiting approval".** `human/REVIEW.md` section 3 lists what changed in the parts lists
  since the last run (compare `release/bom/bom.csv` and `human/orders/` with the previous synthesizer's merge
  commit; this run's is the base for the next) and the unmet OP lines.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **Three mech merges written side by side (T-0180):** the wall-end switch and striker have no place (`WALL_END` at
  dx 70 in `cable_runs.py` is inside the motor's span); the cap has zero spare at 82 mm and the motor is 2 mm from
  its wall after 1 mm over-travel; two give rules (T-0164: all of TH-H2 repeatable, half for scatter; T-0166's
  checks: half for everything); follower load without the track motor; ADR-0027 line 148 says 1.7 to 2.65 N;
  overhang 62.7 against 76.8 to 107.0; ICD-01 line 102 and ARCHITECTURE line 208 say 273 mm, 275 is drawn.
- **ICD-02 against ADR-0027 Amendment 1 (T-0179):** track motor named as 17HS19-2004S1 at the old place; cable
  lengths predate the move; tray ids 28 / 29 / 30 in the old numbering; section 5 says the Pi is at Z −55, section 7
  Z −40. The Pi at (55, 95) straddles a wall line and the X home pair crosses the loop keep-out (T-0089).
- **Two numberings until T-0177:** ICD-01 carries the row formula beside the column one; the twin's default, the
  service's fixtures and `machine.cfg` (line 128, 224 to 233) use rows. T-0177, T-0169, T-0122 and T-0128 touch the
  same twin, ICD-03 and `machine.cfg`: build on what has merged.
- **`MEASURE_WALL` error names** must land in ICD-03, the twin and `software/service/test_icd03.py` in one PR.
  `measure_wall` is already in the twin's `COMMANDS`, so the service's `LINKED` set carries a command ICD-03 lacks.
- **Lids:** a redraw must edit ADR-0018, `cover_check.py` and `test_covers.py` in one PR (T-0167).
- **Tray pop:** the twin (`TRAY_POP_MM`, `tray_release`), `demo/build.py:1119` and the mech report still describe a
  hook and a pop (after T-0165). The e2e suite never calls `tray_release`.
- **ADR-0005's body** still says one NEMA 17 per axis; its Amendment 1 overrides it. `machine.cfg` pins the reach's
  `rotation_distance` at 40 (fw, after T-0168).
- **Stale counts:** ICD-03 line 278 says the service has 110 tests (125). `lanes/qa/RECORD.md` lines 28 and 95 quote
  old times. `tasks/T-0052`, fw and elec inbox lines say 67 N at a stall (80).
- **The blueprint against the decisions:** behind on the growing wall (T-0167, T-0171), the reach (T-0168), the
  trays (T-0165), the screen (T-0144), the jack and Pi places (T-0089).
- **Switch geometry is not settled:** the D2F hole datum is `[assumed]` (T-0151 reads the drawing).
- **The screen against the drawn machine:** panel 143.4 mm against a 100 mm tower segment (T-0144).
- **BOM against the machine:** a new register row needs an entry or exclusion in `demo/components.json`.
- **`sim pi parity` and `sim e2e` run only on their path filters:** not required checks; "green at one commit" needs
  a dispatch or T-0138's job. `fw-board`'s Arm compiler is unversioned.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API, the Actions logs or some vendors; **CI
  can** (ladder rung 2). `cad/build.py` takes about 4 minutes; pin build123d 0.13.0 (`cad/requirements.txt`).
- **Numbers:** next free ADR-0028 (ADR-0019 reserved for T-0087). Next bench request B-006 (reserved). Next task
  **T-0182**. Next call **C-379** (workers: do not number calls). Next `S-` ID S-043 (T-0143), `F-` F-006, `P-` P-012.
- **Runs die silently:** push early; release as the last push.
- **Synthesizer practice that worked:** one fresh reviewer per PR in its own worktree, briefed from one file and
  allowed to push small fixes to the worker's branch; a trial merge of every review branch into one worktree before
  merging any; merge in task order; for two PRs that edit the same lines, merge `main` into the later branch after
  the earlier is squash-merged. **Trap met this run: a chained `git worktree add … && cd …` that fails leaves the
  shell in the synthesizer's own checkout; check `git branch --show-current` before committing.** `blueprint-diff`
  can queue for over ten minutes; it is not a required check (C-328, C-375).

## Lane reports

All twelve at Proposed; Tyler has ticked none, so none was unticked. Notes added this run on app, elec, mech, sim
and sys. Headline figures changed in mech and sys (width 850 mm, top load 2 kg): both are at the top of
`human/REVIEW.md`. No lane is complete.
