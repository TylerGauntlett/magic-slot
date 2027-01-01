---
id: T-0584
title: Have `board` fail when a file still holds a merge conflict's marker lines
lane: sys
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [meta/board.py, .github/workflows/, lanes/sys/, lanes/sys/findings/T-0584.md]
claimed_by: R-20270101-1842-worker-T-0584
---

## Goal

Every reviewer and worker merges `main` into a branch, and `human/REVIEW.md` and `human/calls/CALLS.md` often conflict there. On 2026-12-31 a reviewer pushed `human/REVIEW.md` with the marker lines still in it (#821, corrected before
the merge) and every check but the unfinished `demo` was green. After this task `board` is red on such a head.

## Context

- `meta/board.py` (`validate`) and the workflow that runs `board`; `git grep -nE '^(<<<<<<< |>>>>>>> )'` finds the lines in tracked text files
- A line of `=======` alone is a heading underline in Markdown: do not count it by itself

## Acceptance criteria

- [ ] `board` fails and names file and line when any tracked text file has a line that starts with `<<<<<<< ` or `>>>>>>> `; a planted one fails a test, and the repository as it is passes.
- [ ] It takes under two seconds, so a session can run it before every push.
- [ ] `board` passes. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Resolving conflicts by script (a merge driver for the call log): propose it if it is worth having.

Created by R-20261231-0547-reviewer (2026-12-31) from its own slip in the review of T-0550 (#821).
