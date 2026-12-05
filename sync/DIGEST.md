# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-05, run R-20261205-0156-synth (scheduled).

## Where we are

Phase **F1 Discover**. G0 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody waits on
Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G1 (agent), one criterion short.** Every exit criterion is met except "B-001 and B-002 written with a
verified parts list": B-002 stage 2 still names S-020, S-023, S-026 and F-001, which have no register row. T-0077
(merged this run) looked the parts up and reserved S-036 to S-040; **T-0086 (bom, P1, ready) writes the rows. The
next synthesizer ticks G1 when T-0086 is merged and B-002 stage 2's table cites only register rows.**

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0), now tasks

| | Override | Task |
| --- | --- | --- |
| O-1 | Outside walls held by magnets, quickly removed to reach the bins | **T-0070** (mech, fable, P1: ADR-0018 says which covers come off; no load through a cover), then **T-0124** (cad, magnet seats) |
| O-2 | A screen on the machine showing the catalog, like a 3D printer's. Reverses ADR-0022 decision 5; a requirements change | **T-0125** (sys, fable, P1: ADR-0025, requirements, architecture); app, elec, bom, cad, demo follow from its finding; T-0076 waits on it |
| O-3 | The top rail must visibly and really do something; rails joined | **T-0126** (mech, fable, P1: the follower and the rail joints, ADR-0016 Amendment 2), **T-0112** (cad, now P1: the retriever, top follower included, in the manifest) |
| O-4 | Overrides C-110: every component as lifelike and functional as possible, real dimensions; the demo is the integration environment | **T-0127** (demo, fable, P0: method as ADR-0026, one family done, the rest listed); T-0112; T-0118 takes his "integration env" into the order point |

ADR-0017's no-Blender, no-physics rule is read as standing (a reading, not his words; C-140).

## What is settled

- Baseline: stacked-pocket wall, one suction picker (ADR-0001). MVP is the 3 × 2 wall. Speeds (Q-008): 100 cards
  filed in about 30 min; an overnight first pull of a new deck. Remote access off the MVP (ADR-0011).
- CAD: build123d 0.13.0 (ADR-0004); CI rejects a part over 250 mm or geometry that drifts from the lock.
- **Form (Tyler, ADR-0015):** enclosed, stackable bins; trays slide out the front of one input/output bin; the user
  does not reach inside in normal use. **O-1 now adds removable magnetic covers** (T-0070 says what of the unbroken
  lid stands).
- **Mechanics (ADR-0016 + Amendment 1):** fixed beam over the pockets, lift tower at the left end, track rail in
  the base, one-piece mast, level pitch 100 mm, depth 247 mm. An upper bin rests on cad's front shelf with a 3 mm web
  on each land; **while the pump is on, the track moves only with the head over the rear row.** Top guide rail
  carried by the tower and cap. Webs, rail seats and prop: T-0121 (running); firmware T-0122; twin T-0123.
- **Which document wins (ADR-0021, accepted this run):** Tyler > bench measurement > ICD > owning lane's newest
  ADR > the rest. The twin, cad's parts and the demo are copies, never authorities; the blueprint rules on *what*
  the machine is and does, never *how much*. A part's position is stated once, in cad's manifest. The G2 freeze
  covers names, shapes, frames and pin tables, not assumed or tuning values. **G2 includes the collision sweep.**
  Only the synthesizer or a human-assist session writes a bench verdict (now in `meta/PROTOCOL.md`).
- **The demo is the blueprint (ADR-0017, ADR-0022)** and, in Tyler's words, the integration environment. Lane
  `demo` owns `demo/` and `simulation/blueprint/` at priority 0.
- **Capacity:** 36 positions, 29 storage pockets: 2,900 cards full, about 2,465 at 85 %.
- **Interfaces:** six ICDs at Draft; index `docs/interfaces/README.md` has 18 conflict rows (ten open).
- **Firmware:** stock Klipper and Moonraker; thirteen commands; any fault switches everything off and needs `HOME`;
  the lift homes upward on one switch (ADR-0020).
- **Calibration (ICD-03 section 6, T-0098, new):** everything found by touch with the cup's switch: each pocket's
  centre from the 30° lead-in on all four walls, wall tops, empty floors. Offsets per pocket, ±3.0 mm, in the
  firmware (C-60 kept); floors and raw touches in the service. First calibration about 25 min unattended, worst
  pocket 0.17 mm (95th percentile) `[derived from assumed]`; breaks near 0.07 mm sd touch noise on a slope.
  `CAL_TOUCH` and `SET_LEVEL_OFFSET` are proposed, not in the config (T-0128). Head rule: nothing within 14 mm of
  the cup axis lower than 5 mm above the lip.
- **One order, at the end (Tyler, 2026-12-04).** Never shown as awaiting approval. Working reading of the order
  point (C-122): G2 ticked, the sim hardware gate green at one commit, CAD v1 of every part, every bought part
  priced within 30 days, guides drafted. T-0118 (sys, fable, P1) writes it as ADR-0023 and re-plans the phases.
- **Pass thresholds** (`lanes/qa/thresholds.md`, all `[assumed]`): see the file. TH-H4 and TH-R2b do not work as
  written (T-0113). TH-J1a/b/c proposed by B-005 (T-0113 adopts).
- Simulation is evidence for logic and geometry, never contact. Release checks: none built (T-0114).
- Judgment calls C-01 to C-141 are in `human/REVIEW.md`.

## Built and checked

- **Blueprint from the CAD (T-0080, new):** `demo/template.html` holds no part geometry; every placed instance of
  cad's manifest is drawn from its mesh (68 of 80; 53 real, 15 hatched "not designed yet" boxes), moving along the
  manifest's axes with the twin's replay. `demo.yml` calls the `cad` workflow. The shell is the real 818 × 247 ×
  273 mm. **The retriever is still eleven hatched boxes** (T-0112). 18 page tests; the browser one is skipped in CI
  (T-0111). Bought parts placed by both files are drawn once at the manifest's place; `stated_twice` in
  `demo/blueprint.json` lists them (T-0110, running).
- **Collision sweep (T-0081, new):** `simulation/blueprint/collide.py`, job `collide` in `demo.yml`, 76 s: the
  retriever's envelopes swept through 5,009 moves against the 51 printed pieces and both rails; **no interference**.
  Smallest clearances `[derived from assumed]`: held card 0.20 mm from a separator lip (plunge), **0.38 mm under the
  ceiling after `HOME`** (T-0129), umbilical 1.00 mm from the back panel. Catches ADR-0015's retract. Bought parts
  are not obstacles yet.
- **Twin** (`simulation/twin`): every test names its layout and runs under both defaults (T-0091, new): 196 pass,
  6 expected failures (98 and 3 per default). `DEFAULT_LAYOUT` is still the open wall; only the service's tests
  hold it there (T-0092, ready; then T-0130 deletes the open wall). Behind ICD-03 (T-0104).
- **Move times** (T-0082): filing 100 cards 32 to 41 min at 85 % full; first 100-card deck pull 20.8 h, on
  `[assumed]` limits. Two-speed touch (T-0109) and a scratch pocket per level would give 23 to 32 min and 8.6 h.
- **Printed shell** (T-0067): 15 distinct pieces, 51 in the MVP. **Assembly manifest** (T-0079): 35 parts, 80
  instances. **Retriever envelope** (T-0068). **Motion macros** under real Klipper in CI, 12 checks.
  **Service**: 12 states, 60 tests, open wall only. **Recognition** (T-0073): name right 99.8 %, confidently wrong
  printings 0 of 2,800, 51.5 % `name_only`; full index T-0074.
- **Bench requests:** B-001, B-002 (match O-001), B-003, B-004, **B-005 (new, T-0095: one real bin column printed,
  200 real cards, calipers, readings over seven days; nothing bought)**. All `Status: requested`.
- **Parts looked up (T-0077, new):** every ADR-0016 part has a stocked source. The registered tube (S-011, Zoro
  1PBR3) is rated 15.9 mm bend radius and "Not Rated for Vacuum"; SMC TU0425 (10 mm) passes. No US shop sells 2020
  V-slot at 808 or 240 mm or a T8×8 screw at 182 mm: two 1.5 m bars and a 200 mm screw, cut by hand, or pre-cut 800
  and 250 mm from China. 2020 second moment 6,531 mm⁴ (3.4× what the top rail needs); slot 6.0 mm, not 6.2.
- **BOM register** (`release/bom/bom.csv`): 30 rows priced 2026-12-04, **unchanged this run**. O-001 = $320.67
  needed, $398.74 at most. No machine total (T-0102). **Assembly guide**: Draft, five chapters.

## What happened this run

- Merged #107 (human-assist record of Tyler's four overrides) and seven worker PRs, all checks green: #103 T-0077,
  #99 T-0080, #100 T-0091, #106 T-0096, #108 T-0098, #101 T-0081, #104 T-0095 (released during the run).
  Conflicts resolved on the workers' branches by merging `main` (#101 `demo/README.md` and a duplicate run-log name;
  #108 ICD-03's Verification and change log) and re-checked by CI before merging.
- ADR-0021 accepted. Overrides turned into T-0124 to T-0127 and amendments to T-0070, T-0112, T-0118, T-0076.
  Follow-ups: T-0128 (fw, calibration commands), T-0129 (fw, homing over-travel), T-0130 (sim, delete the open
  wall), T-0131 (sim, calibration in the twin). Amended T-0060, T-0083, T-0086, T-0092, T-0094, T-0104, T-0111,
  T-0113, T-0115, T-0121. 47 inbox lines.
- Calls C-126 to C-141 in `human/REVIEW.md`. Parts lists: no change. G1 not ticked (T-0086 not run).
- Nothing new from Tyler under `human/` after the overrides of 01:35 UTC. No stale lock.

## Ready queue

| Lane | Ready |
| --- | --- |
| demo | T-0110 (**running**, #110), **T-0127 (lifelike parts, fable)**, both P0; T-0083 (PR diff), T-0111 (page tests in CI), P1 |
| app | **T-0092 (service to the enclosed layout, P1)**, T-0062, T-0085. Waiting: T-0105 on T-0104; T-0076 on T-0125 |
| bom | **T-0086 (register rows, O-002 as a parts list; P1, G1 waits on it)**, T-0119. Waiting: T-0102 on T-0086; T-0120 on T-0102 and T-0118 |
| cad | T-0121 (**running**, #112), **T-0112 (retriever in the manifest, P1)**, T-0060 (head: B-002 stage 1 waits on it), T-0056, T-0061. Waiting: T-0124 on T-0070 |
| docs | T-0115 (format changes; may the builder cut aluminium), T-0116 |
| elec | T-0052, T-0071, T-0087, T-0088 |
| fw | T-0109 (reach limit, two-speed touch, P1), T-0122, T-0129 (homing over-travel), T-0117. Waiting: T-0128 on T-0109 and T-0122; T-0099 on T-0071 |
| mech | **T-0070 (magnetic covers, ADR-0018, fable)**, **T-0126 (top rail, fable)**, both P1; T-0055, T-0069, T-0089, T-0094 |
| qa | T-0113 (pass marks, TH-J1, slope touch; P1), T-0107, T-0114 |
| sim | T-0104 (twin to ICD-03), T-0123 (travel rule), P1; T-0042, T-0043, T-0100. Waiting: T-0130 on T-0092; T-0131 on T-0128 and T-0104; T-0045 |
| sys | **T-0118 (order point, ADR-0023)**, **T-0125 (the screen, ADR-0025)**, both fable P1; T-0097 |
| vision | T-0074 (start from branch `task/T-0074`), T-0101, T-0108 |

The queue is over the protocol's 2 to 4 per lane in cad, mech and sim: **create no task there until it drains.**
Proposed, not yet tasks: `P-` IDs, marks on shell pieces and a print plan (cad, proposed four times); what holds a
window pane (cad); bought parts as obstacles in the sweep (demo, after T-0110 and T-0112); per-step guide pictures
(demo); the calibration job and ICD-04/05 wording (app, after T-0131); calibration chapter (docs); mounts in the
bases (cad, after T-0089); a lift current limit (fw with elec, after T-0052); whole commands timed through Klipper
(sim); consolidation before the machine order (bom); cold-read protocol and a CI guard on Tyler's ticks (qa); the
screen's five lane tasks (from T-0125's finding); bulk-confirm screen, sign-in (app).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003 (tolerance coupon), B-004 (measure cards), B-005 (shelf joint; new).**
  B-005 and B-003 need calipers (S-034 is an optional line of O-001 if he has none).
- B-001 and B-002 need bought parts, and Tyler orders once, at the order point; their thresholds stay `[assumed]`.
  B-002 stage 1 also needs printed parts P-003 to P-007 (T-0060).
- **Never show an order as "awaiting approval"** (`meta/PROTOCOL.md` step 5). `human/REVIEW.md` section 3 lists what
  changed in the parts lists since the last run (compare `release/bom/bom.csv` and `human/orders/` with the previous
  synthesizer's merge commit; this run's is the base for the next) and says whether the order point is reached.

## Cross-lane watch list

- **The blueprint is behind four things Tyler asked for** (table above) and behind ADR-0016 Amendment 1 (no web, no
  travel rule shown: T-0121, T-0123). The page's "no screen" phone note and its test are out of date until T-0125.
- **The retriever is boxes** in the manifest and on the page (T-0112); the sweep reads `retriever_envelope.py`.
- **Positions stated twice** (`demo/components.json` against `assembly.json`), up to 33 mm apart on eleven parts:
  cad's manifest wins (ADR-0021 decision 4) → T-0110. Build nothing on the demo's positions.
- **The twin is behind ICD-03** (`E_NO_TOUCH`, no `set_pocket_offset`, `home` ends at level 0 where `machine.cfg`
  ends at the top level) → T-0104, then T-0105. T-0104, T-0109, T-0122, T-0123 and T-0128 touch the same twin and
  firmware files: build on what has merged.
- **Neither speed Tyler accepted is met on the configured limits** (T-0082) → T-0109, T-0094, T-0062, T-0113.
- **ADR-0016 against the drawn parts:** tray finger 34 mm off centre does not work; lift screw 0.5 mm from the top
  rail, reach pulley about 5.5 mm under it; reach motor not in line with the beam → T-0055, T-0069, T-0126. The
  tube's 15 mm loop is under the registered tube's rating until T-0086 swaps it.
- **`HOME` leaves 0.38 mm** under the ceiling; the switch's over-travel is not budgeted → T-0129.
- **ICD-01 against CAD:** depth 244 against 247; tray floor 9.0 against 4.8 mm; lift tolerance ±2 mm against 1.9
  and 2.0 mm clearances; "per column and level" offsets against per pocket → T-0094.
- **BOM against the machine:** 8 springs, 7 switches, 2 gantry kits drawn against 2, 2 and 1 listed; no rows for
  motors, mast, screw, rails, belts, pulleys, chain → T-0086, T-0102. Magnets and a screen are coming (S-041 on).
  **A new register row needs an entry or exclusion in `demo/components.json` or the `demo` check goes red.**
- **Hand cuts in aluminium** are the cheapest route to the rails; the guides promise a screwdriver and a hex key
  → T-0115 decides, T-0086 looks for cut pieces.
- A lift stalled on a stack gives 139 N at the cup with no current limit → T-0052, then fw.
- Photo station in three places; light strips 31 mm against 60 mm → T-0088, before T-0061. Tray switches → T-0071.
- Old threshold names TH-R1, TH-R2 still cited in ICD-06 and the vision report; 15 ICD rows carry no evidence tag;
  about 15 `[verified]` tags in `components.json` cite a repo file → T-0097, T-0111.
- A full recognition index built without `LINE_FIELDS` would fail open → T-0074.
- **T-0121 must re-lock `cad/coupons/manifest.lock.json`** once the webs are in `_lintel()` (B-005's coupon is cut
  from the bin).
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder rung
  2). T-0077 reached every vendor page by search then fetch. `demo/preview.py` needs `--three-dir` in a session.
- **Numbers**: ADRs reserved 0018 → T-0070, 0019 → T-0087, 0023 → T-0118, 0025 → T-0125, 0026 → T-0127; next free
  0027. Next bench request B-006. Next task T-0132. Next call C-142. Next `S-` ID S-041 (S-036 to S-040 reserved for
  T-0086). Next `P-` ID P-011.
- **Run ids collide**: two workers were R-20261205-0126-worker (T-0081's log is `…-worker-T-0081.md`). Workers
  should check `sync/runs/` on `main` and open pull requests before naming a run (T-0107).
- **Runs die silently**: push early and often; a synthesizer pushes a second commit before it starts reviewing.
  Review was at its cap of six when this run started.

## Lane reports

All twelve at Proposed; Tyler has ticked none, so none was unticked. Notes added this run on demo, mech, cad, sys,
fw, sim, bom, app and elec (overrides and merges). No lane is complete.
