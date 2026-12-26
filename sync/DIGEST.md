# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-26 about 18:30 UTC, run R-20261226-1734-synthesizer (#624).
**12 review notes folded in, all merges:** app T-0306, T-0467; bom T-0469; cad T-0316, T-0453, T-0465; fw T-0466; qa T-0321; sim
T-0326; vision T-0315, T-0325, T-0468. This run created T-0472 and T-0473 (cad), T-0474 (vision) and T-0475 (demo) (C-2149, C-2152). **Human input: none
since the last run** (`bookkeep.py human-input --diff`, base 841d3d8). **Figures live in the files named here; read the file, do
not copy from this page.** Earlier digests are in git.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record calls and keep going; G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-2150).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* `sim e2e` has no expected failure;
   `collide.py`'s `ACCEPTED` is empty and the sweep fails when a drawn part is left out. Left: "at one commit" is shown by the
   `order point` workflow at the commit that freezes the documents. **The `order point` job at 606bfbf1 (run 51983566354,
   C-2151): 7 met, 5 not met (OP-1, 3, 5, 7, 9), 2 by hand (OP-11, 14); every check of the hardware gate green there.**
2. *All six ICDs at Frozen.* All Draft. **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.**
   - ICD-06: **marked ready**; T-0325 added two `settings` keys and it stayed ready. T-0474 (new) may add one row before the freeze.
   - ICD-02: **marked ready (T-0300, C-2083).** T-0309's channels are undrawn (values, not names or pins).
   - ICD-03: marked ready. **Do not freeze before T-0405** (fw: the `_CC.grip` row, section 6 (b)); nothing else holds it.
   - ICD-01: needs **T-0393** (mech) only. The homing fault at position 7 is drawn out (T-0465).
   - ICD-04: **four paths have no route: T-0454** (app); T-0463 changes words in 2c. ICD-05: not yet marked by app (T-0306 added
     two tables). Tasks that touch them: T-0383, T-0384, T-0398, T-0425, T-0431, T-0451, T-0454, T-0463.
   **Four tasks stand before G2: T-0393, T-0405, T-0454, T-0463,** then app's mark on ICD-05.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of `main` (the
script alone reads 1 met, 5 not met, 8 by hand; the job reads the rest). **Not met, each with its task:** OP-1, G2; OP-3, `lens_film`
and `release_finger` (**T-0472**; by hand also T-0413, T-0456, T-0309); OP-5, 29 positions stated twice (**T-0475**, new); OP-7, one
note in `lanes/sys/RECORD.md` (T-0458); OP-9, no print plan (**T-0473**). OP-2, 4, 6, 8, 10, 12, 13 are met at 606bfbf1; OP-11 and
OP-14 are by hand. F4 is Tyler's. Order-point work sits in F1 tasks; do not re-create it.

## Tyler's input (verbatim in `human/REVIEW.md` section 0, items 7 to 9)

| | What he asked | Left to do |
| --- | --- | --- |
| O-1 to O-5 (2026-12-05) | Magnet walls, a screen, a top rail that works, lifelike parts, a wall that grows by 1 × 2 columns (ADR-0018, 0025, 0026, 0027) | All drawn, built in the guide and on the page. Left: the wire channels and plug pockets in the bases (T-0309, after B-006), the prop on the page (T-0334), rail snaps that bend (T-0333) |
| 2026-12-24 | A playground: use the machine in the browser with the real app (ADR-0030) | Built. Left: a pasted decklist (T-0438, which also holds the confirm in the playground's browser test), a session kept over a reload (T-0439), a power cut and an added column (T-0440) |

OP-7 reads the task IDs in that section's override table. **Settled designs and built checks:** `sync/REFERENCE.md`; read only your lane's.

## Ready queue

| Lane | Ready (in review or in progress marked) |
| --- | --- |
| app | P3: T-0364, T-0383, T-0384, T-0388, T-0398, T-0425, T-0431, T-0447, T-0451, **T-0454, T-0463 (both before G2)** |
| bom | T-0350 (the lane's last open task) |
| cad | **T-0472 (P2, new: what holds the lens's polarising film)**, T-0333, T-0456, **T-0473 (new: the print set and print plan, OP-9)**. Waiting: T-0413 (`bench:B-002`), T-0309 (`bench:B-006`) |
| demo | T-0334, T-0438, T-0439, T-0440, T-0444, **T-0475 (new: every position stated once, OP-5; C-2152)** |
| docs | T-0363, T-0419, T-0442, T-0449, T-0462. Waiting: T-0414 (`bench:B-002`) |
| elec | T-0459 (the lane's last open task) |
| fw | T-0329 (**in review #623**), T-0343, T-0356, **T-0405 (before G2)** |
| mech | T-0372, **T-0393 (before G2)** |
| qa | T-0471 (P2, **in review #617**), T-0331 (**in progress #625**), T-0355, T-0394 |
| sim | T-0335 (ready now: T-0325 merged), T-0368, T-0381, T-0397, T-0420. Waiting: T-0404 (on T-0397) |
| sys | T-0458, T-0470 (two criteria added by notes: the architecture's "unpriced" paragraph, C-2118 in the protocol) |
| vision | T-0455 (also runs `station_geometry.py`), **T-0474 (new: the camera's pale cable over the photo bay)** |

`lock.py capacity` is the live view. **Create no task until a lane drains** (bom and elec hold their last one; nothing invented).
Proposals are the (proposed) lines in each lane's `INBOX.md`; read only your own. Kept as proposals (C-2149, C-2106): a bench
page for the first build (qa); a hold for the Pi's cord (cad); a check of the lift wheels' axle ends (mech); calibrating the
station's bin alone, prompts as numbered lines (app); the `pictures` job's timeout (demo); firmware over USB (fw); S-057 at Mouser (bom).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-006 all `Status: requested`, no result in hand).
  B-005's pieces printed before T-0465 still count (its page says so). B-002: F-020 in place of F-002 (step 36 (j)); its six scripts
  have run only against stand-ins. cad owes the lift rig two places (P-008 for P-029, P-010 for P-035) and fw `rig.cfg`.
- **Not to be printed yet:** P-028 (after B-002 calipers the nut); P-030 (after B-002 step 45). **`bin_shell_io` and `bin_shell`
  changed with T-0465, `bin_lid_first`, `bin_tower_lid`, `bin_tower_stop` with T-0460:** print only from files made after 2026-12-26.
- **Tyler's 30 minutes (Q-008):** the twin files 100 cards onto both levels in 30.4 min on `[assumed]` speeds (C-2055). His number stays the mark.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677); he can then also
  require `validate task board` and `release checks`, never a path-filtered check (C-2071). Tyler orders once, at the order point.
  **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what changed in the parts lists (this run: two
  filament lines added, F-002 dropped, +$141.55) and the unmet OP lines. Prices older than 30 days start on 2027-01-03.

## Cross-lane watch list

- **`release/guide/ASSEMBLY.md` has 27 chapters, 0 to 26. Renumbered by T-0461: chapters 9 (the board's firmware) and 10 (the Pi's
  first start, the USB check) are new, so the old 9 to 24 are 11 to 26; a step keeps its own number (23.3 is 25.3).** Tables in
  `lanes/docs/findings/T-0461.md`, and `T-0424.md`, `T-0428.md` for the renumberings before. A task or finding written before
  2026-12-26 that names a step may be stale; twelve open tasks carry a note. **Never run two tasks that edit the guide's steps at
  once: T-0419, T-0442, T-0363, T-0414.** `USER_MANUAL.md` is edited by T-0449, T-0363 and T-0462: one at a time. `OPEN` marks stand
  at the pump (T-0413), the tubes and `W06` to `W08` (T-0414), the spare coil of motor cable (T-0456), how the large chain's
  crossbars open (bom), both home switches (T-0419, T-0442), the opening of column 2 in `SETUP.md` (T-0462). The release check's
  `[assumed]` tags are at 16 of 16; steps 10.9 and 25.3 rest on an assumption without its tag (T-0394).
- **The machine closed (ICD-02 section 7, T-0300):** the Pi's card, pins and power plug are in reach from the tower with its lid
  off; the control board, its card slot and both ends of the USB cable are not, without a tool: firmware, the Pi's first start and
  the USB check happen on the open bases (guide chapters 9 and 10). **The `link_lost` texts in ICD-04 2c, the app and the
  wireframe still ask for the USB cable first (T-0463).** `SETUP.md` chapter 4 is at STYLE.md's limit of 12 steps (T-0355).
- **`HOME` and the lift's ceiling (ADR-0020 Amendment 1):** drawn (T-0465), modelled (T-0466), told to the person (T-0467), in the
  picture (T-0468). `lanes/mech/home_raise.py` runs in `cad.yml`. One place stays by decision (C-2102): the cart stopped half out of
  the tower on the bottom level; `HOME` fails with Klipper's `No trigger on stepper_z…` and a person slides the cart in (arm low, rod
  up to the stop, a quarter turn back), **never with the tower's lid off while the mast moves**. Whether a hand can do it: first build.
- **New rules from these merges:** a camera calibration ends when the station's stored offset moved over 1.0 mm (T-0325; at 0.07 mm
  of touch noise an unmoved wall can pass it, B-002 decides). The page has 0.11 MB left of ADR-0026's 3 MB: a new mesh coarsens
  something (`COARSE_TOL`). **C-2118:** the pull request that moves `home_overtravel.py`, `cover_sensor.py` or `section_check.py`
  edits B-002's page and `thresholds.md` itself (`release checks` check 7). **`FIRST_BUILD` (T-0326):** renaming the guide's chapter
  "Rail onto the wall, lids and back covers" or its lowering and pushing steps turns `collide` red; T-0333's snap may need a row.
- **Thin margins at the tower (T-0247, T-0460):** 0.03 mm of lever overtravel and 0.07 mm under a held card with the tower low,
  0.12 mm over the reach drive with it high, on `[assumed]` terms B-003 decides. TH-P16 passes 1.5 mm where 1.07 fits (T-0471, #617).
- **Scheduled runs:** `capacity` prints `RED SCHEDULE` and the synthesizer acts (protocol step 9). `vision-index.yml`'s first real
  run is due 2027-01-05: the first synthesizer after it follows step 9's one-time sentence. The lock sweep runs about every 6.5 h.
- **Faults in parts the one order buys, still open:** the pump's seat (T-0413); nothing holds the Pi's cord against a pull (cad,
  proposed); no drawn place for the spare motor cable (T-0456); the idler bearing bought is F623-2RS where cad and mech name
  F623ZZ; S-084's price was read on a sister part's page; S-068 has no strand count; the pump's feet are 1 mm short of its drawn
  place (T-0413); nothing drawn holds the lens's film (T-0472); the spool count is `[assumed]` until the print plan (T-0473).
- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0393. ICD-03: T-0405. ICD-06: T-0474. ICD-04,
  ICD-05, `openapi.yaml`: see G2 above. `pickplace.py`, `jobs.py`, `serve.py`, `STATE_MACHINE.md`: T-0364, T-0384, T-0398,
  T-0425, T-0431, T-0447, T-0451, T-0454 (`test_every_transition…` catches a badly merged table). `section_check.py`: T-0372, T-0393. `cad/manifest.lock.json`, `demo/cad_positions.json`, `lanes/qa/supports.md`: T-0333,
  T-0456, T-0472, T-0473 (`cad.yml`) (CI's `cad-positions` is the proof of a good merge). `demo/components.json`: T-0444, T-0475.
  `release/firmware/`, `install.sh`: T-0356, T-0343. Bench pages and `thresholds.md`: T-0331 (#625), T-0471 (#617). `build_bom.py` and
  `bom.csv`: T-0350. `meta/lock.py`: T-0470. `simulation/e2e/`: T-0397, T-0404, T-0420. `demo/play/`,
  `software/app/web`: T-0438 to T-0440.
- **Cross-lane couplings CI enforces:** `elec cables` reads the chains' ends, lengths and radii from cad, fails when a drawn part
  stands in the cables' way, and holds ICD-02 section 7's verdicts to cad's seats (`base_access.py`); a rename in cad fails
  `section_check.py` or `collide` by name; a changed calibration constant must change ICD-03 section 6 (b) in the same pull
  request; `board` holds the `order point` workflow's list to the script's **and fails when a workflow that pull requests start is
  missing from "Checks that must be green"**; a pull request that changes a printed piece corrects the guide's parts table and
  ADR-0012 section 7; a new stop or warning in `install.sh` needs its row in `SETUP.md` (`guide pages`). **A guide fault now turns
  `demo` red as well as `guide pages`, on every pull request that touches `release/guide/`, and stops the site's deploy (T-0303).**
  An edit to `ACCEPTED`, or to `beam_root.z_home_switch()`, needs `python3 demo/cad_sync.py`; a new cad instance or blueprint
  component that is neither moved, standing nor in `NOT_SWEPT` fails `collide`; a reason in `demo/components.json` decides OP-8 by
  its first word, and renaming `components`, `paths` or `excluded` there changes OP-8 (T-0452). An edit to `cable_runs.py` starts
  `cad` (about 20 min); `bom` starts on `human/bench/**`. The playground's browser test runs a whole session against Pyodide's
  CDN; its two tests on Scryfall's pictures skip when Scryfall does not answer (C-1977): read `demo`'s test line for "skipped".
- **Standing tight spots (calls in `human/calls/CALLS.md`):** two rows of `section_check.py` within 0.1 N of their limit; the shaft
  rests 11.7 N against 10 N (C-1755); `LIFT_RUN_A` is typed (T-0372); the reach's home lever has 0.02 and 0.03 mm of margin
  (C-1942 to C-1945); the mast chain at 5 % play where its maker asks 10 (C-1990); 0.6 mm of air under the deck over the track
  chain, its row lowered to 0.5 (C-1992); tightest gap 0.2 mm. The page's cables pass through drawn pieces (T-0444).
- **Known limits in the service:** the motors let go after 600 s and nothing knows until the next `HOME` (T-0420); at 0.050 mm of
  touch noise a few interrupted moves end silently wrong (C-1848); a misreading of a new kind can lose a corrected card (T-0446);
  a power cut between the last offset and the catalog's write leaves a wall counted as calibrated (T-0426). Nothing has run on a
  Pi; the service does not start until motors and switches are checked (T-0448); `CHECK_MOTOR` is the one move with a cover open.
  The twin of `serve.py`, the playground and `sim e2e` start calibrated: a new-machine scenario clears `twin.offsets` first.
- **Checks that must be green** are listed in `meta/PROTOCOL.md`; merge on CI, never on local suites; GitHub requires none on
  `main`. **CI limits:** `cad / build` 35 min, `collide` 20, `demo.yml`'s `build` 35, `service` 10 (its `soak` job about 6), `vision-index`'s `score` 120 (takes 15 to 22). A cancelled run, `vision real`'s
  "Nothing was scored" (a cache miss) or `demo`'s `pictures` job timing out: `rerun-failed-jobs`. Newest finished `demo` run on `main`: 51983278152 at 606bfbf1, deployed; `pictures` timed out there and at b77c3330 (re-run once; a third red becomes a demo task).
- **Statements that exist more than once:** the wall count (firmware, service, twin); the tube's length (ADR-0027 section 4's 2,022
  mm, ICD-02's 2.0 m; T-0372); the architecture's parts total and 89 rows against the register's 92, and its "unpriced" paragraph (T-0470); `ZM` on the board
  against the label `W04 ZAM` (C-2065, T-0419); the lift screw's 182 mm in ADR-0003 and S-020 (T-0350).
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages site or some vendors; **CI can** (ladder rung 2). **Numbers:**
  next ADR-0031, B-007, task **T-0476**, call **C-2153**, **S-088**, **F-029**, RK-34; P-036 is named in ADR-0012: read its section 7
  before taking a P number. Take IDs last; check open PRs.

## Lane reports

All twelve at Proposed, none ticked; no headline changed. Eight status notes refreshed. No lane is at "report ready for final review".
