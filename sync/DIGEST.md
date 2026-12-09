# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-09, run R-20261209-0410-synth. **Four merges:** T-0099
(pin file checked against ICD-02), T-0122 (travel rule in the macros and ICD-03), T-0139 (architecture section 5 and
ADR-0014 follow the one order), T-0168 (reach guide and drive drawn). **Three stale worker locks cleared** (#207
T-0187, #208 T-0102, #209 T-0088): nothing ran from 2026-12-06 11:06 to 2026-12-09 04:10 UTC. Nothing is in review.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-500).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* The suite
   (`simulation/e2e`) is 35 scenarios, no expected failure; **real Klipper v0.14.0 replays every command stream with
   `machine.cfg` (T-0175)**, 31 of 31 streams, 44,384 commands, **with the travel rule in the macros (T-0122)**;
   `COVERAGE.md` says what it covers, 58 of 94 items (T-0176). Left: three columns only and row numbering (**T-0177, fable**); refusals
   agree only on a bad stream and most `E_` refusals are unexercised (T-0195); "at one commit" on `main` as a
   single job (T-0138).
2. *All six ICDs at Frozen.* All Draft. Freeze plan: `docs/interfaces/README.md` with the rows in
   `lanes/sys/findings/T-0154.md` (39 open when counted; T-0094 closed ICD-01 rows 9, 12, 15, 16, 17; **T-0139 closed index rows 10 and 11, five
   open: 2, 4, 5, 8, 18**; **ICD-03 gained the travel rule, T-0122**). **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.** Order: ICD-01
   (T-0180, T-0189, T-0198 (now also the covers), T-0177, T-0196), ICD-02 (T-0178, T-0179, T-0194), ICD-03 (T-0128,
   T-0169, T-0201), ICD-06 (T-0181), ICD-05 (T-0193, T-0170), ICD-04 (T-0150, T-0170).

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main`. F4 is "order, bench, build" (Tyler's G4). Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 8 and 9)

| | Override | State |
| --- | --- | --- |
| O-1 | Outside walls held by magnets | Drawn (T-0124); ADR-0018 Amendment 1: top load 2 kg. Left: cover sensor (T-0178, then cad seats), the page showing covers come off (T-0152), lids one per column and their thickness (T-0188) |
| O-2 | A screen showing the catalog | ADR-0025; wired (T-0142); **frame drawn (T-0144): lower tower segment, four M3 thread-forming screws, 21 mm proud, cable lane x −99 to −83**. Left: T-0143 (bom), **T-0145 (demo, ready)**, T-0146 (qa), T-0150 (ICD-04) |
| O-3 | The top rail must do something | Drawn (T-0147). ADR-0027 cuts the rails per column: T-0187 (in progress), T-0188 |
| O-4 | Every component lifelike, real dimensions | ADR-0026. 21 of 57 bought parts were models; **T-0168 added four models (NEMA 11, MGN7, F623ZZ, GT2 16T)**, count restated by T-0134; T-0151 next |
| O-5 | The wall grows one 1 × 2 column at a time | ADR-0027 + Amendment 1; the bases' contents fit (T-0089). **The rack is drawn in every bin base (T-0167).** The rest: T-0187, T-0188, T-0190, T-0191, **T-0192** (starter plus add-on), then T-0171; T-0183 after T-0187 |

## What is settled

Each line points at where the figures live; read that file, do not copy figures from here.

- Baseline: stacked-pocket wall, one suction picker (ADR-0001). MVP: a 2 × 2 starter plus one column. Speeds (Q-008):
  100 cards filed in about 30 min; an overnight first pull. Remote access off the MVP (ADR-0011).
- CAD: build123d 0.13.0 (ADR-0004); CI rejects a part over 250 mm, drift from the lock, an unlisted part file.
- **Form (ADR-0015, ADR-0018 + Amendment 1, ADR-0025):** enclosed stackable bins, trays out the front, top and back
  lift off on magnets (top load 2 kg `[derived from assumed]`; lid thickness picked in T-0188), a touch screen on the
  tower front (**frame drawn, T-0144: 21 mm proud, 268 mm deep at the tower**).
- **ICD-01 as drawn (T-0094):** tray floor 4.8; depth 247 / 250 / 251 / 254; 275 tall; **lift ±0.5 mm at a calibrated
  travel height** (nut backlash under 0.23 `[assumed]`; `lanes/mech/lift_tolerance.py`); travel lip 43.1; storage
  17 / 29 / 41; scratch 2 and 8 by column (twin still 20, 21: T-0196). **Home clearance not budgeted (T-0198).**
- **Mechanics (ADR-0016 + Amendments 1 to 4):** fixed beam, lift tower at the left, track rail in the base, one-piece
  mast, level pitch 100 mm, a roller follower in the top rail. Held card: the track moves only with the cup at or
  behind bin y 144.75; in the CAD checks, the twin and **the firmware (T-0122: `_GOTO` and `PARK` draw back, no refusal; line `y0 + rule_slack` 10.75 in the bin's frame; 0.627 s mean on Klipper's clock).** Reach (Amendment 3):
  MGN7H ball rail, NEMA 11, three idler pairs; **drawn (T-0168): `beam_root` block hooked over the lift plate (top at b − 10), loop 472.4 mm; Amendment 3 is out of date in three places and the lift plate crosses the cart plate envelope at the lowest pick (T-0203); fixings, hole depths and part numbers T-0202.** Trays (Amendment 4, `section_check.py` part 14):
  magnet pair and a 4 mm lip, no pop; not drawn (T-0182).
- **The growing wall (ADR-0027 + Amendment 1, ICD-01 sections 2, 3, 6):** printed rack in every base (drawn), a pinion
  on a 17HS15-1504S1 riding the cart; `rotation_distance` 62.61; **motor axis must be y 203.62, not ICD-01's 203
  (T-0189)**; end cap 82 mm; widths 634 / 850 / 1,066. Numbering by column: trays 10, 11, 12; station 7 over bay 1.
- **The bases (T-0089, `lanes/mech/base_layout.py`):** everything fits at 70 mm; Pi on a shelf at (60, 98) in base 1;
  board in base 2 on four posts at its outer holes (T-0159, ICD-02 section 7). Not drawn: T-0183 (after T-0187).
- **Electrical (ICD-02, ADR-0005 Amendment 1, ADR-0019):** trays Pi GPIO 17 / 27 / 22; wall end `^!PA1`; cover loop
  `^PA0`; **pin file `simulation/klipper/config/mcu-skr-mini-e3-v3.cfg` held to ICD-02 section 2 by `check_pins.py` (T-0099; aliases `COVER`, `WALL_END`, `LIGHTS=PC7`; a new pin needs an ICD-02 row first)**; wires W01 to W23 in section 8; one 4 A fuse; the switch wires are soldered, nothing else; **eight wiring
  points open (T-0194)**; stale lines 133, 141, 170 (T-0179). Lift `run_current` is 0.31 in the pin file, which Klipper sets as 0.306 A; 0.337 A proposed (T-0159): one number by T-0179 and T-0201.
- **Pick head (T-0060):** cage, sprung plunger, mount plate, peel posts on x; 27 g.
- **Photo station: not decided.** ADR-0013's amendment was sent back (T-0088); the position (7 over 1 by column)
  stands, the heights do not: level 1's wall top is Z 140.8, a card at travel height Z 142.8.
- **Architecture (T-0097, T-0139):** section 5's build stages follow the one order (stage 0 no-purchase bench work, stage 1 to G3, stage 2 the order then B-001 and B-002, stage 3 MVP); widths, four depths, 275, covers, trays, capacity at 85 %, a Cost section (about $710,
  incomplete, not a true floor: T-0200). `docs/risks.md`: 33 rows. `meta/PHASES.md` F5: the cold read is by an agent
  given only `release/`.
- **Which document wins (ADR-0021):** Tyler > bench > ICD > owning lane's newest ADR > the rest. A part's position is
  stated once, in cad's manifest. Only the synthesizer or a human-assist session writes a bench verdict.
- **One order, at the order point (Tyler 2026-12-04; ADR-0023).** Never shown as awaiting approval. **Today: OP-13
  met (emptily), OP-14 partly, OP-1 to OP-12 unmet.**
- **Firmware:** stock Klipper and Moonraker; any fault switches everything off and needs `HOME`; versions pinned in
  `release/firmware/versions.env`; install script T-0158.
- **Service:** `pytest software` 191. A `name_only` reading is filed under its best guess and queued (T-0085); an
  exact reading is not yet matched against its candidates (T-0193). `Machine.retrieve` chooses every move from the
  catalog as it stands (T-0174, `STATE_MACHINE.md` section 8). The service fakes shutdowns (T-0184).
- **Recognition:** full index built in CI (T-0074): 102,848 faces, 0 of 1,200 confident and wrong, 53.0 % to review
  at 10.6 px/mm (the synthetic photo's resolution; the camera is planned at 31.5). **The index lives only in an
  artifact expiring 2027-03-04 (T-0108).**
- **Pass thresholds** (`lanes/qa/thresholds.md`, all `[assumed]`). Simulation is evidence for logic and geometry,
  never contact. Judgment calls C-01 to C-500 are in `human/REVIEW.md`.

## Built and checked

- **Blueprint:** 155 instances of 72 parts, 65 meshes (T-0168: the reach drawn; envelopes 23). **`demo/cad_positions.json` carries a
  false "display_cable in the beam band" line (T-0145).** A PR that moves a cad part must run
  `python3 demo/cad_sync.py`. Page tests: 57 in `demo/tests`; **CI runs them with a browser
  (`DEMO_BROWSER_REQUIRED=1`): run them so before pushing** (`npm ci --prefix demo` first). Never commit PNGs.
- **Collision sweep:** no interference with the drawn reach (tightest 0.99 mm, beam band over bin floor), on the machine as drawn. Reads `retriever_envelope` (T-0135).
- **End-to-end suite:** 35 passed, 0 xfailed; 31 command streams, all accepted by Klipper in CI; 10 of 10
  twelve-card lists delivered `[computed from assumed]`. Workflow and check-run `sim e2e` (builds Klipper), also in
  `sim pi parity`. A new firmware parameter must be read as `params.X` in its macro or the replay calls it unknown.
  `test_macros.py` (26 checks) crashes on any pump-on track move forward of the rule line. `sim-klipper` and `fw-board` re-run on ICD-02 edits.
  `test_thresholds.py` pins TH-P2, TH-P3, TH-H2 and the stop target to `thresholds.md`'s wording.
- **Twin:** 486 pass, 0 xfail (T-0094 removed the tray-floor xfails). `fail_next(command, error)` injects any ICD-03 error; `shutdown()`,
  `emergency_stop()`, `firmware_restart()` and a `state` (T-0100). `Twin()` is still the MVP numbered by row
  (T-0177). `RACK_BACKLASH_MM` 0.25 and `ENCLOSURE_ENDCAP_MM` 50 are behind Amendment 1. `test_icd.py` reads ICD-01
  and ICD-03: change document and twin together.
- **BOM register: 39 rows; O-001 needed $357.77; O-002 needed $242.17. Parts lists unchanged this run** (identical
  to 0f64ab3 and dbde365). No machine total (T-0102, then T-0120). Decided, no row yet: everything in T-0102's amendments, now
  also ADR-0019's parts, the head's M5 tap and screws, four M3 × 8 thread-forming screws for the screen frame, and
  **the reach as drawn (T-0102's newest amendment: pins 1 × 10 and 2 × 16, M2 × 5, belt 500 mm, five M3 screws).** `order-02` still lists 3 of S-026 (1).

## What happened this run

- Four PRs reviewed, each by a fresh reviewer session; all four merged in task order with required checks green.
  Two needed a merge of `main` pushed to the worker's branch first (#205 a text conflict, #203 a run-log name
  clash). Details: `sync/runs/R-20261209-0410-synth.md`.
- Three stale worker locks closed with a comment each. **`origin/task/T-0187` holds a half-drawn base joint**
  (91681aa, cad build red): T-0187's amendment says so. A new run (#212) claimed T-0187 minutes later.
- New tasks T-0201 (fw), T-0202 (cad), T-0203 (mech); amendments to T-0102, T-0128, T-0151, T-0161, T-0169,
  T-0179, T-0187, T-0190, T-0195, T-0198, T-0200. Calls C-501 to C-527.
- No human input; parts lists unchanged; no gate ticked.

## Ready queue

| Lane | Ready |
| --- | --- |
| app | T-0150, T-0170, T-0184, T-0193 |
| bom | T-0102 (read all its amendments), T-0119, T-0143. Waiting: T-0120 |
| cad | T-0182, T-0197, **T-0202**. In progress: T-0187 (#212). Waiting: T-0061 (rework, on T-0088), T-0188, T-0190, T-0191, T-0192 (fable), T-0183 |
| demo | T-0134, T-0135, T-0145, T-0148, T-0151. Waiting: T-0152, T-0171 (on T-0192) |
| docs | T-0115, T-0116. Waiting: T-0162, T-0172 (on T-0192) |
| elec | **T-0088 (rework, fable, picked first)**, T-0178, T-0194. Waiting: T-0179 |
| fw | **T-0128 (now ready)**, T-0129, T-0158, T-0169. Waiting: **T-0201 (on T-0169)** |
| mech | T-0180, T-0186, T-0189, T-0198. Waiting: **T-0203 (on T-0180)** |
| qa | T-0107, T-0114, T-0146, T-0161. Waiting: T-0138 |
| sim | **T-0177 (fable)**, T-0130, T-0195. Waiting: T-0131, T-0196 (on T-0177) |
| sys | T-0173, T-0199, T-0200 |
| vision | T-0108, T-0160, T-0181, T-0185 |

Lanes at 4 or more ready: **create no task there until they drain.** Proposals not yet tasks are the lines marked
(proposed) in each lane's `INBOX.md`; the largest: fw + sim drop `TRAY_RELEASE` / `tray_release` / `TRAY_POP_MM` and
ICD-03 lines 43 and 116 in one PR; app: a deck pull that digs once per pocket, ADR-0008 to three tray bits; qa: TH-Y7
restated, B-006; fw: calibrating the end columns' outer walls with peel posts fitted, with ICD-03 section 6; app: the review
screen, park and calibration jobs; bom: a pre-wired switch; sim: `CameraEye` passing name_only, `spread` and
`fault` scenarios; demo: the head's bought parts, the display's mechanical drawing read through CI; cad: the reach motor's mount (after T-0203); sim: a test tying cad's `PLACE_ERR` to `RULE_SLACK_MM`;
sys: a repo-wide evidence-tag check; app: the planner choosing the scratch pocket by level; vision (after T-0088):
crossed polarisers, ICD-06's lights row, a B-001 row.

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003, B-004, B-005** (B-001 to B-005 all `Status: requested`; B-006 reserved, not written; proposed for B-002: four wiring checks and the head's switch setting, T-0161). B-001 and B-002 need bought parts; Tyler orders once, at
  the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what changed
  in the parts lists since the last run (compare `release/bom/bom.csv` and `human/orders/` with the previous
  synthesizer's merge commit) and the unmet OP lines.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **ICD-02 against the base layout and ADR-0027 Amendment 1 (T-0179):** Pi and board places fail `base_layout.py`;
  track motor named as 17HS19-2004S1; `cable_runs.py:40` `BEAM_R` 15 (12.5); tray ids in the old numbering.
- **The base check against its sources (T-0186):** copied constants, no saddles; the X home channel runs through the
  tower base's end stop (x −117 to −111, y 153 to 177). T-0167 and T-0183 must leave it room.
- **Depth is five figures now:** 247 / 250 / 251 / 254 agree in ICD-01 and the architecture; **268 at the tower with
  the screen** is only in T-0144's finding (T-0200). Widths 634 / 850 / 1,066 are decided; twin and CAD draw 818.
- **T-0088 and T-0061 must agree** on the station's lights, lens height and cable exit; T-0061 waits on T-0088.
- **T-0129 (fw) and T-0198 (mech) both budget the lift near home:** one set of figures.
- **The reach as drawn against Amendment 3 (T-0203):** three points differ; lift plate through the cart plate envelope at the lowest pick; `[stepper_y] rotation_distance` is 40, needs 32 (T-0201); P-012 claimed by the mast cap and by ADR-0012's shell pieces (T-0202).
- **`check_pins.py` does not tie a name to its function** (swapped `PUMP`/`LIGHTS` passes) until T-0201.
- **Wall-end switch and striker have no place (T-0180);** two give rules; follower load without the track motor.
- **Tray pop is gone but still in** the twin, `machine.cfg:380`, ICD-03 lines 43 and 116 and `demo/build.py`
  183-185, 1118-1120: remove in one fw + sim PR, the demo with T-0182.
- **Two numberings until T-0177:** twin default, service fixtures and `machine.cfg` use rows. T-0177, T-0169
  and T-0128 touch the same twin, ICD-03 and `machine.cfg`: build on what has merged.
- **The head (T-0060, merged):** posts break ICD-03 section 6's 5 mm rule at the end columns' outer walls (fw,
  proposed); the carriage hole pattern is `[assumed]` and T-0168 did not confirm it (T-0202);
  mech's sections 11 and 13 still use 150 g.
- **T-0189, T-0198 and T-0196 all edit ICD-01;** T-0191 needs the twin's end cap at 82 (T-0177).
- **The blueprint against the decisions:** behind on the growing wall (T-0187 to T-0192, T-0171),
  the trays (T-0182), the bases (T-0183), the screen's text (T-0145), the photo station, the head's bought parts.
- **`sim pi parity` and `sim e2e` run only on their path filters:** not required checks; "green at one commit" needs
  a dispatch or T-0138's job. The `solidcraft` workflow is not a required check either.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder
  rung 2). `cad/build.py` takes about 4 minutes; pin build123d 0.13.0.
- **Numbers:** next free ADR-0028. Next bench request B-006 (reserved). Next task
  **T-0204**. Next call **C-528** (workers: do not number calls). Next `S-` ID S-043, `F-` F-006, `P-` P-012, risk RK-34.
- **Two run logs can share a name** (workers starting in the same minute; #202 and #203 did, which made #203
  unmergeable until renamed): add a suffix if yours exists on any open branch.
- **Runs die silently** (three workers on 2026-12-06 held every worker place for 65 h; only a synthesizer run frees them): push early; write the run log as you go; release as the last
  push. A stale lock with real work on its branch: start your branch from it. One fresh reviewer per PR when there
  are several (done this run: six in parallel, about 25 min; **never `git add -A` while reviewer worktrees exist
  under `.claude/`**); check `git branch --show-current` before committing. `blueprint-diff` is not required (C-328).

## Lane reports
All twelve at Proposed, none ticked by Tyler, none complete. Notes this run: cad, fw, sys. No headline changed in
a ticked report (none is ticked).
