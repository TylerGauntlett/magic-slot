---
id: T-0271
title: Clear the four false "in the head's path" notes for the photo station and the stale end-cap and rail words on the page
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [demo/, lanes/demo/findings/T-0271.md]
claimed_by: R-20261214-1504-worker-T-0271
---

## Goal

Two merges changed what the page says without the page's own words following. After T-0217 `demo/cad_positions.json` lists four conflicts (the camera, its lens and both light strips "in the path of the retriever's head") that the full collision sweep does not find; after T-0191 the cap is 82 mm and the wall 850 mm, while the page's text and `demo/build.py` still say 50.

## Context

- `lanes/cad/findings/T-0217.md`, `lanes/cad/findings/T-0191.md`; `sync/runs/R-20261211-0948-synth.md` (reviews of #306 and #297)
- `demo/cad_sync.py` (its coarse sweep), `demo/build.py` lines 243 and 757 (`endcap: 50` from the twin), `demo/components.json` lines 52 and 81 ("6 mm from each end wall")

## Acceptance criteria

- [ ] `demo/cad_positions.json` "conflicts" lists only what the collision sweep (`simulation/blueprint/collide.py`) also finds, or each remaining line is shown to be real; a test holds the two in step.
- [ ] The page's end-cap and rail text says what is drawn (82 mm cap, 850 mm at three columns); where a figure still comes from the twin's `ENCLOSURE_ENDCAP_MM` (50 until sim follows), the page takes it from cad's manifest or says which is which.
- [ ] `pytest demo/tests` passes with a browser in CI; the `demo` workflow is green on the pull request.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The twin's end-cap constant (sim, proposed, after mech's datum)
- Labels and wire lines (T-0218)
