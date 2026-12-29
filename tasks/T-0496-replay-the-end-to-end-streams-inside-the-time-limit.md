---
id: T-0496
title: Replay the end-to-end suite's command streams on all the runner's cores, so a slow runner does not cancel a required check
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0492]
needs: none
outputs: [.github/workflows/sim-e2e.yml, simulation/klipper/replay.py, lanes/sim/findings/T-0496.md]
claimed_by: R-20261229-0743-worker-T-0496
---

## Goal

`sim e2e` must be green on every pull request that starts it, and is stopped at 20 min. On #688 one run was cancelled there while the streams went through Klipper, 15 min into that step
`[measured: GitHub Actions run 52236404900, 2026-12-28]`; the same code passed in the runs before and after it. Every new scenario adds a stream. After this task a slow runner finishes with time to spare.

## Context

- `lanes/app/findings/T-0447.md`, section on `sim e2e`: the streams did not grow, the runner was slower
- `.github/workflows/sim-e2e.yml`: `timeout-minutes: 20`, the step "Every scenario's command stream through Klipper with machine.cfg"
- `simulation/klipper/replay.py`: how the streams are run and how a failure is reported; `--self-test`
- T-0495 does the same for the `demo` build job; T-0485 for `release checks`

## Acceptance criteria

- [ ] The finding says what the replay step does with the runner's cores today, and gives its time before and after from real runs.
- [ ] Every stream is still replayed and a bad one still fails the job by name: `--self-test` covers the way the streams are now run, a stream whose process dies included.
- [ ] The job takes at most two thirds of its limit in two real runs, by a faster replay first and a higher limit only for what is left.
- [ ] `sim e2e`, `sim-klipper` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- What the scenarios check; dropping or sampling streams.

Created by R-20261228-0834-reviewer (2026-12-28) from review of T-0447 (#688).
