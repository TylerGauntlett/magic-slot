---
id: T-0286
title: Correct C7's assembly order, check the nut slot's front wall and the web's sweep, and name the bridge's stall case
lane: mech
phase: F1
status: todo
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/, docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/findings/T-0286.md]
claimed_by:
---

## Goal

T-0246 (#324) merged with all six criteria met. Its review left four points in C7 that cad (T-0248) and docs would otherwise build on.

## Context

- `lanes/mech/findings/T-0246.md`, ADR-0016 Amendment 3 C7, `lanes/mech/section_check.py`, `sync/runs/R-20261213-0914-synth.md` (the review)
- From review:
  1. **The finding's assembly order cannot be done.** The flange's screw heads face +x at x 32.5, at b − 25.5; the motor body (x from 34.5, b − 12 to b − 63, y 196 to 224.2) covers them with 2 mm. The flange goes on first, then the motor. docs has been told not to copy the order.
  2. The front nut slot (y 196.9 to 202.1) leaves 0.9 mm to the block's front face at y 196; no row checks it and the block's own rule is 1.0 mm.
  3. The bridge's stall rows use the rear row (366 N) without saying why. The reviewer's estimate: the front row with the follower's relief is about 293 N (covered); without the follower about 1,049 N (ledge 10.8, tongue 20.6 MPa) `[reviewer's estimate, not in the repo]`.
  4. The web raised to z +8 and the rib are new swept volume along the track; only the root block is checked against them. C7 gives the rib's y and z but not its x extent.
  5. Small: "about 18 MPa" for the through hole is typed, not computed (the reviewer's simple section gives 16.7); `[measured: this run]` in the finding is not an allowed tag; "one source" for the head's mass is declared, and cad enforces it in T-0248.
- T-0287 also edits `section_check.py` (other rows) and T-0247 edits mech's files: merge `main` first.

## Acceptance criteria

- [ ] C7 states an assembly order that can be done (say which screw goes in before which part hides it), and `section_check.py` has a row that fails if a part covers a screw that must go in after it.
- [ ] A row holds the nut slot's wall to the block's front face; if 0.9 mm stays, C7 says why it is enough, otherwise the slot or the screw line moves (cad has not drawn it yet).
- [ ] The bridge's rows name the stall case they use and why; the figure without the follower is computed in the script, not copied from the review.
- [ ] The rib's x extent is stated, and a row checks the web and rib against everything they pass along the track's travel, not the root block only (or the finding says exactly what cad's sweep must check in T-0248).
- [ ] Point 5 corrected. Every number that matters carries an allowed evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing any of it (T-0248); the screws' register rows (T-0285)
