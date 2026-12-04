---
id: T-0106
title: Draft the assembly guide's printed-shell chapters
lane: docs
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0106.md]
claimed_by: R-20261204-1903-worker
---

## Goal

Write the first real chapters of the assembly guide in the format T-0021 set: the ones that depend only on the drawn shell (chapters 1, 6, 7, 8 and 12). This is the first test of whether the format survives real content.

## Context

- `release/guide/STYLE.md`, `lanes/docs/check_guides.py`
- `lanes/docs/findings/T-0021.md`
- `cad/parts/bin_shell.py`, `lanes/cad/findings/T-0067.md` (15 pieces, keys, clips, shelf)
- Part IDs: printed pieces have no `P-` IDs yet; use the CAD part names and say so, and propose the IDs to cad
- `lanes/docs/LANE.md`, `lanes/docs/INBOX.md`

## Acceptance criteria

- [ ] Each of the five chapters has steps in the STYLE.md form, at most 12 per chapter, one action each
- [ ] `python3 lanes/docs/check_guides.py` passes; nothing is described that the CAD does not draw
- [ ] Every place the format had to bend is listed in the finding as a proposed change to STYLE.md
- [ ] Steps that need a picture name it (`img/A-<step>.png`) so lane `demo` can render it later
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1828-synth from the findings merged on 2026-12-04.
