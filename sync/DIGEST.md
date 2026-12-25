# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-25 about 08:30 UTC, run R-20261225-0748-synthesizer (#568).
**13 review notes folded in, all merges:** app T-0426, T-0430, T-0441 (partly met); bom T-0423; cad T-0197, T-0445; demo T-0436, T-0437;
docs T-0427, T-0428, T-0429; sim T-0196; sys T-0200. The reviewer created T-0445 to T-0447; this run created T-0448 (fw) and T-0449
(docs) (C-2006). **Human input: none since the last run** (every commit on `main` since 224ea296 is a worker's or the reviewer's merge).
**Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-2005).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* **`sim e2e` has no expected failure
   left (T-0430).** `collide.py`'s `ACCEPTED` is empty; `twin.FIRMWARE_ONLY_ERRORS` is empty. Left: "at one commit" is shown by
   the `order point` workflow at the commit that freezes the documents (run it then, not before).
2. *All six ICDs at Frozen.* All Draft. **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.**
   - ICD-06: **marked ready, nothing on its list.** T-0325 may add one `settings` key.
   - ICD-03: marked ready, **but do not freeze before T-0405** (fw): section 2 lacks the `_CC.grip` row the service reads, and
     section 6 (b) says "pockets empty". T-0448 (fw, new) may add a command: it says whether "ready" still stands.
   - ICD-01: needs **T-0247** (mech; also section 5's 64.2 mm, now 66.0; the depth row with the screen's frame; section 6's cable
     loop row) and T-0393 (the X home row). T-0196 is off its list: scratch pockets are 2 and 8.
   - ICD-02: needs **T-0240** (also section 7's "15.4 and 15.5", now 16.4 and 16.5), **T-0300** and **T-0443** (cad, in progress
     #567: what holds the cables; C-1950). T-0423 and T-0445 are off its list.
   - ICD-04, ICD-05: no open decision; the app lane marks them ready when the HTTP surface stops growing. Open tasks that touch
     them: T-0302, T-0306, T-0383, T-0384, T-0398, T-0425, T-0431, **T-0446 (ICD-05 3.4, in review #562)**.
   - Freeze plan `docs/interfaces/README.md`: no conflict row open; row 9 closed (T-0196); row 3 keeps a remainder.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of `main`
(`python3 meta/order_point.py`: 1 met, 6 not met, 7 by hand today). F4 is Tyler's. Order-point work sits in F1 tasks; do not
re-phase or re-create it.

## Tyler's input (verbatim in `human/REVIEW.md` section 0, items 7 to 9)

| | What he asked | Left to do |
| --- | --- | --- |
| O-1 to O-5 (2026-12-05) | Magnet walls, a screen, a top rail that works, lifelike parts, a wall that grows by 1 × 2 columns (ADR-0018, 0025, 0026, 0027) | All drawn, built in the guide and on the page. Left: the wire channels and plug pockets in the bases (T-0309, after B-006), the prop on the page (T-0334), rail snaps that bend (T-0333) |
| 2026-12-24 | A playground: use the machine in the browser with the real app (ADR-0030) | Built. **Real cards with their pictures (T-0436) and a machine that starts filled (T-0437) are merged; Review, corrections and exports work (T-0441).** Left: a pasted decklist (T-0438, which also holds the confirm in the playground's browser test), a session kept over a reload (T-0439), a power cut and an added column (T-0440) |

OP-7 reads the task IDs in the override table of `human/REVIEW.md` section 0: adding an ID there changes its count.
**Settled designs and built checks:** `sync/REFERENCE.md`, one bullet per area; the last bullet is these merges. Read only your lane's.

## Ready queue

| Lane | Ready (in progress or in review marked) |
| --- | --- |
| app | T-0446 (**P2, in review #562**); P3: T-0302, T-0306, T-0364, T-0383, T-0384, T-0388, T-0398, T-0425, T-0431, T-0447 |
| bom | T-0214, T-0284, T-0350 |
| cad | T-0443 (**P2, in progress #567**), T-0316, T-0333. Waiting: T-0413 (`bench:B-002`), T-0309 (`bench:B-006`) |
| demo | T-0218, T-0222, T-0303, T-0334, T-0438, T-0439, T-0440, T-0444 |
| docs | T-0424 (**P2, in review #566**), T-0363, T-0419, T-0442, T-0449 (new). Waiting: T-0414 (`bench:B-002`) |
| elec | T-0240, T-0300 |
| fw | **T-0448 (P2, new: motors and switches checked by hand before the first `HOME`)**, T-0329, T-0343, T-0356, T-0405 |
| mech | T-0247, T-0372, T-0393 |
| qa | T-0239, T-0321, T-0331, T-0355, T-0394 |
| sim | T-0326, T-0368, T-0381, T-0397, T-0420. Waiting: T-0404 (on T-0397), T-0335 (on T-0325) |
| sys | T-0220, T-0250 |
| vision | T-0221, T-0238, T-0315, T-0325 |

`lock.py capacity` is the live view. Every lane holds two or more: **create no task until a lane drains.**
Proposals not yet tasks are the (proposed) lines in each lane's `INBOX.md`; read only your own lane's. Kept as proposals (C-2006,
C-1951): the machine's screen opening the app at the Pi's start, and a QR code (app; T-0429's criterion wanted a task named);
three more places where one touch counts cards; a real card seen to land in Review, the cards on top of a clicked pocket and the
guide's new pictures (demo); setup chapter 8 (docs); a strain relief for the Pi's cord and one `TRAVEL_LIP_MM` (cad); a `HOME`
every so many moves (app, after T-0420); shutting the Pi down from the app; photos in Review; backup and restore.

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-006 all `Status: requested`, no result in hand).
  B-002's prints: `pick_head` and `pick_head_mount` (the mount twice) from one build after T-0417; one bay of `bin_shell_io` from a
  build after T-0415. B-002's text is behind in the rows T-0239 holds (5.8 kg, step 45, the nut's caliper check, the mast loop, the
  driver's name, a `TH-` row for "held", the board's thickness, the Pi supply's plug and cord, step 31's switch that is now
  fixed and whether it stays back without glue, the deck-pull rows). B-002 step 11 and B-004 reset `SETTLED_MM` (T-0430).
- **Not to be printed yet:** P-028, the root block (after B-002 calipers the nut). P-030, the cart bridge, only after B-002 step
  45. `bin_tower_base` carries the X home stem and the cord's slot: no bench page prints it. **P-035, the mast loop's foot, changed
  in T-0445; nobody has printed it.**
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677). Tyler orders once, at
  the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what
  changed in the parts lists (this run: S-083 added, S-039 swapped, +$19.27) and the unmet OP lines. A cad change to a bench
  print: read the page's `Status:` first.

## Cross-lane watch list

- **`release/guide/ASSEMBLY.md` has 23 chapters, 0 to 22, and 83 printed pieces. Renumbered by T-0428: the input/output bin's
  bench chapter is 15, the upper level 16 (old 15.1 to 15.5 are 16.1 to 16.5, old 15.6 to 15.10 are 16.7 to 16.11), the photo
  station 17** (tables in `lanes/docs/findings/T-0428.md`, `T-0409.md`). A task or finding written before that names a step may
  be stale. Chapters 5, 8, 12 and 15 are at STYLE.md's limit of 12 steps. **Never run two tasks that add chapters at once:
  T-0424 (in review), T-0419, T-0442, T-0363 and T-0414 all touch it.** Chapter 0's cut lengths (`W11` 1,900 mm, `W12`, `W13`,
  `W23` 600 mm) and "eight" pieces of S-068 are wrong until T-0424 merges. `OPEN` marks stand at the pump (T-0413), the tubes and
  `W06` to `W08` (T-0414), the chain (T-0424), chapter 21 (T-0419). The Pi's cord comes in over ten wires in the notch, tight on
  assumed sizes (T-0414 moves the steps if it renumbers). ICD-02, ADR-0019 and S-059 say `USB_PWR` where the board prints `SW_USB`
  (T-0240). The release check's `[assumed]` tags are at 16 of 16 (T-0394).
- **`release/guide/SETUP.md`: the first `HOME` of a new machine runs at the end of step 3.6, before anyone has checked a motor's
  direction or a home switch (T-0448).** `USER_MANUAL.md` names a screen the app does not have and keeps three `OPEN`s (T-0449).
- **Faults in parts the one order buys, still open:** three of the five stretches of cable over the cart, and the wires on the
  lift, are held by nothing (T-0443, in progress); the pump's seat (T-0413); nothing holds the Pi's cord against a pull (cad,
  proposed). Mended in these merges: both chains open and are drawn as bought (T-0423, T-0445).
- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0247, T-0393. ICD-02: T-0240, T-0300,
  T-0443. ICD-03: T-0405, T-0448. ICD-04, ICD-05, `openapi.yaml`: see G2 above. `pickplace.py`, `jobs.py`, `serve.py`,
  `STATE_MACHINE.md`: T-0306, T-0364, T-0384, T-0398, T-0425, T-0431, T-0446, T-0447 (`test_every_transition…` catches a badly
  merged table). `section_check.py`: T-0247, T-0372, T-0393. `cad/manifest.lock.json`, `demo/cad_positions.json`,
  `lanes/qa/supports.md`: T-0443, T-0333 (after merging `main`, `cad/build.py` prints the measured entries when the lock differs;
  `cad_positions.json` was once merged by value: CI's `cad-positions` is the proof). `release/firmware/`, `install.sh`: T-0356,
  T-0343, T-0448. `SETUP.md`: T-0448, T-0355 reads it. Bench pages and `thresholds.md`: T-0239, T-0321, T-0331. `build_bom.py` and
  `bom.csv`: T-0214, T-0284, T-0350 (run it after merging). `simulation/e2e/`: T-0397, T-0404, T-0420. `demo/play/`,
  `software/app/web`: T-0438 to T-0440, T-0446. `demo.yml`: T-0303 (merge `main` first).
- **Cross-lane couplings CI enforces:** `elec cables` reads the chains' ends, lengths and radii from cad and fails when a drawn
  part stands in the cables' way over the cart; a rename in cad fails `section_check.py` or `collide` by name;
  `bin_shell.screw_faults()` reads the base screws from a typed list; a changed calibration constant must change ICD-03 section
  6 (b) in the same pull request; `board` holds the `order point` workflow's list to the script's; a pull request that changes a
  printed piece corrects the guide's parts table and ADR-0012 section 7; a new stop or warning in `install.sh` needs its row in
  `SETUP.md` (`guide pages`). An edit to `ACCEPTED` needs `python3 demo/cad_sync.py`. The playground's browser test runs a whole
  session against Pyodide's CDN; **its two tests on Scryfall's pictures skip when Scryfall does not answer (C-1977): read
  `demo`'s test line for "skipped".** The playground needs Scryfall's file host at run time.
- **The lift and the reach:** two rows of `section_check.py` sit within 0.1 N of their limit, and the remedy is not a looser row;
  the shaft rests 11.7 N against 10 N by two makers (C-1755); `LIFT_RUN_A` is typed, not read (T-0372); ADR-0003 line 215 and S-020
  say 182 mm; a nut stands 1.77 mm from the air tube (C-1937). The reach's clamp holds 1.7 times at a stall on `[assumed]` friction
  (B-002 steps 46 to 48); its home switch's lever has 0.02 and 0.03 mm of margin on assumed errors (C-1942 to C-1945).
- **The cable chains:** the 7 × 7 mm mast chain holds the tube and ten wires at 5 % play where its maker asks 10 (C-1990). **The air
  under the deck over the track chain is 0.6 mm; its row was lowered from 1.0 to 0.5 (C-1992): a limit loosened to pass, accepted on
  the deck's sag.** Tightest gap 0.2 mm (mast loop to the end cap's top gusset). How a real chain lies is `[assumed]`; igus's
  shipping charge is not on its pages. The page's cables pass through four drawn pieces (T-0444).
- **The motors let go after 600 s by design (ADR-0027 Amendment 5):** between a stall and the next `HOME` nothing knows (T-0420).
- **Known limits in the service:** at 0.050 mm of touch noise a few interrupted moves still end silently wrong through ordinary
  single set-down touches (C-1848; TH-H2's middle band assumes three-sample touches the service does not send). **A correction is
  undone when the camera misreads the card again (T-0446, in review).** A power cut between the firmware's last offset and the
  catalog's write leaves a wall counted as calibrated on the drawing's floors (T-0426's finding). A single-card dig from the top
  level takes the bottom scratch pocket (T-0447). An extra card stays checked out to the job's deck if the tray is emptied first
  (T-0425); one card taken from a reject pile of three or more can go unnoticed (TH-Y3 `[assumed]`). That Moxfield takes the
  CSV is `[assumed]`. The twin of `serve.py`, the playground and `sim e2e` start calibrated (offset 0): a new-machine scenario
  clears `twin.offsets` first.
- **The service on a Pi:** nothing has run there; the install switches it on (C-1920), the setup guide runs it (step 3.6).
- **Checks that must be green** are listed in `meta/PROTOCOL.md`; merge on CI, never on local suites. **CI limits:** `cad / build`
  35 min, `collide` 15, `demo.yml`'s `build` **35** (it used 28; the walk-through's tests are the slow ones), `service` 10. A
  cancelled run: `rerun-failed-jobs`. A service test failed once under load (T-0196's worker): watch `service`. Newest finished `demo` run on `main` this run: 51741618677 at da47b71b, green.
- **Statements that exist more than once:** the wall count (firmware, service, twin); ADR-0008's eleven commands (T-0220); the
  lid's load, 0.45 kg, still 2 kg in ICD-01 (T-0247); `lanes/bom/RECORD.md`'s older $1,229.98, S-056's 377 mm and F-008's "drawn as
  button heads" (bom inbox); `bin_shell.py`'s comment "818" (cad inbox); the travel lip's typed 0.3 in `demo/build.py` and `section_check.py`.
- **`bookkeep.py since` and `human-input` return a synthesizer's own claim commit on its branch** (T-0250): use `git log origin/main
  --format='%h %s' | grep -m1 'Synthesizer run'` (this run: 224ea296, #548) and check every commit since is a merge.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder rung 2).
  **Numbers:** next ADR-0031, B-007, task **T-0450**, call C-2007, **S-084**, **F-029**, **P-036**, RK-34. Take IDs last; check open PRs.

## Lane reports

All twelve at Proposed, none ticked, none complete. **Headline amended: the playground's cards are real printings (demo decision 6,
ADR-0030 Amendment 1).** Status notes refreshed in app, bom, cad, demo, docs, sim and sys.
