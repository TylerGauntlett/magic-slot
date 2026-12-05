---
id: T-0069
title: Place the tray latch, release paddle and seated switch; add the tray steps to B-002
lane: mech
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, human/bench/B-002-pick-rig.md, lanes/mech/findings/T-0069.md]
claimed_by: R-20261205-1812-worker
---

## Goal

ADR-0016 chose a spring-loaded hook released by a press, but the drawn bin has no pocket for it: the wall behind a tray is 4.4 mm thick. Give `cad` an envelope it can cut, and put the four tray bench steps into B-002 now that the tray is drawn.

## Context

- `docs/decisions/ADR-0016-bin-module-mechanics.md` (Trays; bench steps 23–26)
- `lanes/cad/findings/T-0065.md`, `cad/parts/bin_shell.py`
- `lanes/app/findings/T-0059.md` (the service must read each tray's switch)
- `lanes/mech/findings/T-0054.md` (D2F switch, spring)
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] Hook, spring, release paddle and switch each have a position and envelope in the input/output bin's coordinates, checked against the drawn wall thicknesses
- [ ] One switch per tray or three in series is decided together with what the service needs (which tray is open), with the cost to switch
- [ ] Steps 23 to 26 are in `human/bench/B-002-pick-rig.md` with the printed parts they need and what to record; nothing already in B-002 is renumbered
- [ ] Parts are named by search-verified links or tagged [assumed] with a `bom` task proposed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1757-synth

- T-0067 removed the tray's push tab and lowered the tray face 6.4 mm: the latch release is now entirely this task's.
- Tray floor height is being settled in ICD-01 by T-0094 (4.8 mm drawn, 9.0 mm in ICD-01); design to the drawn 4.8 mm and say so.

## Amended by R-20261204-1828-synth (2026-12-04)

From T-0068: a tray finger 34 mm off centre does not work; the umbilical has 1.0 mm to the back panel. From T-0072 (ADR-0020): the lift homes upward on a switch on the beam, with a fixed stop in the tower; place both. Amend ADR-0016.

## Amended by R-20261204-1903-synth (2026-12-04)

From T-0079: the tray hook, release paddle, spring seats and seated switches have no drawn seat; say where each goes so `cad` can draw them. From T-0090: B-002 now carries the tray steps (23 to 26, 31, 32) and TH-Y7 (release under 150 g, pop at least 10 mm, 20 of 20 by the head); the criterion "add the tray steps to B-002" is met by checking those steps against your placement and proposing changes to `qa`. T-0103 draws 8 springs S-016 and 7 switches against 2 and 2 in the register: state the real counts for `bom`.

## Amended by R-20261205-1624-synth (2026-12-05)

- From T-0133: the tray springs as drawn (S-016 fitted at 33 mm) push the tray 5.1 mm, against ADR-0016's 18 mm pop; 18 mm needs a fitted length of 20 mm or less, about 2.5 N on the hook against 2.9 N holding `[derived from assumed]`. Settle the fitted length here. Use demo's `cad/bought` d2f and s016 models for the switch and spring (the switch's real body is 12.8 × 5.8 × 6.5 mm, not the 20 × 6.4 × 10 box).
