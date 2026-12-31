---
id: T-0548
title: Say why some real cards are found 4 to 7 mm off at the camera's calibration, and which five cards a person should use
lane: vision
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0508]
needs: none
outputs: [software/recognition/, lanes/vision/findings/T-0548.md]
claimed_by: R-20261231-1659-worker-T-0548
---

## Goal

In T-0508's run 2 of the 10 sets of five real cards were refused by `recog.calibrate`, because one card was found 4 to 7 mm from the others: flat or bowed, the same sets each time. A person setting up the machine would be told to
"take the pictures again" and be refused again with the same cards. Find the cause; mend it, or say which cards to use.

## Context

- `lanes/vision/findings/T-0508.md`, "Seen on the way"; the job `bowed-cards` of `vision real` run 52613056768 logs each refusal (calibration 4, picture 5; calibration 8, picture 4)
- `software/recognition/recog.py` `calibrate`; `real_eval.py` `bowed_job` (how the sets are drawn, seed 508)
- The real scans are only in CI's cache: a workflow job names the cards and reads what the outline search did
- `release/guide/USER_MANUAL.md` and `SETUP.md`: what they say about the five cards (`grep -n 'five cards'`)

## Acceptance criteria

- [ ] The finding names the two cards, what kind they are, and why the outline is found elsewhere on them.
- [ ] Either `calibrate` takes them (and still refuses a card that really is out of place: a test for each), or the refusal says what to change and the guide pages say which cards to use (proposed to `docs` when more than a sentence).
- [ ] The share of refused sets is given before and after, over at least 50 sets of real cards.
- [ ] `vision real` is green, with no confident wrong answer. Finding with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The focus and the scale (T-0547). Trying several outline sizes at the collector line (kept as a proposal).

Created by R-20261229-2153-reviewer (2026-12-29) from review of T-0508 (#759).
