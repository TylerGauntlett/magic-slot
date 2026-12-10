---
id: T-0199
title: Audit every workflow's trigger paths against the files its checks read
lane: sys
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/, lanes/sys/findings/T-0199.md]
claimed_by: R-20261210-2034-worker-T-0199
---

## Goal

A change to a document or file that a check reads always starts that check, so "green" on a pull request means the checks that could fail did run.

## Context

- `lanes/sys/findings/T-0097.md` (Proposed next tasks); the amendment of R-20261204-1903-synth on T-0097
- Known case: `simulation/twin/test_icd.py` reads ICD-01 and ICD-03; check that the workflow running it triggers on `docs/interfaces/`. `sim pi parity` and `sim e2e` run only on their path filters and are not required checks (digest, watch list); T-0138 (qa) builds the single "everything at one commit" job: do not duplicate it
- About 18 workflows. Do not weaken or remove a check; never give a workflow write permission it lacks

## Acceptance criteria

- [ ] A table in the finding: each workflow, the files its steps read (from the code, not from memory), its `paths` filter, and the gap
- [ ] Every gap is closed in the workflow file, or listed with the reason it stays; the pull request's own checks are green
- [ ] A test or script in CI fails when a test file reads a `docs/` path its workflow does not trigger on, or the finding says why that is not worth a check
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- A repo-wide evidence-tag check (sys, proposed, after the owners fix the forms in `docs/evidence-audit.md` section 7)

Created by R-20261206-1016-synth (2026-12-06).
