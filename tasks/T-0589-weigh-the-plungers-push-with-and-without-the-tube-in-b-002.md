---
id: T-0589
title: Have B-002 weigh the plunger's push with and without the air tube tied at the head
lane: qa
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0558, T-0586]
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/findings/T-0589.md]
claimed_by:
---

## Goal

The push of the tube's bow on the plunger is a calculation with an assumed stiffness (T-0558). Whether it may stay is decided by a scale. B-002 step 18 weighs the head once and does not say whether a tube is on it. After this task the page takes both readings and says what each one decides.

## Context

- `lanes/cad/findings/T-0558.md`, Evidence, Impacts (`qa`) and "Waiting on the physical world"; T-0586's finding: the tube's way as it is built
- `human/bench/B-002-pick-rig.md`: build steps G and H, step 18, TH-P10 and the row "Push on the stack when the switch trips"; the place where the page refuses a head printed before T-0408

## Acceptance criteria

- [ ] Step 18 reads the scale at the trip and at full travel twice: with no tube in the fitting, and with the tube tied in the mount plate's guide at the length the finding gives. The results table has a row for each, with a pass mark.
- [ ] The page says what a fail of the second reading alone means (the bow, not the spring), and which task takes it.
- [ ] It says how the tube is set at the tie on the hand rig, where there is no beam, and refuses a `pick_head_mount` without a guide where it refuses the older heads.
- [ ] `bom`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The head's shape (T-0586). The rig's handle (T-0568).

Created by R-20261231-0807-reviewer (2026-12-31) from the review of T-0558 (#823).
