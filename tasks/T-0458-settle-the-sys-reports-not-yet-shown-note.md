---
id: T-0458
title: Settle the sys report's "not yet shown in the blueprint" note against the panel that was built
lane: sys
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/sys/RECORD.md, lanes/sys/findings/T-0458.md]
claimed_by: R-20261228-1354-worker-T-0458
---

## Goal

`python3 meta/order_point.py` holds OP-7 "not met" for one reason it can read: `lanes/sys/RECORD.md` (decision 1) still carries a "Not yet shown in the blueprint" note that names T-0084, the blueprint panel. T-0084 is done. Find out whether the published demo now shows what the note asks for, and make the report say what is true.

## Context

- `lanes/sys/RECORD.md`, the note under decision 1 (`grep -n 'Not yet shown'`); `meta/order_point.py`, the OP-7 check; ADR-0023, OP-7's words
- `demo/README.md`, the lines on the lanes panel, the Fidelity button and "Shared numbers, with tags"; `demo/build.py` for what fails the build when a shared number has no single owner
- `human/REVIEW.md` section 0, items 7 to 9: OP-7 also reads the task IDs in Tyler's override tables
- Do not rebuild the demo: read the build's sources and the `demo` workflow's newest green run on `main`

## Acceptance criteria

- [ ] The finding says, with the file and line that shows it, whether the demo shows which lane owns each part and each shared number, and whether the build fails on a shared number with no single owner.
- [ ] If it does, the note is removed or reworded so the report states what is shown; if it does not, the note names the open task that will show it, or a new task is proposed.
- [ ] The finding gives what `order_point.py` prints for OP-7 before and after, and lists anything else OP-7 still lacks (every other lane report read for the same kind of note, Tyler's override tables).
- [ ] No headline decision of the report changes; `board` passes.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing `order_point.py`'s reading of OP-7. New demo features.

Created by R-20261225-1850-synthesizer (2026-12-25): the order point's script names this note as the one thing it can read against OP-7 (C-2061).
