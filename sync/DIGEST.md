# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-05, run R-20261205-1516-synth (eight merges: T-0105,
T-0111, T-0112, T-0113, T-0123, T-0125, T-0126, T-0132).

## Where we are

Phase **F1 Discover**. G0 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody waits on
Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G1 (agent), still one line short, unchanged this run.** B-002 stage 2 names M3 screws that have no
register row. **T-0136 (bom, P1, ready; no run has taken it) adds the row. The next synthesizer ticks G1 when
T-0136 is merged and B-002's "Not in the register yet" paragraph is gone**, and writes one evidence line per
criterion under G1 in `human/GATES.md`. Then T-0045 (F2) becomes workable.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 is "integrated without hardware" and ends at **G3 = the order point**:
fourteen lines OP-1 to OP-14 met at one commit of `main`. F4 is "order, bench, build" (Tyler's G4). Order-point
work sits in F1 tasks today; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0)

| | Override | State |
| --- | --- | --- |
| O-1 | Outside walls held by magnets, quickly removed | **ADR-0018** decided; top-load figures corrected by T-0126. **T-0124** (cad, P1, ready again: its run died at the claim) draws the seats, lid sag and the cover-to-lid gap; the cover loop is T-0071's (elec) |
| O-2 | A screen on the machine showing the catalog | **ADR-0025 decided (T-0125, merged): 5-inch Raspberry Pi Touch Display 2 on the tower front, the web app full screen; requirement R14.** Lane tasks: **T-0142** (elec, ICD-02), **T-0143** (bom row), **T-0144** (cad frame; waits on T-0089, T-0142), **T-0145** (demo; waits on T-0144), **T-0146** (qa, B-001), **T-0076** (app, now P1) |
| O-3 | The top rail must do something; rails joined | **ADR-0016 Amendment 2 decided (T-0126, merged): a roller on a printed mast cap bears on the top rail's slot lip; both rails drop into 40 mm sockets; rails 800 mm, column 236 mm.** The retriever is in the manifest (T-0112). **T-0147** (cad, P1) draws it |
| O-4 | Every component lifelike and functional, real dimensions | ADR-0026; nine real models. **T-0133** (switches, springs) running (#137). 51 parts and 22 runs left, by family in `lanes/demo/RECORD.md` |

## What is settled

- Baseline: stacked-pocket wall, one suction picker (ADR-0001). MVP is the 3 × 2 wall. Speeds (Q-008): 100 cards
  filed in about 30 min; an overnight first pull of a new deck. Remote access off the MVP (ADR-0011).
- CAD: build123d 0.13.0 (ADR-0004); CI rejects a part over 250 mm, geometry that drifts from the lock, and (T-0112)
  a part file that is not in the manifest.
- **Form (Tyler, ADR-0015):** enclosed, stackable bins; trays slide out the front of one input/output bin; the top
  and back lift off on magnets (ADR-0018); **a touch screen on the tower front (ADR-0025)**.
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
  **Today: OP-13 met (emptily), OP-14 partly, OP-1 to OP-12 unmet.**
- **Capacity:** 36 positions, 29 storage pockets: 2,900 cards full, about 2,465 at 85 %.
- **Interfaces:** six ICDs at Draft; index `docs/interfaces/README.md` (T-0139 edits it). ICD-02 does not know the
  screen (T-0142).
- **Firmware:** stock Klipper and Moonraker; any fault switches everything off and needs `HOME`; the lift homes
  upward on one switch (ADR-0020). Touch is bounded (T-0109). `TOUCH EXPECT=` gives a fast approach **that ignores
  the switch: the service does not send it (checked in review of T-0105) and must not until T-0137 and T-0140.**
- **Service (T-0105):** speaks ICD-03's seven error names, reads `last_probe_z`, homes after an idle park. **A
  second motion error during recovery, at boot or on restart escapes as a raw exception (T-0141, P1).**
- **Pass thresholds** (`lanes/qa/thresholds.md`, all `[assumed]`, 50 marks): TH-H4 and TH-R2b restated (T-0113);
  TH-H2's band valid only after T-0137; new TH-H5, TH-J1a–c, TH-V1.
- Simulation is evidence for logic and geometry, never contact. Release checks: none built (T-0114).
- Judgment calls C-01 to C-218 are in `human/REVIEW.md`.

## Built and checked

- **Blueprint:** 93 instances of 50 parts, 43 meshes; the retriever is 19 `designed` envelopes riding X, XZ, XYZ
  (T-0112): boxes the real parts must fit, not the parts. Bought parts take their place from cad through the
  generated `demo/cad_positions.json`: **a pull request that moves a cad part must run `python3 demo/cad_sync.py`.**
- **The page is tested in headless Chromium in CI (T-0111):** 47 tests in `demo/tests`; a console error or a
  missing browser fails `demo`. `[verified]` tags in the inventory must carry a page and a date (`tag_problems`).
- **Pictures:** CI renders them; never run `demo/preview.py` for commit or commit PNGs. Since T-0132 the job that
  holds write permission (`blueprint-publish`) runs only the base commit's `diff.py` and `publish_pictures.sh`, so
  **a change to those two scripts takes effect on pull requests only after it merges**. Pictures of closed pull
  requests are pruned on Mondays. First `main` run of the reworked `pictures` job: green (c9fc4ca).
- **Collision sweep:** 5,663 moves, no interference, smallest travel clearance 1.00 mm, 0.20 mm at home and plunge
  `[derived from assumed]`. Obstacles are printed pieces and rails only; it still reads `retriever_envelope`, not
  the manifest, and **three manifest placeholders lie in the retriever's path unseen** (T-0135, now ready).
- **Twin** (`simulation/twin`): 302 pass, 2 expected failures; has the travel rule. Filing 23.2 s a card, first
  deck pull 21.1 h (T-0123). **Behind ICD-03's bounded touch** (T-0140).
- **Service:** 93 tests. **Firmware macros** under real Klipper in CI: 18 checks, 17 refusals.
- **Recognition** (T-0073): name right 99.8 %; full index T-0074.
- **Bench requests:** B-001 to B-005, all `Status: requested`. B-002 gained a travel section and steps 11b, 12,
  33, 34 (T-0113); its step 11 parameter name is doubted (T-0137 checks under Klipper).
- **BOM register:** 36 rows, unchanged this run. O-001 needed $340.65; O-002 needed $230.70. No machine total
  (T-0102, then T-0120). `order-01-bench.md` is behind the register (T-0136). Lines that may not be buyable today:
  S-024, S-020, S-011 (T-0136). **Decided, no row yet:** the screen (T-0143); two MR52ZZ bearings and a 2 × 10 mm
  pin, S-023 cut 800 + 800 + 236 (T-0102); S-041 magnets, S-042 reed sensors (T-0102).

## What happened this run

- **Merged eight worker PRs**, each read by a fresh reviewer in its own worktree; all passed: #128 T-0105, #122
  T-0111, #131 T-0113, #125 T-0125, #135 T-0132, #126 T-0112, #133 T-0123, #129 T-0126.
- **#126 would have turned `main` red:** with T-0111's browser tests, one page test failed by 0.015 mm (manifest
  head 43.115 against the twin's travel lip 43.1). Found by test-merging all open branches locally before merging.
  Fixed on the worker's branch (tolerance 0.02, noted in the test), re-run by CI; T-0094 removes the difference.
- **#129 (T-0126) was a finished run that never released** (status review, finding and log pushed, then silence).
  At six hours I cleared its lock, relabelled it `review`, reviewed and merged it instead of closing it (C-214).
  **#134 (T-0124)** held only its claim: closed, task back in the queue.
- New tasks T-0141 to T-0148; 16 tasks amended; inbox lines in all twelve lanes; calls C-197 to C-218; notes on
  seven lane reports; two slips in the qa report and one in the demo report corrected.
- No parts-list change. G1 not ticked. Nothing new from Tyler under `human/`.

## Ready queue

| Lane | Ready |
| --- | --- |
| demo | T-0133 (**running**, #137); T-0134, **T-0135 (sweep bought parts; now ready)**, T-0148. Waiting: T-0145 on T-0144 |
| app | **T-0141 (recovery ends in FAULT)**, **T-0076 (screens, incl. the machine's)**, P1; T-0062, T-0085 |
| bom | **T-0136 (M3 row, order page; G1 waits on it), P1**; T-0102, T-0119, T-0143. Waiting: T-0120 on T-0102 |
| cad | **T-0124 (covers)**, **T-0147 (top-rail roller and sockets)**, P1; T-0056, T-0060, T-0061. Waiting: T-0144 |
| docs | T-0115, T-0116 |
| elec | **T-0142 (screen in ICD-02), P1**; T-0052, T-0071, T-0087, T-0088 |
| fw | **T-0137 (guard the fast touch; samples), P1**; T-0122, T-0129, T-0117. Waiting: T-0128 on T-0122; T-0099 on T-0071 |
| mech | T-0055, T-0069, T-0089, T-0094 |
| qa | T-0107, T-0114, T-0146. Waiting: T-0138 on T-0114 |
| sim | **T-0140 (bounded touch in the twin), P1**; T-0042, T-0043, T-0100, T-0130. Waiting: T-0131; T-0045 on G1 |
| sys | T-0097, T-0139 |
| vision | T-0074 (start from branch `task/T-0074`), T-0101, T-0108 |

Over 2 to 4 per lane in cad, elec and sim: **create no task there until they drain.** Proposed, not yet tasks:
switch states and the vacuum reading in the replay's frames (sim); demo families N2 to N7 (make one when T-0133
merges); fetch the Pi 4, union tee and anti-backlash nut drawings through CI (demo); browser tests at phone width
(demo); `P-` IDs and marks on shell pieces, a print plan, what holds a window pane, the rail's vertical support
(cad); replace the `pick_head` envelope with the drawn head after T-0060 (cad); model the retriever's bought parts
in `cad/bought` (demo); per-step guide pictures (demo/docs); calibration job, floor table from calibration,
`EXPECT` in the service after T-0137 and T-0140, covers in the state machine, bulk-confirm, sign-in (app); the
cover loop in the twin (sim); a lift current limit (fw with elec, after T-0052); restate TH-H2's band after T-0137
and T-0129, cold-read protocol, a CI guard on Tyler's ticks (qa); a repo-wide evidence-tag check (sys, noted in T-0097).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003 (tolerance coupon), B-004 (measure cards), B-005 (shelf joint).**
- B-001 and B-002 need bought parts; Tyler orders once, at the order point. Their thresholds stay `[assumed]`.
- **Never show an order as "awaiting approval"** (`meta/PROTOCOL.md` step 5). `human/REVIEW.md` section 3 lists what
  changed in the parts lists since the last run (compare `release/bom/bom.csv` and `human/orders/` with the previous
  synthesizer's merge commit; this run's is the base for the next) and the unmet OP lines.
- **One setting only Tyler can change, recommended (C-212):** require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **The travel rule in three places:** twin (done), firmware and ICD-03 (T-0122: match `travel_path`, pump-on
  `PARK` included). T-0122, T-0128, T-0137 and T-0140 touch the same twin, ICD-03 and `machine.cfg`: build on what
  has merged. ICD-03 line 178 and its Verification counts are stale (T-0137).
- **The blueprint is behind every override:** O-1, O-2 and O-3 are decided and not drawn; `main` draws 808 mm
  rails, 20 mm seats and a follower box; the page still says "no screen" (T-0124, T-0144, T-0145, T-0147).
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
  screws → T-0102, T-0136. **A new register row needs an entry or exclusion in `demo/components.json`.**
- Photo station in three places; light strips 31 mm against 60 mm → T-0088. Tray switches → T-0071.
- A full recognition index built without `LINE_FIELDS` would fail open → T-0074.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API, the Actions logs or some vendors; **CI
  can** (ladder rung 2). build123d 0.13.0 installs in a session; `cad/build.py` takes about 4 minutes.
- **Numbers**: ADR-0019 reserved → T-0087; next free ADR-0027. Next bench request B-006. Next task T-0149. Next
  call C-219. S-041 and S-042 are named by ADR-0018 with no row; next `S-` ID S-043 (T-0143 takes it). Next `F-`
  ID F-003. Next `P-` ID P-012.
- **Runs die silently, sometimes after finishing** (#129, #134 this run): push early; release as the last push.
- **Synthesizer practice that worked:** one fresh reviewer per PR in its own worktree; **before merging, merge all
  open review branches into one local worktree on `main` and run the CAD build, sweep, demo check and every test
  suite there** (a PR's green CI predates the PRs merged before it); fix on the worker's branch and let CI re-run.

## Lane reports

All twelve at Proposed; Tyler has ticked none, so none was unticked. Notes added this run on app, cad, demo, mech,
qa, sim and sys. No lane is complete.
