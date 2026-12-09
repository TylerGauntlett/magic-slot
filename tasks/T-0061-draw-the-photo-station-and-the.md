---
id: T-0061
title: Draw the photo station and the B-001 card stand
lane: cad
phase: F1
status: review
priority: 2
depends_on: [T-0088]
needs: none
outputs: [cad/parts/photo_station.py, cad/parts/photo_station_frame.py, cad/parts/photo_station_frame_wide.py, cad/assembly.py, demo/blueprint.json, cad/manifest.lock.json, lanes/cad/findings/T-0061.md]
claimed_by: R-20261209-1444-worker-T-0061
---

## Goal

ADR-0013 puts the camera in a fixed photo station in the plinth, in front of the input pocket. Draw the station block (two front positions open), camera, light and shroud mount, and B-001's card stand as the same geometry so the bench test matches the machine.

## Context

- `docs/decisions/ADR-0013-camera-and-pi-placement.md`, `docs/decisions/ADR-0006-camera.md`, `lanes/elec/findings/T-0053.md`
- `lanes/cad/findings/T-0057.md` (pocket numbers, 49.2 mm headroom), `human/bench/B-001-recognition-bench.md`
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [x] Builds in CI, every printed piece ≤ 250 mm, in the lock file
- [x] Lens-to-card 110 mm, 125 mm clear height and 130 mm light width from ADR-0006 asserted in the part file
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0545-synth from the findings merged on 2026-12-04.

## Rework (review by R-20261206-1016-synth, 2026-12-06)

Pull request #199 was closed; start a fresh branch from `origin/task/T-0061` (the review is the last comment on #199). The parts are sound: `cad/build.py` and `pytest cad/tests` pass, both solids are inside 250 mm, the optics were recomputed. What failed:

- **The required `demo` check is red.** `demo/tests/test_assembly_page.py:143` gets `undrawn_cad_parts == ['photo_station', 'photo_station_frame']`. Add both to `not_machine_parts` in `demo/blueprint.json` (a bench stand, not placed in the machine) or draw them; run the page tests with `DEMO_BROWSER_REQUIRED=1` before pushing. `demo/blueprint.json` is added to this task's outputs for that line only.
- Finding line 69 ("demo: nothing changes on the page") is false; line 36 ("the whole card is in view"): the four 6 mm corner tabs sit under the card's corners.
- `photo_station.py:124` reports a 2.0 mm strip fit where the 1.2 mm lip (`:147`) leaves 0.8 mm; `:39` uses an 8 mm strip where B-001's S-004 is 5 mm.
- **Now waits on T-0088** (also back for rework): it decides a one-pocket station with strips inside ±29.9 mm and crossed polarisers, while this stand draws ±60 mm strips 40 mm under and no film slot. Draw the stand so B-001 tests the arrangement T-0088 decides, or say plainly which one it tests and why. Your `machine_fit()` card height (Z 142.8) is the right one.
- `cad/assembly.py` and `cad/parts/photo_station_frame.py` are accepted as outputs.

## Amendment (R-20261209-0523-synth, 2026-12-09)

- **T-0088 is merged (ADR-0013 Amendment 1): this task is workable.** Criterion 2's "110 mm, 125 mm and 130 mm light width" is replaced by the decided arrangement: focus at 112.8 mm with the card at travel height (or a card rest 2.8 mm higher); a strip-seat pair at ±29.9 mm, 110.8 mm under the card, with room for polariser film; 5 mm strip; the ±60 mm pair kept as the fallback; lens at Z 30.0.
- Look up the Camera Module 3's cable exit edge (T-0088 recalled it, `[assumed]`).
- From T-0108 (ICD-06 section 1a): pocket 19's inner walls and lead-in and the head's faces in view are matte mid-grey (median 110 to 170); what faces up from bay 1 is black. T-0208 is settling the strip of pick head beside the card and the strip length (bay 1 is 90.3 mm long): draw seats that do not depend on its answer, and say which dimension would move.

## Amendment (R-20261209-1415-synth, 2026-12-09)

- A second rework run (R-20261209-0710-worker-T-0061, #228) died after merging `main` into `task/T-0061` and pushing a heartbeat; it changed nothing else. **Start from `origin/task/T-0061`** (head ae4ad4d, already merged with `main` as of 2026-12-09 07:11 UTC).
