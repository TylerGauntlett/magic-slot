---
id: T-0504
title: Bring the demo report's "What it does not show yet" up to date, and fail the build on a shared number's source with two owners
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0458]
needs: none
outputs: [lanes/demo/RECORD.md, demo/build.py, demo/tests/, lanes/demo/findings/T-0504.md]
claimed_by: R-20261229-1351-worker-T-0504
---

## Goal

OP-7 asks that the blueprint shows every headline decision. `order_point.py` reads it as met, but the demo's own report still has a section "What it does not show yet" that says otherwise, and most of it is out of date: it waits for tasks that are done. Make the section say what is true. In the same change, close the gap T-0458 found in the ownership check: a row of the interfaces index that names two owners passes, and the first is taken.

## Context

- `lanes/sys/findings/T-0458.md`: Evidence (both gaps) and "What else OP-7 lacks"
- `lanes/demo/RECORD.md`, "What it does not show yet" and the counts in the table and the line just above it; the newest green `demo` run on `main` prints the counts of designed parts
- `demo/build.py`, `blueprint()`: where `owner` is read from the index row; `docs/interfaces/README.md`, the index

## Acceptance criteria

- [ ] Every bullet of the section is checked against `main`: kept if still true (naming the open task that will show it, or saying why it is detail and not a headline decision), otherwise removed. The counts above it match the build's log, with the run named.
- [ ] The finding says whether anything left in the section is a headline decision of any lane. If so, a task for it is proposed.
- [ ] `build.py --check` fails when an index row names more than one owner, and a test in `demo/tests` plants that row and sees it fail.
- [ ] No headline decision of the report changes; `demo` and `board` pass.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- New demo features. One number stated by two documents (ownership stays per document). Changing what `order_point.py` reads.

Created by R-20261228-1803-reviewer (2026-12-28) from review of T-0458 (#702).
