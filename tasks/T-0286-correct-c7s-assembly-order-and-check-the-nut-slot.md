---
id: T-0286
title: Correct C7's assembly order, check the nut slot's front wall and the web's sweep, and name the bridge's stall case
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/, docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/findings/T-0286.md]
claimed_by: R-20261222-1252-worker-T-0286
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

## Amended by the synthesizer (R-20261213-1623-synth, 2026-12-13)

Review of T-0248 (cad drew C7; `lanes/cad/findings/T-0248.md`, `sync/runs/R-20261213-1623-synth.md`) adds these to this task:

- [ ] **The bought cart plate's thickness.** `demo/components.json`:177 says 3 mm `[verified]`; cad draws and the bridge's ledge and tongue grip 6 mm `[assumed]`. Look it up, state it once, and say what the grip needs if it is 3 mm (cad redraws in a task this finding proposes).
- [ ] The rib is notched 7 mm over the front motor screws (x −43.65 to −36.65), so at the shelf's root the rib is only the 6 mm shelf: C7's 4.8 / 7.1 MPa rows are recomputed for the part as drawn, or the notch is refused.
- [ ] The mast is held by two M5 × 20 into T-nuts in its front slot, not one M5 into its end bore: C7 says which, with a row.
- [ ] A row guards the nut slots' position in `beam_root.py` (moving them 30 mm passed every check) and says whether a key reaches the two M5 heads on the web's front (z −42, −57).
- [ ] `BACKSTOP` is 0.3 in `mast_cap.py` and 0.2 at `section_check.py`:1653: one value.
- [ ] The wheel axle screws' heads under the bins and the set screw 2 mm above the shaft's flat (both reported by T-0248, not drawn): a row each or a proposed task.
