---
id: T-0428
title: Write the guide's chapter 17: fit the three tray switches into the input/output bin, and the trays
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0415, T-0416]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0428.md]
claimed_by: R-20261224-2350-worker-T-0428
---

## Goal

A builder can fit the three tray switches made in chapter 0 into the input/output bin, lead their wires out to the lift tower, and put the trays in. Steps 15.6 to 15.8 join wires that no step brings there yet.

## Context

- `release/guide/ASSEMBLY.md` steps 0.5 to 0.7 and 15.1 to 15.8, the `OPEN` before step 15.1 and chapter 17's; `release/guide/STYLE.md`; `lanes/docs/findings/T-0416.md`
- The seat: `lanes/cad/findings/T-0182.md`; the setting of the tray lip's grub screws (the "nose"): `lanes/mech/findings/T-0228.md`; the wires' way out: T-0415's finding
- ICD-02 section 7, row "Tray switch wires", and section 8 (`W21` to `W23`: A is the feed tray, B retrieved, C reject)

## Acceptance criteria

- [ ] At the bench, before step 15.2: each switch goes into its seat with the right pair (`W21`, `W22`, `W23`), and the wires are threaded out at the bin's left end as T-0415's finding describes.
- [ ] The nose's screws are set, and each switch is tried with the meter through its own pair: tray home and tray out.
- [ ] The trays go in, with a check that each slides, stops and presses its switch. Chapter 17's `OPEN` and the one before step 15.1 are gone, or name only what is still missing.
- [ ] No chapter passes STYLE.md's 12 steps; tools and parts lists follow; `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing the bin, the trays or a wire; the photo station (chapter 16).

Created by R-20261224-1615-reviewer (2026-12-24) from review of T-0416 (#525).
