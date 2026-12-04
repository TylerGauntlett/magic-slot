# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-04, run R-20261204-0814-synth (scheduled, unattended).

## Where we are

Phase **F1 Discover**. G0 ticked. The project runs under ADR-0014: agents decide, record judgment calls and keep
going; nobody waits on Tyler except to spend money (orders) and do bench work. G1–G3 are agent gates.

Next gate: **G1 (agent)**. Not met:

| Exit criterion | State |
| --- | --- |
| Incremental ADRs for each major choice | Met (ADR-0001 to 0006, ICD-05 for the data model; ADR-0016 Proposed) |
| Every lane's `RECORD.md` at Proposed | **2 of 11** (app, cad). Open: T-0030, 0031, 0033, 0034, 0035, 0037, 0038, 0039, 0046 |
| Risk register | Met (`docs/risks.md`); T-0066 updates it |
| B-001 and B-002 written with a verified parts list | Written; parts list is T-0022 (in progress, PR #48) |
| Order proposal O-001 | T-0022 (in progress, PR #48) |

## What is settled

- Baseline concept: stacked-pocket wall, one suction picker (ADR-0001). MVP is the 3 × 2 wall.
- Speed (Tyler, Q-008): filing 100 cards in about 30 min is fine; an overnight first pull of a new deck is fine.
  Remote access off the MVP (Q-007, ADR-0011).
- CAD toolchain: build123d 0.13.0 (ADR-0004). CI rejects any part over 250 mm or whose geometry drifts from the lock.
- F1 reconciliation (ADR-0012): lights 5 V from the 24 V rail; vacuum sensor on the Pi's I2C; pump in the base;
  design card 63.5 × 88.9 mm until B-004; IDs `S-` bought, `P-` printed, `F-` fasteners, `B-` bench only.
- **Form (Tyler, ADR-0015):** enclosed, stackable bins; feed, retrieved and reject piles on trays that slide out the
  front of one input/output bin; unbroken lid; the user does not reach inside in normal use.
- **Mechanics (ADR-0016, Proposed, merged this run):** the corridor cannot take a retracted arm or a held card, so:
  **fixed beam** over the pockets with the head running along it; **lift tower** (120 mm) at the left end where the
  retriever changes level, parks and homes; 50 mm end cap at the right; **track rail in the base**; one-piece mast;
  **level pitch 100 mm** (was 90). The retriever releases a tray's latch (it pops 18 mm); a hand pulls it out.
  MVP outside size about 818 × 250 × 273 mm. `lanes/mech/section_check.py` re-derives every figure from the twin.
- The 3D demo (README, `demo/`) is the common target. A change to form or process updates it in the same PR.
- Judgment calls C-01 to C-40 are in `human/REVIEW.md`.

## Built and checked

- **Machine twin** (`simulation/twin`): 36 pockets, faults injected; 42 tests. Parameters now carry ADR-0016's
  enclosure and tray values; the twin's own travel and timing have not followed yet (T-0063).
- **Pick-and-place state machine** (`software/service`, T-0059): 12 states, 49 transitions, as a document and an
  executable model checked against each other; 53 tests in the `service` CI job. Refusing suspect pockets and
  repairing a double pick at the place leaves 0.00–0.15 suspect pockets per soak against 13.6 for the twin's
  reference controller; catalog exact up to 0.03 mm touch noise `[assumed fault rates]`.
- **Recognition on real images** (`software/recognition`, T-0058, `vision-real` CI job, 3,478-image sample): card
  **name right 99.8 %, never confidently wrong**; **printing confidently wrong 9.2 %** (110 of 1,200) because promo,
  prerelease and List versions print the ordinary card's collector line. 94 ms per card on x86-64.
- **Printed bin** (`cad/parts/bin_shell.py`, T-0065): eight pieces in the lock, all ≤ 250 mm: storage bin,
  input/output bin, tray, back panel, lid, base, key, pane. Assembly checks run on every build. At the 100 mm level.
- Klipper in CI (T-0040); demo built from the twin by CI; risk register (27 risks); tolerance coupon and B-003.

## What happened this run

- Merged #47 (T-0032), #44 (T-0036), #39 (T-0058), #42 (T-0059), #43 (T-0064), #45 (T-0065). Nothing sent to rework.
- **Reconciled T-0064 with T-0065 before merging #45**: the two together broke the `cad` build (twin at 100 mm,
  pocket study at 90). Set `LEVEL_PITCH` to 100, rebuilt the lock, and made the `cad` workflow run when
  `simulation/twin/params.py` changes. See the reviewer's note in `lanes/cad/findings/T-0065.md`.
- Findings routed to all eleven inboxes. New tasks T-0066 to T-0078; T-0023, 0031, 0035, 0055, 0063 amended.
- In progress, not touched: #46 (T-0020, qa), #48 (T-0022, bom).

## Ready queue (30 tasks)

| Lane | Ready |
| --- | --- |
| app | T-0075 (amend ICD-05), T-0062 (deck planner), T-0076 (screen sketches) |
| bom | T-0022 (running), T-0077 (verify ADR-0016 parts) |
| cad | T-0067 (bins to ADR-0016, tower, cap), T-0068 (retriever assembly, clearances), T-0056, T-0060, T-0061 |
| docs | T-0021 |
| elec | T-0033, T-0052, T-0071 (tray switches, tower motor) |
| fw | T-0034, T-0072 (commands and homing for the enclosed machine) |
| mech | T-0031 (report), T-0055 (beam guide, re-scoped), T-0069 (tray latch, B-002 steps), T-0070 (jam access, ADR-0017) |
| qa | T-0020 (running), T-0078 (restore the run-lock workflow) |
| sim | T-0042, T-0043, T-0063 (twin follows ADR-0016) |
| sys | T-0023 (ICDs), T-0066 (ADRs, architecture, risks) |
| vision | T-0073 (honest printing decision), T-0035 (report), T-0074 (full-size index) |

Proposed but not yet tasks (create when a lane's queue drops): joint fit coupon and slicer step in CI (cad);
tell stamped twins apart by image, old-frame cards (vision, after T-0073); camera at the foot of the well (vision);
ICD-05 as an importable module, sign-in decision, Scryfall loader speed on a Pi, planner_sim tests in CI (app).

## Waiting on the physical world (nothing else waits)

- O-001 (bench parts) — being written by T-0022; then Tyler approves in `human/REVIEW.md`. Gates B-001, B-002 only.
- B-003 (coupon) and B-004 (measure cards) are runnable now with nothing to buy.
- GitHub Pages is not enabled, so the demo's publish step fails (the build passes). Only Tyler can switch it on.

## Cross-lane watch list

- **Open contradictions, each with an owner:**
  - Bin sides: drawn solid (T-0065); ADR-0016 needs them open above the pocket walls → T-0067.
  - Tray rear tab stands 6 mm above the pocket walls; ADR-0016 leaves a travelling card about 4 mm → T-0068 asserts it.
  - Wall depth: 244 mm in ADR-0016, 250 mm as drawn → T-0067.
  - Tray switches: one series input (ADR-0016) or one per tray (state machine needs to know which) → T-0069, T-0071.
  - ICD-05 and `STATE_MACHINE.md` disagree on five points → T-0075.
  - `lanes/cad/RECORD.md` (Proposed) still describes 90 mm bins and a 648 mm wall; a note at its top says so → T-0067.
  - ADR-0003, ADR-0015 and `docs/ARCHITECTURE.md` do not mention the tower or the fixed beam → T-0066.
- **"Never reach inside" has no answer for a jammed pocket or a dropped card** → T-0070.
- **Printing is not trustworthy yet** (RK-14 confirmed): rely on names; qa sets the two thresholds separately.
- **Identification at intake only** (C-07): later moves trust the stack-height check; touch repeatability of
  0.03 mm (1σ) with a card on the cup is what B-002 must show.
- **The lift must hold unpowered**: B-002 steps 19–20; the 2 mm-lead screw is the fallback.
- Deck pulls are the weak point (RK-13): accepted overnight for the MVP; T-0062 measures copy choice. A level
  change now costs about 2.5 s each way: plan by level.
- Agent sessions cannot reach third-party GitHub or Scryfall; **CI can** (PROTOCOL ladder, rung 2). T-0064 skipped
  two lookups at an approval prompt without trying CI; T-0077 does them.
- ADR numbers: 0016 taken; **0017 is reserved for T-0070**; next free is 0018. Run ids carry the lane.
- ADR-0012's small edits outside its files (`lanes/bom/LANE.md` ID line, `meta/PHASES.md`, sample tray card size)
  are still to do; the bom and cad lanes have them in their inboxes.
- **The `run lock` workflow is not enforcing anything**: every run since 2026-12-04T05:56Z ended `startup_failure`
  (file unchanged since #8). `meta/lock.py` is the only lock until T-0078 (qa, P1) restores it: run it before every push.

## Lane reports

app and cad at Proposed (cad partly out of date, noted at its top); nine at Draft. No lane is complete.
