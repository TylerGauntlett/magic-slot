# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-24 about 15:30 UTC, run R-20261224-1449-synthesizer (#527).
**12 review notes folded in, all merges:** app T-0386, T-0390, T-0402, T-0403; cad T-0392, T-0406, T-0408; docs T-0301, T-0399 (partly
met); elec T-0400; mech T-0391; vision T-0396. The reviewer created T-0407 to T-0425; this run created none (C-1903). Human input: none.
**Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

**ADR-0029:** the reviewer leaves one note per merge in `sync/reviews/` and `meta/bookkeep.py` does the bookkeeping; calls live in
`human/calls/CALLS.md`, settled detail in `sync/REFERENCE.md`. **From 12 waiting notes the synthesizer runs before more reviews (T-0401).**

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-1902).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* **`sim e2e` has no expected failure left
   (T-0402 merged; 187 of 187 in `COVERAGE.md`).** `collide.py`'s `ACCEPTED` is **empty**, the cable chains included (T-0406).
   `twin.FIRMWARE_ONLY_ERRORS` is empty. Left: "at one commit" must be shown by the `order point` workflow at the commit declared.
2. *All six ICDs at Frozen.* All Draft. **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.**
   - ICD-03: **marked ready**; T-0390 changed text only. **T-0405** corrects section 6 (b)'s "pockets empty".
   - ICD-06: **marked ready, nothing on its list** (T-0396: state text only). T-0325 may add one `settings` key.
   - ICD-01: needs **T-0196** (sim), **T-0247** (mech; also section 5's 64.2 mm, now 66.0), **T-0417** (mech: the reach's home
     switch) and **T-0418** (cad: the lift's home switch, P-028); T-0393 corrects the X home row. Its pocket table is now
     `ICD-01-wall.json` (T-0386): a changed number is an edit in the file and in the text.
   - ICD-02: needs **T-0240**, **T-0300**, **T-0417** and **T-0422** (the cable loops as drawn). T-0400 is off its list.
   - ICD-04, ICD-05: no open decision; T-0390, T-0402 and T-0403 are off their lists. The app lane marks them ready when the HTTP
     surface stops growing; open tasks that still touch them: T-0302, T-0306, T-0383, T-0384, T-0398, T-0407, T-0425.
   - Freeze plan `docs/interfaces/README.md`: no conflict row open (T-0371); rows 3 and 9 keep a remainder.

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of `main`
(`python3 meta/order_point.py`: 1 met, 7 not met, 6 by hand today). F4 is "order, bench, build" (Tyler's G4). Order-point work sits
in F1 tasks; do not re-phase or re-create it. **OP-10: `MISSING_ON_A_PI` names one part, the Pi's inputs. It waits on T-0407
(in review #524), then T-0395**, which also passes the camera in `build` and shows `--hardware pi` start.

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

In `sync/REFERENCE.md`, one bullet per area; the last bullet lists what these 12 merges settled. Read only your lane's bullets.

## Ready queue

| Lane | Ready (in review marked) |
| --- | --- |
| app | T-0407 (**in review #524**); P3: T-0302, T-0306, T-0364, T-0383, T-0384, T-0388, T-0398, T-0425. Waiting: T-0395 (on T-0407) |
| bom | T-0410 (**in review #521**), **T-0423 (P2)**, T-0214, T-0284, T-0350 |
| cad | T-0412 (**in review #523**), **T-0415, T-0418 (P2)**, T-0197, T-0316, T-0333. Waiting: T-0413 (`bench:B-002`), T-0309 (`bench:B-006`) |
| demo | T-0218, T-0222, T-0303, T-0334 |
| docs | T-0416 (**in review #525**), T-0363. Waiting: T-0409 (on T-0410), T-0419 (on T-0418), T-0424 (on T-0422, T-0423), T-0414 (`bench:B-002`) |
| elec | **T-0422 (P2)**, T-0240, T-0300 |
| fw | T-0329, T-0343, T-0356, T-0405 |
| mech | **T-0417 (P2)**, T-0247, T-0372, T-0393 |
| qa | **T-0411 (P2)**, T-0239, T-0321, T-0331, T-0355, T-0394 |
| sim | **T-0421 (P2)**, T-0196, T-0326, T-0368, T-0381, T-0397, T-0420. Waiting: T-0404 (on T-0397), T-0335 (on T-0325) |
| sys | T-0200, T-0220, T-0250 |
| vision | T-0221, T-0238, T-0315, T-0325 |

`lock.py capacity` is the live view. Every lane holds two or more: **create no task until a lane drains.** Before the order point
by the notes: T-0412, T-0415, T-0417, T-0418 (prints or homing), T-0422, T-0423.
Proposals not yet tasks are the (proposed) lines in each lane's `INBOX.md`; read only your own lane's. Kept as proposals (C-1903,
C-1849): a `HOME` every so many moves (app, after T-0420 names the number), shutting the Pi down from the app, stored camera
settings with the setup screen, the `service_inflight` column for a height across a power cut (C-1888; before ICD-05 is marked ready
or as an amendment), moving the error classes out of `simulation/twin` (C-1852), photos in Review, the app shell that reads
`/events`, backup and restore, the guide's new pictures (demo), three-sample touches (C-1848), and the last digest's list.

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-006 all `Status: requested`, no result in hand).
  B-006 Part A prints `bin_base` and `bin_base_board`; **T-0412 (in review #523) changes the board base's tray fixing and cord slot,
  so its page may change when that merges.** B-002's prints `pick_head` and `pick_head_mount` changed (T-0392, T-0408): both from
  one build after T-0408. B-002's text is behind in rows T-0239 holds (5.8 kg, step 45, the nut's caliper check, the mast loop).
- **Not to be printed yet:** P-028, the root block (after B-002 calipers the nut; T-0418 changes it too). P-030, the cart bridge,
  only after B-002 step 45. `bin_tower_base` carries the X home stem: no bench page prints it.
- Tyler orders once, at the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what
  changed in the parts lists (this run: nothing) and the unmet OP lines. A cad change to a bench print: read the page's `Status:` first.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **`release/guide/ASSEMBLY.md` has 23 chapters, 0 to 22** (chapter 4 mounts the electronics, 21 sets the lift stop; old steps 15.5
  and 15.6 are 15.6 and 15.7). A task or finding written before T-0301 merged that names a chapter or step may be stale; the tables
  are in `lanes/docs/findings/T-0375.md`, `T-0378.md`, `T-0385.md`. **Never run two tasks that add chapters at once: T-0416 (in
  review), T-0363, T-0409, T-0419 and T-0424 all touch it.** `OPEN` marks stand at the board tray and pump (T-0412, T-0413), the
  tubes and `W06` to `W08` (T-0414), the chain (T-0424), chapter 21 (T-0418, T-0419). The belt's and beam's steps are wrong until
  T-0409. The release check's `[assumed]` tags are at 16 of 16 (T-0394).
- **Faults in parts the one order buys, still open:** the lift's home switch cannot be screwed on or set (T-0418); the reach's home
  switch has no seat (T-0417); the board tray's screws and the Pi cord's slot (T-0412), the pump's seat (T-0413); no way out for the
  tray wires (T-0415); **S-039, the cable chain as registered, has closed links and does not fit the mast loop (T-0423)**. Mended:
  the belt's tension, clamp and screws (T-0391, T-0392, T-0408; the shim is #521), the chains' drawing (T-0406), the wiring (T-0400).
- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0196, T-0247, T-0393, T-0417, T-0418.
  ICD-02: T-0240, T-0300, T-0417, T-0422. ICD-03: T-0405. ICD-04, ICD-05, `openapi.yaml`: T-0302, T-0306, T-0383, T-0384, T-0398,
  T-0407, T-0425. `pickplace.py`, `jobs.py`, `serve.py`, `STATE_MACHINE.md`: T-0306, T-0364, T-0384, T-0398, T-0425
  (`test_every_transition…` catches a badly merged table). `hardware.py`: T-0407, T-0395. `section_check.py`: T-0247, T-0372,
  T-0393, T-0417. `cad/parts/beam_root.py`, `cad/manifest.lock.json`, `demo/cad_positions.json`, `lanes/qa/supports.md`: T-0412,
  T-0415, T-0418, T-0333 (regenerate after merging `main`). `release/firmware/`: T-0356, T-0343. Bench pages and `thresholds.md`:
  T-0239, T-0321, T-0331, T-0411. `build_bom.py` and `bom.csv`: T-0410, T-0423, T-0214, T-0284, T-0350 (run it after merging).
  `simulation/e2e/`: T-0397, T-0404, T-0420, T-0421. `cable_runs.py`: T-0422. `demo.yml`: T-0303. `cad.yml`: T-0316.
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
- **The reach belt:** at a stall the clamp holds 1.7 times, under the 2 asked for standing tension (the row's limit is 1.2);
  friction 0.2 and 10 MPa under the nuts are `[assumed]` (T-0411); 16 N at most rests on another maker's motor (C-1856).
- **The cable chains:** tightest gap 0.2 mm (mast loop to the end cap's top gusset, at the hard stop, on a chain outline from
  another seller's page); pitch and end holes `[assumed]`, all four ends held by cable ties (C-1891). Next free print number P-036.
- **The motors let go after 600 s by design (ADR-0027 Amendment 5).** The service reads `track_slips` after every `HOME` (T-0390);
  between a stall and the next `HOME` nothing knows, so a long job can file cards beside their pockets (T-0420 counts them).
- **Known limits in the service:** 2 silently wrong pockets in 25,440 filings on the twin at 0.050 mm touch noise `[computed from
  assumed]`, from a script that was not kept (T-0403); 3 of 234 one-card interruptions failed for a reason nobody looked into
  (T-0421); an extra card stays checked out to the job's deck if the tray is emptied first (T-0425); one card taken from a reject
  pile of three or more can go unnoticed (TH-Y3 `[assumed]`, B-002). **TH-H2's middle band assumes three-sample touches the service
  does not send (C-1848).** New `Status`, `Job` or `AttentionItem` fields keep clocks and ages out, or every look sends an event
  (T-0376).
- **Trays put back off their seat (TH-Y3, ±0.5 mm `[assumed]`)** set figures in the service; B-002 decides (C-1603, C-1658 stand).
- **The service on a Pi:** nothing has run there; the unit is installed switched off. The real client's wall is three columns
  wide whatever the machine counts (T-0407, in review). A Pi whose camera is missing still starts; the first picture says why.
- **The demo page** is under 3.0 MB. **A new piece of the add-on or the cap must be named in `demo/grow.json`** (`demo/build.py --check`).
- **Checks that must be green** are listed in `meta/PROTOCOL.md`; merge on CI, never on local suites. **CI limits:** `cad / build`
  35 min, `collide` 15, `demo.yml`'s `build` 20, `service` 10. A cancelled run: `rerun-failed-jobs`. A `demo` run on `main` is
  cancelled by the next push to `main`: read the newest finished one.
- **Statements that exist more than once:** the wall count (firmware, service, twin); depth and the command count in the
  architecture (T-0200); ADR-0008's eleven commands, `MoonrakerMotion` "not written" and one tray wire (T-0220, amended); the mast
  cap as P-012 in ADR-0016 Amendment 2 (T-0372, amended); the lid's load, 0.45 kg (C-970), still 2 kg in the architecture (T-0200) and ICD-01 (T-0247); `oracle_id` is `name:<name>` (ICD-05 3.1).
- **`bookkeep.py since` and `human-input` still return a synthesizer's own claim commit on its branch** (T-0250; again this run):
  `git log origin/main --format='%h %s' | grep -m1 'Synthesizer run'` (this run: dde778f8, #508); check every commit since is a merge.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder rung 2).
  **Numbers:** next ADR-0030, B-007, task **T-0426**, call C-1904, **S-083**, **F-028**, **P-036**, RK-34. Take IDs last; check open PRs.

## Lane reports

All twelve at Proposed, none ticked, none complete. No headline changed in these 12 merges. Status notes refreshed in app, cad, docs,
elec, mech and vision. ADR-0016's corridor table and ICD-02 section 4 are behind the drawn cable loops until T-0422.
