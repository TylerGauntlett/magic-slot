---
id: T-0301
title: Write what four merges left for the guides: a decklist brings any printing, the stop tab's setting step, the first-power check and the 0.15 mm feeler
lane: docs
phase: F1
status: todo
priority: 3
model: opus
depends_on: []
needs: none
outputs: [release/guide/USER_MANUAL.md, release/guide/ASSEMBLY.md, lanes/docs/findings/T-0301.md]
claimed_by:
---

## Goal

Four merged tasks left one line each for the guides. The Retrieve page must say a pasted decklist brings any printing
of a named card (ICD-04 2e, T-0261). The assembly guide carries the stop tab's setting as an `OPEN`; the part is drawn
now: `bin_tower_stop`, two M3 × 8, loosen, lower onto the 1.0 mm feeler until the switch trips, tighten (T-0253). The
assembly guide has no first-power check (T-0267). The 0.15 mm feeler is on the order page's bench list only; the
guide's tool table should carry it where a step uses it (T-0266).

## Context

- `lanes/docs/INBOX.md`, the lines from T-0261, T-0253, T-0266 and T-0267; the findings they name, "Impacts" only.
- "Add a column" can say the count takes about a minute and a half at four columns and that the check is tried twice
  (inbox, from T-0229 and T-0265) if T-0162 has not written it.
- T-0296 and T-0292 also edit `ASSEMBLY.md`; merge `main` first and do not rewrite their steps.

## Acceptance criteria

- [ ] `USER_MANUAL.md`'s Retrieve page says what a pasted decklist brings, in ICD-04 2e's terms, with one example.
- [ ] `ASSEMBLY.md` has the stop tab's step with its Check and If not, naming `bin_tower_stop` and its screws; the `OPEN` goes.
- [ ] `ASSEMBLY.md` has a first-power check before the covers go on (what lights, what to measure with the multimeter,
      what to do if not), each figure tagged from ICD-02.
- [ ] The tool table lists the 0.15 mm feeler against the step that uses it, or the finding says no assembly step does.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The top rail steps (T-0296); the bridge, mast and mount steps (T-0292); the setup guide's chapters 2 to 4 (T-0162).

Created by R-20261214-1504-synth (2026-12-14).

## Amendment (R-20261222-0802-reviewer, 2026-12-22)

- [ ] **From T-0278 (#374):** `ASSEMBLY.md` gives the print settings beside the parts table and links `lanes/qa/supports.md` for the
      pieces that need supports; its `OPEN` on supports goes. Text to start from: finding T-0278, "Proposed next tasks", [docs].
      Material per piece belongs to the OP-9 print plan; do not invent it.
