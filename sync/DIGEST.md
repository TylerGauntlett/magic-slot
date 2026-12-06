# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-06, run R-20261206-0922-synth. **Six merges:** T-0060 (pick
head), T-0085 (name-only filing), T-0087 (wiring, partly met), T-0167 (rack drawn, the rest decomposed), T-0175
(Klipper in the end-to-end check), T-0176 (coverage and missing paths). **Four more PRs reached review during the
run and were not reviewed: #194 (T-0144), #195 (T-0088), #198 (T-0094), #200 (T-0159).**

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-467).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* The suite
   (`simulation/e2e`) is 35 scenarios, no expected failure; **real Klipper v0.14.0 replays every command stream with
   `machine.cfg` (T-0175)**; `COVERAGE.md` says what it covers, 58 of 94 items (T-0176). `sim e2e` and `collide`
   were green together on the PR heads. Left: three columns only and row numbering (**T-0177, fable**); refusals
   agree only on a bad stream and most `E_` refusals are unexercised (T-0195); "at one commit" on `main` as a
   single job (T-0138).
2. *All six ICDs at Frozen.* All Draft. Freeze plan: `docs/interfaces/README.md` with the rows in
   `lanes/sys/findings/T-0154.md` (39 open when counted; ICD-02 gained section 8 and ICD-05 the name-only tables
   since). **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.** Order: ICD-01
   (T-0180, T-0094 in review, T-0189, T-0177), ICD-02 (T-0178, T-0179, T-0194, T-0099), ICD-03 (T-0122, T-0128,
   T-0169), ICD-06 (T-0181), ICD-05 (T-0193, T-0170), ICD-04 (T-0150, T-0170).

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main`. F4 is "order, bench, build" (Tyler's G4). Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 8 and 9)

| | Override | State |
| --- | --- | --- |
| O-1 | Outside walls held by magnets | Drawn (T-0124); ADR-0018 Amendment 1: top load 2 kg. Left: cover sensor (T-0178, then cad seats), the page showing covers come off (T-0152), lids one per column and their thickness (T-0188) |
| O-2 | A screen showing the catalog | ADR-0025; wired (T-0142); the Pi has a place both cables reach (T-0089). Left: T-0143 (bom), T-0144 (cad, in review #194), T-0145 (demo), T-0146 (qa), T-0150 (ICD-04) |
| O-3 | The top rail must do something | Drawn (T-0147). ADR-0027 cuts the rails per column: T-0187, T-0188 |
| O-4 | Every component lifelike, real dimensions | ADR-0026. 21 of 57 bought parts are models; belt drives next (T-0151) |
| O-5 | The wall grows one 1 × 2 column at a time | ADR-0027 + Amendment 1; the bases' contents fit (T-0089). **The rack is drawn in every bin base (T-0167).** The rest: T-0187, T-0188, T-0190, T-0191, **T-0192** (starter plus add-on), then T-0171; T-0183 after T-0187 |

## What is settled

- Baseline: stacked-pocket wall, one suction picker (ADR-0001). MVP: a 2 × 2 starter plus one column. Speeds
  (Q-008): 100 cards filed in about 30 min; an overnight first pull. Remote access off the MVP (ADR-0011).
- CAD: build123d 0.13.0 (ADR-0004; **SolidCraft run in CI and not adopted, T-0056**); CI rejects a part over
  250 mm, drift from the lock, an unlisted part file. MuJoCo stays out.
- **Form (ADR-0015, ADR-0018 + Amendment 1, ADR-0025):** enclosed stackable bins, trays out the front, top and back
  lift off on magnets, a touch screen on the tower front. Drawn 275 mm tall, 5 mm lids. **Top load 2 kg
  `[derived from assumed]`**; 7 mm lids give about 5.8 kg (cad picks in T-0188).
- **Mechanics (ADR-0016 + Amendments 1 to 4):** fixed beam, lift tower at the left, track rail in the base,
  one-piece mast (236 mm), level pitch 100 mm, a roller follower in the top rail. **Depth: 247 mm at the bins, 250
  at a seam post, 251 over the tray lips, 254 lip to post (T-0165).** Held card: the track moves only with the cup
  at or behind bin y 144.75; in the CAD checks and the twin, **not in firmware or ICD-03 (T-0122).**
- **Reach (Amendment 3):** LDO MGN7H-1R-150 ball rail at x −4.5 on a 0.5 mm shim under a 3/32 in O-1 flat; NEMA 11;
  idlers of two F623ZZ at (12.5, 24.5), (12.5, 209.5), (23.88, 199.32). Not drawn: T-0168. Top-rail figures
  (Amendment 2): give 16.1 µm repeatable; follower 1.98 to 3.14 N; **80 N at a lift stall**.
- **Trays (Amendment 4 as re-placed by T-0165, `section_check.py` part 14):** magnet pair (1.0 mm gap, 5.18 N) and
  a lip 4.0 mm thick to z 67, no hook, spring or pop; the seated switch fixed in the input/output bin's lintel, set
  by an M2 grub screw in the lip; a magnet visible on each tray face; Z home switch slotted ±1.5 mm; **beam tube
  loop R 12.5**. Not drawn: T-0182.
- **The growing wall (ADR-0027 + Amendment 1, ICD-01 sections 2, 3, 6):** printed rack in every base, a KHK SS1-20A
  pinion on a **17HS15-1504S1** riding the cart; `rotation_distance` 62.61; backlash 0.45, one-sided arrival
  required; **with the rack as drawn the motor axis must be y 203.62, not ICD-01's 203
  (T-0189)**. **End cap 82 mm; widths 634 / 850 / 1,066 mm** for 2 / 3 / 4 columns (storage 17 / 29 / 41 pockets).
  Joint frame with a post 3 mm proud. The top rail piece of a new column is placed by hand. Numbering by column:
  trays 10, 11, 12; scratch 8, 9; station 7 over bay 1.
- **The bases (T-0089, `lanes/mech/base_layout.py`):** everything fits at 70 mm. Pump, valve, tee, board in base 2;
  Pi (rotation 0, on a shelf at (60, 98)), sensor, regulator in base 1; jack in the tower base's left end wall;
  12 mm reserve along every joint wall; three parts in PETG. Not drawn: T-0183 (after T-0187).
- **Electrical (ICD-02, ADR-0005 Amendment 1):** trays are Pi GPIO 17 / 27 / 22, low = seated; wall end `^!PA1`;
  cover loop `^PA0`; 24 V budget about 46 W. Joint contact Adafruit 5467. No motor's 1 m lead reaches.
- **Wiring (ADR-0019, ICD-02 section 8, T-0087):** wires W01 to W23 in one table; one 4 A blade fuse at the jack; WAGO
  221 at fixed ends; regulator Mean Well DDR-15G-5; vacuum sensor SparkFun SEN-16476 (replaces S-010); no stop
  button, a 16 mm knockout reserved; **the switch wires are soldered (up to 20 joints), nothing else**. Eight points
  are open and nothing should be built on them: **T-0194**.
- **Pick head (T-0060):** cage, sprung plunger (travel 4.0), mount plate, peel posts on x; 27 g (42 g with the
  carriage); M5 ports tapped; switch on ±1 mm slots; no backing plate.
- **Which document wins (ADR-0021):** Tyler > bench > ICD > owning lane's newest ADR > the rest. A part's position
  is stated once, in cad's manifest. Only the synthesizer or a human-assist session writes a bench verdict.
- **One order, at the order point (Tyler 2026-12-04; ADR-0023).** Never shown as awaiting approval. **Today: OP-13
  met (emptily), OP-14 partly, OP-1 to OP-12 unmet.**
- **Firmware:** stock Klipper and Moonraker; any fault switches everything off and needs `HOME`; guarded two-step
  touch (T-0137). Versions pinned in `release/firmware/versions.env`; install script T-0158.
- **Service:** `pytest software` 191. **A `name_only` reading is filed under its best guess and queued for review
  (T-0085; ICD-05 `printing_sure`, `ident_candidate`); an exact reading is not yet matched against a name_only
  card's candidates (T-0193).** FAULT has six causes (T-0156). **`Machine.retrieve` chooses every move from
  the catalog as it stands (T-0174): extras on the tray go home, scratch is emptied, `Stop("busy")` after
  4 × (cards + 4) transfers; the planner must keep the rule (`STATE_MACHINE.md` section 8).** The model is
  synchronous: the real async service must keep the FAULT catch at every await. The service fakes shutdowns and
  does not restart the firmware (T-0184, ready).
- **Recognition:** full index built in CI (T-0074): 102,848 faces, 10.9 MB, 0 of 1,200 confident and wrong, 53.0 %
  to review at 10.6 px/mm (target 25 %); about 176 MB resident loaded on x86. **The index lives only in an artifact
  expiring 2027-03-04 (T-0108).** Renumbered sets are audited in CI (T-0101); `RENUMBERED_SETS` fails safe.
- **Pass thresholds** (`lanes/qa/thresholds.md`, all `[assumed]`). Simulation is evidence for logic and geometry,
  never contact. Judgment calls C-01 to C-468 are in `human/REVIEW.md`.

## Built and checked

- **Blueprint:** 141 instances of 61 parts, 54 meshes (the head; bases carry the rack). A PR that moves a cad part must run
  `python3 demo/cad_sync.py`. Page tests: 57 in `demo/tests`; **CI runs them with a browser
  (`DEMO_BROWSER_REQUIRED=1`): run them so before pushing** (`npm ci --prefix demo` first). Never commit PNGs.
- **Collision sweep:** no interference on `main` at 3d5aebd, on the machine as drawn. Reads `retriever_envelope` (T-0135).
- **End-to-end suite:** 35 passed, 0 xfailed; 31 command streams, all accepted by Klipper in CI; 10 of 10
  twelve-card lists delivered `[computed from assumed]`. Workflow and check-run `sim e2e` (builds Klipper), also in
  `sim pi parity`. A new firmware parameter must be read as `params.X` in its macro or the replay calls it unknown.
  `test_thresholds.py` pins TH-P2, TH-P3, TH-H2 and the stop target to `thresholds.md`'s wording.
- **Twin:** 484 pass, 2 xfail. `fail_next(command, error)` injects any ICD-03 error; `shutdown()`,
  `emergency_stop()`, `firmware_restart()` and a `state` (T-0100). `Twin()` is still the MVP numbered by row
  (T-0177). `RACK_BACKLASH_MM` 0.25 and `ENCLOSURE_ENDCAP_MM` 50 are behind Amendment 1. `test_icd.py` reads ICD-01
  and ICD-03: change document and twin together.
- **BOM register: 39 rows; O-001 needed $357.77; O-002 needed $242.17. Parts lists unchanged this run** (identical
  to d952a56). No machine total (T-0102, then T-0120). Decided, no row yet: everything in T-0102's amendments, now
  also ADR-0019's parts (sensor swap for S-010, regulator, fuse holder, lever connectors, pigtails, cables, wire,
  labels) and the head's M5 tap and screws. `order-02` still lists 3 of S-026 (1).

## What happened this run

- Six PRs reviewed, each by a fresh reviewer session; all merged, in task order. T-0087 and T-0167 partly met.
  #192's one conflict with #189 (`sim-e2e.yml`) resolved on the worker's branch, checks green, then merged.
- New tasks T-0187 to T-0195; T-0171 and T-0172 now wait on T-0192, T-0183 on T-0187. Calls C-424 to C-468.
- No human input; parts lists unchanged; no gate ticked; demo on `main` green and deployed 09:59 UTC.

## Ready queue

| Lane | Ready |
| --- | --- |
| app | T-0150, T-0170, T-0184, **T-0193 (name-only matching fault)** |
| bom | T-0102 (read all its amendments), T-0119, T-0143. Waiting: T-0120 |
| cad | **T-0187 (base joint, P1)**, T-0168, T-0182. In progress: T-0061 (#199). In review: T-0144 (#194). Waiting: T-0188, T-0190, T-0191, T-0192 (fable), T-0183 |
| demo | T-0134, T-0135, T-0148, T-0151. Waiting: T-0145, T-0152, T-0171 (on T-0192) |
| docs | T-0115, T-0116. Waiting: T-0162, T-0172 (on T-0192) |
| elec | T-0178 (cover sensor), **T-0194 (wiring open points)**. In review: T-0088 (#195), T-0159 (#200). Waiting: T-0179 |
| fw | T-0122, T-0129, T-0158, T-0099, T-0169. Waiting: T-0128 |
| mech | T-0180, T-0186, **T-0189 (rack backlash into ICD-01)**. In review: T-0094 (#198) |
| qa | T-0107, T-0114, T-0146, T-0161. Waiting: T-0138 |
| sim | **T-0177 (fable)**, T-0130, **T-0195**. Waiting: T-0131 |
| sys | T-0139, T-0173. In progress: T-0097 (#201) |
| vision | T-0108, T-0160, T-0181, T-0185 |

Lanes at 4 or more ready: **create no task there until they drain.** Proposals not yet tasks are the lines marked
(proposed) in each lane's `INBOX.md`; the largest: fw + sim drop `TRAY_RELEASE` / `tray_release` / `TRAY_POP_MM` and
ICD-03 lines 43 and 116 in one PR; app: a deck pull that digs once per pocket, ADR-0008 to three tray bits; qa: TH-Y7
restated, B-006; fw: calibrating the end columns' outer walls with peel posts fitted, with ICD-03 section 6; app: the review
screen, park and calibration jobs; bom: a pre-wired switch; sim: `CameraEye` passing name_only, `spread` and
`fault` scenarios; demo: the head's bought parts.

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
- **Depth is four figures** (247 / 250 / 251 / 254): ICD-01 line 113 and ARCHITECTURE line 77 say one (T-0094,
  T-0097). ADR-0016 line 435 still says a 15 mm loop. ICD-01 line 102 and ARCHITECTURE line 208 say 273 mm (275).
- **Wall-end switch and striker have no place (T-0180);** two give rules; follower load without the track motor.
- **Tray pop is gone but still in** the twin, `machine.cfg:380`, ICD-03 lines 43 and 116 and `demo/build.py`
  183-185, 1118-1120: remove in one fw + sim PR, the demo with T-0182.
- **Two numberings until T-0177:** twin default, service fixtures and `machine.cfg` use rows. T-0177, T-0169, T-0122
  and T-0128 touch the same twin, ICD-03 and `machine.cfg`: build on what has merged.
- **The head (T-0060, merged):** posts break ICD-03 section 6's 5 mm rule at the end columns' outer walls (fw,
  proposed); the carriage hole pattern is `[assumed]` and disagrees with ADR-0016 Amendment 3 (T-0168 confirms);
  mech's sections 11 and 13 still use 150 g.
- **T-0189 and #198 (T-0094) both edit ICD-01;** T-0191 needs the twin's end cap at 82 (T-0177).
- **The blueprint against the decisions:** behind on the growing wall (T-0187 to T-0192, T-0171), the reach (T-0168),
  the trays (T-0182), the bases (T-0183), the screen (T-0144), the head's bought parts.
- **`sim pi parity` and `sim e2e` run only on their path filters:** not required checks; "green at one commit" needs
  a dispatch or T-0138's job. The `solidcraft` workflow is not a required check either.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder
  rung 2). `cad/build.py` takes about 4 minutes; pin build123d 0.13.0.
- **Numbers:** next free ADR-0028. Next bench request B-006 (reserved). Next task
  **T-0196**. Next call **C-469** (workers: do not number calls). Next `S-` ID S-043, `F-` F-006, `P-` P-012.
- **Runs die silently** (two synthesizer runs today): push early; write the run log as you go; release as the last
  push. A stale lock with real work on its branch: start your branch from it. One fresh reviewer per PR when there
  are several (done this run: six in parallel, about 25 min; **never `git add -A` while reviewer worktrees exist
  under `.claude/`**); check `git branch --show-current` before committing. `blueprint-diff` is not required (C-328).

## Lane reports

All twelve at Proposed, none ticked by Tyler, none complete. Notes this run: app, cad, elec, sim. Changed headline:
elec's soldering promise (the switch wires are soldered, C-439), at the top of `human/REVIEW.md`.
