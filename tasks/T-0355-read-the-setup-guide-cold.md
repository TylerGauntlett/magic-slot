---
id: T-0355
title: Read the setup guide cold, from the release folder only, and list every missing part, tool and step
lane: qa
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0162]
needs: none
outputs: [release/guide/SETUP.md, lanes/qa/findings/T-0355.md]
claimed_by:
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
