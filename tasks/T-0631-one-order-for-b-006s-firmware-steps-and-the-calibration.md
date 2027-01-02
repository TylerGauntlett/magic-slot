---
id: T-0631
title: Give B-006 steps 4.1 to 4.4 and 4.12 one place against the wall's calibration, the same on B-006 and B-007
lane: qa
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0620]
needs: none
outputs: [human/bench/B-006-base-joint.md, human/bench/B-007-first-build.md, lanes/qa/findings/T-0631.md]
claimed_by:
---

## Goal

B-006's own table puts step 4.12 (the track motor slips on purpose) "straight after 4.4, before the app calibrates the wall". B-007's table puts B-006 steps 4.1 to 4.4 after S-7.3, when the wall is already calibrated, and does not name 4.12 at all.
A person who follows B-007 calibrates, runs an hour of passes, slips the motor and has to calibrate again, or never does 4.12. After this task both pages give one order.

## Context

- `human/bench/B-006-base-joint.md`, chapter 4: the table "When / Steps / Why then", steps 4.3, 4.4 and 4.12
- `human/bench/B-007-first-build.md`: the two tables at the top (S-7.2, S-7.3; "Read on another page"), step 3.4
- `release/guide/SETUP.md` chapters 5 and 7: what runs before the calibration, and whether a machine that is not calibrated takes `GOTO_POCKET` (read only). `lanes/fw/findings/T-0620.md`, Impacts

## Acceptance criteria

- [ ] One order for 4.1 to 4.4, 4.10, 4.12 and the calibration, with its reason in a line, the same on both pages; 4.12 stands in B-007's table. No step is asked for before the machine can do it.
- [ ] Where a step stops or starts `card-catalog` or leaves the machine in need of `HOME`, the next step in the order can begin from there.
- [ ] `board`, `bench pages` and what else starts are green. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guides (`release/guide/`): an edit there would hold the order point. If one is needed, propose it. Any pass mark.

Created by R-20270102-2048-reviewer (2027-01-02) from the review of T-0620 (#925). The order point does not wait for it.
