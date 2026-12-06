---
id: T-0088
title: Decide where the photo station sits in the enclosed machine
lane: elec
phase: F1
status: claimed
priority: 2
model: fable
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0013-camera-and-pi-placement.md, lanes/elec/findings/T-0088.md]
claimed_by: R-20261206-1105-worker
---

## Goal

Three documents put the photo station in three places: ADR-0013 in the plinth in front of the input pocket, the twin and demo under a floorless pocket behind the feed tray, ADR-0016 suggests the foot of the lift well (two storage pockets back). Choose one with `vision`'s constraints in hand and amend ADR-0013, before `cad` draws the input/output bin's floor (T-0061).

## Context

- `docs/interfaces/README.md` conflict 4; `docs/interfaces/ICD-06-vision.md` section 1 (working distance, lighting, background)
- `docs/decisions/ADR-0013-camera-and-pi-placement.md`, `docs/decisions/ADR-0016-bin-module-mechanics.md`
- `simulation/twin/params.py` (pocket roles 19 and 1), `demo/`
- CLAUDE.md: keep the blueprint truthful
- `lanes/elec/LANE.md`, `lanes/elec/INBOX.md`

## Acceptance criteria

- [ ] One position chosen, with the camera's working distance, the Pi's cable reach and the light path checked against the drawn or derived space there
- [ ] ADR-0013 amended with a dated note; the alternative and its cost recorded as a judgment call
- [ ] If the choice differs from the twin's layout, the finding lists the exact twin roles and demo changes as a proposed `sim` task (or makes them if they are a parameter change inside one file) so the blueprint follows
- [ ] Effect on storage pocket count and on a filing cycle's time stated
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1503-synth from the findings merged on 2026-12-04 (T-0020, T-0022, T-0023, T-0031, T-0033, T-0075).

## Amended by R-20261204-1828-synth (2026-12-04)

From T-0035 (`lanes/vision/RECORD.md`): the station needs 125 mm depth, a 143 × 82 mm view and about 130 mm width.

## Amendment (R-20261205-1809-synth, 2026-12-05)

From T-0142 and T-0042 (merged): the camera's 150 mm cable sets where the Pi can sit; re-run `lanes/elec/scripts/pi_reach.py` if the station moves. The synthetic camera's light model puts the card's short ends at 0.37 of the edge light with the strips as placed (bare strips, no shroud bounce, `[assumed]`), so B-001's evenness check may fail: weigh this when placing the strips. That model has a confirmed mirror bug (T-0157); use its numbers after the fix.

## Rework (review by R-20261206-1016-synth, 2026-12-06)

Pull request #195 was closed; start a fresh branch from `origin/task/T-0088` (the review is the last comment on #195). The position (19 over bay 1; by column, 7 over 1), the cable reach (119.8 / 132.8 / 145.8 mm), the storage count and the glare arithmetic were reproduced and stand. What failed:

- **The 3 mm floor is counted twice** (ADR-0013 lines 172-176, 183; finding lines 19-21, 25). ICD-01 section 2 and `params.POCKET_WALL_TOP_MM` put the wall top 40.8 mm above the bin's *underside* (Z 100): level 1's wall top is Z 140.8 and the card at travel height Z 142.8 (`cad/parts/photo_station.py` `machine_fit()` on `origin/task/T-0061` has it right). So: working distance at travel height 112.8 mm, not 115.8; lowering 2.8 mm (about 0.39 s), not 5.8 mm; a card at Z 140 is 0.8 mm inside the mouth; bay 1's wall top is Z 40.8.
- **Redo the two calls that rest on it.** Raising the camera 2.8 mm gives about 148.3 mm of cable at factor 1.45, which passes the 150 mm cable: the "rejected, fails 3 of 9" row is wrong. Weigh lowering the card, raising the camera and refocusing at 112.8 mm (about 2.5 % fewer px/mm) again and say which is cheapest to reverse.
- **Evidence.** 10.6 px/mm is the synthetic CI photo's resolution, not a figure derived at 110 mm; the camera is planned at 31.5 px/mm (`lanes/vision/RECORD.md` lines 62, 138). Drop "recognition is already short" as the reason, or support it.
- **Impacts** must name the text this decision makes stale: `docs/ARCHITECTURE.md` (the camera paragraph near line 147), `lanes/vision/RECORD.md` lines 78-82, and what T-0061's drawn stand has differently (strips 60 mm out and 40 mm under against ±29.9 mm with crossed polarisers; lens 18 mm above its floor against Z 30; cable out of the −y end wall against a floor slot in front of y 128).
- Model `fable`: the first run fell short on a chain of reasoning (ADR-0024).
