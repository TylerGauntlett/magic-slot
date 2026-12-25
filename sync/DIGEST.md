# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-25 about 19:30 UTC, run R-20261225-1850-synthesizer (#588).
**12 review notes folded in, all merges:** app T-0446; bom T-0214; cad T-0443; demo T-0218, T-0222 (partly met); docs T-0424 (partly
met), T-0450; fw T-0448; qa T-0239; sys T-0220; vision T-0221, T-0238. The reviewer and workers created T-0450 to T-0456; this run created
T-0457, T-0458 (sys) and T-0459 (elec) (C-2061). **Human input: none since the last run** (every commit on `main` since 208c7eac is a
worker's or the reviewer's merge). **Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-2060).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* `sim e2e` has no expected failure
   (T-0430). `collide.py`'s `ACCEPTED` is empty, **and the sweep now fails when any drawn part is left out of it (T-0222)**. Left:
   "at one commit" is shown by the `order point` workflow at the commit that freezes the documents (run it then, not before).
2. *All six ICDs at Frozen.* All Draft. **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.**
   - ICD-06: **marked ready** (T-0238 and T-0448 changed section 5 and kept the mark). T-0325 may add one `settings` key.
   - ICD-03: marked ready, the mark stands after T-0448 (`CHECK_MOTOR` is outside the fourteen commands). **Do not freeze before
     T-0405** (fw): the `_CC.grip` row and section 6 (b)'s "pockets empty".
   - ICD-01: needs **T-0247** (mech, **in review #586**; section 5 now also 74 mm on the cap side, cables 92) and T-0393.
   - ICD-02: needs **T-0240** (elec, **in review #585**; also section 4's "one tie" that is two at step 14.12) and **T-0300**.
     T-0443 is off its list.
   - ICD-04: no open decision or freeze-plan row (T-0220), **but four paths have no route: T-0454** (app) stands before "ready".
     ICD-05: T-0446 is off its list; app marks both. Tasks that touch them: T-0302, T-0306, T-0383, T-0384, T-0398, T-0425, T-0431, T-0451.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of `main` (`python3
meta/order_point.py`: 1 met, 6 not met, 7 by hand). **ADR-0023 Amendment 1 (T-0220) says how OP-6, OP-8 and OP-10 are read.** What
the script holds against each: OP-5, 29 positions stated twice; OP-6, nothing but a `collide.json` it reads only in the workflow;
OP-7, one note in `lanes/sys/RECORD.md` (T-0458); OP-8, three unpriced lines, the strict reading (T-0452, in review #583) and eight
rows cad must name or draw (T-0453); OP-9, no print plan. F4 is Tyler's. Order-point work sits in F1 tasks; do not re-create it.

## Tyler's input (verbatim in `human/REVIEW.md` section 0, items 7 to 9)

| | What he asked | Left to do |
| --- | --- | --- |
| O-1 to O-5 (2026-12-05) | Magnet walls, a screen, a top rail that works, lifelike parts, a wall that grows by 1 × 2 columns (ADR-0018, 0025, 0026, 0027) | All drawn, built in the guide and on the page. Left: the wire channels and plug pockets in the bases (T-0309, after B-006), the prop on the page (T-0334), rail snaps that bend (T-0333) |
| 2026-12-24 | A playground: use the machine in the browser with the real app (ADR-0030) | Built. Real cards, a filled start, Review, corrections and exports are merged; **a correction now survives a repeated misreading (T-0446).** Left: a pasted decklist (T-0438, which also holds the confirm in the playground's browser test), a session kept over a reload (T-0439), a power cut and an added column (T-0440) |

OP-7 reads the task IDs in the override table of `human/REVIEW.md` section 0: adding an ID there changes its count.
**Settled designs and built checks:** `sync/REFERENCE.md`, one bullet per area; the last bullet is these merges. Read only your lane's.

## Ready queue

| Lane | Ready (in review marked) |
| --- | --- |
| app | P3: T-0302, T-0306, T-0364, T-0383, T-0384, T-0388, T-0398, T-0425, T-0431, T-0447, T-0451, T-0454. **Never T-0306 and T-0451 together** |
| bom | T-0284 (also: 49 cable ties used, 28 in the register), T-0350 |
| cad | T-0453 (the last small parts for OP-4 and OP-8), T-0456, T-0316, T-0333. Waiting: T-0413 (`bench:B-002`), T-0309 (`bench:B-006`) |
| demo | T-0444, T-0438, T-0439, T-0440, T-0303, T-0334 |
| docs | T-0419, T-0442, T-0363, T-0449. Waiting: T-0414 (`bench:B-002`) |
| elec | T-0240 (**in review #585**), T-0300, **T-0459 (new: the cover sums for an N52 magnet)** |
| fw | T-0405, T-0329, T-0343, T-0356 |
| mech | T-0247 (**in review #586**), T-0372, T-0393 |
| qa | T-0452 (**P2, in review #583**), T-0321, T-0331, T-0355, T-0394 |
| sim | T-0326, T-0368, T-0381, T-0397, T-0420. Waiting: T-0404 (on T-0397), T-0335 (on T-0325) |
| sys | T-0250 (**in review #587**), **T-0457 (P2, new, after T-0250: a red scheduled run must reach the next session)**, **T-0458 (new: the note OP-7 is read against)** |
| vision | T-0315, T-0325, T-0455 |

`lock.py capacity` is the live view. Every lane holds two or more: **create no task until a lane drains.**
Proposals not yet tasks are the (proposed) lines in each lane's `INBOX.md`; read only your own lane's. Kept as proposals (C-2061):
25 s off a filing run (sim); a bench page for the first build (qa); each home switch's state in the twin's frames (sim); a tie's
head in cad's checks (three stand near the belt, the bins and the end cap); Mouser's price for S-057 and whether F-002 is still
used (bom); the directions found at the first build into `machine.cfg` (fw); the older app, docs and cad proposals of C-2006.

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-006 all `Status: requested`, no result in hand).
  **B-001 and B-002 are up to date with the design (T-0239):** B-002 has steps 49 to 55 and every new reading has a mark in
  `lanes/qa/thresholds.md`. Its six scripts have run only against stand-ins. cad owes the lift rig two places (P-008 for P-029, P-010
  for P-035) and fw `rig.cfg`; until then steps 53 and 54 say what to clamp. The rig lays the lift's cables in front of the chain.
- **Not to be printed yet:** P-028, the root block (after B-002 calipers the nut; changed again in T-0443, with P-029, P-034, P-035
  and the track motor mount). P-030, the cart bridge, only after B-002 step 45. `bin_tower_base` carries the X home stem and the
  cord's slot: no bench page prints it.
- **Tyler's 30 minutes (Q-008): on the twin's clock filing 100 cards onto both levels takes 30.4 min** (top level 25, bottom alone 34,
  an empty wall 33), all on `[assumed]` speeds B-002 measures (`lanes/qa/RECORD.md` decision 1; C-2055). His number stays the mark.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677). Tyler orders once, at
  the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what changed in the parts lists
  (this run: eight lines moved seller, four of them another make, 33 sellers to 27, −$22.72) and the unmet OP lines. A cad change to a
  bench print: read the page's `Status:` first.

## Cross-lane watch list

- **`release/guide/ASSEMBLY.md` has 25 chapters, 0 to 24. Renumbered by T-0424: chapters 14 (cables on the cart and the lift) and 15
  (the large chain) are new, so the old 14 to 22 are 16 to 24** (the input/output bin's bench chapter is 17, the upper level 18, the
  photo station 19; tables in `lanes/docs/findings/T-0424.md`, `T-0450.md`, and `T-0428.md` for the renumbering before). A task or
  finding written before 2026-12-25 that names a step may be stale; T-0240, T-0363, T-0414, T-0419 and T-0442 were amended. **Never
  run two tasks that edit the guide's steps at once: T-0419, T-0442, T-0363, T-0414.** `OPEN` marks stand at the pump (T-0413), the
  tubes and `W06` to `W08` (T-0414), the spare coil of motor cable (step 15.10, T-0456), how the large chain's crossbars open (bom),
  both home switches (T-0419, T-0442; taped on the beam meanwhile). ICD-02, ADR-0019 and S-059 say `USB_PWR` where the board prints
  `SW_USB` (T-0240). The release check's `[assumed]` tags are at 16 of 16 (T-0394).
- **`release/guide/SETUP.md`: chapter 4 is at STYLE.md's limit of 12 steps** (4.7 to 4.12 are the check of motors and switches,
  T-0448); T-0355 reads it cold. `USER_MANUAL.md` names a screen the app does not have and keeps three `OPEN`s (T-0449).
- **Scheduled runs nobody reads (T-0457):** `vision-index.yml` publishes an index release by itself on the 5th of each month; **its
  first real run is due 2027-01-05, 04:23 UTC.** The synthesizer after that date looks at it if T-0457 has not merged. A bad release
  reaches no machine by itself: the install takes its pin.
- **Faults in parts the one order buys, still open:** the pump's seat (T-0413); nothing holds the Pi's cord against a pull (cad,
  proposed); the spare motor cable has no drawn place (T-0456). The idler bearing bought is F623-2RS where cad and mech name F623ZZ:
  same size, seal drag `[assumed]`.
- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0247, T-0393. ICD-02: T-0240, T-0300. ICD-03:
  T-0405. ICD-04, ICD-05, `openapi.yaml`: see G2 above. `pickplace.py`, `jobs.py`, `serve.py`, `STATE_MACHINE.md`: T-0306, T-0364,
  T-0384, T-0398, T-0425, T-0431, T-0447, T-0451, T-0454 (`test_every_transition…` catches a badly merged table). `section_check.py`:
  T-0247, T-0372, T-0393. `cad/manifest.lock.json`, `demo/cad_positions.json`, `lanes/qa/supports.md`: T-0333, T-0453, T-0456 (CI's
  `cad-positions` is the proof of a good merge). `demo/components.json`: T-0453, T-0444. `release/firmware/`, `install.sh`: T-0356,
  T-0343. Bench pages and `thresholds.md`: T-0321, T-0331. `build_bom.py` and `bom.csv`: T-0284, T-0350 (run it after merging).
  `release_checks.py`, `order_point.py`: T-0452. `meta/lock.py`, `meta/PROTOCOL.md`: T-0250, T-0457. `simulation/e2e/`: T-0397,
  T-0404, T-0420. `demo/play/`, `software/app/web`: T-0438 to T-0440. `demo.yml`: T-0303 (merge `main` first).
- **Cross-lane couplings CI enforces:** `elec cables` reads the chains' ends, lengths and radii from cad and fails when a drawn part
  stands in the cables' way over the cart; a rename in cad fails `section_check.py` or `collide` by name; a changed calibration
  constant must change ICD-03 section 6 (b) in the same pull request; `board` holds the `order point` workflow's list to the script's;
  a pull request that changes a printed piece corrects the guide's parts table and ADR-0012 section 7; a new stop or warning in
  `install.sh` needs its row in `SETUP.md` (`guide pages`). An edit to `ACCEPTED`, or to `beam_root.z_home_switch()`, needs `python3
  demo/cad_sync.py`; **a new cad instance or blueprint component that is neither moved, standing nor in `NOT_SWEPT` fails `collide`
  (T-0222)**; `elec cables` holds the lift's cable way to cad at every height (T-0443); a reason in `demo/components.json` decides
  OP-8 by its first word. The playground's browser test runs a whole session against Pyodide's CDN; **its two tests on Scryfall's
  pictures skip when Scryfall does not answer (C-1977): read `demo`'s test line for "skipped".** The playground needs Scryfall's file
  host at run time.
- **The lift and the reach:** two rows of `section_check.py` sit within 0.1 N of their limit, and the remedy is not a looser row; the
  shaft rests 11.7 N against 10 N by two makers (C-1755); `LIFT_RUN_A` is typed (T-0372); a nut stands 1.77 mm from the air tube
  (C-1937). The reach's home switch's lever has 0.02 and 0.03 mm of margin on assumed errors (C-1942 to C-1945).
- **The cable chains:** the 7 × 7 mm mast chain holds the tube and ten wires at 5 % play where its maker asks 10 (C-1990). **The air
  under the deck over the track chain is 0.6 mm; its row was lowered from 1.0 to 0.5 (C-1992): a limit loosened to pass, accepted on
  the deck's sag.** Tightest gap 0.2 mm (mast loop to the end cap's top gusset). The page's cables pass through four drawn pieces, and
  on the lift through the top guide rail (T-0444).
- **The motors let go after 600 s by design (ADR-0027 Amendment 5):** between a stall and the next `HOME` nothing knows (T-0420).
- **Known limits in the service:** at 0.050 mm of touch noise a few interrupted moves still end silently wrong (C-1848). A misreading
  of a new kind can still lose a corrected card, and with the corrected card out a real copy of the misread printing is taken for it
  (T-0446). A power cut between the firmware's last offset and the catalog's write leaves a wall counted as calibrated (T-0426's
  finding). Open: T-0447 (a dig takes the other level's scratch pocket), T-0425 (an extra card checked out to the job's deck). The
  twin of `serve.py`, the playground and `sim e2e` start calibrated: a new-machine scenario clears `twin.offsets` first.
- **The service on a Pi:** nothing has run there; the install switches it on (C-1920) but it does not start until a person has checked
  motors and switches (`motors-checked`, T-0448). `CHECK_MOTOR` is the one move that runs with a cover open.
- **Checks that must be green** are listed in `meta/PROTOCOL.md`; merge on CI, never on local suites. **CI limits:** `cad / build` 35
  min, `collide` 15 (it takes 7 to 11), `demo.yml`'s `build` 35, `service` 10. A cancelled run: `rerun-failed-jobs`. `vision real`'s
  "Nothing was scored" is a cache miss: re-run it. Newest finished `demo` run on `main`: 51820674341 at d746154b, green.
- **Statements that exist more than once:** the wall count (firmware, service, twin); the lid's load, 0.45 kg, still 2 kg in ICD-01
  (T-0247); the lift screw's 182 mm in ADR-0003 and S-020; older figures in `lanes/bom/RECORD.md` (bom inbox); the travel lip's typed
  0.3.
- **`bookkeep.py since` and `human-input` return a synthesizer's own claim commit on its branch** (T-0250): use `git log origin/main
  --format='%h %s' | grep -m1 'Synthesizer run'` (this run: 208c7eac, #568) and check every commit since is a merge.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder rung 2). **Numbers:**
  next ADR-0031, B-007, task **T-0460**, call C-2062, **S-084**, **F-029**, RK-34; P-036 is named in ADR-0012: read its section 7
  before taking a P number. Take IDs last; check open PRs.

## Lane reports

All twelve at Proposed, none ticked. No headline changed; ADR-0023 (sys) gained Amendment 1. Status notes refreshed in nine lanes.
