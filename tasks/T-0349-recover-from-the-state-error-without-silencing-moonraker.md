---
id: T-0349
title: Recover from the firmware state error without silencing Moonraker, and show the person why it stopped
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0340]
needs: none
outputs: [software/service/pickplace.py, software/service/motion.py, software/service/test_pickplace.py, docs/interfaces/ICD-03-motion.md, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0349.md]
claimed_by: R-20261223-1421-worker-T-0349
---

## Goal

With the control board unplugged or the variables file damaged, clearing the fault never makes things worse, and the app says what is wrong.

## Context

- ICD-03 section 3 (c) as T-0340 left it: `firmware_restart` in the state `error` with no serial port leaves Moonraker answering nothing about
  Klipper until the Klipper process is restarted; `POST /printer/restart` answered in that state. After `shutdown`, `firmware_restart` is right.
- `lanes/fw/findings/T-0340.md`, Evidence and "Proposed next tasks" [app]; `software/service/motion.py` (`ENDPOINTS_LINKED`), `pickplace.py` (T-0184's restart).
- `save_variables` reads `null` with HTTP 200 in the state `error`.

## Acceptance criteria

- [ ] In the state `error` the service sends `restart`, after `shutdown` `firmware_restart`, and in `startup` it waits; a test for each fails on `main` first.
      The finding answers whether a board that comes back after being unplugged needs `firmware_restart` as well, and in what order.
- [ ] A request that never answers ends in a fault within a stated time, not a hang; ICD-03 states the limit, tagged. The twin or a stand-in link plays it.
- [ ] `save_variables` read as `null` is never taken for "nothing stored", and nothing is sent to the firmware because of it.
- [ ] Klipper's `state_message` reaches the app with the `shutdown` fault (ICD-04 and `openapi.yaml` say where), so "Unable to parse existing variable file" is seen.
- [ ] The `service` and `sim e2e` workflows pass; `ENDPOINTS_LINKED` and ICD-03 name the same endpoints.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The Moonraker client itself; repairing the file at power-on (T-0348). T-0302 owns the wording for a recurring `recovery_failed`.

Created by R-20261223-0506-reviewer (2026-12-23) from review of T-0340 (#427).
