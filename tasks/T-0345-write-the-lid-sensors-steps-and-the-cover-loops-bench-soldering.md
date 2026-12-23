---
id: T-0345
title: Write the lid sensors' steps and the cover loop's bench soldering in the assembly guide
lane: docs
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0327, T-0332, T-0289]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0345.md]
claimed_by:
---

## Goal

A reader can put in all the cover sensors. Today `release/guide/ASSEMBLY.md` has steps for the three back sensors only: two `OPEN`s say
that no step seats the three lid sensors, and that the sensors' soldering in chapter 10 is not written.

## Context

- `lanes/docs/findings/T-0327.md`; `release/guide/ASSEMBLY.md` chapters 10 (the `OPEN` on S-042), 11 and 12
- ICD-02 section 6 as T-0289 leaves it (lead lengths, the order at the tunnel); `cad/parts/bin_shell.py` `frame_channels()`, `LID_REED_Y`

## Acceptance criteria

- [ ] A step seats each lid sensor in its pocket, with its Check and If not, before the lids go on; its `OPEN` goes.
- [ ] Chapter 10 has the back and lid sensors' soldering as steps (lengths, which end is soldered after the wire is through the tunnel); its `OPEN` goes.
- [ ] Where the wires leave the post's foot stays an `OPEN` until T-0309 has drawn the bases' channel; the guide invents none.
- [ ] Each chapter stays within STYLE.md's step limit; `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The switches' and power wiring in chapter 10; the bases' channels (T-0309)

Created by R-20261223-0414-reviewer (2026-12-23) from T-0327's review.
