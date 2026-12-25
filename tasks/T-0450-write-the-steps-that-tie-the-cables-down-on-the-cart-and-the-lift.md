---
id: T-0450
title: Write the assembly guide's steps that tie the cables down on the cart and the lift
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0424, T-0443]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0450.md]
claimed_by: R-20261225-1354-worker-T-0450
---

## Goal

The guide forbids running the lift by motor until three free stretches of cable are tied down (the first `OPEN` of chapter 14). T-0443 draws what holds them; a builder needs the steps, and the ban must go.

## Context

- `lanes/cad/findings/T-0443.md` (what holds each stretch, Impacts: docs) and ICD-02 section 4's "What holds it" column, as T-0443 leaves them; `cad/parts/loop_arm.py`, `track_motor_mount.py`, `mast_loop_foot.py`, `reach_motor_mount.py`, `beam_root.py`
- `release/guide/ASSEMBLY.md` steps 7.10 to 7.12, chapters 14 and 15; `lanes/docs/findings/T-0424.md`
- Never run beside another task that adds chapters or steps to the guide (T-0363, T-0419, T-0442)

## Acceptance criteria

- [ ] Each of the three stretches, and the wires from the small chain to the beam, has a step that ties it down with its Check and If not, at a point where the hand still reaches it and no plug is threaded.
- [ ] The `OPEN` with the ban on driving the lift, the warning of step 15.7 and "nothing holds it there yet" in step 14.7 go, or say what is still missing.
- [ ] Steps 7.10 to 7.12, 14.4 to 14.7 and the parts table agree with the pieces as T-0443 changed them (the loop arm's post, the way the cables rise at the mast chain); the ties in each step and in the chapter's parts line are counted again.
- [ ] The motor cables' spare coil (step 15.5) lies in a drawn place, or its `OPEN` names an open task.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The two home switches' steps (T-0419, T-0442). Any change to a part.

Created by R-20261225-0842-reviewer (2026-12-25) from review of T-0424 (#566).
