---
id: T-0054
title: Choose the head spring and switch and extend B-002
lane: mech
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/mech/findings/T-0054.md]
claimed_by: R-20261201-2105-worker
---

## Goal

Finish the pick head's parts list so the G1 bench order is complete: choose the plunger spring and contact switch (item M-01), set the head stroke and peel-post geometry ranges, and add to B-002 the two checks ADR-0003 rests on (lift holds when unpowered; place error within ±0.75 mm).

## Context

- `docs/decisions/ADR-0002-pick-head.md`, `human/bench/B-002-pick-rig.md`
- `docs/decisions/ADR-0003-axes.md` (Consequences, "What would make us revisit it")
- `lanes/fw/findings/T-0015.md` (the switch is Klipper's probe; `PROBE_ACCURACY`)
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] Spring and switch chosen with verified part links, price and stock; switch repeatability figure cited or tagged assumed
- [ ] Stroke, preload and post geometry ranges stated for `cad`
- [ ] B-002 gains a lift-hold step and a place-accuracy step, each with what to record and a provisional threshold
- [ ] B-002 lists the lift-axis parts stage 2 needs (from ADR-0003) so T-0022 can price them
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- CAD of the head (a `cad` task follows this one)
