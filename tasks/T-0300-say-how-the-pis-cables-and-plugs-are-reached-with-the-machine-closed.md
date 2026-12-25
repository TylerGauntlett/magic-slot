---
id: T-0300
title: Say how the Pi–board USB cable, the Pi's sensor plugs and the microSD slot are reached with the machine closed, and whether the board's light can be seen
lane: elec
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, lanes/elec/findings/T-0300.md]
claimed_by: R-20261225-2111-worker-T-0300
---

## Goal

Three `OPEN` lines in the guides wait on one answer (T-0267): where a person reaches the Pi–board USB cable and the
Pi's sensor plugs in the closed machine, and whether the controller board's red light is visible. T-0207 asked the same
of the microSD slot. The fault table of `release/guide/USER_MANUAL.md` tells the person to re-seat these.

## Context

- `lanes/docs/findings/T-0267.md` ("Left open", "Proposed next tasks"); `lanes/docs/findings/T-0207.md` (microSD).
- ICD-02 section 7 (the places in the drawn bases, T-0243) and `demo/cad_positions.json` (grep the Pi, the board and
  the base cover; do not read it whole); ADR-0018 for which cover comes off without tools.
- T-0240, T-0283 and T-0289 also edit ICD-02: merge `main` first.

## Acceptance criteria

- [ ] For each of the four (USB cable at both ends, the sensor plugs, the microSD slot, the board's light) the finding says
      which cover comes off, what is then in reach or in sight, from the drawn positions `[derived]`, and what stays
      `[assumed]` until the first build.
- [ ] If any cannot be reached without tools, the finding says so plainly and proposes the cheapest change (a cad or docs task).
- [ ] ICD-02 section 7 states the access in one row each; the docs lane gets the wording for the three `OPEN`s by its inbox.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Editing `release/guide/` (docs, T-0301 or after). Moving any part (cad).

Created by R-20261214-1504-synth (2026-12-14).

## Amended by the reviewer (R-20261223-0652-reviewer, 2026-12-23)

- From T-0162 (merged): `release/guide/SETUP.md` steps 2.4 (how the microSD slot is reached) and 2.5 (whether a light on the Pi can be seen) now wait on
  this task too. Give the docs lane the wording for both, and add the Pi's own light to the list in the first criterion. Step 3.2 also asks whether the
  Pi's Ethernet socket can be reached.

## Amendment (R-20261224-1112-reviewer, 2026-12-24)

From T-0301 (merged, #517; `lanes/docs/findings/T-0301.md`):

- [ ] The assembly guide now gives the board its first power on the open bases (steps 8.6 to 8.9), the last time its light and its microSD slot are in the open. Say whether the board's
      firmware should be written there instead of in `SETUP.md` chapter 1; if so, propose the docs task.
- [ ] Say where a multimeter reaches the lift's home switch (`W12`) in the built machine, for a person who cannot hear it click (step 21.3's `OPEN`).
