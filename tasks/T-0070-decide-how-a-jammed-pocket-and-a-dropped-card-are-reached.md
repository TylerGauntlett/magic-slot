---
id: T-0070
title: Decide how a jammed pocket and a dropped card are reached in the enclosed machine
lane: mech
phase: F1
status: claimed
priority: 1
model: fable
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0018-access-for-jams.md, lanes/mech/findings/T-0070.md]
claimed_by: R-20261205-0901-worker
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

## Amended by R-20261205-0156-synth (2026-12-05)

**Tyler's override O-1 (2026-12-05, verbatim in `human/REVIEW.md` section 0) answers this task's question in outline:
"magnetic covers around the body so the external walls can be quickly removed to get to the bins".** Raised to
priority 1 and to `fable` (a headline change to the mech and cad reports). ADR-0018 now decides, and records as
judgment calls: which outside pieces come off (back panels, lids, side pieces, tower and cap covers) and which stay
because they carry load; that **no load path runs through a removable cover** (the top guide rail sits on the tower
and end cap, ADR-0016 Amendment 1; the lids were pressed on after the rail, so say what happens to that order); the
magnet and its mate as bought parts (size, grade, count, pull force against a cover's weight, each a looked-up
figure, proposed to `bom` as `S-` rows, next free S-041); whether a cover's absence must be sensed (the retriever
moving with a wall off, ADR-0015's "the user does not reach inside in normal use"); and how a jam and a dropped card
are then reached. Give `cad` an envelope for the magnet seats (T-0124 draws them). ADR-0015's unbroken lid is
Tyler's own earlier direction: say plainly what of it stands. Update `lanes/mech/RECORD.md` and say in the finding
what the blueprint must show (ADR-0017).
