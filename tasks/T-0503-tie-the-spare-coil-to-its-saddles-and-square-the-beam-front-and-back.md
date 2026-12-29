---
id: T-0503
title: Tell the builder to tie the spare motor cable to its three saddles, and to square the beam in front as well as behind
lane: docs
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0456]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0503.md]
claimed_by: R-20261229-1344-worker-T-0503
---

## Goal

Two steps of the assembly guide do not match the parts as drawn. Step 17.10 lays the motor cables' spare coil loose on the board deck's right end; since T-0456 the deck has three saddles for it, behind the control board.
Step 14.7 wants the beam's edge to touch the ruler "along the whole column", but the switch's cradle leaves the ruler only the rear 20 mm, too short to set the beam square.

## Context

- `lanes/cad/findings/T-0456.md`: Impacts (`docs`, both bullets: the text to use), and Evidence for the coil, the ties and the 0.4 mm strip
- `release/guide/ASSEMBLY.md` steps 4.2, 14.7 and 17.10, chapter 17's Parts line, and the tie count wherever S-076 is summed (`lanes/bom/test_build_bom.py` reads the Parts lines)
- If this task edits a step that puts connectors into the deck comb of the Board base: their wires turn over to the front, because the cart's trough begins 9.8 mm behind that comb (`lanes/docs/INBOX.md`, "from T-0484"; added by R-20261229-1125-synthesizer). Otherwise leave it for T-0510.
- ADR-0016, the "Square" row; `cad/parts/bin_shell.py` (`COIL_SADDLES`, `COIL_TIE`, `STRAPS`); `cad/parts/beam_root.py`

## Acceptance criteria

- [ ] Step 17.10 has one flat coil of the three spare lengths, its size, its place, and two hooked ties at each of the three saddles, put in from above. Its `OPEN` is gone and the ties are counted right in the step, the chapter and the parts list.
- [ ] Step 14.7 sets the beam behind with the ruler and in front with a strip 0.4 mm thick and 2 mm wide between the beam's edge and the cradle's thin wall. It says what the strip is made of, that it is measured with the calipers, and what "right" feels like; the Tools line and the Check follow.
- [ ] Step 4.2 (words and picture note) shows the saddles in front of the valve and the tee, and that they stay empty until step 17.10.
- [ ] `check_guides.py`, `bom`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The parts themselves. The thread locker (T-0477 edits the same file: merge `main` first).

Created by R-20261228-1632-reviewer (2026-12-28) from review of T-0456 (#700).
