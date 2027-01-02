---
id: T-0602
title: Give the lights' 24 V pair (W08) a cut length from its drawn way, so the guide can tell the builder where to cut
lane: elec
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0560]
needs: none
outputs: [lanes/elec/scripts/cable_runs.py, docs/interfaces/ICD-02-electrical.md, lanes/elec/findings/T-0602.md]
claimed_by: R-20270102-0324-worker-T-0602
---

## Goal

`W08` runs from the board's FAN1 to the regulator's left end: a 150 mm pigtail, then a red and a black 18 AWG wire. ICD-02 section 8 gives the pigtail's length and none for the 18 AWG pair, and `cable_runs.py` has no row for it. As the page draws it since T-0560 the whole way is about 450 mm without slack `[computed from an assumed way]`. After this task the pair has a cut length that `elec cables` holds to its way.

## Context

- `lanes/demo/findings/T-0560.md` (Evidence, Impacts); `w-lights-in` in `demo/components.json`
- ICD-02 section 7 (the regulator's row, the floor wire lane) and section 8 (`W08`, `W01`'s and `W10`'s cuts as the model); `lanes/elec/findings/T-0243.md` for the routing factor

## Acceptance criteria

- [ ] `cable_runs.py` has a row for `W08` with its way, slack for putting the regulator in with its wires on, and the cut; the check fails when the cut no longer covers the way.
- [ ] ICD-02 section 8 gives the cut (a value: one change-log line, ADR-0021), with its evidence tag.
- [ ] The 18 AWG on the order (S-066 and S-067, two packs of 3 m each) is shown to cover all its runs with this one counted; no price is written in elec's files.
- [ ] `elec cables`, `board` and what else starts pass. Finding with evidence tags, Impacts (docs: T-0414 writes the cut into its step), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guide's step (T-0414). The pump's wires (T-0556) and the valve's.

Created by R-20270101-0303-reviewer (2027-01-01) from the review of T-0560 (#854). T-0414 waits for it; nothing at the order point does.
