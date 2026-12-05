---
id: T-0153
title: Amend ADR-0018 to the covers as drawn, with one honest figure for what may sit on the lid
lane: mech
phase: F1
status: claimed
priority: 2
model: fable
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0018-access-for-jams.md, lanes/mech/cover_check.py, lanes/mech/RECORD.md, lanes/mech/findings/T-0153.md]
claimed_by: R-20261205-2357-worker
---

## Goal

The covers are drawn (T-0124) and differ from ADR-0018: lids 5 mm and 332 g (not 3 mm, 198 g), 8.8 N to lift, pair gap 2.1 mm with the partner magnet in a printed keeper behind the rail's lips, butt seams, machine 275 mm tall, and sensors that cannot sit where the ADR puts them. The ADR's "5 kg on top clears" no longer holds. Bring the decision and its check in line, and state one load figure.

## Context

- `lanes/cad/findings/T-0124.md`, `lanes/mech/findings/T-0126.md` (rail sag 1.13 mm per 5 kg)
- `sync/runs/R-20261205-1624-synth.md` (review of #139: about 2.2 kg lid limit and the gap closing near 2.9 kg, reviewer's arithmetic)


## Acceptance criteria

- [ ] ADR-0018 gains an amendment with the drawn figures; superseded figures are marked, not deleted
- [ ] One stated limit for a load on a lid and on the rear edge, counting lid sag, rail sag and seat drop, with the value that would break it; if under what Tyler would expect of a stackable machine, say so as a judgment call with the cost of stiffening
- [ ] `cover_check.py` prints the drawn lid (332 g, 8.8 N) and reads cad's constants instead of restating them
- [ ] Magnet pull stays `[assumed]` and is named as a bench item (a magnet-pair coupon, no purchase beyond S-041)
- [ ] The mech report's cover paragraph is updated
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Sensor choice (T-0071)
- Redrawing covers (cad)

## Amendment (R-20261205-2131-synth, 2026-12-05)

ADR-0027 (merged) narrows the lids to 196 mm, one per column, and carries the top rail on a joint frame and post at every joint: the lid load figure must be stated for that span, not the 772 mm one. T-0147 (merged) gives 2.3 kg at the centre and 3.5 kg at the rear edge for the lid as drawn today (`lid_load_kg()`); use one figure and say which. If T-0166 has not merged, state the figure for today's drawing and name what will change.
