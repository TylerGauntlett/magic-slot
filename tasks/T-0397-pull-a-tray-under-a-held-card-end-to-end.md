---
id: T-0397
title: Pull a tray out under a held card in the end-to-end suite, and let the twin drop a card into a bay whose tray is out
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0377, T-0382]
needs: none
outputs: [simulation/twin/twin.py, simulation/twin/test_twin.py, simulation/e2e/, software/service/test_held_tray.py, software/service/test_pickplace.py, lanes/sim/findings/T-0397.md]
claimed_by: R-20261227-1416-worker-T-0397
---

## Goal

The end-to-end suite, and with it real Klipper, covers the wait of T-0377 (`TRAY_HELD`), and a card dropped above an open bay lies where a real one would.

## Context

- `lanes/app/findings/T-0377.md`, "Impacts" (sim) and "Proposed next tasks"; `software/service/STATE_MACHINE.md` section 4 (`grep -n TRAY_HELD`)
- `simulation/e2e/harness.py`, `Person.attend` (does not know `TRAY_HELD`: it returns with a card held); `simulation/twin/twin.py`, `_vent`

## Acceptance criteria

- [ ] A scenario pulls the retrieved tray, and one the reject tray, with a card on its way there; `Person.attend` pushes it in, the job ends and the catalog matches the twin.
- [ ] The Klipper replay runs the stream with the wait in it: nothing times out and the motors stay on while the pump runs.
- [ ] A card dropped above a tray that is out lies loose in the bay, not across the mouth of a tray that is not there. The service's Stop now tests that relied on the
      old place are corrected, and what the service then does when the tray is pushed in over the card is stated.
- [ ] `simulation/e2e/COVERAGE.md` is generated again; `sim e2e`, `sim pi parity` and `service` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- What a tray sliding out under the cup does to a real card (contact physics: the bench).

Created by R-20261224-0412-reviewer (2026-12-24) from review of T-0377 (#494).

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0382 (#498): the service now looks at the reject tray too when it is shut, and only its own unit tests play that. One criterion more:

- [ ] A scenario rejects a read and an unread card, `Person.empty_tray` takes both off the reject tray and they are fed in again: each is in the catalog once, the
      read one under its old `card_id`, and `COVERAGE.md` shows the move kind `remove` as covered. One takes only some of three: intake waits for `reject_tray_not_empty`.
