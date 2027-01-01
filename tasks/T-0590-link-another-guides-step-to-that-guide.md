---
id: T-0590
title: Link a step or chapter of another guide to that guide's page, not to the page's own step of the same number
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0549]
needs: none
outputs: [demo/guide/build_guide.py, demo/guide/test_build_guide.py, release/guide/STYLE.md, lanes/demo/findings/T-0590.md]
claimed_by: R-20270101-2235-worker-T-0590
---

## Goal

`link_steps()` in `demo/guide/build_guide.py` turns every "step 3.5" into a link to the page's own step 3.5. In "step 3.5 of the setup guide", read in the user manual, that led to the manual's "Wait for the job to finish"; a number that
only the other guide has stops the build. T-0549 took the two such places out of the guides and STYLE.md rule 9 forbids new ones, but nothing fails when one is written. After this task such a place links to the guide it names.

## Context

- `lanes/docs/findings/T-0549.md`: Evidence (third row) and Proposed next tasks
- `cross_refs()` and `headings()` in `lanes/docs/check_guides.py` find these places and what they lead to: use them, no second reader
- `link_steps()`, `step_anchor()` in `demo/guide/build_guide.py`; `release/guide/STYLE.md` rule 9

## Acceptance criteria

- [ ] On the built pages a step number beside another guide's name links to that step on that guide's page, a list or a range included; a number of the guide's own links as before.
- [ ] A test holds both, with the case of T-0549 (a number that both guides have) and one that only the other guide has.
- [ ] STYLE.md rule 9 says what is allowed now. No guide text has to change.
- [ ] `guide pages`, `release checks` and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guides' texts (a changed page moves the guide pin, OP-10; the order point does not wait for this task).

Created by R-20261231-0952-reviewer (2026-12-31) from the review of T-0549 (#827).
