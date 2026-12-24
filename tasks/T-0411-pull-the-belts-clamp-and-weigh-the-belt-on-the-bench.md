---
id: T-0411
title: Write the bench rows that pull the reach belt's printed clamp and weigh the belt
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0408]
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0411.md]
claimed_by: R-20261224-1703-worker-T-0411
---

## Goal

The two assumed figures the reach belt rests on are read once, on the first print and the first belt: that ribs 0.7 mm wide hold a belt's teeth, and what the belt weighs, which sets the note the
builder tunes to.

## Context

- ADR-0016 Amendment 3 C9 items 3 and 5; `lanes/mech/findings/T-0391.md`, "Waiting on the physical world"; the clamp as T-0408 drew it
- `human/bench/B-002-pick-rig.md` (it prints `pick_head_mount`) and how its rows get thresholds in `lanes/qa/thresholds.md`

## Acceptance criteria

- [ ] A step hangs 3 kg from each belt end in the printed clamp, with pass and fail in what the eye sees, and what to do on a fail.
- [ ] A step reads the bought belt's length and weight, and a table or one formula gives the note for the weight read, so that 11 to 16 N a strand holds.
- [ ] A step compares the plucked note with a luggage scale's pull on the same strand or beam, if the rig of the page can carry it; if not, the finding says which later page can.
- [ ] The parts and tools needed are in the page's lists; thresholds follow the page's own rules; the checks that read the page are green.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Doing the measurement; changing the clamp or the tension.

Created by R-20261224-0747-reviewer (2026-12-24) from review of T-0391 (#503).

## Amendment (R-20261224-0856-reviewer, 2026-12-24)

From T-0392 (merged, #502; `lanes/cad/findings/T-0392.md`):

- [ ] B-002 says to print `pick_head` and `pick_head_mount` from one build, after T-0408: the third screw's hole moved in both. Its parts tables name the head's own screws:
      2 × F-003, 2 × F-005, 3 × F-008, 3 × F-009.

## Amendment (R-20261224-1342-reviewer, 2026-12-24)

From T-0408 (merged, #520; `lanes/cad/findings/T-0408.md`, Impacts: qa):

- [ ] The ribs are 0.7 mm at the tip, under two lines of a 0.4 mm nozzle: the page has the reader look at them in the slicer's preview before printing, and says what to do if they are missing.
- T-0408 has merged: `pick_head` and `pick_head_mount` may be printed from a build after it, and the page's sentence says so.
