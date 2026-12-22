---
id: T-0307
title: Give `cad / build` the time it now takes, find what slowed it, and keep a cancelled run from reading as red
lane: qa
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/cad.yml, lanes/qa/findings/T-0307.md]
claimed_by: R-20261222-0540-worker-T-0307
---

## Goal

`cad / build` ran 24 min on #362 (2026-12-22, no cad change) against `timeout-minutes: 25` (`.github/workflows/cad.yml` line 23); it took 12 to 18 min on 2026-12-14. The next slow run is cancelled at the limit and reads as a red required check on whatever pull request it lands on, in any lane. After this task the limit has room, and the finding says where the time goes.

## Context

- `sync/reviews` note of T-0270 (folded into the digest, 2026-12-22); the comment on `cad.yml` line 23 (C-969: the limit was 15 until 2026-12-10).
- Read the step timings of recent `cad` runs with `gh api repos/TylerGauntlett/magic-slot/actions/runs/<id>/jobs` (ladder rung 2: CI is the evidence; do not rebuild CAD locally to time it).
- The assembly grew with T-0192 (118 instances), T-0252 to T-0254; T-0270, T-0274 and T-0305 add more. `demo`'s `build` starts after `cad / build`.

## Acceptance criteria

- [ ] The finding has a table of the last ten or more `cad / build` runs on `main` and pull requests: total and per-step minutes, read from the Actions API `[measured: run ids]`, and says whether 24 min was one slow runner or a trend, and which step grew.
- [ ] `timeout-minutes` is raised to a figure with stated headroom over the slowest run seen, with the reason in the comment beside it; if one step can be cached or skipped without weakening a check (say why it does not), do that too.
- [ ] `python3 lanes/sys/check_trigger_paths.py` and `board` pass; no required check is removed or made to pass when it should fail.
- [ ] Finding written with Impacts (cad, demo, sys), Proposed next tasks and Judgment calls.

## Out of scope

- The demo page's 3 MB budget (T-0270's rework decides it). Making the CAD build itself faster by redrawing parts.

Created by R-20261222-0510-synth (2026-12-22) from the review note of T-0270.
