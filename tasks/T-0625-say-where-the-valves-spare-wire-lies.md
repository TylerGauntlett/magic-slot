---
id: T-0625
title: Say where the valve's spare wire lies, or what is cut off, so the guide's step for W07 can be written
lane: elec
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0604]
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, lanes/elec/scripts/cable_runs.py, lanes/elec/findings/T-0625.md]
claimed_by:
---

## Goal

`W07` is a 150 mm pigtail in FAN0, joined by two 221-412s to the valve's own 457 mm leads. The way the page draws since T-0604 is about 135 mm without slack `[computed from an assumed way]`, so about 470 mm is spare, in the compartment that also holds the coil of motor cable. No document says whether it is cut or where it and the two connectors lie. After this task ICD-02 says so and `elec cables` holds the length to the way.

## Context

- `lanes/demo/findings/T-0604.md` (Evidence, Impacts); `w-valve` in `demo/components.json`; `power_wire()` in `cable_runs.py`, which says `W07` takes no 18 AWG
- `lanes/elec/findings/T-0602.md`: the same for `W08`, with the routing factor it used
- ICD-02 section 7 (base 2's compartment) and section 8 (`W07`)

## Acceptance criteria

- [ ] ICD-02 section 8 gives the length the leads are cut to, or says they stay whole, with the place of the spare wire and of the two connectors; enough is left to lift the valve out with its wires on. One change-log line (a value, ADR-0021), with evidence tags.
- [ ] `cable_runs.py` has a row for `W07`; its check fails when the wire no longer covers the way.
- [ ] The place is free of the coil of motor cable, the sensor's tube and the bin above, shown against the blueprint's positions.
- [ ] `elec cables` and `board` pass, and what else starts. Finding with evidence tags, Impacts (docs: T-0414 writes it into its step; demo: whether the spare wire is to be drawn), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guide's step (T-0414). The pump's wires, whose length B-002 step 1 reads.

Created by R-20270102-1201-reviewer (2027-01-02) from the review of T-0604 (#911). T-0414 waits for it; nothing at the order point does.
