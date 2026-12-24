---
id: T-0427
title: Write the board tray's two screws, the straps' grooves and the Pi cord's way in into the guide
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0412, T-0416]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0427.md]
claimed_by: R-20261224-2343-worker-T-0427
---

## Goal

The guide builds the bases as T-0412 drew them. Until then step 4.4 warns the builder off the two screws that now hold the board tray, and no step brings the Pi's power cord in.

## Context

- `lanes/cad/findings/T-0412.md`, Impacts (docs): the text for steps 4.2, 4.4 and 4.6 and for the cord
- `release/guide/ASSEMBLY.md` chapter 4 (steps 4.2, 4.4, 4.6 and the `OPEN` on the Pi's cord at its end), chapter 5 (the bases are joined there); `release/guide/STYLE.md`
- `cad/parts/bin_shell.py`: `TRAY_SCREWS`, `TRAY_BOSS`, `STRAP_GROOVE`, `GROMMET`, `PLUG_NOTCH`, `build_cord_bung()`; ICD-02 section 7, row "Pi's USB-C cord"
- T-0413 and T-0414 also touch chapter 4: if either is in an open pull request, keep to the steps named here

## Acceptance criteria

- [ ] Step 4.4 drives two M3 × 8 (F-006) from above through the tray's two raised rings; its warning and its `OPEN` are gone; the chapter's parts, tools and screw total follow.
- [ ] Step 4.2 lays the ties in the two grooves under the deck, and its check says that nothing stands out below. Step 4.6 no longer says that the screw tips come out underneath.
- [ ] A step after the bases are joined brings the Pi's cord in: plug first through the slot from outside, through the notch, to the Pi, then the bung `bin_cord_bung` over the cord. It says whether the cord may be plugged in yet: chapter 8's first power comes with the Pi still off, or the finding says why the order may change.
- [ ] No chapter passes STYLE.md's 12 steps; `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The pump's seat (T-0413); the tubes and `W06` to `W08` (T-0414); the cable chains (T-0424); changing a part.

Created by R-20261224-1615-reviewer (2026-12-24) from review of T-0412 (#523).
