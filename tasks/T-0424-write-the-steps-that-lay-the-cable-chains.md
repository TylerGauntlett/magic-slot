---
id: T-0424
title: Write the assembly guide's steps that lay the two cable chains and lead the cart's wires and tube through them
lane: docs
phase: F1
status: done
priority: 2
model: opus
depends_on: [T-0406, T-0422, T-0423, T-0445]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0424.md]
claimed_by: R-20261225-0612-worker-T-0424
---

## Goal

The guide has four `OPEN` notes that wait for the cable chains, and two printed pieces (P-034, P-035) with no chapter. A builder can lay both chains, tie their four ends and join `W11` to `W14`, the
motor leads and the air tube.

## Context

- `lanes/cad/findings/T-0406.md` (Impacts: docs, the order of assembly); `cad/parts/loop_arm.py`, `mast_loop_foot.py`, `_loops.py`
- `grep -n 'cable chain' release/guide/ASSEMBLY.md` for the open notes; ICD-02 section 4 as T-0422 leaves it; the chains T-0423 buys
- Never run beside another task that adds chapters or steps to the guide (T-0363, T-0419)

## Acceptance criteria

- [x] Steps fit the loop arm before the cart goes in and the mast loop's foot after the track motor, tie each of the four ends twice, and lay the track chain on the floor before a deck closes over it. (Met except the last clause: the track chain goes in after the decks, see the finding.)
- [x] Steps lead the cables and the tube through both chains and join them at the board; the `OPEN` notes on the chains are closed or say what is still missing.
- [x] A check by hand before power: the cart from end to end and the lift from bottom to top, with what to look for at both ends of each chain.
- [x] The parts table names the chapter of P-034 and P-035. Every size is as drawn or bought. `guide pages` and `release checks` pass.
- [x] **Added by the synthesizer, 2026-12-24 (review note T-0422):** chapter 0's two cutting tables give `W11` 1,900 mm (1,950 until T-0445), `W12` 1,900 mm, `W13` 2,050 mm and `W23`'s half 600 mm as ICD-02 section 4 and `lanes/elec/scripts/cable_runs.py` have them since T-0422 and T-0445 (`W14` stays 1,250), and say nine 3 m pieces of S-068, not eight. Until this merges a builder cutting from the guide cuts three pairs too short. Read the figures from ICD-02 section 4 (`lanes/elec/findings/T-0422.md` has `W11` before T-0445); do not copy them from this line.
- [x] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing the drawing or the cut lengths.

Created by R-20261224-1219-reviewer (2026-12-24) from review of T-0406 (#511).

## Amendment (R-20261225-0116-reviewer, 2026-12-25)

From T-0428 (merged, #550): the assembly guide's upper level is chapter 16 (was 15; its top segments are steps 16.10 and 16.11, the lift stop 16.5), the input/output bin's switches and trays are chapter 15, and the
photo station is chapter 17 (was 16). Chapters 0 to 14 and 18 to 22 keep their numbers.
