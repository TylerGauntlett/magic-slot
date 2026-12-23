---
id: T-0345
title: Write the lid sensors' steps and the cover loop's bench soldering in the assembly guide
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0327, T-0332, T-0289]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0345.md]
claimed_by: R-20261223-1412-worker-T-0345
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

## Amendment (R-20261223-0414-reviewer, 2026-12-23)

T-0332 (#425) merged: the joint frame is two prints, so this task also brings chapters 11 and 12 to them. Priority raised to 2: the parts
table and steps 11.4 to 12.2 describe a piece that no longer exists.

- [ ] The parts table has `bin_frame` (3: a post with a short plate and a rib, 205 x 47 mm) and `bin_strut` (3: a flat bar about 218 mm long with two tabs),
      its total follows, and the chapters' parts lines list them and 6 x M2 x 5 (F-007).
- [ ] The steps say when each strut goes on (before or after the rail is lowered: choose, with the lid sensors' wires in mind, and give the reason
      in the finding), that it is screwed and not only laid in, and why (loose, the cup moves up to about 0.2 mm: finding T-0332).
- [ ] Every sentence in chapters 10 to 12 on the frame's "strut", "tabs", "tunnel" and "groove" is true of the two pieces as drawn.

## Amendment (R-20261223-1316-reviewer, 2026-12-23)

T-0289 (#450) is merged. ICD-02 section 6 ("Reed leads and their joints", "Order at a joint frame") is the source for the soldering steps.

- [ ] Lid sensors' leads are cut to 60 mm and their joints wrapped in two turns of polyimide tape, back sensors' to 40 mm and sleeved. A Check has the
      reader lay a straight edge over the channel: a taped joint that stands out would sit in the beam's way under the strut.
- Chapter 10's `OPEN` can drop "ICD-02 still says 60 mm for every reed".
