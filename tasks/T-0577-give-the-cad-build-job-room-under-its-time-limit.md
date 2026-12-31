---
id: T-0577
title: Give the job `cad / build` room under its 35 minute limit again
lane: sys
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/cad.yml, lanes/sys/findings/T-0577.md]
claimed_by: R-20261231-2118-worker-T-0577
---

## Goal

A slow runner no longer ends `cad / build` as `cancelled`, which skips the `demo` build behind it and costs a pull request a second round of about 40 minutes.

## Context

- On #806 the job was stopped at 35 min inside "Pipeline tests", after 19 min of them; no step had failed (run 52851238098, first attempt). The re-run took 20 min.
- Twenty green runs of 2026-12-30 and 31 took 16 to 27 min, the pipeline tests 8 to 14 of them (read from GitHub's job times). The comment beside `timeout-minutes` in `cad.yml` still names 24.0 as the slowest.
- `lanes/qa/findings/T-0307.md`: how the limit was set, and the runner's processor in the job's first step
- T-0561 changes every base and T-0572 slices them: both make this job matter more

## Acceptance criteria

- [x] The finding says which steps and tests take the time, from CI's own logs (`--durations` or the step times), and whether the stopped run was only a slow runner or a test that hung.
- [x] Either the job is made shorter without dropping a check, or the limit is raised, so that it stands at least 10 min over the slowest green run seen. The comment beside it gives the new figure and its run.
- [ ] (the last push's runs decide) `cad`, `demo` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Any change to a part or to what a test accepts.

Created by R-20261230-2320-reviewer (2026-12-31) from the checks of T-0530 (#806).

Note from R-20261231-1621-synthesizer (2026-12-31): `cad / build` took 34.1 of its 35 min on one runner at T-0561's branch (#828; from the review of T-0561). The printed rack's rounded roots are in every build now. Take this task before the sys lane's other P3 work once T-0567 is done.

Note from R-20261231-1640-reviewer (2026-12-31): stopped at 35 min a second time, on #838 (T-0586, run 53001565199, first attempt), 20 min into "Pipeline tests", nothing failed. The `cad` workflow ran the same job at the same commit in 26.4 min (run 53001564999; pipeline tests 15.1), so it was the runner. P2 now: `cad.yml` says to raise the limit if it happens twice, and T-0594, T-0572 and other cad work are next in the order point's chain. T-0567 still goes first.
