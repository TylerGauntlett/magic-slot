---
id: T-0490
title: Give the demo workflow its own copy of Pyodide, so a pull request is not red for a load from the CDN
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/demo.yml, demo/tests/test_play_in_browser.py, lanes/demo/findings/T-0490.md]
claimed_by: R-20261228-0315-worker-T-0490
---

## Goal

`demo` must be green on every pull request, and three runs in one night were red because the page could not load Pyodide or its OpenCV from the CDN `[measured: GitHub Actions runs 52179033766 and 52189088393
(branch task/T-0439), 52197056000 (a reviewer's branch that changed nothing in `demo/`), 2026-12-27/28]`. Each cost a run of 40 minutes or more and a wait for every lane. The tests take the files from a copy the workflow keeps.

## Context

- `demo/tests/test_play_in_browser.py`: `PYODIDE_DIR` serves an unpacked release from a folder; without it the tests use the CDN. Since T-0439 a page that does not load prints which requests failed (`opened`)
- `demo/play/worker.mjs`: the version pinned there is the one to keep; `lanes/demo/findings/T-0439.md` (Evidence, "Proposed next tasks")
- The `build` job's limit is 35 min and it took 29 on #672 (run 52189568265): what the copy saves is worth knowing

## Acceptance criteria

- [ ] The browser tests in the `demo` workflow run on a cached copy of the Pyodide release named in `worker.mjs`, with numpy and opencv-python; raising that version makes a new copy, and a test or the workflow fails when the two differ.
- [ ] Something still loads the page from the CDN, as a visitor does, without turning a pull request red when the CDN does not answer (for instance on `main` or on a schedule). A scheduled one is seen by `lock.py capacity` (T-0457).
- [ ] The finding says what the red runs' requests failed with, if a run has printed it by then, and gives the `build` job's time before and after from real runs.
- [ ] `demo` and `board` pass. Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Serving Pyodide from the published page: visitors keep the CDN.

Created by R-20261228-0136-reviewer (2026-12-28) from review of T-0439 (#673).
