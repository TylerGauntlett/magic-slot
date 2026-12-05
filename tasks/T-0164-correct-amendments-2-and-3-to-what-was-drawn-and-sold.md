---
id: T-0164
title: Correct ADR-0016 Amendments 2 and 3 to what was drawn and what is sold: the 202.6 mm lever and the reach rail
lane: mech
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/section_check.py, lanes/mech/RECORD.md, lanes/mech/findings/T-0164.md]
claimed_by: R-20261205-2308-worker
---

## Goal

Two merged pieces of work left ADR-0016 saying things its own checks and its seller's pages do not support. (a) T-0147 drew the mast with a 202.6 mm lever, not 240, and loosened two limits in `section_check.py` from half of TH-H2 to all of it; Amendment 2 still quotes the old figures. (b) T-0055 chose a reach rail it describes as an MGN7-class ball rail with HIWIN sizes and no play; the part it priced, PBC Linear MR07, is an aluminium rail with a shorter carriage and reads as a plain-bearing slide. After this task the ADR, the script and the mech report agree with the drawn parts and the sellers' pages, and the rail choice is either confirmed or changed.

## Context

- Review notes at the top of Amendment 3 in ADR-0016 and in `lanes/mech/findings/T-0055.md`; `sync/runs/R-20261205-2131-synth.md` (reviews of #149 and #152)
- Amendment 2 lines to restate: "The check now says a half", 0.012 mm, 1.7 to 2.65 N, 67 N, 236 MPa; the reviewer's figures on the drawn lever are 0.016 mm, 1.98 to 3.14 N, 80 N at a lift stall (against a 50 N bearing rating, 60 N on the VXB page) and 257 MPa: recompute, do not copy
- `section_check.py` lines near 276 and 395 (`< TOUCH_SD`), the `RG_*` constants, `RAIL_DRAG_N`, the two `<= band + 0.1` checks; pages: https://pbclinear.com/products/mr07-0150-1 , https://pbclinear.com/products/mr07c , https://www.zoro.com/pbc-linear-profile-guide-500mm-l-7-mm-w-61-mm-h-mr07r-0500/i/G2598714/
- `lanes/qa/thresholds.md` TH-H2; the fallback in Amendment 3 (two 6 mm rods with LM6UU)

## Acceptance criteria

- [ ] Rule on the top-rail give limit: half of TH-H2 or all of it, with the reason; ADR text and both checks say the same thing; every Amendment 2 figure that changed with the 202.6 mm lever restated from the script's output
- [ ] The reach rail's constants carry the seller's figures with page and date (carriage length, rail height, mass per length, material); droop and the root check re-run; "no play" removed or supported by a page
- [ ] The band check no longer passes through rounding: state the stack for an assembled height of 7.87 to 8.0 mm and decide (a 15.2 mm band, a thinner flat, or another rail), as a judgment call with the cost to switch
- [ ] Decide whether a plain-bearing carriage hung upside down is acceptable for a 1.5 N touch against a 1.47 N head, or change the rail (re-read price and stock by lookup); propose the B-002 line that measures carriage lift at a touch
- [ ] The L-loop idlers of Amendment 3 C3 get a check that can fail (tip idler against the carriage, corner idler against the root column, idler height under the flat)
- [ ] `python3 lanes/mech/section_check.py` and `cover_check.py` pass; `lanes/mech/RECORD.md` says what changed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Drawing any of it (cad, T-0168)
- The seated switch and tray magnets (T-0165); the growing wall (T-0166)
