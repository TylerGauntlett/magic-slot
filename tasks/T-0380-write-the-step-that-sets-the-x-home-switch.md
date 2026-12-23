---
id: T-0380
title: Write the assembly guide's step that mounts and sets the X home switch with a Magic card
lane: docs
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0345, T-0379]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0380.md]
claimed_by:
---

## Goal

A reader mounts the X home switch and sets it, so the first homing move stops where it should.

## Context

- `lanes/mech/findings/T-0373.md`, "Setting it"; the drawn seat from T-0379; the wall-end switch's steps in `release/guide/ASSEMBLY.md` as the pattern

## Acceptance criteria

- [ ] A step fixes the switch to its web (two M2 × 10 and nuts, F-008 and F-009) and one sets it: cart in the well, a card between the cart plate's
      edge and the nib, the switch slid until it clicks, each with its Check and If not. Both come while the lift tower's top is still off.
- [ ] The steps say what the reader sees if the switch is set wrong, and that the stop post is not a place to push the cart hard against.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The switch's wiring (T-0378)

Created by R-20261223-1511-reviewer (2026-12-23) from review of T-0373 (#457).
