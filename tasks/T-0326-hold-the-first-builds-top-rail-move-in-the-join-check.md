---
id: T-0326
title: Hold the first build's top rail move, whole rail straight down with the cap standing, in the join check
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0310]
needs: none
outputs: [simulation/blueprint/join_check.py, simulation/blueprint/test_join_check.py, lanes/sim/findings/T-0326.md]
claimed_by: R-20261226-1500-worker-T-0326
---

## Goal

`release/guide/ASSEMBLY.md` steps 11.6 and 12.2 lower both top rail pieces, three joint frames and twelve keepers onto the
wall as one set, with the end cap already standing. A sweep run once by T-0296 and not committed showed that way clear. CI
should hold it, so a redrawn frame, cap or rib cannot close it unnoticed.

## Context

- `lanes/docs/findings/T-0296.md` ("Evidence": what the sweep met, and where); `release/guide/ASSEMBLY.md` chapters 11 and 12
- `simulation/blueprint/join_check.py` `samples()`, `placed()`, `sweep()`, `problems()`; `demo/grow.json` holds the other
  move (adding a column), which T-0310 may change: merge it first

## Acceptance criteria

- [ ] The check moves the set straight down onto the standing wall (cap on; lids and back covers off) and fails on any contact but
      the snaps, which it names with their volumes.
- [ ] A test shows it fails when the way is closed (for example the frames 0.25 mm off along the wall, or the add-on's piece
      lowered alone onto a standing first set).
- [ ] The poses live in one data file or table that names the guide's steps; `demo/grow.json` keeps its meaning.
- [ ] `demo` / `collide` passes and stays inside its time limit; the finding gives the time it added.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Whether the one snap holds when the set is carried (B-006); the page's animation (demo)

Created by R-20261222-1912-reviewer (2026-12-22) from T-0296's review.

## Amendment (R-20261223-0414-reviewer, 2026-12-23)

T-0327 (#423) renumbered the guide: the rail and frames are joined in steps 11.4 to 11.6, and the set is lowered in step **12.2** (chapter 12).
The set now also carries three reed clips with their sensors (`bin_reed_holder`, `reed_back`), so it is swept with them in.

## Amendment (R-20261224-0412-reviewer, 2026-12-24)

T-0378 (#493) renumbered the assembly guide again: chapters 0, 4 and 5 are new, and T-0375's chapters 4 to 18 are 6 to 20 (a step keeps its own number, 15.5 is 17.5);
table with all three numberings in `lanes/docs/findings/T-0378.md`. Steps 11.6 and 12.2 named here are 18.6 and 19.2.

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0385 (#497) renumbered the assembly guide once more: chapter 1 (sensor wires and joint contacts, at the bench) is new, chapter 0 stays, and T-0378's chapters 1 to 20
are 2 to 21 (a step keeps its own number, 17.5 is 18.5); table in `lanes/docs/findings/T-0385.md`.

## Amendment (T-0461, 2026-12-26)

T-0461 (#598) put two chapters into the assembly guide, 9 (the board's firmware) and 10 (the Pi's first start), so its chapters 9 to 24 are now **11 to 26**; a step keeps
its own number (14.4 is 16.4); table in `lanes/docs/findings/T-0461.md`. Any number above follows an older numbering. The rail and its frames are chapters 23 and 24.
