---
id: T-0207
title: Draft the setup and user-manual chapters that the decisions already allow
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0206]
needs: none
outputs: [release/guide/SETUP.md, release/guide/USER_MANUAL.md, lanes/docs/findings/T-0207.md]
claimed_by: R-20261211-0758-worker-T-0207
---

## Goal

OP-11 needs three guides; two are skeletons. Several decided things have nowhere to live yet. Write the chapters whose content is decided, in the format T-0115 fixed, marking the rest `OPEN` with the task that settles it.

Waits on T-0206 (same checker and style file).

## Context

- Items T-0115's amendments asked for and nobody carried: the calibration chapter (T-0098; commands now in ICD-03, T-0128), "the on-screen Stop is not an emergency stop" (ADR-0025), which cover to lift for a jam (ADR-0018), the screen's steps (T-0076)
- `lanes/vision/findings/T-0108.md` (Impacts → docs): what SETUP chapter 6 says about the card data: where it comes from, how the user starts an update, that the previous one is kept
- `lanes/bom/findings/T-0143.md`: no second microSD card; the board is flashed with the Pi's own card first (T-0117)
- `release/guide/STYLE.md`, including "How the guides reach the reader"

## Acceptance criteria

- [ ] SETUP has drafted chapters for flashing the board, the card data (index) and calibration; USER_MANUAL has filing, retrieving, clearing a jam (which cover, and that Stop on the screen is not an emergency stop) and updating the card data. Anything undecided is an `OPEN` line naming its task.
- [ ] `python3 lanes/docs/check_guides.py` passes; `python3 lanes/qa/release_checks.py` passes (a new `[assumed]` under `release/` fails it: state values as `OPEN` or cite the source instead).
- [ ] Evidence tags. Finding with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The install script's steps (T-0162, after T-0158). Pictures (demo).
