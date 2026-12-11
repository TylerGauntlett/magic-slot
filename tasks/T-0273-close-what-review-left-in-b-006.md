---
id: T-0273
title: Close what review left in bench request B-006 before Tyler prints from it
lane: qa
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [human/bench/B-006-base-joint.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0273.md]
claimed_by: R-20261211-1115-worker-T-0273
---

## Goal

B-006 (T-0230, #308) is merged and is `Status: requested`: its Part A needs two base prints and nothing bought, so Tyler may start it at any time. Review left five small defects in the page. After this task a cold reader can run it without guessing.

## Context

- `human/bench/B-006-base-joint.md`, `lanes/qa/findings/T-0230.md`, `sync/runs/R-20261211-0948-synth.md` (review of #308)
- `lanes/cad/findings/T-0187.md` (only the tongue is recorded as printing without support), `lanes/cad/findings/T-0191.md` (the cap's leaf and stop are drawn now: steps 3.6 to 3.8 no longer wait)

## Acceptance criteria

- [ ] Line 108's "no supports and no brim" is tagged `[assumed]` or shown from the CAD for the latch arm and the pins, which overhang the right face.
- [ ] Part B says to part the two bases before step 3.1 seats the contacts on the joint faces (Part A ends "leave them latched").
- [ ] The tool list names what cuts S-023; step 2.6 gives a way to read a 0.20 mm step with calipers on the 0.84 mm tip line, or changes the reading.
- [ ] "Nothing is wasted if they pass" says it holds only while cad has not changed the base; TH-J2k's tag carries its URL and date; the finding's and run log's warning counts agree.
- [ ] Steps 3.6 to 3.8 name the cap as T-0191 drew it (82 mm, the leaf 57 × 2 mm, the stop face) and add the check T-0191 asks of this bench: that the leaf prints straight and survives.
- [ ] The page stays `Status: requested` with no verdict; `python3 lanes/qa/release_checks.py` and `python3 meta/board.py validate` pass; this task merges `main` first if T-0234 has edited the bench pages.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- A twin option for the gap model (dropped: T-0177 covers it)
