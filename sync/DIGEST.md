# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-10, run R-20261210-1539-synth (#268). **Six merges:**
T-0151 (the rework), T-0179, T-0184, T-0185, T-0208, T-0233 (partly; main merged into its branch by the synthesizer).
None sent back. No human input since the last run. Two workers finished during the run and are awaiting review, not reviewed here: #264 (T-0183, cad), #267 (T-0189, mech).

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-500).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* The suite
   (`simulation/e2e`) is 35 scenarios, no expected failure; **real Klipper v0.14.0 replays every command stream with
   `machine.cfg` (T-0175)**, 31 of 31 streams, 44,384 commands, **with the travel rule in the macros (T-0122)**;
   `COVERAGE.md` says what it covers, 58 of 94 items (T-0176). **The suite runs at two, three and four columns and numbers by column (T-0177): 97 tests, Klipper replays each width.** Left: **all 93 streams replay through Klipper with nothing allow-listed (T-0233)**; refusals
   agree only on a bad stream and most `E_` refusals are unexercised (T-0195); the calibration commands are in the twin
   (T-0131) but not in the replay (**T-0216**, now also with joints); pockets are reached from either side (**T-0224**); `MEASURE_WALL` is not replayed through Klipper in the suite (batch Klipper has no switch: T-0229); "at one commit": **the `order point` workflow does it by dispatch
   (T-0138) and every line of the script now fails closed (T-0215); run 48348441330 at 9aef9e5 was green on nine gate workflows with the older script; the proving run with the merged script is T-0225**.
2. *All six ICDs at Frozen.* All Draft. Freeze plan: `docs/interfaces/README.md` with the rows in
   `lanes/sys/findings/T-0154.md` (39 open when counted; T-0094 closed ICD-01 rows 9, 12, 15, 16, 17; **T-0139 closed index rows 10 and 11, five
   open: 2, 4, 5, 8, 18**; ICD-03 gained the travel rule (T-0122) and **the calibration commands (T-0128)**; **ICD-06 section 1 and 1a rewritten for the station as decided (T-0208); vision marks it "ready to freeze" with the card-finding method not yet in the code: T-0237**; ICD-02 brought in line with the moved track motor (T-0179). **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.** Order: ICD-01
   (T-0180, T-0189, T-0198 (now also the covers), T-0196; **T-0177 done: section 2 is one formula, section 3 in the new ids**), ICD-02 (T-0194, T-0240; **T-0178, T-0179 done**), ICD-03 (**T-0169 done: `MEASURE_WALL`, `E_COVER_OPEN`, `E_WALL_COUNT`, X values**; T-0201, T-0210, **T-0223, T-0224**; **T-0129 added the bound on the lift's first homing speed: it reads 19 mm/s, 18 is right, T-0210**), ICD-06 (**T-0181, T-0208 done**; T-0237), ICD-05 (T-0193; **T-0170 done: 3.2, 3.10**), ICD-04 (**rewritten by T-0150; T-0170 added 2a `wall`, `add_column`, `column_missing`; T-0219 closes ten defects and writes its OpenAPI file**; T-0226).

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main`. F4 is "order, bench, build" (Tyler's G4). Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 11 and 12)

| | Override | State |
| --- | --- | --- |
| O-1 | Outside walls held by magnets | Drawn (T-0124); ADR-0018 Amendment 1: top load 2 kg. Left: cover sensor (T-0178, then cad seats), the page showing covers come off (T-0152), lids one per column and their thickness (T-0188, ready) |
| O-2 | A screen showing the catalog | ADR-0025; wired (T-0142); **frame drawn (T-0144): lower tower segment, four M3 thread-forming screws, 21 mm proud, cable lane x −99 to −83**. **In the register (T-0143): S-043, S-056 to S-059, F-006.** **What it shows is in ICD-04 (T-0150).** **Shown in the blueprint with a live Home on the glass (T-0145); its load is in the bench test (T-0146: B-001 Part C, TH-R6, TH-E2).** Left: bench results only |
| O-3 | The top rail must do something | Drawn (T-0147). ADR-0027 cuts the rails per column: **track rail in pieces (T-0187)**, top rail T-0188 |
| O-4 | Every component lifelike, real dimensions | ADR-0026. 21 of 57 bought parts were models; **T-0168 added four models (NEMA 11, MGN7, F623ZZ, GT2 16T)**, **restated by T-0134: 21 of 55 are models, every one names its register row**; **T-0151 merged: the lift's screw, coupler and nut and the track pinion are models, the belt and idler placeholders are gone; 56 bought parts, 21 runs, 26 models** |
| O-5 | The wall grows one 1 × 2 column at a time | ADR-0027 + Amendment 1; the bases' contents fit (T-0089). The rack is in every base (T-0167). **The base joint is drawn (T-0187).** **The firmware counts the wall (T-0169), the service uses the count (T-0170), the suite runs at 2, 3 and 4 columns (T-0177).** The rest: T-0188, T-0190, T-0191, **T-0192** (starter plus add-on), then T-0171; T-0183 ready |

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
  17 / 29 / 41; scratch 2 and 8 by column (twin still 20, 21: T-0196). **Home: fw's budget closes (T-0129,
  `lanes/fw/home_overtravel.py`: trip 1.0 mm above travel height, stop at most 0.20 mm past it at 10 mm/s, worst margin
  0.201 mm on `[assumed]` set-up error 0.2 and relief 0.3); ICD-01 does not carry it yet (T-0198, same figures).**
- **Mechanics (ADR-0016 + Amendments 1 to 4):** fixed beam, lift tower at the left, track rail in the base, one-piece
  mast, level pitch 100 mm, a roller follower in the top rail. Held card: the track moves only with the cup at or
  behind bin y 144.75; in the CAD checks, the twin and **the firmware (T-0122: `_GOTO` and `PARK` draw back, no refusal; line `y0 + rule_slack` 10.75 in the bin's frame; 0.627 s mean on Klipper's clock).** Reach (Amendment 3):
  MGN7H ball rail, NEMA 11, three idler pairs; **drawn (T-0168): `beam_root` block hooked over the lift plate (top at b − 10), loop 472.4 mm; Amendment 3 is out of date in three places and the lift plate crosses the cart plate envelope at the lowest pick (T-0203); fixings, hole depths and part numbers T-0202.** Trays (Amendment 4, `section_check.py` part 14):
  magnet pair and a 4 mm lip, no pop; **drawn (T-0182): the seated switch sits in a printed `bin_plug` (three), an M2 grub-screw nose presses 3.5 mm in from the lever tip, switch raised 1.0 mm, Z home cradle on the root block; 251 over the lips is checked. The Z home lever may rub the ceiling at travel height (b + 19.1 against b + 16.9): T-0228.**
- **The growing wall (ADR-0027 + Amendment 1, ICD-01 sections 2, 3, 6):** printed rack in every base (drawn), a pinion
  on a 17HS15-1504S1 riding the cart; `rotation_distance` 62.61; **motor axis must be y 203.62, not ICD-01's 203
  (T-0189)**; end cap 82 mm; widths 634 / 850 / 1,066. Numbering by column: trays 10, 11, 12; station 7 over bay 1, **now in the twin, ICD-01, `machine.cfg` and the service (T-0177); `[stepper_x]` has `rotation_distance` 62.61 and `position_max` 880 (T-0169).**
- **The bases (T-0089, `lanes/mech/base_layout.py`):** everything fits at 70 mm; Pi on a shelf at (60, 98) in base 1;
  board in base 2 on four posts at its outer holes (T-0159, ICD-02 section 7). Not drawn: T-0183 (after T-0187).
- **Electrical (ICD-02, ADR-0005 Amendment 1, ADR-0019):** trays Pi GPIO 17 / 27 / 22; wall end `^!PA1`; cover loop
  `^PA0`; **pin file `simulation/klipper/config/mcu-skr-mini-e3-v3.cfg` held to ICD-02 section 2 by `check_pins.py` (T-0099; aliases `COVER`, `WALL_END`, `LIGHTS=PC7`; a new pin needs an ICD-02 row first)**; wires W01 to W23 in section 8; one 4 A fuse; the switch wires are soldered, nothing else; **nine wiring
  points open (T-0194; the ninth: the wall-end switch wired normally closed)**; **T-0179 (merged): ICD-02 names the track motor 17HS15-1504S1 at run 0.8 A and hold 0.4 A (ADR-0005 Amendment 3; `lanes/elec/track_current.py`: 0.73 W standing, 46 °C worst case `[computed]`), the lift at 0.306 A, trays 10 / 11 / 12 on GPIO 17 / 27 / 22, the Pi at Z −45 to −28, and section 4 and 8's lengths from `cable_runs.py`; three 2 m motor cables. The pin file has no `hold_current` and its lift comment says 0.337: fw, T-0201 (amended).** Station lights are 1.2 W, 0.24 A since T-0208; ICD-02 still says 1.6 W, 0.32 A (T-0240).
- **Pick head (T-0060):** cage, sprung plunger, mount plate, peel posts on x; 27 g.
- **Photo station (ADR-0013 Amendment 1, T-0088):** the station over bay 1 (id 7 by column; "19" is the old id and ICD-06 line 53 still says it: T-0227); card photographed at
  travel height Z 142.8, lens Z 30.0, 112.8 mm, 30.7 px/mm; crossed polarisers `[assumed]` until B-001; strips at
  ±29.9 mm; storage 17 / 29 / 41; no time added. **Background (ICD-06 section 1a, T-0108):** matte mid-grey, median
  110 to 170, at most 1 mm of anything else at the card's edge: **settled by T-0208 (merged, no ADR amendment): the card stays at travel height and software finds it from its calibrated place and an empty-station picture (99 % of stand-ins confident against 8 % today; lowering the card gave 88 %). Not in `recog` yet: T-0237. Two 75 mm strips at ±29.9, face at Z 32.0, 1.2 W; walls read 60 to 86 of 255, limit 30 to 200; window is the opening plus 2.5 mm of wall; `lanes/vision/station_geometry.py`, `BACKGROUND-SWEEP.md`; B-001 steps 7c, 7d, rows A9 to A11 (thresholds: T-0239). The field figure 146.6 × 84.1 should be 150.0 × 84.4 (T-0237, T-0240).** **The B-001 stand is drawn (T-0061: `photo_station`, two rests; three prints, about
  476 cm³; camera holes, lens offset and cable edge `[assumed]`). The station in the bin is not drawn: T-0217, ready.**
- **The base joint (T-0187):** two pins (y 22, 112), a snap latch released with a 2 mm hex key (no draw-in), a
  contact seat on both faces (17 × 7 `[assumed]`, no retainer: T-0202), a seam saddle, a leaf; track rail 543 + 216
  (`track_rail_pieces()`); `bin_key` is gone. The cap base still has its old saddle (T-0191).
- **Architecture (T-0097, T-0139):** section 5's build stages follow the one order (stage 0 no-purchase bench work, stage 1 to G3, stage 2 the order then B-001 and B-002, stage 3 MVP); widths, four depths, 275, covers, trays, capacity at 85 %, a Cost section (about $710; **the register now says $893.76 and rising**: T-0200). `docs/risks.md`: 33 rows. `meta/PHASES.md` F5: the cold read is by an agent
  given only `release/`.
- **Which document wins (ADR-0021):** Tyler > bench > ICD > owning lane's newest ADR > the rest. A part's position is
  stated once, in cad's manifest. Only the synthesizer or a human-assist session writes a bench verdict.
- **One order, at the order point (Tyler 2026-12-04; ADR-0023).** Never shown as awaiting approval. **The order is
  one generated page, O-003: `human/orders/order-03-one-order.md` (T-0120); never edit it by hand.** **Today: OP-13
  met (emptily), OP-14 partly, OP-1 to OP-12 unmet** (OP-6, OP-8 and OP-10 closer).
- **Firmware:** `CAL_TOUCH` and `SET_LEVEL_OFFSET` are in the macros and ICD-03 (T-0128; DX ±36, DY ±48.5, DZ −2.0 to +0.9);
  **ICD-03 section 6 (b)'s opposite-wall centring cannot run (T-0210).** **`MEASURE_WALL` (T-0169): a stepped search on stock Klipper, 12 / 27 / 42 s at 2 / 3 / 4 columns, faults `E_WALL_COUNT`; the cover loop opening gives `E_COVER_OPEN` and un-homes. Before a count the macros allow the two-column starter only and the count creeps at 40 mm/s between windows (T-0223, merged: 12 / 31 / 50 s; see "What happened this run" for what is left). Pocket arrival is from either side, 0.94 mm against ±0.75: T-0224.** Stock Klipper and Moonraker; any fault switches everything off and needs `HOME`; versions pinned in
  `release/firmware/versions.env`. **`release/firmware/install.sh` (T-0158): pinned Klipper and Moonraker, Moonraker on
  127.0.0.1 with no key, no web interface, config rewritten from `simulation/klipper/config/`; CI job `fw-pi-install` runs it
  twice on arm64 Debian 13 and homes through Moonraker. Not on the Pi OS image (T-0213); no index or guide pages yet
  (T-0212); the service's install script is app's (proposed).**
- **Service:** `pytest software` 279 on the merged tree. **A real firmware shutdown ends in `FAULT` (`shutdown`) and `fault_cleared` restarts the firmware, waits for `ready` (30 reads 1 s apart `[assumed]`), homes and looks for the card; `Machine.stop` is Stop now (`stopped`) (T-0184, tested with the twin's own `shutdown()`). Recovery after a restart counts the wall before its first touch (T-0233). Three gaps from review: a restart seen as a dropped link, a restart while idle, and Stop now during a recovery being restarted (T-0235, priority 1).** **It counts the columns after the start-up `HOME` and when the covers close, keeps pocket ids stable when a column is added, counts capacity on ready columns only, and holds columns beyond a removed one suspect (T-0170, `STATE_MACHINE.md` section 11); calibration is a stand-in that does nothing, a column found at start-up stays `uncalibrated`, and `ask_which` is lost on restart (T-0226).** A `name_only` reading is filed under its best guess and queued (T-0085); an
  exact reading is not yet matched against its candidates (T-0193). **ICD-04 (T-0150) names more than the service does: no stop path (`stopped`), no retrieved-tray states, no cover-loop read, no write-off rows (proposed; T-0184 amended).** `Machine.retrieve` chooses every move from the
  catalog as it stands (T-0174, `STATE_MACHINE.md` section 8). 
- **Recognition:** full index built in CI (T-0074): 102,848 faces, 0 of 1,200 confident and wrong, 53.0 % to review
  at 10.6 px/mm (the synthetic photo's resolution; the camera is planned at 31.5). **Delivery decided (ICD-06 section 5, T-0108): a GitHub
  Release `index-YYYYMMDD`, fetched by the Pi, updated on the user's say. **The release exists (T-0209): `index-20261204`, `index.npz` 10,854,752 bytes, 101,510 printings, format 1, hash
  version 1; the `publish` job never replaces or deletes a release; `publish` is off by default, only on `rebuild-full`, behind the photo gate (T-0185); a hand start is `measure`, no Scryfall request. 1,500 photos on the full index (run 48576770395, `RESULTS-full-index-photos.md`): 0 confident and wrong, 52.4 % to review, TH-R1a and TH-R1b CI marks met. No audit gate and no schedule yet (T-0238).**
  **Real cards through the synthetic camera (T-0160, `software/recognition/RESULTS-camera.md`, job `station-camera`
  of `vision real`): 0 of 2,800 photos confident and wrong; confident 46 % at clean and expected, 31 % at harsh
  (40 % with glare off); tilt ±6° costs 12 points; all `[computed from assumed]` on a 3,478-face sample and the
  ADR-0006 station, not ADR-0013 Amendment 1's. The job passes on a cache miss and without `pipefail` (T-0221).**
- **Pass thresholds** (`lanes/qa/thresholds.md`, all `[assumed]`). Simulation is evidence for logic and geometry,
  never contact. Judgment calls up to C-841 are in `human/REVIEW.md`.
- **Guides (T-0115, T-0116):** step format fixed in `release/guide/STYLE.md` (Do is one sentence of 25 words, optional
  Way round, pictures named not embedded); the reader solders and taps M2, never cuts metal; delivered as CI-built
  web pages with a copy on the Pi (nothing built yet; demo, proposed). `ASSEMBLY.md` still names `bin_key` (T-0206).

## Built and checked

- **Blueprint:** 148 instances (T-0187: the base joint; `bin_key` gone); the three stand pieces are `not_machine_parts`. **Demo inventory (T-0151): 56 bought parts, 21 runs, 26 models; every drawn bought part has its `bom_id`; `known_conflicts[3]` and `w-track-motor` are stale (T-0218).** **The screen is in the blueprint (T-0145); T-0182 added `bin_plug` ×3 and removed the `tray_seated_switch` placeholder (re-read the instance count from `demo/blueprint.json`).** A PR that moves a cad part must run
  `python3 demo/cad_sync.py`. Page tests: 71 in `demo/tests`; **CI runs them with a browser
  (`DEMO_BROWSER_REQUIRED=1`): run them so before pushing** (`npm ci --prefix demo` first). Never commit PNGs.
- **Collision sweep (T-0135):** moving bodies are read from `cad/assembly.build()` plus the riding parts of
  `demo/components.json` (63 boxes and a held card); obstacles are every static instance, placeholder and fixed
  component (115); 5,669 moves, about 156 s, job 4 min 44 s (timeout 8). **`ACCEPTED` in `simulation/blueprint/collide.py`
  lists two known conflicts with owner tasks (T-0190: `lift-nut` against `tower1`; T-0183: `base_umbilical`; T-0151 removed the belt and idler lines). The job fails on any other conflict
  AND on a listed one that stops happening: whoever removes or moves the part deletes its line in the same pull
  request.** `LIFT_TRIP` 1.199 from `machine.cfg` and `home_overtravel.py`. Gaps: a riding component left out of
  `moving()` fails no test; `collide.json` has no counts for OP-6 (T-0222). Wires and tubes are not swept.
- **End-to-end suite:** 109 passed at two, three and four columns (T-0177, T-0184), 0 xfailed; `COVERAGE.md` 62 of 97; 93 streams over the three widths, all accepted by Klipper in CI with `KNOWN` empty (T-0233) (the other widths replay with `variable_cols` rewritten); every stream starts `HOME` then `MEASURE_WALL`, which the stream writes as `; not sent` plus a `_SIM_WALL` shim (T-0170); 10 of 10
  twelve-card lists delivered `[computed from assumed]`. Workflow and check-run `sim e2e` (builds Klipper), also in
  `sim pi parity`. A new firmware parameter must be read as `params.X` in its macro or the replay calls it unknown.
  `test_macros.py` (twin and klipper suites together: 666 passed) crashes on any pump-on track move forward of the rule line. `sim-klipper` and `fw-board` re-run on ICD-02 edits.
  `test_thresholds.py` pins TH-P2, TH-P3, TH-H2 and the stop target to `thresholds.md`'s wording.
- **Twin:** 616 pass at T-0177's head, 0 xfail. **`Twin()` numbers by column by default; `Wall(n, "row")` is kept for five tests. `RACK_BACKLASH_MM` 0.45 (0.20 and 0.70 counted); `seam_shift_mm` moves every pocket beyond a joint; at ±0.45 mm a joint `[assumed]` calibration stops on 5 to 18 of 24 four-column walls (no test yet: T-0216).** **`as_built.py` builds bins with shift, turn and scale errors; `cal_touch`, `set_level_offset`; `calibrate.Job` holds 0.5 mm over 11 cases at the mildest magnitudes only (T-0131; 0.66 mm at touch sd 0.100: T-0216). It reads `pocket_study.py` and `pick_head.py` constants by name.** `fail_next(command, error)` injects any ICD-03 error; `shutdown()`,
  `emergency_stop()`, `firmware_restart()` and a `state` (T-0100). `ENCLOSURE_ENDCAP_MM` 50 is behind Amendment 1 (82: T-0191). `test_icd.py` reads ICD-01
  and ICD-03: change document and twin together.
- **BOM register: 58 rows.** Columns `use` (machine / bench only / owned) and `required`
  (yes / if-not-owned / optional / owned). **Every bought row is `order: O-003`; owned rows are `none` (T-0120). A new
  bought row needs `order: O-003` and a `SPARES` entry in `build_bom.py` or `validate()` fails; then run
  `python3 lanes/bom/build_bom.py` to regenerate the order page (`--check` in the `bom` workflow fails on drift).**
  **O-003: 55 lines, 24 sellers, $944.10 needed, $1,042.16 all lines; machine total $893.76 for 47 rows; bench subset 35
  lines, $631.38; 22 lines in `UNPRICED`** (T-0204 wiring, T-0205 the rest; T-0214 sellers). `python3 lanes/bom/build_bom.py
  --changes <ref> [to]` prints lines added, dropped and changed with totals: the synthesizer uses it for
  `human/REVIEW.md` section 3. `bom-prices.yml` reads seller pages in CI; Zoro, StepperOnline and DigiKey refuse it.
- **Order point (T-0138):** `python3 meta/order_point.py` prints OP-1 to OP-14 (today 1 met (OP-13, emptily), 9 not met, 4 by hand;
  exit 0 until G2 is ticked); the `order point` workflow (dispatch only) points `op/<sha12>` at a commit and
  dispatches nine gate workflows there: **keep `workflow_dispatch:` in `board`, `demo`, `sim-twin`, `sim-klipper`,
  `sim-e2e`, `service`, `vision-real`, `fw-board`, `fw-pi-install`.** **Every line fails closed and `board` runs the script's `--test` (T-0215); the proving run with the merged script is T-0225. OP-8 read literally lists 43 machine rows with no instance (T-0220). OP-6's printed reason is stale since T-0135 (it tests an import); OP-6 stays unmet while `ACCEPTED` is not empty (C-713).** OP-7 reads
  the task IDs in `human/REVIEW.md` section 0's O-n table.
- **`release checks` (T-0114, T-0138; every pull request, not yet required: T-0220):** `lanes/qa/release_checks.py` fails on more
  than 16 `[assumed]` tags under `release/`, more than 1 unknown part ID (S-019), or a task at review or done without
  a finding, a run log named by `claimed_by`, or with a run id another task uses. **Keep `claimed_by` when a task
  goes to done.** Lower a baseline in the PR that removes a tag; never raise one.
- **The lock (T-0107):** `python3 meta/test_lock.py` in the `board` check (40 tests). **ADR-0028 (T-0211): a STALE lock
  holds nothing; `lock-sweep.yml` relabels it `orphaned` every 30 min; `pick` offers `resume=#N`; runs checkpoint, keep a
  Resume block and park at 90 min; a task orphaned twice is split.** `pick` refuses at the review cap (6).

## What happened this run

- Six PRs merged, each reviewed by a fresh reviewer session; checks green at merge.
- **T-0151 (demo, rework):** the D2F is drawn as read from its datasheet (a CI job renders the pages to branch
  `datasheets/latest`): room to stay untripped 1.8 mm nominal, 0.3 to 3.3; `bin_shell`'s switch room re-seated
  (`_switch_room()`; `bin_plug` 14.35 mm); the lift's T8 screw, coupler, nut and the pinion are models; a clicked
  lever names its switch; covers labelled. **Left:** `section_check.py` part 14 still uses the old lever and passes
  while wrong, and the tray nose's range does not trip every switch as read (mech, proposed); the nut is 25 mm
  `[assumed]` in 23.84 mm (mech, proposed); a stale `EVIDENCE` string in `cad/bought/d2f.py:64`.
- **T-0179 (elec):** see Electrical. Left for fw (T-0201), bom (T-0204: three motor cables), elec (T-0240), qa (T-0239).
- **T-0184 (app):** see Service. ICD-04 2c has nine fault causes (`shutdown`, `stopped` new).
- **T-0185 (vision):** see Recognition.
- **T-0208 (vision, resumed once):** see Photo station. ADR-0013 not amended; `lanes/vision/RECORD.md` decision 1
  rewritten beneath the headline.
- **T-0233 (app), partly:** recovery counts the wall after a restart; `replay.py` `KNOWN` emptied, 93 of 93. Its
  branch conflicted with T-0184 in ICD-04, `STATE_MACHINE.md` and `test_pickplace.py`; the synthesizer merged `main`
  in, kept both, and changed one assertion (the shutdown-while-gripping test now checks `wall_known`).
- New tasks **T-0235 (app, priority 1), T-0236 (bom), T-0237, T-0238 (vision), T-0239 (qa), T-0240 (elec)**; T-0201
  amended. Calls C-842 to C-892. No gate ticked. Parts lists unchanged (`--changes 0ac8f2a6`: no change).
- Not done this run: the digest's settled sections and `human/REVIEW.md` were edited in place, not rewritten from
  nothing (the digest is over its 150-line mark); `RECORD.md` notes were written by the merged tasks, not by the
  synthesizer; the published demo page was not opened.

## Ready queue

| Lane | Ready |
| --- | --- |
| app | **T-0235 (priority 1)**, T-0193, T-0219, T-0226 |
| bom | T-0204, T-0231, T-0232, **T-0236**. Waiting: T-0205 (on T-0204), T-0214 |
| cad | T-0183 (at review, #264), T-0188, T-0197, T-0202, **T-0217** (was waiting on T-0208). Waiting: T-0190 (on T-0189), T-0191, T-0192 (fable) |
| demo | **T-0152**, T-0218, T-0222. Waiting: T-0171 (on T-0192) |
| docs | T-0206, T-0162, T-0227. Waiting: T-0207 (on T-0206), T-0172 (on T-0192) |
| elec | T-0194, **T-0240** |
| fw | T-0201 (amended), T-0212, T-0213, T-0224 |
| mech | T-0189 (at review, #267), T-0186, T-0198, T-0203, **T-0228** (was waiting on T-0151) |
| qa | T-0225, T-0230, T-0234, **T-0239** |
| sim | T-0195, T-0216, T-0130, T-0196. Waiting: T-0229 (on T-0224) |
| sys | T-0173, T-0199, T-0200, T-0220 |
| vision | T-0221, **T-0237**, **T-0238** |

`lock.py capacity` is the live view.

Lanes at 4 or more ready: **create no task there until they drain.** Proposals not yet tasks are the lines marked
(proposed) in each lane's `INBOX.md`; the largest: **from R-20261210-1539: mech: redo `section_check.py` part 14 for the D2F as read and move the tray nose's range, then cad re-seats the nose; mech: fit the T8 nut (22 mm or more room), then amend T-0190; sim: the synthetic camera at the decided station (no longer waits); sim: the twin holds the starter until `measure_wall` and forgets on `power_loss` and `firmware_restart`; app: carry the firmware's `state_message` as `detail.message`, write a card off after a `wall_count` fault for a removed column, store and retake the station calibration (after T-0237); demo: a marker that shows the screw turning, the stale `EVIDENCE` string, strips to ±29.9; docs: a "controller stopped" prompt; sys: pin actions by commit in `vision-index.yml` and `demo-datasheets.yml`.** **From R-20261210-1249: cad: the cover-sensor seats and wire channels (T-0178), the cap's leaf, stop face, switch web and bumper (T-0180); fw: cap `x_max` by `wall_travel` or narrow the count's short side, lower X current or StallGuard during `MEASURE_WALL`, a shared measured-wall shim for batch timing, the DZ limits in `calibration_sim.py`; sim: the twin holds the starter until `measure_wall`, `calibrate.py` in line with ICD-03 section 6 (b); sys: pin actions by commit in the write-token workflows; demo: nested markers in `bound_text`, a `dependabot.yml`; mech: fit the lift nut (25 mm `[assumed]` in 23.84 mm of room), state the bin placement tolerance. From the run before: fw: `rig.cfg` and the 500-cycle script for B-002 stage 2, `firmware.bin` as a durable release asset, a batch-Klipper stall after a full no-trip search; sim: a TwinCamera failure switch with a `sensor_failed` scenario; app: read the cover loop's edges, the planner reads the wall from the catalog; mech + sim: split a joint's error into base gap and tooth spacing in ICD-01 section 6; demo: attention prompts on the glass; cad: a B-003 coupon for the M3 thread-forming screw; elec: the fuse soak at first build. Earlier: app: the app shell against a fake ICD-04 server; the service's stop path, retrieved-tray states and cover-loop read; a calibration job ported from `simulation/twin/calibrate.Job`; vision: the monthly gated refresh (after T-0185); demo: cable chains as rolling loops; sim: level offsets before floor touches, and `verify`; qa: a TH row for calibration, park-and-resume measured after two weeks** (all from the run before); **sim: the synthetic camera as a `Station` at ADR-0013 Amendment 1 (after T-0208), then vision's "station as amended" row; demo: sweep the wire and tube runs (after T-0179, T-0194); mech: ±2° held-card tilt as the head's target (from this run)**; **app: `release/software/install.sh`, run after the firmware's, tested in the `fw-pi-install` kind of container (from T-0158)**; fw + sim drop `TRAY_RELEASE` / `tray_release` / `TRAY_POP_MM` and
ICD-03 lines 43 and 116 in one PR; app: a deck pull that digs once per pocket, ADR-0008 to three tray bits; qa: TH-Y7
restated, B-006; fw: calibrating the end columns' outer walls with peel posts fitted, with ICD-03 section 6; app: the review
screen, park and calibration jobs; bom: a pre-wired switch; sim: `CameraEye` passing name_only, `spread` and
`fault` scenarios; demo: the head's bought parts, the display's mechanical drawing read through CI; cad: the reach motor's mount (after T-0203); sim: a test tying cad's `PLACE_ERR` to `RULE_SLACK_MM`;
sys: a repo-wide evidence-tag check; app: the planner choosing the scratch pocket by level; vision: monthly index refresh with a held-out test (after T-0185), index format 2, the empty-station locate; demo:
render the guide pictures, build the guide pages, move the station's strips; app: a help link, an empty-station
calibration step; sys: bench pages inside `release/`, MANIFEST rows for the guides; cad: a slicer run for filament mass;
mech: pressing the 3 mm pins, a drill guide for the M2 holes.

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003, B-004, B-005** (B-001 to B-005 all `Status: requested`; B-006 is being written by T-0230; B-002 gained the pump, polarity and firmware checks (T-0161) and three rail readings (T-0146); B-001 gained Part C, the screen's load (T-0146)). B-001 and B-002 need bought parts; Tyler orders once, at
  the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what changed
  in the parts lists since the last run (compare `release/bom/bom.csv` and `human/orders/` with the previous
  synthesizer's merge commit) and the unmet OP lines.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **ICD-02 after T-0179:** agrees with `base_layout.py` and ADR-0027 Amendment 1. Left: hold 0.4 A is in ICD-02 and not in the pin file (T-0201); the station's lights (T-0240).
- **The D2F as read (T-0151) against mech's check:** `section_check.py:697,756-757` is out of date and passes; `bin_shell._switch_room()` overrides it (mech, proposed).
- **T-0234 and T-0239 both edit B-001 and B-002; T-0194 and T-0240 both edit ICD-02.**
- **The base check against its sources (T-0186):** copied constants, no saddles; the X home channel runs through the
  tower base's end stop (x −117 to −111, y 153 to 177). T-0167 and T-0183 must leave it room.
- **Depth is five figures now:** 247 / 250 / 251 / 254 agree in ICD-01 and the architecture; **268 at the tower with
  the screen** is only in T-0144's finding (T-0200). Widths 634 / 850 / 1,066 are decided; twin and CAD draw 818.
- **Calibration, three statements:** ICD-03 section 6 (b) (cannot run, T-0210), `lanes/fw/calibration_sim.py`, and the
  twin's `calibrate.py` (runs; the one to write up). `machine.cfg` lets `GOTO_STATION` and `TRAY_RELEASE` follow a
  `CAL_TOUCH` and accepts one at grid position 1; ICD-03 and the twin differ on each. `max_offset` ±3.0 is tight.
- **ICD-04 against the rest (T-0219):** `covers.closed` ignores that ICD-02's loop also opens at a column joint or the
  end cap; intake `rejected` against ICD-06's `none`; `busy` is per cycle in `pickplace.py`. After T-0170 ICD-04 still names more than the service does (`add_column`, `column_missing`, `wall_changing`, `not_connected` have no API layer; cover-loop edges unread).
- **The lift near home: T-0129 (fw, merged) set the figures; T-0198 (mech) takes them into ICD-01** and confirms the two
  mech values fw assumed. `collide.py` uses fw's figures now (T-0135).
- **The reach as drawn against Amendment 3 (T-0203):** three points differ; lift plate through the cart plate envelope at the lowest pick; `[stepper_y] rotation_distance` is 40, needs 32 (T-0201); P-012 claimed by the mast cap and by ADR-0012's shell pieces (T-0202).
- **`check_pins.py` does not tie a name to its function** (swapped `PUMP`/`LIGHTS` passes) until T-0201.
- **Wall-end switch and striker are placed (T-0180, merged) but not drawn** (cad, proposed); losing values remain in `cad/parts/mast_cap.py:5`, `lanes/sys/RECORD.md:200`, ADR-0025 line 106, ADR-0015 lines 42 and 50 (T-0200).
- `press()` in `collide.py` still sweeps a 1.5 mm tray-release press (T-0222).
- **`simulation/camera` is behind ADR-0013 Amendment 1** (110 mm, old strips, no polarisers): every camera figure of T-0042 and T-0160 is for the old station (sim, proposed, after T-0208). A change under `simulation/camera/` now runs all of `vision real` (about 12 min).
- **Tray pop is gone from the drawing and the page (T-0182) but still in** the twin, `machine.cfg`, ICD-03 lines 43 and 116 and one `tray_release` label in `demo/template.html` (T-0218): remove in one fw + sim PR.
- **One numbering now (T-0177); old ids remain** in ICD-03 line 193, ICD-06 line 53, the interfaces README, ADR-0005 / 0013 / 0016, B-001, TH-H4 and `lanes/fw/calibration_sim.py:46` (T-0227).
- **The cart and the end cap after T-0223:** no travel-speed contact; a dead switch reading open still stalls on the stop about 40 s; a striker over about 2 mm short is accepted (fw, proposed); the service counts after a restart it recognises (T-0233) but not after one seen as a dropped link or while idle (T-0235); elec's normally-closed wiring is T-0194.
- **Calibration against joints:** `max_offset` ±3.0 against up to 1.8 mm of joints at four columns; stops on 5 to 18 of 24 walls at ±0.45 `[assumed]` (T-0210, T-0216, T-0226, B-006 by T-0230). Mech has not said whether a base sits off with its rack or only the teeth are off; that decides small against large.
- **Wall count, three statements:** the firmware's `_CC.wall_columns`, the service's own count from travel, the twin's formula; a test holds the service to the twin only. Twin clock 13 / 20 / 26 s against the firmware's 12 / 27 / 42 s (T-0229). `_GOTO`'s id bound uses `c.cols`, so a measured four-column wall still needs `cols` rewritten (T-0224).
- **T-0223, T-0224, T-0210 and T-0201 all edit `machine.cfg` and ICD-03;** T-0224 also edits the twin and `TIMES.md`.
- **Z home lever:** the D2F as read needs about 4 mm of room over its case and has 1.9 (T-0228, amended; waits on T-0151's rework). **The tray switch pocket (T-0182) does not fit the D2F as read** (T-0151 rework).
- **The head (T-0060, merged):** posts break ICD-03 section 6's 5 mm rule at the end columns' outer walls (fw,
  proposed); the carriage hole pattern is `[assumed]` and T-0168 did not confirm it (T-0202);
  mech's sections 11 and 13 still use 150 g.
- **T-0189, T-0198 and T-0196 all edit ICD-01;** T-0191 needs the twin's end cap at 82 (T-0177).
- **The blueprint against the decisions:** behind on the growing wall (T-0187 to T-0192, T-0171),
  the trays (T-0182), the bases (T-0183), the screen's text (T-0145), the photo station, the head's bought parts.
- **`sim pi parity` and `sim e2e` run only on their path filters:** not required checks; "green at one commit" needs
  the `order point` workflow (T-0138; T-0215 proves it on `main`). The `solidcraft` workflow is not a required check either.
- **`fw-pi-install` is flaky:** failed on `main` at 99be6f6, and again on #257's head b8e7949 (Moonraker asked `/printer/info` while Klippy was restarting: 503, connection reset); a re-run decided it. fw takes it with T-0213.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder
  rung 2). `cad/build.py` takes about 4 minutes; pin build123d 0.13.0.
- **Numbers:** next free ADR-0029. Next bench request B-006 (reserved). Next task
  **T-0241**. Next call **C-893** (workers: do not number calls). Next `S-` ID **S-060** (S-042 reserved for the cover
  sensor), `F-` **F-007**, `P-` P-012, risk RK-34. **Two runs took the same S- IDs this run: take IDs last, just before
  release, and check open pull requests.**
- **Run ids now carry the task id** (`pick` prints it); use it for the run log, `claimed_by` and the finding.
- **Runs die silently** (three workers on 2026-12-06 held every worker place for 65 h; only a synthesizer run frees them): push early; write the run log as you go; release as the last
  push. A stale lock with real work on its branch: start your branch from it. One fresh reviewer per PR when there
  are several (done this run: six in parallel, about 25 min; **never `git add -A` while reviewer worktrees exist
  under `.claude/`**); check `git branch --show-current` before committing. `blueprint-diff` is not required (C-328).

## Lane reports
All twelve at Proposed, none ticked by Tyler, none complete. Notes this run by the merged tasks: demo (counts, family table), elec (motors row: track 17HS15-1504S1 run 0.8 A hold 0.4 A, each motor on a 2 m cable; V3.0.1 output ratings `[assumed]` for the V3.0 board), vision (decision 1 rewritten beneath the headline: 112.8 mm, crossed polarisers, card not lowered).
No headline changed. No headline changed in a ticked report (none is ticked).
