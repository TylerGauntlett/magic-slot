# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-24 about 08:30 UTC, run R-20261224-0734-synthesizer (#508).
**34 review notes folded in, all merges:** app T-0349, T-0351, T-0353, T-0354, T-0359, T-0360, T-0361, T-0366, T-0376, T-0377, T-0382;
cad T-0365, T-0379; docs T-0292, T-0345, T-0370, T-0375, T-0378, T-0380, T-0385; elec T-0289, T-0362; fw T-0213, T-0348, T-0369;
mech T-0186, T-0358, T-0373, T-0374; qa T-0387; sim T-0367, T-0389; sys T-0371, T-0401. The reviewer created T-0373 to T-0404; this run
T-0405 (fw) and T-0406 (cad), and amended T-0220 and T-0372. Human input: none. **Figures live in the files named here; read the file,
do not copy from this page.** Earlier digests are in git.

**ADR-0029:** the reviewer leaves one note per merge in `sync/reviews/` and `meta/bookkeep.py` does the bookkeeping; calls live in
`human/calls/CALLS.md`, settled detail in `sync/REFERENCE.md`. **From 12 waiting notes the synthesizer runs before more reviews (T-0401).**

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-1847).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* `sim e2e` and `sim pi parity` are green on
   `main` at 5db7d23, `sim twin`, `service`, `service moonraker` and `service install` at d401d02. `collide.py`'s `ACCEPTED` is
   **empty**. `twin.FIRMWARE_ONLY_ERRORS` is empty (T-0367): no error name is Klipper-only; nine refusal *texts* are not compared and
   do not hold the gate (C-1847). Left: **`sim e2e` carries one strict expected failure (T-0402, app)**, so it is not "passes" until
   that merges and the mark comes off; and "at one commit" must be shown by the `order point` workflow at the commit that is declared.
2. *All six ICDs at Frozen.* All Draft. **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.**
   - ICD-03: **marked ready**; T-0348, T-0349, T-0353, T-0367, T-0369 changed text, one status value (`track_slips`) and `HOME`'s 60 s,
     no command or error name. **T-0405** (new) corrects section 6 (b)'s "pockets empty"; T-0390 may add to ICD-04 and ICD-05.
   - ICD-06: **marked ready, nothing on its list.** T-0325 may add one `settings` key: before the freeze, or as an amendment.
   - ICD-01: needs **T-0196** (sim) and **T-0247** (mech); T-0393 corrects the X home row. T-0379 added the striker and stop rows.
   - ICD-02: needs **T-0240** (also the X home switch's place and run, about 10 mm longer, and the tube row), **T-0300**, **T-0400**.
   - ICD-04, ICD-05: no open decision, but eleven app merges each added names. The app lane marks them ready when the HTTP surface
     stops growing; open tasks that still touch them: T-0302, T-0306, T-0383, T-0384, T-0390, T-0398, T-0402, T-0403.
   - Freeze plan `docs/interfaces/README.md`: no conflict row open (T-0371); rows 3 and 9 keep a remainder.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of `main`
(`python3 meta/order_point.py`: 1 met, 7 not met, 6 by hand today). F4 is "order, bench, build" (Tyler's G4). Order-point work sits
in F1 tasks; do not re-phase or re-create it. **OP-10 is read from `hardware.MISSING_ON_A_PI` and the service's own install
(T-0387): not met until T-0386, T-0395 and T-0396 merge.** Whichever lands last shows `--hardware pi` start.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 8 and 9)

| | Override | Left to do |
| --- | --- | --- |
| O-1 | Outside walls held by magnets (ADR-0018 + Amendments 1, 2: lid 5 mm, 0.45 kg) | Drawn, the back reeds' clip included (T-0308). Left: the wire channels and plug pockets in the bases (T-0309, after B-006) |
| O-2 | A screen showing the catalog (ADR-0025) | Bench results only |
| O-3 | The top rail must do something (ADR-0027 cuts the rails per column) | Drawn; the guide builds it as drawn (T-0296). Nothing virtual left |
| O-4 | Every component lifelike, real dimensions (ADR-0026) | The lift nut, cart plate, bridge and lift side are drawn as bought and built (T-0319, T-0322, T-0338) |
| O-5 | The wall grows one 1 × 2 column at a time (ADR-0027 + Amendments 1, 3, 4) | The order is settled and played (T-0310), the frame is two prints so every column goes on alike (T-0332), the manual has it (T-0172). The added column's sensor wires join by a plug at the post's foot (T-0362, in ICD-02; its pocket is T-0309's). Left: the prop on the page (T-0334), rail snaps that bend (T-0333) |

OP-7 reads the task IDs in the override table of `human/REVIEW.md` section 0: adding an ID there changes its count.

## Settled designs and built checks

In `sync/REFERENCE.md`, one bullet per area; the last bullet lists what these 34 merges settled. Read only your lane's bullets.

## Ready queue

| Lane | Ready (in progress and in review marked) |
| --- | --- |
| app | **T-0403 (P1)**, T-0386 (**in progress #504**), T-0390, T-0395, T-0402 (all P2); P3: T-0302, T-0306, T-0364, T-0383, T-0384, T-0388, T-0398 |
| bom | T-0214, T-0284, T-0350 |
| cad | T-0392 (**in review #502**), **T-0406 (new, P2)**, T-0197, T-0316, T-0333. Waiting: T-0309 (`needs: bench:B-006`) |
| demo | T-0218, T-0222, T-0303, T-0334 |
| docs | T-0399 (**in progress #507**), T-0301, T-0363 |
| elec | **T-0400 (P2)**, T-0240, T-0300 |
| fw | T-0343, T-0356, **T-0405 (new)**. Waiting: T-0329 (on T-0301) |
| mech | T-0391 (**in review #503**), T-0247, T-0372, T-0393 |
| qa | T-0239, T-0321, T-0331, T-0355, T-0394 |
| sim | T-0196, T-0326, T-0368, T-0381, T-0397. Waiting: T-0404 (on T-0397, T-0402), T-0335 (on T-0325) |
| sys | T-0200, T-0220, T-0250 |
| vision | T-0396 (**in progress #506**), T-0221, T-0238, T-0315, T-0325 |

`lock.py capacity` is the live view. Every lane holds three or more: **create no task until a lane drains; app has twelve.**
Proposals not yet tasks are the (proposed) lines in each lane's `INBOX.md`; read only your own lane's. Kept as proposals (C-1849):
photos in Review (ICD-04 2f, asked for twice), the app shell that reads `/events`, backup and restore of the catalog, one card's cycle
on the Moonraker rig, a slip count for the lift (fw), `E_COVER_OPEN` during `MEASURE_WALL` against Klipper (sim), where the lever
connectors lie (T-0243's), numbers for P-012 to P-026 (cad), the guide's new pictures (demo), a docs task for laying the cable chains
(after T-0406), three-sample touches (C-1848: only if B-002 step 11 reads 0.030 to 0.050 mm), and the last digest's list.

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-006 all `Status: requested`, no result in hand).
  B-006 Part A: `bin_base` and `bin_base_board` from one `cad` build after T-0311, no supports. B-003 has nine files. **No bench
  print changed in these 34 merges.** B-002's text changed (loop wire 13.0 m) and is behind in three rows, all T-0239: step 39 (c)
  says 6.1 kg where T-0358 gives 5.8 and two more readings; step 45 and the X home switch (T-0373); the nut's caliper check.
- **Not to be printed yet:** P-028, the root block: drawn in full (T-0365), printed once B-002 has calipered the nut (T-0239).
  P-030, the cart bridge, only after B-002 step 45 reads the bought plate. `bin_tower_base` now carries the X home stem: no bench
  page prints it, and the stem's stiffness and trip are `[assumed]` until the build.
- Tyler orders once, at the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what
  changed in the parts lists (this run: nothing) and the unmet OP lines. A cad change to a bench print: read the page's `Status:` first.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **`release/guide/ASSEMBLY.md` has 22 chapters, 0 to 21, renumbered three times on 2026-12-24.** A task or finding written before
  T-0385 merged that names a chapter or step is stale unless it carries the amendment; the tables are in
  `lanes/docs/findings/T-0375.md`, `T-0378.md`, `T-0385.md`. **Never run two tasks that add chapters at once: T-0399 (in progress),
  T-0301 and T-0363 all touch it**; the next docs worker takes one only after #507 merges, or takes care at the merge. The release
  check's `[assumed]` tags are at 16 of 16 and one tag now covers several chapters (T-0394).
- **Faults in parts the one order buys, found by writing the guide:** no belt tensioner, a clamp on three teeth, no idler spacer
  (T-0391, #503); the pick head's third screw and a beam screw under the air tube (T-0392, #502); cable chains with no drawing and
  no ends (T-0406); bare lugs, fan leads, power marks, tray joins, 280 to 330 mm spare of BL and BR by the cart's way (T-0400).
- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0196, T-0247, T-0393. ICD-02: T-0240, T-0300,
  T-0400. ICD-03: T-0405. ICD-04, ICD-05, `openapi.yaml`: T-0302, T-0306, T-0383, T-0384, T-0390, T-0398, T-0402, T-0403.
  `pickplace.py`, `jobs.py`, `serve.py`, `STATE_MACHINE.md`: T-0306, T-0364, T-0384, T-0390, T-0398, T-0402, T-0403
  (`test_every_transition…` catches a badly merged table). `hardware.py` (`MISSING_ON_A_PI`): T-0386, T-0395, T-0396.
  `section_check.py`: T-0247, T-0372, T-0391, T-0393 (blocks side by side). `cad/manifest.lock.json`, `demo/cad_positions.json`,
  `lanes/qa/supports.md`: T-0392, T-0406, T-0333 (regenerate after merging `main`). `release/firmware/`: T-0356, T-0343. Bench pages
  and `thresholds.md`: T-0239, T-0321, T-0331. `build_bom.py` and `bom.csv`: T-0214, T-0284, T-0350 (run it after merging).
  `simulation/e2e/`: T-0397, T-0404, and T-0402 takes its expected-failure mark off. `demo.yml`: T-0303. `cad.yml`: T-0316.
- **Cross-lane couplings CI enforces:** a cad change to a seat that alters a wire length turns `elec cables` red; a plug left apart
  or half in must read open (`cable_runs.py`, T-0362); a rename in cad fails `section_check.py` or `collide` by name; `base_layout.py`
  runs in `cad` and still prints KNOWN rows that pass (T-0197 takes the screen cable's out); a changed calibration constant must
  change ICD-03 section 6 (b) in the same pull request; `sim-klipper` sends one list of lines to the twin, the macros and Klipper;
  `board` holds the `order point` workflow's list to the script's; a pull request that changes a printed piece corrects the guide's
  parts table and ADR-0012 section 7 (T-0370, T-0371). An edit to `ACCEPTED` needs `python3 demo/cad_sync.py`.
- **The lift:** with a washer under each root-block M3 the plate's 63 N is the first limit again; 60 N is the seats without washers
  (T-0358). Two rows of `section_check.py` sit within 0.1 N of their limit: a change of the lift's weight or speed can turn `cad` red
  there, and the remedy is not a looser row. The shaft rests 11.7 N against 10 N by two makers (C-1755). The coupler's ring height
  is `[assumed]` 2 mm; over 2.2 the gap is lost. `LIFT_RUN_A` is typed, not read (T-0372). ADR-0003 line 215 and S-020 say 182 mm.
- **The X home switch:** `collide.py` reports 0.20 mm at the nib (stem unbent; 0.68 bent). ICD-02's row follows the old place (T-0240).
- **The motors let go after 600 s by design (ADR-0027 Amendment 5).** The service does not read `track_slips` yet (T-0390).
- **Known faults in the service:** an extra card left on the retrieved tray when a job ends first (T-0402; `sim e2e` goes red when
  it is mended until the mark is removed); a touch one card high files a card twice (T-0403, P1); one card taken from a reject
  pile of three or more can go unnoticed (TH-Y3 `[assumed]`, B-002). **TH-H2's middle band assumes three-sample touches the service
  does not send (C-1848).** New `Status`, `Job` or `AttentionItem` fields keep clocks and ages out, or every look sends an event
  (T-0376). The `service` workflow takes about 6 of its 10 min: watch it.
- **Trays put back off their seat (TH-Y3, ±0.5 mm `[assumed]`)** set figures in the service; B-002 decides (C-1603, C-1658 stand).
- **The service on a Pi:** nothing has run there; the unit is installed switched off. With only the USB cable out the pump keeps
  running and the card stays on the cup. The firmware install does not restart the service after it replaces the index (T-0356).
- **The guides:** the Pi shows pinned `guide-20261213` (T-0329); setup chapters 5 to 8 wait on the adapters and the app's page;
  `firmware.bin` has no durable address (T-0356). No cold read yet (T-0355). The manual may offer "check this pocket" (not for a tray).
- **The demo page** is under 3.0 MB. **A new piece of the add-on or the cap must be named in `demo/grow.json`** (`demo/build.py --check`).
- **Checks that must be green** are listed in `meta/PROTOCOL.md`; merge on CI, never on local suites. **CI limits:** `cad / build`
  35 min, `collide` 15, `demo.yml`'s `build` 20, `service` 10. A cancelled run: `rerun-failed-jobs`. A `demo` run on `main` is
  cancelled by the next push to `main`: read the newest finished one.
- **Statements that exist more than once:** the wall count (firmware, service, twin); depth and the command count in the
  architecture (T-0200); ADR-0008's eleven commands, `MoonrakerMotion` "not written" and one tray wire (T-0220, amended); the mast
  cap as P-012 in ADR-0016 Amendment 2 (T-0372, amended); the lid's load, 0.45 kg (C-970), still 2 kg in the architecture (T-0200) and ICD-01 (T-0247); `oracle_id` is `name:<name>` (ICD-05 3.1).
- **`bookkeep.py since` and `human-input` still return a synthesizer's own claim commit on its branch** (T-0250; again this run):
  `git fetch --shallow-since=<date> origin main`, then `git log origin/main --format='%h %s' | grep 'Synthesizer run'` (this run:
  2e422265, #455), and check that every commit since is a merged pull request.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder rung 2).
  **Numbers:** next ADR-0030, B-007, task **T-0407**, call C-1850 (`bookkeep.py` numbers them), **S-083**, **F-028**, **P-034**,
  RK-34. Take IDs last, and check open pull requests.

## Lane reports

All twelve at Proposed, none ticked, none complete. **Elec's decision 3 now counts about 76 soldered joints, was 64 (T-0362); its rule
stands, nothing withdrawn; Tyler is told in `human/REVIEW.md` section 0.** Status notes refreshed in every lane but bom and demo.
