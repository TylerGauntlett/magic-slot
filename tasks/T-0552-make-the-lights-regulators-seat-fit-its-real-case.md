---
id: T-0552
title: Make the lights regulator's seat fit its real case, 58.4 mm deep with its rail feet, and give the jack and the Pi's plug their real room
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0535]
needs: none
outputs: [cad/parts/bin_shell.py, cad/tests/, lanes/mech/base_layout.py, docs/interfaces/ICD-02-electrical.md, release/guide/ASSEMBLY.md, demo/components.json, lanes/cad/findings/T-0552.md]
claimed_by: R-20261230-0525-worker-T-0552
---

## Goal

T-0535 drew the regulator (Mean Well DDR-15G-5, S-057) from the maker's sheet: it is 58.4 mm deep over its two DIN-rail feet, and a spring tab stands 2.2 mm out past its input end. Its seat in base 1 is made for
54.5 mm, so the part that is bought does not go in. After this task it does, one way round, and the guide, ICD-02 and the page say the same way. It has to be right before base 1 is printed for the machine.

## Context

- `lanes/demo/findings/T-0535.md`, "Do the real shapes fit?" and Impacts; the model is `cad/bought/ddr15g5.py`
- `REG_BODY`, `REG_FEET`, `REG_STOP`, `LEVER_RACKS`, `JACK`, `JACK_BODY` in `cad/parts/bin_shell.py`; `light regulator` and `Pi USB-C plug (power)` in `lanes/mech/base_layout.py`
- ICD-02 section 7, the rows of the regulator (no corner stop in front) and of the floor wire lane (y 0 to 6, for `W01` and `W10`)
- `release/guide/ASSEMBLY.md` step 4.9: its picture line has the groove for the rail toward the **back**, the way round that T-0535 found cannot go in; the page draws it toward the front (C-2514). Steps 18.2 and 18.3 lift it out and lay it back
- T-0541 and T-0309 draw in the same file; B-006's prints: a change to a base makes an earlier print stale, so say which pieces change

## Acceptance criteria

- [ ] The regulator's real solid (`cad/bought/ddr15g5.py`, not its box) stands in its seat without touching a stop, a wall or the deck, and a test in `cad/tests/` holds that; the wires' lane in front keeps the room ICD-02 gives it, or ICD-02 says what it has now and why `W01` and `W10` still fit.
- [ ] One way round: the seat, ICD-02 section 7, guide step 4.9 and the page's rotation agree, and the output's screws can be reached as step 18.2 asks.
- [ ] `base_layout.py` uses the regulator's real depth, and for the Pi's USB-C plug its published 12 × 6.65 mm and 30 mm of body before the cord bends (`cad/bought/pi_supply_15w.py` `PLUG`); its checks pass, or the finding says what gives way.
- [ ] The jack's 10 mm hole suits a round end of 10 to 11 mm `[assumed]` (the seller's pictures; no page gives it), or stays, with the reason; what calipers must still settle is a line on the bench page that is read before the tower base is printed.
- [ ] `cad`, `demo`, `guide pages`, `release checks` and `board` pass; the collision sweep has no new conflict and no accepted exception. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Another regulator. The pump's seat (T-0413), the valve's screws (T-0541), the cover loop's channels (T-0309).

Created by R-20261230-0348-reviewer (2026-12-30) from review of T-0535 (#772).
