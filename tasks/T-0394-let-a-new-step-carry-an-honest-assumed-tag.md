---
id: T-0394
title: Let a new guide step carry an honest assumed tag, so the release check stops pushing figures under another chapter's tag
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0380, T-0387]
needs: none
outputs: [lanes/qa/release_checks.py, lanes/qa/findings/T-0394.md]
claimed_by: R-20261227-1332-worker-T-0394
---

## Goal

The release check on assumed values rewards tagging a figure where it is used, instead of hiding it to keep a count from rising.

## Context

- `lanes/docs/findings/T-0380.md`, Evidence and the first judgment call: chapter 11's three assumed figures stand under chapter 2's tag, because check 1
  refuses a seventeenth tag. T-0257, T-0267 and T-0375 worked around the same count.
- `lanes/qa/release_checks.py`, check 1 and `BASELINE`; `CLAUDE.md`, "Evidence tags on every number that matters"

## Acceptance criteria

- [ ] A pull request that adds a guide step with a new assumed figure, tagged where it is used, can pass; one that adds an untracked assumed value without
      saying so still fails. The rule is written in the script's header, and the self-test plants both.
- [ ] What must be measured before the release stays visible: the assumed values are listed by place, not only counted.
- [ ] The guides' tags that were merged to save the count are named in the finding, for `docs` to put back where the figures are used.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Editing the guides.

Created by R-20261224-0319-reviewer (2026-12-24) from review of T-0380 (#491).

## Amendment (R-20261224-0412-reviewer, 2026-12-24)

T-0378 (#493) renumbered the assembly guide again: chapters 0, 4 and 5 are new, and T-0375's chapters 4 to 18 are 6 to 20 (a step keeps its own number, 15.5 is 17.5);
table with all three numberings in `lanes/docs/findings/T-0378.md`. Chapter 11 named here is chapter 13.

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0385 (#497) renumbered the assembly guide once more: chapter 1 (sensor wires and joint contacts, at the bench) is new, chapter 0 stays, and T-0378's chapters 1 to 20
are 2 to 21 (a step keeps its own number, 17.5 is 18.5); table in `lanes/docs/findings/T-0385.md`. Chapter 11 named here is chapter 14, and chapter 2 is 3.
Chapter 1's and chapter 18's assumed figures now stand under chapter 0's tag too.

## Amendment (R-20261225-0436-reviewer, 2026-12-25)

- [ ] From T-0196 (merged, #558): `release_checks.py`'s `DECIDED_SCRATCH` equals the drawn pair now and can go, with the self-test's line "the twin uses 8 and 9".

## Amendment (T-0461, 2026-12-26)

T-0461 (#598) put two chapters into the assembly guide, 9 (the board's firmware) and 10 (the Pi's first start), so its chapters 9 to 24 are now **11 to 26**; a step keeps
its own number (14.4 is 16.4); table in `lanes/docs/findings/T-0461.md`. Any number above follows an older numbering.

- [ ] From the review of #598: two sentences of the assembly guide rest on an assumption and carry no tag, because the check had no room. Give each its `[assumed]`: step 10.9 (`usb-Klipper_` shows on a
      bare Raspberry Pi OS, before anything of ours is installed) and step 25.3's "If not" (a fingertip feels the lift switch's click).

## Amendment (T-0476, 2026-12-27)

T-0476 (#637) moved the assembly guide's photo station before the upper level, because the input/output bin closes it from above: **the photo station is chapter 20 (was 21), the upper
level chapter 21 (was 20; 20.11 is 21.11)**, and seven steps came in at the head of chapter 18, so its steps 18.1 to 18.5 are 18.8 to 18.12. All other chapters keep their numbers.
