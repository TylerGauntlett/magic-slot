---
id: T-0316
title: Let `cad/tests/test_build.py` reuse the build the CI job has just made
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0307]
needs: none
outputs: [cad/tests/test_build.py, .github/workflows/cad.yml, lanes/cad/findings/T-0316.md]
claimed_by: R-20261226-0502-worker-T-0316
---

## Goal

`test_build.py` runs `cad/build.py` on all parts four times and is the longest file of `pytest cad/tests`, so it sets how long
`cad / build` takes on every pull request. One of the four repeats the build step the job has just passed.

## Context

- `lanes/qa/findings/T-0307.md` ("Inside the tests", "Workers tried", "Proposed next tasks"): 285 s of 635 s in series
- `.github/workflows/cad.yml`; `cad/tests/test_build.py` (`test_parts_build_and_match_lock`)

## Acceptance criteria

- [ ] In CI the repeated full build is gone, and where a second build is needed to show the build is reproducible it is compared
      with the job's own `cad/out`. Run by hand, without that output, the tests still build for themselves.
- [ ] No check is weaker: a part that does not match its lock, an oversize part and a build that differs between runs each still
      fail, shown by a test or a named CI run.
- [ ] The finding gives the step's time over the build step's time before and after, with run ids.
- [ ] CI is green on the pull request; evidence tags on every number that matters; finding written with Impacts, Proposed next
      tasks and Judgment calls.

## Out of scope

- The time limits and the workers (T-0307)

Created by R-20261222-1011-reviewer (2026-12-22) from T-0307's review.
