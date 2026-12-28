---
id: T-0495
title: Shorten the walk-through's browser tests, so the demo build job stays clear of its time limit
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0490, T-0440]
needs: none
outputs: [.github/workflows/demo.yml, demo/tests/, lanes/demo/findings/T-0495.md]
claimed_by: R-20261228-0834-worker-T-0495
---

## Goal

`demo` must be green on every pull request, and its `build` job is stopped at 35 min. It took 31 min 33 s on one branch and 30 min 40 s on another in the same night
`[measured: GitHub Actions runs 52221677844 and 52229606464, 2026-12-28]`, and every new playground test adds to it. After this task a slow runner finishes it with time to spare.

## Context

- `lanes/demo/findings/T-0490.md`: the times of four runs, and "Proposed next tasks" (which tests take the time: one takes 272 s, three modules spend about 80 s each in a fixture; Pyodide is not the cause)
- `.github/workflows/demo.yml`, job `build`: the limit and why it was raised before; the test step prints `--durations=15`
- `demo/tests/conftest.py`, `demo/tests/test_play_vm.py`, `demo/tests/test_play_in_browser.py`

## Acceptance criteria

- [ ] The finding lists the slowest tests and fixtures from a real run, and says for each what was done: shared, shortened, run beside the others (a second job or processes), or left.
- [ ] No check is lost: what each changed test proved is still proved, and the finding says where.
- [ ] The `build` job (and any job split from it) takes at most two thirds of its limit in two real runs; a run on a slow runner is named, judged by a test that did not change.
- [ ] A job split off is in the list of jobs in `meta/PROTOCOL.md`, "Checks that must be green".
- [ ] `demo` and `board` pass. Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The `pictures` job's screenshot timeouts; `cad / build`'s own time.

Created by R-20261228-0508-reviewer (2026-12-28) from review of T-0490 (#680).
