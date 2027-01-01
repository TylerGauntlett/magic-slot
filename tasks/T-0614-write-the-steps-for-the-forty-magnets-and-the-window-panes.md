---
id: T-0614
title: Write the assembly steps that glue in the forty cover magnets and the five window panes
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0612, T-0613]
needs: none
outputs: [release/guide/ASSEMBLY.md, release/guide/USER_MANUAL.md, lanes/docs/findings/T-0614.md]
claimed_by: R-20270101-2330-worker-T-0614
---

## Goal

Forty of the machine's 46 magnets and its five window panes have no step. After this task each has one, and the two `OPEN`s in chapter 23 are gone.

## Context

- `lanes/qa/cold-read/OP-11-bb13b776991a.md`, gaps 2 and 3
- The user manual's steps 18.3, 18.4 and 18.12 do the magnets for one added column. Lids, covers, keepers and top segments: ADR-0018 and `lanes/cad/findings/T-0188.md`; the eight sensing magnets: ADR-0005 Amendment 2
- The magnets go in before the piece they sit in is closed or glued in: the top segments go on in chapter 21, the keepers in steps 23.1 and 23.2
- T-0612 settles the pane and its glue; T-0613 edits the same guide first

## Acceptance criteria

- [ ] Every one of the 40 magnets is glued in by a step that says which way round, by a test a builder can do with a magnet already in place. The counts of the steps add up to 40 and the finding shows the sum.
- [ ] The pane's step stands in chapter 23 or earlier, and the user manual's chapter on a new column has the same one. Both `OPEN`s on the pane and the one on the magnets are gone.
- [ ] Each changed chapter's parts list equals the sum of its steps.
- [ ] `guide pages`, `release checks`, `bom` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The screen (T-0613). A change to any magnet seat: a seat that cannot be built is a proposed cad task.

Created by R-20270101-1704-reviewer (2027-01-01) from the review of T-0570 (#878), the cold read for OP-11. It holds the order point.

**Note (T-0613, 2027-01-01): the assembly guide was numbered anew.** Chapter 18 is the home switch, the screen and the lift tower's first segment. Old 18.1 to 18.8 are 19.1 to 19.8, old 18.9 and
18.10 are 18.1 and 18.2, old 18.11 is 18.8, old 18.12 is 19.9; old chapters 19 to 26 are 20 to 27, step for step. This comes on top of every assembly number written above; the user manual's numbers stand.
