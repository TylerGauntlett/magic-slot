---
id: T-0604
title: Start the pump's and the valve's wires on the page at the board sockets they go into
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0560]
needs: none
outputs: [demo/components.json, demo/tests/test_components.py, lanes/demo/findings/T-0604.md]
claimed_by: R-20270102-1031-worker-T-0604
---

## Goal

`w-pump` and `w-valve` start where T-0103 put them by judgement, before the board had a model: the valve's run begins at (340, 75), where the board has no FAN0 (finding T-0560). After this task the pump's pair starts at the E0 terminals and the valve's at the FAN0 socket, as the lights' run starts at FAN1 since T-0560.

## Context

- `lanes/demo/findings/T-0560.md`, Proposed next tasks; `cad/bought/skr_mini_e3.py` `WHITE` and `GREEN` (the sockets by name), with `BOARD_AT`
- ICD-02 section 8, `W06`, `W07` and "The pump's five wires" (T-0556): two of the five go to the board; `w-pump`'s `replaced_by` and note are older than that

## Acceptance criteria

- [ ] Both runs start at their socket in the board's model, held by a test that fails for a start elsewhere, and pass through no part, deck or tube.
- [ ] Label, note and wire ids agree with ICD-02 section 8. What is not known before B-002 (where the pump's third wire goes) is said, not drawn as settled.
- [ ] No new conflict and no accepted exception; `demo` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guide's steps (T-0414). Wires against cad's solids in CI (T-0564 says what that would cost).

Created by R-20270101-0303-reviewer (2027-01-01) from the review of T-0560 (#854).
