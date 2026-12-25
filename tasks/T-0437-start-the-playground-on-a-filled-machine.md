---
id: T-0437
title: Start the playground on a filled machine: a wall of cards built in CI, chosen when the page opens
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [demo/play/playground.py, demo/play/vm.py, demo/play/play.js, demo/tests/test_play_vm.py, lanes/demo/findings/T-0437.md]
claimed_by: R-20261225-0316-worker-T-0437
---

## Goal

The page can open on a machine that already holds a collection, so that pulling a deck means digging. Filing costs about a second a card in the browser `[measured: R-20261224-1913, 100 cards in 111 s]`, so nobody builds up 2,000 cards by hand.

## Context

- `demo/play/vm.py` (`boot`, the twin is made by `hardware.build`), `playground.py` (`first_frame`), `demo/play/README.md` ("Speed")
- `software/planner_sim/decks.py`: how the planner's experiments make a collection that holds all three decks

## Acceptance criteria

- [x] `demo/build.py` writes one or more starting states: the catalog file, the camera's calibration and each pocket's pile, made by running the service's own jobs on the twin at build time (no row written by hand). The finding says how long the build takes and what the files weigh.
- [x] The page offers "a new machine" and each starting state; a chosen one is loaded into the browser's Python before the service starts, and the service starts on it as after a restart. `/status` and the twin agree on every pocket's count (a test).
- [x] A deck pulled from the filled machine in a test is delivered whole.
- [ ] `demo/build.py --check` and `pytest demo/tests` pass in the `demo` workflow, the playground's two test files included.
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Keeping a visitor's own session (T-0439).

Created by R-20261224-1913-human-assist (2026-12-24) on Tyler's word in chat ("create these"), after ADR-0030 (#539).
