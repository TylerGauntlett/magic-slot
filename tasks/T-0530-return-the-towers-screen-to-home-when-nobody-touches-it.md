---
id: T-0530
title: Return the tower's screen to Home after two minutes without a touch, as the wireframes say
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0521]
needs: none
outputs: [software/app/web/app.js, software/app/test_app_in_browser.py, lanes/app/findings/T-0530.md]
claimed_by: R-20261230-1924-worker-T-0530
---

## Goal

`software/app/wireframes.html` (notes to the "Machine" frames, and the table row "Home") says that the machine's screen goes back to Home after 2 minutes without a touch. The app does not do it,
so whoever walks up finds the last person's search.

## Context

- `lanes/app/findings/T-0521.md`, "Proposed next tasks"; `darkens()` in `software/app/web/app.js`, which already knows the time of the last touch
- `test_the_machine_s_screen_goes_dark_after_the_time_set_on_a_phone` in `software/app/test_app_in_browser.py`
- A question the machine is asking, a calibration step or a half-typed entry may be on the screen when the two minutes are over: decide what stays

## Acceptance criteria

- [ ] With `?screen=machine`, any page goes to Home after 2 minutes without a touch, except where the finding says it stays and why. A phone or laptop never does.
- [ ] A dim time under 2 minutes does not leave another page behind the black sheet when it wakes.
- [ ] A browser test shows both, and fails without the change. The user manual says so in one sentence.
- [ ] `service`, `guide pages` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- A setting for the two minutes (ICD-04 would have to change).

Created by R-20261229-1344-reviewer (2026-12-29) from T-0521's finding (#740).
