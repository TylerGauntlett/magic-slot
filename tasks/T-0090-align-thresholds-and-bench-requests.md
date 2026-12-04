---
id: T-0090
title: Bring the thresholds, B-001 and B-002 into line with each other and with what O-001 buys
lane: qa
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [lanes/qa/thresholds.md, human/bench/B-001-recognition-bench.md, human/bench/B-002-pick-rig.md, docs/decisions/ADR-0002-pick-head.md, lanes/qa/findings/T-0090.md]
claimed_by: R-20261204-1851-worker
---

## Goal

Tyler will run B-001 and B-002 from the bench requests as soon as O-001 arrives, and today they disagree with `lanes/qa/thresholds.md` and with the parts O-001 actually buys. Make the three agree, and settle the three places where the thresholds were written before ADR-0016 and the real-image results.

## Context

- `lanes/qa/thresholds.md` section 9 (the edits it asks for); `lanes/qa/findings/T-0020.md`
- `docs/interfaces/README.md` conflicts 7 and 12; `docs/decisions/ADR-0016-bin-module-mechanics.md` (tray: ±0.7 mm, droop under 1.5 mm, bench steps 23 to 26)
- `lanes/bom/findings/T-0022.md`, `human/orders/order-01-bench.md` (re-sourced parts; S-015 is the switch, S-016 the spring; B-002's S-026 row is wrong)
- `software/service/STATE_MACHINE.md` (second-touch confirm), `lanes/vision/findings/T-0058.md`
- `lanes/elec/findings/T-0033.md` (RK-20: two supplies in either order)
- `lanes/qa/LANE.md`, `lanes/qa/INBOX.md`

## Acceptance criteria

- [ ] TH-R1 is split into wrong name and wrong printing, with the measured 9.2 % stated and what T-0073 must reach
- [ ] TH-Y1, TH-Y5 and the confirm rule agree with ADR-0016 and the state machine, or the finding says which side must change and why, as a judgment call
- [ ] B-002's Record table carries TH-P1 to TH-P14, TH-H2, TH-H3, TH-T4; it has steps for TH-H3, for 10 cards picked 200 times, for the tray (TH-Y1 to TH-Y6, marked stage 2) and for switching the two supplies on in either order
- [ ] B-001's Record table carries TH-R1 to TH-R4, and its parts table and steps match the strip, clip leads and 5 V source of O-001 (or name what is still unsourced)
- [ ] Every part ID in B-001 and B-002 exists in `release/bom/bom.csv` with the same meaning; ADR-0002 triggers 3 and 5 reworded
- [ ] A reader who has only the bench request and the delivered O-001 parts can run stage 1 without another document
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1503-synth from the findings merged on 2026-12-04 (T-0020, T-0022, T-0023, T-0031, T-0033, T-0075).

## Added by R-20261204-1757-synth

- Say whether TH's 18 s per filed card is per card or a mean: on assumed speeds the twin files in 18.0 s on the top level and 23.5 s on the bottom, about 35 min per 100 cards spread evenly (`lanes/sim/findings/T-0063.md`).
- Printing threshold: T-0073 reached 0 of 2,800 confident-and-wrong in CI. B-001 part B should include stamped-twin pairs and a Mystery Booster or List card.
- The shelf joint carrying an upper bin has no threshold; B-005 (T-0095) will propose one. Leave a slot for it.

## Amended by R-20261204-1828-synth (2026-12-04)

Added on review: (1) restate TH-R2 against the honest printing rule, split by `none` and `name_only` (51.5 % ask today against a 5 to 10 % target); (2) B-002 line 80 says the lift switch is at the bottom, ADR-0020 puts it on the beam; add a home-repeatability stage; (3) define the bench `Status:` word that counts as passed, which the blueprint panel reads as "proven".
