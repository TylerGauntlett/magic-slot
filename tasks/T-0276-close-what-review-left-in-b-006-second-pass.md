---
id: T-0276
title: Close what the second review left in bench request B-006: the support settings, two wrong heights and the leaf's measurements
lane: qa
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [human/bench/B-006-base-joint.md, lanes/qa/findings/T-0276.md]
claimed_by: R-20261213-0731-worker-T-0276
---

## Goal

T-0273 (merged, #314) fixed the five defects of the first review. The second review found six smaller ones. None wastes a print as written, but the support instruction can be read two ways and Tyler may print from the page at any time, so this is first in qa's queue.

## Context

- `lanes/qa/findings/T-0273.md`, `lanes/qa/overhang_scan.py` (run it: about 25 s with build123d 0.13.0), `cad/parts/bin_shell.py`
- The six defects, with the page's lines as merged:
  1. Line 220: base B's right-face protrusions sit "between 30 and 51 mm up"; the solid has them from z 15.5 to 47.8.
  2. Lines 102 to 104: "tree, auto" supports with one blocker do not give "support nowhere else" (auto also supports the 60 mm port bridges and 4 mm ledges, and a blocker over the right-hand end can cover the right notch at x 213 to 216, which needs support). Say what to paint by hand, or which auto setting and which blockers, so the result is the one the page describes.
  3. Line 362: no method for measuring the 7.2 mm gap at the leaf's root, about 68 mm below the rim.
  4. Lines 380 to 381: the push is at 53.2 mm and the bend is read at the free end (57 mm), so k reads about 10 % low.
  5. Lines 114 and 266: the release hole is called "low"; it is at z 37 of 71.6. `release/guide/ASSEMBLY.md` says the same (propose that to docs; do not edit it).
  6. Line 82: the stop face is "beside" the leaf; it is 21 mm away in y.
- `lanes/qa/findings/T-0273.md`'s evidence row for the cap gives the end wall at "x 3.0, leaf's back at x 10.2"; the print file has 79 and 71.8 (correct the row, marked as corrected).

## Acceptance criteria

- [ ] Each of the six is corrected in `human/bench/B-006-base-joint.md` against the solid (`overhang_scan.py` or a probe of `bin_shell.py`), with the figure's source named.
- [ ] The support instruction is one a person can follow in Bambu Studio without choosing; what is still `[assumed]` (not sliced) says so.
- [ ] `Status: requested` stays; no verdict is written; Part A still needs nothing bought.
- [ ] The guide checker and `python3 lanes/qa/release_checks.py` pass.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Making the board base print without supports (cad inbox, proposed)
- B-002 (T-0277)
