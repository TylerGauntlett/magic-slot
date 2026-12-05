# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-05, run R-20261205-1809-synth (five merges: T-0042,
T-0052, T-0117, T-0142, T-0149; **T-0137 sent back as rework**; Tyler's O-5 folded in).

## Where we are

Phase **F2 Interfaces**. G0 and **G1 ticked** (G1 by this run, evidence under it in `human/GATES.md`). ADR-0014:
agents decide, record judgment calls and keep going; nobody waits on Tyler except to spend money and do bench work.
G1–G3 are agent gates.

**Next gate: G2 (agent):** the end-to-end suite passing against the ICDs (with the collision sweep, at one commit)
and all six ICDs at Frozen. **T-0045** (sim, F2, P1) builds the suite; T-0042 (the camera) is merged, so it waits
only on **T-0043** (ready). **T-0154** (sys, F2) lists what stands between each ICD and Frozen. **T-0155 (sys, F2,
P1) comes first for anything that touches the wall, the rails or the track drive: Tyler's O-5 changes them, and
ICD-01 and ICD-03 cannot freeze before it decides.** F1 tasks stay workable; most of the queue is still F1 work.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 is "integrated without hardware" and ends at **G3 = the order point**:
fourteen lines OP-1 to OP-14 met at one commit of `main`. F4 is "order, bench, build" (Tyler's G4). Order-point
work sits in F1 tasks today; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 7 and 8)

| | Override | State |
| --- | --- | --- |
| O-1 | Outside walls held by magnets, quickly removed | **Drawn (T-0124, merged):** five lids and three back covers on 32 magnets (16 pairs), partner magnets in printed keepers inside the rails, lids 5 mm, machine 275 mm tall; in the blueprint as instances. Not done: cover sensors (elec T-0071 chooses them, then cad draws seats), the page showing covers come off (**T-0152**), ADR-0018 brought in line and the lid load restated (**T-0153**) |
| O-2 | A screen on the machine showing the catalog | ADR-0025: 5-inch Raspberry Pi Touch Display 2 on the tower front; R14. Screens sketched (T-0076). **In ICD-02 (T-0142, merged):** DSI socket, 457 mm cable (Adafruit 1730), power on header pins 2, 4, 6, sensor ground to pin 14 `[assumed]`, Pi 5 V budget about 1.9 A of 3.0 A. Left: T-0143 (bom rows), T-0144 (cad frame; waits on T-0089), T-0145 (demo), T-0146 (qa, B-001), T-0150 (ICD-04) |
| O-3 | The top rail must do something; rails joined | ADR-0016 Amendment 2: a roller on a printed mast cap; rails 800 mm in 40 mm drop-in sockets; column 236 mm. **T-0147** (cad, P1) is in review (#149). **O-5 will change how rails join again** |
| O-4 | Every component lifelike and functional, real dimensions | ADR-0026. **Switches and springs are models (T-0133, merged): 21 of 57 bought parts are models; 36 parts and 22 runs left.** Next family: belt drives (**T-0151**) |
| **O-5** | **The wall grows one 1 × 2 column at a time from a 2 × 2 starter; all components in the starter's base; each column carries its own rail, joined inside the box; the machine detects columns and uses them** (human-assist R-20261205-1900) | **Requirements changed: R10, R12 amended, R15, R16 added; growing upward is out of scope.** MVP is still 3 × 2 = starter plus one add-on. Nothing designed yet: **T-0155** (sys, P1) writes ADR-0027 and proposes the other lanes' tasks. Known consequence: one toothed belt along the wall cannot extend, so the track drive changes. `docs/ARCHITECTURE.md`, ADR-0016, the demo and C-18, C-19 are behind it |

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
- **Interfaces:** six ICDs at Draft; index `docs/interfaces/README.md` (T-0139 edits it). **ICD-02 has the screen (T-0142)**;
  its supply row now reads 1.9 A with the burst allowance (synth correction). ICD-04 lacks what the sketched screens
  show and the new fault cause `link_lost` (T-0150).
- **Firmware:** stock Klipper and Moonraker; any fault switches everything off and needs `HOME`; the lift homes
  upward on one switch (ADR-0020). Touch is bounded (T-0109). `TOUCH EXPECT=` gives a fast approach **that ignores
  the switch: the service does not send it and must not until T-0137's rework merges.** **Install route (T-0117,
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
  TH-H2's band valid only after T-0137; new TH-H5, TH-J1a–c, TH-V1.
- Simulation is evidence for logic and geometry, never contact. Release checks: none built (T-0114).
- Judgment calls C-01 to C-247 are in `human/REVIEW.md`.

## Built and checked

- **Blueprint:** 134 instances of 54 parts, 47 meshes (T-0124 added covers, keepers, magnets), plus 2 models in 3
  mesh files that only the demo places (T-0133: `models` key in `cad/assembly.py`, `model` in
  `demo/components.json`). The retriever is still 19 `designed` envelopes. Bought parts take their place from cad
  through `demo/cad_positions.json`: **a pull request that moves a cad part must run `python3 demo/cad_sync.py`.**
- **The page is tested in headless Chromium in CI:** 57 tests in `demo/tests` (locally: `npm ci --prefix demo`
  first, or seven error out for want of three.js). `[verified]` tags in the inventory must carry a page and a date.
- **Pictures:** CI renders them; never commit PNGs. A change to `demo/diff.py` or `publish_pictures.sh` takes effect
  on pull requests only after it merges (T-0132).
- **Collision sweep:** 5,663 moves, no interference with the covers in (smallest to a lid 1.88 mm), 0.20 mm at home
  and plunge `[derived from assumed]`. It still reads `retriever_envelope`, not the manifest, and three manifest
  placeholders lie in the retriever's path unseen (T-0135, ready).
- **Synthetic camera** (`simulation/camera`, T-0042): 17 tests, ICD-06 frame (4608 × 2592 BGR), seeded, three
  degradation levels, `TwinCamera` on the real twin. **No workflow runs its tests, and its light and glare maps are
  mirrored across the card's long axis (T-0157, P1).** Only stand-in cards so far (T-0160).
- **Twin** (`simulation/twin`): 328 pass, 2 expected failures. **Has ICD-03's bounded two-speed touch (T-0140)**:
  bounds read from `machine.cfg`; after a probe error six motion commands refuse until `HOME` (C-240); a fast
  approach onto a lodged card overdrives up to 34.8 mm and is recorded as `crash_mm`, `fast_crash`.
  `test_icd.py` reads ICD-03 itself: **a change to `TOUCH`'s parameters, the `_CC touch_*` values or ICD-03's bound
  sentences turns `sim twin` red until the twin follows** (**T-0137's branch did not: merged onto `main` it fails with `KeyError: 'touch_margin'`; that is its rework**). Filing 23.2 s a
  card, first deck pull 21.1 h; with `EXPECT` 29 min per 100 and about 12.4 h, not in use.
- **Service:** 110 tests. **Firmware macros** under real Klipper in CI: 18 checks.
- **Recognition** (T-0073): name right 99.8 %; full index T-0074.
- **Bench requests:** B-001 to B-005, all `Status: requested`. B-002 now cites only register rows (T-0136); its
  step 11 parameter name is doubted (T-0137's branch corrects it to `PROBE_SPEED`); it lacks a pump continuous-run
  step and four other checks (T-0161); line 143 on tube vacuum rating is stale (T-0102).
- **BOM register: 39 rows** (was 36): F-003, F-004, F-005 (M3 screws and thin nuts) added; S-011 swapped to Zoro
  PU04MAR $28.59 (the Motion tube was quote-only). **O-001 needed $357.77; O-002 needed $242.17.** F-005 was
  corrected in review from $3.19 to the $4.19 its page shows. `order-01-bench.md` matches the register. No machine
  total (T-0102, then T-0120). S-024 reads Unavailable (three reads), S-020 On Demand: kept, substitutes named
  (C-221), re-read first in T-0102. **Decided, no row yet:** the screen (T-0143); two MR52ZZ bearings, a 2 × 10 mm
  pin, S-023 cut 800 + 800 + 236; S-041 magnets (one pack of 50 for 32), cover sensors (kind open, T-0071); belts,
  pulleys, idler, panes (T-0102).

## What happened this run

- **Merged five worker PRs**, each read by a fresh reviewer in its own worktree: #151 T-0042, #147 T-0052 (partly
  met), #148 T-0117, #144 T-0142 (partly met), #150 T-0149 (partly met). The partly met ones worked the ladder
  honestly; the missing parts are T-0156, T-0157, T-0159.
- **#142 T-0137 closed, rework.** Passed review on its branch; merged with `main` the twin fails to import. Too
  large to fix on the branch in review (the twin's touch model, its clock, two test files, one service test) (C-271).
- **Before merging, the five were merged into one worktree on `main` and every test suite run** (twin 328 + 2
  xfail, service 110, camera 17, recognition 17, macros 18, both elec scripts): green. Not run: the CAD build and
  the sweep, since no file under `cad/`, `demo/` or `simulation/blueprint/` changed (C-274).
- Three one-line corrections by the synthesizer (ICD-02 supply row, the cable's product number in the T-0142
  finding, `release/MANIFEST.md`'s firmware row) (C-272).
- New tasks T-0156 to T-0162; ten amended (T-0045, T-0087, T-0088, T-0089, T-0122, T-0137, T-0143, T-0144, T-0146,
  T-0150); inbox lines in eleven lanes; calls C-248 to C-274; notes on the app, elec, fw and sim reports.
- **Tyler's O-5 (human-assist, merged before this run) folded in.** Parts lists unchanged.
- **Three PRs entered review during the run (#149 T-0147, #152 T-0055, #155 T-0069): not read by this run.**

## Ready queue

| Lane | Ready |
| --- | --- |
| demo | T-0134, T-0135, T-0151, T-0148. Waiting: T-0152 on T-0151; T-0145 on T-0144 |
| app | **T-0156 (status reads end in FAULT), P1**; T-0150 (ICD-04), T-0062 (claimed, #158), T-0085 |
| bom | T-0102, T-0119, T-0143. Waiting: T-0120 on T-0102 |
| cad | **T-0147 in review (#149), not read by this run**; T-0056, T-0060, T-0061. Waiting: T-0144 |
| docs | T-0115, T-0116. Waiting: T-0162 on T-0158 |
| elec | T-0071, T-0087, T-0088, T-0159 |
| fw | **T-0137 (rework, P1) claimed at 18:24 UTC as #156 on the old branch; its scope is the amendment in the task file**; T-0122, T-0129, T-0158. Waiting: T-0128 on T-0122; T-0099 on T-0071 |
| mech | **T-0055 (#152) and T-0069 (#155) in review, not read by this run**; T-0089, T-0094, T-0153 |
| qa | T-0107, T-0114, T-0146, T-0161. Waiting: T-0138 on T-0114 |
| sim | **T-0157 (camera in CI, mirror fix), P1**; T-0043 (**T-0045, the G2 suite, waits on it**), T-0100, T-0130. Waiting: T-0131 |
| sys | **T-0155 (how the wall grows by columns), P1, claimed (#157)**; T-0097, T-0139, T-0154 |
| vision | T-0074 (start from branch `task/T-0074`), T-0101, T-0108. Waiting: T-0160 on T-0157 |

At or over 4 ready in app, demo, elec, fw, mech, qa, sim and sys: **create no task there until they drain.**
**Expect T-0155 to propose tasks in mech, cad, elec, fw, sim, demo and bom; make room for them first.** Also proposed
this run, not yet tasks: a `link_down` fault in the twin (sim); evening out the station light in the camera model
and amending ADR-0006/ICD-06 (elec, after T-0157); publishing `firmware.bin` as a release asset (sys, F4); a
firmware-side limit on the pump when the Pi or link is dead (fw); adding `fw-board` and the camera check to the
protocol's required checks (sys). Proposed,
not yet tasks: the app shell against a fake ICD-04 server (app, after T-0150); "cover opened" and "retrieved tray
not empty" rows in the state machine, and gating recovery moves on the cover loop (app, after T-0071); cover sensor
seats and the wire path past the keepers (cad, after T-0071); a magnet-pair coupon for B-003 (cad); switch states
and plunger over-travel in the replay's frames (sim, N8); moving bodies in the demo's interference check (demo);
demo families N3 to N7 (one when T-0151 merges); fetch the Pi 4, union tee and anti-backlash nut drawings through
CI (demo); browser tests at phone width (demo); `P-` IDs and marks on shell pieces, a print plan, what holds a
window pane (cad); replace the `pick_head` envelope after T-0060 (cad); per-step guide pictures (demo/docs);
calibration job, `EXPECT` in the service after T-0137, bulk-confirm, sign-in (app); the cover loop in the twin
(sim); a lift current limit (fw with elec, after T-0052); restate TH-H2's band after T-0137 and T-0129, a crash
check beside B-002's fast-margin mark, cold-read protocol, a CI guard on Tyler's ticks (qa); a repo-wide
evidence-tag check (sys, noted in T-0097).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003 (tolerance coupon), B-004 (measure cards), B-005 (shelf joint).**
- B-001 and B-002 need bought parts; Tyler orders once, at the order point. Their thresholds stay `[assumed]`.
- **Never show an order as "awaiting approval"** (`meta/PROTOCOL.md` step 5). `human/REVIEW.md` section 3 lists what
  changed in the parts lists since the last run (compare `release/bom/bom.csv` and `human/orders/` with the previous
  synthesizer's merge commit; this run's is the base for the next) and the unmet OP lines.
- **One setting only Tyler can change, recommended (C-212):** require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **O-5 against everything drawn:** one belt along the wall, 800 mm one-piece rails (Amendment 2, being drawn in
  T-0147), the base layout (T-0089), pocket numbering and capacity in the twin, service and catalog, C-18 and
  C-19. **Work in flight on rails and base is not wasted but will be revisited; T-0155 says how.**
- **T-0137's rework and T-0122 both edit `machine.cfg`, ICD-03 and the twin**; fw runs them one at a time: take
  T-0137 first.
- **The Pi must move:** both cables reach only with its centre in X 30 to 80, Y 95 to 190 (T-0089), on `[assumed]`
  socket positions (T-0159).

- **The travel rule in three places:** twin (done), firmware and ICD-03 (T-0122: match `travel_path`, pump-on
  `PARK` included). T-0122, T-0128, T-0137 and T-0140 touch the same twin, ICD-03 and `machine.cfg`: build on what
  has merged. ICD-03 line 178 and its Verification counts are stale (T-0137).
- **The blueprint against the overrides:** O-1 is drawn; O-2 and O-3 are not: `main` draws 808 mm rails, 20 mm
  seats and a follower box, and the page still says "no screen" (T-0144, T-0145, T-0147).
- **Covers against the rest (T-0124 predates Amendment 2):** the lid boss at tower and cap ends 1 mm from the
  socket web (T-0147); ADR-0018 and `cover_check.py` still say 3 mm lids, 198 g, 5 kg on top (T-0153); the ADR's
  reed sensor cannot sense a cover beside a fixed pair (T-0071); ICD-01 says 273 mm (T-0094).
- **Switch geometry is not settled:** the D2F hole datum in `cad/bought/d2f.py` is `[assumed]` and a reviewer
  doubts it from recall; the Z-home lever room (1.9 mm) and trip height depend on it (T-0151 reads the drawing).
- **Tray springs:** drawn fitted at 33 mm they pop the tray 5.1 mm, not ADR-0016's 18 mm (T-0069).
- **ICD-03 3b** says everything refuses after a probe error; config and twin leave four commands working (T-0122).
- **The screen against the drawn machine:** the panel (143.4 mm) is taller than a tower segment (100 mm), and the
  tower front carries rail sockets and the home stop (T-0144); the Pi must reach both the camera's 150 mm cable and
  the display's (T-0089, T-0142, T-0088); ADR-0025 assumes a 2 GB Pi, Tyler's is 4 GB (T-0143, T-0146).
- **Amendment 2 against the drawn machine:** a gusset B5 allows under the tower socket would hit the lift screw
  (T-0147); screw axis y ≤ 211, head plus beam under 1.1 kg (T-0055); `section_check.py` and the CAD disagree on
  the mast (240/236) until T-0147; E is 69,000 in one mech script and 70,000 in the other.
- **Stated twice:** the travel height (43.115 in `retriever_envelope`, 43.1 in the twin; T-0094); the cable loops
  (T-0134); `demo/blueprint.json` still calls `retriever_envelope` not a machine part (T-0135).
- **Tag forms:** `[measured: this session]` is used for simulation runs in many findings though `CLAUDE.md` keeps
  `measured` for bench results; `[verified, ADR-0025]` and `[verified: brief above]` have no page or date
  (T-0134, T-0097).
- **ADR-0016 against the drawn parts:** reach motor not in line with the beam; tray finger 34 mm off centre;
  S-024's plate 3 mm against 6 mm → T-0055, T-0069. Motor shaft directions are demo's guesses (C-157).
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
- **Numbers**: ADR-0019 reserved → T-0087; ADR-0027 is T-0155's; next free ADR-0028. Next bench request B-006. Next task T-0163. Next
  call C-275 (**workers: do not number calls yourselves; T-0136 did and it happened to fit**). S-041 and S-042 are
  named by ADR-0018 with no row; next `S-` ID S-043 (T-0143 takes it). Next `F-`
  ID F-006. Next `P-` ID P-012.
- **Runs die silently, sometimes after finishing**: push early; release as the last push.
- **Review sub-sessions could not fetch some vendor pages** (StepperOnline, a datasheet PDF: approval prompt timed
  out). Prices a reviewer cannot re-read are said so in the run log, not passed as checked.
- **Synthesizer practice that worked:** one fresh reviewer per PR in its own worktree; **before merging, merge all
  open review branches into one local worktree on `main` and run the CAD build, sweep, demo check and every test
  suite there** (about 20 minutes; `pytest cad/tests` alone takes 5) (a PR's green CI predates the PRs merged before it); fix on the worker's branch and let CI re-run.

## Lane reports

All twelve at Proposed; Tyler has ticked none, so none was unticked. Notes added this run on app, elec, fw and sim.
The fw report (refreshed by T-0117) describes T-0137's touch as if merged; its top note says what is true on
`main`. No lane is complete.
