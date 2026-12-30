---
id: T-0513
title: Narrow ICD-02 section 7's assumed "no other piece is in the way" to what the drawing now shows, and keep it true by a check
lane: elec
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, lanes/elec/findings/T-0513.md]
claimed_by: R-20261230-0359-worker-T-0513
---

## Goal

ICD-02 section 7 says of reaching the control board that "no other piece is in the way `[assumed]`". T-0462 swept the CAD and found the way out of the two bins clear with rail, posts and cap left standing,
so for drawn pieces the statement need no longer be assumed. The sweep was a one-off that CI does not run. ICD-02 is Frozen: a sentence and a value's evidence may change with one change-log line; no name, shape or pin.

## Context

- `lanes/docs/findings/T-0462.md`: Impacts (`elec`, `sim`) and Evidence for the sweep; `release/guide/USER_MANUAL.md` chapters 19 to 21
- ICD-02 section 7 and its change log (find the file with `ls docs/interfaces/`; read by section); `lanes/elec/scripts/base_access.py` (it already holds section 7's verdicts to cad's seats, in `elec cables`)
- `docs/interfaces/README.md`, the freeze rule

## Acceptance criteria

- [ ] `base_access.py` (or a script beside it, in the same workflow) repeats the sweep: with column 2 opened as chapter 19 does, the two bins leave past every drawn piece left standing. It fails by name when a bin, a strut or the rail closes the way. A test plants an obstacle.
- [ ] ICD-02 section 7's sentence says what is shown by the drawing and what stays `[assumed]` (undrawn pieces: wires, ties, tubes), with one change-log line and no new name.
- [ ] `elec cables`, `board` and `release checks` pass.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself). If the sweep belongs better in `join_check.py` beside `FIRST_BUILD`, say so as a proposed sim task; do not edit sim's files.

## Out of scope

- The magnets' grade (T-0505, T-0514). How column 1 is opened.

Created by R-20261229-0122-synthesizer (2026-12-29) from the review of T-0462 (#706).
