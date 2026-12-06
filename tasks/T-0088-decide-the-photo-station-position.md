---
id: T-0088
title: Decide where the photo station sits in the enclosed machine
lane: elec
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0013-camera-and-pi-placement.md, lanes/elec/findings/T-0088.md]
claimed_by: R-20261206-0920-worker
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
