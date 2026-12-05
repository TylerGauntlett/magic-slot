---
id: T-0125
title: Decide the screen on the machine and record the requirement change (ADR-0025)
lane: sys
phase: F1
status: review
priority: 1
model: fable
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0025-screen-on-the-machine.md, docs/REQUIREMENTS.md, docs/ARCHITECTURE.md, docs/decisions/ADR-0022-demo-lane.md, lanes/sys/findings/T-0125.md]
claimed_by: R-20261205-0902-worker
---

## Goal

Tyler wants a screen attached to the machine that lets you see the catalog, "similar to a 3d printer screen" (override O-2). That reverses ADR-0022 decision 5 ("no screen on the machine") and changes the requirements. Decide what the screen is and does, on paper, so app, elec, bom, cad and demo can each do their part.

## Context

- `human/REVIEW.md` section 0 (Tyler's words, O-2)
- `docs/decisions/ADR-0022-*.md` decision 5; `docs/decisions/ADR-0011-*.md` (remote access off the MVP)
- `docs/REQUIREMENTS.md`, `docs/ARCHITECTURE.md`, `docs/interfaces/ICD-02-*.md` (Pi pins and power), `docs/interfaces/ICD-04-service-api.md`
- `lanes/app/RECORD.md` (eight screens), `lanes/elec/RECORD.md` (two supplies, 5 V budget), `docs/decisions/ADR-0021-authority-order-and-freeze.md`
- `lanes/sys/LANE.md`, `lanes/sys/INBOX.md`

## Acceptance criteria

- [x] ADR-0025 chooses the class of screen (for example a DSI or HDMI touch panel on the Pi against a small serial display), its size and how it is driven, with at least two stocked candidates looked up (price, power draw, size, each `[verified: url, date]`), and what it costs the Pi 4 in pins, power and load
- [x] It says what the screen shows and does for the MVP (catalog search and browse at least; whether it can start an intake or a retrieval; whether the phone app stays the main way in) and where on the machine it sits, each as a judgment call with the alternative and the cost to switch
- [x] `docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` carry the change with a change-log line naming Tyler's words and date; ADR-0022 decision 5 is marked superseded
- [x] The finding proposes one task each for app (screens and kiosk mode), elec (power and connection), bom (register row), cad (mount and cable way) and demo (draw it; retire the "no screen" phone note and its test)
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Drawing the mount, writing the UI or adding a register row.
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0156-synth from Tyler's override O-2 of 2026-12-05.

## Amended by R-20261205-0802-synth (2026-12-05)

- `lanes/demo/RECORD.md` still lists "adding a screen" under what would need re-approval, and the page's "no screen" note and `test_no_screen_on_the_machine` stand until this task's finding routes the change (T-0134 fixes the report line).
