---
id: T-0145
title: Show the screen in the blueprint and retire the 'no screen' note and its test
lane: demo
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0144]
needs: none
outputs: [demo/, cad/bought/, lanes/demo/RECORD.md, lanes/demo/findings/T-0145.md]
claimed_by:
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
