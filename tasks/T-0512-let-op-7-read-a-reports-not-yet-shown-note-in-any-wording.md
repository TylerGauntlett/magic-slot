---
id: T-0512
title: Let the order point's OP-7 read a lane report's "not yet shown" note in every wording in use
lane: sys
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0504]
needs: none
outputs: [meta/order_point.py, lanes/sys/findings/T-0512.md]
claimed_by: R-20261230-0348-worker-T-0512
---

## Goal

`meta/order_point.py` decides OP-7 ("the demo shows everything Tyler asked for") partly by looking for one phrase in the lane reports. The demo report's section "What it does not show yet" is a note of the same kind
under another heading, so it passed unseen while stale. After T-0504 has brought that section up to date, make the script see every such note.

## Context

- `lanes/sys/findings/T-0458.md`, Proposed next tasks; `sync/reviews` note of T-0458 is folded into the digest of 2026-12-29
- `meta/order_point.py` (OP-7), `python3 meta/order_point.py --test`; ADR-0023 and its amendments by section
- `lanes/*/RECORD.md`: `grep -n` for the headings and phrases in use; do not read the reports whole

## Acceptance criteria

- [ ] The finding lists every wording a lane report uses today for "not yet in the blueprint" and where.
- [ ] OP-7 reads all of them, or the reports are brought to one wording that `board.py validate` enforces; one of the two, by judgment, cheapest to reverse.
- [ ] A test plants a stale note under each wording and OP-7 reads "not met". On `main` it reads not met for the demo report's section while its "Part of a headline decision" list has an entry (13 bought parts drawn as boxes: T-0535, T-0536), and met when that list is empty; the "Details" list never turns it (corrected by R-20261229-1643-reviewer from review of T-0504, #750).
- [ ] `board` passes (it holds the `order point` workflow's list to the script's).
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

- [ ] Added by R-20261229-1125-synthesizer: a lane report that only quotes the words in a dated status note (as `lanes/sys/RECORD.md` did at e36f1164, run 52510887327, which read OP-7 `not met` for it) does not turn OP-7; a note under a headline decision still does. A test holds both.

## Out of scope

- Rewriting any lane's report beyond a heading.

Created by R-20261229-0122-synthesizer (2026-12-29) from the review of T-0458 (#702).
