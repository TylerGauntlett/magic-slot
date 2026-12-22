---
id: T-0317
title: Give demo's `collide` job the time it now takes, and say what in it grew
lane: qa
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/demo.yml, lanes/qa/findings/T-0317.md]
claimed_by: R-20261222-1212-worker-T-0317
---

## Goal

`collide` in `.github/workflows/demo.yml` stops being cancelled at its 8 min limit on a slow runner, so a pull request that changed
no geometry is not held by it, and the finding says which step grew and whether the time can come down.

## Context

- `.github/workflows/demo.yml`, job `collide`: `timeout-minutes: 8` (T-0135). Two steps do the work: `collide.py --json` and
  `pytest simulation/blueprint` (which since T-0171 also runs `join_check.py`'s sweep of the column being added).
- Times on 2026-12-22 `[measured: the runs' job pages]`: run 51017541072 took 7 min 07 s, run 51041500802 7 min 02 s, run
  51042684061 (`main`, b296e24) 5 min 22 s; run 51046622613 (pull request #378, a synthesizer run with no geometry change) was
  **cancelled at 8 min** in the second step, after a 5 min 14 s first step. Its re-run decided it.
- `lanes/qa/findings/T-0307.md`: the same question for `cad / build` (runners differ by up to 1.8 times); reuse its method and
  its message for a cancelled run.
- `demo`'s `build` needs `collide`, so a cancelled `collide` leaves the pull request's page unbuilt and the merge blocked.

## Acceptance criteria

- [ ] The finding gives each step's time over at least ten recent runs `[measured]` and says what grew and when (the join sweep of
      T-0171, the cover sensors' instances of T-0270, or the runner).
- [ ] The limit is set from those times with stated headroom, and the comment beside it says where the number comes from.
- [ ] A `collide` cancelled at the limit says so on the pull request, as `cad / build` does since T-0307; it still ends `cancelled`.
- [ ] If a step can be made faster without dropping a check (a cache, two workers, not sweeping twice), do it or propose it as a
      task for the owning lane; no check is removed.
- [ ] `demo` passes on the pull request; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- What the sweep checks, and `collide.py`'s `ACCEPTED` table (T-0290, T-0304)
- Publishing the guide beside the demo (T-0303 also edits `demo.yml`: merge `main` first, keep both sides)
