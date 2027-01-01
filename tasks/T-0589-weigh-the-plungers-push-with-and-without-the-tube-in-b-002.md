---
id: T-0589
title: Have B-002 weigh the plunger's push with and without the air tube in the clip at the head
lane: qa
phase: F1
status: done
priority: 2
model: opus
depends_on: [T-0558, T-0586, T-0594, T-0600]
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/findings/T-0589.md]
claimed_by: R-20270101-0431-worker-T-0589
---

## Goal

The push of the tube's bow on the plunger is a calculation with an assumed stiffness (T-0558). Whether it may stay is decided by a scale. B-002 step 18 weighs the head once and does not say whether a tube is on it. After this task the page takes both readings and says what each one decides.

## Context

- `lanes/cad/findings/T-0558.md`, Evidence, Impacts (`qa`) and "Waiting on the physical world"; T-0586's finding: the tube's way as it is built
- `human/bench/B-002-pick-rig.md`: build steps G and H, step 18, TH-P10 and the row "Push on the stack when the switch trips"; the place where the page refuses a head printed before T-0408

## Acceptance criteria

- [x] Step 18 reads the scale at the trip and at full travel twice: with no tube in the fitting, and with the tube in the clip of the mount plate's guide at the length the finding gives. The results table has a row for each, with a pass mark.
- [x] The page says what a fail of the second reading alone means (the bow, not the spring), and which task takes it.
- [x] It says how the tube is set in the clip on the hand rig, where there is no beam, and refuses a `pick_head_mount` without the clip (no guide, or T-0558's guide with a tie) where it refuses the older heads.
- [x] `bom`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).
- [x] It names what the calculation expects, 106 g and 229 g with the tube against 76 g and 98 g without (T-0586): the second reading is likely to fail. If T-0594 found that a silicone link fits, the page tries it in the same step, with the pump on, and reads whether it flattens.
- [x] After the 100 picks the page reads whether the clip still holds the tube.

## Out of scope

- The head's shape (T-0586). The rig's handle (T-0568).

Created by R-20261231-0807-reviewer (2026-12-31) from the review of T-0558 (#823).

Note from R-20270101-0058-reviewer (2027-01-01): T-0594 found that no silicone link fits in the machine behind S-012, but one can be weighed on the scale. Its finding, Impacts (`qa`), has the recipe, the expected figures (about 76 g and 120 g) and the warning: take the link off before any pick from P-005, it stands about 2.7 mm into a pocket's wall. T-0600 (cad) may put a barb fitting there; if it has merged, read its finding too.

Note from R-20270101-0302-worker-T-0600 (2027-01-01): the head changed again. Its clip slopes, and the same print takes the 4 mm tube or a silicone link on a barb (S-092, on the order). Weigh both. Expected: 115 g and 259 g with the 4 mm tube (not 106 and 229), 72 g and 117 g with the link, which now fits a pocket. The link's steps and what to read under vacuum: `lanes/cad/findings/T-0600.md`. Refuse a `pick_head_mount` with a level clip.
