---
id: T-0622
title: Settle the pick rig's 8 s cycle mark (TH-T4) against the lift speeds the firmware is set to
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0596]
needs: none
outputs: [lanes/qa/thresholds.md, human/bench/B-002-pick-rig.md, lanes/qa/RECORD.md, lanes/qa/findings/T-0622.md]
claimed_by: R-20270102-1918-worker-T-0622
---

## Goal

TH-T4 asks a typical lift-rig cycle of 8 s or less. T-0596 ran the cycle on the simulated board: 9.3 s with a pump that grips and lets go at once, 11.6 s with nearly empty pockets, by the speeds of `machine.cfg` alone.
B-002 would report a failure that says nothing of the head. After this task the mark is one a sound rig can meet and a slow one misses, or the page says which speed has to be raised first.

## Context

- `lanes/fw/findings/T-0596.md`, Evidence and Impacts; `lanes/fw/pick_cycles.py` (`cycle_s`: what it counts, the person's sliding left out)
- `lanes/qa/thresholds.md`: `grep -n 'TH-T[1-4]\|TH-P7'`; B-002 steps 12, 28 ("8 s a cycle") and 34 (the faster lift), and its record row TH-T4
- `simulation/klipper/config/machine.cfg` (`max_z_velocity`, `max_z_accel`, the two touch speeds); `TIMES.md` (the twin's clock: what one card move takes there)

## Acceptance criteria

- [ ] The cycle is broken down into its moves (two touches, two lifts, grip, vent) at the configured speeds, for a full and a nearly empty pocket, from `machine.cfg`'s values and not copied from the finding; it agrees with T-0596's two figures or says why not.
- [ ] TH-T4 has a typical and a worst mark that follow from that and from TH-T2, with the margin stated, or it stays and B-002 says to run step 34 first. Whatever else rests on the 8 s (TH-P7's reason, TH-T2's travel share, step 28's hours, the report's row) agrees.
- [ ] If the twin's card move takes the cycle as shorter than the firmware makes it, the finding says so and proposes the `sim` task; Q-008's 30 minutes are not touched here.
- [ ] `board` and what starts are green. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing the lift's speeds: B-002 step 34 measures how fast it can go.

Created by R-20270102-0548-reviewer (2027-01-02) from the review of T-0596 (#899).
