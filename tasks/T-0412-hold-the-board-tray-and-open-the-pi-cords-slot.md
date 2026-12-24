---
id: T-0412
title: Hold the control board's tray without a screw through the floor, and open the Pi cord's slot for its plug
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0399]
needs: none
outputs: [cad/parts/bin_shell.py, cad/tests/, lanes/cad/findings/T-0412.md]
claimed_by: R-20261224-1242-worker-T-0412
---

## Goal

The board base and the tower base can be built as drawn: the tray stays put with parts the order holds, and the Pi's power cord goes in with its plug on. Both are prints, so this comes before the order point.

## Context

- `lanes/docs/findings/T-0399.md`, Evidence and Impacts (cad); `release/guide/ASSEMBLY.md` steps 4.2, 4.4 and the `OPEN`s at the end of chapter 4
- `cad/parts/bin_shell.py`: `TRAY_SCREWS`, `TRAY_SCREW`, `TRAY_T`, `SHELL` (2 mm of tray and 3 mm of floor for an M3 × 8, F-006), `GROMMET` (8 × 6 mm, closed), `STRAPS`, `STRAP_SLOT`
- `lanes/mech/base_layout.py` has the plug at 12.4 × 6.5 mm `[assumed]`
- `human/bench/B-006-base-joint.md` has Tyler print `bin_base` and `bin_base_board`. A change to either makes a print made earlier stale: prefer a fixing in the tray alone, and if a base must change, say so on that page

## Acceptance criteria

- [ ] The tray is held against lifting and sliding, with no hole through the floor and no screw longer than the material under it, using fixings already in the register if any do. It comes out again with the base in the wall or the finding says why not.
- [ ] The Pi cord's plug passes its slot with a stated gap; the plug's size is read from the supply's page or drawing, or stays `[assumed]` with the slot sized to forgive it. No line of sight into the machine opens.
- [ ] The straps under the board deck have a drawn place, or the finding says why the 1 mm over the chain is enough.
- [ ] A check fails when a screw is longer than what it goes into, for every screw in the bases.
- [ ] The blueprint shows it (`demo/`); lock and positions files follow; `cad`, `demo` and `board` are green.
- [ ] Finding written with evidence tags, Impacts (docs: the text for steps 4.2 and 4.4; bom; qa: B-006), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The pump's seat (T-0413); the cable chains (T-0406); the cover loop's channels (T-0309).

Created by R-20261224-1021-reviewer (2026-12-24) from review of T-0399 (#507).
