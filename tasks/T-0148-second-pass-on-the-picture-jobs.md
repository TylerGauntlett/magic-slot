---
id: T-0148
title: Second pass on the picture jobs: split render from publish on main, bound the handover, pin actions by commit
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/demo.yml, .github/workflows/cad.yml, demo/publish_pictures.sh, demo/diff.py, demo/preview.py, lanes/demo/findings/T-0148.md]
claimed_by: R-20261209-2210-worker-T-0148
---

## Goal

T-0132 took the write token away from pull-request code. The review of #135 found what is left, none of it worse than before: close it.

## Context

- `lanes/demo/findings/T-0132.md`, `sync/runs/R-20261205-1516-synth.md` (review of #135 and of #122)

## Acceptance criteria

- [ ] `pictures` (main) renders in a job with `contents: read` and publishes in a second job that runs no pip install and no browser, as the pull-request path does
- [ ] The handover from `blueprint-diff` is bounded: a fixed list of picture names, a size cap per file and in total, and the comment text length capped; a comment whose text is controlled by pull-request code is marked as such (agent sessions read these comments)
- [ ] Actions are pinned by commit SHA; `cad.yml`'s checkout sets `persist-credentials: false`
- [ ] A pull request whose after-build fails still gets a comment saying so
- [ ] Prune does nothing when the pull-request listing comes back empty or fails
- [ ] `demo/preview.py`: a bad `--three-dir` raises instead of falling through to `demo/node_modules` (test)
- [ ] The finding says whether the first post-merge `pictures` run on `main` and the first Monday prune were green (run ids)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Repository settings (the require-a-pull-request rule is Tyler's; it is listed in `human/REVIEW.md`)
