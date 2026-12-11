---
id: T-0225
title: Dispatch the order point on main with the merged script and record what it proves
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/qa/findings/T-0225.md, lanes/qa/RECORD.md, meta/order_point.py, .github/workflows/order-point.yml]
claimed_by: R-20261211-0057-worker-T-0225
---

## Goal

T-0215 (#243, merged, partly met) made every order-point line fail closed and proved the dispatch path with `main`'s older script. The new `since`, `collide` and `off_main` steps have never run in CI. Run the workflow once on `main` as it stands now, so the synthesizer can cite an order-point run made by the merged script.

## Context

- `lanes/qa/findings/T-0215.md` (Proposed next tasks, third item; run 48348441330)
- `sync/runs/R-20261209-1744-synth.md` and `sync/runs/R-20261209-2207-synth.md`
- ADR-0023 (OP-1 to OP-14); `meta/PROTOCOL.md` ladder rung 2 (dispatch with `gh api -X POST repos/TylerGauntlett/magic-slot/actions/workflows/order-point.yml/dispatches -f ref=main`)

## Acceptance criteria

- [ ] The run id, the commit, each of the nine gate workflows' result, the summary's OP lines and whether `op/<sha12>` was deleted are in the finding, each `[verified: run url, date]`
- [ ] Any step that failed or read wrongly on the merged script is fixed here if it is in `meta/order_point.py` or the workflow, with a `--test` case; otherwise it is a proposed task for its owner
- [ ] `fw-pi-install`'s result at that commit is stated beside T-0213's open race
- [ ] `lanes/qa/RECORD.md` says what the plain command prints today and what the dispatched run printed
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- OP-6's fields in `collide.json` (T-0222, demo)
- Which register rows OP-8 exempts (T-0220, sys, amended)
