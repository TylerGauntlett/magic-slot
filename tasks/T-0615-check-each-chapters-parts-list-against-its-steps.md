---
id: T-0615
title: Have a check compare each chapter's parts list with the sum of its steps
lane: docs
phase: F1
status: review
priority: 2
model: opus
depends_on: [T-0614]
needs: none
outputs: [lanes/docs/parts_sums.py, lanes/docs/test_parts_sums.py, lanes/docs/check_guides.py, release/guide/ASSEMBLY.md, release/guide/STYLE.md, lanes/docs/findings/T-0615.md]
claimed_by: R-20270102-0715-worker-T-0615
---

## Goal

T-0570 compared every assembly chapter's "Parts for this chapter" with the sum of its steps and found five of 26 wrong. After this task CI does that comparison. It comes before the second cold read (T-0616), because what it finds changes a guide.

## Context

- `lanes/qa/cold-read/OP-11-bb13b776991a.md`, "What was compared by script"
- The guides' own tests in `lanes/docs` (`pytest lanes/docs`, run by `guide pages`) and its `check_guides.py`

## Acceptance criteria

- [x] A test fails when a chapter's list and its steps differ in a count, with the chapter and the part named. A planted wrong count fails it. What it cannot read is listed in its output, not passed over.
- [x] Every difference it finds in the three guides is corrected here, or has a listed reason.
- [x] `guide pages`, `release checks` and `board` pass.
- [x] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The steps themselves.

Created by R-20270101-1704-reviewer (2027-01-01) from the review of T-0570 (#878), the cold read for OP-11. It holds the order point.
