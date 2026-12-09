---
id: T-0129
title: Work out the lift's homing over-travel against the 1.9 mm headroom
lane: fw
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/fw/findings/T-0129.md, docs/interfaces/ICD-03-motion.md, lanes/fw/home_overtravel.py]
claimed_by: R-20261209-0623-worker-T-0129
---

## Goal

The collision sweep (T-0081) found that after `HOME` trips the ceiling switch the beam band sits 0.38 mm under the bin above: the 1.9 mm lid clearance less the switch's 1.5 mm trip travel. If the lift's stop after the trip exceeds what is left, the band touches. Work out the budget and say what must change if it does not close.

## Context

- `lanes/demo/findings/T-0081.md` (the clearance table, `home` row)
- `docs/decisions/ADR-0020-*.md` (homing upward on one switch), `docs/interfaces/ICD-03-motion.md` sections 4 and 5
- `lanes/bom/findings/T-0077.md` (D2F-01FL-D: operating force 0.74 N; look up its pre-travel and over-travel)
- `simulation/klipper/config/machine.cfg` (homing speeds, second approach, retract)
- `lanes/fw/LANE.md`, `lanes/fw/INBOX.md`

## Acceptance criteria

- [x] The switch's pre-travel, over-travel and movement differential from its datasheet `[verified: url, date]`; the stop distance at each homing speed from the configured acceleration and step timing
- [x] A worst-case stack-up against the headroom, swept across the `[assumed]` values, naming the value that breaks it
- [x] If it does not close with margin: the cheapest change (slower second approach, a lever, where the switch sits) as a judgment call, with the ICD-03 lines changed and the impact on `HOME` time
- [x] A threshold and a B-002 stage 2 step proposed to `qa` in the finding
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0156-synth from finding T-0081.
