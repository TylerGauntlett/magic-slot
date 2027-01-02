# Reference: what is settled and what is built

Kept by the synthesizer (ADR-0029); moved out of `sync/DIGEST.md` so a cold session does not read it whole.
**Read only the bullets for your lane and the files your task names** — e.g. `grep -n -A6 '^\- \*\*Firmware' sync/REFERENCE.md`.
Figures live in the files named here; read the file, do not copy from this page.

## What is settled (and where it is written)

- **Baseline:** stacked-pocket wall, one suction picker (ADR-0001). MVP: a 2 × 2 starter plus one column. Speeds
  Q-008. Remote access off the MVP (ADR-0011). Which document wins: ADR-0021 (Tyler > bench > ICD > owning lane's
  newest ADR > the rest); a part's position is stated once, in cad's manifest.
- **CAD:** build123d 0.13.0 (ADR-0004); CI rejects a part over 250 mm, drift from the lock, an unlisted part file.
  `cad / build` has a 50 min limit and runs `pytest cad/tests` on four workers, each file whole (T-0307, T-0577; since T-0598 the job builds the machine once with `cad/build.py --keep-solids` and every test reads it through the fixtures `machine` or `export` of `cad/tests/conftest.py`, never `assembly.build()`; only `test_export_is_reproducible` builds again; times in `lanes/cad/findings/T-0316.md`; in CI `test_build.py` reads the job's own `cad/out` and a test that needs a full build uses the module's shared builds, T-0316): a new test must not write to a path another test file uses. **The eight cover reeds, their magnets and the loop's channels are drawn (T-0270; `cad/tests/test_cover_sensors.py`); the back reeds' holder is not (T-0308), nor the channels in the bases (T-0309, after B-006).** **The wall as units (T-0192):** every instance has a `unit` (starter, add-on, cap); `unit_errors()` in `--check` holds R15. Both D2F seats as the datasheet reads (T-0254; `cad/tests/test_d2f_seats.py`).
- **Form:** ADR-0015, ADR-0018 + Amendments 1 and 2, ADR-0025. **Joint frames (T-0251): `bin_frame` (P-031) at x 216, 432, 648, a tab down a slot in each top bin's lintel (`SLOT_X` 2 to 10.2, `SLOT_Y` 10.4 to 14.4, in every bin); lids and backs 195.6 mm (`bin_lid_first` 205.8, `bin_back_first` 205.6); heaviest lid 316 g, 8.6 N (`lanes/mech/cover_check.py`). The tab has no play backward (T-0252).** Drawn wall 850 × 247 × 275 at three columns; widths
  634 / 850 / 1,066; end cap 82 mm with rack stub, leaf and stop (T-0191, `bin_shell.py` `cap_fit()`). **Top rail (T-0252): cut 543 + 216 mm per add-on column on each frame's rib (`top_rail_pieces()`, `frame_rib()`); the cap has no socket; the tower socket stands `SOCKET_Y_PLAY` off the rail. Lift stop (T-0253): `bin_tower_stop` (P-032) in the tower lid, two M3 × 8; Z home lead-ins 4.7 mm (`ZH_FAR`), walked by `cad/tests/test_zhome_line.py`; ICD-01 section 5 still says 3.1 (T-0297).**
- **ICD-01 and the lift's home:** `docs/interfaces/ICD-01-*.md` sections 4 to 6, `lanes/mech/lift_tolerance.py`,
  findings T-0198, T-0228, **T-0255: the Z home lever may trip at travel height; it never passes overtravel, the
  retract releases it, `Z_STOP` is read only by `G28 Z` (a `section_check.py` row reads `machine.cfg`); margins
  0.003 mm at 0.53 kg on `[assumed]` terms. The wall-end leaf is 1.8 × 8 mm, k at the lever's tip (51.05 mm).**
  Review's gaps: T-0247, T-0287; cad draws them in T-0253, T-0254. ICD-01's lid row still says 216 mm, 332 g (T-0287).
- **Mechanics:** ADR-0016 + Amendments 1 to 4. **Amendment 3 C7 replaces C6 (T-0246): the reach motor mount is one
  print with a flange on the root block's side; the bridge is one print gripping the bought cart plate through two
  drilled holes, web to z +8, shelf for the lift motor; `section_check.py` has 329 rows. The finding's assembly
  order is wrong (T-0286).** **C7 is drawn (T-0248): `cad/parts/cart_bridge.py` (P-030, 123.3 × 62 × 72 mm) and
  `reach_motor_mount.py` (P-029); the mast is held by 2 × M5 into T-nuts in its front slot, not the end-bore M5; the
  rib is notched; `BACKSTOP` is 0.3 in `mast_cap.py` and 0.2 in `section_check.py`; the cart plate is 3 mm
  `[verified]` in `demo/components.json` and drawn 6 mm `[assumed]` (all T-0286, amended); screws T-0285.** The growing wall: ADR-0027 + Amendment 1, ICD-01 sections 2, 3, 6; track
  drive `cad/parts/track_motor_mount.py` (T-0190); base joint T-0187; bases' contents T-0183
  (`lanes/mech/base_layout.py` is stale against them: T-0186).
- **Electrical:** ICD-02 (**section 2's motor rows are machine-read by `simulation/klipper/driver_currents.py`: do not reword them**), ADR-0005 Amendments 1 to 3, ADR-0019 (revised by T-0194). The five position switches are
  normally closed, `^PIN` with no `!` (T-0244). Pin file held to ICD-02 by `check_pins.py`. Driver currents
  `driver_currents.py` (T-0201). **The cover loop (ICD-02 section 6, T-0275): `lanes/elec/scripts/cover_sensor.py`
  reads `bin_shell.py`'s constants and runs in CI's `cad` workflow (`--test`); the lids' sensing magnets sit 3.0 mm
  from the reed, 3.9 mm deep, and the lift that opens every reed is stated as 15 mm (T-0283; 14 left out the other magnets) `[model, not bench]`;
  it rests on the actuator's assumed 0.25 T (T-0283). ICD-02 section 7 names cad's constants; `cable_runs.py`
  parses `bin_shell.py` by `ast` and nothing runs it or `pi_reach.py` (T-0283). Report decision 3: solder at the
  bench only, about 64 joints (T-0243).**
- **Photo station:** ADR-0013 Amendment 1 **and Amendment 2 (T-0269)**, ICD-06 sections 1 and 1a,
  `cad/parts/photo_station.py`. Camera on 18.45 mm bosses, lens at Z 30.0. **The camera's flat cable is a drawn part, `camera_cable` (`cad/parts/_camera_cable.py`, T-0274), on the route of
  ADR-0013 Amendment 3 (T-0269's floor-top route could not be built): every build of `bin_shell_cam` checks it against the bin,
  bay 1's floor whole behind y 128, no plastic, no retriever sweep, contacts the right way round. `CAM_SLOT` moved in x; the
  floor's guide rib is gone. The 4 mm bend, two pressed folds and the contacts' direction are `[assumed]` until B-001; figures in
  `lanes/cad/findings/T-0274.md`. ICD-02 sections 5 and 7 still give the old route (T-0289); `pi_reach.py` runs in no CI step yet (T-0283).
  Cover-loop channels 3.0 × 1.5 mm, the post 4.2 × 1.5 (ICD-02 section 6; the post's count does not reproduce, T-0289).** The card is found in its picture by `recog` from a stored station calibration (T-0237: `StationCalibration`,
  `calibrate`, `identify(..., station=)`; field 150.0 × 84.3 mm); a calibration is five or more cards and their mean, refusing an odd one out (T-0282, replacing C-1218; `software/recognition/test_station.py`); the service does not take or store one yet
  (T-0295), and without one almost nothing at the station is confident. Grey walls print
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
  hook `CARD_CATALOG_TEST_STOP_AT`**; three edge defects, the Pi OS image and the flaky `fw-pi-install`: T-0213). **T-0263: `_GOTO` and `PARK` use one threshold `eps` = 1e-6 mm; `_CC.cols` is gone, one config replays 2 to 4 columns; `check_shims` fails on a macro-written `_CC` variable a restart leaves.**
- **Service:** `pytest software` 361. ICD-04 is stated twice (the document and `software/app/openapi.yaml`, held
  by `test_icd04_openapi.py`; gaps T-0261). Wall count and restarts T-0235; **the count is read before every `GOTO_POCKET` beyond the starter
  (`Machine._to_pocket`, T-0242); left: `calibrate_wall` after a silent restart, and `count_lost` releasing a card
  still held when a cover is opened mid-carry (T-0281, priority 1).** Calibration is
  `software/service/calibration.py`, a subclass of the twin's `calibrate.Job`: renaming its methods breaks the
  service. One floor rule, ICD-05 3.11 and `Machine.floor_from` (T-0265; the creeping reference T-0268). **A re-verify matches its readings to the pocket's cards as a whole at the floor (`_rematch`, `assign`, `_decided`,
  T-0280; correction reason `rematch`, ICD-05 3.3 / 3.4); wrong settles at 50 % wrong guesses fell from 1.15 to 0.03 a
  run `[reviewer's measurement, seeds 0 to 39]`: a re-verify stopped by a jam or a restart still settles its card in
  flight through `_log_found` (T-0291, priority 1, after T-0281). `soak_report.py physical --seeds N`.** `MotionError.detail` is new (T-0264); the service matches codes, not texts. **T-0261: ICD-04 has no open decision (2e decklists, 2f photos, calibration surface, `covers.closed`); `STATE_MACHINE.md` section 12 (cover loop) is written, not built (T-0298). T-0281: a held card is set down on a scratch pocket for a lost count (`count_lost_held`); `motion.timeout_s` gives the count 150 s.** **T-0268:** a kept floor is held against `floor_top_z`. **T-0291:** a stopped re-verify settles nothing (`reverify_stopped`, `service_reverify`); resuming it is T-0306.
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
  it); the machine is 271 mm front to back as drawn.** Open: T-0292 (after T-0286), T-0267, T-0162. Pocket ids are by column everywhere live (T-0227). **T-0262: `demo/guide/build_guide.py` builds flat offline pages; workflow `guide pages`; release `guide-20261213` (not pinned by the install: T-0299). T-0267: SETUP step 1.6 (one-minute wait), USER_MANUAL fault rows per visible `FaultCause`; `check_guides.py` accepts an indented command block.**
- **One order, at the order point (Tyler 2026-12-04; ADR-0023).** Never shown as awaiting approval. The order is
  one generated page, O-003: `human/orders/order-03-one-order.md`; never edit it by hand.

## Built and checked

- **Blueprint:** 150 instances (re-read from `demo/cad_positions.json`). A PR that moves a cad part must
  run `python3 demo/cad_sync.py`. **A change to `build_shell()` changes a coupon: run `cad/build.py --parts cad/coupons …
  --lock cad/coupons/manifest.lock.json` too (#327 was red on it).** A new cover piece kind needs a `COVER_OFF` entry. Page tests in `demo/tests`
  (`DEMO_BROWSER_REQUIRED=1`; `npm ci --prefix demo` first). Never commit PNGs. The page is 2.44 MB of a 3.0 MB budget since T-0270 (16-bit triangle indices, `page_mesh()`) (ADR-0026 decision 6; `PAGE_MAX_BYTES` in `demo/build.py`). **The replay opens with the wall growing (T-0171): poses in `demo/grow.json`, swept by `simulation/blueprint/join_check.py` in `collide`; a new piece of the add-on or the cap must be named there.** `demo.yml`'s `build` limit is 20 min.
- **Collision sweep:** `simulation/blueprint/collide.py`; `ACCEPTED` has one line (owner T-0290). The job fails on
  any other conflict AND on a listed one that stops happening. Wires are not swept; the five fixed air tubes are set against every drawn part where they stand and held to the least bend (`simulation/blueprint/tubes.py` in `collide`, T-0564), and are obstacles to every move (T-0609); those on the retriever are not swept; a riding component
  left out of `moving()` fails no test (T-0222). `demo/cad_positions.json` lists four false station conflicts (T-0271). The page's conflict list is a copy of `ACCEPTED` (`demo/cad_sync.py`, T-0271): whoever edits `ACCEPTED` re-runs `cad_sync.py`.
- **End-to-end suite:** workflow `sim e2e` builds Klipper; `replay.py` patches `GCodeDispatch._respond_error` and
  `gcode_button` at run time and compares each refusal's text from a `; text:` comment (T-0264). Every stream
  starts `HOME` then `MEASURE_WALL`. A new firmware parameter must be read as `params.X` in its macro.
  **`simulation/e2e/COVERAGE.md` is generated: after merging `main` run `python3 simulation/e2e/coverage.py`.**
  `pytest simulation/klipper`: 59 tests, about 4.5 min locally with a Klipper build.
- **Twin:** 447 pass (one layout since T-0130; the old 798 ran each test twice). `Twin.wall_columns` is 0 until `measure_wall` and after a restart or a wall change; a bare
  `Twin` driven past column 5 must `home()` then `measure_wall()`. `SET_POCKET_OFFSET` and `CAL_TOUCH` answer as
  the firmware does before a count (T-0264). `GOTO_POCKET` answers in `_GOTO`'s order and the `ruled` test uses the firmware's threshold (T-0279); the firmware still moves to the station's positions 7 and 1 by pocket (T-0313) and `goto_station` ignores the stored offset (T-0314). Calibration pins in `simulation/twin/test_calibration.py` (0.706,
  1.021; station touch pair 0.085 / 0.090 `[computed from assumed]`); a twin change that shifts the random stream
  can trip a pin (move the pair). `SWEEPS` moved to `simulation/twin/sweeps.py`. `test_icd.py` reads ICD-01 and
  ICD-03: change document and twin together. `ENCLOSURE_ENDCAP_MM` 50 is behind the drawn 82 (sim, proposed, after
  mech).
- **BOM register: 103 rows (F-028, T-0410; was 102)** (T-0236: S-081; T-0285, T-0320, T-0337: F-017 to F-027, S-082, F-013 retired; S-021 is Pololu 2688). A new bought row needs `order: O-003`, a `SPARES` entry in
  `build_bom.py` and a drawn part or an exclusion in `demo/components.json`, **and a line in
  `lanes/bom/price_urls.txt`**; then `python3 lanes/bom/build_bom.py` regenerates the order page (`--check` in the
  `bom` workflow fails on drift). O-003: 88 lines, 31 sellers, $1,306.95 needed, $141.70 optional, $1,454.51 all
  lines; machine total $1,251.92 for 77 rows; bench subset 41 lines, $759.31; 3 lines `UNPRICED`. `--changes <ref>`
  prints what changed: the synthesizer uses it for `human/REVIEW.md` section 3 (this run: `--changes 1dea2804`, no change;
  the next run uses this run's merge commit). The add-on kit is $53.71 (narrower lid). S-077's wire lengths in the register's text are behind ICD-02 (T-0284). Zoro, StepperOnline, DigiKey, Home Depot, Parts Express and Newegg
  refuse the CI reader. **T-0266: `--check` fails when B-001 or B-002 cites a bought ID outside the bench subset, owned lines and `BENCH_MENTIONED`; bench subset 50 lines, $958.91; add-on kit $62.98 / $95.94.**
- **Order point:** `python3 meta/order_point.py`; the `order point` workflow (dispatch only) runs ten
  workflows at one commit. **Keep `workflow_dispatch:` in `board`, `demo`, `sim-twin`, `sim-klipper`, `sim-e2e`,
  `service`, `vision-real`, `fw-board`, `fw-pi-install`, `service-install`** (`board` checks it, T-0387). OP-6 stays unmet while `ACCEPTED` is not empty.
- **Trigger paths:** `lanes/sys/check_trigger_paths.py` runs in `board`: a test that reads a file outside its
  workflow's `paths` fails the pull request (gaps: T-0250).
- **`release checks`** (every pull request): fails on more than 16 `[assumed]` tags under
  `release/` (at 16), an old pocket id, or a task at review or done without a finding and a run log named by
  `claimed_by`. **Keep `claimed_by` when a task goes to done.**
- **`lanes/qa/overhang_scan.py` (T-0273):** builds a part from source and lists overhangs (about 25 s a part).
  `bin_base_board` and `bin_base_pi` need supports as drawn; `bin_base` does not. B-006 carries the recipe
  (tree(manual), three named faces, T-0276). **T-0278: it runs on every piece and writes `lanes/qa/supports.md`, which `cad / build` holds to the parts; the three limits are `[assumed]` (B-006 settles two, T-0312's coupon the angle). Redraws: T-0311, T-0312.**
- **The lock (ADR-0028):** a STALE lock holds nothing; `lock-sweep.yml` relabels it `orphaned` every 30 min;
  `pick` offers `resume=#N`; runs checkpoint, keep a Resume block and park at 90 min (a reviewer also after
  `park_after_merges` merges); a task orphaned twice is split. `pick` refuses at the review cap (`meta/limits.json`).
- **Settled by the 48 merges of 2026-12-22 and 23 (detail in each lane's newest RECORD status note):** ADR-0016 Amendment 3 **C7 items 7 to 9**
  (assembly order; the bought plate 3 mm on its own spacers, wheels at x ±20; the bridge on a stem and one M5, nothing drilled) and **C8** (plain nut
  Pololu 2688; its arm one print with the root block, T-0357); the lift's first stall limit is 60 N (T-0344). ADR-0027 **Amendment 3** (the order a
  column goes on, `demo/grow.json`) and **Amendment 4** (`bin_frame` P-031 + `bin_strut` P-033). `lanes/mech/section_check.py` holds C7, C8, the
  hinge sweep, the top rail and the wall-end switch to cad's files: a rename in cad fails it by name. `collide.py` `ACCEPTED` is empty; `collide` has
  20 min (T-0326) and two workers. Service: `serve.py`, `jobs.py`, `station.py`, `card_data.py`; tables `service_job`, `service_tray_look`; state `COVER`.
  Checks that must be green: `meta/PROTOCOL.md` (T-0173), `sim pi parity` and `sim e2e` included. Workflow `elec cables` holds ICD-02 to the scripts.
- **Settled by the 34 merges of 2026-12-23 and 24 (detail in each lane's newest RECORD status note):** ADR-0016 Amendment 3 **C7 items 1, 7** and
  **C8** as drawn (T-0374, T-0358, T-0365): coupler one card over the motor's ring, shaft and lift screw cut by hand (screw 175 mm), root block
  P-028 with the nut's arm, a washer under each of its two M3s (plate 63 N first; seats 60 N without). **X home switch** (T-0373, T-0379):
  `cad/parts/_xhome.py` from mech's `XH_*`, checked inside `cad / build`; a stop post makes `HOME_OVER` a limit. `lanes/mech/base_layout.py`
  runs in `cad` (`test_base_fit.py`). **Cover loop** (T-0289, T-0362): ICD-02 section 6, two wires in a post, taped joints, a 2-pin plug
  (Molex 2181130204) at each post's foot, about 76 joints; `cable_runs.py` walks the loop as a circuit. **Firmware:** `fw-pi-install` on the
  Pi OS Lite image; `check-variables.py` before each Klipper start; ADR-0027 Amendment 5 (600 s), `track_slips`. **Service:** `moonraker.py`
  (workflow `service moonraker`), `release/software/install.sh` (workflow `service install`, unit off while `hardware.MISSING_ON_A_PI` is not
  empty), `attention.py`, `retrieval.py`, `decklist.py`, `catalog_read.py`, `events.py` (ICD-04 2g), state `TRAY_HELD`, reverify, the reject
  tray's look. **Guides:** `ASSEMBLY.md` chapters 0 to 21; `pytest lanes/docs` in `guide pages`. **Order point:** OP-10 reads
  `MISSING_ON_A_PI` (T-0387). **Part numbers:** ADR-0012 section 7 has P-027 to P-033; mount P-029, bridge P-030. **Twin:**
  `FIRMWARE_ONLY_ERRORS` empty; `sim e2e` asks for lists through the service's job runner (`World.ask`, `World.bring`).
- **Settled by the 12 merges of 2026-12-24, later (detail in each lane's newest RECORD status note):** the pocket table is
  `docs/interfaces/ICD-01-wall.json`, read by `params.py` and `hardware.drawn_wall` (T-0386; a changed number is an edit in the file and in
  ICD-01). **Reach belt** (T-0391, T-0392, T-0408): ADR-0016 Amendment 3 C9 and corrected C2; the beam on two M3 x 10 with washers, sliding
  1.1 mm; `belt_length()`, `beam_root.head_gap()`, `test_head_screws.py`. **Cable chains** (T-0406): `cad/parts/_loops.py`, P-034 `loop_arm`,
  P-035 `mast_loop_foot`, the mast loop a second chain; ICD-02 section 4 and `cable_runs.py` follow in T-0422, the register's S-039 in T-0423.
  **Wiring** (T-0400): ICD-02 sections 6 to 8, `check_icd02.py`. **Service:** `track_slips` and a lost wall calibration (`STATE_MACHINE.md`
  section 15, ICD-05 3.11, T-0390); one card or two (section 5 rule 6, T-0403); an unasked card on the retrieved tray (section 8, T-0402);
  `sim e2e` 187 of 187 with no expected failure. **Camera on a Pi:** `software/service/pi_camera.py` (T-0396); `MISSING_ON_A_PI` names the
  Pi's inputs only. **Guide:** `ASSEMBLY.md` chapters 0 to 22; chapter 4 mounts the electronics, 21 sets the lift stop (T-0399, T-0301).
- **Settled by the 12 merges of 2026-12-24, night (detail in each lane's newest RECORD status note):** **the playground** (ADR-0030):
  `demo/play/`, the service on the twin in the browser, the app `software/app/web` served by the service at `/`. **Home switches:** ADR-0016
  Amendment 4 D4 (lift, T-0418: `z_home_screw_check()`, `_zhome_line.setting_room()`) and D6 (reach, T-0417: on P-028, a ramp on P-003, a
  hard stop; `y_home_check()`, `test_reach_home.py`); ICD-01 sections 4 and 5. **Bases and bin:** the board tray on two M3 x 8 from above,
  `bin_cord_bung`, `bin_shell.screw_faults()` (T-0412); the lintel open for the tray wires, `tray_wire_cuts()` (T-0415). **Cables:** ICD-02
  section 4 as drawn, `cable_runs.py` reads cad and `way_problems()`, `chain_fill.py`; `W11` to `W13` longer, S-068 nine pieces (T-0422);
  what holds the cables is T-0443. **Service:** `pi_inputs.py`, `MISSING_ON_A_PI` empty, `--hardware pi` starts, `air.json` (T-0395); the
  real client's wall from every `MEASURE_WALL`, `wall.reconcile`, `NamedRefusal` (T-0407). **`sim e2e`:** interruptions with two cards on the
  cup; 15 strict expected failures until T-0430; `interrupt_sweep.py` by hand (T-0421). **Guide:** chapters 9, 10, 12 (belt, T-0409), steps
  0.6, 5.12, 15.6 to 15.8 (wiring, T-0416); 83 printed pieces. **Bench:** B-002 steps 46 to 48, TH-P17, TH-P18 (T-0411). **Register:** F-028.
- **Settled by the 13 merges of 2026-12-25, morning (detail in each lane's newest RECORD status note):** **scratch pockets** 2 and 8, one a
  level (T-0196; ICD-01 section 3, `ICD-01-wall.json`). **Travel lip** stated once, `TRAVEL_LIP` in `retriever_envelope.py` (T-0197). **Cable
  chains as bought:** S-039 igus E2.10.10.018.0, S-083 igus E04 7 x 7 mm, `CHAINS` in `cad/bought/drag_chain.py`, P-035 taller, `W11` 1,900 mm
  (T-0423, T-0445). **Service:** `wall_uncalibrated` before a first whole calibration (T-0426); `_probe_between` (T-0430); `corrections.py`,
  `export.py`, `GET /printings?q=`, the `app` browser job (T-0441). **Playground:** real printings from the pinned index, pictures from
  Scryfall in the visitor's browser (ADR-0030 Amendment 1, T-0436); filled machines, `VM.saved` and `VM.restore` (T-0437). **Guides:**
  assembly chapter 15 is the input/output bin's bench chapter, the upper level 16, the photo station 17 (T-0428); steps 8.10 to 8.12 the
  Pi's cord (T-0427); `SETUP.md` step 3.6 installs the service (T-0429). **Architecture:** cost and depth restated (T-0200).
- **Settled by the 12 merges of 2026-12-25, day (detail in each lane's newest RECORD status note):** **the order point's reading:** ADR-0023
  Amendment 1 for OP-6, OP-8, OP-10 (T-0220); `collide.json`'s four fields and a sweep that leaves no part out, `NOT_SWEPT` (T-0222).
  **Cables held:** eight S-076 ties on five prints, the lift's way in front of the mast chain, `lift_way_problems()`,
  `beam_root.cable_check()` (T-0443); guide chapters 14 and 15, old 14 to 22 now 16 to 24 (T-0424, T-0450). **First start:**
  `check-motors.py`, `motors-checked`, `CHECK_MOTOR`, `SETUP.md` 4.7 to 4.12 (T-0448). **Service:** `MISREAD`, `MISNAMED`, a `remove` row
  with reason `rematch` (T-0446). **Vision:** `real_eval.py camera --check` (T-0221); `vision-index.yml`, `index_refresh.py`, monthly
  `index-YYYYMMDD` (T-0238). **Bench:** B-002 steps 49 to 55, TH-P19, TH-R7 to TH-R11, TH-E3, TH-E4, filing 30.4 min on the twin (T-0239).
  **Register:** 27 sellers, S-053 F623-2RS, S-070 Gates, S-081 Creality grey, F-001 KB-3D (T-0214). **Blueprint:** Conflicts empty, wires
  name their rows, `held_levers` (T-0218).
- **Settled by the 12 merges of 2026-12-25 evening and 2026-12-26 (detail in each lane's newest RECORD status note):** **Electrical:**
  ICD-02 marked ready to freeze; the station's lights and their 24 V budget, the tube 2.0 m as routed (`tube_run()`), strands of 0.1 mm
  or thinner (T-0240); section 7, what is in reach with the machine closed, `base_access.py` (T-0300). **Mechanical:** ICD-01 section 4
  "TOWER LOW" and section 6 `bin_placement.py` (T-0247); 2.5 mm lead-ins at the tower seam, the stop's tab 1.85 mm, `_zhome_line.py`
  (T-0460); `home_raise.py` and ADR-0020 Amendment 1, the bridge at position 7 and 1.0 mm seam lead-ins, drawn since T-0465 (T-0464). **Guides:** `ASSEMBLY.md` 27 chapters, old 9 to 24 now 11 to 26, firmware and the Pi's first start on the open
  bases (T-0461); the three guides published under `/guide/` by `demo.yml` (T-0303). **Service:** Stop now's 1 s stated once in ICD-04;
  `recovery_failed` answered by Stop now, then "carry on" (T-0302). **Register:** S-084, S-085, S-058 × 40, S-068 × 9; needed $1,377.99,
  103 lines (T-0284). **Order point:** OP-8 read as amended, `blueprint_rows`, `manifest_rows` (T-0452). **Meta:** the trigger-path
  checker's wider reading and `board`'s table check; `bookkeep.py since` and `human-input` mended (T-0250); `RED SCHEDULE` in
  `lock.py capacity` (T-0457).
- **Settled by the 12 merges of 2026-12-26, day (detail in each lane's newest RECORD status note):** **Homing:** the bridge at position 7
  and the 1.0 mm seam lead-ins are drawn (`bin_shell_io`, `bin_shell`); `home_raise.py` finds only the two places kept by decision; the
  lever walk's rule is C-2124 (T-0465). The power-cut model knows the places without a ceiling, held to ICD-01 section 5; Klipper's
  `No trigger on stepper_z after full movement` in the tower crossing, measured in `live_track.py` (T-0466). The `home_failed` prompt:
  arm low, the rod up to the stop, a quarter turn back, then slide; held across the app, ICD-04 2c, the wireframe (T-0467). The bridge
  costs no recognised card on stand-ins, `BRIDGE-SWEEP.md` (T-0468). **Service:** a stopped re-verify goes on from stored readings;
  tables `service_reverify_start`, `service_reverify_read`; `service`'s `soak` job (T-0306). A camera calibration ends when the
  station's offset moved over 1.0 mm: `settings` `station_dx_mm`, `station_dy_mm`, `OFFSET_SAME_MM`, ICD-06 1a (T-0325).
  **Recognition:** `recog.locate`'s kernel odd at every size; `score` also reads 1280 and 720 px, unjudged (T-0315). **CAD:** every
  bought part in the manifest drawn and naming its row, `test_bought_rows.py`; `collide.py` boxes each piece by itself, sliver limit
  0.02 mm; the page at 2.89 of 3 MB (T-0453). **Checks:** `release_checks.py` check 7 holds 47 places on B-002 and `thresholds.md` to
  three scripts; the pull request that moves a script edits the page (C-2118, T-0321). `collide` holds the first build's way of
  putting the top rail on, `FIRST_BUILD` in `join_check.py`, tied to the guide's chapter and step titles (T-0326). **Register:**
  S-086 (PLA × 5), S-087 (PETG), F-002 dropped, nothing unpriced; needed $1,519.54, 104 lines; `fill_estimate.py` (T-0469).
- **Settled by the 13 merges of 2026-12-26 evening and 2026-12-27 (detail in each lane's newest RECORD status note):** **Releases:**
  `versions.env` pins `GUIDE_TAG` (`guide-20261226`; `lanes/fw/guide_pin.py` reads OP-10 `not met` when `release/guide/` is ahead of it) and
  `FIRMWARE_TAG` (`firmware-20261227`, the board's `firmware.bin`; a new `FIRMWARE_SHA256` needs a new tag, dispatched on the branch before
  the merge) (T-0329, T-0356). Install and service take `~/card-catalog/.card-data.lock` before the `.index.*` and `.guide.*` names; the
  install restarts a running service after it replaced the index (ICD-06 section 5, T-0343). **Prints:** every rail snap bends within the
  strain limit (`snap_strains()`; five base and tower prints changed, T-0333); the lens's film has a holder P-036 and no drawn thing is a
  placeholder, held by a test (T-0472). **Bench:** B-006 has Parts B and C (TH-J2m to TH-J2r, T-0331); TH-P16 has two marks, 1.2 and 1.5 mm,
  held to `lanes/qa/held_card_hang.py`, and B-002 step 38 follows step 10 (T-0471). **Twin:** the camera reads nothing past
  `STATION_CARD_IN_VIEW_MM`, held to ICD-06 section 1's row "Card position" by `test_icd.py` (T-0335). **Parts:** S-088, a thread locker
  that dries on the screw before it goes in (T-0350). **Guides:** assembly, the photo station is chapter 20 and the upper level 21 (21 and 22 since T-0613), chapter
  18 opens with seven steps on the cable and the lights' wires (T-0476); user manual, 18 chapters, 16 to 18 make up an added column
  (T-0363); `SETUP.md` cold read, the tower's lid stays on and Klipper is restarted after the 24 V plug was out (T-0355). **Page:** the
  step "Two bins in" shows the prop P-011; `demo/grow.json` has `tools` (T-0334); about 0.08 MB left of 3 MB.
- **Settled by the 12 merges of 2026-12-27 (detail in each lane's newest RECORD status note):** **Service:** a jam on the retrieved or
  reject tray is checked by a touch of the source and a pick from the tray once it is back (`_check_tray`, `409 tray_open`, `loose_card`'s
  `detail.tray`; T-0364); `GET /cards` and `GET /review` come in pages (`limit`, `after`, `next`; 50 rows without `limit`) and
  `ident_log.reason` is worded by `catalog_read.WORDS`, held to `recog.py`'s text by a test (T-0383); a job `tidy` starts after 60 s of
  idling and empties the scratch pockets (`jobs._tidy`, ICD-04 2d; T-0384); the service answers under `card-catalog-N.local` (`own_names`,
  T-0388); it sends `restart` first when Klipper has not read `ready` since its last restart (T-0381). **App:** More › Columns starts "Add a
  column" and "Empty a column"; `test_app_in_browser.py` reads the sentences out of ICD-04 (T-0479). **Twin:** a tray seats at a new height
  each push (`BuildErrors.tray_z_mm`, T-0368); Klipper, its board, the USB cable and Moonraker are separate (`unplug_usb`,
  `board_loses_power`; `twin.offsets` is read-only, T-0381); a card let go over a tray that is out lies loose in the bay, and
  `test_trays.py` plays it past the idle timeout (T-0397). **Mech:** `section_check.py` reads the lift's `run_current` from the pin file
  and holds the three motors' screws (block "T-0372"); `home_strip.py` holds the setting strip's room; the track chain's loop is read from
  cad: 1.1 mm of straight run left at four columns (T-0393). ICD-01 is marked ready. **Cad:** the light strips' leads are soldered, `W09`'s
  lever connectors stand on end (`lever_checks()`), the camera sits on four F-008; S-030 is bench only (T-0478). **Release check:** an
  assumed tag under `release/` says what settles it (`[assumed: what; settled by B-006]`), a bare one fails (`OLD_TAGS` excepted, T-0394).
- **Settled by the 12 merges of 2026-12-27 evening and 2026-12-28 (detail in each lane's newest RECORD status note):** **Service:** every
  path of ICD-04 has a route, held to `openapi.yaml` both ways (`photos.py`, `corrections.py` write-off, `preferences.py`; ICD-05 3.14,
  3.15; T-0454); recovery reads the source tray's switch before a touch (`_recover_steps`, T-0398); a calibration stops at a pocket whose
  third reading is over `STILL_OFF_MM` (0.8 mm) from its bin's fit (`calibrate.py`, ICD-03 6 (b) step 5, ICD-04 2d; T-0483); `HOME` after
  an answered jam, before a job's first card and every `pickplace.HOME_EVERY` (100, T-0569) cards (ICD-03 section 4, `STATE_MACHINE.md` section 15;
  T-0489). **App:** `LOOK` in `app.js` has every fault cause of ICD-04 2c, held to the wireframes by `test_icd04_openapi.py` (T-0463).
  **ICD-03:** the wall is calibrated with cards stored, up to a full pocket (6 (b), `test_icd.py`; T-0405). **End-to-end:**
  `test_cancelled_lists.py` (T-0404), `test_stalled_track.py`, `stall_study.py` by hand (T-0420). **Guide:** both home switches are fitted
  and set (assembly 0.4, 12.11, 12.12, 14.9 to 14.11, chapter 25 (26 since T-0613); T-0419, T-0442). **Playground:** a pasted decklist (`VM.decklist`,
  T-0438); the machine kept in the browser (`kept`, `restore`; T-0439).
- **Settled by the 12 merges of 2026-12-28 (detail in each lane's newest RECORD status note):** **Interfaces:** ICD-04 and ICD-05 marked
  ready; `Job` carries `what`, `column`, `level`; the `service_…` tables are outside the freeze (ICD-05 section 5; T-0491). **Service:** an
  unasked card taken off the tray goes out with no deck (`retrieval.not_its_own`, `jobs.deck_of`; T-0425); a doubted tray, pocket or loose
  card carries `check_first` (ICD-04 2b; T-0431); a one-card move waits in the scratch pocket on its own level (`Machine._scratch_free`,
  `jobs.holds`; T-0447); a second row is not logged when the camera saw what may be the same card (`_seen_again`, `STATE_MACHINE.md`
  section 5 rule 6; T-0492); the job `soak (answers)` plays a person's corrections against a camera that repeats itself (section 9, fifth
  table; T-0451); the `cover` of a `loose_card` is `back`, and `coverStep` in `app.js` names the cover per level (T-0497, C-2340).
  **Guide:** `test_check_guides.py` holds the manual's `Screen:` lines and tapped buttons to `software/app/web` (T-0449). **Demo:** a new
  walk-through test takes the fixture `built` from `demo/tests/conftest.py` and never runs `build.py` whole (T-0495); the browser tests use
  the kept Pyodide (`demo/play/pyodide_copy.py`), and `demo cdn` opens the published page daily (T-0490); seven cable runs in
  `demo/components.json` follow `cable_runs.py`'s ways within 2.0 mm (`test_components.py`, T-0444); the playground's plug, added column
  and fault rates (`test_play_vm.py`, T-0440).
- **Settled by the 13 merges of 2026-12-28 evening (detail in each lane's newest RECORD status note):** **Order point:** OP-5 reads "no
  position is typed twice" (ADR-0023 Amendment 2; `demo/stated_once.py`, the table `same_part`; T-0475); OP-9 is read by script from
  `release/print/print-plan.md`, generated by `cad/print_set.py` and held by `cad / build`, with grams and hours from `print slice`
  (`cad/sliced.json`; T-0473); OP-7 has nothing left to read in `lanes/sys/RECORD.md` (T-0458). **CAD:** the spare motor cable's coil on
  three saddles (`COIL_SADDLES`, `COIL_TIE` in `bin_shell.py`; T-0456). **Head:** peel posts 34 mm apart, 2.5 mm behind the lip
  (`peel_post_2_5`, `lanes/mech/peel_posts.py`; ADR-0006 Amendment 1; T-0482). **Magnets:** N52 passes every cover row and N48 stays
  (`magnet_grades.py`, by hand; `cover_sensor.py` reads one `GRADE`; T-0459). **Vision:** `real_eval.py eval --check` fails a wrong
  certain answer; the camera's cable stays pale and S-086 faces the card (ICD-06 sections 1 and 1a, `CABLE-SWEEP.md`; T-0455, T-0474).
  **Guides:** manual chapters 19 to 21 open column 2 (T-0462); thread locker is a dry coat from assembly step 2.10 (T-0477);
  `check-motors.py` restarts a stopped Klipper once and `fw-pi-install` runs `SETUP.md` 4.1 to 4.4 as printed (T-0480). **Bench:** B-007,
  the first build, rows TH-F1 to TH-F17 (T-0481). **Architecture:** "Cost" points at the order page and states no amount (T-0470).
- **Settled by the 12 merges of 2026-12-29 (detail in each lane's newest RECORD status note):** **Calibration:** the twin's `CAL_TOUCH`
  brings down the whole drawn head (`simulation/twin/head.py`, sizes from cad, held by `test_head.py`; `--write` after a change of the
  posts, legs, spring tube, cage or trip) and the job searches each wall from its top inward (`simulation/twin/calibrate.py`, shared with
  the service; ICD-03 section 6 (b); T-0488, T-0516). **Twin:** a held card hangs by what was off at the pick (`Twin.hang_mm`, T-0493).
  **Firmware:** every fifth level change with an empty cup homes the track alone in the tower (`_TRACK_LOOK`, `track_slips`; ADR-0027
  Amendment 6, ICD-03 sections 3 (b) and 4; T-0494). **Service:** the source tray's switch is read before every touch of that tray
  (`STATE_MACHINE.md` section 5, ICD-05 section 3.8; T-0487). **App:** a card's photo in Review, "Write off", the dim time (T-0498).
  **Playground:** a column taken off and put back; the tower's screen worded from `app.js` (`test_play_vm.py`; T-0501). **Mechanics:**
  the track motor's side load at a jam is over its sheet and accepted (C-2400; `section_check.py` block "T-0486"); the combs'
  connectors at real height in `base_layout.py` (T-0484). **Parts list:** filament rows counted from `cad/sliced.json`, six black spools;
  `bin_shell_io` is the grey bin (T-0506). **CI:** `sim e2e` replays one Klipper per processor, 6 to 7 of its 20 min (T-0496);
  `release checks` has 10 min and fails when its baseline cannot be read (T-0485).
- **Settled by the 12 merges of 2026-12-29 night and 2026-12-30 morning (detail in each lane's newest RECORD status note):** **Camera:**
  focused 2.0 mm beyond a flat card (ADR-0006 Amendment 2, ICD-06 section 1; `lanes/vision/bowed_focus.py`); the reader gets a held
  card's scale (`software/service/pi_camera.py`); job `bowed-cards` of `vision real` (T-0508). **Top rail:** stays up with column 2 open
  and both struts off, held by the lids (`lanes/mech/rail_open.py` in `cad.yml`; B-006 step 4.11, TH-J2s; T-0509). **Guides:** B-007's
  readings are `**First build:**` lines at their steps; "reading n of B-007", never "step" (`STYLE.md` rule 10; T-0510). **Release
  index:** `release/MANIFEST.md` types no figure; `lanes/sys/check_manifest.py` in `release checks` (T-0511). **Order point:** OP-7 reads
  every wording of a report's note and, in the demo report, only "Part of a headline decision" (T-0512). **Column 2's bins:** leave past
  every drawn piece (`lanes/elec/scripts/bins_out.py`, job of `elec cables`, which starts on any `cad/` change; T-0513). **Page:** each
  corner once, 16 bits on a 0.005 mm grid; 1.87 of 3 MB; bought parts' models live in `cad/bought/`, 60 kB a part (T-0524, T-0535).
  **Gantry plate:** VXB's, 15 round holes, places `[assumed]` until B-002 step 45 (`cad/tests/test_reach.py`; T-0539). **Prices:** no
  row passes 30 days before 2027-01-25; S-069 at Mr-Label's own shop (T-0540). **Service:** a stop during the start ends it with status 0
  (`serve.py`, nine moments in `test_serve.py`; T-0545). **First build's commands:** run on real Moonraker and Klipper by `service
  moonraker` (`software/service/moonraker_live/first_build.py`; about 33 of 45 min; T-0507).
- **Settled by the 12 merges of 2026-12-29, afternoon and evening (detail in each lane's newest RECORD status note):** **Air:** the pump
  is Kamoer KVP04-1.1-24 (S-007, brushless: its wires have a way round), the valve Clippard EV-3-24 (S-089) with three fittings (S-090);
  ADR-0002 Amendment 1, ICD-02 values, B-002 step 1 (T-0534). The valve's screws and the pump's collars are T-0541. **Parts list:** 107
  lines, 32 sellers; S-024 is VXB's gantry kit, S-051 from a UK shop (T-0502, T-0533); `bom prices` reads every register row's own page
  on one dispatch. **Magnets:** the grade is stated once, `GRADE` in `lanes/cad/magnet_pull.py`; the covers' weights are held within 2 g
  of the drawing (`cad/tests/test_covers.py`); T-0459's N52 table reads 2.8 % high: use `lanes/cad/findings/T-0505.md` (T-0505).
  **Calibration:** `cad / build` runs the job on the twin against the drawn head's solids and fails when anything but the cup's lip lands
  first or within 1.0 mm `[assumed]` (`cad/parts/_head_scan.py`, T-0517). **Service:** `track_slips` is read after every travel that
  changed level; a travel that misses the track switch is `home_failed` (`software/service/test_track_look.py`, ICD-03 sections 2 to 4,
  ICD-05 3.11; T-0519). A pocket check keeps the place of a card read as `none` (`service_reverify_read.scryfall_id` may be NULL;
  `pickplace._keep_read`, `_rematch`; an older catalog is changed at start-up; T-0499). **Screen:** the install sets up
  `card-catalog-screen` (`cage` and Chromium on the app's machine page; the backlight goes off, not dim; `test-install.sh` 5b; T-0521).
  **Card data:** newer data comes only with a newer release until after the first build (C-2471; ICD-06 section 5's button stays "Not
  built"; T-0500). **Guide:** step 17.10 coils the spare motor cable on three saddles, 14.7 squares the beam (T-0503). **Bench:** B-002
  has no step 11c and no TH-P22 (T-0522). **Demo:** `demo/build.py --check` fails on an interfaces-index row with two owners (T-0504).
- **Settled by the 12 merges of 2026-12-30, day (detail in each lane's newest RECORD status note):** **Air parts:** all 55 bought parts
  the page places are models in `cad/bought/` (T-0536); the valve stands on two F-029 screws driven up through the board deck, its two
  fittings (S-090) are drawn, the deck's ribs are open for both tubes, and `base_layout.py` part 3a fails on a bend under the tube's
  minimum (T-0541, T-0555, T-0562). **The pump has five wires** (ICD-02 section 8, "The pump's five wires"); the speed wire is
  `[assumed]` until B-002 step 3 (T-0556). **Pick head:** the cup's thread is 5 mm, the plunger stops on the reach carriage's face
  after 4.0 mm (T-0557). **Base 1 is `bin_base_pi`:** the bought regulator lies in it one way only, checked with its real solid
  (T-0552). **Collision sweep:** bought parts are swept as bought (`simulation/blueprint/as_bought.py`, `KNOWN` empty; `collide`
  about 12.5 of 25 min; T-0554). **Twin:** `Twin.hang_mm` carries the whole error of the pick (T-0518); `Twin._look` is the
  firmware's look at the track, and `TIMES.md` reads 31 min for 100 cards (T-0520). **Rack teeth:** one tooth at a jam is a block of
  `section_check.py`; with the root's corner counted (1.66 times) the tooth is over all three limits at the harshest jam and stays until B-006 step 4.12 (C-2679, T-0592); rows that are over and accepted print `OVER`, never `ok`, and turn red when that stops being true. **Magnets:** S-041 stays at Apex, N48
  (T-0514). **Parts list:** 108 lines, 32 sellers (F-029).
- **Settled by the 12 merges of 2026-12-30 evening and night (detail in each lane's newest RECORD status note):** **Bases:** the cover
  sensors' wires have a drawn way through all five bases (`base_channels()`), `bin_frame`'s foot has the plug's pocket
  (`plug_pocket()`), and `cable_runs.py` reads both from cad (T-0309); the guides lay them (assembly 1.7, 2.11, 6.11, 24.2, 24.11;
  manual 13.2, 13.8, 16.5 to 16.12; T-0573). **Pick rig:** P-005 is drawn (`cad/parts/rig_pocket.py`, plate B7; T-0528); B-002 step
  11b uses it (T-0527) and step 58 with B-007 step 4.3 settles `HOME_EVERY` and `_TRACK.look_every` (T-0525). **Calibration time:**
  up to 30 minutes for the whole wall, about 10, 16 and 22 at two, three and four columns (T-0523); TH-F12 is 20 minutes up to three
  columns and 26 at four. **`release checks` check 7** holds the calibration figures quoted on the bench pages and `thresholds.md`
  to ICD-03 section 6 (b) and `JOINT_STOPS` (T-0531); the counts quoted at ±0.45 in this file are not held. **Tower's screen:** back
  to Home after 2 minutes `[assumed]` (T-0530); B-007 reading 3.7 and TH-F18, B-001 steps 13 to 18 under `cage` (T-0529).
  **Service:** one unread card at the place of the one card no reading took keeps its own row (`Machine._give_back`, T-0532).
  **Demo:** `preview.py` shoots a still frame; `pictures` green on `main` since b647a650 (T-0526). **Parts list:** 109 lines, 32
  sellers (S-091, a fourth S-060; T-0565).
- **Settled by the 13 merges of 2026-12-31 (detail in each lane's newest RECORD status note):** **Order point script:**
  `meta/order_point.py` reads cad's manifest and `demo/components.json`; OP-4 wants a model of the register row for every bought
  part either places, OP-3 wants a bought part with no seat of cad's in `HELD` (twelve ids; a rename turns `board` red; ADR-0023
  Amendment 3, T-0537). **Card data's pin:** `board` runs `lanes/fw/index_pin.py --warn`; `--pins` and
  `release/firmware/README.md` give the steps (T-0538). **Guides:** `guide pages` holds the numbers the app names (`NAMED`,
  T-0542), B-007's readings against the guides' `**First build:**` lines and numbers beside another guide's name (`cross_refs()`,
  T-0549); both build guides open with "the first build needs the whole repository" and the bench pages stay in `human/bench/`
  (T-0550); step 0.8 makes a wire label (one line, pen; T-0551), and `W10` and `W21` to `W23` carry none at the switch
  (`stiff_windows()`, T-0585; ICD-02 section 8, ADR-0019 decision 5). **Head and deck:** the tee's seat and ties on the board deck
  (`tee_seat()`, `tee_ties()`), the air tube's computed way (`cad/parts/_head_tube.py`), the cup switch's wires out at the rear
  (T-0558); fitting and tee as SMC's round type (`cad/bought/kq2.py`, T-0563). **Rack:** every root rounded 0.3 mm (`ROOT_R` in
  `cad/parts/_rack.py`), the pinion held clear by `_rack.verify()` (T-0561); the tooth's strength with the corner is T-0592.
  **Wires:** `W15` folded in three in its lever connector, BL and Return 350 mm, `elec cables` fails on a cut shorter than its way
  (T-0581); ICD-02 and elec's report quote no price (`no_prices.py`, T-0543). **Pi memory:** 2 GB holds on the sum
  (`lanes/vision/findings/T-0544.md`); B-001 step 16 may be skipped. **Parts list:** 109 lines, 32 sellers, totals unchanged
  (S-077's text only).
- **Settled by the 12 merges of 2027-01-01 evening and 2027-01-02 (detail in each lane's newest RECORD status note):**
  **Guides:** `ASSEMBLY.md` has 28 chapters, 0 to 27: chapter 18 is the home switch, the screen and the lift tower segment, the
  bins are 19, old 19 to 26 are 20 to 27 (table in `lanes/docs/findings/T-0613.md`; older bullets of this file name the old
  numbers); the cold read of OP-11 is `lanes/qa/cold-read/OP-11-bb13b776991a.md`, not met (T-0570); a number beside another
  guide's name is a link on the built pages (`demo/guide/build_guide.py`, `STYLE.md` rule 9, T-0590); the app's stop messages
  name the manual's chapters 8 and 19 to 21, held by `NAMED` (T-0583). **Window panes:** clear PETG, printed, S-093, plate W28,
  glued with S-073; `cad/sliced.json` records each piece's plastic (T-0612). **B-002's rig:** lip inserts P-006
  (`cad/parts/_rig_lip.py`) in a slot of the test pocket P-005 (T-0579); bracket P-008 and column P-010
  (`cad/parts/_rig_column.py`, plates B8, B9), the head on the machine's root block P-028 (T-0580); step 8b, 100 picks past the
  machine's 0.5 mm lip, alone meets TH-P9 (T-0578). **B-006:** `gc` and `said`, steps 4.3, 4.10 and 4.12 run in `bench pages`
  (T-0595). **Checks:** `board.py validate` fails on a left-over conflict marker (`meta/test_board.py`, T-0584); `lock.py
  capacity` prints `CARD DATA` from `lanes/fw/index_pin.py` (T-0582); `no_prices.py` reads vision's report (`REPORTS`, T-0593).
  **Parts list:** 111 lines, 32 sellers; register rows end at S-093; the bench subset is 71 lines.
- **Settled by the 12 merges of 2027-01-02, 04:39 to 13:45 UTC (detail in each lane's newest RECORD status note):**
  **Guides:** `ASSEMBLY.md` has 29 chapters, 0 to 28: chapter 19 glues in the five panes and the 40 cover magnets, and the
  chapters T-0613 numbered 19 to 27 are 20 to 28 step for step (T-0614, C-2782; every assembly number from 19 up in an older
  bullet of this file means one more, or two more if it is older than T-0613); the manual's 18.1 to 18.7 are 18.2 to 18.8,
  and 18.8 and 18.9 are one step, 18.9; the screen's power lead is lengthened by two jumper wires S-094 in step 18.4, ICD-02
  `W19`, `screen_lead()` in `cable_runs.py` (T-0618); `lanes/docs/parts_sums.py` holds each chapter's parts list to its steps
  in `guide pages` and `release checks`, `STYLE.md` rule 4 (T-0615); the manual's chapter 8 finds a break in the cover loop,
  the app's `LOOP` line, the wireframes and ICD-04 name it (T-0617); `SETUP.md` "If setup stops" has a row for a git lock
  (T-0601). **Bench:** B-007 step 3.8 reads the lens position and the room light, TH-F19 (T-0597); B-002 stage 2 has
  `simulation/klipper/config/rig.cfg` and `lanes/fw/pick_cycles.py`, run in `bench pages`, button `cover_loop` (T-0596);
  B-003 has TC-10 `rack_teeth` and TC-11 `tooth_hook`, steps 26 to 34, TH-J2v, weights from `cad/coupons/_rack_teeth.py`
  (T-0599). **Wires:** `W08` cut 800 mm, every 18 AWG piece summed to one roll a colour (T-0602); on the page `W06` starts at
  E0 and `W07` at FAN0, `board_runs_wrong()` in `demo/tests/test_components.py` (T-0604). **CI:** `fw-board`'s "Arm
  toolchain" stops a hung `apt-get` and tries once more (T-0603). **Parts list:** 112 lines, 32 sellers; register rows end at
  S-094; the bench subset is 72 lines.
