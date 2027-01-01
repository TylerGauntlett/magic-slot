---
id: T-0605
title: Bring the assembly guide's step at the pick head in line with the sloped clip, and name what to do if B-002 chose the silicone link
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0588, T-0600]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0605.md]
claimed_by: R-20270101-1252-worker-T-0605
---

## Goal

T-0588 wrote step 16.3 for a level clip and a bow of 42.7 mm. T-0600 gave the clip a slope, and the bow is 40.0 mm. After this task the step's mark and picture fit the head as drawn, and a builder whose B-002 ended with the silicone link knows where its steps are.

## Context

- `lanes/cad/findings/T-0600.md`: the table, "How the link is fitted", Impacts (`docs`)
- `release/guide/ASSEMBLY.md` step 16.3 and the steps that name the clip (16.7, the parts table's `pick_head_mount` row); `lanes/docs/findings/T-0588.md`
- `cad/parts/_head_tube.py` `FREE_L`; `cad/bought/kq2.py` `TUBE_IN` (13.3 mm)

## Acceptance criteria

- [ ] Step 16.3's mark is 13.3 mm plus `FREE_L`, rounded to the millimetre (53), and every other figure that came from 42.7 mm is worked out again.
- [ ] The guide says in one place that B-002 (TH-P10) decides between the 4 mm tube and the silicone link, and gives the link's four steps or names where they stand. No step is renumbered.
- [ ] `guide pages`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Making the link the first way: that waits for B-002.

Created by R-20270101-0302-worker-T-0600 (2027-01-01), as T-0600's fourth criterion asks. T-0570 (the cold read) waits for it.
