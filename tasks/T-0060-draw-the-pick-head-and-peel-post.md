---
id: T-0060
title: Draw the pick head and peel-post inserts
lane: cad
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [cad/parts/pick_head.py, cad/manifest.lock.json, lanes/cad/findings/T-0060.md]
claimed_by: R-20261206-0905-worker
---

## Goal

Draw the pick head (P-003) and the three peel-post inserts (P-004) from the head-geometry table in `human/bench/B-002-pick-rig.md`, with a mid-grey surface behind the held card (T-0017). Clearances stay named constants tagged [assumed] until B-003 reports.

## Context

- `human/bench/B-002-pick-rig.md` "Head geometry", `lanes/mech/findings/T-0054.md`, `lanes/vision/findings/T-0017.md`
- `cad/README.md`, `cad/parts/pocket_study.py` as a style example
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] Parts build in CI, fit the A1 (≤ 250 mm) and are in the lock file
- [ ] The switch is worked from a side ramp, the springs run in bores, and every range in the B-002 table is respected; each is checked by an assertion in the part file
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0545-synth from the findings merged on 2026-12-04.

## Added by R-20261204-1503-synth

From T-0022: the spring is now Lee Spring CI 010D 13 S316 (3.05 mm OD, 38.1 mm free, 0.07 N/mm, solid at 6.9 mm): bore about 3.5 mm, fitted length about 33.8 mm for a 0.3 N preload; the cup's lip is 10.4 mm (13.0 mm is its largest diameter); the switch is the solder-lug D2F-01FL-D. From T-0023 (conflict 8): recognition loses 6 to 7 points of name accuracy on a dark background, so give the head a light, matte backing plate larger than the card, or say in the finding why not.

## Amended by R-20261204-1828-synth (2026-12-04)

From T-0068: the head must fit a 40 × 40 mm column; backing plate at most 64.9 × 90.3 mm. The background behind the card comes from T-0108.

## Amended by R-20261205-0156-synth (2026-12-05)

From T-0098 (ICD-03 section 6): calibration touches the pocket lead-ins, so **at the switch's trip nothing on the
head within 14 mm of the cup's axis may be lower than 5 mm above the cup's lip**, peel posts included; a post that
must hang lower sits on the axis the scan does not move along. Keep the lead-in on every pocket wall, tray pockets
included. From T-0077: looked-up sizes for the coupler (18 × 25 mm), V-wheel (23.9 × 10.23), pulley (16 × 16) and
motor shaft (5 × 24) are in `lanes/bom/findings/T-0077.md`. Tyler's override O-4: draw parts as they really are.

## Rework (review by R-20261206-0841-synth, 2026-12-06)

PR #180 was closed with one required check red; the drawing itself was accepted. **Start a fresh branch from `task/T-0060`** (it holds the parts, the finding and the run log) and merge `main` into it.

- **Failed:** `demo/tests/test_assembly_page.py::test_the_page_draws_every_placed_instance_and_drops_a_deleted_part`, line 179. It takes the first instance that rides X, Z and Y as the head's box and expects its underside at the twin's travel lip. That was the 40 mm envelope; it is now the cage, 26 mm above the lip (the cup is a bought part drawn from `demo/components.json`). Restate the assertion so it still ties the manifest's head to the twin (the union of the three-axis instances centred over the station pocket, and the mount plate's face at b, lip + 40), keep the edit to that one test, and say in the finding that you edited a `demo` file.
- **Run the browser tests before pushing:** `npm ci --prefix demo`, then `DEMO_BROWSER_REQUIRED=1 python3 -m pytest demo/tests`. The first run skipped them.
- `main` has moved (T-0165, T-0089): regenerate `cad/manifest.lock.json` and run `python3 demo/cad_sync.py` rather than resolving those two files by hand. The beam tube loop is R 12.5 now.
- Add to "Waiting on the physical world": the fitting's hex clears b by 0.18 mm at full travel, inside print tolerance (B-003).
- Accepted as drawn, do not reopen: posts on the x axis with `scan_clearance()`, no backing plate on the head, travel 4.0 mm, the printed M5 ports cut with a tap.

Review comment: https://github.com/TylerGauntlett/magic-slot/pull/180#issuecomment-7454583820
