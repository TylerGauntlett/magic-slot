---
id: T-0476
title: Write chapter 21 of the assembly guide, the photo station's camera, lights and polarising films
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0476.md]
claimed_by: R-20261227-0036-worker-T-0476
---

## Goal

Chapter 21 of `release/guide/ASSEMBLY.md` is one `OPEN` that says nothing is drawn. Everything in it is drawn now: the camera on its bosses, its flat cable, the two light
strips in their channels, the diffusers, the films and, since T-0472, the holder of the lens's film. A builder fits them from the page. The closing chapter waits on this one.

## Context

- `lanes/cad/findings/T-0472.md`, "How it goes together" (the lens's film: P-036, two prints); `human/bench/B-001-recognition-bench.md` step 2, the same steps on the bench stand
- `cad/parts/photo_station.py` (`camera_at`, `cam_holes`, `strips_at`, `films_at`), `cad/parts/_camera_cable.py`; `lanes/cad/findings/T-0274.md` (the cable's route), T-0269 and T-0453
- ICD-06 section 1 (what must face what, the crossed films); ICD-02 for the strips' wires; `release/bom/bom.csv` S-002, S-004, S-078
- Read chapter 21 and the chapters either side of it, not the whole guide; `lanes/docs/INBOX.md` for lines on the camera, the strips and the films

## Acceptance criteria

- [ ] Chapter 21 has the steps for the camera, its cable, the two strips and their wires, the diffusers, the strips' films and the lens's film, each with its Check and If not. The camera's four
      screws come before the lens film's cap, which covers them; no step has the builder press on the lens.
- [ ] The lens's film is turned until a shiny card's reflection of the strips is darkest. If that needs the lights on, the step stands where they can be switched on, or chapter 21 names the later step.
- [ ] The chapter's `OPEN` goes, and so does the closing chapter's wait on it; what still cannot be written (a part not drawn, a value from the bench) is an `OPEN` with its owner.
- [ ] The parts table and the tool table name the chapter where its pieces and tools are used; numbers carry evidence tags or their source.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass. Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Whether the camera's cable or the bay must be blackened (T-0474). Calibrating the camera. Any change to a part.

Created by R-20261226-2148-reviewer (2026-12-26) from review of T-0472 (#629).
