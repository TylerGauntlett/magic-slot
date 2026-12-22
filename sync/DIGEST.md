# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-22, run R-20261222-0510-synth (#366). **Six review notes
folded in:** five merges, T-0192 and T-0254 (cad, both partly met), T-0268 and T-0291 (app), T-0271 (demo); **T-0270
(cad) sent back** (`rework`, #361 closed, start from its branch). Human input: none. No run between 2026-12-14 and 2026-12-22.
**Figures live in the files named here; read the file, do not copy from this page.** Earlier digests are in git.

**ADR-0029 (2026-12-13, Tyler):** review is its own Opus role (`magic-slot reviewer`, at most `park_after_merges`
PRs a run, bookkeeping by `meta/bookkeep.py`, one note each in `sync/reviews/`); the synthesizer folds the notes in.
Calls live in `human/calls/CALLS.md`; settled detail in `sync/REFERENCE.md`; inboxes keep their newest 60 entries.

## Where we are

Phase **F2 Interfaces**. G0 and G1 ticked. ADR-0014: agents decide, record judgment calls and keep going; nobody
waits on Tyler except to spend money and do bench work. G1–G3 are agent gates.

**Next gate: G2 (agent), not met (C-1426).** Its two criteria:

1. *The end-to-end suite passes against the ICDs, with the collision sweep, at one commit.* `sim e2e` is green on
   `main` (read the newest run; T-0291 changed the service on 2026-12-22). Real Klipper v0.14.0 replays every stream with one config at 2, 3 and 4 columns
   (T-0263); `KNOWN` empty. "At one commit" was shown once (`order point` run 48686220295 at bb880b3, T-0225); not
   re-run since. Left: two `GOTO_POCKET` cases differ between twin and firmware, and the twin's `ruled` test is
   exact where the firmware's is `> 1e-6` (T-0279, amended); `E_REACH_LIMIT` is a Klipper-only test (sim,
   proposed); the sweep passes with **one** `ACCEPTED` line, not none (`lift-nut` against `tower1`, T-0290).
2. *All six ICDs at Frozen.* All Draft. Freeze plan: `docs/interfaces/README.md` with the rows in
   `lanes/sys/findings/T-0154.md` (four index rows open: 2, 5, 8, 18; ICD-04's rows 3 and 6 can close, T-0220,
   amended). **Owners mark a document "ready"; the synthesizer freezes all six in one commit at G2.** Still needed:
   ICD-01 (T-0196, T-0247, T-0287, then **T-0297**: it contradicts the drawing in two places), ICD-02 (T-0240,
   T-0283, T-0289, T-0300), ICD-03 (T-0293; not marked ready), ICD-04 (no open decision; `suspect_pocket` has nine
   causes since T-0291; T-0295, then T-0298 if a name changes), ICD-05 (T-0295, T-0298's catalog-migration box,
   **T-0306** if its tables change; T-0268 and T-0291 are off its list), ICD-06 (marked ready; T-0294 makes
   section 5 true first; T-0282).

**Phases (ADR-0023, `meta/PHASES.md`).** F3 ends at **G3 = the order point**: OP-1 to OP-14 met at one commit of
`main` (`python3 meta/order_point.py`: 1 met, 7 not met, 6 by hand today). F4 is "order, bench, build" (Tyler's G4).
Order-point work sits in F1 tasks; do not re-phase or re-create it.

## Tyler's overrides of 2026-12-05 (verbatim in `human/REVIEW.md` section 0, items 8 and 9)

| | Override | Left to do |
| --- | --- | --- |
| O-1 | Outside walls held by magnets (ADR-0018 + Amendments 1, 2: lid 5 mm, 0.45 kg) | Cover sensor seats and channels (**T-0270, rework, P1**: drawn on its closed branch, stopped by the page budget) |
| O-2 | A screen showing the catalog (ADR-0025) | Bench results only |
| O-3 | The top rail must do something (ADR-0027 cuts the rails per column) | Drawn (T-0252, merged); the guide's steps (T-0296) |
| O-4 | Every component lifelike, real dimensions (ADR-0026) | 56 bought parts, 26 models; the camera cable as a part (T-0274) |
| O-5 | The wall grows one 1 × 2 column at a time (ADR-0027 + Amendment 1) | Drawn as units (T-0192, merged); the demo shows a column joining (T-0171, ready); the guide (T-0172, ready) |

OP-7 reads the task IDs in the override table of `human/REVIEW.md` section 0: adding an ID there changes its count.

## Settled designs and built checks

In `sync/REFERENCE.md`, one bullet per area (CAD, form, mechanics, electrical, photo station, firmware,
service, recognition, guides, blueprint, sweep, e2e, twin, BOM, order point, the lock). Read only your lane's bullets.

## Ready queue

| Lane | Ready |
| --- | --- |
| app | T-0295, **T-0298 (unblocked)**, T-0302. Waiting: **T-0306 (new; on T-0298)** |
| bom | T-0285 (amended: the add-on's tray line), T-0214, T-0284 |
| cad | **T-0270 (rework, P1)**, T-0274, T-0305, T-0197 |
| demo | **T-0171 (P1, unblocked)**, T-0218 (amended by review), T-0222, T-0303 |
| docs | T-0296, T-0162, T-0301, **T-0172 (unblocked)**. Waiting: T-0292 (on T-0286) |
| elec | T-0283, T-0240, T-0289, T-0300 |
| fw | T-0293, T-0299, T-0213 |
| mech | T-0286, T-0287, T-0290 (amended: `cad_sync.py`), T-0186, T-0247. Waiting: T-0297 (amended: ADR-0016 Amendment 4; on T-0287) |
| qa | **T-0307 (new, P1: the cad build's time limit)**, T-0288, T-0278 (amended: B-006 Part B's leaf), T-0239 |
| sim | T-0279, T-0304, T-0130, T-0196 |
| sys | T-0173, T-0200, T-0220, T-0250 |
| vision | T-0282, T-0294, T-0221, T-0238 |

`lock.py capacity` is the live view. Lanes at 4 or more ready (cad, demo, docs, elec, mech, qa, sim, sys, vision): **create no task there
until they drain.** Proposals not yet tasks are the lines marked (proposed) in each lane's `INBOX.md`; read only your
own lane's. Left as proposals this run: a `name_only` reading's own row and how many
pockets the planner keeps empty (app, `lanes/app/findings/T-0291.md`), `assembly.build(columns=n)` (cad), elec's
`POST_X` and `REAR_Y` from T-0270's finding (not on `main` yet), the decklist parser and keeping photos (app).

## Waiting on the physical world (nothing else waits)

- **Runnable now, nothing to buy: B-003, B-004, B-005 and B-006 Part A** (B-001 to B-006 all `Status: requested`).
  **No bench print file changed in these merges.** B-006 Part B's striker leaf is now 1.8 mm at 69.5 (T-0254; not printed yet, page text is T-0278). **B-006 asks for one `bin_base_board` (with supports) and one `bin_base`; a cad
  change to either base before Tyler's result makes his prints stale: say so in the finding.** B-001 and B-002 need
  bought parts; Tyler orders once, at the order point. **Never show an order as "awaiting approval"**:
  `human/REVIEW.md` section 3 lists what changed in the parts lists since the last run and the unmet OP lines.
- One setting only Tyler can change, recommended (C-212): require a pull request on `main` (ruleset 28723677).

## Cross-lane watch list

- **Files several open tasks edit (merge `main` first, keep both sides):** ICD-01: T-0196, T-0247, T-0287, T-0297.
  ICD-02: T-0240, T-0283, T-0289, T-0300. ICD-03: T-0293 (T-0299 only if a variable changes). ICD-04: T-0295, T-0298,
  T-0302. ICD-05: T-0295, T-0298, T-0306. ICD-06: T-0282, T-0294. ADR-0013: T-0274, T-0283. `bin_shell.py`,
  `cad/manifest.lock.json` and `demo/cad_positions.json`: T-0270 (regenerate the lock after merging `main`), T-0274, T-0305. `section_check.py`: T-0286, T-0287, T-0290, T-0297.
  `lift_tolerance.py`: T-0247, T-0287. `pickplace.py`, `test_pickplace.py`, `STATE_MACHINE.md`: T-0298, then
  T-0306 (`test_every_transition…` catches a badly merged table). `simulation/e2e`: T-0279. `machine.cfg`: T-0299.
  Bench pages: T-0239 (B-001, B-002), T-0288 (B-002), T-0278 (B-006); `thresholds.md`: T-0239, T-0288.
  `release/guide/`: T-0296, T-0292, T-0301, T-0162. `release/firmware/`: T-0213, T-0299. `build_bom.py`: T-0214,
  T-0284, T-0285 (run `build_bom.py` after merging). `collide.py`'s `ACCEPTED`: T-0290, T-0304 (an edit to `ACCEPTED` needs `python3 demo/cad_sync.py` or `cad-positions` goes red). `cad.yml`: T-0307. `demo.yml`: T-0303.
- **ICD-01 against the drawing (T-0297):** section 5's Z home far-edge lead-in says 3.1, drawn 4.7 (`ZH_FAR`);
  the top rail is written as one piece in two sockets, drawn cut per column on the frames' ribs;
  `section_check.py` part 12 still checks the old rail. The overhang says 62.7, drawn 64.2 (T-0287).
- **The lid's load is 0.45 kg, 5 mm (C-970).** Still saying 2 kg: `docs/ARCHITECTURE.md:40` (T-0200), ICD-01:214,307,
  `lift_tolerance.py:157`, `lanes/mech/RECORD.md` (T-0247); ADR-0018 line 278 (cad, proposed).
- **The demo page is 2.96 MB of 3.0 MB (ADR-0026 decision 6):** T-0270's rework decides the budget (C-1429). Until
  it merges, any task that adds parts (T-0274, T-0305, T-0171, T-0218) can fail `demo` / `build`: merge T-0270 first
  or say in the finding what the page weighs.
- **`cad / build` ran 24 min of its 25 min limit on #362** (T-0307, qa, P1). A run cancelled at the limit is not a
  design defect: re-run it with `rerun-failed-jobs`.
- **The D2F switches:** drawn as the datasheet reads (T-0254). ADR-0016 Amendment 4 still says M2 × 6 and a 0.25 mm
  feeler (T-0297, amended); cad set the hinge 1.25 up where mech read 0.7 to 1.0 (B-002 stage 2 settles it). The
  page's Z home switch is still placed by `demo/components.json`, not cad's cradle (T-0218).
- **ADR-0016 C7 against the drawing:** the mast's fixing, the rib's notch, the plate's thickness (3 mm verified, 6
  drawn), `BACKSTOP` (T-0286).
- **The guide release:** `guide-20261213` exists; the install does not pin it (T-0299) and ICD-06 section 5 says none
  is published (T-0294, amended). A dispatch of `guide pages` from `main` makes a newer tag: pin the current one.
- **The cover loop:** `STATE_MACHINE.md` section 12 is written, not built; a cover left open in mid-carry ends in
  `home_failed` with the card held (T-0298). A catalog from before T-0291 lacks `reverify_stopped` in a table `CHECK` (T-0298). The firmware keeps `wall_travel` when a cover opens (T-0299).
- **Statements that exist more than once:** the wall count (firmware, service, twin); depth (247 / 250 / 251 / 254
  in the architecture, 271 as drawn: T-0200); part numbers P-027 to P-032 missing from ADR-0012 (sys, proposed);
  ADR-0013's camera cable length (T-0274); ADR-0027's frame "hooks over", drawn as a tab in a slot (sys, proposed).
- **Not drawn on `main`:** the cart's wall-end switch (T-0305); the cover sensors (T-0270); the camera cable as a body (T-0274).
- **`simulation/camera` is behind ADR-0013 Amendment 1** (sim, proposed); a change under it runs all of
  `vision real` (about 12 min). Tray pop is gone from the drawing but still in the twin, `machine.cfg` and ICD-03.
- **`sim pi parity` and `sim e2e` run only on their path filters** and are not required checks; `fw-pi-install` is
  flaky (a re-run decides it; T-0213). A cancelled `cad / build` on a pull request is re-run with
  `rerun-failed-jobs`. A `demo` run on `main` is cancelled by the next push to `main`: read the newest one. The
  `demo` build's browser-install step failed once on 2026-12-14 (run 49200403957) and passed on the next push.
- **The `bom` workflow does not run on `human/bench/**`** though `--check` now reads B-001 and B-002 (T-0250,
  amended). **`bookkeep.py since` returns a synthesizer's own claim commit on its branch** (T-0250, amended): until
  fixed, the synthesizer takes the base from `git log --grep='^Synthesizer run' origin/main` (this run: e0886dab;
  the next run's base is this run's merge).
- Agent sessions cannot reach third-party GitHub, Scryfall, the Pages API or some vendors; **CI can** (ladder
  rung 2).
- **Numbers:** next free ADR-0030. Next bench request B-007. Next task **T-0308**. Next call: `meta/bookkeep.py`
  numbers them (nobody numbers calls by hand). Next `S-` ID **S-082**, `F-` **F-017**, `P-` **P-033**, risk RK-34.
  Take IDs last, just before release, and check open pull requests.
- **Merge on CI, not on local suites (ADR-0029).** Merge `main` into the branch, push, and read its required checks;
  a reviewer never rebuilds CAD, Klipper or the suites locally and never starts subagents or worktrees. A check CI
  lacks becomes a task. Before merging anything under `simulation/`, `release/firmware/` or `software/service/`, read
  `sim e2e` on the head. `cad / build` takes about 15 minutes; `demo`'s `build` starts after it.
- **`human/REVIEW.md` sits near its 50 KB limit between synthesizer runs** because section 5 grows with every
  merge; the reviewer shortens rows to pointers, and the synthesizer's `roll` empties it (about 34 KB after a roll).
- **Runs die silently:** push early, keep the Resume block current. A reviewer reviews at most
  `park_after_merges` pull requests a run and commits each one's bookkeeping on that pull request before merging it.

## Lane reports

All twelve at Proposed, none ticked by Tyler, none complete. **One headline added: cad's "The wall as units"
(T-0192)**; nothing was ticked, so nothing was unticked. Status notes refreshed in app, cad and demo.
