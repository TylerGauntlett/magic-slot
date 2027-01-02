---
id: T-0598
title: Build the whole machine once for all of cad's tests, so that `cad / build` stops growing
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0577]
needs: none
outputs: [cad/tests/conftest.py, cad/tests/test_assembly.py, cad/tests/test_bought.py, cad/tests/test_bought_rows.py, cad/tests/test_reach.py, cad/tests/test_units.py, cad/assembly.py, cad/build.py, cad/README.md, .github/workflows/cad.yml, lanes/cad/findings/T-0598.md]
claimed_by: R-20270102-0314-worker-T-0598
---

## Goal

The step "Pipeline tests" of `cad / build` builds the whole machine once instead of once in each of five test files. Every pull request that starts `cad` or `demo` waits for this job.

## Context

- `lanes/sys/findings/T-0577.md`: fixtures of over 20 s take 337 s of 1566 s of test time in `test_assembly`, `test_build`, `test_bought_rows`, `test_units` and `test_bought`; the step grew from 1.65 to 2.12 times the build step in five days. Since then it runs on four workers, each file whole
- `lanes/cad/findings/T-0316.md`: how `test_build.py` came to read the job's own build through `CAD_BUILD_OUT`
- `.github/workflows/cad.yml`, the step "Pipeline tests"

## Acceptance criteria

- [ ] The finding says what each of the five files builds and why, and which of them can read a shared build (the job's own `cad/out`, or one read-only build kept for all workers). A test that compares two builds or exports keeps building its own.
- [ ] Those that can, do. Without `CAD_BUILD_OUT` the tests still run on their own. No test is dropped, and none accepts more than before: the number of tests is the same or larger, from CI's log.
- [ ] A shared build cannot be changed by one test under another, or a test shows that it is noticed.
- [ ] The step's time over the build step's, from at least two CI jobs, is in the finding beside T-0577's 1.72 and 1.90. If it did not fall, the finding says so and the change is left out.
- [ ] `cad`, `demo` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The job's time limit and worker count; any change to a part.

Created by R-20261231-2321-reviewer (2026-12-31) from the review of T-0577 (#848). It holds nothing at the order point.
