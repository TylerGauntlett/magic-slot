---
id: T-0561
title: Round the roots of the printed rack's teeth, before the machine's bases are printed
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0515]
needs: none
outputs: [cad/parts/_rack.py, lanes/cad/findings/T-0561.md]
claimed_by: R-20261231-0952-worker-T-0561
---

## Goal

The rack's teeth meet the curb in a sharp corner. T-0515 found that about a thousand slips of the track motor at a stiff jam may break a tooth, and its figures leave that corner out, which only makes it worse.
After this task the roots are rounded, about 0.3 mm, which costs nothing in the print and takes the corner out of the one place that may crack.

## Context

- `lanes/mech/findings/T-0515.md`; block "T-0515" of `lanes/mech/section_check.py` (it reads `ADDENDUM`, `DEDENDUM`, `THICKNESS` and `PRESSURE_DEG` from `_rack.py`)
- `cad/parts/_rack.py` and the parts that use it; the pinion S-044 (`cad/bought/khk_ss1_20a.py`). T-0515 puts the pinion's tips 0.87 mm clear of the roots as drawn, 0.52 at the closest `[derived from assumed]`
- `human/bench/B-006-base-joint.md` steps 3.5 and 4.12: a base printed before this change still serves Part A

## Acceptance criteria

- [ ] Every rack in the machine has the rounded root, from one place in `_rack.py`; the radius is stated with its tag, and whether a 0.4 mm nozzle can print it is said.
- [ ] A check in `cad` holds the pinion clear of the rounded root at the closest the axis comes, joints between bases included.
- [ ] The rows of block "T-0515" still read the tooth from `_rack.py`; if a figure moves, the row's text and TH-J2t's note say the new one.
- [ ] `cad`, `demo`, `elec cables`, `release checks`, `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- A coarser tooth or another pinion: only if B-006 step 4.12 (TH-J2t) fails.

Created by R-20261230-1001-reviewer (2026-12-30) from the review of T-0515 (#788).
