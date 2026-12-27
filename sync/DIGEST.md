# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-27 about 19:00 UTC, run R-20261227-1757-synthesizer (#665). **12 review notes folded in, all merges:** app T-0364, T-0383, T-0384,
T-0388, T-0479; cad T-0478; mech T-0372, T-0393; qa T-0394; sim T-0368, T-0381, T-0397. The reviewer created T-0483 (app), T-0484 (mech) and T-0485 (qa); this run created T-0486 (mech) (C-2255).
**Human input: none since the last run** (`bookkeep.py human-input --diff`, base d290d6d0). **Figures live in the files named here; read the file, do not copy from this page.** Earlier
digests are in git.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record calls and keep going; G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-2253).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* `sim e2e` has no expected failure; `collide.py`'s `ACCEPTED` is empty and the sweep fails when a drawn part
   is left out. Left: "at one commit" is shown by the `order point` workflow at the commit that freezes the documents. Its last run is this morning's (52063082292 at 2ee5a1cd, C-2206): 7 met, 5 not met (OP-1, 5, 7, 9, 10), 2 by hand. **Not run again this evening (C-2254): no holder of an unmet line merged. The next run after T-0458, T-0473 or T-0475 merges starts it.**
2. *All six ICDs at Frozen.* All Draft. **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.**
   - ICD-06, ICD-02: **marked ready**, unchanged by these merges. T-0474 may add one row to ICD-06 before the freeze.
   - ICD-01: **marked ready since T-0393 (2026-12-27); its open list is empty.** T-0482 may change section 4: better in before the freeze, but G2 does not wait on it.
   - ICD-03: marked ready; it gained one row in section 3 (c) while marked (T-0381: a stop that came while Klipper was starting) and stays marked. **Do not freeze before T-0405 (fw, in review #663) and
     T-0483 (app, after T-0405; C-2252): both change section 6 (b).**
   - ICD-04: **four paths have no route: T-0454** (app); T-0463 changes words in 2c. It changed in sections 1, 2, 2.1, 2b, 2d with these merges (50 rows without `limit`; `Job.kind` gains `tidy`).
     ICD-05: not yet marked by app; it gained `ident_log.reason`, two `read_reason` columns and `service_job.kind` `tidy`. Tasks that still touch them: T-0398 (#661), T-0425, T-0431, T-0451, T-0454, T-0463.
   - **Before G2: T-0405 (in review), T-0454, T-0463, T-0483, then app's mark on ICD-05.** The three app tasks are priority 2 now, so the lane takes them first.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of `main` (the script alone reads 1 met, 5 not met, 8 by hand; the job reads the rest).
**Not met, each with its holder:** OP-1, G2; OP-5, 29 positions stated twice (T-0475); OP-7, one note in `lanes/sys/RECORD.md` (T-0458); OP-9, no print plan (**T-0473, ready since T-0478 merged**); OP-10, the pinned guide release `guide-20261226` is behind `release/guide/` (no task: published and pinned again as the last change before the order point). OP-3:
nothing is a placeholder in the manifest; by hand it still waits on T-0456 and T-0309. T-0413 (the pump's seat) follows the order (C-2205) and belongs to OP-14's list. OP-11 and OP-14 are by
hand. F4 is Tyler's. Order-point work sits in F1 tasks; do not re-create it.

## Tyler's input (verbatim in `human/REVIEW.md` section 0, items 7 to 9)

| | What he asked | Left to do |
| --- | --- | --- |
| O-1 to O-5 (2026-12-05) | Magnet walls, a screen, a top rail that works, lifelike parts, a wall that grows by 1 × 2 columns (ADR-0018, 0025, 0026, 0027) | All drawn, built in the guides and on the page. **"Add a column" and "Empty a column" start from the app since T-0479 (More › Columns): R10 can be used from the app on the simulated machine.** Left: the wire channels and plug pockets in the bases (T-0309, after B-006 Part A) |
| 2026-12-24 | A playground: use the machine in the browser with the real app (ADR-0030) | Built. Left: a pasted decklist (T-0438), a session kept over a reload (T-0439), a power cut and an added column (T-0440, ready now; it can pull the USB cable with `pause=twin.wait`) |

OP-7 reads the task IDs in that section's override table. **Settled designs and built checks:** `sync/REFERENCE.md`; read only your lane's.

## Ready queue

| Lane | Ready (in review or in progress marked) |
| --- | --- |
| app | **P2, before G2: T-0454, T-0463; T-0483 after T-0405.** P3: T-0398 (**in review #661**), T-0425, T-0431, T-0447, T-0451 |
| bom | none: **the lane has no open task and no proposal** (a price re-read is made a task when the order point is near) |
| cad | T-0456, **T-0473 (the print plan, OP-9; ready now)**. Waiting: T-0309 (`bench:B-006`, Part A only), T-0413 (`bench:B-002`) |
| demo | T-0438, T-0439, T-0440, T-0444, T-0475 |
| docs | T-0419, T-0442, T-0449 (criteria added: a jam's check, "Show more", the reasons in Review, the tidy-up, where a loose card lies), T-0462, T-0477. Waiting: T-0414 (`bench:B-002`) |
| elec | T-0459 (the lane's last open task) |
| fw | **T-0405 (before G2, in review #663)**, T-0480 |
| mech | T-0482, T-0484 (the lever connectors' real height in the base layout), **T-0486 (new: the track motor's radial load at a jam)** |
| qa | T-0481 (B-007; criteria added: TH-Y3 as a spread, two rows for B-002, the tidy-up), T-0485 (a shallower checkout for `release checks`) |
| sim | T-0404 (**in progress #664**), T-0420 |
| sys | T-0458, T-0470 (a criterion added: ADR-0027 section 4's first figures for the track chain's loop) |
| vision | T-0455 (also runs `station_geometry.py`), T-0474 |

`lock.py capacity` is the live view. **Create no task until a lane drains** (elec holds its last one; nothing invented). Proposals are the (proposed) lines in each lane's `INBOX.md`; read only your
own. Kept as proposals (C-2255, C-2203): two cards stuck in a storage pocket's mouth, a next page in Review, a job refused `busy` during a tidy-up, the pump's line after `Failed automated reset`,
another way to find an empty tray's floor (only if B-002 step 23 reads over 0.55 mm) (app); reader and focus on a bowed card (vision, after T-0482); the tags left out under the old count, guide
step 11.10 "pinch the driver" (docs, with T-0419 or T-0442); the PLA sheet's picture, a hold for the Pi's cord (cad); a snap coupon (qa); the guide pinned once more (fw); the lift wheels' axle
ends (mech); `take_loose` asking for the lid over an open tray, the `pictures` timeout (demo).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-006 all `Status: requested`, no result in hand). **B-006 Part A is the one result design work before the order
  waits on (T-0309).** A base printed before 2026-12-27 serves Part A but not the machine (T-0333). B-006 Parts B and C are new (T-0331); B-002 step 38 comes straight after step 10 (T-0471); B-001 has
  two more small prints for the lens's film (T-0472). B-002's six scripts have run only against stand-ins. cad owes the lift rig two places (P-008 for P-029, P-010 for P-035) and fw `rig.cfg`.
- **Not to be printed yet:** P-028 (after B-002 calipers the nut); P-030 (after B-002 step 45); no joint frame before B-006 step 3.12. `bin_shell_cam` changed with T-0478 (2026-12-27). **B-002 step 23 is not to be judged by its present mark before T-0481 merges (TH-Y3 becomes the spread between any two closings, T-0368).** B-001 gained a part row and a trial piece for the soldered strips (T-0478). Print bins, lids and bases
  only from files made after 2026-12-27.
- **Tyler's 30 minutes (Q-008):** the twin files 100 cards onto both levels in 30.4 min on `[assumed]` speeds (C-2055). His number stays the mark.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677); he can then also require `validate task board` and `release checks`, never a
  path-filtered check (C-2071). Tyler orders once, at the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what changed in the parts lists (this run:
  no line added, dropped or swapped; S-030 is bench only now and three rows are reworded; every total unchanged at $1,679.89 for 105 lines) and the unmet OP lines. Prices older than 30 days start on 2027-01-03.

## Cross-lane watch list

- **`release/guide/ASSEMBLY.md` has 27 chapters, 0 to 26. Renumbered again on 2026-12-27 (T-0476): the photo station is chapter 20 and the upper level 21 (old 20.n is 21.n); chapter 18 opens with
  seven new steps (old 18.1 to 18.5 are 18.8 to 18.12). `USER_MANUAL.md` has 18 chapters (T-0363): 16 to 18 are new; old 14.3 and 14.4 are 14.2 and 14.3, old 13.7 to 13.9 are 13.8 to 13.10.** Tables
  in `lanes/docs/findings/T-0476.md`, `T-0461.md`, `T-0424.md`, `T-0428.md`. A task or finding written before 2026-12-27 that names a step may be stale; open tasks carry notes. **Never run two tasks
  that edit one guide's steps at once: assembly T-0419, T-0442, T-0477, T-0414; manual T-0449, T-0462.** `OPEN` marks stand at the pump (T-0413), the tubes and `W06` to `W08` (T-0414), the spare coil
  of motor cable (T-0456), the large chain's crossbars, both home switches (T-0419, T-0442),  the plug's pocket (T-0309),
   the opening of column 2 in `SETUP.md` (T-0462), a hand on the coupler (`SETUP.md` 4.8). The manual lacks "Show more", the piles' cards, the reasons in Review and the tidy-up (T-0449).
- **The machine closed (ICD-02 section 7, T-0300):** the Pi's card, pins and power plug are in reach from the tower with its lid off; the control board, its card slot and both ends of the USB cable
  are not, without a tool: firmware, the Pi's first start and the USB check happen on the open bases (guide chapters 9 and 10). **The `link_lost` texts in ICD-04 2c, the app and the wireframe still
  ask for the USB cable first (T-0463).** `check-motors.py` and `SETUP.md` chapter 4 disagree on what to do after the 24 V plug was out (T-0480).
- **`HOME` and the lift's ceiling (ADR-0020 Amendment 1):** drawn (T-0465), modelled (T-0466), told to the person (T-0467), in the picture (T-0468). `lanes/mech/home_raise.py` runs in `cad.yml`. One
  place stays by decision (C-2102): the cart stopped half out of the tower on the bottom level; `HOME` fails with Klipper's `No trigger on stepper_z…` and a person slides the cart in (arm low, rod up
  to the stop, a quarter turn back), **never with the tower's lid off while the mast moves**. Whether a hand can do it: first build.
- **New rules from these merges:** a camera calibration ends when the station's stored offset moved over 1.0 mm (T-0325; at 0.07 mm of touch noise an unmoved wall can pass it, B-002 decides). The page
  has about 0.08 MB left of ADR-0026's 3 MB: a new mesh coarsens something (`COARSE_TOL`). **ICD-06 section 1's row "Card position" is read by `test_icd.py`: rewording it turns `sim twin` red.
  Whatever touches `.index.*` or `.guide.*` takes `card_data.locked()` first (ICD-06 section 5). A new `FIRMWARE_SHA256` needs a new `FIRMWARE_TAG`, dispatched on the branch before the merge. A guide
  edit puts `GUIDE_TAG` behind (OP-10; pinned again last).** **C-2118:** the pull request that moves `home_overtravel.py`, `cover_sensor.py` or `section_check.py` edits B-002's page and
  `thresholds.md` itself (`release checks` check 7). **`FIRST_BUILD` (T-0326):** renaming the guide's chapter "Rail onto the wall, lids and back covers" or its lowering and pushing steps turns
  `collide` red.
- **Thin margins at the tower (T-0247, T-0460):** 0.03 mm of lever overtravel and 0.07 mm under a held card with the tower low, 0.12 mm over the reach drive with it high, on `[assumed]` terms B-003
  decides. TH-P16 has two marks, 1.2 mm and 1.5 mm (the second only where every level's offset is under 0.9 mm). **By an estimate the drawn head hangs a flat card 2 to 3 mm: T-0482.**
- **Scheduled runs:** `capacity` prints `RED SCHEDULE` and the synthesizer acts (protocol step 9). `vision-index.yml`'s first real run is due 2027-01-05: the first synthesizer after it follows step
  9's one-time sentence. The lock sweep runs about every 6.5 h.
- **Faults in parts the one order buys, still open:** the pump's seat (T-0413); nothing holds the Pi's cord against a pull (cad, proposed); no drawn place for the spare motor cable (T-0456); the idler
  bearing bought is F623-2RS where cad and mech name F623ZZ; S-084's price was read on a sister part's page; S-068 has no strand count; the pump's feet are 1 mm short of its drawn place (T-0413); the
  peel posts may hang a flat card past TH-P16 (T-0482); **the track motor's shaft sees 24 N at a jam where its sheet allows 21 (T-0486); the track chain has 1.1 mm of straight run left at the hard stop of four columns, so a chain one link short does not reach (T-0393);** the camera bin is drawn on `[assumed]` values B-001 decides (a strip under the iron, a joint's height, the thread; T-0478);  S-086 is not sold as matte (T-0474); thread locker on PLA and
  the dry film's drag are `[assumed]`; both snap strain limits rest on a garbled table; the spool count is `[assumed]` until the print plan (T-0473).
- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0482. ICD-03 section 6 (b): T-0405 (#663), T-0483. ICD-06: T-0474. ICD-04, ICD-05, `openapi.yaml`: see G2 above.
  `pickplace.py`, `jobs.py`, `serve.py`, `STATE_MACHINE.md` (three new transitions since T-0364): T-0398 (#661), T-0425, T-0431, T-0447, T-0451, T-0454 (`test_every_transition…` catches a badly
  merged table). `section_check.py`: T-0482, T-0486. `base_layout.py`: T-0484. `cad/manifest.lock.json`, `demo/cad_positions.json`, `lanes/qa/supports.md`: T-0456, T-0473 (CI's `cad-positions`
  is the proof of a good merge). `demo/components.json`: T-0444, T-0475. `release/firmware/`, `install.sh`: T-0480. Bench pages and `thresholds.md`: T-0481, T-0482. `meta/lock.py`: T-0470.
  `simulation/e2e/` and `COVERAGE.md` (generated): T-0404 (#664), T-0420. `simulation/twin/calibrate.py`: T-0483. `demo/play/`, `software/app/web`: T-0438 to T-0440, T-0463.
- **New rules from the merges of 2026-12-27:** `GET /cards` and `GET /review` give 50 rows without `limit`: a caller that wants all follows `next`. **The service starts a `tidy` job by itself
  after 60 s `[assumed]` of idling when a card sits on a scratch pocket: a twin, playground or bench scenario that idles that long sees a job** (it does not wait for `suspect_pocket` or
  `column_missing`, C-2238). A reason added or reworded in `recog.py` fails `service` until `catalog_read.WORDS` has its sentence. `twin.offsets` and `twin.level_dz` are read-only and read None in
  `startup` and `error`. **A new assumed figure under `release/` is tagged where it is used and says what settles it (`[assumed: what; settled by B-006]`, a task, or "the first build"); a bare tag
  fails `release checks`, and `STYLE.md` still shows the bare form.** When T-0481 writes B-007, "the first build" tags can name it (C-2246). `sim-pi-parity.yml`'s limit is 20 min.
- **Cross-lane couplings CI enforces:** `elec cables` reads the chains' ends, lengths and radii from cad, fails when a drawn part stands in the cables' way, and holds ICD-02 section 7's verdicts to
  cad's seats (`base_access.py`); a rename in cad fails `section_check.py` or `collide` by name; a changed calibration constant must change ICD-03 section 6 (b) in the same pull request; `board` holds
  the `order point` workflow's list to the script's **and fails when a workflow that pull requests start is missing from "Checks that must be green"**; a pull request that changes a printed piece
  corrects the guide's parts table and ADR-0012 section 7; a new stop or warning in `install.sh` needs its row in `SETUP.md` (`guide pages`). **A guide fault now turns `demo` red as well as `guide
  pages`, on every pull request that touches `release/guide/`, and stops the site's deploy (T-0303).** An edit to `ACCEPTED`, or to `beam_root.z_home_switch()`, needs `python3 demo/cad_sync.py`; a new
  cad instance or blueprint component that is neither moved, standing nor in `NOT_SWEPT` fails `collide`; a reason in `demo/components.json` decides OP-8 by its first word, and renaming `components`,
  `paths` or `excluded` there changes OP-8 (T-0452). An edit to `cable_runs.py` starts `cad` (about 20 min); `bom` starts on `human/bench/**`. The playground's browser test runs a whole session
  against Pyodide's CDN; its two tests on Scryfall's pictures skip when Scryfall does not answer (C-1977): read `demo`'s test line for "skipped".
- **Standing tight spots (calls in `human/calls/CALLS.md`):** two rows of `section_check.py` within 0.1 N of their limit; the shaft rests 11.7 N against 10 N (C-1755); the mast chain drawn at its rated R15 with no margin, and 1.0 mm kept beside the track chain's bend at home (C-2241 to C-2244);
  the reach's home lever has 0.02 and 0.03 mm of margin (C-1942 to C-1945); the mast chain at 5 % play where its maker asks 10 (C-1990); 0.6 mm of air under the deck over the track chain, its row
  lowered to 0.5 (C-1992); tightest gap 0.2 mm. The page's cables pass through drawn pieces (T-0444).
- **Known limits in the service:** the motors let go after 600 s and nothing knows until the next `HOME` (T-0420); at 0.050 mm of touch noise a few interrupted moves end silently wrong (C-1848); a
  misreading of a new kind can lose a corrected card (T-0446); a power cut between the last offset and the catalog's write leaves a wall counted as calibrated (T-0426). Nothing has run on a Pi; the
  service does not start until motors and switches are checked (T-0448); `CHECK_MOTOR` is the one move with a cover open. The twin of `serve.py`, the playground and `sim e2e` start calibrated: a
  new-machine scenario clears `twin.offsets` first (`.clear()`). The service forgets whether Klipper read `ready` when the service itself restarts (T-0381); its watch of the cover loop can miss an opening shorter than its look (T-0479); Stop now during a tidy-up is untested (T-0384); that the pump stays on while a card is held over an open tray is read from the script, not observed (T-0397).
- **Checks that must be green** are listed in `meta/PROTOCOL.md`; merge on CI, never on local suites; GitHub requires none on `main`. **CI limits:** `cad / build` 35 min, `collide` 20, `demo.yml`'s
  `build` 35, `service` 10 (its `soak` job about 6), `vision-index`'s `score` 120 (takes 15 to 22). A cancelled run, `vision real`'s "Nothing was scored" (a cache miss) or `demo`'s `pictures` job
  timing out: `rerun-failed-jobs`. Newest finished `demo` run on `main`: 52141908120 at 5242e268, every job green, `pictures` too (the run at 010dc811 was still going at 18:45 UTC); a `pictures` or `blueprint-diff` screenshot timeout is re-run (a
  third red on `main` becomes a demo task).
- **Statements that exist more than once:** the wall count (firmware, service, twin); ADR-0027 section 4's first figures for the track chain's loop against cad's (T-0470);  the architecture's parts total and 89
  rows against the register's 92, and its "unpriced" paragraph (T-0470); `ZM` on the board against the label `W04 ZAM` (C-2065, T-0419); OP-10's guide condition in the script against ADR-0023
  Amendment 1 (T-0470).
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages site or some vendors; **CI can** (ladder rung 2). **Numbers:** next ADR-0031, B-008 (B-007 is T-0481's), task **T-0487**, call **C-2256**, **S-089**, **F-029**, RK-34; P-036 is taken (T-0472): read ADR-0012 section 7 before taking a P number. Take IDs last; check open PRs.

## Lane reports

All twelve at Proposed, none ticked; no headline changed (elec's decision 3 counts about 80 soldered joints, was 76; its rule stands). Six status notes refreshed: app, cad, elec, mech, qa, sim.
**bom has no open task: its report can be read as it stands.** No other lane is at "report ready for final review".
