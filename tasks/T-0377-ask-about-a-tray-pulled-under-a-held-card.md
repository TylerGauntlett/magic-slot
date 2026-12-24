---
id: T-0377
title: Ask about a tray that is pulled out while a card is held over it, in the machine and in the attention list
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0359]
needs: none
outputs: [software/service/, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0377.md]
claimed_by: R-20261224-0318-worker-T-0377
---

## Goal

When a tray comes out with a card on the cup, the app says so and the job goes on once the tray is in. `STATE_MACHINE.md` section 4 specifies it; the model does
not have it, so no `tray_open` item ever opens (ICD-04 2b).

## Context

- `lanes/app/findings/T-0359.md` ("Not covered"); `STATE_MACHINE.md` section 4 (`grep -n tray_open`); ICD-04 section 2b's `tray_open` row
- `software/service/pickplace.py` (`TRAY_OPEN`, `prompt`, `ASKS`), `attention.py` (`CHOICES`, `items`)

## Acceptance criteria

- [ ] A tray pulled with a card held, on the way to it and over it, stops the card's descent; the item opens with ICD-04's fields, and closes as 2b says.
- [ ] The state machine document, the model and ICD-04 agree; the test that holds the document to the model covers the new rows.
- [ ] Tests over a socket, for each tray: pulled and put back, pulled and the service restarted, pulled and Stop now. The catalog matches the twin each time.
- [ ] `service`, `sim e2e` and `sim pi parity` pass. Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- A card dropped into an open tray's gap (a loose card, already asked about).

Created by R-20261223-1412-reviewer (2026-12-23) from review of T-0359 (#452).
