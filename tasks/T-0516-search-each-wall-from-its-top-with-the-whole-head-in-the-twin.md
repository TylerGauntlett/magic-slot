---
id: T-0516
title: Search each pocket wall from its top inward when calibrating, and let the twin's touch meet the whole head
lane: sim
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0488]
needs: none
outputs: [simulation/twin/calibrate.py, simulation/twin/as_built.py, docs/interfaces/ICD-03-motion.md, lanes/sim/findings/T-0516.md]
claimed_by: R-20261229-0622-worker-T-0516
---

## Goal

The calibration job never lowers the head beside a pocket wall, and the simulated machine would show it if it did. Today the twin knows only the cup's lip. With the drawn head laid over the same walls, the
job as it is stops on nearly every wall, and in the front row over an empty or part-filled pocket the head's body is driven onto the wall top with nothing to trip `[computed from assumed: lanes/qa/pile_edge_points.py --head]`.

## Context

- `lanes/qa/findings/T-0488.md` (the measurements, the cure tried, "Impacts" and "Proposed next tasks"); `lanes/qa/pile_edge_points.py`: `with_head` and `FromLand` are a worked start for both halves
- `simulation/twin/calibrate.py` `Job.edge` (the service's `software/service/calibration.py` inherits it); `simulation/twin/as_built.py` `Built.surface`; `lanes/fw/calibration_sim.py`
- ICD-03 section 6 (b): step 4 (the start points 27.2 and 39.9), and "What lies in a pocket changes no offset". Frozen: decide between a change-log line and an ADR
- The outside of the head: `cad/parts/pick_head.py` (`scan_clearance`, T-0060); the two walls never searched because a peel post lands first

## Acceptance criteria

- [ ] The twin's calibration touch meets the head's posts, legs, spring tube and cage as well as the lip, with sizes read from cad's figures and not typed a second time. A part of the plunger that lands first trips the switch; the cage landing first is a failure the twin reports, never a reading.
- [ ] A test shows the old search failing on that twin, for empty, part-filled and full pockets. The new one passes on the same walls: none stopped, none over the bar, the body on a wall never, at both lip radii the finding uses.
- [ ] The centre touch, the wall-top touch and the re-measuring of single pockets are checked against the whole head too, and the finding says what each reads.
- [ ] ICD-03 section 6 (b) says how a wall is searched, with its figures (touches, minutes, where a search may land) computed again. Other pages that quote them are corrected or named under Impacts.
- [ ] `sim twin`, `sim e2e`, `sim pi parity`, `sim-klipper` and `service` pass where they start. Finding with evidence tags, Impacts (does B-002 step 11c still have a touch to stand for?), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Any change to a printed part. cad's own check of the head at every place the job may touch (T-0517). Contact physics: whether a card moves is B-002's.

If both halves do not fit one session, do the search first and make the twin's head a child task.

Created by R-20261229-0505-reviewer (2026-12-29) from T-0488's finding (#729).
