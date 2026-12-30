---
id: T-0556
title: Settle the pump's five wires, and say what its speed wire does when open and when grounded, before 24 V goes on it
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0536]
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, human/bench/B-002-pick-rig.md, lanes/elec/findings/T-0556.md]
claimed_by: R-20261230-0812-worker-T-0556
---

## Goal

ICD-02 and B-002 give the pump (S-007) two wires. The seller's photograph of this pump shows five, one a PWM input. Left open, the pump may run slowly or not at all; joined wrongly, it may be damaged. After this task Tyler knows what to do with each wire before he powers it.

## Context

- `lanes/demo/findings/T-0536.md`, "The pump's wires": the label's five entries, and the sister pump HDVP1's manual, where PWM to ground is full speed. That ours behaves alike is `[assumed]`, and the two pumps' colours differ
- ICD-02 sections 2, 7 and 8 (`W06`; Frozen: a change-log line); B-002 step 1, wiring D and step 3; ADR-0002 Amendment 1 (T-0534)
- `lanes/elec/scripts/check_icd02.py`; E0 only switches the pump's plus and minus on and off, and that does not change

## Acceptance criteria

- [ ] The maker's or a seller's data for the KVP04-1.1-24's five wires is looked for (search first); each wire's function carries `[verified: <url>, <date>]` or `[assumed]`, with the pages that failed named.
- [ ] ICD-02 says where each of the five wires goes in the machine (joined, grounded, or insulated on its own), with a change-log line; any part this needs is a proposed row for bom.
- [ ] B-002 step 1 asks for the number of wires and what the label calls each; wiring D says what to do with the PWM, speed-output and NC wires, and what to do if the label differs; step 3's expected current says which state of the PWM wire it is for.
- [ ] The step tells the reader never to go by the sister pump's colours, and to insulate every wire that is not used.
- [ ] If the PWM wire has to be tied to ground, the finding says whether the board switching the minus lead (setup M) changes what "ground" is for it.
- [ ] `board`, `release checks`, `elec cables` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The pump's seat (T-0413). The assembly guide's wiring step (docs, after this). Controlling the pump's speed.

Created by R-20261230-0651-reviewer (2026-12-30) from the review of T-0536 (#775).
