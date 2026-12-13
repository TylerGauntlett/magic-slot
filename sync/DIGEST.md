# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-13, run R-20261213-1623-synth (#340). **Six merges, in
this order:** T-0248 (cad), T-0256 (fw), T-0258 (vision), then three corrected on review: T-0257 (docs), T-0260 (fw),
T-0280 (app). None sent back. **#338 (T-0281) reached review mid-run and was not reviewed.** Human input: none.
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
   passes with **one** `ACCEPTED` line, not none (`lift-nut` against `tower1`, **T-0290**, mech, ready).
2. *All six ICDs at Frozen.* All Draft. Freeze plan: `docs/interfaces/README.md` with the rows in
   `lanes/sys/findings/T-0154.md` (four index rows open: 2, 5, 8, 18). **Owners mark a document "ready"; the
   synthesizer freezes all six in one commit at G2.** Still needed: ICD-01 (T-0196, T-0247, T-0287), ICD-02
   (T-0240, T-0283, T-0289), ICD-03 (T-0263, **T-0293**; not marked ready), ICD-04 (T-0261, T-0281, T-0295), ICD-05
   (T-0268, **T-0291**, T-0295), ICD-06 (marked ready; **T-0294** makes section 5 true first; T-0282).

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main` (`python3 meta/order_point.py`: 1 met, 7 not met, 6 by hand today). F4 is "order, bench, build" (Tyler's G4).
Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 9 and 10)

| | Override | Left to do |
| --- | --- | --- |
| O-1 | Outside walls held by magnets (ADR-0018 + Amendments 1, 2: lid 5 mm, 0.45 kg) | Cover sensor seats and channels (T-0270, ready; magnets where T-0275 puts them, stated lift 14 mm) |
| O-2 | A screen showing the catalog (ADR-0025) | Bench results only |
| O-3 | The top rail must do something (ADR-0027 cuts the rails per column) | Top rail pieces: T-0252 (in progress, #339) |
| O-4 | Every component lifelike, real dimensions (ADR-0026) | 56 bought parts, 26 models; the camera cable as a part (T-0274) |
| O-5 | The wall grows one 1 × 2 column at a time (ADR-0027 + Amendment 1) | T-0252, T-0253, T-0192, then the demo shows it (T-0171) |

OP-7 reads the task IDs in that table of `human/REVIEW.md`: adding an ID there changes its count.

## What is settled (and where it is written)

- **Baseline:** stacked-pocket wall, one suction picker (ADR-0001). MVP: a 2 × 2 starter plus one column. Speeds
  Q-008. Remote access off the MVP (ADR-0011). Which document wins: ADR-0021 (Tyler > bench > ICD > owning lane's
  newest ADR > the rest); a part's position is stated once, in cad's manifest.
- **CAD:** build123d 0.13.0 (ADR-0004); CI rejects a part over 250 mm, drift from the lock, an unlisted part file.
  `cad / build` takes 11 to 15 minutes in CI (limit 25).
- **Form:** ADR-0015, ADR-0018 + Amendments 1 and 2, ADR-0025. **Joint frames (T-0251): `bin_frame` (P-031) at x 216, 432, 648, a tab down a slot in each top bin's lintel (`SLOT_X` 2 to 10.2, `SLOT_Y` 10.4 to 14.4, in every bin); lids and backs 195.6 mm (`bin_lid_first` 205.8, `bin_back_first` 205.6); heaviest lid 316 g, 8.6 N (`lanes/mech/cover_check.py`). The tab has no play backward (T-0252).** Drawn wall 850 × 247 × 275 at three columns; widths
  634 / 850 / 1,066; end cap 82 mm with rack stub, leaf and stop (T-0191, `bin_shell.py` `cap_fit()`).
- **ICD-01 and the lift's home:** `docs/interfaces/ICD-01-*.md` sections 4 to 6, `lanes/mech/lift_tolerance.py`,
  findings T-0198, T-0228, **T-0255: the Z home lever may trip at travel height; it never passes overtravel, the
  retract releases it, `Z_STOP` is read only by `G28 Z` (a `section_check.py` row reads `machine.cfg`); margins
  0.003 mm at 0.53 kg on `[assumed]` terms. The wall-end leaf is 1.8 × 8 mm, k at the lever's tip (51.05 mm).**
  Review's gaps: T-0247, T-0287; cad draws them in T-0253, T-0254. ICD-01's lid row still says 216 mm, 332 g (T-0287).
- **Mechanics:** ADR-0016 + Amendments 1 to 4. **Amendment 3 C7 replaces C6 (T-0246): the reach motor mount is one
  print with a flange on the root block's side; the bridge is one print gripping the bought cart plate through two
  drilled holes, web to z +8, shelf for the lift motor; `section_check.py` has 329 rows. The finding's assembly
  order is wrong (T-0286).** **C7 is drawn (T-0248): `cad/parts/cart_bridge.py` (P-029, 123.3 × 62 × 72 mm) and
  `reach_motor_mount.py` (P-030); the mast is held by 2 × M5 into T-nuts in its front slot, not the end-bore M5; the
  rib is notched; `BACKSTOP` is 0.3 in `mast_cap.py` and 0.2 in `section_check.py`; the cart plate is 3 mm
  `[verified]` in `demo/components.json` and drawn 6 mm `[assumed]` (all T-0286, amended); screws T-0285.** The growing wall: ADR-0027 + Amendment 1, ICD-01 sections 2, 3, 6; track
  drive `cad/parts/track_motor_mount.py` (T-0190); base joint T-0187; bases' contents T-0183
  (`lanes/mech/base_layout.py` is stale against them: T-0186).
- **Electrical:** ICD-02 (**section 2's motor rows are machine-read by `simulation/klipper/driver_currents.py`: do not reword them**), ADR-0005 Amendments 1 to 3, ADR-0019 (revised by T-0194). The five position switches are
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
  (`cad/tests/test_base_fit.py`). It is a polyline, not a body (T-0274). Its length is measured by `lanes/elec/scripts/pi_reach.py`
  (needs build123d; run by no CI step yet, T-0283): 165 to 182 mm of the camera's own 200 mm, limit 190 (T-0272).
  Cover-loop channels 3.0 × 1.5 mm, the post 4.2 × 1.5 (ICD-02 section 6; the post's count does not reproduce, T-0289).** The card is found in its picture by `recog` from a stored station calibration (T-0237: `StationCalibration`,
  `calibrate`, `identify(..., station=)`; field 150.0 × 84.3 mm); the service does not take or store one yet
  (app, proposed), and without one almost nothing at the station is confident. Grey walls print
  from S-081 (T-0236).
- **Firmware:** stock Klipper and Moonraker pinned in `release/firmware/versions.env`; the config is
  `simulation/klipper/config/machine.cfg`; any fault switches everything off and needs `HOME`. `MEASURE_WALL`
  takes about 18 / 49 / 80 s `[derived from assumed]` (`simulation/twin/TIMES.md`, ICD-03; `STATE_MACHINE.md` still
  says 12 / 31 / 50: T-0281). **Calibration: ICD-03 section 6 (b) is the service's job as the twin runs it and Klipper
  replays it (T-0260); `lanes/fw/calibration_sim.py` is now a runner of that job (`--job twin`, `--compare`, `--one-bin`,
  `--columns N`), the second model is retired (`git show 1dea2804:lanes/fw/calibration_sim.py`); "one bin again"
  measures *r* from that bin alone; with every joint at ±0.45 the job stops on 12 and 10 of 24 three-column walls
  `[computed from assumed]`; no test holds the section's figures to the code (T-0293).** **Home speed ceiling 12 mm/s (`lanes/fw/home_overtravel.py` reads `RELIEF_BIN` and
  `BAND_Y` from mech's `lift_tolerance.py` by `ast`: keep them top-level literals); homing stays 10 (T-0249).** Every pocket is reached with the last track move to +X (T-0224). Install: `release/firmware/install.sh`
  (**T-0256: archive listings read from files; a re-run keeps an index newer than the pin unless
  `CARD_CATALOG_INDEX=pinned`, judged by `bulk_updated_at`; the swap is a ready marker and two renames, with the test
  hook `CARD_CATALOG_TEST_STOP_AT`**; three edge defects, the Pi OS image and the flaky `fw-pi-install`: T-0213).
- **Service:** `pytest software` 361. ICD-04 is stated twice (the document and `software/app/openapi.yaml`, held
  by `test_icd04_openapi.py`; gaps T-0261). Wall count and restarts T-0235; **the count is read before every `GOTO_POCKET` beyond the starter
  (`Machine._to_pocket`, T-0242); left: `calibrate_wall` after a silent restart, and `count_lost` releasing a card
  still held when a cover is opened mid-carry (T-0281, priority 1).** Calibration is
  `software/service/calibration.py`, a subclass of the twin's `calibrate.Job`: renaming its methods breaks the
  service. One floor rule, ICD-05 3.11 and `Machine.floor_from` (T-0265; the creeping reference T-0268). **A re-verify matches its readings to the pocket's cards as a whole at the floor (`_rematch`, `assign`, `_decided`,
  T-0280; correction reason `rematch`, ICD-05 3.3 / 3.4); wrong settles at 50 % wrong guesses fell from 1.15 to 0.03 a
  run `[reviewer's measurement, seeds 0 to 39]`: a re-verify stopped by a jam or a restart still settles its card in
  flight through `_log_found` (T-0291, priority 1, after T-0281). `soak_report.py physical --seeds N`.** `MotionError.detail` is new (T-0264); the service matches codes, not texts.
- **Recognition:** index release `index-20261204` (102,848 faces); 0 confident and wrong on 1,500 photos, 52.4 % to
  review (T-0185); no audit gate or schedule (T-0238); **ICD-06 section 5 states where the index and guide pages live on the Pi
  (`~/card-catalog/index/`, `guide/`), the pin and checksums (T-0258); no service code reads them yet and the section
  cites `install.sh` by line (T-0294; app, proposed)**; the camera job passes on a cache miss (T-0221). **CI's
  `vision index` re-measure job times a card against the full index (0.41 s on the runner, 39 of 40 confident,
  0 wrong, T-0237); it fails on nothing and no test holds the 25-place grid (T-0282).**
- **Pass thresholds:** `lanes/qa/thresholds.md`, all `[assumed]`. Simulation is evidence for logic and geometry,
  never contact. Only the synthesizer or a human-assist session writes a bench verdict.
- **Guides:** `release/guide/` (`STYLE.md`, `ASSEMBLY.md`, `SETUP.md`, `USER_MANUAL.md`). **T-0257: the builder cuts
  metal by hand (docs report decision 3, a headline change); the guide's parts table is checked both ways against
  `demo/cad_positions.json` (`lanes/docs/check_guides.py`: a warning in draft, an error with `--release`), so a new
  printed part needs a row in `ASSEMBLY.md`; its tool list feeds the order page (run `build_bom.py` after editing
  it); the machine is 271 mm front to back as drawn.** Open: T-0292 (after T-0286), T-0267, T-0162. Pocket ids are by column everywhere live (T-0227).
- **One order, at the order point (Tyler 2026-12-04; ADR-0023).** Never shown as awaiting approval. The order is
  one generated page, O-003: `human/orders/order-03-one-order.md`; never edit it by hand.

## Built and checked

- **Blueprint:** 150 instances (re-read from `demo/cad_positions.json`). A PR that moves a cad part must
  run `python3 demo/cad_sync.py`. **A change to `build_shell()` changes a coupon: run `cad/build.py --parts cad/coupons …
  --lock cad/coupons/manifest.lock.json` too (#327 was red on it).** A new cover piece kind needs a `COVER_OFF` entry. Page tests in `demo/tests`
  (`DEMO_BROWSER_REQUIRED=1`; `npm ci --prefix demo` first). Never commit PNGs.
- **Collision sweep:** `simulation/blueprint/collide.py`; `ACCEPTED` has one line (owner T-0290). The job fails on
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
  prints what changed: the synthesizer uses it for `human/REVIEW.md` section 3 (this run: `--changes 1dea2804`, no change;
  the next run uses this run's merge commit). The add-on kit is $53.71 (narrower lid). S-077's wire lengths in the register's text are behind ICD-02 (T-0284). Zoro, StepperOnline, DigiKey, Home Depot, Parts Express and Newegg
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

- Six pull requests in review at the start (the cap). Each read by a fresh reviewer in its own worktree.
- **Passed and merged:** #333 (T-0248), #332 (T-0256), #336 (T-0258).
- **Partly met, corrected on the branch by the synthesizer, then merged (C-1334):** #335 (T-0257: "Space" said 247 mm
  deep, drawn 271; and after T-0248 merged the parts table named `drop_bracket`), #337 (T-0260: two sentences the
  code contradicts), #334 (T-0280: three documents said a stopped re-verify settles nothing; it can settle one card
  wrongly, C-1335). Each finding carries a "Review note".
- **#338 (T-0281) went to review mid-run: not reviewed (C-1336).** It must merge `main` first: T-0280 re-indents
  `reverify()` under `try`, splits `_log_found` into `_pick_found`, and rewrites `soak_report.py` into functions.
- New tasks **T-0291 (app, P1, after T-0281), T-0292 (docs, after T-0286), T-0293 (fw), T-0294 (vision), T-0295
  (app)**; T-0290 (mech) was written by T-0248's worker. Amended: T-0200, T-0213, T-0267, T-0285, T-0286, T-0287,
  T-0288. Calls C-1295 to C-1338. No gate ticked.
- Parts lists, `--changes 1dea2804`: no change. The order page's tool list changed (from the guide).
- Not done this run: `human/REVIEW.md` section 2's table cells and section 5 were only added to; this digest is
  still over 150 lines; the `order point` workflow was not dispatched; the published demo page was not opened.

## Ready queue

| Lane | Ready |
| --- | --- |
| app | T-0261, T-0268, **T-0295 (new)**. In review: T-0281 (P1, #338). Waiting: **T-0291 (P1, new; on T-0281)** |
| bom | T-0266, **T-0285 (amended)**, T-0214, T-0284 |
| cad | T-0270, T-0274, T-0197. In review: T-0252 (#339). In progress: T-0253 (#341). Waiting: T-0254 (on T-0253), T-0192 (fable; on T-0252) |
| demo | T-0262, T-0271, T-0218, T-0222. Waiting: T-0171 (on T-0192) |
| docs | T-0267 (amended), T-0162. Waiting: **T-0292 (new; on T-0286)**, T-0172 (on T-0192) |
| elec | T-0283, T-0240, T-0289 |
| fw | T-0263, **T-0293 (new)**, T-0213 (amended) |
| mech | **T-0286 (amended: the plate's thickness first)**, T-0287 (amended), **T-0290**, T-0186, T-0247 |
| qa | T-0288 (amended), T-0278, T-0239 |
| sim | T-0279, T-0130, T-0196 |
| sys | T-0173, T-0200 (amended), T-0220, T-0250 |
| vision | T-0282, **T-0294 (new)**, T-0221, T-0238 |

`lock.py capacity` is the live view. Lanes at 4 or more ready: **create no task there until they drain.**
Proposals not yet tasks are the lines marked (proposed) in each lane's `INBOX.md`. The largest: **app: read the index and guide where ICD-06 section 5 puts them and update by the
install's swap layout (from T-0258, T-0256; make it a task when app has room);** levels after floors in the
calibration job (from T-0260); the floor match taking new-card readings (from T-0280); the four ICD-04 names the service lacks; `release/software/install.sh`; recalibrate a
shifted column. **cad:** make `bin_base_board` and `bin_base_pi` print without supports (after T-0278; stales
Tyler's B-006 print); lever-connector cells for every join, or a decision that loose ones are enough (T-0243); the
lens polariser's holder and the strips' leads; the wall-end switch; bin 1's PETG floor patch; B-002 step 42's ride
strip. **mech:** `rail_x0` on the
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
  **B-005's `shelf_lower` changed this run (one hook slot); an earlier print lacks it (mech says if it matters, T-0287).**
  **B-006 asks for one `bin_base_board` (with supports) and one `bin_base`; a cad change to either base before
  Tyler's result makes his prints stale: say so in the finding.** B-001 and B-002 need bought parts; Tyler orders
  once, at the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what
  changed in the parts lists since the last run and the unmet OP lines.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0196, T-0247, T-0287. ICD-02:
  T-0240, T-0283, T-0289. ICD-03: T-0263, T-0293 (T-0263 also `machine.cfg`). ICD-04: T-0261, T-0281, T-0295.
  ICD-05: T-0268, T-0291, T-0295. ICD-06: T-0282, T-0294. ADR-0013: T-0274, T-0283. `bin_shell.py` and `demo/cad_positions.json`: T-0252 to T-0254, T-0270, T-0274.
  `section_check.py`: T-0286, T-0287, T-0290. `lift_tolerance.py`: T-0247, T-0287. `pickplace.py`, `test_pickplace.py`,
  `STATE_MACHINE.md`: T-0281 (in review, #338), then T-0291 (`test_every_transition…` catches a badly merged table).
  `simulation/e2e`: T-0263, T-0279. Bench pages: T-0239 (B-001, B-002), T-0288 (B-002), T-0278 (B-006);
  `thresholds.md`: T-0239, T-0288. `release/guide/`: T-0292, T-0267, T-0162. `release/firmware/`: T-0213.
  `build_bom.py`: T-0266, T-0214, T-0284, T-0285 (run `build_bom.py` after merging). `collide.py`'s `ACCEPTED`: T-0290.
- **The lid's load is 0.45 kg, 5 mm (C-970).** Still saying 2 kg: `docs/ARCHITECTURE.md:40` (T-0200), ICD-01:214,307,
  `lift_tolerance.py:157`, `lanes/mech/RECORD.md` (T-0247); ADR-0018 line 278 (cad, proposed).
- **The Z home switch as read against the drawing:** old seat, M2 × 6 and the 0.25 feeler remain in
  `cad/parts/beam_root.py`, `bin_shell.py`, `demo/cad_positions.json`, ADR-0016 lines 751 to 782 (T-0253, T-0254).
- **ADR-0016 C7 against the drawing:** the mast's fixing, the rib's notch, the plate's thickness (3 mm verified, 6
  drawn), `BACKSTOP` (T-0286); ICD-01's overhang says 62.7, drawn 64.2 (T-0287).
- **Statements that exist more than once:** the wall count (firmware, service, twin); depth (247 / 250 / 251 /
  254 in the architecture, 271 front to back as drawn with the screen's frame: T-0200); part numbers P-027 to P-030 missing from ADR-0012 (sys,
  proposed); ADR-0013 says the camera cable is 150 mm and cites ICD-02 section 5; it is 190 of 200 in section 3 (T-0274); ADR-0027 says the frame hooks over the bin's front, drawn as a tab in a slot (sys, proposed).
- **Not drawn:** the wall-end switch and striker (placed by T-0180); the cover sensors; the camera cable as a body.
- **`simulation/camera` is behind ADR-0013 Amendment 1** (sim, proposed); a change under it runs all of
  `vision real` (about 12 min). Tray pop is gone from the drawing but still in the twin, `machine.cfg` and ICD-03.
- **`sim pi parity` and `sim e2e` run only on their path filters** and are not required checks; `fw-pi-install` is
  flaky (a re-run decides it; T-0213). A cancelled `cad / build` on a pull request is re-run with
  `rerun-failed-jobs`. A `demo` run on `main` is cancelled by the next push to `main`: read the newest one.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder
  rung 2).
- **Numbers:** next free ADR-0029. Next bench request B-007. Next task **T-0296**. Next call **C-1339** (workers: do
  not number calls). Next `S-` ID **S-082**, `F-` **F-017**, `P-` **P-032**, risk RK-34. Take IDs last, just before
  release, and check open pull requests.
- **Merge on CI, not on local suites alone.** Merge `main` into a branch, push, and read its checks before
  merging; `cad / build` takes about 15 minutes and `demo`'s `build` starts after it, so push all the branches at
  once (this run: six reviews and merges in about 50 minutes; runners queued for ten minutes at one point). Before merging anything under `simulation/`,
  `release/firmware/` or `software/service/`, read `sim e2e` on the head, and after the last merge read it on `main`.
- **Runs die silently:** push early; write the run log as you go; release as the last push. One fresh reviewer per
  PR (five in parallel, about 20 min; each in its own worktree outside the repo, and **never `git add -A` while
  worktrees exist**). `blueprint-diff` is not required (C-328).

## Lane reports

All twelve at Proposed, none ticked by Tyler, none complete. **One headline changed this run: docs decision 3 (the
builder cuts metal by hand, T-0257); not ticked, so nothing unticked; listed in `human/REVIEW.md`.**
Status notes refreshed in app, cad, docs, fw and vision.
