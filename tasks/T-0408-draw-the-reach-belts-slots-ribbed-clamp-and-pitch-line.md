---
id: T-0408
title: Draw how the reach belt is tightened and held: the beam's slots, the ribbed clamp and the loop on its pitch line
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0391, T-0392]
needs: none
outputs: [cad/parts/beam_root.py, cad/parts/pick_head.py, docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/cad/findings/T-0408.md]
claimed_by: R-20261224-1218-worker-T-0408
---

## Goal

The parts are what ADR-0016 Amendment 3 C9 asks for, so that the printed clamp holds the reach belt and the beam can slide to tighten it. The guide's belt steps (T-0409) and B-002's print of
`pick_head_mount` wait on it.

## Context

- ADR-0016 Amendment 3 C9 items 2 to 4 (every figure is there), `lanes/mech/findings/T-0391.md`, `lanes/mech/section_check.py` block "T-0391"
- **C9 and T-0392 do not agree about the beam's screws.** C9's slots are 3.4 wide for three M3 × 8 (F-006), whose friction holds the beam. T-0392 (`lanes/cad/findings/T-0392.md`) sinks three
  M2.5 × 10 countersunk screws (F-017) in the beam's top, because a head on top meets the air tube. A countersunk screw centres itself in its hole and does not let the beam slide

## Acceptance criteria

- [ ] One way of holding the beam that slides 1.1 mm, holds it at least twice against both strands' pull at 16 N a strand, and leaves the air tube its room, made of screws already in the
      register if any do. Its figures replace the F-006 rows of block "T-0391", and C9 item 2 has a dated correction. A builder can make the holes with hand tools.
- [ ] The rail's front end is 3.0 mm from the beam's; the check shows the rail past both ends of the carriage wherever the beam stands.
- [ ] The clamp has C9 item 3's ribs, grooves and post, inside `pick_head_mount`'s build limits; a check fails if a rib, the post or the thin jaw goes under C9's figures.
- [ ] `belt_length()` measures the pitch line and gives C9's 473.4 mm; what reads it (guide tests, register) still agrees or is named in Impacts.
- [ ] The blueprint shows the belt and the clamp as drawn (`demo/`); lock and positions files follow.
- [ ] Finding written with evidence tags, Impacts (docs, bom, qa), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The tension itself, the shim's row (T-0410), the guide (T-0409).

Created by R-20261224-0747-reviewer (2026-12-24) from review of T-0391 (#503).

## Amendment (R-20261224-0856-reviewer, 2026-12-24)

From T-0392 (merged, #502; `lanes/cad/findings/T-0392.md`):

- [ ] The head's plate and the reach's front (tip) bearing are both at b, 0.0 mm apart at the front of the travel. One of them gives way to a stated gap, and a check asks
      for that gap (an overlap check passes at zero). A recess in the plate thins the floor under the front M3's nut: say what is left of it. `pick_head_mount` is not to be printed before this.
- [ ] ADR-0016 C2 still says the beam is "screwed (3 × M3)": it says what this task draws.
- The checks to keep or replace with the screws are `beam_root.flat_screw_check()` and `cad/tests/test_head_screws.py`: head under the air tube, thread in the column, tip inside it.
- Impacts (bom) gives the beam's final screws and any countersink, because T-0410 counts the cage's screws only.

## Amendment (R-20261224-1021-reviewer, 2026-12-24)

From T-0400 (merged, #512; `lanes/elec/findings/T-0400.md`):

- [ ] The pick head's hole for the cup switch's two wires (`WIRE_HOLE`, 3.0 mm) takes them with room: they are 3.02 mm side by side, and T-0400 asks for about 3.6 mm.
