---
id: T-0494
title: Say whether the track's home switch can be read on a level change, to find a stalled track in seconds, and build it if it can
lane: fw
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [release/firmware/, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0494.md]
claimed_by: R-20261229-0340-worker-T-0494
---

## Goal

A stalled track motor is found today by a `HOME` the service sends after a jam, at the start of a job and every 50 cards (T-0489):
16 to 20 s each, and a stall no card shows can last up to 50 cards. T-0420 proposed a cheaper look: on a level change the cart is in
the tower anyway, where the track's home switch is. If the firmware reads the switch there, a lost step shows in a second or two. This
task says whether that works with stock Klipper as pinned, and builds it if it does.

## Context

- `lanes/sim/findings/T-0420.md`: "Proposed next tasks", fourth line, and the tables on what a stall costs
- `lanes/app/findings/T-0489.md`: what the service does now (`pickplace.HOME_EVERY`, `[assumed]` until B-002)
- ICD-03 section 4 (what `HOME` does and when the service sends it) and section 3 (error strings); the document is marked ready to freeze and may be Frozen when this task runs: `docs/interfaces/README.md` says how a frozen document changes
- `release/firmware/`: the macros for a level change; ICD-01 (where the cart stands on a level change, where the X home switch trips)
- `lanes/mech/findings/T-0393.md` and `home_strip.py`: how exactly the switch's trip point is set (the reading is only as good as that)

## Acceptance criteria

- [ ] The finding says, from Klipper's own documents or source as pinned in `release/firmware/versions.env` (looked up, not recalled), which way reads a homing switch outside a homing move (`QUERY_ENDSTOPS`, a probing move toward the switch, or neither) and what each costs in time and in travel.
- [ ] It says whether the cart's place on a level change is at, before or past the switch's trip point as drawn, and so what a reading there can tell: with the trip point's tolerance, the smallest loss of steps it would show `[computed from assumed]`.
- [ ] If it can show a loss of one pole pair or less: built in the macros, answered to the service by an error string or a status the service already reads, held by a test in `sim-klipper`, and written into ICD-03 with its change-log line. No command is renamed and no existing answer changes its meaning. The `app` half (what the service does with it, and whether `HOME_EVERY` may then grow) is a proposed task, not done here.
- [ ] If it cannot: the finding says why in two or three sentences, nothing is built, and the proposal is closed.
- [ ] `sim-klipper`, `sim twin` and `sim e2e` pass on the pull request.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing when the service sends `HOME` (app).
- An encoder or any bought part.

Created by R-20261228-0458-synthesizer (2026-12-28) from the review note of T-0420 (#672). G2's freeze does not wait on this task (C-2300).

## Amendment (R-20261228-1511-synthesizer, 2026-12-28)

The six interface documents are **Frozen** since gate G2 (2026-12-28). If this task changes one: a value, a tolerance or a sentence that names nothing new goes in with one change-log
line; a new or changed name, shape, frame, pin, command or field needs an ADR that names every lane affected (`docs/interfaces/README.md`, ADR-0021 decision 5).
