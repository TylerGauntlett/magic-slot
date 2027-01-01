---
id: T-0570
title: Read the three guides cold, as the order point's OP-11 asks, and write down what a first builder would miss
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0309, T-0523, T-0549, T-0550, T-0551, T-0565, T-0573, T-0581, T-0585, T-0588, T-0591, T-0600, T-0605]
needs: none
outputs: [lanes/qa/findings/T-0570.md]
claimed_by: R-20270101-1520-worker-T-0570
---

## Goal

OP-11 of the order point is read by hand: the three guides cover every part, and a cold read finds no missing part or tool. Nobody has done that read. After this task it is done once, by the procedure qa wrote for it, and every fault it finds is either corrected or a task.

## Context

- `lanes/qa/RECORD.md`, "The narrower cold read for OP-11, as a procedure (T-0138)": follow it exactly. You must not have written or reviewed a guide in this session; you are given `release/` at one commit of `main` and nothing else (`git archive <sha> release | tar -x -C <scratch>`).
- `docs/decisions/ADR-0023-*.md`, the row OP-11 and decision 5. `OPEN` marks that stay by decision are not faults: the pump's seat (T-0413) and the tubes and `W06` to `W08` (T-0414), both after B-002.
- This task waits for the guide edits in flight (its `depends_on`). If one of them leaves a docs task behind, the reviewer adds it here.

## Acceptance criteria

- [ ] The read is done at one named commit of `main`, by the procedure, and the finding lists every part, tool, step or reading a builder with only `release/` would miss, each with the guide and step.
- [ ] A fault that is one sentence in a guide is corrected in this pull request (`guide pages` and `release checks` pass); anything larger is a proposed task with its lane.
- [ ] The finding says in one line whether OP-11 is met at that commit, and what would unmeet it.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

Building anything; G4's audit; pinning the guide pages (T-0571).

Created by R-20261230-1704-synthesizer (2026-12-30) from the order point reading at d5792308 (run 52798461354: 11 lines met, OP-10 not met for the guide pin only, OP-11 and OP-14 by hand).

Note from R-20270101-0058-reviewer (2027-01-01): T-0600 (cad) joined `depends_on`: a barb fitting at the pick head would change the assembly guide's steps there, and the cold read should see the last text.
