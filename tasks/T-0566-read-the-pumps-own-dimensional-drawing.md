---
id: T-0566
title: Read the pump's own dimensional drawing in the maker's catalogue, and correct the ports drawn from its sister pump
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0536, T-0556]
needs: none
outputs: [cad/bought/, lanes/cad/findings/T-0566.md]
claimed_by: R-20270101-0445-worker-T-0566
---

## Goal

T-0536 drew the pump's (S-007) ports from its sister HDVP1, because no drawing of ours had been found. T-0556 found one: the maker's older catalogue, printed page 48. After this task the drawn pump follows it, or the finding says why it cannot.

## Context

- `lanes/elec/findings/T-0556.md`, Impacts (`cad`): the catalogue's URL; "9" and "φ27" are in the page's text, the rest is a picture that nobody has looked at
- `.github/workflows/elec-pages.yml`, job `pump`: it fetches the same file in CI. `.github/workflows/cad-camera-drawing.yml` is a workflow that hands a rendered page back to a session
- `lanes/demo/findings/T-0536.md` (what was borrowed); `cad/parts/bin_shell.py` `PUMP_FEET`; T-0413 (the seat for the measured pump, after B-002) keeps its work

## Acceptance criteria

- [ ] The page is rendered in CI and looked at; every size read off it is listed with `[verified: <url>, <date>]`, printed page 48; a size that cannot be read is named.
- [ ] The pump's model uses them in place of the borrowed ones. If the underside or the ports move the seat or a tube, the change is made or proposed as a task, and T-0413 gets a note.
- [ ] `cad`, `demo`, `release checks`, `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The seat for the measured pump (T-0413). The tubes' check (T-0564).

Created by R-20261230-1158-reviewer (2026-12-30) from the review of T-0556 (#785).
