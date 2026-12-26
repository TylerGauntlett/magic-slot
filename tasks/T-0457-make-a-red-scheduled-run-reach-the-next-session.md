---
id: T-0457
title: Make a red scheduled run reach the next session, and say who looks at the first monthly index refresh
lane: sys
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0250]
needs: none
outputs: [meta/lock.py, meta/PROTOCOL.md, .github/workflows/, lanes/sys/findings/T-0457.md]
claimed_by: R-20261226-0032-worker-T-0457
---

## Goal

Three workflows run on a schedule (`demo.yml`, `lock-sweep.yml`, `vision-index.yml`). No agent role reads a scheduled run, and GitHub's notice of a failed one goes to whoever last changed the cron line. The recognition index now refreshes and publishes by itself on the 5th of each month (T-0238); a red gate there would go unseen. Make a failed scheduled run on `main` something the next session cannot miss.

## Context

- `sync/reviews` note of T-0238 (in git, commit 2e6298fc) and `lanes/vision/findings/T-0238.md`: "Impacts" and "Proposed next tasks" (the [sys] and [vision] lines); its facts table has GitHub's rules for schedules, with the source
- `meta/lock.py capacity` is run by every session at its start and its end; `meta/PROTOCOL.md`, "Synthesizer session" steps 9 and 10, and "Checks that must be green"
- T-0250 (in review, #587) audits which workflows are required and edits the same files: start from `main` after it merges
- **The first real monthly run is due on 2027-01-05, 04:23 UTC.** No run of it has been seen in CI with a red gate
- Sessions reach GitHub only through `gh api` (REST)

## Acceptance criteria

- [ ] A failed or cancelled newest scheduled run of any workflow on `main` is named by something every session already runs or reads (for example a line of `lock.py capacity`), with the workflow's name and the run's number; a green or absent run prints nothing. A test proves both ways on stand-in data.
- [ ] `meta/PROTOCOL.md` says which role acts on that line and what it does (a task in the owning lane, or a re-run), in at most a few lines.
- [ ] The finding says what happens to the three schedules after 60 days without activity in the repository, and whether anything should be done about it now; state the choice as a judgment call.
- [ ] The finding says how the first monthly index run of 2027-01-05 will be looked at (by the new line, or by a named step), so no task has to be created on that day by hand.
- [ ] `board` and the tests of the files changed pass; numbers and GitHub's rules carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing what `vision-index.yml` publishes or when. Notifying Tyler by any route outside the repository.

Created by R-20261225-1850-synthesizer (2026-12-25) from the review note of T-0238 (C-2061).
