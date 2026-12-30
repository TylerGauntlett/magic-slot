---
id: T-0541
title: Draw the valve's two screw holes in the board deck and move the pump's collars in, from the published sizes, and put the screws in the register
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0534]
needs: none
outputs: [cad/parts/bin_shell.py, cad/tests/, release/bom/bom.csv, release/guide/ASSEMBLY.md, lanes/cad/findings/T-0541.md]
claimed_by: R-20261230-0348-worker-T-0541
---

## Goal

Since T-0534 the valve is Clippard's EV-3-24 (S-089). It stands upright, its vent is a hole in its top that no tie may cover, and it is held from below by two #6-32 screws the deck has no holes for and the register does
not list. After this task the valve has something to hold it, the screws are in the one order, and guide step 4.2 no longer ends in an `OPEN` for it. This need not wait for B-002: the sizes are published.

## Context

- `lanes/mech/findings/T-0534.md`, "Evidence" (the valve's drawing: 22.2 mm across, 39.6 mm tall, two #6-32 holes 7/32 in deep underneath) and Impacts (`cad`)
- `STRAPS`, `PUMP_FEET` in `cad/parts/bin_shell.py`; `valve` and `pump` in `lanes/mech/base_layout.py`: the valve has 0.4 mm to spare under the bins, so nothing may raise it
- `release/guide/ASSEMBLY.md` steps 4.2 and 4.5; the next free register ids are in `lanes/bom/RECORD.md`, decision 2
- T-0413 keeps what only the measured pump can settle (its underside, its ports). B-006's prints: a change to a base makes an earlier print stale, so say which pieces change

## Acceptance criteria

- [ ] `bin_deck_board` has the two holes at the spacing of the maker's drawing `[verified: <url>, <date>]`; the screw's length through the deck and its washer stays under 7/32 in into the valve; a test holds both.
- [ ] A driver reaches the two heads in the guide's order of steps, or the step's order changes. The tee keeps its tie.
- [ ] The pump's collars suit a 27 × 61 mm body with a round motor as far as the published sizes go, or stay, with the reason; what is guessed is `[assumed]` and named for T-0413.
- [ ] The screws (and washers, if any) are rows in the register with a read price and stock note; the order page and `lanes/bom/RECORD.md` follow (`build_bom.py --check`).
- [ ] The finding compares the valve's published flow, or the bore of its seat, with the pump's 1.1 L/min and says what it does to the time to grip and to let go (TH-P7): T-0534's 0.15 s leaves the valve and the fittings out.
- [ ] Guide step 4.2 and the blueprint show the screws. `cad`, `demo`, `bom`, `guide pages`, `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Recognisable models of the pump and the valve (T-0536). The tubes (T-0414).

Created by R-20261229-1941-reviewer (2026-12-29) from review of T-0534 (#754).
