# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-29 about 02:30 UTC, run R-20261229-0122-synthesizer (#724). **13 review notes folded in, all merges (two partly met):** cad T-0456, T-0473;
demo T-0475; docs T-0462, T-0477; elec T-0459 (partly); fw T-0480; mech T-0482 (partly); qa T-0481; sys T-0458, T-0470; vision T-0455, T-0474. The reviewer created T-0503 (docs), T-0504 (demo), T-0505 (cad),
T-0506 (bom), T-0507 (sim), T-0508 (vision); this run created T-0509 (mech), T-0510 (docs), T-0511, T-0512 (sys), T-0513 (elec), T-0514 (bom) (C-2393). **Human input: none since the last run**
(`bookkeep.py human-input --diff`, base 58631b02). **Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

## Where we are

Phase **F3 Integrated without hardware**. G0, G1 and G2 ticked (G2 on 2026-12-28, C-2344). ADR-0014: agents decide, record calls and keep going; G1–G3 are agent gates. **Next gate: G3 (agent), the order point.**

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of `main`. Three holders of unmet lines merged (T-0475 OP-5, T-0458 OP-7, T-0473 OP-9), so this
run started the `order point` job again at `main` a0dd7186 (C-2394): @@OPRUN@@
**Read with care:** OP-9's "met" stands on a print plan that prints two bins in the wrong colour and is one black spool short until **T-0506** (bom, in review #720) merges; OP-7 reads met in the script and
by hand waits on **T-0504** (demo: the report's stale "What it does not show yet"), then T-0512 (sys) lets the script see such notes; OP-5 is a re-read line (ADR-0023 Amendment 2: nine parts without a cad
instance stay typed twice, held equal by `base_layout.py`). **OP-10** (the pinned guide release `guide-20261226` is behind `release/guide/`, further with every guide merge) has no task: published and pinned
again as the last change before the order point. OP-3: nothing is a placeholder; by hand it waits on T-0309 only (after Tyler's B-006 Part A). T-0413 (the pump's seat) follows the order (C-2205) and belongs
to OP-14's list. OP-11 (the assembly guide and the manual have had no cold read; qa's procedure, when the other lines are met; T-0503 and T-0510 first) and OP-14 are by hand. F4 is Tyler's. Order-point work sits in F1 tasks; do not re-create it.
**The next synthesizer starts the `order point` job again only after a holder of an unmet line has merged (C-2254)**; today that means the guide pin, or T-0506 and T-0504 for the two lines read with care.

## Tyler's input (verbatim in `human/REVIEW.md` section 0, items 7 to 9)

| | What he asked | Left to do |
| --- | --- | --- |
| O-1 to O-5 (2026-12-05) | Magnet walls, a screen, a top rail that works, lifelike parts, a wall that grows by 1 × 2 columns (ADR-0018, 0025, 0026, 0027) | All drawn, built in the guides and on the page; R10 can be used from the app on the simulated machine (T-0479). Left: the wire channels and plug pockets in the bases (T-0309, after B-006 Part A) |
| 2026-12-24 | A playground: use the machine in the browser with the real app (ADR-0030) | **Nothing left of his list:** a pasted decklist, a kept session, a power cut, an added column and the reload after it are in (T-0438 to T-0440). Proposed beyond it and a task: taking a column off (T-0501) |

OP-7 reads the task IDs in that section's override table. **Settled designs and built checks:** `sync/REFERENCE.md`; read only your lane's.

## Ready queue

| Lane | Ready (in review or in progress marked) |
| --- | --- |
| app | T-0487, T-0498 (screens for the photo, "Write off", the dim time), T-0499 (an unread card keeps its place in a pocket check), T-0500 (newer card data from the app) |
| bom | **T-0506 (in review #720; P1: spools from the slicer's grams, and the two bins' colours)**, T-0502 (phase F3: the price re-read; the oldest pass on 2027-01-03). After T-0505: **T-0514 (new: does S-041 move seller)** |
| cad | **T-0505 (new: one magnet grade for three scripts, the covers' weights as drawn)**. Waiting: T-0309 (`bench:B-006`, Part A only), T-0413 (`bench:B-002`) |
| demo | T-0501 (take a column off in the playground; the page is at 2.93 of 3 MB), **T-0504 (new: the report's "not yet shown" section; fail on a shared number with two owners; OP-7 by hand)** |
| docs | **T-0503 (new: the coil's saddles, the beam squared front and back)**. After T-0503 and T-0506: **T-0510 (new: B-007 named at nine guide steps; chapter 0's print plan marks)**. Waiting: T-0414 (`bench:B-002`) |
| elec | **T-0513 (new: ICD-02 section 7's `[assumed]` narrowed to the drawing, held by a check)** |
| fw | T-0494 (the track's home switch read on a level change) |
| mech | T-0486 (in progress #725), T-0484 (in review #722), **T-0509 (new: does the top rail stay up with both struts beside a column off; before B-006's joint frame is printed)** |
| qa | T-0485 (in review #723), T-0488 (a touch at the edge of a pile in B-002) |
| sim | T-0493, T-0496, **T-0507 (new: B-007's shell lines run on the simulated machine)** |
| sys | **T-0511 (new: the release manifest's status column, held by a check)**. After T-0504: **T-0512 (new: OP-7 reads a report's note in every wording)** |
| vision | **T-0508 (new: the focus and the reader on a card the head has bowed by up to 4.3 mm)** |

`lock.py capacity` is the live view. Proposals are the (proposed) lines in each lane's `INBOX.md`; read only your own. **Kept as proposals (C-2393, C-2342, C-2301, C-2255):** **only if B-002 reads a touch
noise above 0.030 mm:** keep a pocket's floor from three touches in the calibration, and in a re-verify do not believe a floor near half a card while the catalog lists cards (app, T-0492's finding); the third
gap of a pocket check's match, a check that stopped and was never gone on with (app, T-0451); the other calibration stops naming the pocket's place, a pocket calibrated again by itself at 0.8 to 1.0 mm (app,
after B-003); two cards stuck in a storage pocket's mouth, a next page in Review, a job refused `busy` during a tidy-up, the pump's line after `Failed automated reset`, the machine screen's keyboard and QR
code (app); how to move a Klipper variables file that cannot be read, Moxfield's import after the first build, **how column 1 is opened** (docs); the PLA sheet's picture, a hold for the Pi's cord, **the print
set published as a pinned release at the order point (the artifact needs a login and goes after 90 days)** (cad); a snap coupon (qa); the guide pinned once more (fw); the lift wheels' axle ends, a stiffer
bridge joint or a mark to square it by (mech); `take_loose` asking for the lid over an open tray, a fourth column drawn, **the track pinion and the reach belt into `same_part`, `cad_sync.py` copying the eight
base parts and the track's home switch**, `cad / build` at 20 to 26 of its 35 min: a task when a run passes 30 (demo); **the way out of column 2's bins beside `FIRST_BUILD` in `join_check.py` (sim; T-0513
builds the sweep on elec's side first); whether a cancelled `run lock` run can leave a claim unchecked (sys); "matte black" in ADR-0006 and ADR-0013 where ICD-06 now says plain black (vision).**

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-007 all `Status: requested`, no result in hand; **B-007 is new: the first build, 23 readings at the guides' own steps, after the order, B-001 and B-002; T-0481**). **B-006 Part A is the one result design work before the order
  waits on (T-0309).** A base printed before 2026-12-27 serves Part A but not the machine (T-0333). B-006 Parts B and C are new (T-0331); B-002 step 38 comes straight after step 10 (T-0471); B-001 has
  two more small prints for the lens's film (T-0472). B-002's six scripts have run only against stand-ins. cad owes the lift rig two places (P-008 for P-029, P-010 for P-035) and fw `rig.cfg`.
- **Not to be printed yet:** P-028 (after B-002 calipers the nut); P-030 (after B-002 step 45); no joint frame before B-006 step 3.12. `bin_shell_cam` changed with T-0478 (2026-12-27). **T-0488 adds a touch at the edge of a pile to B-002; B-002's touch noise also decides whether one touch is enough for a pocket's floor (T-0492).** **B-002 step 23 is judged by the spread between any two closings (TH-Y3, T-0481); B-002 gained steps 56 and 57, starts with the 2.5 mm peel posts and says which pair to try next (T-0482).** **Do not print plates W5 and W6 of the print plan before T-0506 merges (two bins in the wrong colour). No joint frame before T-0509 says whether the rail stays up.** B-001 gained a part row and a trial piece for the soldered strips (T-0478). Print bins, lids and bases
  only from files made after 2026-12-27.
- **Tyler's 30 minutes (Q-008):** the twin files 100 cards onto both levels in about 30.9 min on `[assumed]` speeds: 30.4 (C-2055) plus 25 to 32 s for the `HOME`s T-0489 sends. His number stays the mark.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677); he can then also require `validate task board` and `release checks`, never a
  path-filtered check (C-2071). Tyler orders once, at the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what changed in the parts lists (this run:
  the register did not change again; $1,679.89 for 105 lines) and the unmet OP lines. Prices older than 30 days start on 2027-01-03.

## Cross-lane watch list

- **The six ICDs are Frozen since G2 (2026-12-28, C-2344; `docs/interfaces/README.md`).** Names, shapes, frames, pin tables, commands and fields change only by an ADR naming every lane affected. A bench
  measurement replaces an `[assumed]` value with one change-log line; tuning values (speeds, currents, timeouts, pass marks) and the service's own `service_…` tables (ICD-05 section 5) are outside.
  A sentence that names nothing new goes in with a change-log line. **Since the freeze, each with its change-log line: ICD-02 (the air tube's derived length, T-0456), ICD-06 sections 1 and 1a (plain black, the pale cable, T-0474), ICD-01 section 4 (one sentence, T-0482).** ICD-06 section 5's "Check for an update" is a contract without code (T-0500).
- **`release/guide/ASSEMBLY.md` has 27 chapters, 0 to 26. Steps renumbered on 2026-12-28 (T-0419, T-0442): 0.4 to 0.11 are 0.5 to 0.12, chapter 25 is renumbered, old 14.1 to 14.3 are 13.10 to 13.12 and old 14.4 to 14.11 are 14.1 to 14.8; chapters 13 and 14 are full at 12 steps. Chapters renumbered on 2026-12-27 (T-0476): the photo station is chapter 20 and the upper level 21 (old 20.n is 21.n); chapter 18 opens with
  seven new steps (old 18.1 to 18.5 are 18.8 to 18.12). `USER_MANUAL.md` had 18 chapters at T-0363 (16 to 18 new); old 14.3 and 14.4 are 14.2 and 14.3, old 13.7 to 13.9 are 13.8 to 13.10.** Tables
  in `lanes/docs/findings/T-0419.md`, `T-0442.md`, `T-0476.md`, `T-0461.md`, `T-0424.md`, `T-0428.md`. A task or finding written before 2026-12-28 that names a step may be stale; open tasks carry notes. **Never run two tasks
  that edit one guide's steps at once: assembly T-0503, T-0510, T-0414; manual T-0498, T-0500, T-0509 (one step of chapter 19).** `USER_MANUAL.md` has 21 chapters since T-0462 (19 to 21: open column 2, reach the board, close it); assembly step 2.10 is new (T-0477) and nothing was renumbered. `OPEN` marks stand at the pump (T-0413), the tubes and `W06` to `W08` (T-0414), the spare coil
  of motor cable (T-0503), the large chain's crossbars, the plug's pocket (T-0309),
  chapter 0's print plan (T-0510), turning the Pi off (the manual's chapter 11), a hand on the coupler (`SETUP.md` 4.8). ADR-0016 Amendment 4 D6 still tightens the switch's screws with the key in the gap; the guide takes the key out first (mech, inbox). The manual's chapters 2 to 10 describe the app as built, held to `software/app/web` by `test_check_guides.py` (T-0449); its `OPEN` marks to app are T-0498 and T-0500.
- **The machine closed (ICD-02 section 7, T-0300):** the Pi's card, pins and power plug are in reach from the tower with its lid off; the control board, its card slot and both ends of the USB cable
  are not, without a tool: firmware, the Pi's first start and the USB check happen on the open bases (guide chapters 9 and 10). A silent controller is asked for its 24 V plug first, the USB cable last (T-0463; `[assumed]` to cure a real `link_lost` until the first build). `check-motors.py` and `SETUP.md` chapter 4 agree since T-0480, held by `test_check_guides.py`: change script and guide together.
- **`HOME` and the lift's ceiling (ADR-0020 Amendment 1):** drawn (T-0465), modelled (T-0466), told to the person (T-0467), in the picture (T-0468). `lanes/mech/home_raise.py` runs in `cad.yml`. One
  place stays by decision (C-2102): the cart stopped half out of the tower on the bottom level; `HOME` fails with Klipper's `No trigger on stepper_z…` and a person slides the cart in (arm low, rod up
  to the stop, a quarter turn back), **never with the tower's lid off while the mast moves**. Whether a hand can do it: first build.
- **New rules from these merges:** a camera calibration ends when the station's stored offset moved over 1.0 mm (T-0325; at 0.07 mm of touch noise an unmoved wall can pass it, B-002 decides). The page
  is at 2.93 MB of ADR-0026's 3 MB (T-0444): a new mesh coarsens something (`COARSE_TOL`), and the next demo task that adds to it measures first. **ICD-06 section 1's row "Card position" is read by `test_icd.py`: rewording it turns `sim twin` red.
  Whatever touches `.index.*` or `.guide.*` takes `card_data.locked()` first (ICD-06 section 5). A new `FIRMWARE_SHA256` needs a new `FIRMWARE_TAG`, dispatched on the branch before the merge. A guide
  edit puts `GUIDE_TAG` behind (OP-10; pinned again last).** **C-2118:** the pull request that moves `home_overtravel.py`, `cover_sensor.py` or `section_check.py` edits B-002's page and
  `thresholds.md` itself (`release checks` check 7). **`FIRST_BUILD` (T-0326):** renaming the guide's chapter "Rail onto the wall, lids and back covers" or its lowering and pushing steps turns
  `collide` red.
- **Thin margins at the tower (T-0247, T-0460):** 0.03 mm of lever overtravel and 0.07 mm under a held card with the tower low, 0.12 mm over the reach drive with it high, on `[assumed]` terms B-003
  decides. **The calibration's stop is thin on both sides: the worst pocket still accepted is 0.81 mm off against ICD-01's ±0.75 mm, and at a print error of sd 0.15 mm one sound wall in five stops (none at the assumed 0.05): B-003 decides, then `lanes/sim/check_last_reading.py` (T-0483). With cards stored the job starts to stop between a pile of 33.2 and 33.6 mm, and B-004's rule B deepens the pocket from 33 mm on: nobody moves that mark without `calibration_sim.py --stored` (T-0405).** TH-P16 has two marks, 1.2 mm and 1.5 mm (the second only where every level's offset is under 0.9 mm). **The peel posts are redrawn (34 mm apart, 2.5 mm back) and `peel_posts.py` keeps the hang inside TH-P16's first mark; doubles are B-002's to decide (T-0482).**
- **Scheduled runs:** `capacity` prints `RED SCHEDULE` and the synthesizer acts (protocol step 9). `vision-index.yml`'s first real run is due 2027-01-05: the first synthesizer after it follows step
  9's one-time sentence. The lock sweep runs about every 6.5 h.
- **Faults in parts the one order buys, still open:** the pump's seat (T-0413); nothing holds the Pi's cord against a pull (cad, proposed); the motor cable's thickness is `[assumed]` and over 1.8 mm a wire the coil does not fit under the bins (B-002 measures); the idler
  bearing bought is F623-2RS where cad and mech name F623ZZ; S-084's price was read on a sister part's page; S-068 has no strand count; the pump's feet are 1 mm short of its drawn place (T-0413); the
  new peel posts bend a second card off less hard in 10 of 24 computed cases (B-002 steps 5 to 8); **the track motor's shaft sees 24 N at a jam where its sheet allows 21 (T-0486, in progress); the track chain has 1.1 mm of straight run left at the hard stop of four columns, so a chain one link short does not reach (T-0393);** the camera bin is drawn on `[assumed]` values B-001 decides (a strip under the iron, a joint's height, the thread; T-0478);  S-086 is not sold as matte and is accepted plain (T-0474, `[assumed]` until B-001); **the parts list is one black spool short by the slicer (T-0506);** thread locker on PLA and
  the dry film's drag are `[assumed]`; both snap strain limits rest on a garbled table; at N52's strongest the tower lid is 0.35 N over its 15 N mark unscaled (only if S-041 moves, T-0514).
- **Files several open tasks edit (merge `main` first, keep both sides):** **Frozen documents** (a name, shape, frame or pin needs an ADR; a value needs a change-log line): ICD-02: T-0513, T-0514. ICD-03: T-0494. ICD-06: T-0500, T-0508. ICD-05's `service_…` table: T-0499. ICD-04, `openapi.yaml`: T-0498 (adds nothing).
  `pickplace.py`, `jobs.py`, `STATE_MACHINE.md`: T-0487, T-0499 (`test_every_transition…` catches a badly merged table). `app.js`: T-0498, T-0500. `USER_MANUAL.md`: T-0462, T-0498, T-0500.
  `section_check.py`: T-0486. `base_layout.py`: T-0484. `magnet_pull.py`, `cover_check.py`: T-0505, then T-0514. `release/print/print-plan.md` (`python3 cad/print_set.py --write` after any change to a part): T-0506, T-0505. Bench pages and `thresholds.md`: T-0488, T-0509, T-0507. `meta/order_point.py`: T-0512. `release/MANIFEST.md`: T-0511.
  `simulation/twin/`: T-0493. `sim-e2e.yml`, `replay.py`: T-0496. `demo/play/`: T-0501. **From the merges of 2026-12-28, evening:** an edit of ICD-01, `params.py`, `movetime.py` or `machine.cfg` starts `vision real` (about 20 min), and it is red when an answer the pipeline calls certain is wrong (T-0455); a coordinate typed in `demo/components.json` for a part cad places fails `demo/build.py --check` (T-0475); `fw-pi-install` starts on an edit of `SETUP.md` (T-0480); `print slice` runs Bambu Studio in CI, by hand only (T-0473).
- **New rules from the merges of 2026-12-27:** `GET /cards` and `GET /review` give 50 rows without `limit`: a caller that wants all follows `next`. **The service starts a `tidy` job by itself
  after 60 s `[assumed]` of idling when a card sits on a scratch pocket: a twin, playground or bench scenario that idles that long sees a job** (it does not wait for `suspect_pocket` or
  `column_missing`, C-2238). A reason added or reworded in `recog.py` fails `service` until `catalog_read.WORDS` has its sentence. `twin.offsets` and `twin.level_dz` are read-only and read None in
  `startup` and `error`. **A new assumed figure under `release/` is tagged where it is used and says what settles it (`[assumed: what; settled by B-006]`, a task, or "the first build"); a bare tag
  fails `release checks`, and `STYLE.md` still shows the bare form.** When T-0481 writes B-007, "the first build" tags can name it (C-2246). `sim-pi-parity.yml`'s limit is 30 min (T-0404). **From the merges of 2026-12-28:** a change to `jobs.TIDY`, `jobs._tidy` or `Jobs.cancel` can turn `sim e2e` red (T-0404); a fault cause added to ICD-04 2c without its `LOOK` text in `app.js`, or worded otherwise than the wireframes, fails `test_icd04_openapi.py` (T-0463); a route without its path in `openapi.yaml`, or the reverse, fails `test_serve.py` (T-0454); the playground's copy of the catalog outlives a release of the page, so a change to the catalog's schema meets old files in browsers (T-0439); `stall_study.py` sets the service's own `pickplace.HOME_EVERY`. **Afternoon of 2026-12-28:** a single-card move waits in the scratch pocket on the source's level, the other only when that is full, in doubt or unusable, and a doubted scratch pocket stops only a retrieval whose own cards lie in it (T-0447); a dropped card is looked for through the **back cover** everywhere (ICD-04 2b `cover: back`, C-2340 replaces C-1702; T-0497); a pull request that renames a screen or a tapped button in `software/app/web` starts `guide pages` and must correct the manual (T-0449); moving a way or a branch in `lanes/elec/scripts/cable_runs.py` turns `demo` red until `demo/components.json` follows (T-0444); a change of the service runs `soak` twice (`physical`, `answers`; T-0451); the `demo` browser tests use a kept copy of Pyodide, and a new release named in `demo/play/worker.mjs` or a dropped cache needs the CDN once (T-0490); `demo cdn` (daily, advisory on pull requests) is reported by `capacity` when red.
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
- **Known limits in the service:** the motors let go after 600 s and nothing knows until the next `HOME`, which now comes after an answered jam, before a job's first card and every 50 cards `[assumed]`, so a stall no card shows can last 50 cards (T-0489; how a motor stalls is `[assumed]` until B-002); at 0.050 mm of touch noise a few interrupted moves end silently wrong (C-1848), and about one filled wall in 30 ends wrong, nearly always because a pocket's floor was kept from one bad touch; at 0.030 mm none of 3,000 walls does since T-0492 (`simulation/e2e/phantom_study.py`, by hand); three rare gaps of the match at a pocket's floor are open by choice (T-0451; T-0499 takes two); no screen uses the photo, write-off and settings routes (T-0498), and how long `photos.cut` takes on the Pi is `[assumed]` (every photographed card waits for it on the cup); a
  misreading of a new kind can lose a corrected card (T-0446); a power cut between the last offset and the catalog's write leaves a wall counted as calibrated (T-0426). Nothing has run on a Pi; the
  service does not start until motors and switches are checked (T-0448); `CHECK_MOTOR` is the one move with a cover open. The twin of `serve.py`, the playground and `sim e2e` start calibrated: a
  new-machine scenario clears `twin.offsets` first (`.clear()`). The service forgets whether Klipper read `ready` when the service itself restarts (T-0381); its watch of the cover loop can miss an opening shorter than its look (T-0479); Stop now during a tidy-up is untested (T-0384); that the pump stays on while a card is held over an open tray is read from the script, not observed (T-0397).
- **Checks that must be green** are listed in `meta/PROTOCOL.md`; merge on CI, never on local suites; GitHub requires none on `main`. **CI limits:** `cad / build` 35 min, `collide` 20, `demo.yml`'s
  `build` 35, `service` 10 (its `test` job 20 since T-0454, `soak` about 6), `vision-index`'s `score` 120 (takes 15 to 22). A cancelled run, `vision real`'s "Nothing was scored" (a cache miss) or `demo`'s `pictures` job
  timing out: `rerun-failed-jobs`. Newest finished `demo` run on `main`: 52413499424 at 2fb4c8d5, every job green; the run before it (52407647113 at 42bd9b45) was red in `pictures` only, one red, no task (C-2395); the runs at fe909191 and a0dd7186 were still going at 02:00 UTC.
  `build` takes about 13 min since T-0495 and `cad / build` is the workflow's longest job (20 to 26 min). The re-run rule for `Failed to fetch dynamically imported module` ended with T-0490; a branch
  without that merge can still meet it. A `pictures` or `blueprint-diff` screenshot timeout is re-run (a third red in a row on `main` becomes a demo task). `sim e2e` was cancelled once at 20 min (T-0496).
- **Statements that exist more than once:** the wall count (firmware, service, twin); ADR-0027 section 4's "Length" row, not worked again with the new mouth and bend (a dated note since T-0470); the magnets' grade in three scripts (T-0505); `release/MANIFEST.md`'s status column against the folders (T-0511); "a drop of thread locker" in ADR-0016 Amendment 3 C7 item 8 against the guide's dry coat (T-0509); `ZM` on the board and in the guides against the label `W04 ZAM` (C-2065); `Endstop z` in `section_check.py` and `test_icd03.py` where Klipper says `stepper_z` (mech and app inboxes); OP-10's guide condition is a dated note in ADR-0023 (T-0470).
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages site or some vendors; **CI can** (ladder rung 2). **Numbers:** next ADR-0031, B-008, task **T-0515**, call **C-2396**, **S-089**, **F-029**, RK-34; P-036 is taken (T-0472): read ADR-0012 section 7 before taking a P number. Take IDs last; check open PRs.

## Lane reports

All twelve at Proposed, none ticked; no headline changed. Nine status notes refreshed: cad, demo, docs, elec, fw, mech, qa, sys, vision.
**bom's report can be read as it stands** (its tasks: T-0506, T-0502, T-0514). No other lane is at "report ready for final review".
