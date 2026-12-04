---
id: T-0070
title: Decide how a jammed pocket and a dropped card are reached in the enclosed machine
lane: mech
phase: F1
status: todo
priority: 2
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0018-access-for-jams.md, lanes/mech/findings/T-0070.md]
claimed_by:
---

## Goal

ADR-0015 says the user never reaches inside. The state machine has two states that need a hand: a card lodged in a pocket mouth and a card loose in the corridor or well. Decide the access and record it as ADR-0018.

## Context

- `software/service/STATE_MACHINE.md` (`JAMMED`, `LOOSE`), `lanes/app/findings/T-0059.md`
- `docs/decisions/ADR-0015-enclosed-modular-bins.md`, `docs/decisions/ADR-0016-bin-module-mechanics.md`
- `lanes/cad/findings/T-0065.md` (lid goes on last and holds the back panels; front window)
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] At least two options compared for each case (for example lift-off lid, hinged window, clean-out slot in the corridor floor, a floor that slopes to the front, the retriever sweeping a dropped card to the well)
- [ ] The chosen access states what the user opens, whether the machine must be powered down, and what the service is told (a switch, or the prompt alone)
- [ ] What it asks of `cad` and `elec` is listed as proposed tasks; the demo impact is stated
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1503-synth

ADR-0017 was taken by the blueprint decision (human-assist run, 2026-12-04). **This task's ADR is ADR-0018.** See also `docs/interfaces/README.md` conflict 11 (lift-off lid as service access; a corridor floor that lets a card slide to a clean-out slot) and ADR-0017's rule: if the access changes what the machine looks like, the twin or `demo/` shows it in the same PR.
