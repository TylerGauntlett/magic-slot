---
id: T-0149
title: Make a timeout or a dropped connection end in FAULT, and bound the pump while a fault holds a card
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [software/service/, lanes/app/findings/T-0149.md]
claimed_by: R-20261205-1745-worker
---

## Goal

T-0141 made every motion error end in FAULT. The review of #143 found the gap left: an exception that is not a `MotionError` (a timeout, a dropped Moonraker connection) still escapes raw from boot, restart, `fault_cleared()` and a normal cycle, and leaves the state at `TO_DST` or `TO_SRC` with the card held and the pump on; every later call answers `busy` until a restart.

## Context

- `lanes/app/findings/T-0141.md`, `sync/runs/R-20261205-1624-synth.md` (review of #143)
- `software/service/pickplace.py` near lines 228, 309 and 752; `motion.classify` already has an `other` kind
- `lanes/sim/findings/T-0140.md` (the twin's `crash_mm`, `fast_crash`, `probe_locked`)
- `docs/interfaces/ICD-03-motion.md` section 3: FAULT keeps the pump as it was; the firmware idle timeout does not fire while the pump runs

## Acceptance criteria

- [ ] A `TimeoutError`, `ConnectionError` or any other exception from a motion command, on every path (boot, restart with a journal, `fault_cleared()`, a cycle, idle-park homing), ends in FAULT with a named cause and never a raw exception or a non-terminal state; one test per path
- [ ] After such a fault `fault_cleared()` works once the transport is back (test)
- [ ] Decide and record what the pump does while a fault holds a card: a time limit after which the card is released over a safe place, or none; `[assumed]` values named
- [ ] "3 errors in a row" is 3 on every entry to recovery (it is 4 when recovery starts from a cycle error), or the document says 4
- [ ] The redundant `probe_errors_lock` shim is gone; a lodged-card-with-`EXPECT` scenario uses the twin's `crash_mm`; the service still never sends `TOUCH EXPECT=`
- [ ] The service suite passes (100 tests on `main` today)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Gating recovery moves on the cover loop (after T-0071)
- Sending `TOUCH EXPECT=` (after T-0137)
