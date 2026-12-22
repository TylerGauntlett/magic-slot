# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-22 about 11:30 UTC, run R-20261222-1112-synthesizer (#378).
**Seven review notes folded in, all merges:** T-0270 (cad, the rework, partly met), T-0274 (cad), T-0171 (demo), T-0278 and
T-0307 (qa), T-0279 (sim), T-0282 (vision). The reviewer created T-0308 to T-0316; this run T-0317. Human input: none.
**Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

**ADR-0029 (2026-12-13, Tyler):** review is its own Opus role (`magic-slot reviewer`, at most `park_after_merges`
PRs a run, bookkeeping by `meta/bookkeep.py`, one note each in `sync/reviews/`); the synthesizer folds the notes in.
Calls live in `human/calls/CALLS.md`; settled detail in `sync/REFERENCE.md`; inboxes keep their newest 60 entries.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-1467).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* `sim e2e` is green on
   `main` (run 51037071019 at af49e6e, with T-0279 and T-0282 in). Real Klipper v0.14.0 replays every stream with one
   config at 2, 3 and 4 columns (T-0263); `KNOWN` empty; the two `GOTO_POCKET` cases and the `ruled` test are closed
   (T-0279). "At one commit" was shown once (`order point` run 48686220295 at bb880b3, T-0225); not re-run since.
   Left: `E_REACH_LIMIT` is a Klipper-only test (sim, proposed); the sweep passes with **one** `ACCEPTED` line, not
   none (`lift-nut` against `tower1`, T-0290).
2. *All six ICDs at Frozen.* All Draft. Freeze plan: `docs/interfaces/README.md` with the rows in
   `lanes/sys/findings/T-0154.md` (four index rows open: 2, 5, 8, 18; ICD-04's rows 3 and 6 can close, T-0220,
   amended). **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.** Still needed:
   ICD-01 (T-0196, T-0247, T-0287, then **T-0297**: it contradicts the drawing in two places), ICD-02 (T-0240,
   T-0283, T-0300, and **T-0289**: sections 5 and 7 give the camera cable's old route, section 6 the post at
   x0 + 210, y 245.5 where it is drawn at x0 + 216, y 241 to 242.5), ICD-03 (T-0293, **T-0313**: what `GOTO_POCKET`
   refuses; not marked ready), ICD-04 (no open decision; T-0295, then T-0298 if a name changes), ICD-05 (T-0295,
   T-0298's catalog-migration box, T-0306 if its tables change), ICD-06 (marked ready; T-0294 makes section 5
   true first; T-0282 is off its list).

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main` (`python3 meta/order_point.py`: 1 met, 7 not met, 6 by hand today). F4 is "order, bench, build" (Tyler's G4).
Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 8 and 9)

| | Override | Left to do |
| --- | --- | --- |
| O-1 | Outside walls held by magnets (ADR-0018 + Amendments 1, 2: lid 5 mm, 0.45 kg) | Reeds, magnets and channels drawn (T-0270, merged). Left: the back reeds' holder (**T-0308**, named in the O-1 row, C-1466); the channels in the bases (T-0309, after B-006) |
| O-2 | A screen showing the catalog (ADR-0025) | Bench results only |
| O-3 | The top rail must do something (ADR-0027 cuts the rails per column) | Drawn (T-0252, merged); the guide's steps (T-0296) |
| O-4 | Every component lifelike, real dimensions (ADR-0026) | 56 bought parts, 26 models; the camera cable is a part (T-0274, merged) |
| O-5 | The wall grows one 1 × 2 column at a time (ADR-0027 + Amendment 1) | Drawn as units (T-0192) and shown: the replay opens with the wall growing (T-0171, merged). Left: the guide (T-0172, ready, follows `demo/grow.json`); ADR-0027 section 3's order against the drawing (T-0310) |

OP-7 reads the task IDs in the override table of `human/REVIEW.md` section 0: adding an ID there changes its count.

## Settled designs and built checks

In `sync/REFERENCE.md`, one bullet per area (CAD, form, mechanics, electrical, photo station, firmware,
service, recognition, guides, blueprint, sweep, e2e, twin, BOM, order point, the lock). Read only your lane's bullets.

## Ready queue

| Lane | Ready |
| --- | --- |
| app | T-0295 (amended: five or more cards), T-0298, T-0302. Waiting: T-0306 (on T-0298) |
| bom | T-0285, T-0214, T-0284 (amended: the Kapton tape of C-1432) |
| cad | **T-0311 (P1 by this run, C-1465)**, **T-0312 (P1)**, T-0305, T-0308, T-0310, T-0197, T-0316. Waiting: T-0309 (`needs: bench:B-006`, and T-0289) |
| demo | T-0218, T-0222, T-0303 |
| docs | T-0296, T-0162, T-0301 (amended: print settings), T-0172 (amended: follow `demo/grow.json`). Waiting: T-0292 (on T-0286) |
| elec | T-0283, T-0240, T-0289 (amended twice: the post's place, the camera cable's route), T-0300 |
| fw | T-0293, T-0299, **T-0313 (new)**, T-0213 |
| mech | T-0286, T-0287, T-0290, T-0186, T-0247. Waiting: T-0297 (on T-0287) |
| qa | **T-0317 (new, P1: `collide`'s 8 min limit)**, T-0288 (amended: B-002's support notes), T-0239 (amended: the camera cable's bench row; five or more cards) |
| sim | T-0304, **T-0314 (new)**, T-0130, T-0196 |
| sys | T-0173, T-0200, T-0220, T-0250 |
| vision | T-0294, T-0221, T-0238, **T-0315 (new, P3)** |

`lock.py capacity` is the live view. Lanes at 4 or more ready (cad, docs, elec, fw, mech, sim, sys, vision): **create no task there
until they drain.** Proposals not yet tasks are the lines marked (proposed) in each lane's `INBOX.md`; read only your
own lane's. Left as proposals this run: a README picture of the column going on and a four-column replay (demo; needs cad's `assembly.build(columns=n)`), whether the camera's pale ribbon is blackened or covered (vision),
`E_REACH_LIMIT` in the twin (sim), a `name_only` reading's own row, the planner's empty pockets, the decklist parser and keeping photos (app).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-004, B-005, B-003 and B-006 Part A** (B-001 to B-006 all `Status: requested`).
  **No bench print file changed in these merges** (T-0270 changed every bin, lid, frame and end segment, not the
  B-005 or B-006 prints). **Two are about to change: `bin_base_board` (B-006 Part A) is redrawn to print bare by
  T-0311, and B-003 gains an overhang coupon in T-0312.** `human/REVIEW.md` tells Tyler to print the plain
  `bin_base` now and the board base after T-0311. Any cad change to either base: read B-006's `Status:` first and
  say in the finding whether Part A's prints changed. B-001 and B-002 need bought parts; two pieces they print
  first have drawing slips (T-0312). Tyler orders once, at the order point. **Never show an order as "awaiting
  approval"**: `human/REVIEW.md` section 3 lists what changed in the parts lists since the last run and the unmet
  OP lines.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0196, T-0247, T-0287, T-0297.
  ICD-02: T-0240, T-0283, T-0289, T-0300. ICD-03: T-0293, T-0313 (T-0299 only if a variable changes). ICD-04: T-0295, T-0298,
  T-0302. ICD-05: T-0295, T-0298, T-0306. ICD-06: T-0294. ADR-0013: T-0283. `cad/manifest.lock.json` and `demo/cad_positions.json`: T-0305, T-0308, T-0311, T-0312
  (regenerate the lock after merging `main`); the base files: T-0311, then T-0309. `lanes/qa/supports.md`: T-0311, T-0312 (and any cad task that changes a printed part: regenerate it). `demo/grow.json`: T-0308, T-0310. `cable_runs.py`: T-0289 (cad's `test_cover_sensors.py` asserts its present wire counts). `section_check.py`: T-0286, T-0287, T-0290, T-0297.
  `lift_tolerance.py`: T-0247, T-0287. `pickplace.py`, `test_pickplace.py`, `STATE_MACHINE.md`: T-0298, then
  T-0306 (`test_every_transition…` catches a badly merged table). `simulation/twin` and the Klipper streams: T-0313, T-0314. `machine.cfg`: T-0299, T-0313.
  Bench pages: T-0239 (B-001, B-002), T-0288 (B-002), T-0311 (B-006), T-0312 (B-003); `thresholds.md`: T-0239, T-0288.
  `release/guide/`: T-0296, T-0292, T-0301, T-0162. `release/firmware/`: T-0213, T-0299. `build_bom.py`: T-0214,
  T-0284, T-0285 (run `build_bom.py` after merging). `collide.py`'s `ACCEPTED`: T-0290, T-0304 (an edit to `ACCEPTED` needs `python3 demo/cad_sync.py` or `cad-positions` goes red). `cad.yml`: T-0316. `demo.yml`: T-0303, T-0317.
- **ICD-01 against the drawing (T-0297):** section 5's Z home far-edge lead-in says 3.1, drawn 4.7 (`ZH_FAR`);
  the top rail is written as one piece in two sockets, drawn cut per column on the frames' ribs;
  `section_check.py` part 12 still checks the old rail. The overhang says 62.7, drawn 64.2 (T-0287).
- **The lid's load is 0.45 kg, 5 mm (C-970).** Still saying 2 kg: `docs/ARCHITECTURE.md:40` (T-0200), ICD-01:214,307,
  `lift_tolerance.py:157`, `lanes/mech/RECORD.md` (T-0247); ADR-0018 line 278 (cad, proposed).
- **The demo page is 2.44 MB of 3.0 MB (ADR-0026 decision 6, T-0270):** no task is held by the budget. **Any new piece of the add-on or the cap must be named in `demo/grow.json`** or `demo/build.py --check` fails (T-0171).
- **ADR-0027 section 3's order of steps 2 and 4 cannot be done as drawn** (T-0310): the page and T-0172 follow `demo/grow.json`.
- **`cad / build` has 35 min and two test workers (T-0307):** a new test in `cad/tests` must not write to a path
  another test file uses. A run cancelled at the limit says so on the pull request. `demo.yml`'s `build` has 20 min. **`collide` ran 7 min of its 8 min limit twice and was cancelled at it on #378 (T-0317, qa, P1):** not a design defect, re-run it with `rerun-failed-jobs`.
- **Supports (T-0278):** `lanes/qa/supports.md` is generated and held by `cad / build`; its three limits are
  `[assumed]` (B-006 settles two, T-0312's coupon the angle). `pi_reach.py --test` runs in no CI step (T-0283).
- **The D2F switches:** drawn as the datasheet reads (T-0254). ADR-0016 Amendment 4 still says M2 × 6 and a 0.25 mm
  feeler (T-0297, amended); cad set the hinge 1.25 up where mech read 0.7 to 1.0 (B-002 stage 2 settles it). The
  page's Z home switch is still placed by `demo/components.json`, not cad's cradle (T-0218).
- **ADR-0016 C7 against the drawing:** the mast's fixing, the rib's notch, the plate (3 mm verified, 6 drawn), `BACKSTOP` (T-0286).
- **The guide release:** `guide-20261213` exists; the install does not pin it (T-0299) and ICD-06 section 5 says none
  is published (T-0294, amended). A dispatch of `guide pages` from `main` makes a newer tag: pin the current one.
- **The cover loop:** `STATE_MACHINE.md` section 12 is written, not built; a cover left open in mid-carry ends in
  `home_failed` with the card held (T-0298). A catalog from before T-0291 lacks `reverify_stopped` in a table `CHECK` (T-0298). The firmware keeps `wall_travel` when a cover opens (T-0299).
- **Statements that exist more than once:** the wall count (firmware, service, twin); depth (247 / 250 / 251 / 254
  in the architecture, 271 as drawn: T-0200); part numbers P-027 to P-032 missing from ADR-0012 (sys, proposed);
  ADR-0027's frame "hooks over", drawn as a tab in a slot (sys, proposed).
- **`simulation/camera` is behind ADR-0013 Amendment 1** (sim, proposed); a change under it runs all of
  `vision real` (about 12 min). Tray pop is gone from the drawing but still in the twin, `machine.cfg` and ICD-03.
- **`sim pi parity` and `sim e2e` run only on their path filters** and are not required checks; `fw-pi-install` is
  flaky (a re-run decides it; T-0213). A cancelled `cad / build` on a pull request is re-run with
  `rerun-failed-jobs`. A `demo` run on `main` is cancelled by the next push to `main`: read the newest one.
- **The `bom` workflow does not run on `human/bench/**`** though `--check` now reads B-001 and B-002 (T-0250,
  amended). **`bookkeep.py since` returns a synthesizer's own claim commit on its branch** (T-0250, amended): until
  fixed, the synthesizer takes the base from `git log --grep='^Synthesizer run' origin/main` (this run: 2880555b).
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder rung 2).
- **Numbers:** next free ADR-0030. Next bench request B-007. Next task **T-0318**. Next call: `meta/bookkeep.py`
  numbers them (nobody numbers calls by hand). Next `S-` ID **S-082**, `F-` **F-017**, `P-` **P-033**, risk RK-34.
  Take IDs last, just before release, and check open pull requests.
- **Merge on CI, not on local suites (ADR-0029).** Merge `main` into the branch, push, and read its required checks;
  a reviewer never rebuilds CAD, Klipper or the suites locally and never starts subagents or worktrees. A check CI
  lacks becomes a task. Before merging anything under `simulation/`, `release/firmware/` or `software/service/`, read
  `sim e2e` on the head. `demo`'s `build` starts after `cad / build`.
- **`human/REVIEW.md` sits near its 50 KB limit between synthesizer runs** because section 5 grows with every
  merge; the reviewer shortens rows to pointers, and the synthesizer's `roll` empties it (about 34 KB after a roll).
- **Runs die silently:** push early, keep the Resume block current. A reviewer reviews at most
  `park_after_merges` pull requests a run and commits each one's bookkeeping on that pull request before merging it.

## Lane reports

All twelve at Proposed, none ticked by Tyler, none complete. **One headline added: demo's decision 5, "The replay
opens with the wall growing" (T-0171)**; nothing was ticked, so nothing was unticked. Notes refreshed: cad, demo, qa, sim, vision.
