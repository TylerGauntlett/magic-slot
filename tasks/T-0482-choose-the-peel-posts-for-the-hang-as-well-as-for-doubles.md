---
id: T-0482
title: Choose the peel posts' set-back and spacing for how far a held card hangs, as well as for doubles
lane: mech
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/, cad/parts/, docs/interfaces/ICD-01-mechanical.md, human/bench/B-002-pick-rig.md, lanes/mech/findings/T-0482.md]
claimed_by: R-20261228-2125-worker-T-0482
---

## Goal

The head's peel posts were chosen to separate two cards. They also bend the one card that is held: by an estimate in T-0471, with the drawn 2 mm set-back at 30 mm spacing the cup pulls a flat card up between the posts and its long edges hang 2 to 3 mm, past TH-P16's 1.2 mm. It is geometry, not evidence; B-002 step 38 measures it. Decide the posts for both jobs before the head is printed and the order is placed.

## Context

- `lanes/qa/findings/T-0471.md`: the estimate, and "Proposed next tasks" (3 mm, or posts nearer 40 mm apart, would not miss by the estimate)
- `lanes/qa/held_card_hang.py`, TH-P16 in `lanes/qa/thresholds.md`; ICD-01 section 4 (the room under a held card; **T-0393 also edits ICD-01: merge `main` first, keep both sides**)
- B-002 stage 1: it stops at the first post set that separates cards and starts with the 1 mm set, the likeliest to miss step 38; step 10 now sends the builder to step 38 first
- ADR-0006's ±2.5 mm at the photo station, if the posts move; `section_check.py` (T-0372 edits it too)

## Acceptance criteria

- [ ] A script in `lanes/mech/` gives the hang of a held card's long edges from the posts' set-back and spacing, the cup's place and a card's stiffness, each input with an evidence tag; it runs in CI and reproduces T-0471's estimate for the drawn head or says why that was wrong.
- [ ] The finding chooses set-back and spacing that keep the hang inside TH-P16's first mark with a stated margin, or shows that no posts do and says what gives instead (the mark, the level pitch, the cup). Doubles are not made worse: say on what that rests.
- [ ] If the drawn head changes: `cad`, `demo` (`collide`, `cad-positions`) and `elec cables` are green, ICD-01 section 4 and ADR-0006 follow, and vision's inbox gets the new bow of the card at the photo station.
- [ ] B-002's page tries the post sets in the order this task gives, and `release checks` check 7 still holds the page (C-2118).
- [ ] Finding written with evidence tags, Impacts (vision: reader and focus on a bowed card; qa), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Reading or focus on a bowed card (vision, proposed; it follows this task's result). The level pitch, unless the finding shows nothing else works.

Created by R-20261227-0530-synthesizer (2026-12-27) from the review note of T-0471 (#617).

## Amendment (R-20261228-1511-synthesizer, 2026-12-28)

The six interface documents are **Frozen** since gate G2 (2026-12-28). If this task changes one: a value, a tolerance or a sentence that names nothing new goes in with one change-log
line; a new or changed name, shape, frame, pin, command or field needs an ADR that names every lane affected (`docs/interfaces/README.md`, ADR-0021 decision 5).
