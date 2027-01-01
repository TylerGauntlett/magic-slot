---
id: T-0582
title: Have `lock.py capacity` say when the card data's pin is behind the newest index
lane: sys
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0538]
needs: none
outputs: [meta/lock.py, meta/test_lock.py, meta/PROTOCOL.md, lanes/sys/findings/T-0582.md]
claimed_by: R-20270101-1520-worker-T-0582
---

## Goal

A session learns that newer card data is published from the one page it always reads, `python3 meta/lock.py capacity`. Since T-0538 `board` warns of it, but on a green check that nobody opens.

## Context

- `lanes/fw/findings/T-0538.md`, Proposed next tasks; `lanes/fw/index_pin.py` (`check()` returns `newest`, `behind` or `not checked`)
- `meta/lock.py`: `red_schedules()` and where `capacity` prints it (T-0457); `meta/PROTOCOL.md`, "A red scheduled run" and the synthesizer's step 9
- The first monthly index is due 2027-01-05. T-0571 moves the pin if it runs after that

## Acceptance criteria

- [ ] `capacity` prints one line naming both tags when the pin is behind, one line when it could not be checked, and nothing when it is the newest. It uses `index_pin.py`'s own comparison, not a second one, and a failed look never stops `capacity`.
- [ ] The line names the open task that moves the pin when there is one, so that two sessions do not make two.
- [ ] `meta/PROTOCOL.md` says who acts on the line, in the paragraph on red schedules.
- [ ] A test plants each case without the network. `board` passes. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Moving the pin. A workflow that moves it by itself.

Created by R-20261231-0413-reviewer (2026-12-31) from review of T-0538 (#817).
