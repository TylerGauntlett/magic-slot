---
id: T-0402
title: Take an extra card off the retrieved tray in the next request, when a job before it put the card there
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0389]
needs: none
outputs: [software/service/retrieval.py, software/service/jobs.py, software/service/test_retrieve_job.py, software/service/STATE_MACHINE.md, simulation/e2e/, lanes/app/findings/T-0402.md]
claimed_by: R-20261224-1218-worker-T-0402
---

## Goal

A delivery picks two cards and the job ends (a power cut, a doubted tray) before the second is taken back. The next request then takes that card for one the person left there,
and says `delivered` with one card too many on the tray.

## Context

- `lanes/sim/findings/T-0389.md`, "Fault 1"; `software/service/retrieval.py` `begin` (`before`) and `Standing` (`extra`); `STATE_MACHINE.md` section 8
- `simulation/e2e/test_e2e.py` `test_power_cut_between_a_double_and_its_return_leaves_no_extra_card`: a strict expected failure

## Acceptance criteria

- [ ] A card that a job put on the retrieved tray and that its list did not want is taken back to storage by the next request, or named to the person; the choice is a judgment call.
      A card that an earlier list did want stays where it is.
- [ ] `POST /jobs/estimate` counts the same moves as the job then makes.
- [ ] The end-to-end test above passes and its expected-failure mark is gone; `COVERAGE.md` is generated again.
- [ ] A unit test does the same for a job that ended because the retrieved tray came into doubt.
- [ ] `service`, `sim e2e` and `sim pi parity` pass. Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- A single card read one high at filing (T-0403).

Created by R-20261224-0639-reviewer (2026-12-24) from review of T-0389 (#495).
