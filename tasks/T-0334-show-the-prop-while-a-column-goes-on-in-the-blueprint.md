---
id: T-0334
title: Show the printed prop in the blueprint while a column's two bins go in
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0332]
needs: none
outputs: [demo/, simulation/blueprint/join_check.py, lanes/demo/findings/T-0334.md]
claimed_by: R-20261226-2131-worker-T-0334
---

## Goal

ADR-0027 Amendment 3 settles that the prop is used when a column is added; the page only says so in words ("not drawn here").
The replay shows it going in and coming out at the back.

## Context

- `lanes/cad/findings/T-0310.md` (Impacts: demo; Proposed next tasks); `demo/grow.json` step `bins_on`; `demo/template.html`
- `cad/parts/bin_shell.py` `build_prop()`; the poses checked in `cad/tests/test_units.py`
  (`test_the_prop_holds_the_new_upper_bin_and_comes_out_at_the_back`)

## Acceptance criteria

- [ ] The prop is drawn from cad's solid, appears only in that step, and is in no manifest count, parts list or finished wall.
- [ ] `join_check.py` moves it along the poses the page plays, and a planted pose that hits a bin fails.
- [ ] The step's words no longer say "not drawn here"; the `demo` / `build` and `collide` checks pass.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

Created by R-20261222-2311-reviewer (2026-12-22) from T-0310's review.
