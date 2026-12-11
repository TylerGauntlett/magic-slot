# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-11, run R-20261211-0948-synth (#312). **Six merges, in
this order:** T-0229 (sim), T-0191 and T-0217 (cad), T-0230 (qa), T-0232 (bom), T-0265 (app). None sent back. No
human input since the last run. **Arrived in review while this run worked, NOT reviewed by it:** #310 (T-0264, sim),
#311 (T-0234, qa). The next synthesizer starts with them.

**`sim e2e` is green again** since T-0229 (#302): the twin answers `CAL_TOUCH` beyond the starter before a count with
`E_UNKNOWN_POCKET`, as the firmware does (`simulation/twin/twin.py:691`). Every pull request merged after it had
`main` merged into its branch first and showed `sim e2e` green on that head. C-1120's exception (merging with that
check red) is over: a red `sim e2e` holds a pull request again. **T-0264 (#310, in review) was cut before this: the
next synthesizer merges `main` into it and reads what is left of it (`SET_POCKET_OFFSET` before a count, the pins).**

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-1074).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* **`sim e2e` green on
   `main` again (T-0229).** `simulation/e2e`: 135 tests at two, three and four columns, no xfail; real Klipper v0.14.0
   replays every stream (131), `KNOWN` empty, and refuses what the twin refuses (T-0195). `COVERAGE.md`: 83 of 103
   items. "At one commit" was shown once: `order point` run 48686220295 at bb880b3 (T-0225); not re-run since.
   Left: `E_REACH_LIMIT` is a Klipper-only test (sim, proposed); the sweep passes with **one** `ACCEPTED` line, not
   none (`lift-nut` against `tower1`, T-0248, which waits on T-0246).
2. *All six ICDs at Frozen.* All Draft. Freeze plan: `docs/interfaces/README.md` with the rows in
   `lanes/sys/findings/T-0154.md` (**four** index rows open: 2, 5, 8, 18). **Owners mark a document "ready"; the
   synthesizer freezes all six in one commit at G2.** What each still needs: ICD-01 (T-0196, T-0247, T-0255),
   ICD-02 (T-0240, T-0243), ICD-03 (T-0249, T-0260, T-0263; T-0224 done; fw has not marked it ready), ICD-04
   (T-0242, T-0261; T-0226 done, prose only; owner says "ready to freeze: no"), ICD-05 (T-0241, **T-0268**; section 3.11 agrees with `Machine.floor_from` since T-0265), ICD-06 (marked
   ready by vision; T-0237, T-0258).

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main`. F4 is "order, bench, build" (Tyler's G4). Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 11 and 12)

| | Override | State |
| --- | --- | --- |
| O-1 | Outside walls held by magnets | Drawn (T-0124); **ADR-0018 Amendment 2 (T-0188): lid 5 mm, top load 0.45 kg, not 2 kg.** **The page shows each cover coming off (T-0152, done).** The cover sensor is in the register (T-0232). Left: cover sensor seats (**T-0270**), lids one column wide between joint frames (T-0251) |
| O-2 | A screen showing the catalog | ADR-0025; wired, drawn, in the register, in ICD-04, in the blueprint, in B-001 Part C. Left: bench results only |
| O-3 | The top rail must do something | Drawn (T-0147). ADR-0027 cuts the rails per column: track rail in pieces (T-0187), top rail **T-0251 then T-0252** |
| O-4 | Every component lifelike, real dimensions | ADR-0026. 56 bought parts, 21 runs, 26 models (T-0151) |
| O-5 | The wall grows one 1 × 2 column at a time | ADR-0027 + Amendment 1. Rack in every base (T-0167), base joint (T-0187), **the bases' contents drawn (T-0183)**; firmware counts the wall (T-0169), service uses it (T-0170) **and forgets it on every restart route (T-0235)**, suite at 2, 3, 4 columns (T-0177). **the track motor rides the cart (T-0190, done).** **The 82 mm cap with the rack stub, leaf and stop is drawn (T-0191); a column added and a middle column removed run end to end (T-0229).** The rest: T-0251, T-0252, T-0253, T-0192, then T-0171 |

## What is settled

Each line points at where the figures live; read that file, do not copy figures from here.

- Baseline: stacked-pocket wall, one suction picker (ADR-0001). MVP: a 2 × 2 starter plus one column. Speeds (Q-008):
  100 cards filed in about 30 min; an overnight first pull. Remote access off the MVP (ADR-0011).
- CAD: build123d 0.13.0 (ADR-0004); CI rejects a part over 250 mm, drift from the lock, an unlisted part file.
  **`cad / build` takes 11 to 15 minutes in CI since 2026-12-10; its limit is 25 (C-969; why it slowed: cad, proposed).**
- **Form (ADR-0015, ADR-0018 + Amendments 1 and 2, ADR-0025):** enclosed stackable bins, trays out the front, top and back
  lift off on magnets, **lids 5 mm carrying 0.45 kg anywhere on top (`cover_check.py` `LOAD_LIMIT_KG`; Amendment 2's "0.06 mm" slack is wrong, 0.016: T-0251),** a touch screen on the tower front (frame T-0144: 21 mm proud, 268 mm deep at the tower).
- **ICD-01 as drawn (T-0094):** tray floor 4.8; depth 247 / 250 / 251 / 254; 275 tall; lift ±0.5 mm at a calibrated
  travel height; travel lip 43.1; storage 17 / 29 / 41; scratch 2 and 8 by column (twin still 20, 21: T-0196). **Home (T-0198, ICD-01 section 4, `lanes/mech/lift_tolerance.py`): the ceiling budget closes with 0.15 to 0.28 mm
  to spare, only with the stop tab under the tower lid on down-only slots, set against column 0 with the switch's
  feeler (a fixed tab misses by 0.68); relief under a bin 0.37 mm (fw assumed 0.3: T-0249). Section 5: land webs,
  the lid row (5 mm carries about 0.5 kg with the lift's budget; 2 kg needs 8 mm; **decided 5 mm and 0.45 kg, T-0188; lines 190 and 283 still say ADR-0018 quotes 2 kg: T-0247**). **Home switch as read (T-0228): the D2F lever stands up to 4.1 mm above its trip with 1.0 mm of room, so at travel it rides the ceiling pressed up to 3.1 mm at ≤ 0.25 N and trips only on the tower tab (Y_bin 178.8); lead-ins 1.0 × 45°, gaps ≤ 2 mm; the highest-OP switch (≥ 5.9) goes there; tray nose M2 × 8, feeler 0.15. Hinge `[assumed]`; the ride is contact physics (T-0234 bench); review's gaps T-0255; cad draws T-0253, T-0254.** Not budgeted: the tower standing
  low against `dz_max` 0.9, and where a joined bin may sit (T-0247).**
- **Mechanics (ADR-0016 + Amendments 1 to 4):** fixed beam, lift tower at the left, track rail in the base, one-piece
  mast, level pitch 100 mm, roller follower in the top rail. Held card: the track moves only with the cup at or
  behind the rule line, in the CAD checks, the twin and the firmware (T-0122). Reach (Amendment 3): MGN7H, NEMA 11,
  three idler pairs, drawn (T-0168). **Amendment 3 C6 (T-0203) settles the reach as drawn:** tip idler kept
  (belt 2.12 mm from the lintel), idlers held with retaining compound; **the cart plate ends at y 208 and a
  printed bridge (web y 198.55 to 208, foot under z −35.2 with a 28.8 mm mast socket) carries the mast** because
  the lift plate crossed the cart plate at the lowest pick; reach motor on a 4 mm printed plate lapped on the root
  block; head 27 g as drawn in part 13 and the follower rows; **follower load 2.74 to 3.68 N as drawn** (ADR-0016
  lines 42, 386 and ADR-0027 still say 1.94 to 3.15). Review left the lap joint, countersink edges, the lift
  motor's carrier and one tag (T-0246); cad has not drawn any of it (T-0248); fixings T-0202. Trays (Amendment 4): magnet pair and a 4 mm lip;
  the seated switch sits in a printed `bin_plug` (T-0182), re-seated for the D2F as read (T-0151).
- **The growing wall (ADR-0027 + Amendment 1, ICD-01 sections 2, 3, 6):** printed rack in every base, a pinion on a
  17HS15-1504S1 riding the cart; `rotation_distance` 62.61; **motor axis y 203.62 and backlash 0.45 mm (0.20 to
  0.70) are in ICD-01 section 6, ADR-0027 and `section_check.py` (`S.TM_Y`) since T-0189; ADR-0027's "203.35 or
  less" bounds the rack's tips, the axis may go to 203.97**; end cap 82 mm; widths 634 / 850 / 1,066. Numbering by
  column: trays 10, 11, 12; station 7 over bay 1 (twin, ICD-01, `machine.cfg`, service: T-0177).
- **The track drive as drawn (T-0190, `cad/parts/track_motor_mount.py`, `cad/bought/nema17_39.py`):** the 39 mm
  17HS15-1504S1 hangs shaft down at x +85.85, y 203.62, z −42 to −3 on a printed `track_motor_mount` (74.5 × 42.3 ×
  8 mm, part P-029); KHK SS1-20A pinion hub up, meshing at 0.45 mm backlash (asserted against `S.BACKLASH_NOM`);
  cap-side overhang 107.0. **Contact ratio 1.16 at the nominal axis, 0.82 at the far centre tolerance, only the
  nominal asserted (mech, proposed).** **The cap is drawn at 82 mm (T-0191, `bin_shell.py` `cap_fit()`, `cad/tests/test_end_cap.py`): rack stub, 57 × 2 mm leaf, a stop face on the motor axis (y 199.6 to 207.6, z −50 to −42, not yet in ICD-01: mech, proposed); the cap base's saddle is gone; its top socket is kept 32 mm in until T-0252 (amended); what-if 6 and the four `ACCEPTED` lines are deleted. Drawn wall 850 × 247 × 275 at three columns. The wall-end switch is still not drawn; `RUNS_ON` exempts the pinion from all of `bin_cap_base`.** The arm has no fixings and the set screw's access is
  unchecked (T-0248, amended). Not drawn: bin 1's PETG floor patch (cad, proposed).
- **The reach's fixings (T-0202):** rail and carriage holes tagged from HIWIN's catalogue (`cad/bought/mgn7.py`);
  rail and carriage screws M2 × 5; plate bolts counterbored (heads at y 196.5); contact seats to Adafruit 5467's
  drawings, flange on a step plus CA glue; mast cap P-027, root block P-028, P-029 and P-030 reserved; six
  lift-against-cart interferences at the lowest pick are strict xfails in `cad/tests/test_reach.py` (T-0248).
- **The bases (T-0089 layout; drawn by T-0183, `cad/parts/bin_shell.py`, `cad/tests/test_base_fit.py`):** three base
  pieces (`bin_base_pi`, `bin_base_board`, plain `bin_base`), a PETG `bin_board_tray`, `bin_shell_cam` for the first
  bin (camera slot 24 × 3). Pi on a shelf from y 64; regulator DDR-15G-5 flat at x 50 to 140; X home wire in a
  3 × 2 mm floor groove; pump on rubber feet in collars; valve and tee on cable ties; plain 10 mm jack hole. The
  regulator is drawn at real size, not T-0089's box. **`lanes/mech/base_layout.py` is stale against it (T-0186);
  ICD-02 section 7 too (T-0243).** Not drawn: the PETG floor patch of bin 1 (T-0190, amended).
- **Electrical (ICD-02, ADR-0005 Amendments 1 to 3, ADR-0019 revised by T-0194):** trays Pi GPIO 17 / 27 / 22; cover
  loop `^PA0`; **the five position switches (X, Y, Z home, cup, wall end) are wired normally closed and read `^PIN`
  with no `!` in ICD-02 section 2, `machine.cfg`, the tests and ICD-03 (T-0244): pressed and a broken wire both
  read pressed. Old polarity remains only as text in ADR-0005 line 212, ICD-02:63, ADR-0019 lines 286 to 288
  (T-0240) and B-002's `rig.cfg` (T-0234).** Pin file held to ICD-02 by `check_pins.py` (18 pins; **check 7 ties
  each name to its function, check 8 refuses a board pin written directly, check 9 holds polarity**). Wires W01 to
  W23 in section 8; **one 4 A ATO fuse (Littelfuse 0287004, holder Del City 78325), every power wire 18 AWG sized
  for the adapter's 5.6 A, small wires 24 AWG high-flex, 23 to 33 lever connectors (buy 30), about 64 soldered
  joints at the bench only, a meter check at the jack, contact current about 0.1 mA accepted with a 1,000-press
  bench test, joins allowed on a moving body past the chain's clamp.** Track motor run 0.8 A, hold 0.4 A; reach 0.49 A; lift 0.306 A: **all in the pin file and checked against what
  Klipper programs (`driver_currents.py`, T-0201), not yet against ICD-02 itself (T-0249)**; three 2 m motor cables. Station lights 1.2 W, 0.24 A (ICD-02 still carries
  pointers: T-0240).
- **Pick head (T-0060):** cage, sprung plunger, mount plate, peel posts on x; 27 g.
- **Photo station (ADR-0013 Amendment 1, T-0088, T-0208):** over bay 1 (id 7); card at travel height Z 142.8, lens
  Z 30.0, 112.8 mm, 30.7 px/mm; crossed polarisers `[assumed]` until B-001; two 75 mm strips at ±29.9, 1.2 W. The
  card stays at travel height and software finds it from its calibrated place and an empty-station picture (ICD-06
  section 1a); **not in `recog` yet: T-0237**. The B-001 stand is drawn (T-0061). **The station is drawn in bay 1 (T-0217, `cad/parts/photo_station.py` `bay_furniture()`, `assembly._station()`): camera on 18.45 mm bosses with the lens kept at Z 30.0 (ADR-0013 Amendment 1 and ICD-06 section 1 still say 15.5: T-0269), lens 6.15 mm off the hole pattern, strips at x 6.1 and 65.9 in a channel 27.2 to 32.45, no floor or lip at position 7, camera outline from the maker's drawing (branch `datasheets/camera`, workflow `cad-camera-drawing`). DEFECT merged with it: the camera cable drops through the floor at y 135.5 to 155.5 into an open 1.5 mm groove behind y 128, 2 mm above the cart plate (T-0269, priority 1). `retriever_envelope.pockets()` skips the station's two positions.** Field figure 146.6 × 84.1 should be 150.0 × 84.4 (T-0237, T-0240).
- **The base joint (T-0187):** two pins, a snap latch released with a 2 mm hex key, a contact seat on both faces, a
  seam saddle, a leaf; track rail 543 + 216. The cap base's old saddle is gone (T-0191).
- **Architecture (T-0097, T-0139):** build stages follow the one order; Cost section says about $710, the register
  $1,118.79 and rising; line 40 still says 2 kg on the lids (T-0200). `docs/risks.md`: 33 rows.
- **Which document wins (ADR-0021):** Tyler > bench > ICD > owning lane's newest ADR > the rest. A part's position is
  stated once, in cad's manifest. Only the synthesizer or a human-assist session writes a bench verdict.
- **One order, at the order point (Tyler 2026-12-04; ADR-0023).** Never shown as awaiting approval. The order is one
  generated page, O-003: `human/orders/order-03-one-order.md`; never edit it by hand. **Today: OP-13 met (emptily),
  OP-14 partly, OP-1 to OP-12 unmet.**
- **Firmware:** **reach `rotation_distance` 32 (16-tooth pulley, T-0201; was 40); `HOME` is checked against the
  travel rule; the Z first-approach ceiling is about 12.6 mm/s with mech's relief, ICD-03 still says 18, the
  configured 10 holds (T-0249).** Stock Klipper and Moonraker, versions pinned in `release/firmware/versions.env`; any fault switches
  everything off and needs `HOME`. `CAL_TOUCH`, `SET_LEVEL_OFFSET` (T-0128); ICD-03 section 6 (b)'s opposite-wall
  centring cannot run (T-0210). `MEASURE_WALL` (T-0169, T-0223): before a count only the two-column starter is
  allowed; **about 18 / 49 / 80 s as the macro runs it (`simulation/twin/TIMES.md`, T-0229, `[derived from assumed]`); ICD-03:45 and `machine.cfg:706` still say 12 / 31 / 50 (T-0249, amended)**; faults `E_WALL_COUNT`; cover loop open gives `E_COVER_OPEN`. **Every pocket, the station and every `CAL_TOUCH` point is reached with the last track move to +X (T-0224): `_GOTO` passes a target on its left by `_CC.arrive_over` 1.0 mm and comes back; placing along the wall 0.24 mm, not 0.94; 2.7 s per 100 cards at three columns `[derived from assumed]`; ids 1 to 48 are pocket ids held to the measured wall by the X limit (`c.cols` is read by no macro: T-0263); `TRAY_RELEASE` checks the cover first; `ruled` and `over` use different thresholds (T-0263).** `release/firmware/install.sh` (T-0158) passes twice on arm64 Debian 13 in
  CI; not on the Pi OS image (T-0213). **T-0212: the install places a pinned index release (`INDEX_TAG` and two SHA256s in `versions.env`) in `~/card-catalog/index/`, one earlier pair in `previous/`, offline through `incoming/`, exit codes 2 and 3; guide pages the same way but `GUIDE_TAG` is empty (nothing publishes them: demo, proposed). Review defects: the archive check at lines 372 to 373 is bypassable under `pipefail`, a re-run puts the pin back over a newer index, the swap is not atomic (T-0256). ICD-06 section 5 is behind (T-0258).** **A macro refusal that changes name
  or order, or a typo in a macro body, now turns `sim e2e` red (T-0195).**
- **Service:** `pytest software` 320. **ICD-04 is stated twice: the document and `software/app/openapi.yaml` (24 endpoints, 11 error codes, OpenAPI 3.1), held together by 14 tests in `software/app/test_icd04_openapi.py` (workflow `service`); six vocabularies are compared, the rest and `?` against `required` are not, and nothing checks the file against the service (T-0261; app, proposed). Fields renamed: `wanted`, `place`, `missing_cards`, `items`, `rows`.** A firmware shutdown ends in `FAULT` and `fault_cleared`
  restarts, homes and looks for the card (T-0184). **T-0235: the service reads `_CC.wall_columns` before trusting
  its own count (not homed means forgotten), so a restart seen as a dropped link or while idle is followed by a
  count; Stop now during a recovery ends `FAULT stopped` and is never restarted; a dropped link that is not a
  restart does not recount. Left: `check_columns` skips that read, and a silent restart in mid-cycle costs one
  refused move (T-0242). `wall_status` reads the firmware on every `/status`.** **T-0193: an exact reading is
  matched against a name-only card's candidates through the ICD-05 view `card_option` and settles the card as
  exact; soak at 0 / 50 / 100 % wrong best guesses `[assumed]`. Defect: on a score tie a name-only card with a
  wrong best guess wins over an already-exact card of that printing (T-0241).** Columns: counted after the start-up
  `HOME` and when covers close; ids stable when a column is added (T-0170). **Calibration is real (T-0226): `software/service/calibration.py` subclasses the twin's `calibrate.Job` (renaming its methods breaks the service) and runs by itself after any count that leaves a column `uncalibrated`; a stopped run returns to `IDLE` and is tried again at the next count; the kept floor is the touched one only for an empty pocket within 0.15 mm of land − 37.8 `[assumed]`, else land − 37.8; levels only rise on a partial run; trays read until two agree within 0.5 mm; "which column was taken" survives a restart as a second `absent` row. `pytest software` 320. **T-0265: one floor rule in ICD-05 3.11 and `Machine.floor_from` (an earlier floor stays while the land is within TH-H1 0.15 mm `[assumed]` of the earlier land, else it follows the land at the recorded depth); the level row is committed as it is sent (`on_level`); `Job.tray` takes four readings at most; a stopping check is tried `CHECK_TRIES` = 2 times, counted in memory, then waits for `check_columns`; seven tests run the real job's stop and fault paths. `pytest software` 328. Review: the deadband's reference creeps (`top_z` is overwritten each job), stale docstrings, untagged figures in 3.11 (T-0268).**
  ICD-04 names four things the service lacks (`reject_tray_full`, `retrieved_tray_full`, `unavailable`, `retrieved_tray_not_empty`: app, proposed).
- **Recognition:** full index in CI (T-0074): 102,848 faces; release `index-20261204` (T-0209); 1,500 photos on the
  full index: 0 confident and wrong, 52.4 % to review (T-0185); `publish` only on `rebuild-full` behind the photo
  gate; no audit gate or schedule yet (T-0238). Real cards through the synthetic camera (T-0160): 0 of 2,800
  confident and wrong, on the old station; the job passes on a cache miss (T-0221).
- **Pass thresholds** (`lanes/qa/thresholds.md`, all `[assumed]`). Simulation is evidence for logic and geometry,
  never contact. Judgment calls up to C-1176 are in `human/REVIEW.md`.
- **Guides (T-0115, T-0116):** step format in `release/guide/STYLE.md`; the reader solders at the bench (about 64
  joints since T-0194) and taps M2, never cuts metal. **`ASSEMBLY.md` follows the base joint, the base pieces and the bench soldering (T-0206; 23 steps, parts table 50 held against the drawn wall as a warning); undrawn pieces are `OPEN` lines. `STYLE.md:18` and `lanes/docs/RECORD.md:26` still state the old soldering rule; `bin_board_tray` is missing from the table (T-0257). `pytest lanes/docs` is not in CI (qa, proposed).** **`SETUP.md` (14 steps: board flash as chapter 1, card data, calibration) and `USER_MANUAL.md` (20 steps: filing, retrieving, a stuck card, card-data update) are drafted from ICD-03, ICD-04 and the wireframes (T-0207); one microSD card for board and Pi; the hard stop is the 24 V plug. Review left a flash step with no wait and six smaller defects (T-0267); T-0162 writes SETUP chapters 2 to 4. `ASSEMBLY.md:61` "nothing is cut with a saw" is false since T-0205 (T-0257, amended).** **Pocket ids by column everywhere live (T-0227); `release_checks.py` check 6 fails an old id but only in the plainest wordings (qa, proposed); `lanes/cad/RECORD.md:14`, `lanes/elec/RECORD.md:8`, `lanes/sim/RECORD.md:23` and `simulation/twin/README.md:44` still carry old statements.**

## Built and checked

- **Blueprint:** 147 instances of 78 parts after T-0217 (143 of 75 before) (re-read from `cad/out` or `demo/blueprint.json`, do not
  trust this figure). 56 bought parts, 21 runs, 26 models. The four new base parts have no label (T-0218). A PR
  that moves a cad part must run `python3 demo/cad_sync.py`. **The page has a Covers off control: eight covers, one at a time, on `bin_shell.COVER_OFF` poses carried in the manifest as `comes_off` (T-0152); a new cover piece kind needs a `COVER_OFF` entry.** Page tests: 76 in `demo/tests`; CI runs them with a
  browser (`DEMO_BROWSER_REQUIRED=1`; `npm ci --prefix demo` first). Never commit PNGs.
- **Collision sweep (T-0135):** `ACCEPTED` in `simulation/blueprint/collide.py` lists **one** known conflict
  (`lift-nut` against `tower1`, owner T-0248); 5,685 moves. The job fails on any other conflict AND
  on a listed one that stops happening: whoever clears it deletes its line in the same pull request. **`demo/cad_positions.json` "conflicts" lists four station parts "in the path of the head" that the sweep does not find (T-0271).** Gaps: a riding
  component left out of `moving()` fails no test; `collide.json` has no counts for OP-6 (T-0222). Wires and tubes
  are not swept.
- **End-to-end suite:** see G2 criterion 1. Workflow and check-run `sim e2e` (builds Klipper), also in `sim pi
  parity`. `replay.py` switches off batch Klipper's stop-on-error by patching `GCodeDispatch._respond_error` at run
  time (sound for v0.14.0; a tag bump that renames it fails loudly). Every stream starts `HOME` then
  `MEASURE_WALL` (written `; not sent` plus a `_SIM_WALL` shim). A new firmware parameter must be read as
  `params.X` in its macro or the replay calls it unknown. **`simulation/e2e/COVERAGE.md` is generated: two PRs
  that both touch the suite conflict in it; run `python3 simulation/e2e/coverage.py` after merging `main`.**
    `pytest simulation/klipper`: 53 tests locally in about 4.5 min. `replay.py` also patches `gcode_button` (`GO_ON`) so batch Klipper meets the striker (T-0229). `test_thresholds.py` pins TH-P2, TH-P3, TH-H2.
- **Twin:** 792 pass, 2 skipped, 0 xfail. **Cover loop (T-0229, `twin.py:234`, `test_cover_loop.py`): nine commands check it first; opening it leaves the twin not homed with a wall count of 0; a cover opens between commands, only `MEASURE_WALL` can be interrupted. `catalog.new_db` writes `pocket.column_no`. `measure_wall` reports travel on the firmware's 0.5 mm grid. `simulation/e2e/test_wall_changes.py`: a column added mid-collection, a middle column off and back, at four columns.** **`Twin.wall_columns` is real (T-0245): 0 until `measure_wall` and after `power_loss`, `firmware_restart` or a wall change; `goto_pocket` and `cal_touch` are held to the starter before a count; a bare `Twin` driven past column 5 must `home()` then `measure_wall()`; the service's stand-in is gone. `travel_path` takes `over=` (T-0224). Calibration pins (T-0259): the bar is judged on the offsets the twin holds; the station's 1.0 mm holds at print sd 0.14 (0.970) and fails at 0.15; failing-side figures held within ±5 % over 48 walls, so a twin change that shifts the random stream can trip a pin (move the pair); tidy-ups T-0264.** Numbers by column by default. `RACK_BACKLASH_MM` 0.45 (0.20 and 0.70 counted).
  `as_built.py`, `cal_touch`, `set_level_offset`, `calibrate.Job` (T-0131; **T-0216: a joint enters the bin fit as a step ≥ 0.2 mm; `Job.run` sends `MEASURE_WALL`; holds 0.5 mm to touch sd 0.070 and give ±0.9, pinned failing at 0.080 and ±1.2 `[computed from assumed]`; four columns stop at 0.75 mm joints; the station's 1.0 mm bar is unpinned: T-0259**). `fail_next`,
  `shutdown()`, `emergency_stop()`, `firmware_restart()`. `ENCLOSURE_ENDCAP_MM` 50 is behind the drawn 82 (sim, proposed, after mech puts `rail_x0` on the tower datum: moving it alone breaks `section_check.py` part 12). `test_icd.py` reads ICD-01 and ICD-03: change document and twin together.
- **BOM register: 90 rows (T-0232: S-042 reed sensor, S-077 wire, S-080 heat-shrink).**
  Every bought row is `order: O-003`; a new bought row needs that, a `SPARES` entry in `build_bom.py` and a drawn
  part or an exclusion in `demo/components.json`, then `python3 lanes/bom/build_bom.py` regenerates the order page
  (`--check` in the `bom` workflow fails on drift). O-003: 87 lines, 30 sellers, $1,285.01 needed, $141.70
  optional, $1,432.57 all lines; machine total $1,229.98 for 76 rows; bench subset 40 lines, $737.37; **3 lines in
  `UNPRICED`** (grommet, PLA, PETG). S-042's US price is the 2026-12-10 read and is in `RECHECK`. Add-on column kit: $54.07 of the order, $95.94 alone
  (`build_bom.py`; magnet share understated). Rails and the lift screw are cut by hand (C-1078). Sixteen rows are
  Zoro pages only a session can read. Review left (T-0266): S-055, S-058, S-059, S-075 outside the bench subset;
  stale S-041, S-020 and shipping text; cut-to-order price unread. `--changes <ref>` prints what changed (now
  `use` too): the synthesizer uses it for `human/REVIEW.md` section 3. Zoro, StepperOnline, DigiKey, Home Depot,
  Parts Express and Newegg refuse the CI reader.
- **Order point (T-0138, T-0225):** `python3 meta/order_point.py` prints OP-1 to OP-14 (1 met, 7 not met, 6 by hand: OP-11 is by hand now that three guides have steps); **the dispatched run 48686220295 at bb880b3 printed 3 met (OP-2, OP-12, OP-13), 10 not met, 1 by hand; eight of nine workflows green, `fw-pi-install` red on the Moonraker race in `test-install.sh` section 1 (T-0213, amended). OP-6 counts exceptions by pair; `--test` is fail-closed.** The
  `order point` workflow (dispatch only) dispatches nine gate workflows at one commit: **OP-2 would fail today (`sim e2e`).** **Keep `workflow_dispatch:`
  in `board`, `demo`, `sim-twin`, `sim-klipper`, `sim-e2e`, `service`, `vision-real`, `fw-board`,
  `fw-pi-install`.** OP-7 reads the task IDs in `human/REVIEW.md` section 0's O-n table. OP-6 stays unmet while
  `ACCEPTED` is not empty (C-713).
- **Trigger paths (T-0199):** `lanes/sys/check_trigger_paths.py` runs in `board` (with `--self-test`; it installs
  PyYAML): a test that reads a file outside its workflow's `paths` fails the pull request; the fix is an entry in
  both `paths` lists or an `ALLOWED` row with a reason. It misses variable and f-string paths, dotted imports,
  `working-directory:`, `.iterdir()`, `python3 -c` and `paths-ignore` (T-0250).
- **`release checks` (every pull request, not yet required: T-0220):** fails on more than 16 `[assumed]` tags under
  `release/` (at 16 now), more than 1 unknown part ID, an old pocket id in a live document (check 6, T-0227), or a task at review or done without a finding and a run log named by
  `claimed_by`. **Keep `claimed_by` when a task goes to done.**
- **The lock (T-0107, ADR-0028):** a STALE lock holds nothing; `lock-sweep.yml` relabels it `orphaned` every 30
  min; `pick` offers `resume=#N`; runs checkpoint, keep a Resume block and park at 90 min; a task orphaned twice is
  split. `pick` refuses at the review cap (6).

## What happened this run

- Six pull requests in review, each read by a fresh reviewer in its own worktree. **All merged:** #302 (T-0229),
  #297 (T-0191), #306 (T-0217), #308 (T-0230), #307 (T-0232), #309 (T-0265).
- **#302 first** (C-1172): `main` merged into its branch, `COVERAGE.md` regenerated, `sim e2e` read green on that
  head, merged. Then `main` was merged into each remaining branch and its checks read before merging.
- **#306 merged with a defect** (C-1173): the camera cable's route (see Photo station). **#308**: the strap's
  length corrected on its branch by the synthesizer (1.2 → 1.5 m, C-1174). **#307**: the worker had already merged
  `main` and renumbered its heat-shrink S-078 → S-080.
- New tasks **T-0268 (app), T-0269 (cad, priority 1), T-0270 (cad), T-0271 (demo), T-0272 (elec, waits on T-0269),
  T-0273 (qa, priority 1)**. Amended: T-0249, T-0252, T-0257, T-0266. Calls C-1126 to C-1176. No gate ticked.
- Parts lists, `--changes 0820b10d`: S-042, S-077, S-080 added, none dropped or swapped, S-041's text.
- Not done this run: #310 and #311 not reviewed; the published demo page was not opened (the page reader refuses
  it); `human/REVIEW.md` section 5 only added to; this digest was edited section by section and is still far
  over the 150-line mark (sys, proposed: shorten both); lane `RECORD.md` files got status notes only, except cad's
  width figures. The `order point` workflow was not dispatched.

## Ready queue

| Lane | Ready |
| --- | --- |
| app | T-0241, T-0242, T-0261, **T-0268** |
| bom | T-0236, T-0266 (amended twice), T-0214 |
| cad | **T-0269 (P1)**, T-0251, T-0197, **T-0270**. Waiting: T-0252 (amended), T-0253 (on T-0251), T-0254 (on T-0253), T-0192 (fable; on T-0251, T-0252), T-0248 (on T-0246) |
| demo | T-0218, T-0222, T-0262, **T-0271**. Waiting: T-0171 (on T-0192) |
| docs | T-0257 (amended twice), T-0267, T-0162 |
| elec | T-0240, T-0243. Waiting: **T-0272** (on T-0269) |
| fw | T-0256, T-0249 (amended), T-0213, T-0263. Waiting: T-0260 (on T-0249) |
| mech | T-0246, T-0247, T-0255, T-0186 |
| qa | **T-0273 (P1)**, T-0239. In review: T-0234 (#311) |
| sim | T-0130, T-0196. In review: T-0264 (#310; cut before T-0229 merged) |
| sys | T-0173, T-0200, T-0220, T-0250 |
| vision | T-0237, T-0221, T-0238, T-0258 |

`lock.py capacity` is the live view. Lanes at 4 or more ready: **create no task there until they drain.**
Proposals not yet tasks are the lines marked (proposed) in each lane's `INBOX.md`. The largest: **mech:** `rail_x0` on the tower datum in `section_check.py` part 12 and the cap's stop face in ICD-01 section 6 (T-0191; sim's cap constant waits on it); bring the track mesh's contact ratio over 1.0 across the centre tolerance (0.82 at the far end, T-0190) and gate it; redo
`section_check.py` part 14 for the D2F as read and move the tray nose's range; fit the T8 nut (25 mm `[assumed]` in
23.84 mm); the pre-wired D2HW-C211M against the D2F seats (16 fewer solder joints). **sim:** the twin's cap to 82 (after mech); the replay's clock tolerance and the pending `during=` (T-0229 review); a broken-switch-wire fault in the twin; the synthetic camera
at the decided station; the cover loop in the twin; `triggered_prior` and `endstop_stuck` end to end;
`catalog.diff` by `card_option`. **app:** recalibrate a shifted column; ICD-04's calibration surface and card-data update requests (with T-0261); the service half of the ICD-04 contract test; the four ICD-04 names the service lacks; read the index and guide from `~/card-catalog/` (after T-0258); merge a `none` re-read with its missing row when a person names it;
`release/software/install.sh`; the app shell against a fake ICD-04 server; store and retake the station
calibration (after T-0237). **fw:** publish `firmware.bin` as a pinned release asset and say what the board shows while flashing; a message when the install skips a wrong-checksum file; whether the step to 0.4 A hold moves the cart (first-build check); assert `wall_columns` is 0 after `FIRMWARE_RESTART`; `rig.cfg` and the
500-cycle script for B-002; drop `TRAY_RELEASE` with sim in one PR. **cad:** whether the board's microSD slot is reachable closed (with mech); F-008 socket heads in the cradle and cage, `bom_id`s for the new rows, `bin_plug` in the print count; bin 1's PETG floor patch over the parked track motor; recount the report's part numbers against P-012 to P-026; a round 6.4 mm cord hole so the grommet can be priced; the wall-end switch drawn and swept past the leaf (after T-0255); the lens polariser's holder;
the cap's leaf, stop face and switch web; clamp points beside lever connectors on moving bodies. **qa:** widen release check 6 past role-word-then-id wordings, drop its `eval()`, read lane records; a land-to-floor depth reading for the service's bare-floor rule; dispatch `order point` once with `off_main=true`; reword OP-10's reason at `release_checks.py:257`; `pytest lanes/docs` in `release checks`; the trigger-path checker inside `order-point.yml`; the 2020 rail's lip land and printed heights in B-003; the
meter check, 1,000-press and pull tests in B-002 stage 1. **demo:** build and publish the guide pages as `guide-pages.tar.gz` on a `guide-YYYYMMDD` release (fw then pins it); the cable loop as a rolling bend; the head's
bought parts; build the guide pages. **sys:** whether `[derived: …]` and `[verified in repo: …]` join the allowed evidence tags; P-027 to P-030 into ADR-0012 and ADR-0016:453; pin actions by commit in the write-token workflows; a repo-wide
evidence-tag check; shorten `human/REVIEW.md` section 5.

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003, B-004, B-005 and B-006 Part A** (B-001 to B-006 all `Status: requested`; **B-006 (T-0230) asks for one `bin_base_board` and one `bin_base`, columns 1 and 2; a cad change to either base before Tyler's result makes his prints stale: say so in the finding; five page defects in T-0273**). B-001 and B-002 need bought parts; Tyler orders once, at the order point. **Never show an
  order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what changed in the parts lists since the last
  run and the unmet OP lines.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **The lid's load is decided (C-970): 0.45 kg, 5 mm.** Still saying 2 kg: `docs/ARCHITECTURE.md:40` (T-0200),
  ICD-01:190,283, `lift_tolerance.py:157`, `lanes/mech/RECORD.md:183,264` (T-0247), ADR-0018 lines 220, 251
  (T-0251). `bin_shell.py` now imports `lift_tolerance.py`, which assumes a 196 mm lid (drawn: 216 until T-0251).
- **The Z home switch as read against the drawing:** `cad/parts/beam_root.py`, `bin_shell.py` (`S.tip_lo`),
  `demo/cad_positions.json:2515,2532,2549`, ADR-0016 lines 751 to 782 and B-002:493 carry the old seat, M2 × 6 and
  the 0.25 feeler; `section_check.py` keeps both (`T0182_*`) until T-0254. T-0188's finding puts the tab at y 180;
  T-0228 moved it to 178.8 (T-0253 follows T-0228).
- **ADR-0016 C6 against the drawing:** `retriever_envelope.py:133,136,162,165`, `mast_cap.py:36` (`BACKSTOP` 0.2,
  wants 0.3) and `demo/components.json:201,3382` show the old cart plate and drop bracket (T-0246 then T-0248).
- **T-0240 and T-0243 both edit ICD-02; T-0234 and T-0239 both edit B-001 and B-002; T-0249, T-0260 and T-0263 edit
  ICD-03 (T-0263 also `machine.cfg`); T-0263 and T-0264 both touch `simulation/e2e`; T-0248 edits `collide.py`'s `ACCEPTED`; T-0269 and T-0270 both edit `bin_shell.py` and `demo/cad_positions.json` (as do T-0251 to T-0254); T-0268 and T-0241 edit ICD-05; T-0272, T-0240 and T-0243 edit ICD-02; T-0273, T-0234 and T-0239 edit the bench pages; T-0196, T-0247 and T-0255 edit ICD-01; T-0246, T-0255 and T-0254 edit
  `section_check.py`; T-0247 and T-0255 edit `lift_tolerance.py`; T-0237 and T-0258 edit ICD-06; T-0213 and T-0256
  edit `release/firmware/`; T-0251 edits `bin_shell.py` (new lid pieces need `COVER_OFF` entries); T-0241, T-0242 and T-0265 all edit `pickplace.py`; T-0241 and T-0265 edit ICD-05; T-0257, T-0267 and T-0162 edit `release/guide/`; T-0232, T-0236 and T-0266 edit `build_bom.py` and regenerate the order page (merge `main`, keep both rows, run `build_bom.py`).**
- **Depth is five figures:** 247 / 250 / 251 / 254 in ICD-01 and the architecture; 268 at the tower with the screen
  only in T-0144's finding (T-0200). Widths 634 / 850 / 1,066 are decided; twin and CAD draw 818.
- **Calibration, three statements:** ICD-03 section 6 (b) (cannot run, T-0210), `lanes/fw/calibration_sim.py`, and
  the twin's `calibrate.py` (runs; the one to write up). `max_offset` ±3.0 against up to 1.8 mm of joints at four
  columns (T-0260, T-0226, B-006 by T-0230).
- **Wall count, three statements:** the firmware's `_CC.wall_columns`, the service's count from travel (now checked
  against the firmware's before use), the twin's formula. The twin's clock now follows the macro (T-0229: `movetime.py:138-191`; the replay holds planned time to 1 ms a piece through `_SIM_CLOCK`).
  Twin and firmware may still answer `SET_POCKET_OFFSET` differently before a count (T-0264, in review).
- **Part numbers (T-0202):** P-012 to P-026 are docs'; mast cap P-027, root block P-028, motor mount P-029, cart bridge P-030. `lanes/cad/RECORD.md:35` and ADR-0016:453 still say "P-012 proposed"; ADR-0012's table lacks the four (sys, proposed). S-052 is a ZYLtech row while cad's pulley follows the Solarbotics part (T-0205).
- **Wall-end switch and striker are placed (T-0180) but not drawn** (cad, proposed); a dead switch reading open
  still stalls on the stop about 40 s (fw, proposed).
- **`simulation/camera` is behind ADR-0013 Amendment 1:** every camera figure of T-0042 and T-0160 is for the old
  station (sim, proposed). A change under `simulation/camera/` runs all of `vision real` (about 12 min).
- **Tray pop is gone from the drawing but still in** the twin, `machine.cfg`, ICD-03 lines 43 and 116 and
  `demo/template.html` (T-0218; fw + sim, proposed). **Old pocket ids remain** in several documents (T-0227).
- **The blueprint against the decisions:** behind on the growing wall (T-0191, T-0192, T-0251 to T-0254, T-0171), the photo
  station (T-0217), the head's bought parts.
- **`sim pi parity` and `sim e2e` run only on their path filters** and are not required checks; `fw-pi-install` is
  flaky (Moonraker 503 while Klippy restarts; a re-run decides it; fw, T-0213). A cancelled `cad / build` on a
  pull request is re-run with `rerun-failed-jobs`.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder
  rung 2). Pin build123d 0.13.0.
- **Numbers:** next free ADR-0029. Next bench request B-007. Next task **T-0274**. Next call **C-1177**
  (workers: do not number calls). Next `S-` ID **S-081**, `F-` **F-017**,
  `P-` **P-031**, risk RK-34. Take IDs last, just before release, and check open pull requests.
- **Merge on CI, not on local suites alone:** two runs ago eight were merged on local runs that leave out the Klipper replay and `main` went red. Merge `main` into a branch, push, and read its checks before merging; `cad / build` takes about 15 minutes, so push all the branches at once. Before merging anything under `simulation/`, `release/firmware/` or `software/service/`, read the `sim e2e` check on the head, and after the last merge read it on `main`.
- **Runs die silently:** push early; write the run log as you go; release as the last push. One fresh reviewer per
  PR when there are several (six in parallel, about 25 min; give each its own worktree outside the repo, and
  **never `git add -A` while worktrees exist under `.claude/`**). `blueprint-diff` is not required (C-328).

## Lane reports

All twelve at Proposed, none ticked by Tyler, none complete. **One headline figure moved: cad's outside width is 850 mm as drawn, was 818 (T-0191); `lanes/cad/RECORD.md` corrected.** docs' "the reader never cuts metal" is still to be corrected by T-0257. Status notes added this run to app, bom, cad, qa and sim; section 2 of `human/REVIEW.md` refreshed for the same five.
metal" is no longer true (C-1078); `lanes/docs/RECORD.md` is corrected by T-0257.** Status notes added this run to
app, bom, docs, qa and sim; section 2 of `human/REVIEW.md` refreshed for the same five.
