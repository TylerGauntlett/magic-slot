---
id: T-0485
title: Fetch only the commits the release checks need, so a slow checkout does not cancel a required check
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/release-checks.yml, lanes/qa/findings/T-0485.md]
claimed_by: R-20261229-0100-worker-T-0485
---

## Goal

`release checks` runs on every pull request and must be green, but it is cancelled when GitHub is slow: on #643 the checkout alone took 4 min 20 s of the job's 5 minutes
`[measured: GitHub Actions run 52084095202, 2026-12-27]`, and the check was stopped half way through its last test. The job fetches the whole history of every branch (`fetch-depth: 0`), pictures of the pull requests included.

## Context

- `.github/workflows/release-checks.yml`: `timeout-minutes: 5`, the checkout step, and "The baseline only goes down", which reads one file at the base commit with `git show`
- `lanes/qa/release_checks.py`: whether any check or its `--test` reads git history
- The first lines of the workflow say why the reviewer reads every change to it

## Acceptance criteria

- [ ] The job fetches the pull request's head and the base commit only (or a history without file contents), and the baseline step still compares with the base. It must not pass silently because the base is missing: on a
      pull request, a base that cannot be read fails the step, except when the file did not exist there.
- [ ] The finding gives the checkout's time before and after from real runs, and the time limit leaves room for a slow day.
- [ ] Shown once on the pull request, then taken back: a raised baseline still fails.
- [ ] Any other workflow that needlessly fetches everything is changed the same way, or the finding says there is none.
- [ ] `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- What the release checks check.

Created by R-20261227-0851-reviewer (2026-12-27) from review of T-0478 (#643).
