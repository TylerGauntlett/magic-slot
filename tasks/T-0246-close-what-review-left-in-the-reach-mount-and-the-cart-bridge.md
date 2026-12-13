---
id: T-0246
title: Close what review left in the reach motor mount and the cart bridge, and state the follower load as drawn everywhere
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, docs/decisions/ADR-0027-wall-grows-by-columns.md, lanes/mech/section_check.py, lanes/mech/RECORD.md, lanes/mech/findings/T-0246.md]
claimed_by: R-20261213-0748-worker-T-0246
---

## Goal

ADR-0016 Amendment 3 C6 (T-0203) is complete enough for cad to draw the reach motor mount and the cart bridge without making a mechanical decision, and every live statement of the follower's load is the machine as drawn.

## Context

- `lanes/mech/findings/T-0203.md`; ADR-0016 Amendment 3 C6; `lanes/mech/section_check.py` block "T-0203"; the review in `sync/runs/R-20261210-2205-synth.md`.
- **Mount lap joint (C6 item 4, `MOUNT_LAP`):** both M3 screws sit on one line in a 4.5 mm lap, so the belt's moment (about 420 N mm) is pried over about 2.25 mm; the bending row ignores the 22.2 mm pilot hole. Check it or change the joint.
- **Countersinks near edges:** an M3 countersunk head (about 5.6 mm `[assumed]`: read the standard) at x 30.25 breaks the plate's edge at x 28; an M2.5 head (about 4.7 mm) leaves about 0.25 mm. The edge row uses the 2.7 mm hole, not the head.
- **The bridge is incomplete:** nothing says what carries the lift motor (the old drop bracket did), or how the printed bridge joins the bought cart plate, which ends at y 197.5.
- **Tags:** `[measured in CAD: T-0060]` (`section_check.py:111` and the finding's table) is not an allowed tag; the 0.027 kg head is hard-coded while `cad/parts/pick_head.py:531` only asserts 150 g or less.
- **Follower load:** ADR-0016 lines 42 and 386 and ADR-0027 still say 1.94 to 3.15 N; `section_check.py` gives 2.74 to 3.68 N for the machine as drawn (C6). `lanes/mech/RECORD.md` was corrected by the synthesizer; check it. Re-state the mast's stiffness below the follower with the foot (z −35.2) as its only clamp, in part 11's "without the follower" row.
- cad draws from this in T-0248, which waits on this task. Do not edit `cad/`.

## Acceptance criteria

- [ ] The lap joint carries the belt's moment with a stated margin, in a `section_check.py` row that fails when the lap or the screw line is made worse; the bending row accounts for the pilot hole.
- [ ] Every mount screw's head (size read from its standard, tagged) keeps a stated edge distance in a failing row, or the screw type or hole position is changed in C6 to make it so.
- [ ] C6 says what carries the lift motor and how the bridge is fixed to the cart plate, as figures cad can draw from, each with a row in `section_check.py`.
- [ ] No tag outside `[verified: …]`, `[measured: B-xxx]`, `[assumed]` (and the project's derived forms) remains in the T-0203 block; the head's mass has one source.
- [ ] `grep -n "1.94\|3.15 N\|1.93 to 3.14" docs/decisions lanes/mech/RECORD.md docs/interfaces` finds no live statement of the old follower load (history tables may keep it, marked as history); the mast's stiffness with the foot as its clamp is stated.
- [ ] `python3 lanes/mech/section_check.py` passes; every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing anything (T-0248).
- The tip idler, accepted as drawn by T-0203.

Created by R-20261210-2205-synth (2026-12-10).
