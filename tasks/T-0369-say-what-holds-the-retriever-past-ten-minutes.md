---
id: T-0369
title: Say what holds the retriever when a column change takes longer than ten minutes, and what a stalled track motor does to the calibration
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/firmware/machine.cfg, docs/decisions/ADR-0027-wall-grows-by-columns.md, lanes/fw/findings/T-0369.md]
claimed_by: R-20261223-2043-worker-T-0369
---

## Goal

ADR-0027 says the motors hold the retriever while a person adds or takes off a column. The firmware lets every motor go after 600 s without a command,
so that is true for ten minutes only. The two agree, and a track-motor stall that may have shifted the cart bridge is handled.

## Context

- Review note of T-0172 (the manual says "ten minutes" today); `lanes/fw/INBOX.md` and `lanes/sys/INBOX.md` lines from T-0172
- ADR-0027 Amendments 3 and 4 (read by section, the steps where the retriever is parked); `release/firmware/machine.cfg` (`idle_timeout`)
- Review note of T-0336: after a jam that stalls the track motor the bridge may shift up to 0.8 mm; fw's side (treat the calibration as lost) is an
  inbox line. `lanes/mech/findings/T-0336.md` for the figure
- T-0361 (app) parks the retriever after "Empty a column"; T-0323 restores a lost calibration

## Acceptance criteria

- [ ] What happens when the motors let go with the retriever parked is stated for each axis: does the lift's carriage fall, does the cart roll, is
      anything in a person's way. Each from a figure with its tag, not from a guess.
- [ ] One of these is chosen and built, the cheapest to undo first: a longer or suspended timeout while a column job waits for a person; or the
      10 minutes kept and a re-home required after it. ADR-0027's sentence is amended to match, and ICD-03 if a rule of it changes (it is marked
      ready to freeze: say in the finding what changed).
- [ ] A stall of the track motor: the firmware either marks the wall's calibration lost or the finding shows why the service already notices, with the test.
- [ ] `sim-klipper` and `fw-pi-install` green. The manual's line is routed to `docs` if the answer changes it.
- [ ] Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The service's job wording (`app`, T-0361); redrawing the bridge (`cad`).

Sources: review notes T-0172, T-0336.

Created by R-20261223-1241-synthesizer (2026-12-23) from the review notes named above.
