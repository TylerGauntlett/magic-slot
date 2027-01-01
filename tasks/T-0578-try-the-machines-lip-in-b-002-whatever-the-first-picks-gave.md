---
id: T-0578
title: Have B-002 try the machine's 0.5 mm separator lip once even when the picks without a lip all passed
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0528]
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/findings/T-0578.md]
claimed_by: R-20270101-1838-worker-T-0578
---

## Goal

Every bin of the machine has a 0.5 mm lip on each pocket's rear wall. B-002 step 5 starts without a lip and step 8 tries the lips only after a double or a drop, so a stage 1 that passes at once would pass a wall the machine does not have. After this task B-002 ends stage 1 with 100 picks past the machine's own lip, whatever steps 5 to 7 gave.

## Context

- `lanes/cad/findings/T-0528.md`: the Result and "What else B-002 cannot start without"; `cad/parts/pocket_study.py` `_lip()` (the lip's size and which wall it is on)
- `human/bench/B-002-pick-rig.md` steps 5 to 9, TH-P9's row in the results table and "What stage 1 decides"; `lanes/qa/thresholds.md` TH-P9
- The lip inserts (P-006) are drawn by T-0579. Name them by number; the step does not wait for the drawing

## Acceptance criteria

- [ ] Stage 1 asks for 100 picks with the best post and the 0.5 mm lip on the wall the machine has it on, also when everything passed without; the page says which reading then decides TH-P9.
- [ ] The results table has a place for that reading, and TH-P9 in `thresholds.md` says the same as the page. The pass mark itself does not move, or the finding says why.
- [ ] The page says what to do when the picks pass without the lip and fail with it (which part changes, and who draws it).
- [ ] `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Drawing the inserts (T-0579). Changing the machine's lip.

Created by R-20261231-0053-reviewer (2026-12-30) from T-0528's finding (#812).
