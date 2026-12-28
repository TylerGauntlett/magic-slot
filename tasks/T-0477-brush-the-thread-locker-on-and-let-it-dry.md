---
id: T-0477
title: Say in the guide that the thread locker is brushed on and dries before the screw goes in
lane: docs
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0350]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0477.md]
claimed_by: R-20261228-2045-worker-T-0477
---

## Goal

Four steps of the assembly guide name the new thread locker, S-088, and three of them still ask for "one drop". S-088 has to be dry before its screw goes in: wet, its solvent attacks printed PETG.

## Context

- `lanes/bom/findings/T-0350.md`: "The joints", "What the guide should tell the builder" (four rules, the text to use) and "S-024" (the order of the parts in a wheel)
- `release/guide/ASSEMBLY.md`: `grep -n -i "thread locker\|two bottles"` (steps 3.12, 11.6, 11.7 and 15.3, and the start of chapter 11); the `OPEN` on the parts inside one wheel, before step 3.9

## Acceptance criteria

- [ ] The builder coats all five screws ahead of time and is told so before chapter 3 needs the first: the least drying time and the better one, and how to keep it off the prints.
- [ ] Steps 3.12, 11.6, 11.7 and 15.3 use the dry screw. They say that it turns stiffly all the way and that the light pull comes only after the head sits. No step asks for a drop.
- [ ] A builder who uses an ordinary liquid thread locker instead is told what it can do to a print and how to keep it off.
- [ ] "Two bottles" in chapter 11 is right for S-088 and S-074, each with its own rule.
- [ ] Step 3.9's `OPEN` on the order inside a wheel is closed with T-0350's source; it is another shop's manual for the same wheel, and the guide says no more than that.
- [ ] `check_guides.py`, `bom`, `release checks` and `guide pages` pass (`ThreadLocker` in `lanes/bom/test_build_bom.py` reads the four Parts lines); numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Which thread locker is bought. The torques of ADR-0016.

Created by R-20261227-0037-reviewer (2026-12-27) from review of T-0350 (#634).
