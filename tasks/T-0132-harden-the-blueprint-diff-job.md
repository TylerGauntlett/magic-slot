---
id: T-0132
title: Keep the write token away from pull-request code in the blueprint-diff job, and prove both picture paths
lane: demo
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/demo.yml, demo/publish_pictures.sh, demo/README.md, lanes/demo/findings/T-0132.md]
claimed_by: R-20261205-0927-worker-demo
---

## Goal

T-0083's `blueprint-diff` job runs the pull request's own code and unpinned `pip install`s with a `contents: write` token in the job's environment and in the checkout's saved credentials. `main` has no rule that requires a pull request, so that token could push to `main`. Nothing has gone wrong; the review asked for the token to be narrowed. Two paths were also never seen working in CI when T-0083 merged: the `pictures` job on `main`, and a comment caused by a shared number (a `params.py` change that fails `cad` gets no comment at all).

## Context

- `lanes/demo/findings/T-0083.md`; `sync/runs/R-20261205-0802-synth.md` (the review of #119)
- `.github/workflows/demo.yml` (jobs `blueprint-diff`, `pictures`), `demo/publish_pictures.sh`, `demo/diff.py`
- `lanes/demo/LANE.md`, `lanes/demo/INBOX.md`

## Acceptance criteria

- [ ] `GITHUB_TOKEN` is given only to the publish and comment steps; `actions/checkout` runs with `persist-credentials: false`; the render steps run with no write token (or in a separate job with `contents: read`, handing pictures over as an artifact)
- [ ] `playwright` and `pillow` pinned to exact versions
- [ ] The `pictures` job has been seen green on `main` and `blueprint-pictures/main/commit.txt` names a commit of `main` rendered by CI (link the run); if it is red, fixed
- [ ] A pull request that changes a shared number gets the comment: shown on this task's own pull request with a temporary change that is reverted before review, or a stated reason why not
- [ ] A same-repository pull request whose token is read-only (Dependabot) skips the comment instead of failing
- [ ] Closed pull requests' `pr/<n>/` folders on `blueprint-pictures` are pruned by a scheduled job
- [ ] A recommendation, as a judgment call, on whether `main` should require a pull request (a repository setting only Tyler can change: propose it, do not wait on it)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from the review of T-0083 (#119).
