---
id: T-0431
title: Tell the person when to feed in the cards taken off a doubted retrieved tray
lane: app
phase: F1
status: review
priority: 3
model: opus
depends_on: [T-0421, T-0430]
needs: none
outputs: [software/service/attention.py, software/service/test_attention.py, software/service/test_reverify_job.py, docs/interfaces/ICD-04-service-api.md, software/app/openapi.yaml, software/app/web/app.js, software/app/wireframes.html, software/app/test_app_in_browser.py, lanes/app/findings/T-0431.md]
claimed_by: R-20261228-0500-worker-T-0431
---

## Goal

When a pair was set down on the retrieved tray in an interruption, the person finds a card there that is not on the list and empties the tray. Fed in before the source pocket is checked, that card is taken for a
new one and the old copy is later listed missing: reported, but a card looks lost that is not. After this task nobody is led into that order.

## Context

- `lanes/sim/findings/T-0421.md`, "A pair on the cup" (last bullet: read from the code, not run) and Proposed next tasks
- `software/service/attention.py`: the `suspect_pocket` item; the app that shows it is `software/app/web` (ADR-0030); `software/service/pickplace.py`: `_known`, `reverify_one`; ICD-04 section 2b
- `simulation/e2e/harness.py` `Person.look_at_the_retrieved_tray`, `World.repair`: the scenario waits, which nothing tells a real person to do

## Acceptance criteria

- [ ] A service test shows the wrong order's outcome first (one card new, one missing), or shows that it does not happen, in which case the task ends there.
- [ ] Either the item for a doubted retrieved tray tells the person to keep the cards until the doubted pockets are checked, or intake matches a card against what a doubted pocket lists. The choice is a judgment call.
- [ ] ICD-04 or ICD-05 says it if a field or a rule changes; `service` and `sim e2e` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- How recovery decides where a card is (T-0430).

Created by R-20261224-2038-reviewer (2026-12-24) from review of T-0421 (#537).
