---
id: T-0328
title: Take the top rail's 0.5 mm of play out at the tower socket with a rear pad that is set to touch the rail
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/parts/bin_shell.py, lanes/mech/section_check.py, docs/interfaces/ICD-01-mechanical.md, lanes/cad/findings/T-0328.md]
claimed_by: R-20261223-0109-worker-T-0328
---

## Goal

Nothing holds the top rail's tower end until the follower's push has moved it 0.5 mm back onto the socket's rear pad. By
mech's sum that lifts the cup by up to 0.25 mm at bin column 0's first pocket column, over the 0.15 mm height check
`[derived from assumed: finding T-0297]`. When this is done the rail's tower end is backed from the start, whatever length
the frames print at.

## Context

- `lanes/mech/findings/T-0297.md` (Result; Impacts: cad); ICD-01 section 5, row "Top guide rail"; `section_check.py` block "T-0297"
- `cad/parts/bin_shell.py` `_rail_socket()`, `SOCKET_Y_PLAY`, `_top_rail_checks()` (it asserts the play on both faces)
- Why the play is there: a frame printed 0.23 % long or short must not bend the rail (`lanes/cad/findings/T-0252.md`)
- `release/guide/ASSEMBLY.md` steps 11.7 and 11.8 (the rail goes in from above, then is pushed to the stop)

## Acceptance criteria

- [ ] The rear pad can be set to touch the rail over the whole ±0.5 mm of play (mech suggests an M3 screw through it), and the
      setting is reachable with the rail in and the lids and back covers off; or the finding shows a cheaper way that leaves no play.
- [ ] The rail still drops in from above and slides to its stop; the snap still holds it; the front web may keep its 0.5 mm.
- [ ] `_top_rail_checks()` checks the new state; the "T-0297 cup height" row of `section_check.py` is restated so that it now holds,
      and a planted value that brings the play back fails; ICD-01's row and its "Open in this draft" line say what is drawn.
- [ ] The stale comments go: `cad/parts/retriever_envelope.py` ("part 12 still checks ADR-0016's 800 mm rail") and
      `cad/parts/bin_shell.py` ("part 12's centred 800 mm rail").
- [ ] `cad`, `demo` / `collide` and `sim-klipper` pass; every number that matters carries an evidence tag.
- [ ] Finding written with Impacts (bom: the screw, if one; docs: the setting step), Proposed next tasks and Judgment calls.

## Out of scope

- The frames' own fit and the step at the seam (B-006)

Created by R-20261222-1912-reviewer (2026-12-22) from T-0297's review.
