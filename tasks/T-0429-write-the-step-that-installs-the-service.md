---
id: T-0429
title: Write the setup guide's step that installs the Card Catalog service, and open the chapter on the app
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0395]
needs: none
outputs: [release/guide/SETUP.md, lanes/docs/findings/T-0429.md]
claimed_by: R-20261225-0150-worker-T-0429
---

## Goal

A builder who follows the setup guide ends with a Pi that answers the app. Today chapter 3 runs only the firmware's install; its `OPEN` says that the service's own script is not written, but it is, and since T-0395 it
also switches the service on.

## Context

- `release/guide/SETUP.md` chapter 3 (step 3.5 and the `OPEN` after it), chapter 4 (the `OPEN` on the machine's own screen; step 4.5 switches the Pi off), chapter 5 (its `OPEN`), and the table "If setup stops"
- `release/software/README.md`, `release/software/install.sh` (its `die`, `WARNING` and `done:` lines); `lanes/app/findings/T-0395.md`, `lanes/app/findings/T-0354.md`
- T-0426 (refuses card jobs until the wall was calibrated once): the guide's order keeps step 7.2 before any card is filed, whether or not it has merged

## Acceptance criteria

- [ ] A step after step 3.5 runs `~/magic-slot/release/software/install.sh`; its check quotes the lines the script really prints, and it says what to do when the script asks for a restart because `/dev/i2c-1` is not there yet.
- [ ] The table "If setup stops" has every line on which that script stops or warns, held to the script by a test or by `check_guides.py`, or the finding says why not.
- [ ] The `OPEN` naming T-0354 in chapter 3 goes. Chapter 4's and chapter 5's `OPEN`s go as far as the app and the screen are built; what is not built stays `OPEN` with the task that holds it.
- [ ] The chapter says that nothing moves by itself once the service is on, or what does move, taken from `software/service/STATE_MACHINE.md` (start-up), with the reader's hands in mind.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Any change of an install script or of the service; how the Pi's card slot is reached (T-0300); the cold read (T-0355).

Created by R-20261224-1811-reviewer (2026-12-24) from review of T-0395 (#529).
