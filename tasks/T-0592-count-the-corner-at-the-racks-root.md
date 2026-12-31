---
id: T-0592
title: Count the corner at the printed rack's root in section_check.py, and say what B-006 step 4.12 has to settle
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0561]
needs: none
outputs: [lanes/mech/section_check.py, human/bench/B-006-base-joint.md, lanes/mech/findings/T-0592.md]
claimed_by: R-20261231-1622-worker-T-0592
---

## Goal

Block "T-0515" says the rack's tooth holds the steady push of a jam (7.4 of 10 MPa) and a single blow (30 of 40 MPa). Those are figures for plain bars, without the corner at the root.
T-0561 rounded that corner to 0.3 mm and found that by the gear handbooks' formula it still adds about 1.6 times: about 12 and 48 MPa, over both limits.
After this task the block counts the corner, its rows say plainly which hold, and there is a decision on whether the tooth stays as it is until the bench tries it.

## Context

- `lanes/cad/findings/T-0561.md`, "What the corner does to T-0515's rows" and the source of the formula (its signs were read from garbled text: check them against a second source)
- `lanes/mech/findings/T-0515.md`; block "T-0515" of `lanes/mech/section_check.py`; `ROOT_R` in `cad/parts/_rack.py`
- `human/bench/B-006-base-joint.md` step 4.12 and the note "TH-J2t, whole teeth"; calls C-2642 and T-0515's own
- The pinion S-044 is on the order: a coarser tooth found necessary after the order means buying another one

## Acceptance criteria

- [ ] The three rows of block "T-0515" carry the corner's factor, computed from `ROOT_R` read from `_rack.py`, with its source tagged; the push of the tooth's slope, left out until now, is counted too, or the finding says why not.
- [ ] A row that does not hold says so in its text and turns red when that stops being true, as the third row does today. No row reads as a pass while the tooth is over its limit.
- [ ] A judgment call: keep the tooth until B-006 step 4.12, or change it (a coarser tooth and its pinion, a wider face in mesh, a softer jam) before the order. If it changes, the work is child tasks for `cad`, `bom` and `mech`, and T-0572 waits for the `cad` one.
- [ ] TH-J2t's note in B-006 gives the new figures, and its pass marks still fit them.
- [ ] `sim twin`, `elec cables`, `release checks`, `board` pass where they start. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Redrawing the rack or the pinion in this task. The motor's current and the slip itself (T-0486).

Created by R-20261231-1136-reviewer (2026-12-31) from the review of T-0561 (#828).
