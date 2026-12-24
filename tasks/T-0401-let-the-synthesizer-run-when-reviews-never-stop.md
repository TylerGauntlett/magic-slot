---
id: T-0401
title: Let the synthesizer run when pull requests never stop waiting for review, and count every pointer row when the calls are rolled
lane: sys
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [meta/lock.py, meta/test_lock.py, meta/bookkeep.py, meta/PROTOCOL.md, meta/limits.json, lanes/sys/findings/T-0401.md]
claimed_by: R-20261224-0524-worker-T-0401
---

## Goal

`lock.py capacity` names the synthesizer only when no pull request waits for review. With three workers one nearly always does, so on 2026-12-23 and 24 review notes grew to 30
(`synth_after_reviews` is 4), `human/REVIEW.md` reached its size limit, and the scheduled synthesizer of 00:41 UTC found the lock held and stopped.

## Context

- `meta/lock.py`, `capacity` ("Review first"); `meta/test_lock.py` (the `capacity` cases); `meta/PROTOCOL.md`, "Chaining"; `meta/limits.json`
- `meta/bookkeep.py`, `roll`: it reads `**C-n**`. Rows written `**C-1806 to C-1811**` do not match, so the range it writes can end too early; `**C-a** to **C-b**` does
- Run logs R-20261224-0319-reviewer and R-20261224-0412-reviewer; review notes T-0377 and T-0378

## Acceptance criteria

- [ ] Past a number of waiting notes (in `limits.json`), `capacity` names the synthesizer and not the reviewer, whatever waits for review. Below it, reviews still come first.
- [ ] A reviewer that finds the notes past that number leaves the lock to the synthesizer, so two firings do not race for it; PROTOCOL says so in one or two lines.
- [ ] `roll` counts both forms of pointer row, and folding calls into one is a `bookkeep.py` command instead of a hand edit.
- [ ] Tests in `meta/test_lock.py` (and one for `roll`) fail on today's code; `board` passes.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The schedules themselves (Tyler's account); the size limits.

Created by R-20261224-0412-reviewer (2026-12-24): seen while taking the lock, not from a pull request.
