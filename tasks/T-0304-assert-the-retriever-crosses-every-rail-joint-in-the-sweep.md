---
id: T-0304
title: Assert in the collision sweep that the cart and the top follower cross every rail joint
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0192]
needs: none
outputs: [simulation/blueprint/test_collide.py, lanes/sim/findings/T-0304.md]
claimed_by: R-20261222-1912-worker-T-0304
---

## Goal

T-0192's criterion 2 wanted the sweep to show the roller crossing the top-rail joint and the cart crossing the
track-rail joint. That was measured once with a script that was not committed (`lanes/cad/findings/T-0192.md`,
Evidence). Make it a permanent test, so a change that stops the retriever reaching past a joint fails CI.

## Context

- `lanes/cad/findings/T-0192.md` (Evidence, Impacts: sim, Proposed next tasks); `sync/reviews/T-0192.md`
- `simulation/blueprint/collide.py`: `exhaustive()`, `from_trace()`, `swept()`; the joints are at the column faces
  (`bin_shell.track_rail_pieces()`, `top_rail_pieces()`; x 432 at three columns)
- A cad test must not import `collide.py` (trigger-path gaps in `cad.yml`): the test belongs in `simulation/blueprint`

## Acceptance criteria

- [ ] `simulation/blueprint/test_collide.py` asserts that the cart's wheels and the top follower are swept across
      every rail joint the drawn wall has, in the exhaustive set and in the demo session's trace; shown to fail when the
      last reachable position is pulled short of the joint
- [ ] If the sweep can be run at two and four columns without the cad change T-0192 proposed
      (`assembly.build(columns=n)`), it is; otherwise the finding says so and proposes it
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Drawing the wall at other widths (cad)

Created by R-20261214-1535-reviewer (2026-12-14) from T-0192's review.
