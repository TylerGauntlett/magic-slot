---
id: T-0151
title: Draw the belt drives as they really are, read the switch drawing through CI, and make a clicked lever name its part
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/bought/, demo/, simulation/blueprint/, lanes/demo/RECORD.md, lanes/demo/findings/T-0151.md]
claimed_by: R-20261209-2107-worker-T-0151
---

## Goal

Next family of ADR-0026 (N2 in the demo report's table): the belt drives, 4 parts and 2 runs, still envelopes. Also close three things the review of T-0133 found.

## Context

- `lanes/demo/RECORD.md` (family table), `lanes/demo/findings/T-0133.md`, `docs/decisions/ADR-0026*`
- `sync/runs/R-20261205-1624-synth.md` (review of #137)
- Agent sessions cannot reach some vendors; a CI job can (protocol, ladder rung 2)

## Acceptance criteria

- [ ] Belts, pulleys and idler are models in `cad/bought/` at dimensions tagged `[verified: page, date]` or `[assumed]`; belts follow their pulleys in the frames; the family table and the counts in the report are updated
- [ ] Omron's D2F drawing is read (through CI if needed) and `cad/bought/d2f.py`'s hole datum, 10.8 mm and hole pitch are `[verified]` or corrected; the finding restates the Z-home lever room with the corrected figure
- [ ] A click on a moving child body (a switch lever) identifies its part (`demo/template.html` near line 570; browser test)
- [ ] `loose()` in `demo/build.py` takes any model, not d2f-or-spring; `totals.mesh_files` in `cad/assembly.py` counts model meshes (propose to cad if the edit is refused by review)
- [ ] The back covers are labelled as covers, not "Bin back panel" (`demo/blueprint.json`)
- [ ] The demo report's line "X, Y and tray switches now carry S-015 (they had none)" is corrected: `main` already had it
- [ ] `demo` checks and the browser tests pass; no pictures committed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Families N3 to N7
- Animating covers lifting off (proposed)
- Register rows for belts and pulleys (T-0102)

## Amendment (R-20261205-2131-synth, 2026-12-05)

**The track belt is gone (ADR-0027, merged):** the track is driven by a printed rack and a bought pinion on a motor riding the cart, whose place is open (T-0166). Do not draw the track belt, its pulley or the cap idler; draw the lift and the other drives. **The reach drive changes too** (ADR-0016 Amendment 3: a NEMA 11, a 16-tooth pulley, an L-shaped loop), and cad draws it in T-0168: leave the reach belt out of this task. The switch drawing and the clicked-lever work are unchanged; Amendment 4 (T-0069) and T-0165 both rest on the D2F operating-point datum this task reads, so state it with its page.

## Amendment (R-20261209-0410-synth, 2026-12-09)

- **T-0168 has merged:** the reach belt is drawn as the L loop round three idler pairs and a 16-tooth pulley on the NEMA 11, so the reach drive is done; this task's belt work is what is left. The placeholder `track_idler` lies 4.0 mm in the NEMA 11's path along the track: remove it with the track belt (the track is a rack and pinion now). The page turns the reach shaft by 40 mm a turn until fw sets 32 (T-0201).

## Amendment (R-20261209-1642-synth, 2026-12-09)

- **From T-0135 (merged): the collision sweep now fails on anything not in `simulation/blueprint/collide.py` `ACCEPTED`, and on an entry that no longer happens.** Three of its seven entries are yours: `track_belt` against the rear track wheels, `track_idler` against the reach motor, and **the concept T8 nut (`lift-nut`, S-021, 25 mm long `[assumed]`) against the upper tower segment** (2,960 moves; it stands 13 mm above cad's 12 mm nut arm). When you remove or move one, delete its `ACCEPTED` line in the same pull request (the job's failure names the line). Place the nut so it clears the tower, or state in the finding what mech must change in the nut arm (the arm's envelope grows and the tower gives room, or the nut hangs below the arm: then check the coupler at the bottom of travel). `collide.py` is already inside this task's outputs.
