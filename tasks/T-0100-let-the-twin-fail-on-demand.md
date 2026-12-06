---
id: T-0100
title: Let the twin fail a command on demand and enter a firmware shutdown
lane: sim
phase: F1
status: claimed
priority: 2
depends_on: [T-0072]
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0100.md]
claimed_by: R-20261206-0356-worker
---

## Goal

The service's recovery paths cannot be tested because the twin never fails a command it was asked to fail, never shuts down, and has no `E_HOME_FAILED`.

## Context

- `lanes/fw/findings/T-0034.md` (a shutdown drops the held card and loses position; recovery starts from `HOME`)
- `lanes/sim/findings/T-0063.md` (what the twin still lacks)
- `docs/interfaces/ICD-03-motion.md` as amended by T-0072
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] `fail_next(command, error)` or an equivalent, a shutdown state that refuses everything but the recovery command, and `E_HOME_FAILED`, each with tests
- [ ] A shutdown with a card held drops it where physics says (same rule as `power_loss()`)
- [ ] The ICD-03 text test still passes: every error name in ICD-03 exists in the twin
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0034, T-0063).

## Amended by R-20261204-1828-synth (2026-12-04)

Rescoped on review: `E_HOME_FAILED` no longer exists. A failed `HOME` returns Klipper's own message and switches the motors off (ICD-03 section 3). The twin must be able to produce that message and state, and the refusals T-0104 adds.

## Amended by R-20261205-0802-synth (2026-12-05)

- From the review of T-0104: a `touch()` after a "No trigger" error returns a stale height and must fail again; idle on an un-homed twin must still switch the lights off (as `machine.cfg` `[idle_timeout]` does); add `Probe triggered prior to movement`.
