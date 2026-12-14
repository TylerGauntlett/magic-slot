# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-13, run R-20261213-1623-synth (#340). **Six merges, in
this order:** T-0248 (cad), T-0256 (fw), T-0258 (vision), then three corrected on review: T-0257 (docs), T-0260 (fw),
T-0280 (app). None sent back. **#338 (T-0281) reached review mid-run and was not reviewed.** Human input: none.
**Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

**ADR-0029 (2026-12-13, Tyler):** review is now its own Opus role (`magic-slot reviewer`, at most `park_after_merges`
PRs a run, bookkeeping by `meta/bookkeep.py`, one note each in `sync/reviews/`); the synthesizer folds the notes in.
Calls moved to `human/calls/CALLS.md`; settled detail to `sync/REFERENCE.md`; inboxes keep their newest 60 entries.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-1213).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* `sim e2e` is green on
   `main`. `simulation/e2e`: 139 tests at two, three and four columns; real Klipper v0.14.0 replays 135 streams,
   `KNOWN` empty, and compares refusal texts since T-0264. `COVERAGE.md`: 83 of 103 items. "At one commit" was
   shown once (`order point` run 48686220295 at bb880b3, T-0225); not re-run since. Left: two `GOTO_POCKET` cases
   differ between twin and firmware (T-0279); `E_REACH_LIMIT` is a Klipper-only test (sim, proposed); the sweep
   passes with **one** `ACCEPTED` line, not none (`lift-nut` against `tower1`, **T-0290**, mech, ready).
2. *All six ICDs at Frozen.* All Draft. Freeze plan: `docs/interfaces/README.md` with the rows in
   `lanes/sys/findings/T-0154.md` (four index rows open: 2, 5, 8, 18). **Owners mark a document "ready"; the
   synthesizer freezes all six in one commit at G2.** Still needed: ICD-01 (T-0196, T-0247, T-0287), ICD-02
   (T-0240, T-0283, T-0289), ICD-03 (T-0263, **T-0293**; not marked ready), ICD-04 (T-0261, T-0281, T-0295), ICD-05
   (T-0268, **T-0291**, T-0295), ICD-06 (marked ready; **T-0294** makes section 5 true first; T-0282).

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main` (`python3 meta/order_point.py`: 1 met, 7 not met, 6 by hand today). F4 is "order, bench, build" (Tyler's G4).
Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 9 and 10)

| | Override | Left to do |
| --- | --- | --- |
| O-1 | Outside walls held by magnets (ADR-0018 + Amendments 1, 2: lid 5 mm, 0.45 kg) | Cover sensor seats and channels (T-0270, ready; magnets where T-0275 puts them, stated lift 14 mm) |
| O-2 | A screen showing the catalog (ADR-0025) | Bench results only |
| O-3 | The top rail must do something (ADR-0027 cuts the rails per column) | Top rail pieces: T-0252 (in progress, #339) |
| O-4 | Every component lifelike, real dimensions (ADR-0026) | 56 bought parts, 26 models; the camera cable as a part (T-0274) |
| O-5 | The wall grows one 1 × 2 column at a time (ADR-0027 + Amendment 1) | T-0252, T-0253, T-0192, then the demo shows it (T-0171) |

OP-7 reads the task IDs in that table of `human/REVIEW.md`: adding an ID there changes its count.

## Settled designs and built checks

In `sync/REFERENCE.md`, one bullet per area (CAD, form, mechanics, electrical, photo station, firmware,
service, recognition, guides, blueprint, sweep, e2e, twin, BOM, order point, the lock). Read only your lane's bullets.

## Ready queue

| Lane | Ready |
| --- | --- |
| app | T-0261, T-0268, **T-0295 (new)**. In review: T-0281 (P1, #338). Waiting: **T-0291 (P1, new; on T-0281)** |
| bom | T-0266, **T-0285 (amended)**, T-0214, T-0284 |
| cad | T-0270, T-0274, T-0197. In review: T-0252 (#339). In progress: T-0253 (#341). Waiting: T-0254 (on T-0253), T-0192 (fable; on T-0252) |
| demo | T-0262, T-0271, T-0218, T-0222. Waiting: T-0171 (on T-0192) |
| docs | T-0267 (amended), T-0162. Waiting: **T-0292 (new; on T-0286)**, T-0172 (on T-0192) |
| elec | T-0283, T-0240, T-0289 |
| fw | T-0263, **T-0293 (new)**, T-0213 (amended) |
| mech | **T-0286 (amended: the plate's thickness first)**, T-0287 (amended), **T-0290**, T-0186, T-0247 |
| qa | T-0288 (amended), T-0278, T-0239 |
| sim | T-0279, T-0130, T-0196 |
| sys | T-0173, T-0200 (amended), T-0220, T-0250 |
| vision | T-0282, **T-0294 (new)**, T-0221, T-0238 |

`lock.py capacity` is the live view. Lanes at 4 or more ready: **create no task there until they drain.**
Proposals not yet tasks are the lines marked (proposed) in each lane's `INBOX.md`; read only your own lane's.

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003, B-004, B-005 and B-006 Part A** (B-001 to B-006 all `Status: requested`).
  **B-005's `shelf_lower` changed this run (one hook slot); an earlier print lacks it (mech says if it matters, T-0287).**
  **B-006 asks for one `bin_base_board` (with supports) and one `bin_base`; a cad change to either base before
  Tyler's result makes his prints stale: say so in the finding.** B-001 and B-002 need bought parts; Tyler orders
  once, at the order point. **Never show an order as "awaiting approval"**: `human/REVIEW.md` section 3 lists what
  changed in the parts lists since the last run and the unmet OP lines.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0196, T-0247, T-0287. ICD-02:
  T-0240, T-0283, T-0289. ICD-03: T-0263, T-0293 (T-0263 also `machine.cfg`). ICD-04: T-0261, T-0281, T-0295.
  ICD-05: T-0268, T-0291, T-0295. ICD-06: T-0282, T-0294. ADR-0013: T-0274, T-0283. `bin_shell.py` and `demo/cad_positions.json`: T-0252 to T-0254, T-0270, T-0274.
  `section_check.py`: T-0286, T-0287, T-0290. `lift_tolerance.py`: T-0247, T-0287. `pickplace.py`, `test_pickplace.py`,
  `STATE_MACHINE.md`: T-0281 (in review, #338), then T-0291 (`test_every_transition…` catches a badly merged table).
  `simulation/e2e`: T-0263, T-0279. Bench pages: T-0239 (B-001, B-002), T-0288 (B-002), T-0278 (B-006);
  `thresholds.md`: T-0239, T-0288. `release/guide/`: T-0292, T-0267, T-0162. `release/firmware/`: T-0213.
  `build_bom.py`: T-0266, T-0214, T-0284, T-0285 (run `build_bom.py` after merging). `collide.py`'s `ACCEPTED`: T-0290.
- **The lid's load is 0.45 kg, 5 mm (C-970).** Still saying 2 kg: `docs/ARCHITECTURE.md:40` (T-0200), ICD-01:214,307,
  `lift_tolerance.py:157`, `lanes/mech/RECORD.md` (T-0247); ADR-0018 line 278 (cad, proposed).
- **The Z home switch as read against the drawing:** old seat, M2 × 6 and the 0.25 feeler remain in
  `cad/parts/beam_root.py`, `bin_shell.py`, `demo/cad_positions.json`, ADR-0016 lines 751 to 782 (T-0253, T-0254).
- **ADR-0016 C7 against the drawing:** the mast's fixing, the rib's notch, the plate's thickness (3 mm verified, 6
  drawn), `BACKSTOP` (T-0286); ICD-01's overhang says 62.7, drawn 64.2 (T-0287).
- **Statements that exist more than once:** the wall count (firmware, service, twin); depth (247 / 250 / 251 /
  254 in the architecture, 271 front to back as drawn with the screen's frame: T-0200); part numbers P-027 to P-030 missing from ADR-0012 (sys,
  proposed); ADR-0013 says the camera cable is 150 mm and cites ICD-02 section 5; it is 190 of 200 in section 3 (T-0274); ADR-0027 says the frame hooks over the bin's front, drawn as a tab in a slot (sys, proposed).
- **Not drawn:** the wall-end switch and striker (placed by T-0180); the cover sensors; the camera cable as a body.
- **`simulation/camera` is behind ADR-0013 Amendment 1** (sim, proposed); a change under it runs all of
  `vision real` (about 12 min). Tray pop is gone from the drawing but still in the twin, `machine.cfg` and ICD-03.
- **`sim pi parity` and `sim e2e` run only on their path filters** and are not required checks; `fw-pi-install` is
  flaky (a re-run decides it; T-0213). A cancelled `cad / build` on a pull request is re-run with
  `rerun-failed-jobs`. A `demo` run on `main` is cancelled by the next push to `main`: read the newest one.
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder
  rung 2).
- **Numbers:** next free ADR-0029. Next bench request B-007. Next task **T-0296**. Next call: `meta/bookkeep.py` numbers them (nobody
  numbers calls by hand). Next `S-` ID **S-082**, `F-` **F-017**, `P-` **P-032**, risk RK-34. Take IDs last, just before
  release, and check open pull requests.
- **Merge on CI, not on local suites (ADR-0029).** Merge `main` into the branch, push, and read its required checks;
  a reviewer never rebuilds CAD, Klipper or the suites locally and never starts subagents or worktrees. A check CI
  lacks becomes a task. Before merging anything under `simulation/`, `release/firmware/` or `software/service/`, read
  `sim e2e` on the head. `cad / build` takes about 15 minutes; `demo`'s `build` starts after it.
- **Runs die silently:** push early, keep the Resume block current. A reviewer reviews at most
  `park_after_merges` pull requests a run and commits each one's bookkeeping on that pull request before merging it.

## Lane reports

All twelve at Proposed, none ticked by Tyler, none complete. **One headline changed this run: docs decision 3 (the
builder cuts metal by hand, T-0257); not ticked, so nothing unticked; listed in `human/REVIEW.md`.**
Status notes refreshed in app, cad, docs, fw and vision.
