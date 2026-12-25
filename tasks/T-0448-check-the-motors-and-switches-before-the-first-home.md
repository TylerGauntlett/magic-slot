---
id: T-0448
title: Check each motor's direction and each home switch by hand before a new machine's first HOME
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/firmware/, release/software/install.sh, release/guide/SETUP.md, lanes/fw/findings/T-0448.md]
claimed_by: R-20261225-0841-worker-T-0448
---

## Goal

A new machine's first `HOME` runs only after a person has seen every home switch read and every axis move the right way, so a motor plugged in the wrong way round or a dead switch is found by a small, slow move and not by a full-speed run into a stop.

## Context

- `lanes/docs/findings/T-0429.md` ("Decisions proposed", "Proposed next tasks") and `sync` note of #553: the first `HOME` of a new machine runs at the end of `SETUP.md` step 3.6 (the service's install switches the service on, C-1920), before anyone has checked which way a motor turns or that a home switch reads. The step warns the reader and nothing more
- `release/guide/SETUP.md` chapter 4 ("Check the firmware") comes after the install; read chapters 3 and 4 by section
- The reach's home switch has a hard stop 1.5 mm behind zero (C-1944); the lift and the track rest on their switches alone
- The table "If the service's install stops" is held to `release/software/install.sh` both ways by `lanes/docs/test_check_guides.py`: a new stop or warning needs its row

## Acceptance criteria

- [ ] The setup guide has steps, before anything sends `HOME`, that read each home switch and the wall-end switch pressed and released by hand, and move each axis a few millimetres at low current away from its switch, with what the reader must see and what to do when it is the other way round (which plug, which line); they use commands the firmware has or gains here, named in ICD-03 if new
- [ ] Nothing homes a machine on which those steps were not confirmed: decide whether the install leaves the service off until then, or the service's first `HOME` waits for a confirmation, and record the choice as a judgment call; a test holds it on the twin or in `fw` / `service install`
- [ ] `guide pages`, `fw` and the install workflows green on the pull request; if ICD-03 changes, say in the finding whether its "ready" mark still stands (T-0405 edits the same file: merge `main` first)
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Detecting a reversed motor without a person (no encoder on any axis)
- The assembly guide's first power on the open bases (steps 8.6 to 8.9)

Created by R-20261225-0748-synthesizer (2026-12-25), from the review note of T-0429.
