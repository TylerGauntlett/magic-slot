---
id: T-0472
title: Draw what holds the lens's polarising film, so it turns, stays and clears the lens as it focuses
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/parts/, cad/tests/, demo/cad_positions.json, lanes/cad/findings/T-0472.md]
claimed_by: R-20261226-2018-worker-T-0472
---

## Goal

The lens's piece of polarising film (S-078) is drawn since T-0453, and nothing drawn holds it: `cad/assembly.py` says "its holder is not drawn yet". The order point's line OP-3 (no part is a placeholder) cannot be met without it, and the machine cannot be built as drawn. Proposed by T-0217, T-0269 and T-0453 and never made a task. Draw the holder.

## Context

- `cad/assembly.py` near "polariser sits over it" and `PH.films_at`; `cad/bought/polarising_film.py`; `cad/bought/camera_module3.py` (the barrel moves to focus: read its travel there, or state it `[assumed]`)
- ICD-06 section 1 (the crossed polarisers, the lens's clear depth and seat range) and section 1a; ICD-06 is marked ready to freeze: if a figure in it must change, say so in the finding and route it to vision, and change only what the drawing forces
- `lanes/cad/findings/T-0453.md`, "Proposed next tasks" (it must turn, then stay); `lanes/cad/findings/T-0269.md` for the station's top
- Review note T-0453: the page has 0.11 MB left of ADR-0026's 3 MB. A new mesh may need `COARSE_TOL` in `cad/assembly.py` coarsened for something else; do not change the limit here
- B-001 prints the station's frame: read its `Status:` and the pieces it names before changing one

## Acceptance criteria

- [ ] A drawn printed piece (or a feature of one that exists) holds the lens's film: the builder can turn the film to cross it with the strips' film, and it then stays without glue on the lens. How it is turned and fixed is a judgment call with its alternative.
- [ ] It clears the lens barrel over its whole focus travel and stays out of the camera's view of the card (a test for each, with the figures' evidence tags).
- [ ] `cad/assembly.py` no longer says the holder is not drawn; `cad`, `demo` and `collide` are green in CI (the page's size limit included).
- [ ] A new printed piece has its P number, its row in the guide's parts table and ADR-0012 section 7, and its row in `lanes/qa/supports.md`, in this pull request.
- [ ] OP-3 as the `order point` job reads it (run 51983566354: "2 of 198 instances not designed yet (lens_film, release_finger)") no longer names either: the film is held, and `release_finger`, an upgrade ADR-0016 Amendment 4 left behind (`cad/assembly.py` near line 201; trays are held by a magnet pair and a lip), is taken out of the manifest or the finding says why it must stay and what would design it.
- [ ] docs' inbox gets the step the guide needs (fit and turn the film); B-001's page is corrected if it names how the film is held. Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The films over the light strips, unless the same piece holds them. Real light (B-001). Changing ICD-06's rules.

Created by R-20261226-1734-synthesizer (2026-12-26): review note T-0453, "decide whether cad gets that task now" (C-2149).
