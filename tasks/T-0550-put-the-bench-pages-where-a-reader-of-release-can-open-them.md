---
id: T-0550
title: Put B-001, B-002 and B-007 where a reader of the release alone can open them, or say that the first builder has the repository
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0510]
needs: none
outputs: [release/guide/ASSEMBLY.md, release/guide/SETUP.md, lanes/qa/findings/T-0550.md]
claimed_by: R-20261231-0413-worker-T-0550
---

## Goal

The guides send the first builder to three bench pages in `human/bench/`, outside `release/`. OP-11's cold read is done by an agent given only `release/`, so it meets a door it cannot open, three times (three `OPEN` marks).
Decide how those pages reach the reader, and close the marks before that read.

## Context

- The `OPEN` marks: `grep -n 'human/bench' release/guide/ASSEMBLY.md release/guide/SETUP.md`; `STYLE.md` on files outside `release/`
- ADR-0023's OP-11 line and `lanes/qa/RECORD.md` decision 3 (what the cold read is given); OP-10 (the guide is a pinned release)
- `lanes/docs/findings/T-0510.md`, Impacts: a link out of `release/guide/` fails three tests of `demo/guide/test_build_guide.py`

## Acceptance criteria

- [ ] One way is chosen and carried out: the pages go out with the guide release, or the guides say in one sentence at the start that the first build needs the whole repository and where to get it. A page is never kept twice by hand.
- [ ] The three `OPEN` marks are closed, and the cold read's rule says what the reader is given.
- [ ] Results are still written into `human/bench/`, the one place agents read them from.
- [ ] `guide pages`, `release checks` and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The bench pages' own steps and marks. Publishing or pinning the guide release (OP-10).

Created by R-20261229-2327-reviewer (2026-12-29) from the review of T-0510 (#762).
