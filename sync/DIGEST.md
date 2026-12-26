# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-26 about 07:00 UTC, run R-20261226-0603-synthesizer (#607).
**12 review notes folded in, all merges:** app T-0302; bom T-0284; cad T-0460; demo T-0303; docs T-0461; elec T-0240, T-0300; mech
T-0247, T-0464; qa T-0452; sys T-0250, T-0457. Workers and the reviewer created T-0460 to T-0468; this run created T-0469 (bom),
T-0470 (sys) and T-0471 (qa) and raised T-0453 to P2 (C-2106). **Human input: none since the last run** (`bookkeep.py human-input
--diff`, base c00ab82b). **Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record calls and keep going; G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-2105).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* `sim e2e` has no expected failure;
   `collide.py`'s `ACCEPTED` is empty and the sweep fails when a drawn part is left out. Left: "at one commit" is shown by the
   `order point` workflow at the commit that freezes the documents (run it then, not before).
2. *All six ICDs at Frozen.* All Draft. **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.**
   - ICD-06: **marked ready.** T-0325 may add one `settings` key.
   - ICD-02: **marked ready (T-0300, C-2083).** T-0309's channels are undrawn (values, not names or pins).
   - ICD-03: marked ready; the mark stands after T-0464's words in sections 1 and 4 (C-2107). **Do not freeze before T-0405**
     (fw: the `_CC.grip` row, section 6 (b)) **and T-0465** (cad: until then it states `HOME` today and as decided, side by side).
   - ICD-01: needs **T-0393** (mech) and **T-0465** (cad). **The machine as drawn has a fault (T-0464):** on the bottom level over the
     first pocket column the lift's home switch stands under position 7's open floor, so `HOME`'s first raise drives the beam into
     the bin above. Decided in ADR-0020 Amendment 1 (a 3.2 mm bridge across the opening, 1.0 mm lead-ins at the bin seams); not drawn.
   - ICD-04: no open decision, **but four paths have no route: T-0454** (app); T-0463 changes words in 2c. ICD-05: not yet marked
     by app. Tasks that touch them: T-0306, T-0383, T-0384, T-0398, T-0425, T-0431, T-0451, T-0463, T-0467.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of `main` (`python3
meta/order_point.py`: 1 met, 6 not met, 7 by hand). ADR-0023 Amendment 1 says how OP-6, OP-8 and OP-10 are read, and the script
reads OP-8 that way now (T-0452). What the script holds against each: OP-5, 29 positions stated twice; OP-6, nothing but a
`collide.json` it reads only in the workflow; OP-7, one note in `lanes/sys/RECORD.md` (T-0458); **OP-8, three unpriced lines
(T-0469, bom) and eight rows and 18 bought parts cad must name or draw (T-0453, P2)**; OP-9, no print plan. **T-0465 stands before
G3** (it changes two prints). F4 is Tyler's. Order-point work sits in F1 tasks; do not re-create it.

## Tyler's input (verbatim in `human/REVIEW.md` section 0, items 7 to 9)

| | What he asked | Left to do |
| --- | --- | --- |
| O-1 to O-5 (2026-12-05) | Magnet walls, a screen, a top rail that works, lifelike parts, a wall that grows by 1 × 2 columns (ADR-0018, 0025, 0026, 0027) | All drawn, built in the guide and on the page. Left: the wire channels and plug pockets in the bases (T-0309, after B-006), the prop on the page (T-0334), rail snaps that bend (T-0333) |
| 2026-12-24 | A playground: use the machine in the browser with the real app (ADR-0030) | Built. Left: a pasted decklist (T-0438, which also holds the confirm in the playground's browser test), a session kept over a reload (T-0439), a power cut and an added column (T-0440) |

OP-7 reads the task IDs in that section's override table. **Settled designs and built checks:** `sync/REFERENCE.md`; read only your lane's.

## Ready queue

| Lane | Ready (in review marked) |
| --- | --- |
| app | **T-0467 (P2, new: what to tell the person when `HOME` fails with the cart half out of the tower)**; P3: T-0306 (**in review #602**), T-0364, T-0383, T-0384, T-0388, T-0398, T-0425, T-0431, T-0447, T-0451, T-0454, T-0463. **Never together: T-0306 and T-0451; T-0467 and T-0463** |
| bom | **T-0469 (P2, new: the three unpriced lines, F-002, the plug lead's own page)**, T-0350 |
| cad | **T-0465 (P1: draw the bridge and the seam lead-ins)**, **T-0453 (P2 now)**, T-0316 (**in review #605**), T-0333, T-0456. Waiting: T-0413 (`bench:B-002`), T-0309 (`bench:B-006`) |
| demo | T-0334, T-0438, T-0439, T-0440, T-0444 |
| docs | T-0363, T-0419, T-0442, T-0449, T-0462. Waiting: T-0414 (`bench:B-002`) |
| elec | T-0459 (the lane's last open task) |
| fw | **T-0466 (P2, new: the power-cut model gets the places without a ceiling)**, T-0329, T-0343, T-0356, T-0405 |
| mech | T-0372, T-0393 |
| qa | **T-0471 (P2, new: TH-P16 against the room under a held card)**, T-0321 (**in review #606**), T-0331, T-0355, T-0394 |
| sim | T-0326, T-0368, T-0381, T-0397, T-0420. Waiting: T-0404 (on T-0397), T-0335 (on T-0325) |
| sys | T-0458, **T-0470 (new: the architecture's parts figures, the sweep's stated period)** |
| vision | **T-0468 (P2, new: the card still found with the bridge in the picture)**, T-0315 (**in review #603**), T-0325, T-0455 |

`lock.py capacity` is the live view. Every lane but elec holds two or more: **create no task until a lane drains.**
Proposals not yet tasks are the (proposed) lines in each lane's `INBOX.md`; read only your own lane's. Kept as proposals (C-2106,
C-2061): a bench page for the first build (qa; this run's inbox line lists what the notes would put on it); the `pictures` job on
`main` that times out (demo); a later firmware written over the USB cable (fw); the app saying when an offset is clipped at
`dz_max`; 25 s off a filing run and each home switch's state in the twin's frames (sim); Mouser's price for S-057 (bom).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-006 all `Status: requested`, no result in hand).
  B-001 and B-002 are up to date with the design (T-0239); B-002's loop wire is 10.95 m with the bridges (T-0284). Its six scripts
  have run only against stand-ins. cad owes the lift rig two places (P-008 for P-029, P-010 for P-035) and fw `rig.cfg`.
- **Not to be printed yet:** P-028 (after B-002 calipers the nut); P-030 (after B-002 step 45). **The input/output bin and the
  plain storage bin change with T-0465; `bin_lid_first`, `bin_tower_lid`, `bin_tower_stop` changed with T-0460.** B-005 and B-006 print bins and bases: read each page's `Status:`.
- **Tyler's 30 minutes (Q-008):** the twin files 100 cards onto both levels in 30.4 min on `[assumed]` speeds (C-2055). His number stays the mark.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677); he can then also
  require `validate task board` and `release checks`, never a path-filtered check (C-2071). Tyler orders once, at the order point.
  **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what changed in the parts lists (this run: two
  lines added, two bought in larger numbers, +$30.24) and the unmet OP lines.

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
- **`HOME` and the lift's ceiling (T-0464, ADR-0020 Amendment 1):** `lanes/mech/home_raise.py` runs in `cad.yml`. Until T-0465 the
  drawn wall has the fault at position 7. One place stays by decision (C-2102): the cart stopped half out of the tower on the
  bottom level; `HOME` fails after a push of 9 to 29 N and a person slides the cart in, **never with the tower's lid off on the top
  level** (T-0467). The 22 s of pushing and fw's power-cut model, which has a ceiling everywhere, are T-0466's.
- **Thin margins at the tower (T-0247, T-0460):** 0.03 mm of lever overtravel and 0.07 mm under a held card with the tower low,
  0.12 mm over the reach drive with it high, on `[assumed]` terms B-003 decides. TH-P16 passes 1.5 mm where 1.07 fits (T-0471).
- **Scheduled runs:** `capacity` prints `RED SCHEDULE` and the synthesizer acts (protocol step 9). `vision-index.yml`'s first real
  run is due 2027-01-05: the first synthesizer after it follows step 9's one-time sentence. The lock sweep runs about every 6.5 h.
- **Faults in parts the one order buys, still open:** the pump's seat (T-0413); nothing holds the Pi's cord against a pull (cad,
  proposed); no drawn place for the spare motor cable (T-0456); the idler bearing bought is F623-2RS where cad and mech name
  F623ZZ; S-084's price was read on a sister part's page; S-068 has no strand count (count on arrival, 26 or more).
- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0393, T-0465. ICD-03: T-0405, T-0466. ICD-04,
  ICD-05, `openapi.yaml`: see G2 above. `pickplace.py`, `jobs.py`, `serve.py`, `STATE_MACHINE.md`: T-0306, T-0364, T-0384, T-0398,
  T-0425, T-0431, T-0447, T-0451, T-0454 (`test_every_transition…` catches a badly merged table). The app's fault texts: T-0463,
  T-0467. `section_check.py`: T-0372, T-0393. `cad/manifest.lock.json`, `demo/cad_positions.json`, `lanes/qa/supports.md`: T-0465,
  T-0316, T-0333, T-0453, T-0456 (CI's `cad-positions` is the proof of a good merge). `demo/components.json`: T-0453, T-0444.
  `release/firmware/`, `install.sh`: T-0356, T-0343. Bench pages and `thresholds.md`: T-0321, T-0331, T-0471. `build_bom.py` and
  `bom.csv`: T-0350, T-0469 (run it after merging). `meta/lock.py`: T-0470. `simulation/e2e/`: T-0397, T-0404, T-0420. `demo/play/`,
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
  `main`. **CI limits:** `cad / build` 35 min, `collide` 15, `demo.yml`'s `build` 35, `service` 10. A cancelled run, `vision real`'s
  "Nothing was scored" (a cache miss) or `demo`'s `pictures` job timing out: `rerun-failed-jobs`. Newest finished `demo` run on
  `main`: 51899757551 at 3e56d27d, green.
- **Statements that exist more than once:** the wall count (firmware, service, twin); the tube's length (ADR-0027 section 4's 2,022
  mm, ICD-02's 2.0 m; T-0372); the architecture's parts total and 89 rows against the register's 91 (T-0470); `ZM` on the board
  against the label `W04 ZAM` (C-2065, T-0419); the lift screw's 182 mm in ADR-0003 and S-020 (T-0350).
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages site or some vendors; **CI can** (ladder rung 2). **Numbers:**
  next ADR-0031, B-007, task **T-0472**, call **C-2108**, **S-086**, **F-029**, RK-34; P-036 is named in ADR-0012: read its section 7
  before taking a P number. Take IDs last; check open PRs.

## Lane reports

All twelve at Proposed, none ticked; no headline changed (ADR-0020 gained Amendment 1). Status notes refreshed in ten lanes. elec has one task left; no lane is at "report ready for final review".
