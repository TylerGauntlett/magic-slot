---
id: T-0515
title: Hold the printed rack's teeth against the steady push at a jam and the blow when the track motor slips
lane: mech
phase: F1
status: review
priority: 3
model: opus
depends_on: [T-0486]
needs: none
outputs: [lanes/mech/section_check.py, lanes/mech/findings/T-0515.md, human/bench/B-006-base-joint.md, lanes/qa/thresholds.md]
claimed_by: R-20261230-0834-worker-T-0515
---

## Goal

Rows of `lanes/mech/section_check.py` hold the bending at the root of one printed rack tooth. T-0486 worked out what the track motor does at a jam: a steady push, and a blow at each slip.
Its by-hand figures for the tooth are about 8 MPa steady and about 40 MPa at the worst blow `[derived from assumed]`, against the 10 MPa this file allows PLA for a load that stays. No row checks either.

## Context

- `lanes/mech/findings/T-0486.md`: "The blow" and "Proposed next tasks"; block "T-0486" of `lanes/mech/section_check.py` (`tr_push`, `tr_slip`)
- The rack on the bases' curb as cad draws it (`cad/parts/`), and the rack rows of block "0027" in `section_check.py`; ADR-0027 section 4
- `human/bench/B-006-base-joint.md` Part B (it prints a piece of the rack), `human/bench/thresholds.md`

## Acceptance criteria

- [x] A row for the steady push and a row for the blow, with the tooth's size read from cad and the force from block "T-0486", not from a second copy. The limit for a load that stays and the limit for a short blow are each stated with an evidence tag, and which way the printed layers run through the tooth is said.
- [x] The finding says which it is: the teeth hold; they are over a limit and it is accepted with its reason; or something must change (the part, the run current). A change to a drawn part or a current is a proposed task for its lane, not made here.
- [x] If the teeth do not hold with a margin, B-006 Part B gains a look at the teeth, with a pass mark and its `thresholds.md` row, in the same pull request (C-2118).
- [x] `cad.yml` passes with the new rows.
- [x] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The motor's shaft and bearings (T-0486). Wear of the teeth over years.

Created by R-20261229-0325-reviewer (2026-12-29) from T-0486's finding (#725).

Note from R-20261230-0641-synthesizer (2026-12-30, review note of T-0539): this task opens `lanes/mech/section_check.py`. While there, correct two comments: the file still cites OpenBuilds' gantry kit where the register buys VXB's (S-024), and calls the wheel's thickness verified where VXB publishes none (`[assumed]`, B-002 step 45). Comments only; no figure changes.
