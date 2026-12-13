# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-13, run R-20261213-0755-synth (#326). **Six merges, in
this order:** T-0237 (vision), T-0276 (qa), T-0241 (app, partly met), T-0243 (elec), T-0242 (app, partly met),
T-0275 (elec). None sent back. Human input: none (no bench result, no override, no tick).
**Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-1213).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* `sim e2e` is green on
   `main`. `simulation/e2e`: 139 tests at two, three and four columns; real Klipper v0.14.0 replays 135 streams,
   `KNOWN` empty, and compares refusal texts since T-0264. `COVERAGE.md`: 83 of 103 items. "At one commit" was
   shown once (`order point` run 48686220295 at bb880b3, T-0225); not re-run since. Left: two `GOTO_POCKET` cases
   differ between twin and firmware (T-0279); `E_REACH_LIMIT` is a Klipper-only test (sim, proposed); the sweep
   passes with **one** `ACCEPTED` line, not none (`lift-nut` against `tower1`, T-0248, which waits on T-0246).
2. *All six ICDs at Frozen.* All Draft. Freeze plan: `docs/interfaces/README.md` with the rows in
   `lanes/sys/findings/T-0154.md` (four index rows open: 2, 5, 8, 18). **Owners mark a document "ready"; the
   synthesizer freezes all six in one commit at G2.** Still needed: ICD-01 (T-0196, T-0247, T-0255), ICD-02
   (T-0240, T-0272, T-0283), ICD-03 (T-0249 running, T-0260, T-0263), ICD-04 (T-0261, T-0281), ICD-05 (T-0268,
   T-0280), ICD-06 (still marked ready by vision after T-0237, which also added the missing change-log lines;
   T-0258, T-0282).

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main` (`python3 meta/order_point.py`: 1 met, 7 not met, 6 by hand today). F4 is "order, bench, build" (Tyler's G4).
Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 9 and 10)

| | Override | Left to do |
| --- | --- | --- |
| O-1 | Outside walls held by magnets (ADR-0018 + Amendments 1, 2: lid 5 mm, 0.45 kg) | Cover sensor seats (T-0270, ready; magnets where T-0275 puts them, stated lift 14 mm); one-column lids between joint frames (T-0251) |
| O-2 | A screen showing the catalog (ADR-0025) | Bench results only |
| O-3 | The top rail must do something (ADR-0027 cuts the rails per column) | Top rail pieces: T-0251 then T-0252 |
| O-4 | Every component lifelike, real dimensions (ADR-0026) | 56 bought parts, 26 models; the camera cable as a part (T-0274) |
| O-5 | The wall grows one 1 × 2 column at a time (ADR-0027 + Amendment 1) | T-0251, T-0252, T-0253, T-0192, then the demo shows it (T-0171) |

OP-7 reads the task IDs in that table of `human/REVIEW.md`: adding an ID there changes its count.

## What is settled (and where it is written)

- **Baseline:** stacked-pocket wall, one suction picker (ADR-0001). MVP: a 2 × 2 starter plus one column. Speeds
  Q-008. Remote access off the MVP (ADR-0011). Which document wins: ADR-0021 (Tyler > bench > ICD > owning lane's
  newest ADR > the rest); a part's position is stated once, in cad's manifest.
- **CAD:** build123d 0.13.0 (ADR-0004); CI rejects a part over 250 mm, drift from the lock, an unlisted part file.
  `cad / build` takes 11 to 15 minutes in CI (limit 25).
- **Form:** ADR-0015, ADR-0018 + Amendments 1 and 2, ADR-0025. Drawn wall 850 × 247 × 275 at three columns; widths
  634 / 850 / 1,066; end cap 82 mm with rack stub, leaf and stop (T-0191, `bin_shell.py` `cap_fit()`).
- **ICD-01 and the lift's home:** `docs/interfaces/ICD-01-*.md` sections 4 to 6, `lanes/mech/lift_tolerance.py`,
  findings T-0198, T-0228. Review's gaps: T-0247, T-0255; cad draws them in T-0253, T-0254.
- **Mechanics:** ADR-0016 + Amendments 1 to 4 (Amendment 3 C6 is the reach as drawn, T-0203); fixings T-0202; what
  review left T-0246, then cad T-0248. The growing wall: ADR-0027 + Amendment 1, ICD-01 sections 2, 3, 6; track
  drive `cad/parts/track_motor_mount.py` (T-0190); base joint T-0187; bases' contents T-0183
  (`lanes/mech/base_layout.py` is stale against them: T-0186).
- **Electrical:** ICD-02, ADR-0005 Amendments 1 to 3, ADR-0019 (revised by T-0194). The five position switches are
  normally closed, `^PIN` with no `!` (T-0244). Pin file held to ICD-02 by `check_pins.py`. Driver currents
  `driver_currents.py` (T-0201). **The cover loop (ICD-02 section 6, T-0275): `lanes/elec/scripts/cover_sensor.py`
  reads `bin_shell.py`'s constants and runs in CI's `cad` workflow (`--test`); the lids' sensing magnets sit 3.0 mm
  from the reed, 3.9 mm deep, and the lift that opens every reed is stated as 14 mm, not 10 `[model, not bench]`;
  it rests on the actuator's assumed 0.25 T (T-0283). ICD-02 section 7 names cad's constants; `cable_runs.py`
  parses `bin_shell.py` by `ast` and nothing runs it or `pi_reach.py` (T-0283). Report decision 3: solder at the
  bench only, about 64 joints (T-0243).**
- **Photo station:** ADR-0013 Amendment 1 **and Amendment 2 (T-0269)**, ICD-06 sections 1 and 1a,
  `cad/parts/photo_station.py`. Camera on 18.45 mm bosses, lens at Z 30.0. **The camera cable runs on bay 1's floor
  top to `CAM_SLOT` at y 115 to 118 (`cable_route()`); the floor is whole behind y 128
  (`cad/tests/test_base_fit.py`). It is a polyline, not a body, with no tagged bend limit (T-0274); elec measures
  its length (T-0272).** The card is found in its picture by `recog` from a stored station calibration (T-0237: `StationCalibration`,
  `calibrate`, `identify(..., station=)`; field 150.0 × 84.3 mm); the service does not take or store one yet
  (app, proposed), and without one almost nothing at the station is confident. Grey walls print
  from S-081 (T-0236).
- **Firmware:** stock Klipper and Moonraker pinned in `release/firmware/versions.env`; the config is
  `simulation/klipper/config/machine.cfg`; any fault switches everything off and needs `HOME`. `MEASURE_WALL`
  takes about 18 / 49 / 80 s `[derived from assumed]` (`simulation/twin/TIMES.md`; ICD-03 still says 12 / 31 / 50:
  T-0249). Every pocket is reached with the last track move to +X (T-0224). Install: `release/firmware/install.sh`
  (review defects T-0256; Pi OS image and the flaky `fw-pi-install` T-0213).
- **Service:** `pytest software` 351. ICD-04 is stated twice (the document and `software/app/openapi.yaml`, held
  by `test_icd04_openapi.py`; gaps T-0261). Wall count and restarts T-0235; **the count is read before every `GOTO_POCKET` beyond the starter
  (`Machine._to_pocket`, T-0242); left: `calibrate_wall` after a silent restart, and `count_lost` releasing a card
  still held when a cover is opened mid-carry (T-0281, priority 1).** Calibration is
  `software/service/calibration.py`, a subclass of the twin's `calibrate.Job`: renaming its methods breaks the
  service. One floor rule, ICD-05 3.11 and `Machine.floor_from` (T-0265; the creeping reference T-0268). **An exact
  reading takes an exact card first (`_passes`, T-0241); the physical soak still settles about 1.15 cards a run
  wrongly at 50 % wrong guesses `[reviewer's measurement]` and `STATE_MACHINE.md` section 9 denies it (T-0280,
  priority 1).** `MotionError.detail` is new (T-0264); the service matches codes, not texts.
- **Recognition:** index release `index-20261204` (102,848 faces); 0 confident and wrong on 1,500 photos, 52.4 % to
  review (T-0185); no audit gate or schedule (T-0238); the camera job passes on a cache miss (T-0221). **CI's
  `vision index` re-measure job times a card against the full index (0.41 s on the runner, 39 of 40 confident,
  0 wrong, T-0237); it fails on nothing and no test holds the 25-place grid (T-0282).**
- **Pass thresholds:** `lanes/qa/thresholds.md`, all `[assumed]`. Simulation is evidence for logic and geometry,
  never contact. Only the synthesizer or a human-assist session writes a bench verdict.
- **Guides:** `release/guide/` (`STYLE.md`, `ASSEMBLY.md` 23 steps, `SETUP.md`, `USER_MANUAL.md`). Open: T-0257
  (amended three times), T-0267, T-0162. Pocket ids are by column everywhere live (T-0227).
- **One order, at the order point (Tyler 2026-12-04; ADR-0023).** Never shown as awaiting approval. The order is
  one generated page, O-003: `human/orders/order-03-one-order.md`; never edit it by hand.

## Built and checked

- **Blueprint:** 147 instances of 78 parts (re-read from `demo/blueprint.json`). A PR that moves a cad part must
  run `python3 demo/cad_sync.py`. A new cover piece kind needs a `COVER_OFF` entry. Page tests in `demo/tests`
  (`DEMO_BROWSER_REQUIRED=1`; `npm ci --prefix demo` first). Never commit PNGs.
- **Collision sweep:** `simulation/blueprint/collide.py`; `ACCEPTED` has one line (owner T-0248). The job fails on
  any other conflict AND on a listed one that stops happening. Wires and tubes are not swept; a riding component
  left out of `moving()` fails no test (T-0222). `demo/cad_positions.json` lists four false station conflicts (T-0271).
- **End-to-end suite:** workflow `sim e2e` builds Klipper; `replay.py` patches `GCodeDispatch._respond_error` and
  `gcode_button` at run time and compares each refusal's text from a `; text:` comment (T-0264). Every stream
  starts `HOME` then `MEASURE_WALL`. A new firmware parameter must be read as `params.X` in its macro.
  **`simulation/e2e/COVERAGE.md` is generated: after merging `main` run `python3 simulation/e2e/coverage.py`.**
  `pytest simulation/klipper`: 59 tests, about 4.5 min locally with a Klipper build.
- **Twin:** 798 pass. `Twin.wall_columns` is 0 until `measure_wall` and after a restart or a wall change; a bare
  `Twin` driven past column 5 must `home()` then `measure_wall()`. `SET_POCKET_OFFSET` and `CAL_TOUCH` answer as
  the firmware does before a count (T-0264). Calibration pins in `simulation/twin/test_calibration.py` (0.706,
  1.021; station touch pair 0.085 / 0.090 `[computed from assumed]`); a twin change that shifts the random stream
  can trip a pin (move the pair). `SWEEPS` moved to `simulation/twin/sweeps.py`. `test_icd.py` reads ICD-01 and
  ICD-03: change document and twin together. `ENCLOSURE_ENDCAP_MM` 50 is behind the drawn 82 (sim, proposed, after
  mech).
- **BOM register: 91 rows** (T-0236: S-081). A new bought row needs `order: O-003`, a `SPARES` entry in
  `build_bom.py` and a drawn part or an exclusion in `demo/components.json`, **and a line in
  `lanes/bom/price_urls.txt`**; then `python3 lanes/bom/build_bom.py` regenerates the order page (`--check` in the
  `bom` workflow fails on drift). O-003: 88 lines, 31 sellers, $1,306.95 needed, $141.70 optional, $1,454.51 all
  lines; machine total $1,251.92 for 77 rows; bench subset 41 lines, $759.31; 3 lines `UNPRICED`. `--changes <ref>`
  prints what changed: the synthesizer uses it for `human/REVIEW.md` section 3 (this run: `--changes bed365fb`, no change;
  the next run uses this run's merge commit). S-077's wire lengths in the register's text are behind ICD-02 (T-0284). Zoro, StepperOnline, DigiKey, Home Depot, Parts Express and Newegg
  refuse the CI reader.
- **Order point:** `python3 meta/order_point.py`; the `order point` workflow (dispatch only) runs nine gate
  workflows at one commit. **Keep `workflow_dispatch:` in `board`, `demo`, `sim-twin`, `sim-klipper`, `sim-e2e`,
  `service`, `vision-real`, `fw-board`, `fw-pi-install`.** OP-6 stays unmet while `ACCEPTED` is not empty.
- **Trigger paths:** `lanes/sys/check_trigger_paths.py` runs in `board`: a test that reads a file outside its
  workflow's `paths` fails the pull request (gaps: T-0250).
- **`release checks`** (every pull request, not yet required: T-0220): fails on more than 16 `[assumed]` tags under
  `release/` (at 16), an old pocket id, or a task at review or done without a finding and a run log named by
  `claimed_by`. **Keep `claimed_by` when a task goes to done.**
- **`lanes/qa/overhang_scan.py` (T-0273):** builds a part from source and lists overhangs (about 25 s a part).
  `bin_base_board` and `bin_base_pi` need supports as drawn; `bin_base` does not. B-006 carries the recipe
  (tree(manual), three named faces, T-0276). T-0278 runs it on every piece.
- **The lock (ADR-0028):** a STALE lock holds nothing; `lock-sweep.yml` relabels it `orphaned` every 30 min;
  `pick` offers `resume=#N`; runs checkpoint, keep a Resume block and park at 90 min; a task orphaned twice is
  split. `pick` refuses at the review cap (6).

## What happened this run

- Six pull requests in review (the review cap). Each read by a fresh reviewer in its own worktree; all six heads
  already held `main`. **All merged:** #316 (T-0237), #321 (T-0276), #317 (T-0241), #322 (T-0243), #323 (T-0242),
  #320 (T-0275). `main` was merged again into #323 and #320 (they share files with #317 and #322), their suites
  run locally and their checks read before merging (C-1254).
- **#317 partly met (C-1250):** the tie is closed; the soak's wrong settles and the sentence denying them: T-0280.
- **#323 partly met (C-1251):** both reviewed cases fixed; `calibrate_wall`, an untested branch and a held card
  released on a cover loop: T-0281.
- **#320:** the title's 10 mm could not be shown; the worker stated 14 mm and moved the lids' magnets, as its
  third criterion allows. Review re-did the worst corner independently. T-0270 is ready.
- **#316, #322, #321:** passed; small points in T-0282, T-0283, T-0278.
- New tasks **T-0280, T-0281 (app, P1), T-0282 (vision), T-0283 (elec), T-0284 (bom)**. Amended: T-0239, T-0257,
  T-0270, T-0277, T-0278. Calls C-1215 to C-1254. No gate ticked.
- Parts lists, `--changes bed365fb`: no change.
- **Five pull requests reached review during this run and were left unread for the next one (C-1255):** #324
  (T-0246, mech), #325 (T-0249, fw), #327 (T-0251, cad), #328 (T-0277, qa), #329 (T-0255, mech). **#328 was
  claimed before this run amended T-0277** (TH-V2 and B-002 step 43 to ICD-02's 14 mm): if #328 does not cover the
  amendment, merge it on its own criteria and make the amendment a new qa task. #329 was claimed before the mech
  inbox line from T-0276 (which point the leaf's stiffness is taken at): check whether it answers it. #327 was
  claimed before T-0270's amendment: T-0270's seats must survive the narrowed lids.
- Not done this run: `human/REVIEW.md` section 5 only added to (sys, proposed); the published demo page was not
  opened; the `order point` workflow was not dispatched; this digest is still over 150 lines.

## Ready queue

| Lane | Ready |
| --- | --- |
| app | **T-0280 (P1)**, **T-0281 (P1)**, T-0261, T-0268 |
| bom | T-0266 (amended three times), T-0214, **T-0284** |
| cad | T-0251 (in review, #327), **T-0270 (ready now)**, T-0274, T-0197. Waiting: T-0252 and T-0253 (on T-0251), T-0254 (on T-0253), T-0192 (fable; on T-0251, T-0252), T-0248 (on T-0246) |
| demo | T-0262, T-0271, T-0218, T-0222. Waiting: T-0171 (on T-0192) |
| docs | T-0257 (amended four times), T-0267, T-0162. Waiting: T-0172 (on T-0192) |
| elec | T-0272, **T-0283**, T-0240 |
| fw | T-0249 (in review, #325), T-0256, T-0263, T-0213. Waiting: T-0260 (on T-0249) |
| mech | T-0246 (in review, #324), T-0255 (in review, #329), T-0186, T-0247 |
| qa | T-0277 (in review, #328; see below), T-0278 (amended), T-0239 (amended) |
| sim | T-0279, T-0130, T-0196 |
| sys | T-0173, T-0200, T-0220, T-0250 |
| vision | T-0258, **T-0282**, T-0221, T-0238 |

`lock.py capacity` is the live view. Lanes at 4 or more ready: **create no task there until they drain.**
Proposals not yet tasks are the lines marked (proposed) in each lane's `INBOX.md`. The largest: **app: take, store
and retake vision's station calibration and refuse to file at the station without one (from T-0237; make it a task
as soon as app drains);** the four ICD-04 names the service lacks; `release/software/install.sh`; recalibrate a
shifted column. **cad:** make `bin_base_board` and `bin_base_pi` print without supports (after T-0278; stales
Tyler's B-006 print); lever-connector cells for every join, or a decision that loose ones are enough (T-0243); the
lens polariser's holder and the strips' leads; the wall-end switch; bin 1's PETG floor patch; B-002 step 42's ride
strip. **mech:** which point finding T-0180's leaf stiffness is taken at (T-0276; with T-0255); `rail_x0` on the
tower datum; the track mesh's contact ratio (0.82 at the far tolerance). **sim:** the twin's cap to 82; a
broken-switch-wire fault; the synthetic camera at the decided station (`synth.station_photo` is a model to
borrow). **elec:** re-place the lids' magnets from B-002 step 43's measured gaps (after the bench). **fw:** whether
`GOTO_POCKET` should refuse the station ids; `rig.cfg` for B-002; `firmware.bin` as a pinned release asset.
**qa:** a first-build step lifting each real cover; a B-001 row for the camera cable's fold; widen release check 6.
**vision:** whether the pale cable on bay 1's floor is blackened or covered; hash fewer places first (only if the
Pi is slow). **demo:** publish the guide pages; the head's bought parts. **docs:** a "calibrate the camera" setup
step (after app). **sys:** shorten `human/REVIEW.md` section 5 into a file; whether `[derived: …]` and
`[verified in repo: …]` join the allowed evidence tags; drop two cad paths from `service.yml`.

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003, B-004, B-005 and B-006 Part A** (B-001 to B-006 all `Status: requested`).
  **B-006 asks for one `bin_base_board` (with supports) and one `bin_base`; a cad change to either base before
  Tyler's result makes his prints stale: say so in the finding.** B-001 and B-002 need bought parts; Tyler orders
  once, at the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what
  changed in the parts lists since the last run and the unmet OP lines.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0196, T-0247, T-0255. ICD-02:
  T-0240, T-0272, T-0283. ICD-03: T-0249, T-0260, T-0263 (T-0263 also `machine.cfg`). ICD-04: T-0261, T-0281.
  ICD-05: T-0268, T-0280. ICD-06: T-0258, T-0282. ADR-0013: T-0272, T-0274, T-0283. `bin_shell.py` and `demo/cad_positions.json`: T-0251 to T-0254, T-0270, T-0274.
  `section_check.py`: T-0246, T-0254, T-0255. `lift_tolerance.py`: T-0247, T-0255. `pickplace.py`, `test_pickplace.py`,
  `STATE_MACHINE.md`: T-0280, T-0281 (other functions; `test_every_transition…` catches a badly merged table).
  `simulation/e2e`: T-0263, T-0279. Bench pages: T-0239 (B-001, B-002), T-0277 (B-002), T-0278 (B-006);
  `thresholds.md`: T-0239, T-0277. `release/guide/`: T-0257, T-0267, T-0162. `release/firmware/`: T-0213, T-0256.
  `build_bom.py`: T-0266, T-0214, T-0284 (run `build_bom.py` after merging). `collide.py`'s `ACCEPTED`: T-0248.
- **The lid's load is 0.45 kg, 5 mm (C-970).** Still saying 2 kg: `docs/ARCHITECTURE.md:40` (T-0200), ICD-01:190,283,
  `lift_tolerance.py:157`, `lanes/mech/RECORD.md:183,264` (T-0247), ADR-0018 lines 220, 251 (T-0251).
- **The Z home switch as read against the drawing:** old seat, M2 × 6 and the 0.25 feeler remain in
  `cad/parts/beam_root.py`, `bin_shell.py`, `demo/cad_positions.json`, ADR-0016 lines 751 to 782 (T-0253, T-0254).
- **ADR-0016 C6 against the drawing:** `retriever_envelope.py`, `mast_cap.py:36`, `demo/components.json` show the
  old cart plate and drop bracket (T-0246 then T-0248).
- **Statements that exist more than once:** calibration (ICD-03 section 6 (b) cannot run; the twin's
  `calibrate.py` is the one to write up: T-0260); the wall count (firmware, service, twin); depth (247 / 250 / 251 /
  254, and 268 at the tower with the screen: T-0200); part numbers P-027 to P-030 missing from ADR-0012 (sys,
  proposed); ADR-0013:299 and `pi_reach.py:40` cite different ICD-02 sections (T-0272, T-0274).
- **Not drawn:** the wall-end switch and striker (placed by T-0180); the cover sensors; the camera cable as a body.
- **`simulation/camera` is behind ADR-0013 Amendment 1** (sim, proposed); a change under it runs all of
  `vision real` (about 12 min). Tray pop is gone from the drawing but still in the twin, `machine.cfg` and ICD-03.
- **`sim pi parity` and `sim e2e` run only on their path filters** and are not required checks; `fw-pi-install` is
  flaky (a re-run decides it; T-0213). A cancelled `cad / build` on a pull request is re-run with
  `rerun-failed-jobs`. A `demo` run on `main` is cancelled by the next push to `main`: read the newest one.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder
  rung 2).
- **Numbers:** next free ADR-0029. Next bench request B-007. Next task **T-0285**. Next call **C-1256** (workers: do
  not number calls). Next `S-` ID **S-082**, `F-` **F-017**, `P-` **P-031**, risk RK-34. Take IDs last, just before
  release, and check open pull requests.
- **Merge on CI, not on local suites alone.** Merge `main` into a branch, push, and read its checks before
  merging; `cad / build` takes about 15 minutes and `demo`'s `build` starts after it, so push all the branches at
  once (this run: six reviews and merges in about 50 minutes; runners queued for ten minutes at one point). Before merging anything under `simulation/`,
  `release/firmware/` or `software/service/`, read `sim e2e` on the head, and after the last merge read it on `main`.
- **Runs die silently:** push early; write the run log as you go; release as the last push. One fresh reviewer per
  PR (five in parallel, about 20 min; each in its own worktree outside the repo, and **never `git add -A` while
  worktrees exist**). `blueprint-diff` is not required (C-328).

## Lane reports

All twelve at Proposed, none ticked by Tyler, none complete. **elec's headline decision 3 was reworded to what
ADR-0019 decides (T-0243); not ticked, so nothing unticked; listed in `human/REVIEW.md` sections 0, 2 and 6.**
Status notes refreshed in app, elec, qa and vision.
