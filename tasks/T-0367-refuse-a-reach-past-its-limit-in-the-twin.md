---
id: T-0367
title: Refuse a reach past its limit in the twin as the firmware does, so gate G2's first criterion has no Klipper-only case
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [simulation/twin/twin.py, simulation/klipper/test_macros.py, lanes/sim/findings/T-0367.md]
claimed_by: R-20261223-1804-worker-T-0367
---

## Goal

The twin answers a reach past its limit with `E_REACH_LIMIT`, in the same cases and with the same text as `machine.cfg`, and one test holds the two
together. It is the last named difference between the twin and the real firmware under gate G2's first criterion.

## Context

- `sync/DIGEST.md`, "Next gate": `E_REACH_LIMIT` is a Klipper-only test; `lanes/sim/findings/T-0195.md` (where it was left), `lanes/sim/findings/T-0279.md` (how the two `GOTO_POCKET` cases were closed, the pattern to follow)
- ICD-03 sections 1 and 5 (read by section); `release/firmware/machine.cfg` for the macro that raises it; `simulation/twin/twin.py`
- Review notes of T-0313 and T-0314: `simulation/klipper/test_macros.py` already holds `goto_pocket` and `goto_station` to the same answers

## Acceptance criteria

- [ ] Every command that can raise `E_REACH_LIMIT` in `machine.cfg` is listed, with the condition; the twin raises it in each, before anything moves.
- [ ] A test in `simulation/klipper/test_macros.py` runs each case on real Klipper and on the twin and fails if they differ; it is shown failing once.
- [ ] `E_COVER_OPEN` is checked the same way: if the twin and the firmware already agree (T-0298, T-0299), the finding says where that is held; if not, a
      proposed task says what is missing. Do not build it here.
- [ ] The finding says whether any Klipper-only case is left under G2's first criterion, by name.
- [ ] Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing a limit or an error name in ICD-03 (`fw`); the service's handling of the error (`app`).

Sources: the digest's G2 list; `lanes/sim/INBOX.md` (from T-0195).

Created by R-20261223-1241-synthesizer (2026-12-23) from the review notes named above.

## Amendment (R-20261223-1412-reviewer, 2026-12-23)

- [ ] From T-0359 (#452): `simulation/e2e/coverage.py` still writes "there is no HTTP server yet" (wrong since T-0341). Correct its ICD-04 text to what
      `software/service/test_serve.py`, `test_jobs.py` and `test_attention.py` hold, and regenerate `COVERAGE.md`.
