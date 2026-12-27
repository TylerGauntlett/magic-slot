---
id: T-0478
title: Give the light strips' clips, the lights' two connectors and the camera's screws a place in the photo station
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0476]
needs: none
outputs: [cad/parts/photo_station.py, lanes/cad/findings/T-0478.md]
claimed_by: R-20261227-0347-worker-T-0478
---

## Goal

The assembly guide's photo station (chapter 20) cannot be built as drawn: the clip on a light strip's end (S-030) does not fit the channel the strip lies in, the two lever connectors of `W09`
have no place under the camera bin, and the camera's four screws are drawn as a kind that nobody buys. Settle all three before `bin_shell_cam` is printed.

## Context

- `lanes/docs/findings/T-0476.md`: Evidence (the clip's row, the screw's row), Impacts (cad), first proposed task; `release/guide/ASSEMBLY.md`, `grep -n "T-0478"` (steps 18.7, 20.4, 20.5)
- `cad/parts/photo_station.py`: `SEAT_*`, `BAY_*`, `strips_at`, `bay_furniture`, `PILOT_D`, `cam_holes`, `bay_checks`; `cad/parts/lens_film_cap.py` (the screw heads' room under the cap)
- ICD-06 section 1 (the 75 mm strips and where they shine), ADR-0013 Amendment 1, ADR-0019 decision 3 (no-solder joins); ICD-02 sections 7 and 8 (`W09`, the regulator's seat)
- The bay's channel runs from wall to wall (about 90 mm) and the strip is 75 mm. Our seller gives no size for the clip; a like one is 5.10 mm high

## Acceptance criteria

- [ ] A strip with its clip lies flat over its whole lit length: the drawing has room for a clip of a stated `[assumed]` size at the front of both channels, or the join is changed (for
      example leads soldered to the strip's pads, at the bench) with the reason. The strips' centres and heights in ICD-06 do not move, or ICD-06 changes in the same pull request.
- [ ] The two 221-413 have a drawn place that the closed camera bin does not press on and the floor lane stays free of; or the finding shows by arithmetic that lying on the regulator is enough.
- [ ] The camera's screws and their pilot are one kind the register holds, with length and head checked against the board, the post and the lens film's cap; F-008's uses in `lanes/bom/build_bom.py` follow
      (the guide takes four M2 × 10 today).
- [ ] The guide's three `OPEN`s that name this task go or say what is left, and a changed piece's picture and row follow. `cad`, `demo`, `bom`, `elec cables`, `release checks` and `guide pages` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The diffuser (vision, B-001 step 2). Blackening the bay or the cable (T-0474). The look at the lights when they are on.

Created by R-20261227-0217-reviewer (2026-12-27) from review of T-0476 (#637).
