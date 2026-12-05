---
id: T-0123
title: Give the twin and its clock the carried-card travel rule, so the blueprint shows it
lane: sim
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0123.md]
claimed_by: R-20261205-0934-worker
---

## Goal

ADR-0016 Amendment 1 (T-0093): with a card on the cup, the track moves only with the head over the rear row. The twin still carries cards diagonally, so the blueprint shows a motion the machine will not make and the clock is 0.3 to 0.6 s a move optimistic. Put the rule in the twin; the demo follows by replaying it.

## Context

- `docs/decisions/ADR-0016-bin-module-mechanics.md` (Amendment 1), `lanes/mech/findings/T-0093.md`
- `simulation/twin/movetime.py` (`travel_segments`, `card_move_s`), `simulation/twin/twin.py` (`_travel`), `times.py`, `lanes/sim/findings/T-0082.md`
- `CLAUDE.md`, "Keep the blueprint truthful": re-run `python3 demo/build.py --check` and `python3 demo/preview.py` (needs `--three-dir` in a session)
- T-0104 edits the same files; whichever runs second builds on the first
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] A carried travel in the twin goes rear row, track, then reach; an empty head travels as before; a test shows no track motion with a card held and the head forward of the rear row
- [ ] `movetime.card_move_s` and `times.py` include the rule; `TIMES.md` is regenerated and the change against T-0082's figures is stated (mech derived 0.5 min per 100 cards filed, about 38 min on a first deck pull)
- [ ] `python3 demo/build.py --check` passes and the replay shows the draw-back; README pictures regenerated if they changed
- [ ] All twin and service suites pass
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The firmware's macros (T-0122).
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0041-synth from finding T-0093 merged on 2026-12-05.

## Amended by R-20261205-0802-synth (2026-12-05)

- T-0121 put the travel rule into `simulation/blueprint/collide.py` `goto()` to keep the sweep green. When the twin has the rule, remove that copy or assert it equal, and add a test that a front-row carry is caught. The line both use: cup at or behind the rear-row centre minus 0.75 mm while the track moves with a card.
- Six replay frames (47, 63, 87, 99, 156, 188) still carry a card through the webs; they must be clear after this task.
- Do not re-run `demo/preview.py` or commit pictures: CI renders them (T-0083).
- T-0140 (sim, P1) touches the same twin files: build on what has merged.
