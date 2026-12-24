---
id: T-0421
title: Interrupt a list while two cards are on the cup, and find out why a few one-card interruptions fail
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0402, T-0403]
needs: none
outputs: [simulation/e2e/, lanes/sim/findings/T-0421.md]
claimed_by: R-20261224-1915-worker-T-0421
---

## Goal

Since T-0403 the end-to-end list scenarios interrupt only a move that carries one card. A power cut or a shutdown with a pair on the cup has no scenario, and in T-0403's sweep of `main` all 6 such
cases failed. 3 of 234 one-card cases failed too, and nobody knows whether the scenario's helper or the service is wrong. After this task each failure has a cause and a home.

## Context

- `lanes/app/findings/T-0403.md` ("Two more things found on the way", Proposed next tasks: 3 columns, seed 1 dig, set down; seeds 28 and 38 dig, corridor); `lanes/sim/findings/T-0389.md`
- `simulation/e2e/test_e2e.py` (`LEGS`, `ready_for_a_list` and the tests that use them); `software/service/STATE_MACHINE.md` sections 5 and 7
- The seeds were found on the code before T-0403 merged: every added touch shifts the twin's random numbers, so sweep again rather than trust the three seeds

## Acceptance criteria

- [ ] A scenario interrupts a dig and a delivery with two cards on the cup, by power cut and by shutdown, at two, three and four columns. It ends with the catalog matching the twin or every wrong
      pocket in doubt; if the service does not manage that, a strict expected failure names an app task written in this pull request.
- [ ] A sweep of at least 200 one-card interruptions is run again; every failure is traced to the helper (mended here) or to the service (a failing case and an app task).
- [ ] The finding says whether any of these ends silently wrong, or only stops and asks a person.
- [ ] `sim e2e` and `sim pi parity` pass and `COVERAGE.md` is generated again. Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing the service; the extra card on the retrieved tray (T-0402).

Created by R-20261224-1219-reviewer (2026-12-24) from review of T-0403 (#513).
