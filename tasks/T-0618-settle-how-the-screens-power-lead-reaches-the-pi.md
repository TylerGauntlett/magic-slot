---
id: T-0618
title: Settle how the screen's power lead reaches the Pi
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0613]
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, release/guide/ASSEMBLY.md, release/bom/bom.csv, human/bench/B-001-recognition-bench.md, lanes/elec/findings/T-0618.md]
claimed_by: R-20270101-2330-worker-T-0618
---

## Goal

The power lead in the box of the screen (S-043) has to go the flat cable's way, about 390 mm, and nobody who was read says how long it is. After this task the
machine has power at the screen whatever its length: the length is found, or a part that closes the gap is on the parts list. It may be a part to buy, so it comes before the order point.

## Context

- `lanes/docs/findings/T-0613.md`: the four pages already read, and its Proposed next tasks
- `release/guide/ASSEMBLY.md` chapter 18: the `OPEN` before step 18.3, and steps 18.4, 18.9, 18.11 and 18.12
- ICD-02 section 3 (header pins 2, 4 and 6, and what else is on that header) and section 8, `W19 SCREEN-5V` ("as supplied", 0.28 A)
- `cable_length()` in `cad/parts/screen_frame.py`; B-001 step 18 (the screen on the long cable)

## Acceptance criteria

- [ ] The lead's length is given with its source, or the design works for a lead too short to reach: an extension with its `S-` number, a price and a stock reading `[verified: <url>, <date>]`, no soldering, and its plugs shown to fit the lead's plug and the Pi's pins. Nothing is ordered.
- [ ] ICD-02's `W19` gives the way's length and what covers it; 0.28 A over the whole length is checked for its voltage drop.
- [ ] The `OPEN` on the lead in chapter 18 is gone, and the steps and the chapter's parts list name the part if there is one.
- [ ] B-001 step 18 records, one line each: the lead's length, on which faces the long cable has its contacts, and toward which edge the screen's socket opens.
- [ ] `guide pages`, `bench pages`, `bom`, `release checks`, `demo` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The flat cable's own way, and how it is drawn at the Pi (proposed to cad).

Created by R-20270101-2134-reviewer (2027-01-01) from the review of T-0613 (#885). It edits a guide and may add a bought part, so the second cold read (T-0616) and the pin (T-0571) wait for it.
