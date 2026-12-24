---
id: T-0415
title: Open the input/output bin's lintel for the tray switches' wires
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0400]
needs: none
outputs: [cad/parts/bin_shell.py, cad/tests/, lanes/cad/findings/T-0415.md]
claimed_by: R-20261224-1729-worker-T-0415
---

## Goal

The three tray switches' six wires can leave the input/output bin. Today the lintel's hollow is closed at the bin's left end and by two webs, so the bin would be printed with no way out. It comes before the order point.

## Context

- ICD-02 section 7, row "Tray switch wires"; `lanes/elec/findings/T-0400.md`, "The trays' wires" and Impacts (cad); `lanes/elec/scripts/cable_runs.py` `tray_runs()`
- `cad/parts/bin_shell.py` `_lintel()`, `build_shell(io=True)`, `SIDE_T`, `BEAM_TIP_Y`; the tower's front inner corner (x −12, y 8)

## Acceptance criteria

- [ ] First show on the built part whether the hollow is closed where the finding read it in the source (the left end, x 72 and x 144).
- [ ] Holes of 8 × 6 mm or as much as the wires need, in one line, and a way to thread the wires that a builder can follow with the hollow closed on top; the finding describes it.
- [ ] The wires enter the lift tower clear of everything that moves (nothing in front of y 18.5), and the bin still prints without support where it did before. No line of sight into the machine opens.
- [ ] A check fails if one of the holes closes again; the blueprint shows the three pairs on that route (`w-trays` is drawn as one wire on GPIO 17 today).
- [ ] `cad`, `demo` and `board` are green; finding written with evidence tags, Impacts (elec, docs, demo), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The pick head's wire hole (T-0408); the bases' channels (T-0309).

Created by R-20261224-1021-reviewer (2026-12-24) from review of T-0400 (#512).
