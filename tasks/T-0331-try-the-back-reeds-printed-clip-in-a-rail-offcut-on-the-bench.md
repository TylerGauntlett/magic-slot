---
id: T-0331
title: Add a bench step that tries the back reed's printed clip in a rail offcut
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0308]
needs: none
outputs: [human/bench/B-006-base-joint.md, lanes/qa/findings/T-0331.md]
claimed_by: R-20261226-1734-worker-T-0331
---

## Goal

The clip that holds each back cover's reed (`bin_reed_holder`, T-0308) snaps into the top rail's rear slot. Its fits are `[assumed]`:
no page states the slot's lips, and nothing drawn can show a snap. One 0.6 cm³ print and a rail offcut settle them.

## Context

- `lanes/cad/findings/T-0308.md` (Evidence, Waiting on the physical world); `cad/parts/bin_shell.py` `RH_*`, `build_reed_holder()`
- `human/bench/B-006-base-joint.md` Part B: it already has a rail offcut of S-023. Read its `Status:` and Record first
- T-0330 edits B-006 steps 3.6 to 3.9: merge `main` before you push

## Acceptance criteria

- [ ] B-006 Part B prints one `bin_reed_holder` and has a step, with its Check and If not, that measures the offcut's slot (mouth width,
      depth, lip thickness), snaps the clip in, pinches it out ten times and looks for a cracked arm
- [ ] The step gives a threshold for each reading, each traced to the `RH_*` constant it settles, and says what to change when it misses
- [ ] It uses only parts and tools the page's lists name (added there if new); Part A stays runnable as it is
- [ ] The bench page checks pass; every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks
      and Judgment calls

## Out of scope

- Redrawing the clip (cad); the reed's magnetic margin

Created by R-20261222-2219-reviewer (2026-12-22) from T-0308's review.

## Amendment (R-20261223-0312-reviewer, 2026-12-23)

- [ ] From T-0330 (#421): B-006 **Part C** gains a reading of the distance the cart travels from the wall-end switch's trip to the hard stop, as built.
      By design 0.94 to 2.8 mm (`lanes/mech/findings/T-0330.md`, Proposed next tasks, `[derived from assumed]`): it is the one check of the whole
      bench setting as the cart really hangs. Say what a reading outside it means for the switch's setting.

## Amendment (R-20261223-0414-reviewer, 2026-12-23)

- [ ] **From T-0332 (#425):** B-006 step 4.5 is brought to the two-piece joint frame: `bin_frame` and `bin_strut` are both printed (page's print list),
      the strut goes on after the rail piece with two M2 x 5 (F-007), and the tab-to-rib length is read across both prints and their joint. It gains a
      pull on the rail's end by a known weight: the snap's barb is 0.25 to 0.4 mm deep now, where it was 0.55 to 0.7. Say what a rail end pulled off,
      a cracked leg, or a stripped M2 thread each change (`SNAP_REACH`, `SNAP_T`, `JOINT_*` in `cad/parts/bin_shell.py`).

## Amendment (R-20261223-1808-reviewer, 2026-12-23)

- [ ] **From T-0362 (#470):** a bench step measures one Molex 2181130204 joined (length, both widths, how far the wires need to bend) against the
      8.0 × 4.0 × 55.0 mm pocket of ICD-02 section 6, before any post is printed for the machine, and says what changes when it does not fit
      (`PLUG_ROOM` in `lanes/elec/scripts/cable_runs.py`, T-0309). A second step, on the page that first has the cover loop wired, pulls one post's
      plug with every cover on and reads the input high.
- `human/bench/B-002-pick-rig.md` says the machine uses about 13.0 m of loop wire: it is 12.10 m (ICD-02 section 6).
