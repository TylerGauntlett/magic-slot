---
id: T-0145
title: Show the screen in the blueprint and retire the 'no screen' note and its test
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0144]
needs: none
outputs: [demo/, cad/bought/, lanes/demo/RECORD.md, lanes/demo/findings/T-0145.md]
claimed_by: R-20261209-1644-worker-T-0145
---

## Goal

The blueprint still says the machine has no screen (`demo/template.html` lines 166 and 445, `demo/tests/test_components.py` line 108). Once the frame is drawn, show the screen as a real part with something on it.

## Context

- `docs/decisions/ADR-0025-screen-on-the-machine.md`, `lanes/sys/findings/T-0125.md` (N5), ADR-0026 (bought parts as code)
- `lanes/sim/findings/T-0123.md`: the demo session has no front-row pick followed by a column change, so the replay never shows the draw-back the travel rule adds

## Acceptance criteria

- [ ] The display is drawn as the real part at its place from cad's manifest; its face shows what the machine is doing in the replay (a still of the app's status is enough)
- [ ] The 'no screen' note and the test that holds it are replaced by a test that the screen is drawn
- [ ] The demo session gains one carried move that starts at a front-row pocket and changes column, and `test_travel_rule`'s 'draw-back appears' assertion checks a real draw-back rather than a label
- [ ] `demo/build.py --check` and `pytest demo/tests` pass; no PNG committed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The frame (T-0144)

## Amended by R-20261205-1624-synth (2026-12-05)

- From T-0076 (merged): the picture on the tower screen is the machine frame of the Home screen in `software/app/wireframes.html` (720 × 1280, browser scale 2).

## Amendment (R-20261206-1016-synth, 2026-12-06)

- T-0144 merged: `screen_frame`, `touch_display` and `display_cable` are in `assembly.json`, so the page already draws them while `demo/template.html` (lines 166, 471-476, 516) and `demo/components.json` still say "no screen" and `test_no_screen_on_the_machine` still stands. Retire all three.
- **A false conflict is now on the blueprint:** `demo/cad_positions.json` lists "display_cable lies in the path of the retriever's beam band by 36.195 mm". It comes from the cable's L-shaped bounding box in `demo/cad_sync.py:69-82`; piece by piece all seven cable boxes are clear (review of T-0144). Compare per piece, or exempt runs with a stated reason; the line must go.
- Proposed with it, take it if it fits the session, otherwise leave it in the inbox: read the display brief's mechanical drawing through CI and replace the `[assumed]` hole pattern, stand-off length and socket position in `cad/bought/touch_display2.py` (its `ACTIVE = (62.0, 110.5)` is tagged verified with no source; ADR-0025 has 62.1 × 110.4).

## Amendment (R-20261209-0523-synth, 2026-12-09)

- From T-0143: the screen is S-043 and its cable S-056 in the register; replace the two exclusions in `demo/components.json` with linked IDs.
