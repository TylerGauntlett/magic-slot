---
id: T-0269
title: Route the photo station's camera cable in front of y 128, clear of the cart, and bring ADR-0013 and ICD-06 in line with the drawn bosses
lane: cad
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [cad/, demo/cad_positions.json, docs/decisions/ADR-0013-camera-and-pi-placement.md, docs/interfaces/, lanes/cad/findings/T-0269.md]
claimed_by: R-20261212-1417-worker-T-0269
---

## Goal

T-0217 (#306) drew the photo station into bay 1 and was merged with one defect that contradicts the decision it cites: the camera's flat cable drops through the bay floor at y 135.5 to 155.5 and runs in an open-bottomed 1.5 mm groove, behind y 128, where the cart plate passes 2 mm beneath it with nothing holding the cable. After this task the cable route is one the cart cannot reach, and the documents agree with the drawing.

## Context

- `lanes/cad/findings/T-0217.md`; `cad/parts/photo_station.py` (`bay_furniture()`, `BAY_GROOVE_X`, `CAM_SLOT`), `cad/assembly.py` (`_station()`; the instance note near line 150 says "along the bay floor", which is not what is drawn)
- ADR-0013 Amendment 1 ("in front of y 128"; bosses 15.5 mm, board back Z 18.5) and ICD-06 section 1 against the drawn 18.45 mm bosses with the lens kept at Z 30.0
- `sync/runs/R-20261211-0948-synth.md` (review of #306: D1 to D4)

## Acceptance criteria

- [ ] The camera cable's route stays in front of y 128 or is otherwise shown clear of everything that moves (review's cheap fix: on top of the bay floor to `CAM_SLOT`); a check in the CAD fails if the route is put back under the floor in the cart's path; the instance note says what is drawn.
- [ ] ADR-0013 Amendment 1 and ICD-06 section 1 state the boss height and board position as drawn (an amendment to the ADR, not an edit of its history), and vision's inbox says so.
- [ ] `camera_module3.py` `SOCKET_Y` follows the drawing (19.61, not 20.0 `[assumed]`); the "floor over it" assert in `cad/tests/test_base_fit.py` is a real bound, not `> 0`; the 125 mm clear-depth check uses the socket's back, not the board's.
- [ ] `python3 cad/build.py`, the cad tests, the collision sweep and `python3 demo/cad_sync.py` pass with no drift; nothing over 250 mm.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The lens polariser's holder (cad, proposed)
- The demo's four false "in the path of the head" notes (T-0271)
