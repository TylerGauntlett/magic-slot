---
id: T-0634
title: Have the pick rig's cycle script print TH-T4 as step 12 asks it
lane: fw
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0622, T-0628]
needs: none
outputs: [lanes/fw/pick_cycles.py, human/bench/B-002-pick-rig.md, software/service/moonraker_live/pick_rig.py, lanes/fw/findings/T-0634.md]
claimed_by:
---

## Goal

TH-T4 is now the typical cycle less the pump, and the longest cycle picked at the first try. The script still prints the whole cycle and the worst of all, so a person has to work the mark out by hand from the log. After this task the script prints the two figures the record row asks for.

## Context

- B-002 step 12, "For TH-T4", and the record row; `lanes/qa/thresholds.md` rows TH-T4 and TH-P7; `lanes/fw/pick_cycles.py`: `grep -n TH-T4`

## Acceptance criteria

- [ ] The script prints TH-T4's typical figure less the pump and its worst over first tries, by the rule of step 12, and its log has a column that says when a touch was taken again. The whole cycle is still shown.
- [ ] Step 12 tells the person to copy the line instead of working it out. No mark moves.
- [ ] A test in `bench pages` holds the printed figures to the log's lines, with at least one second try and one touch taken again among them.
- [ ] `bench pages`, `release checks` and `board` are green. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

Created by R-20270102-2048-reviewer (2027-01-02) from the review of T-0622 (#930). The order point does not wait for it.
