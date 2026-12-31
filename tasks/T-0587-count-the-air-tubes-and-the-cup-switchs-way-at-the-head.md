---
id: T-0587
title: Count the air tube's and the cup switch pair's way at the pick head, and correct the tube's cut length
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0558, T-0581, T-0586]
needs: none
outputs: [lanes/elec/scripts/cable_runs.py, docs/interfaces/ICD-02-electrical.md, lanes/elec/findings/T-0587.md]
claimed_by: R-20261231-2118-worker-T-0587
---

## Goal

`cable_runs.py` ends the way of the air tube and of `W13` at the beam's root plus the loop. As drawn since T-0558, the tube goes on for about 80 mm more: post to fitting is 335 mm, and 13 mm go into the fitting. Its worst case then passes the 2.0 m that ICD-02 and the guide cut. After this task both lengths are counted to their ends.

## Context

- `lanes/cad/findings/T-0558.md`, Impacts (`elec`), and T-0586's finding, which may have moved the tube; `check_flat()` in `cad/parts/_head_tube.py` gives "fitting_to_post_mm", `PAIR_WAY` in `cad/parts/pick_head.py` the pair's way round the head
- ICD-02 section 4: the rows "Beam loop" and "Vacuum tube, tee to cup", and "onto the beam's flat at X +10.5"
- `release/guide/ASSEMBLY.md` step 16.3 names the cut length

## Acceptance criteria

- [ ] `cable_runs.py` counts the tube to the fitting's stop and `W13` to the cup switch's lugs, from cad's own figures and not from copied numbers; a test fails if the way at the head is left out.
- [ ] ICD-02 section 4 carries the new lengths and cuts and names where the loop crosses the flat, with a change-log line; every other place that states the tube's or `W13`'s cut agrees (`grep` for it: guide, register, order page).
- [ ] The 100 ft roll (S-011) and the wire rows still cover the cuts, or the finding names the row that does not.
- [ ] ADR-0019 decision 5 and ICD-02 section 8 say that `W10` has a label at the board end only (`lanes/docs/findings/T-0551.md`).
- [ ] `elec cables`, `demo`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guide's steps at the head and the tee (T-0588), but for the number of the cut.

Created by R-20261231-0807-reviewer (2026-12-31) from the review of T-0558 (#823). The criterion on `W10` comes from the review of T-0551 (#825).
