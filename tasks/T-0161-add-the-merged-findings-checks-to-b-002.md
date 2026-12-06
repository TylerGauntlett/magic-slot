---
id: T-0161
title: Add the pump, polarity and firmware checks to the pick-rig bench request
lane: qa
phase: F1
status: todo
priority: 2
model: opus
depends_on: []
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0161.md]
claimed_by:
---

## Goal

Four merged findings ask B-002 for measurements it does not contain. Add them so one bench session answers them. `Status: requested` stays; nothing here is run by an agent.

## Context

- `lanes/app/findings/T-0149.md` (pump runs with no time limit while a fault holds a card, `[assumed]` continuous duty: C-248); `lanes/elec/findings/T-0052.md`; `lanes/fw/findings/T-0117.md`; `sync/runs/R-20261205-1809-synth.md`
- `human/bench/B-002-pick-rig.md`; `lanes/qa/thresholds.md` (TH-H1, TH-H2)

## Acceptance criteria

- [ ] B-002 gains: a continuous pump-run step (how long, what is read: case temperature, vacuum held; the pass mark `[assumed]`); the FAN output polarity check **in stage 2** (stage 1 uses no control board); the board's hole spacing by calipers; the lowest current at which the lift still lifts; a flash-and-version line in stage 2's setup (the pinned versions in `release/firmware/versions.env`)
- [ ] No step claims to measure an output's current *rating* (a bench cannot)
- [ ] Every new step cites only parts in the register, or names the row that is missing
- [ ] `thresholds.md`: a line checking `samples_tolerance` equals TH-H1 once T-0137's rework merges (write it conditional on that), with nothing restated that T-0137 still owns
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- B-001's three screen checks (T-0146, amended)
