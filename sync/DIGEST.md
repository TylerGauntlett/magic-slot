# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-05, run R-20261205-2131-synth (**eight merges: T-0043,
T-0055, T-0062, T-0069, T-0137, T-0147, T-0155, T-0157**; none sent back; a stale synthesizer lock cleared).

## Where we are

Phase **F2 Interfaces**. G0 and **G1 ticked** (G1 by this run, evidence under it in `human/GATES.md`). ADR-0014:
agents decide, record judgment calls and keep going; nobody waits on Tyler except to spend money and do bench work.
G1–G3 are agent gates.

**Next gate: G2 (agent):** the end-to-end suite passing against the ICDs (with the collision sweep, at one commit)
and all six ICDs at Frozen. **T-0045** (sim, F2, P1) builds the suite and is **ready** (T-0043 merged; read its
amendment). **T-0154** (sys; **in review as #163 since late in this run, not read by it**) lists what stands between each ICD and Frozen; it was written before ADR-0027 merged. **ADR-0027 (T-0155,
merged) decides how the wall grows by columns; ICD-01, ICD-02, ICD-03, ICD-04 and ICD-05 are all behind it and none
can freeze before its lane tasks land (T-0166 mech first, then T-0167 cad, T-0071 elec, T-0169 fw, T-0170 app,
T-0163 sim).** F1 tasks stay workable; most of the queue is still F1 work.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 is "integrated without hardware" and ends at **G3 = the order point**:
fourteen lines OP-1 to OP-14 met at one commit of `main`. F4 is "order, bench, build" (Tyler's G4). Order-point
work sits in F1 tasks today; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 7 and 8)

| | Override | State |
| --- | --- | --- |
| O-1 | Outside walls held by magnets, quickly removed | **Drawn (T-0124, merged):** five lids and three back covers on 32 magnets (16 pairs), partner magnets in printed keepers inside the rails, lids 5 mm, machine 275 mm tall; in the blueprint as instances. Not done: cover sensors (elec T-0071 chooses them, then cad draws seats), the page showing covers come off (**T-0152**), ADR-0018 brought in line and the lid load restated (**T-0153**). **ADR-0027 makes lids 196 mm, one per column (T-0167)** |
| O-2 | A screen on the machine showing the catalog | ADR-0025: 5-inch Raspberry Pi Touch Display 2 on the tower front; R14. Screens sketched (T-0076). **In ICD-02 (T-0142, merged):** DSI socket, 457 mm cable (Adafruit 1730), power on header pins 2, 4, 6, sensor ground to pin 14 `[assumed]`, Pi 5 V budget about 1.9 A of 3.0 A. Left: T-0143 (bom rows), T-0144 (cad frame; waits on T-0089), T-0145 (demo), T-0146 (qa, B-001), T-0150 (ICD-04) |
| O-3 | The top rail must do something; rails joined | ADR-0016 Amendment 2: a roller on a printed mast cap; rails 800 mm in 40 mm drop-in sockets; column 236 mm. **Drawn and in the blueprint (T-0147, merged):** mast cap with a two-bearing roller, sockets, end saddles, 800 mm rails. **ADR-0027 cuts the rails into per-column pieces (543 and 216 mm); the cap, roller and 236 mm column survive, the sockets, stops and saddles move into each column (T-0167)** |
| O-4 | Every component lifelike and functional, real dimensions | ADR-0026. **Switches and springs are models (T-0133, merged): 21 of 57 bought parts are models; 36 parts and 22 runs left.** Next family: belt drives (**T-0151**) |
| **O-5** | **The wall grows one 1 × 2 column at a time from a 2 × 2 starter; all components in the starter's base; each column carries its own rail, joined inside the box; the machine detects columns and uses them** (human-assist R-20261205-1900) | **Decided: ADR-0027 (T-0155, merged), Proposed, headline.** A printed rack in every base and a bought pinion on a motor riding the cart replace the belt; rails end flush with each column (543 mm in the starter, 216 mm per add-on) and line up on a wedge rib; a joint frame and post carry the top rail at every joint; the end cap carries a striker and the cart's switch finds it, so travel gives the column count; at most four columns (17 / 29 / 41 pockets for 2 / 3 / 4). **Open: the motor as placed does not fit under the bins and runs off the rack at the last column (T-0166, mech, P1, fable); the top rail piece of a new column is placed by hand.** `docs/ARCHITECTURE.md` follows it. **Nothing is drawn: the blueprint still shows one 3 × 2 machine with 800 mm rails and a belt (T-0167, then T-0171)** |

## What is settled

- Baseline: stacked-pocket wall, one suction picker (ADR-0001). MVP is the 3 × 2 wall (**since O-5: a 2 × 2 starter plus one 1 × 2 column**). Speeds (Q-008): 100 cards
  filed in about 30 min; an overnight first pull of a new deck. Remote access off the MVP (ADR-0011).
- CAD: build123d 0.13.0 (ADR-0004); CI rejects a part over 250 mm, geometry that drifts from the lock, and (T-0112)
  a part file that is not in the manifest.
- **Form (Tyler, ADR-0015):** enclosed, stackable bins; trays slide out the front of one input/output bin; the top
  and back lift off on magnets (ADR-0018; **drawn, T-0124: 275 mm tall, a lid carries about 2 kg `[derived from
  assumed]`, not ADR-0018's 5 kg: T-0153**); **a touch screen on the tower front (ADR-0025)**.
- **Mechanics (ADR-0016 + Amendments 1, 2):** fixed beam, lift tower at the left end, track rail in the base,
  one-piece mast (236 mm column), level pitch 100 mm, depth 247 mm, **rails 800 mm in drop-in sockets, a roller
  follower in the top rail**. An upper bin rests on cad's front shelf with a 3 mm web on each land. **While a card is
  held (pump on), the track moves only with the cup at or behind bin y 144.75 (motion Y 10.75).** The rule is in
  the CAD checks, and since T-0123 stated once in the twin (`movetime.travel_path`), read by the sweep and the
  replay; **not in the firmware or ICD-03 yet (T-0122).** A held card cannot reach past Y 108.2 (`E_REACH_LIMIT`).
- **Mechanics, new this run (ADR-0016 Amendments 3 and 4, ADR-0027):** the reach runs on a 7 mm miniature rail hung
  under a 1/8 × 1-1/4 in steel flat, driven by a NEMA 11 and an L-shaped belt loop (T-0055; **the priced rail, PBC MR07,
  is aluminium with a plain-bearing carriage, not the ball rail the text describes: T-0164**). A tray is held shut by a
  magnet pair and a lip, no hook, no spring, no pop; three seated switches, one per tray; the Z home switch rides beside
  the flat (T-0069; **four placements fail review: T-0165**). The wall grows by columns (ADR-0027, above).
- **Which document wins (ADR-0021):** Tyler > bench measurement > ICD > owning lane's newest ADR > the rest. The
  twin, cad's parts and the demo are copies. A part's position is stated once, in cad's manifest. G2 includes the
  collision sweep. Only the synthesizer or a human-assist session writes a bench verdict.
- **The demo is the blueprint (ADR-0017, ADR-0022)** and, in Tyler's words, the integration environment. Lane
  `demo` owns `demo/`, `simulation/blueprint/` and `cad/bought/`.
- **One order, at the order point (Tyler 2026-12-04; ADR-0023).** Never shown as awaiting approval. The synthesizer
  lists the unmet OP lines by number each run in `human/REVIEW.md` section 3, ticks G3 with one evidence line per
  OP line when all hold, and writes the declaration at the top of that page. The point can lapse (red check, changed
  bought part, price older than 30 days): G3 stays ticked, the page says so.
  **Today: OP-13 met (emptily), OP-14 partly, OP-1 to OP-12 unmet.** OP-12's M3 screws are closed (T-0136).
- **Capacity:** 36 positions, 29 storage pockets: 2,900 cards full, about 2,465 at 85 %.
- **Interfaces:** six ICDs at Draft; index `docs/interfaces/README.md` (T-0139 edits it). **ADR-0008 (T-0043) defines the hardware ports** (`Motion`, `Inputs`, `Camera`, `Clock`; a specification only, nothing in `software/service` uses them yet). **ICD-03 has the guarded two-step touch (T-0137).** **ICD-02 has the screen (T-0142)**;
  its supply row now reads 1.9 A with the burst allowance (synth correction). ICD-04 lacks what the sketched screens
  show and the new fault cause `link_lost` (T-0150).
- **Firmware:** stock Klipper and Moonraker; any fault switches everything off and needs `HOME`; the lift homes
  upward on one switch (ADR-0020). **Touch (T-0137, merged): from travel height the cup finds the surface at
  20 mm/s with the switch live, rises 2 mm and measures at 5 mm/s; `EXPECT` only bounds it; three samples agree within
  0.15 mm (one retry, mean); the sample rise is `[probe] lift_speed: 5`.** The service does not send `EXPECT` and still
  calls the fast touch unguarded in its text (app, proposed). **Install route (T-0117,
  fw report decision 4):** Pi OS Lite, our own pinned script (not written: T-0158), board firmware prebuilt by CI;
  Klipper v0.14.0 (c9559fa), Moonraker v0.11.0 (985c1d0), Pi image 2026-12-05 in `release/firmware/versions.env`;
  the `fw-board` check rebuilds `firmware.bin` to a pinned SHA256 and loads the real pins. Its Arm compiler is
  unversioned: a runner update will turn it red until re-pinned.
- **Service (T-0105, T-0141, T-0149):** speaks ICD-03's seven error names, reads `last_probe_z`, homes after an
  idle park. Every `MotionError` ends in FAULT; **so does any other exception from a motion command (cause
  `link_lost`), on every path** (a reviewer's 392 injected failures all ended in FAULT and recovered). While a fault
  holds a card the pump runs with no time limit (C-248). **Still escaping raw and wedging the state: the status
  reads `homed`, `last_probe_z`, `tray_seated`, `visible_printing`, and `asyncio.CancelledError` (T-0156, P1).**
- **Control board (T-0052):** limits read from maker documents through CI: 10 A, 8 A, 1 A outputs (from the V3.0.1
  manual, used for V3.0), budget 45.9 W with 49 % spare, pump and valve `[assumed]`; a separate 24 V to 5 V
  regulator (C-256); lift `run_current` about 0.31 A proposed (T-0122). Holes unread (T-0159).
- **App screens (T-0076):** `software/app/wireframes.html`, eight screens and four prompts, each with a 720 × 1280
  machine frame; one layout at browser scale 2; two stops (C-225).
- **Pass thresholds** (`lanes/qa/thresholds.md`, all `[assumed]`, 50 marks): TH-H4 and TH-R2b restated (T-0113);
  TH-H2's band is valid now (T-0137 merged); new TH-H5, TH-J1a–c, TH-V1. TH-Y7 disagrees with B-002 since T-0069 (qa, proposed).
- Simulation is evidence for logic and geometry, never contact. Release checks: none built (T-0114).
- **Planner (T-0062):** `software/planner_sim/decks.py` picks which copy of each card to pull by dig cost; three real
  100-card decks on the twin's clock: repeat pull 43 min, first pull about 5.5 h with every card checked at the
  station. Filing 100 cards costs 35 to 45 min in every order (TH-T1 not met). Not in the service; not in CI.
- Judgment calls C-01 to C-330 are in `human/REVIEW.md`.

## Built and checked

- **Blueprint:** 137 instances of 56 parts, 49 meshes (T-0147 added the mast cap, pin and bearings), plus 2 models in 3
  mesh files that only the demo places (T-0133: `models` key in `cad/assembly.py`, `model` in
  `demo/components.json`). The retriever is still 19 `designed` envelopes. Bought parts take their place from cad
  through `demo/cad_positions.json`: **a pull request that moves a cad part must run `python3 demo/cad_sync.py`.**
- **The page is tested in headless Chromium in CI:** 57 tests in `demo/tests` (locally: `npm ci --prefix demo`
  first, or seven error out for want of three.js). `[verified]` tags in the inventory must carry a page and a date.
- **Pictures:** CI renders them; never commit PNGs. A change to `demo/diff.py` or `publish_pictures.sh` takes effect
  on pull requests only after it merges (T-0132).
- **Collision sweep:** 5,663 moves, no interference (smallest to a lid 1.88 mm; mast cap 2.0 mm to the tower's rear wall), 0.20 mm at home
  and plunge `[derived from assumed]`. It still reads `retriever_envelope`, not the manifest, and three manifest
  placeholders lie in the retriever's path unseen (T-0135, ready).
- **Synthetic camera** (`simulation/camera`, T-0042, T-0157): 19 tests, **run in CI by `sim camera`**; ICD-06 frame
  (4608 × 2592 BGR), seeded, three degradation levels, `TwinCamera` on the real twin; **the light and glare maps are no
  longer mirrored** (harsh level now: name 99 %, printing 93 %, confident 77 %). The `PiCamera` stub is gone; the real
  class will be `Picamera2Camera` (vision, not written). Only stand-in cards so far (T-0160, ready).
- **Pi parity (T-0043):** `sim pi parity` runs the service, twin, recognition and camera suites on a native arm64
  runner in Debian trixie (`simulation/pi/parity.sh`). Its path filters are narrower than what the suites read: **do
  not treat it as a required check** (T-0173).
- **Twin** (`simulation/twin`): 330 pass, 2 expected failures. Follows ICD-03's two-step touch (T-0137): bounds read
  from `machine.cfg`; after a probe error motion refuses until `HOME` (C-240). `test_icd.py` reads ICD-03 itself: **a
  change to `TOUCH`'s parameters, the `_CC touch_*` values or ICD-03's bound sentences turns `sim twin` red until the
  twin follows.** Times are in `simulation/twin/TIMES.md` (regenerate, do not quote from memory; `lanes/qa/RECORD.md`
  lines 28 and 95 still quote the old 48 min and 21.1 h). One fixed 3 × 2 wall (T-0163 makes the width a parameter).
- **Service:** 110 tests (`pytest software`: 155 with the planner and recognition). **Firmware macros** under real Klipper in CI: 22 checks.
- **Recognition** (T-0073): name right 99.8 %; full index T-0074.
- **Bench requests:** B-001 to B-005, all `Status: requested`. B-002 cites only register rows (T-0136; the tray magnets are named by size, no row yet); **its tray steps were rewritten for the magnet hold (T-0069: step 24 rewritten, 26 withdrawn,
  31 extended) and step 11 uses `PROBE_SPEED` (T-0137)**; it lacks a pump continuous-run
  step and four other checks (T-0161); line 143 on tube vacuum rating is stale (T-0102).
- **BOM register: 39 rows** (was 36): F-003, F-004, F-005 (M3 screws and thin nuts) added; S-011 swapped to Zoro
  PU04MAR $28.59 (the Motion tube was quote-only). **O-001 needed $357.77; O-002 needed $242.17.** F-005 was
  corrected in review from $3.19 to the $4.19 its page shows. `order-01-bench.md` matches the register. **Parts lists unchanged this run.** No machine
  total (T-0102, then T-0120). S-024 reads Unavailable (three reads), S-020 On Demand: kept, substitutes named
  (C-221), re-read first in T-0102. **Decided, no row yet (all in T-0102's amendment):** the screen (T-0143); two MR52ZZ
  bearings and a 2 × 10 mm pin; S-023 cut 543 + 543 + 236 and 216 + 216 mm (ADR-0027; not 800); the KHK SS1-20A pinion
  ($19.85 read at Zoro 2026-12-05) and joint contacts (part open, T-0071); the reach rail ($60.68, may change in
  T-0164), steel flat, NEMA 11 ($10.27; S-026 goes to 2 motors), pulley, idlers; S-041 magnets (one pack of 50; 38
  used); cover sensors (T-0071); panes. **Dropped by ADR-0027 (never had rows): the track belt, its pulley, the cap idler.**

## What happened this run

- **Cleared the stale synthesizer lock #162** (R-20261205-1844-synth died after its lock commit; nothing to keep).
- **Merged eight worker PRs**, each read by a fresh reviewer in its own worktree: #159 T-0043, #152 T-0055 (partly
  met), #158 T-0062, #155 T-0069 (partly met), #156 T-0137 (the rework), #149 T-0147, #157 T-0155, #161 T-0157 (it
  entered review during the run and was read too). Nothing was blocked in the partly met ones; the missing parts are
  T-0164 and T-0165.
- **Fixes made in review, on the workers' branches** (C-301, C-315, C-320, C-325): T-0062's filing table loaded the
  wall one way and filed it another (regenerated; three sentences corrected); T-0137's undone amendment items (sample
  rise at `lift_speed: 5` in config and twin, a crashing script, a stale README row) and its conflict with `main`;
  ADR-0008's camera contract brought in line with the merged camera code; B-002 no longer cites S-041; review notes
  at the top of ADR-0016 Amendments 3 and 4 and an "open before drawing" row in ADR-0027.
- **Before merging, all eight were merged into one worktree on `main` and everything was run:** board, twin 330 + 2
  xfail, `pytest software` 155, camera 19, macros 22, both mech scripts, the parity script, CAD build (137 instances),
  `pytest cad/tests` 27, the sweep (5,663 moves, 0 interferences), `cad_sync --check`, the demo check, demo tests 57.
- **Merged with the picture-comment job (`blueprint-diff`) still running on some PRs** (it queues behind other runs
  for over ten minutes); every other check was green (C-328).
- New tasks T-0163 to T-0173; eight amended (T-0045, T-0071, T-0089, T-0094, T-0102, T-0151, T-0153, T-0160); inbox
  lines in all twelve lanes; calls C-275 to C-330; notes on the app, cad, fw, mech, sim and sys reports.
- **Demo workflow on `main` green at 4e32aa2** (build, sweep, pictures, deploy); the page shows the mast cap and roller, not yet ADR-0027 (T-0167, T-0171 exist; no extra sim task needed).
- **Parts lists unchanged** (no line added, dropped or swapped; totals $357.77 and $242.17).

## Ready queue

| Lane | Ready |
| --- | --- |
| demo | T-0134, T-0135, T-0151 (amended: no track belt, no reach belt), T-0148. Waiting: T-0152 on T-0151; T-0145 on T-0144; **T-0171 (a column joining) on T-0167** |
| app | **T-0156 (status reads end in FAULT), P1**; T-0150 (ICD-04), T-0085, **T-0170 (count and use columns)** |
| bom | T-0102 (amended: read it), T-0119, T-0143. Waiting: T-0120 on T-0102 |
| cad | T-0056 (claimed, #160), T-0060, T-0061. Waiting: T-0144; **T-0167 (starter and add-on, P1) on T-0166; T-0168 (reach guide) on T-0164** |
| docs | T-0115, T-0116. Waiting: T-0162 on T-0158; T-0172 on T-0167 |
| elec | **T-0071 (amended: riding track motor, wall-end switch, joint contacts, three tray inputs)**, T-0087, T-0088, T-0159 |
| fw | T-0122, T-0129, T-0158. Waiting: T-0128 on T-0122; T-0099 and **T-0169 (rack drive, MEASURE_WALL)** on T-0071 |
| mech | **T-0166 (growing wall in the checks, the motor's place; P1, fable), T-0164 (correct Amendments 2 and 3; P1)**, T-0094, T-0153. Waiting: **T-0165 (re-place switch and seats, P1) on T-0164; T-0089 on T-0166** |
| qa | T-0107, T-0114, T-0146, T-0161. Waiting: T-0138 on T-0114 |
| sim | **T-0045 (the G2 suite), P1; T-0163 (twin at 2 to 4 columns), P1**; T-0100, T-0130. Waiting: T-0131 |
| sys | **T-0154 in review (#163), not read by this run**; T-0097, T-0139, T-0173 |
| vision | T-0074 (start from branch `task/T-0074`), T-0101, T-0108, T-0160 |

At 4 ready in app, demo, elec, mech, qa, sim, sys and vision: **create no task there until they drain.**
Proposed this run, not yet tasks: cad: draw Amendment 4 (after T-0165), two base-end coupons for B-006 (after
T-0167), `P-012` for the mast cap; qa: B-006 and its pass marks, restate TH-Y7 and TH-Y4's setting line, B-003 coupon
additions (pin press fit, keeper floor, socket snap), a B-002 line for carriage lift at a touch, a check that
`samples_tolerance` equals TH-H1, `thresholds_calc.py` on `touch_travel_s`, a Pi bring-up checklist as a bench
request; sim: remove the tray pop and add three seated signals (after T-0165), `ENCLOSED_ROLES` with one scratch pocket
per level and named returns pockets, widen `sim pi parity`'s path filters, one layout file shared by twin and
service, `accuracy.py` results as a CI artifact; app: `hardware.py` ports and `Machine(hw)`, `MoonrakerMotion`
against Klipper's simulated MCU, the planner in the service, T-0092's service amendments, drop "unguarded" and decide
on sending `EXPECT`, planner tests in CI; vision: `Picamera2Camera` and a never-raising `identify`; fw: reach
`rotation_distance` 32 and Y current (after T-0168), raise `lift_speed` after B-002; elec: ADR-0005's "one NEMA 17
per axis" against the NEMA 11; mech: the tube loop on the flat (0.9 mm from the Z switch). **Still proposed from
earlier runs:** a `link_down` fault in the twin (sim); evening out the station light (elec); `firmware.bin` as a
release asset (sys, F4); a firmware-side pump limit when the Pi is dead (fw); the app shell against a fake ICD-04
server (app, after T-0150); "cover opened" and "retrieved tray not empty" rows (app, after T-0071); cover sensor
seats (cad, after T-0071); a magnet-pair coupon for B-003 (cad); switch states in the replay's frames (sim); moving
bodies in the demo's interference check, demo families N3 to N7, drawings through CI, phone-width tests (demo);
print plan and pane holder (cad); per-step guide pictures (demo/docs); calibration job, bulk-confirm, sign-in (app);
the cover loop in the twin (sim); a lift current limit (fw with elec); cold-read protocol, a CI guard on Tyler's
ticks (qa); a repo-wide evidence-tag check (sys, noted in T-0097).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003 (tolerance coupon), B-004 (measure cards), B-005 (shelf joint).**
- B-001 and B-002 need bought parts; Tyler orders once, at the order point. Their thresholds stay `[assumed]`.
- **Never show an order as "awaiting approval"** (`meta/PROTOCOL.md` step 5). `human/REVIEW.md` section 3 lists what
  changed in the parts lists since the last run (compare `release/bom/bom.csv` and `human/orders/` with the previous
  synthesizer's merge commit; this run's is the base for the next) and the unmet OP lines.
- **One setting only Tyler can change, recommended (C-212):** require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **ADR-0027 against everything drawn:** nothing drawn follows it. T-0147's sockets, single tower stop and end saddles,
  the 2.3 kg lid figure (772 mm span), T-0055's web at x 670 and cap overhang, T-0069's tower stop on the top-rail
  socket and the three-wide input/output bin all predate per-column rails. **Order: T-0166 (mech) first; cad, demo and
  the base layout (T-0089) wait on it.** Do not draw from ADR-0027's motor placement.
- **Trays: one bit or three?** ADR-0008's `Inputs` reads the tray line as one bit (ICD-02 line 58: trays in series on
  GPIO 17); ADR-0016 Amendment 4 wants one switch and one input per tray. T-0071 decides in ICD-02; ADR-0008 follows.
- **ADR-0005 says one NEMA 17 per axis; Amendment 3 puts a NEMA 11 on the reach** and `machine.cfg` still pins
  `rotation_distance` 40 for it (fw, after T-0168).
- **Tray pop:** the twin (`TRAY_POP_MM`, `tray_release`), `demo/build.py:1119` and `lanes/mech/RECORD.md` lines 119,
  187, 198 still describe a hook and a pop; Amendment 4 has neither (after T-0165).
- **ADR-0016 Amendment 2 is stale against the drawn lever** (202.6 mm; 0.016 mm, 1.98 to 3.14 N, 80 N, 257 MPa): T-0164.
- **T-0122 edits `machine.cfg`, ICD-03 and the twin on top of T-0137** (merged): build on `main`.
- **The Pi must move:** both cables reach only with its centre in X 30 to 80, Y 95 to 190 (T-0089), on `[assumed]`
  socket positions (T-0159).

- **The travel rule in three places:** twin (done), firmware and ICD-03 (T-0122: match `travel_path`, pump-on
  `PARK` included). T-0122, T-0128 and T-0169 touch the same twin, ICD-03 and `machine.cfg`: build on what
  has merged.
- **The blueprint against the overrides:** O-1 and O-3 are drawn; O-2 (the screen: T-0144, T-0145) and O-5 (T-0167,
  T-0171) are not.
- **Covers against the rest (T-0124 predates Amendment 2):** the lid boss at tower and cap ends is 1.0 mm from the
  socket web, asserted (T-0147); ADR-0018 and `cover_check.py` still say 3 mm lids, 198 g, 5 kg on top (T-0153); the ADR's
  reed sensor cannot sense a cover beside a fixed pair (T-0071); ICD-01 says 273 mm (T-0094).
- **Switch geometry is not settled:** the D2F hole datum in `cad/bought/d2f.py` is `[assumed]` and a reviewer
  doubts it from recall; the Z-home lever room (1.9 mm) and trip height depend on it (T-0151 reads the drawing).
- **ICD-03 3b** says everything refuses after a probe error; config and twin leave four commands working (T-0122).
- **The screen against the drawn machine:** the panel (143.4 mm) is taller than a tower segment (100 mm), and the
  tower front carries rail sockets and the home stop (T-0144); the Pi must reach both the camera's 150 mm cable and
  the display's (T-0089, T-0142, T-0088); ADR-0025 assumes a 2 GB Pi, Tyler's is 4 GB (T-0143, T-0146).
- **Amendment 2 against the drawn machine:** a gusset B5 allows under the tower socket would hit the lift screw
  (T-0147 drew a 16 mm gusset at the outer wall only, 4.8 mm from the screw); head plus beam 0.38 kg (T-0055); E is 69,000 in one mech script and 70,000 in the other.
- **Stated twice:** the travel height (43.115 in `retriever_envelope`, 43.1 in the twin; T-0094); the cable loops
  (T-0134); `demo/blueprint.json` still calls `retriever_envelope` not a machine part (T-0135).
- **Tag forms:** `[measured: this session]` is used for simulation runs in many findings though `CLAUDE.md` keeps
  `measured` for bench results; `[verified, ADR-0025]` and `[verified: brief above]` have no page or date
  (T-0134, T-0097).
- **ADR-0016 against the drawn parts:** S-024's plate 3 mm against 6 mm. Motor shaft directions are demo's guesses (C-157).
- **Documents behind ADR-0023:** `docs/ARCHITECTURE.md` section 5, ADR-0014 decision 5 (T-0139); the sim and bom
  reports; RK-05 (T-0097).
- **`HOME` leaves 0.38 mm** under the ceiling → T-0129. A stalled lift gives 139 N at the cup and 67 N on the
  follower with no current limit → T-0052.
- **ICD-01 against CAD:** depth 244 against 247; tray floor 9.0 against 4.8 mm; lift tolerance; line 108 → T-0094.
- **BOM against the machine:** drawn against bought counts differ; no rows for belts, pulleys, idler, panes, M3
  screws → T-0102. **A new register row needs an entry or exclusion in `demo/components.json`.**
- Photo station in three places; light strips 31 mm against 60 mm → T-0088. Tray switches → T-0071.
- A full recognition index built without `LINE_FIELDS` would fail open → T-0074.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API, the Actions logs or some vendors; **CI
  can** (ladder rung 2). build123d 0.13.0 installs in a session; `cad/build.py` takes about 4 minutes.
- **Numbers**: ADR-0019 reserved → T-0087; ADR-0008 and ADR-0027 are taken; next free ADR-0028. Next bench request B-006 (reserved by ADR-0027 for the base joint). Next task T-0174. Next
  call C-331 (**workers: do not number calls yourselves; T-0136 did and it happened to fit**). S-041 and S-042 are
  named by ADR-0018 with no row; next `S-` ID S-043 (T-0143 takes it). Next `F-`
  ID F-006. Next `P-` ID P-012 (proposed for the mast cap).
- **Runs die silently, sometimes after finishing**: push early; release as the last push.
- **Review sub-sessions could not fetch some vendor pages** (StepperOnline, a datasheet PDF: approval prompt timed
  out). Prices a reviewer cannot re-read are said so in the run log, not passed as checked.
- **Synthesizer practice that worked:** one fresh reviewer per PR in its own worktree; **before merging, merge all
  open review branches into one local worktree on `main` and run the CAD build, sweep, demo check and every test
  suite there** (about 25 minutes; `pytest cad/tests` alone takes 9 to 11; `demo/build.py --check` needs `--blueprint cad/out/blueprint --collide <json>` as in `demo.yml`) (a PR's green CI predates the PRs merged before it); fix on the worker's branch and let CI re-run. **Two PRs that append to the same file (this run: ADR-0016 and `section_check.py`) conflict after the first is squash-merged: merge the first branch into the second before merging either, then merge `main` into the second and keep its side.** `blueprint-diff` can run for over ten minutes behind other runs; `mergeable_state` stays `unstable` until it ends.

## Lane reports

All twelve at Proposed; Tyler has ticked none, so none was unticked. Notes added this run on app, cad, fw, mech, sim
and sys. The mech report's tray lines (hook, pop) are behind Amendment 4 (T-0165) and its track drive is behind
ADR-0027 (T-0166). No lane is complete.
