---
id: T-0404
title: Let the end-to-end person empty a retrieved tray that is not what the catalog says, and cancel lists on the way
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0397, T-0402]
needs: none
outputs: [simulation/e2e/, lanes/sim/findings/T-0404.md]
claimed_by: R-20261227-1757-worker-T-0404
---

## Goal

The suite answers a doubted retrieved tray only when it is right; when it is not, `Person.look_at_the_retrieved_tray` stops with an error. And no list is ever cancelled in it.

## Context

- `lanes/sim/findings/T-0389.md`, "Seen only at four times the thresholds" and "Proposed next tasks"; `simulation/e2e/harness.py` `Person`, `World.ask`, `World.bring`

## Acceptance criteria

- [ ] The person empties a retrieved tray that is not what the catalog says, then answers "it is right"; the catalog equals the twin afterwards and no pocket is wrong unnoticed.
- [ ] A list is cancelled in a dig, in a delivery and with a card in scratch, at 2, 3 and 4 columns; scratch ends empty and the same request brings the rest.
- [ ] `simulation/e2e/COVERAGE.md` is generated again (`FAULT` cause `cancelled` if a scenario reaches it); `sim e2e` stays inside its time limit.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself). A fault found in the service becomes an `app` task.

## Amendment (review of T-0421, #537)

The first criterion is largely met: `Person.look_at_the_retrieved_tray` empties a wrong tray and `World.repair` feeds the cards in again once no
pocket is in doubt, and the scenarios with a pair set down on the tray use it. Check what is left of it, then do the cancelled lists.

## Out of scope

- Any change to the service.

Created by R-20261224-0639-reviewer (2026-12-24) from review of T-0389 (#495).
