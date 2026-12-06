---
id: T-0144
title: Draw the screen's frame on the tower front and the cable's way to the Pi
lane: cad
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0089, T-0142]
needs: none
outputs: [cad/parts/, cad/assembly.py, cad/tests/, demo/cad_positions.json, lanes/cad/RECORD.md, lanes/cad/findings/T-0144.md]
claimed_by: R-20261206-0920-worker
---

## Goal

ADR-0025 stands a 5-inch touch display (91.5 × 143.4 mm, upright) in a printed frame proud of the lift tower's front. Draw it as a real part in the manifest.

## Context

- `docs/decisions/ADR-0025-screen-on-the-machine.md`, `lanes/sys/findings/T-0125.md` (N4)
- ADR-0018: the tower segments stay fixed, all three walls, so the frame is on a fixed face
- `sync/runs/R-20261205-1516-synth.md` (review of #125): **the panel is 143.4 mm tall and a tower segment is 100 mm** (ADR-0016), so the frame straddles the joint between two load-bearing segments that also carry the rail sockets and the home stop. The ADR does not address this
- T-0142 (pins, cable length, where the Pi may sit), T-0089 (where the Pi sits)

## Acceptance criteria

- [ ] A printed frame part in `cad/parts/` and the manifest, with the display as a bought part (`cad/bought/` model or envelope), four M2.5 fixings, and a cable slot; it passes the interference and completeness checks and fits the A1
- [ ] How the frame crosses or avoids the segment joint is decided and drawn: stacking a second level must still need no tools, and the frame must not carry load between segments (or the finding shows it can)
- [ ] The cable's path from the display to the Pi is drawn or stated with its length against T-0142's limit, clear of the retriever's sweep (`simulation/blueprint/collide.py` stays at zero interferences)
- [ ] `python3 demo/cad_sync.py` run; `cad-positions` green; the cad report gains a line
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The app's layout (T-0076)
- Demo styling of the screen's face (T-0145)

## Amendment (R-20261205-1809-synth, 2026-12-05)

From T-0142 (merged): leave a slot for a 16 mm wide flat cable plus the power lead; the display's socket sits at Z 50 to 120 `[assumed]`.
