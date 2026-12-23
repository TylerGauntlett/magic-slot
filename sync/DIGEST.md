# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-23 about 13:30 UTC, run R-20261223-1241-synthesizer (#455).
**48 review notes folded in, all merges** (T-0162 partly met): app T-0295, T-0298, T-0323, T-0324, T-0339, T-0341, T-0342, T-0346, T-0347,
T-0352; bom T-0285, T-0320, T-0337; cad T-0305, T-0308, T-0310, T-0311, T-0312, T-0319, T-0322, T-0328, T-0332, T-0338; docs T-0162, T-0172,
T-0296, T-0327; elec T-0283; fw T-0293, T-0299, T-0313, T-0340; mech T-0286, T-0287, T-0290, T-0297, T-0318, T-0330, T-0336, T-0357; qa T-0288,
T-0317, T-0344; sim T-0130, T-0304, T-0314; sys T-0173; vision T-0294. The reviewer created T-0318 to T-0365; this run T-0367 to T-0372.
Human input: none. **Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

**ADR-0029 (2026-12-13, Tyler):** review is its own Opus role (`magic-slot reviewer`, at most `park_after_merges`
PRs a run, bookkeeping by `meta/bookkeep.py`, one note each in `sync/reviews/`); the synthesizer folds the notes in.
Calls live in `human/calls/CALLS.md`; settled detail in `sync/REFERENCE.md`; inboxes keep their newest 60 entries.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-1679).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* `sim e2e`, `sim twin`, `service` and
   `sim pi parity` are green on `main` at 53c22e6 (runs 51328680361, …402, …346, …430). `collide.py`'s `ACCEPTED` is **empty**
   (T-0322). Left: `E_REACH_LIMIT` is a Klipper-only test (**T-0367**, new); "at one commit" was shown once (`order point` run
   48686220295 at bb880b3, T-0225) and must be shown again at the commit that is declared.
2. *All six ICDs at Frozen.* All Draft. **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.**
   - ICD-03: **marked ready** (T-0313); T-0323 and T-0340 added text, no command, error name or limit. T-0369 may change a rule.
   - ICD-06: **marked ready, nothing on its list** (T-0294). T-0325 may add one `settings` key: before the freeze, or as an amendment.
   - ICD-01: needs **T-0196** (sim) and **T-0247** (mech). T-0287, T-0297, T-0328, T-0330 are done.
   - ICD-02: needs **T-0289** (in review, #450), **T-0240** (also the tube row, 2.0 m is 22 mm short at four columns), **T-0300**; T-0362 after.
   - ICD-04, ICD-05: no open decision, but both still gain names with every app merge (T-0359, T-0351, T-0360, T-0353). The app lane
     marks them ready when the HTTP surface stops growing; T-0302 corrects ICD-04's "Open in this draft".
   - Freeze plan `docs/interfaces/README.md`: `order_point.py` counts rows 5, 8, 18 open; 8 and 18 are settled in ICD-06 (**T-0371**, new).

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main` (`python3 meta/order_point.py`: 1 met, 7 not met, 6 by hand today). F4 is "order, bench, build" (Tyler's G4).
Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 8 and 9)

| | Override | Left to do |
| --- | --- | --- |
| O-1 | Outside walls held by magnets (ADR-0018 + Amendments 1, 2: lid 5 mm, 0.45 kg) | Drawn, the back reeds' clip included (T-0308). Left: the wire channels in the bases (T-0309, after B-006, T-0289, T-0362) |
| O-2 | A screen showing the catalog (ADR-0025) | Bench results only |
| O-3 | The top rail must do something (ADR-0027 cuts the rails per column) | Drawn; the guide builds it as drawn (T-0296). Nothing virtual left |
| O-4 | Every component lifelike, real dimensions (ADR-0026) | The lift nut, cart plate, bridge and lift side are drawn as bought and built (T-0319, T-0322, T-0338) |
| O-5 | The wall grows one 1 × 2 column at a time (ADR-0027 + Amendments 1, 3, 4) | The order is settled and played (T-0310), the frame is two prints so every column goes on alike (T-0332), the manual has it (T-0172). Left: the prop on the page (T-0334), rail snaps that bend (T-0333), the added column's sensor wires (T-0362) |

OP-7 reads the task IDs in the override table of `human/REVIEW.md` section 0: adding an ID there changes its count.

## Settled designs and built checks

In `sync/REFERENCE.md`, one bullet per area; the last bullet lists what these 48 merges settled. Read only your lane's bullets.

## Ready queue

| Lane | Ready (in review marked) |
| --- | --- |
| app | T-0359 (P1, **in review #452**), T-0349, T-0351, T-0354, T-0302, T-0306, T-0364. Waiting: **T-0353 (P1, on T-0349)**, T-0360 and T-0361 (on T-0359) |
| bom | T-0214, T-0284, T-0350 |
| cad | **T-0365** (the nut arm on the root block), T-0333, T-0197, T-0316. Waiting: T-0309 (`needs: bench:B-006`, T-0289, T-0362) |
| demo | T-0218, T-0222, T-0303, T-0334 |
| docs | T-0292 (**in review #453**), T-0301, **T-0370 (new)**. Waiting: T-0345 (on T-0289), T-0363 |
| elec | T-0289 (**in review #450**), T-0240, T-0300. Waiting: T-0362 (on T-0289) |
| fw | **T-0213 (raised to P2: T-0343 and T-0348 wait on it)**, T-0356, **T-0369 (new)**. Waiting: T-0329 (on T-0301) |
| mech | T-0186 (**in review #454**), T-0247, T-0358, **T-0372 (new)** |
| qa | T-0239, T-0321, T-0331, T-0355 |
| sim | T-0196, T-0326, **T-0367 (new, P2)**, **T-0368 (new)**. Waiting: T-0335 (on T-0325) |
| sys | T-0200, T-0220, T-0250, **T-0371 (new, P2)** |
| vision | T-0221, T-0238, T-0315, T-0325 |

`lock.py capacity` is the live view. Every lane holds three or more ready or in review: **create no task until a lane drains.**
Proposals not yet tasks are the lines marked (proposed) in each lane's `INBOX.md`; read only your own lane's. Left as proposals this run:
app's later routes (`/events`, corrections, exports and settings, photos, `PiInputs`, "Check for an update", a `calibration_resent`
notice, a full calibration asked for after a catalog restore); the camera adapter (vision); an end-to-end scenario with the real
`station.Station`, after `simulation/camera` follows ADR-0013 Amendment 1 (sim); build cad's manifest once in `collide` (sim); the struts'
screws, the pad screw and the gantry plates' holes in the blueprint, `assembly.build(columns=n)`, freeing `mast_cap`'s rear prong (cad);
the lever drawn moving during `MEASURE_WALL`, a README picture of the column going on (demo); `elec cables` among OP-2's checks (sys);
re-placing the magnets after B-002 step 43 (elec); the rail's movement when a frame bends under a loaded lid (mech).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-006 all `Status: requested`, no result in hand).
  **B-006 Part A: both bases changed in T-0311** (the deck is a separate plate): print `bin_base` and `bin_base_board` from one `cad`
  build after that merge, no supports. A plain base printed before it does not fit a board base printed after. **B-003 has nine
  files** (T-0312: two ladders added, the seven old ones unchanged). B-005's prints are unchanged. Part B's `bin_cap_base` changed
  by its leaf's corner (T-0305). B-001's `photo_station_frame` and B-002's `pick_head_mount` are printed from files after T-0312.
  **B-002 changed while requested** (T-0288, T-0344): a printed copy of the page is stale.
- **Not to be printed yet:** P-028, the root block (T-0365 joins the nut arm to it; T-0239's caliper check of the nut comes first).
  P-030, the cart bridge, is printed only after B-002 step 45 reads the bought plate.
- Tyler orders once, at the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what
  changed in the parts lists since the last run and the unmet OP lines. Any cad change to a bench print: read the bench page's
  `Status:` first and say in the finding whether its prints changed.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **Two tasks are numbered T-0365:** `main` has cad's (the nut arm); #452 (T-0359, in review) adds an app task under the same id.
  The reviewer renumbers #452's to **T-0366** before merging (C-1682). This run's tasks start at T-0367.
- **T-0292 is in review (#453) while its front matter waits on T-0365** (added after it was claimed): the reviewer merges
  what stands and leaves the root block's step to an amendment, or holds it for T-0365.
- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0196, T-0247. ICD-02: T-0289, T-0240, T-0300,
  T-0362. ICD-03: T-0369 (and T-0367 reads it). ICD-04 and `openapi.yaml`: T-0359, T-0351, T-0302, T-0360, T-0361, T-0349. ICD-05:
  T-0359, T-0351, T-0306. ICD-06: T-0325. `pickplace.py`, `jobs.py`, `serve.py`, `STATE_MACHINE.md`: T-0359, T-0349, T-0351, T-0306,
  T-0364 (`test_every_transition…` catches a badly merged table). `section_check.py`: T-0186, T-0247, T-0358, T-0372 (blocks are
  kept side by side). `cad/manifest.lock.json`, `demo/cad_positions.json`, `lanes/qa/supports.md`: T-0365, T-0333 (regenerate after
  merging `main`). `bin_shell.py` and `bin_tower_top`: T-0333 after T-0328 (one print). `machine.cfg`: T-0369, T-0348.
  `release/firmware/`: T-0213, T-0356, T-0343, T-0348. `release/guide/`: T-0292, T-0301, T-0345, T-0370. Bench pages and
  `thresholds.md`: T-0239 (B-001, B-002, B-005, B-006), T-0321, T-0331. `build_bom.py`: T-0214, T-0284, T-0350 (run it after merging).
  `demo.yml`: T-0303. `cad.yml`: T-0316. `guide-pages.yml` or a new workflow: T-0370 (name it in `meta/PROTOCOL.md`; T-0250).
- **Cross-lane couplings CI now enforces:** a cad change to a seat that alters a wire length turns `elec cables` red (T-0283); a
  rename of `beam_root.py`'s slot loop, `mast_cap.py`'s `BACKSTOP`, a rail part or a `wall.units` id fails `section_check.py` or
  `collide` by name; a changed calibration constant must change ICD-03 section 6 (b) in the same pull request (`sim twin`);
  `sim-klipper` runs on ICD-01 and `lift_current.py`. An edit to `ACCEPTED` needs `python3 demo/cad_sync.py`.
- **The lift's stall:** first limit 60 N (the root block's M3 seats, T-0344), steady push about 51 N; ADR-0016 lines 879 and 907
  still say the plate yields first at 63 (T-0372). `LIFT_RUN_A` is typed, not read (T-0372). A stall at speed is not counted
  (T-0358). At full current the block slips up to 0.24 mm and the wall is calibrated again (C-1677); no bench row reads that friction.
- **The motors let go after 600 s; ADR-0027 says they hold** while a column is changed (T-0369; the manual says ten minutes).
- **Trays put back off their seat (TH-Y3, ±0.5 mm `[assumed]`)** now set figures in the service (T-0339, T-0346, T-0347); at
  0.5 mm every seating 71 of 120 walls are still doubted, at 0.4 none. B-002 decides. Accepted (C-1603): one card left on or taken
  from a re-seated tray is not noticed. The machine moves by itself a few seconds after the retrieved tray is shut (C-1658).
- **The service on a Pi:** nothing has run there. T-0349 → T-0353 (motion client) and T-0354 (install, systemd; OP-10) are the path.
  A damaged variables file stops Klipper until moved aside (T-0348, after T-0213). `firmware_restart` in state `error` silences
  Moonraker; CI holds that as known, so an upgrade that cures it turns `fw-pi-install` red on purpose (T-0349).
- **The lid's load is 0.45 kg, 5 mm (C-970).** Still saying 2 kg: `docs/ARCHITECTURE.md:40` (T-0200), ICD-01 and
  `lift_tolerance.py` (T-0247); ADR-0018 line 278 (cad, proposed). `retriever_envelope.py` about line 564 still quotes 62.7.
- **The guides:** the steps describe the joint frame as one piece (T-0345); the Pi shows pinned `guide-20261213`, older than four
  merges (T-0329); `pytest lanes/docs` fails one test on `main` and runs in no workflow (T-0370); setup stops after chapter 4 until
  the service installs (T-0354); `firmware.bin` has no durable address (T-0356). No cold read by another reader yet (T-0355).
- **The demo page** is under its 3.0 MB limit (ADR-0026 decision 6). **Any new piece of the add-on or the cap must be named in
  `demo/grow.json`** or `demo/build.py --check` fails. The page lists no misfit; small screws are not drawn (C-1587).
- **Checks that must be green** are listed in `meta/PROTOCOL.md` (T-0173); merge on CI, never on local suites. **CI limits:** `cad / build` 35 min, `collide` 15 min (about 6 used), `demo.yml`'s `build` 20 min; tests in `cad/tests` and
  `simulation/blueprint` run on two workers, so none may write to a path another file uses. A run cancelled at a limit says so:
  re-run with `rerun-failed-jobs`. A `demo` run on `main` is cancelled by the next push to `main`: read the newest one.
- **Statements that exist more than once:** the wall count (firmware, service, twin); depth (247 / 250 / 251 / 254 in the
  architecture, 271 as drawn: T-0200); ICD-03 has fourteen commands, the architecture says nine (T-0200); P-027 to P-033 missing
  from ADR-0012 (T-0371); ADR-0008 section 1's `twin` default (T-0220).
- **`bookkeep.py since` and `human-input` return a synthesizer's own claim commit on its branch, and fail on a shallow clone**
  (T-0250, amended): take the base from `git log --grep='^Synthesizer run' origin/main` after `git fetch --shallow-since=<date>`
  (this run: 6ead9e82). The `bom` workflow does not run on `human/bench/**` (T-0250).
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder rung 2).
- **Numbers:** next free ADR-0030. Next bench request B-007. Next task **T-0373** (T-0366 is kept for #452). Calls: `meta/bookkeep.py`
  numbers them. Next `S-` ID **S-083**, `F-` **F-028**, `P-` **P-034**, risk RK-34. Take IDs last, and check open pull requests.
- **`human/REVIEW.md` sits near its 50 KB limit between synthesizer runs** because section 5 grows with every merge; the reviewer
  shortens rows to pointers, and the synthesizer's `roll` empties it. With 48 merges it passed the limit: fire the synthesizer
  when `capacity` says so, not later.

## Lane reports

All twelve at Proposed, none ticked by Tyler, none complete. No headline was added or changed by these merges (the lift nut's
kind changed, C-1498; the drive, mech's decision 2, did not). Status notes refreshed in every lane but demo.
