# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-05, run R-20261205-0916-synth (chained; a short run after R-20261205-0802-synth: one merge,
T-0070. Sections below are the 0802 run's, with T-0070 folded in).

## Where we are

Phase **F1 Discover**. G0 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody waits on
Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G1 (agent), still one line short.** The lift parts are in the register (T-0086) and B-002 stage 2 now
cites only register rows, **except the M3 screws** for the motor and printed mounts, which it names and which have
no row. **T-0136 (bom, P1, ready) adds the row. The next synthesizer ticks G1 when T-0136 is merged and B-002's
"Not in the register yet" paragraph is gone**, and writes one evidence line per criterion under G1 in
`human/GATES.md`. Then T-0045 (F2) becomes workable.

**The phases were re-planned (ADR-0023, `meta/PHASES.md`, T-0118).** F3 is "integrated without hardware" and ends at
**G3 = the order point**: fourteen lines OP-1 to OP-14 met at one commit of `main`. F4 is "order, bench, build"
(Tyler's G4): bench proof with bought parts now follows the one order. G1's and G5's criteria are unchanged; G2
gained a pointer to the collision sweep. Order-point work sits in F1 tasks today; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0)

| | Override | State |
| --- | --- | --- |
| O-1 | Outside walls held by magnets, quickly removed | **ADR-0018** (T-0070, merged #123): the whole top (five lid plates) and the whole back (three covers, one per column) lift off on 6 × 3 mm magnet pairs; fronts, end segments, bases and rails stay; a reed loop on one input blocks motion. **T-0124** (cad, ready) draws it, with five corrections from review; the cover loop is T-0071's (elec) |
| O-2 | A screen on the machine showing the catalog | **T-0125** (sys, fable, P1), **running** (#125); T-0076 waits on it |
| O-3 | The top rail must do something; rails joined | End seats drawn (T-0121). **T-0126** (mech, fable, P1: the follower), **T-0112** (cad, P1: the retriever in the manifest) |
| O-4 | Every component lifelike and functional, real dimensions | **ADR-0026** (T-0127, merged): models as code in `cad/bought/`; motors, rails, mast done; 51 parts and 22 runs left, by family in `lanes/demo/RECORD.md`. Next **T-0133** (switches, springs) |

## What is settled

- Baseline: stacked-pocket wall, one suction picker (ADR-0001). MVP is the 3 × 2 wall. Speeds (Q-008): 100 cards
  filed in about 30 min; an overnight first pull of a new deck. Remote access off the MVP (ADR-0011).
- CAD: build123d 0.13.0 (ADR-0004); CI rejects a part over 250 mm or geometry that drifts from the lock.
- **Form (Tyler, ADR-0015):** enclosed, stackable bins; trays slide out the front of one input/output bin. O-1 adds
  removable magnetic covers (T-0070).
- **Mechanics (ADR-0016 + Amendment 1):** fixed beam, lift tower at the left end, track rail in the base, one-piece
  mast, level pitch 100 mm, depth 247 mm. An upper bin rests on cad's front shelf, now with a 3 mm web on each land
  (drawn, T-0121; section ×9.9 `[derived from assumed]`). **While a card is held, the track moves only with the cup
  at or behind the rear-row centre − 0.75 mm.** That line is in the CAD checks and the sweep (T-0121); firmware
  T-0122, twin T-0123. A held card cannot reach past Y 108.2 (`E_REACH_LIMIT`, T-0109, held to the CAD by CI).
- **Which document wins (ADR-0021):** Tyler > bench measurement > ICD > owning lane's newest ADR > the rest. The
  twin, cad's parts and the demo are copies. A part's position is stated once, in cad's manifest. G2 includes the
  collision sweep. Only the synthesizer or a human-assist session writes a bench verdict.
- **The demo is the blueprint (ADR-0017, ADR-0022)** and, in Tyler's words, the integration environment. Lane
  `demo` owns `demo/`, `simulation/blueprint/` and `cad/bought/`.
- **One order, at the order point (Tyler 2026-12-04; ADR-0023).** Never shown as awaiting approval. The synthesizer
  lists the unmet OP lines by number each run in `human/REVIEW.md` section 3, ticks G3 with one evidence line per
  OP line when all hold, and writes the declaration at the top of that page. The point can lapse (red check, changed
  bought part, price older than 30 days): G3 stays ticked, the page says so. Bench lines stay a marked subset.
  **Today: OP-13 met (emptily), OP-14 partly, OP-1 to OP-12 unmet.**
- **Capacity:** 36 positions, 29 storage pockets: 2,900 cards full, about 2,465 at 85 %.
- **Interfaces:** six ICDs at Draft; index `docs/interfaces/README.md` (row 10 is closed in fact; T-0139 edits it).
- **Firmware:** stock Klipper and Moonraker; any fault switches everything off and needs `HOME`; the lift homes
  upward on one switch (ADR-0020). **Touch (T-0109):** bounded by a frame shift (stops 5 mm under `EXPECT` or 2 mm
  under an empty floor), trip height in `_CC.touch_z`, any probe error needs `HOME`. `TOUCH EXPECT=` gives a fast
  approach **that ignores the switch: not to be used by the service until T-0137 guards it.**
- **Calibration (ICD-03 section 6):** by touch; `CAL_TOUCH` and `SET_LEVEL_OFFSET` proposed (T-0128).
- **Pass thresholds** (`lanes/qa/thresholds.md`, all `[assumed]`). TH-H4 and TH-R2b do not work as written; TH-H2's
  three-sample cure is refused 21 to 58 % of the time by the configured tolerance (T-0113, T-0137).
- Simulation is evidence for logic and geometry, never contact. Release checks: none built (T-0114).
- Judgment calls C-01 to C-196 are in `human/REVIEW.md`.

## Built and checked

- **Blueprint:** every placed instance of cad's manifest drawn from its mesh (84 instances of 41 parts, 27 meshes).
  31 bought parts take their place from cad through the generated `demo/cad_positions.json` (T-0110): **a pull
  request that moves a cad part must run `python3 demo/cad_sync.py`** or `cad-positions` goes red. Nine parts carry
  a real model (T-0127); shafts turn with the axes. The retriever is still hatched boxes (T-0112).
- **Pictures (T-0083):** CI renders them. `main`'s go to the orphan branch `blueprint-pictures` (seen working:
  `main/commit.txt` named a CI-rendered commit this run); a pull request that changes a blueprint input gets one
  before/after comment (seen on #112). **Do not run `demo/preview.py` or commit PNGs.** The `blueprint-diff` job
  holds a write token while pull-request code runs (T-0132).
- **Collision sweep:** 5,663 moves, no interference, smallest travel clearance 1.00 mm `[derived from assumed]`.
  Obstacles are printed pieces and rails only (T-0135 after T-0112). The travel rule is a copy inside
  `collide.goto()` until T-0123; six replay frames still carry a card through the webs.
- **Twin** (`simulation/twin`): 244 tests (242 pass, 2 expected failures), follows ICD-03 as of T-0104, default
  layout enclosed (T-0092). **Behind ICD-03 again after T-0109** (no `expect`, no bounded no-trigger, `E_NOT_HOMED`
  after a probe error, single-speed touch time) → T-0140. `test_icd.py` checks names only.
- **Service:** 80 tests on the enclosed layout, station and lights before every read, all transitions exercised.
- **Firmware macros** under real Klipper in CI: 18 checks, 17 refusals.
- **Printed shell:** two more distinct pieces this run (top tower, top cap) and the prop P-011. **Recognition** (T-0073): name right 99.8 %; full
  index T-0074. **Move times** (T-0082): 32 to 41 min per 100 filed, 20.8 h first deck pull, before any faster touch.
- **Bench requests:** B-001 to B-005, all `Status: requested`. B-002 stage 2's tables were brought to the register
  this run; its steps are unchecked against a 200 mm screw and 240 mm column (T-0113).
- **BOM register:** 36 rows (30 before). O-001 needed $340.65 (was $320.67); O-002 written, needed $230.70.
  `order-01-bench.md` is behind the register (note at its top; T-0136). No machine total (T-0102, then T-0120).
  Lines that may not be buyable today: S-024 "Unavailable", S-020 "On Demand", S-011 "quote request" (T-0136).

## What happened this run

- **Merged nine worker PRs**, all checks green: #119 T-0083, #115 T-0086, #116 T-0092, #113 T-0104, #120 T-0118,
  #110 T-0110, #112 T-0121, #117 T-0109 (released during the run), #114 T-0127. Each was reviewed against its
  criteria by a fresh reviewer; T-0083 and T-0110 were partly met and merged with follow-ups (T-0132, T-0134).
  Conflicts on #110, #112, #114 resolved on the workers' branches (pictures deleted as T-0083 does; demo report
  notes combined; `cad_positions.json` regenerated) and re-checked by CI before each merge.
- Cleared the stale worker lock #118 (T-0070: claim commit only).
- New tasks T-0132 to T-0140; 20 tasks amended; 55 inbox lines; calls C-142 to C-189; B-002 stage 2 edited;
  G3 relabelled in `human/GATES.md`; notes on eight lane reports. G1 not ticked (M3 screws).
- **R-20261205-0916-synth:** merged #123 (T-0070, ADR-0018) after a fresh review; 9 tasks amended, 11 inbox lines,
  calls C-190 to C-196. No parts-list change. G1 still waits on T-0136.
- Nothing new from Tyler under `human/` since his overrides of 2026-12-05 01:35 UTC.

## Ready queue

| Lane | Ready |
| --- | --- |
| demo | T-0111 (**running**, #122), **T-0132 (write token)**, **T-0133 (switches, springs)**, P1; T-0134. Waiting: T-0135 on T-0112 |
| app | **T-0105 (motion interface in the service; no `EXPECT` yet), P1**; T-0062, T-0085. Waiting: T-0076 on T-0125 |
| bom | **T-0136 (M3 row, order page; G1 waits on it), P1**; T-0102, T-0119. Waiting: T-0120 on T-0102 |
| cad | **T-0112 (retriever in the manifest), P1, running (#126)**; T-0056, T-0060, T-0061, **T-0124 (covers)** |
| docs | T-0115, T-0116 |
| elec | T-0052, T-0071, T-0087, T-0088 |
| fw | **T-0137 (guard the fast touch; samples), P1**; T-0122, T-0129, T-0117. Waiting: T-0128 on T-0122; T-0099 on T-0071 |
| mech | **T-0126 (top rail, fable; now also the cover check's span)**, P1; T-0055, T-0069, T-0089, T-0094 |
| qa | **T-0113 (pass marks, report), P1**; T-0107, T-0114. Waiting: T-0138 on T-0114 |
| sim | **T-0123 (travel rule)**, **T-0140 (bounded touch in the twin)**, P1; T-0042, T-0043, T-0100, T-0130. Waiting: T-0131; T-0045 on G1 and its dependencies |
| sys | **T-0125 (the screen, fable), P1, running (#125)**; T-0097, T-0139 |
| vision | T-0074 (start from branch `task/T-0074`), T-0101, T-0108 |

Over the protocol's 2 to 4 per lane in mech and sim: **create no task there until they drain** (T-0140 was made
anyway, because the twin contradicts a merged ICD). Proposed, not yet tasks: switch states and the vacuum reading
in the replay's frames (sim, N8); demo families N2 to N7 (belts, gantries and screw, pneumatics, boards, power,
chains, the rail section from a STEP file) — make one when T-0133 merges; `P-` IDs and marks on shell pieces,
a print plan (cad); what holds a window pane (cad); assert the rail's vertical support (cad); per-step guide
pictures (demo/docs); calibration job (app, after T-0131); mounts in the bases (cad, after T-0089); a lift current
limit (fw with elec, after T-0052); cold-read protocol and a CI guard on Tyler's ticks (qa); the screen's five lane
tasks (from T-0125's finding); bulk-confirm screen, sign-in (app); prune and extend the diff comment (demo).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003 (tolerance coupon), B-004 (measure cards), B-005 (shelf joint).**
- B-001 and B-002 need bought parts; Tyler orders once, at the order point. Their thresholds stay `[assumed]`.
- **Never show an order as "awaiting approval"** (`meta/PROTOCOL.md` step 5). `human/REVIEW.md` section 3 lists what
  changed in the parts lists since the last run (compare `release/bom/bom.csv` and `human/orders/` with the previous
  synthesizer's merge commit; this run's is the base for the next) and the unmet OP lines.

## Cross-lane watch list

- **Twin against ICD-03 and the firmware** (T-0140), and **the service must not send `EXPECT`** until T-0137 and
  T-0140 land. T-0105, T-0122, T-0123, T-0128, T-0137 and T-0140 touch the same twin, ICD-03 and `machine.cfg`:
  build on what has merged. ICD-03's Verification counts are stale (T-0137).
- **ADR-0018 against the drawn parts** (review of #123): `cover_check.py` uses a 700 mm rail span, about 792 mm is
  drawn, so top-load figures are optimistic (1.13 mm at 5 kg, not 0.78); a 3 mm lid sags about 1.5 mm per kg; no
  gap is stated between a back cover and the lid; the magnet seats do not fit the rail slot; the reed sensor may
  not see a cover leave → T-0124, T-0126, T-0071. Proposed, not yet tasks: covers in the state machine (app), the
  cover loop in the twin (sim), covers shown in the demo (demo, after T-0124).
- **The blueprint is behind** O-1 (decided, not drawn), O-2, half of O-3, and the travel rule in the replay (T-0123). The page's "no
  screen" note and its test stand until T-0125.
- **Stated twice still:** the cable loops (`w-loop-track`, `w-loop-mast` against cad's umbilicals, up to 80 mm
  apart) → T-0134. Three manifest placeholders lie in the retriever's path → T-0112.
- **"Designed" on the page** covers 28 bought parts placed by `[assumed]` envelopes that cad calls placeholders
  → T-0134 decides.
- **ADR-0016 against the drawn parts:** reach pulley 6.5 mm inside the top rail; reach motor not in line with the
  beam; tray finger 34 mm off centre; S-024's plate 3 mm against 6 mm → T-0055, T-0069, T-0126. Motor shaft
  directions are demo's guesses (C-157) → T-0055, T-0089, T-0112.
- **Rail length:** drawn 808 mm; 800 mm is what is stocked pre-cut; the listed route is two hand cuts from 1.5 m
  bars, and the guides promise a screwdriver and a hex key → T-0126, T-0102, T-0115.
- **Documents behind ADR-0023:** `docs/ARCHITECTURE.md` section 5, ADR-0014 decision 5 (T-0139); the sim, qa and
  bom reports (notes at their tops); `thresholds.md` line 8 (T-0113); RK-05 (T-0097).
- **`HOME` leaves 0.38 mm** under the ceiling → T-0129. A lift stalled on a stack gives 139 N at the cup with no
  current limit → T-0052.
- **ICD-01 against CAD:** depth 244 against 247; tray floor 9.0 against 4.8 mm; lift tolerance → T-0094.
- **BOM against the machine:** drawn against bought counts differ (switches, springs, motors); no rows for belts,
  pulleys, idler, panes, M3 screws; magnets and a screen coming → T-0102, T-0136. The seller now lists motor
  17HS19-2004S2. **A new register row needs an entry or exclusion in `demo/components.json`.**
- Photo station in three places; light strips 31 mm against 60 mm → T-0088. Tray switches → T-0071.
- A full recognition index built without `LINE_FIELDS` would fail open → T-0074.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API, the Actions logs or some vendors; **CI
  can** (ladder rung 2). build123d 0.13.0 installs in a session; `cad/build.py` takes about 3 minutes.
- **Numbers**: ADRs reserved 0019 → T-0087, 0025 → T-0125; next free 0027. Next bench request B-006.
  Next task T-0141. Next call C-197. S-041 (cover magnets) and S-042 (reed sensors) are named by ADR-0018 with no register row yet (T-0102); next `S-` ID S-043 (S-036 to S-038 and S-040 were released unused, C-142).
  Next `F-` ID F-003. Next `P-` ID P-012.
- **Runs die silently** (#118 this run): push early and often. Review was two over its cap of six when this run
  started; a second PR was released during it.
- **Synthesizer practice that worked:** one fresh reviewer per PR in its own worktree; merge the conflict-free PRs
  first, then bring each remaining branch up to `main` in turn. After resolving a merge on a worker's branch,
  `git add` regenerated files before committing (this run pushed one merge without `cad_positions.json` and fixed
  it in the next commit, before CI).

## Lane reports

All twelve at Proposed; Tyler has ticked none, so none was unticked. Notes added this run on app, bom, cad, demo,
fw, qa, sim and sys. No lane is complete.
