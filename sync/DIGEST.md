# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-25 about 00:30 UTC, run R-20261224-2343-synthesizer (#548).
**12 review notes folded in, all merges:** app T-0395, T-0407; bom T-0410; cad T-0412, T-0415, T-0418; docs T-0409, T-0416; elec T-0422;
mech T-0417; qa T-0411; sim T-0421. Two human-assist sessions merged too: ADR-0030, the playground (#539), and its follow-ups as tasks
(#544). The reviewer and human-assist created T-0426 to T-0444; this run created none and amended T-0424 and T-0284 (C-1951).
**Human input: Tyler's request of 2026-12-24 for a playground, already recorded and built by human-assist; nothing else.**
**Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-1949).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* **`sim e2e` holds 15 strict expected
   failures again (T-0421): the service decides where a card is by one touch. T-0430 (app, in progress #546) mends it; not met until
   it merges.** `collide.py`'s `ACCEPTED` is empty; `twin.FIRMWARE_ONLY_ERRORS` is empty. Then "at one commit" is shown by the
   `order point` workflow at the commit declared.
2. *All six ICDs at Frozen.* All Draft. **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.**
   - ICD-06: **marked ready, nothing on its list.** T-0325 may add one `settings` key. `air.json` (T-0395) is a file, not a folder
     of its table: no conflict.
   - ICD-03: marked ready, **but do not freeze before T-0405** (fw): section 2 lacks the `_CC.grip` row the service reads (T-0395),
     and section 6 (b) says "pockets empty".
   - ICD-01: needs **T-0196** (sim) and **T-0247** (mech; also section 5's 64.2 mm, now 66.0); T-0393 corrects the X home row.
     T-0417 and T-0418 are off its list: both home switches are placed.
   - ICD-02: needs **T-0240**, **T-0300** and **T-0443** (cad: what holds the cables changes its "What holds it" column; the freeze
     waits for it, C-1950). T-0417 and T-0422 are off its list.
   - ICD-04, ICD-05: no open decision; the app lane marks them ready when the HTTP surface stops growing. Open tasks that touch
     them: T-0302, T-0306, T-0383, T-0384, T-0398, T-0425, T-0426, T-0430 (ICD-05 3.6), T-0431, T-0441.
   - Freeze plan `docs/interfaces/README.md`: no conflict row open (T-0371); rows 3 and 9 keep a remainder.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of `main`
(`python3 meta/order_point.py`: 1 met, 6 not met, 7 by hand today). F4 is "order, bench, build" (Tyler's G4). Order-point work sits
in F1 tasks; do not re-phase or re-create it. **OP-10: `MISSING_ON_A_PI` is empty (T-0395); the line now rests on the three
install workflows at the commit.**

## Tyler's input (verbatim in `human/REVIEW.md` section 0, items 8 to 10)

| | What he asked | Left to do |
| --- | --- | --- |
| O-1 to O-5 (2026-12-05) | Magnet walls, a screen, a top rail that works, lifelike parts, a wall that grows by 1 × 2 columns (ADR-0018, 0025, 0026, 0027) | All drawn, built in the guide and on the page. Left: the wire channels and plug pockets in the bases (T-0309, after B-006), the prop on the page (T-0334), rail snaps that bend (T-0333) |
| 2026-12-24 | A playground: use the machine in the browser with the real app (ADR-0030) | Built: `demo/play/`, `software/app/web`. Left: real cards (**T-0436, P1**, in progress #549), a filled machine (T-0437), a pasted decklist (T-0438), a session kept over a reload (T-0439), a power cut and an added column (T-0440), what the app's screens cannot get yet (T-0441, app) |

OP-7 reads the task IDs in the override table of `human/REVIEW.md` section 0: adding an ID there changes its count.
**Settled designs and built checks:** `sync/REFERENCE.md`, one bullet per area; the last bullet is these merges. Read only your lane's.

## Ready queue

| Lane | Ready (in progress or in review marked) |
| --- | --- |
| app | T-0430 (**in progress #546**), T-0426 (**in review #543**), **T-0441 (P2)**; P3: T-0302, T-0306, T-0364, T-0383, T-0384, T-0388, T-0398, T-0425. Waiting: T-0431 (on T-0430) |
| bom | T-0423 (**in review #541**), T-0214, T-0284, T-0350 |
| cad | **T-0443 (P2)**, T-0197, T-0316, T-0333. Waiting: T-0413 (`bench:B-002`), T-0309 (`bench:B-006`) |
| demo | T-0436 (**P1, in progress #549**), **T-0437 (P2)**, T-0218, T-0222, T-0303, T-0334, T-0440, T-0444. Waiting: T-0438 (on T-0436), T-0439 (on T-0437) |
| docs | T-0427 (**in progress #547**), **T-0428, T-0429 (P2)**, T-0363, T-0419, T-0442. Waiting: **T-0424 (P2, on T-0423)**, T-0414 (`bench:B-002`) |
| elec | T-0240, T-0300 |
| fw | T-0329, T-0343, T-0356, T-0405 |
| mech | T-0247, T-0372, T-0393 |
| qa | T-0239, T-0321, T-0331, T-0355, T-0394 |
| sim | T-0196, T-0326, T-0368, T-0381, T-0397, T-0420. Waiting: T-0404 (on T-0397), T-0335 (on T-0325) |
| sys | T-0200, T-0220, T-0250 |
| vision | T-0221, T-0238, T-0315, T-0325 |

`lock.py capacity` is the live view. Every lane holds two or more: **create no task until a lane drains.**
Proposals not yet tasks are the (proposed) lines in each lane's `INBOX.md`; read only your own lane's. Kept as proposals (C-1951,
C-1903): a `HOME` every so many moves (app, after T-0420 names the number), shutting the Pi down from the app, stored camera
settings with the setup screen, the `service_inflight` column (C-1888), moving the error classes out of `simulation/twin` (C-1852),
photos in Review, backup and restore, the guide's new pictures (demo), three-sample touches (C-1848), `gpiozero` in `sim pi parity`,
a line in guide chapter 12 that the luggage scale's way is first compared with the note on the machine (T-0411).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-006 all `Status: requested`, no result in hand).
  B-006 Part A prints `bin_base` and `bin_base_board`: T-0412 moved two floor holes in the board base; the page says an earlier
  print still serves. B-002 grew by steps 46 to 48 (the belt, T-0411). Its prints: `pick_head` and `pick_head_mount` (the mount
  twice) from one build after **T-0417**; one bay of `bin_shell_io` from a build after **T-0415**. B-002's text is behind in the
  rows T-0239 holds (5.8 kg, step 45, the nut's caliper check, the mast loop, the driver's name, a `TH-` row for "held", the control
  board's thickness and the Pi supply's plug and cord).
- **Not to be printed yet:** P-028, the root block (after B-002 calipers the nut; it changed twice today, T-0417 and T-0418, and
  nobody has printed it). P-030, the cart bridge, only after B-002 step 45. `bin_tower_base` carries the X home stem and the cord's
  slot: no bench page prints it.
- Tyler orders once, at the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what
  changed in the parts lists (this run: F-028 added, +$5.89) and the unmet OP lines. A cad change to a bench print: read the page's
  `Status:` first.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **`release/guide/ASSEMBLY.md` has 23 chapters, 0 to 22, and 83 printed pieces.** Chapter 12 was renumbered by T-0409 and is at
  STYLE.md's limit of 12 steps; chapter 5 too (table in `lanes/docs/findings/T-0409.md`; older tables in `T-0375.md`, `T-0378.md`,
  `T-0385.md`). A task or finding written before that names a step may be stale. **Never run two tasks that add chapters at once:
  T-0427 (in progress), T-0428, T-0419, T-0442, T-0424 and T-0363 all touch it.** **Chapter 0's cut lengths for `W11` to `W13` and
  `W23`, and "eight" pieces of S-068, are wrong until T-0424: three pairs would be cut too short.** `OPEN` marks stand at the board
  tray and pump (T-0427, T-0413), the tubes and `W06` to `W08` (T-0414), the chain (T-0424), chapter 21 (T-0419). ICD-02, ADR-0019
  and S-059 say `USB_PWR` where the board prints `SW_USB` (T-0240). The release check's `[assumed]` tags are at 16 of 16 (T-0394).
- **Faults in parts the one order buys, still open:** **S-039, the cable chain as registered, has closed links and does not fit the
  mast loop (T-0423, in review; read it against T-0422's note that the 7 × 7 mm chain is full)**; three of the five stretches of
  cable over the cart, and the wires on the lift, are held by nothing, one under the reach motor at the lift's lowest (T-0443); the
  pump's seat (T-0413). Mended in these merges: both home switches (T-0417, T-0418), the board tray and cord slot (T-0412), the
  tray wires' way out (T-0415), the idlers' shim (T-0410), the cable lengths (T-0422).
- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0196, T-0247, T-0393. ICD-02: T-0240,
  T-0300, T-0443. ICD-03: T-0405. ICD-04, ICD-05, `openapi.yaml`: see G2 above. `pickplace.py`, `jobs.py`, `serve.py`,
  `STATE_MACHINE.md`: T-0306, T-0364, T-0384, T-0398, T-0425, T-0426, T-0430, T-0431 (`test_every_transition…` catches a badly
  merged table). `section_check.py`: T-0247, T-0372, T-0393. `cad/parts/beam_root.py`, `cad/manifest.lock.json`,
  `demo/cad_positions.json`, `lanes/qa/supports.md`: T-0443, T-0333 (after merging `main`, `cad/build.py` prints the measured
  entries when the lock differs: no local build needed). `release/firmware/`: T-0356, T-0343. Bench pages and `thresholds.md`:
  T-0239, T-0321, T-0331. `build_bom.py` and `bom.csv`: T-0423, T-0214, T-0284, T-0350 (run it after merging).
  `simulation/e2e/`: T-0397, T-0404, T-0420, T-0430. `demo/play/`, `software/app/web`: T-0436 to T-0441. `demo.yml`: T-0303.
- **Cross-lane couplings CI enforces:** `elec cables` reads the chains' ends, lengths and radii from cad and fails when a drawn
  part stands in the cables' way over the cart (T-0422); a rename in cad fails `section_check.py` or `collide` by name;
  `bin_shell.screw_faults()` reads the base screws from a typed list (a new base screw is added by hand); a changed calibration
  constant must change ICD-03 section 6 (b) in the same pull request; `board` holds the `order point` workflow's list to the
  script's; a pull request that changes a printed piece corrects the guide's parts table and ADR-0012 section 7. An edit to
  `ACCEPTED` needs `python3 demo/cad_sync.py`. The playground's browser test runs a whole session against Pyodide's CDN.
- **The lift:** two rows of `section_check.py` sit within 0.1 N of their limit, and the remedy is not a looser row. The shaft rests
  11.7 N against 10 N by two makers (C-1755). `LIFT_RUN_A` is typed, not read (T-0372). ADR-0003 line 215 and S-020 say 182 mm. A
  nut stands 1.77 mm from the air tube, accepted (C-1937). Whether the lift stays where a hand leaves it (B-002 step 19) decides
  whether one person can set its home switch.
- **The reach:** at a stall the clamp holds 1.7 times on `[assumed]` friction (B-002 steps 46 to 48); 16 N rests on another maker's
  motor (C-1856). The home switch's lever has 0.02 and 0.03 mm of margin on assumed errors (C-1942 to C-1945): read at the build.
- **The cable chains:** the 7 × 7 mm chain holds the tube and ten wires at 5 % play where its maker asks 10 (C-1946). Tightest gap
  0.2 mm (mast loop to the end cap's top gusset); pitch and end holes `[assumed]`, all four ends held by cable ties (C-1891). The
  page's cables pass through four drawn pieces (T-0444).
- **The motors let go after 600 s by design (ADR-0027 Amendment 5):** between a stall and the next `HOME` nothing knows (T-0420).
- **Known limits in the service:** **one touch decides where a card is, in recovery and in the check of an ordinary double: two
  touches off in opposite ways leave a wrong catalog with no pocket in doubt (T-0430; how often hangs on B-002 step 11's touch
  noise).** TH-H2's middle band assumes three-sample touches the service does not send (C-1848). A new machine's columns are `ready`
  with no calibration on record (T-0426). An extra card stays checked out to the job's deck if the tray is emptied first (T-0425);
  one card taken from a reject pile of three or more can go unnoticed (TH-Y3 `[assumed]`). New `Status`, `Job` or `AttentionItem`
  fields keep clocks and ages out (T-0376).
- **The service on a Pi:** nothing has run there. The install switches the service on (C-1920); the setup guide has no step that
  runs it (T-0429). The demo page is under 3.0 MB; a new piece of the add-on or the cap must be named in `demo/grow.json`.
- **Checks that must be green** are listed in `meta/PROTOCOL.md`; merge on CI, never on local suites. **CI limits:** `cad / build`
  35 min, `collide` 15, `demo.yml`'s `build` 20, `service` 10. A cancelled run: `rerun-failed-jobs`. Publish runs on `main` are no
  longer cancelled by the next push (#544); the newest finished `demo` run this run: 51683248201 at 888c2b1a, green.
- **Statements that exist more than once:** the wall count (firmware, service, twin); the architecture's depth, cost and command
  count (T-0200); ADR-0008's eleven commands (T-0220); the lid's load, 0.45 kg, still 2 kg in the architecture and ICD-01
  (T-0247); F-008 says "drawn as button heads" (bom inbox); `oracle_id` is `name:<name>` (ICD-05 3.1).
- **`bookkeep.py since` and `human-input` still return a synthesizer's own claim commit on its branch** (T-0250; again this run):
  `git log origin/main --format='%h %s' | grep -m1 'Synthesizer run'` (this run: 3cb288ae, #527); check every commit since is a merge.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder rung 2).
  **Numbers:** next ADR-0031, B-007, task **T-0445**, call C-1952, **S-083**, **F-029**, **P-036**, RK-34. Take IDs last; check open PRs.

## Lane reports

All twelve at Proposed, none ticked, none complete. **Headline added: the playground (demo decision 6; the app exists, in app's status
note), ADR-0030, from Tyler's request.** Status notes refreshed in app, bom, cad, demo, docs, elec, mech, qa and sim.
