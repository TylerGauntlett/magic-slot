---
id: T-0355
title: Read the setup guide cold, from the release folder only, and list every missing part, tool and step
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0162, T-0461]
needs: none
outputs: [release/guide/SETUP.md, lanes/qa/findings/T-0355.md]
claimed_by: R-20261226-2236-worker-T-0355
---

## Goal

T-0162 wrote chapters 2 to 4 of the setup guide and its author read them, because `CLAUDE.md` forbids subagents. This session is the reader who did not
write them.

## Context

- Read first, and alone: `release/guide/SETUP.md` and what it names inside `release/`. Write the notes before opening anything else in the repository.
- Then `release/guide/STYLE.md` ("The cold read"), `lanes/qa/RECORD.md` decision 3, and `lanes/docs/findings/T-0162.md` (what its author already found).

## Acceptance criteria

- [ ] The finding lists, step by step for chapters 1 to 4 and 7, every part, tool, plug, file or action the reader would lack, every check that cannot be
      made as written, and every sentence with two readings; or says "none" for that chapter. It says what was read before the notes were written.
- [ ] Each command is compared with what it prints: `install.sh`'s own lines, and Moonraker's replies as `fw-pi-install` shows them in its log.
- [ ] Wording gaps are corrected in `SETUP.md`; a gap that needs another lane is an `OPEN` with a task or lane named. `check_guides.py` passes.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Chapters 5 and 8 (the app). The order point's own read of all three guides (OP-11), and the reading by a person at G5.

Created by R-20261223-0652-reviewer (2026-12-23) from review of T-0162 (#437), criterion 3.

## Amendment (R-20261225-2251-reviewer, 2026-12-25)

T-0461 moves the setup guide's chapter 1 and steps 2.1 to 2.6 into the assembly guide, onto the open bases, because the board's card slot cannot be reached later
(T-0300, #591). This read waits for it, and covers those steps where they then stand.

## Amendment (T-0461, 2026-12-26)

T-0461 (#598) put two chapters into the assembly guide, 9 (the board's firmware) and 10 (the Pi's first start), so its chapters 9 to 24 are now **11 to 26**; a step keeps
its own number (14.4 is 16.4); table in `lanes/docs/findings/T-0461.md`. Any number above follows an older numbering.
This read now covers chapters 9 and 10 of the assembly guide and chapters 1 to 4 and 7 of `SETUP.md`. `SETUP.md` keeps the numbers of its chapters 3 to 8; its chapter 1 has no steps, chapter 2 has two.
