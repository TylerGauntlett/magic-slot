---
id: T-0152
title: Show the magnetic covers coming off in the blueprint
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0151]
needs: none
outputs: [demo/, lanes/demo/findings/T-0152.md, cad/assembly.py, cad/parts/bin_shell.py, lanes/cad/magnet_pull.py]
claimed_by: R-20261211-0017-worker-T-0152
---

## Goal

Tyler asked (O-1) for outside walls that come off quickly. They are drawn (T-0124) and stand in the blueprint, but nothing shows them coming off. Add a step or control to the walk-through that lifts the lids and tilts the back covers away, by the motion cad's `bin_shell.py` verify() proves (each cover comes off alone).

## Context

- `lanes/cad/findings/T-0124.md`, `docs/decisions/ADR-0018*`, `human/REVIEW.md` section 0 (Tyler's words)

## Acceptance criteria

- [ ] The page shows each of the eight covers coming off and going back, on a path taken from cad (no path stated twice)
- [ ] The page's text says what holds them (32 magnets, 6 × 3 mm) and the lift force, tagged
- [ ] Browser test for the control; `demo` check passes; no pictures committed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The cover sensors (after T-0071)
