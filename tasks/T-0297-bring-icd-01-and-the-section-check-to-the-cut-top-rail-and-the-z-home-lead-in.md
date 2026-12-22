---
id: T-0297
title: Bring ICD-01 and the section check to the cut top rail on the frames' ribs and the 4.7 mm Z home lead-in
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0287]
needs: none
outputs: [docs/interfaces/ICD-01-mechanical.md, lanes/mech/section_check.py, lanes/mech/findings/T-0297.md]
claimed_by: R-20261222-1705-worker-T-0297
---

## Goal

Two merged drawings left ICD-01 and mech's own check behind (reviews of T-0252 and T-0253). ICD-01 section 5,
"The Z home line", says the far-edge lead-in is 3.1 mm; the drawing uses 4.7 mm (`bin_shell.ZH_FAR`, derived from
mech's `ZH_RIDE`) and the bin floors lead in 4.7 on both edges. `lanes/mech/section_check.py` part 12 still checks
ADR-0016's one-piece 800 mm top rail in two sockets with a 2 mm cap gap; since T-0252 the rail is cut 543 + 216 mm per
add-on column, sits on each joint frame's rib, and the cap has no socket. ICD-01 cannot be frozen (G2) while it
contradicts the drawing.

## Context

- `lanes/cad/findings/T-0252.md` and `T-0253.md` ("Impacts on other lanes", mech bullets); `sync/REFERENCE.md`, mech
  and CAD bullets only.
- `cad/parts/bin_shell.py`: `top_rail_pieces()`, `frame_rib()`, `_top_rail_checks()`, `SOCKET_Y_PLAY`, `ZH_FAR`;
  `cad/parts/_zhome_line.py`.
- ICD-01 by section (`grep -n`): section 5 "The Z home line", and wherever the top rail's sockets are stated.
- T-0287 edits ICD-01 and `section_check.py` first (hence `depends_on`); T-0247 and T-0196 also edit ICD-01: merge `main` first.

## Acceptance criteria

- [ ] ICD-01 section 5 states the far-edge lead-in the drawing uses (4.7 mm) with its derivation and tag, or the finding
      shows 3.1 mm is right and routes the correction to cad; no other line of ICD-01 still says 3.1 for it.
- [ ] ICD-01 states what locates the top rail in y (the frame's tab locates the frame, the rib locates the rail, the
      tower socket stands `SOCKET_Y_PLAY` off it) and that the rail is cut per column; nothing in it says two sockets or
      one piece.
- [ ] `section_check.py` part 12 is retired or rewritten to check the cut rail as drawn, and has a check for the 4.7 mm
      lead-in; a planted wrong value fails each. The script passes.
- [ ] `docs/interfaces/README.md` says what ICD-01 still needs before "ready".
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Redrawing anything (cad). The seam step and frame shrink (B-006, physical).

Created by R-20261214-1504-synth (2026-12-14).

## Amendment (R-20261222-0510-synth, 2026-12-22)

- **From T-0254 (#359, merged):** ADR-0016 Amendment 4 (about lines 751 to 782) still says M2 × 6 noses and a 0.25 mm feeler; the drawing, F-010 and the guide say M2 × 8 and 0.15 mm, and the Z home case sits 1.75 mm higher with its hinge at the rear. Correct the amendment's text to the drawing (cite `cad/tests/test_d2f_seats.py`), and retire the `T0180_*` wall-end names in `lanes/mech/section_check.py` for the cap's leaf as drawn (1.8 mm at 69.5).
- [ ] ADR-0016 Amendment 4 agrees with `cad/bought/d2f.py` and `cad/parts/beam_root.py`; mech's hinge reading (0.7 to 1.0 up) against cad's 1.25 is stated once, with which bench step of B-002 stage 2 settles it.
