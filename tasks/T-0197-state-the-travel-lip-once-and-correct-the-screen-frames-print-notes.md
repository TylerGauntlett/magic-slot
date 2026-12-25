---
id: T-0197
title: State the travel lip once in the reach envelope, and correct the screen frame's print notes and tags
lane: cad
phase: F1
status: review
priority: 3
model: opus
depends_on: []
needs: none
outputs: [cad/parts/retriever_envelope.py, cad/parts/screen_frame.py, cad/bought/touch_display2.py, demo/tests/test_assembly_page.py, demo/cad_positions.json, lanes/mech/base_layout.py, .github/workflows/sim-klipper.yml, lanes/cad/findings/T-0197.md]
claimed_by: R-20261225-0338-worker-T-0197
---

## Goal

Two small corrections found on review, so OP-5 (every position stated once) loses a line and the screen frame's file says what is true of it.

## Context

- `lanes/mech/findings/T-0094.md` (Impacts, cad): ICD-01 states the travel lip as 43.1; `retriever_envelope.py` carries its own card and wall heights, 0.015 mm off, which is why `demo/tests/test_assembly_page.py:179` was loosened to `abs=0.02`. Find the file with `git grep -n retriever_envelope`
- Review of T-0144: `cad/parts/screen_frame.py:24-25` and `:308` say only hole and slot tops overhang when printed standing, but the pocket's top wall is a 92.1 × 16 mm ceiling (a bridge) and check 8 reads only a bounding box; `:25` names `tower_bosses()`, which does not exist; `:79` uses a tag form that is not one of the three; `cad/bought/touch_display2.py:25` tags `ACTIVE = (62.0, 110.5)` as verified with no source (ADR-0025: 62.1 × 110.4)
- T-0168 (in progress when this was written) replaces the reach envelope: build on what has merged

## Acceptance criteria

- [x] The envelope takes the card thickness and wall top from `simulation/twin/params.py` (or both read one constant); the page test is back at `abs=0.01` and passes with `DEMO_BROWSER_REQUIRED=1`
- [x] The screen frame's print note states the bridge and its span, with a check that measures it or an `[assumed]` limit for the A1; the docstring and the two tags are corrected
- [ ] `cad/build.py`, `pytest cad/tests`, `python3 demo/cad_sync.py --check` pass; `cad` and `demo` are green on the pull request
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The display's real hole pattern and socket (demo, T-0145's amendment)

Created by R-20261206-1016-synth (2026-12-06).

## Amendment (R-20261223-0937-reviewer, 2026-12-23)

- [x] From T-0319 (#441): `sweeps()` in `cad/parts/retriever_envelope.py` takes what rides the **lift** from homing's farthest too (x -40, `X_HOME`), as the cart
      now is, not from the well (x -37). It is a guard: the finding expects no new contact.

## Amendment (R-20261223-1316-reviewer, 2026-12-23)

- [x] **From T-0186 (#454):** `screen_frame.py` `PI_SOCKET` has the Pi's screen socket at z −28, which is the top of the USB stacks; the
      socket is at (21.5, 98, −38). Read it from `lanes/elec/scripts/pi_reach.py`, so the drawn cable is no longer 10 mm short. The row
      "screen cable: the same socket in height" in `lanes/mech/base_layout.py` then turns from KNOWN to ok; take its `accept=` out.
