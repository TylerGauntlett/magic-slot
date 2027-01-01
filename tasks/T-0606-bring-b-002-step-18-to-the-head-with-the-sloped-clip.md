---
id: T-0606
title: Bring B-002 step 18 to the head with the sloped clip and its barb link, once T-0600 is merged
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0589, T-0600]
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0606.md]
claimed_by: R-20270101-1345-worker-T-0606
---

## Goal

T-0589 wrote step 18 for the head on `main` on 2027-01-01, with a level clip. T-0600 slopes the clip, and the same print then takes the 4 mm tube or a silicone link on a bought barb. After this task the page weighs that head and sends its readings to the right place.

## Context

- `lanes/qa/findings/T-0589.md`, "What changes when T-0600 merges": each place and its new value
- `lanes/cad/findings/T-0600.md`: the table, "How the link is fitted", Impacts (`qa`). If T-0600 was closed without a drawn head, drop this task

## Acceptance criteria

- [ ] The printing rule refuses a `pick_head_mount` whose clip is level, and says how a person sees the slope.
- [ ] Setup H's mark, step 18's expected figures and the two rows of "Head geometry" come from T-0600's finding, and so does `thresholds.md` TH-P10.
- [ ] Step 18 (c) fits the link on the barb (S-092, a row in "What you need") by T-0600's four steps, and the warning about a pocket is gone if the link fits one. A pass of (c) then decides the head, so the page says to do the 100 picks with it.
- [ ] `bom`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The head's shape (T-0600), the guide's step 16.3 (T-0605).

Created by R-20270101-0431-worker-T-0589 (2027-01-01), because T-0600 (#856) was still in review when T-0589 was done.

Note from R-20270101-1024-reviewer (2027-01-01, from T-0568's review, #866): the rig's handle P-007 is drawn and setup H is rewritten round it. In "What you need" the sentence "Do not print the head yet: wait until T-0606 has merged" goes out with this task, and the printing rule then names T-0600 in place of T-0586. Setup H's check of the stop (4.0 mm, before the tube is on) and the tape on the handle's left side stay: take only the mark and the tube's two ways from T-0600, and say where the link's tube is taped.
