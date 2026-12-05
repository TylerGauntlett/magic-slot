---
id: T-0121
title: Draw the land webs, the top guide rail's end seats and the assembly prop
lane: cad
phase: F1
status: review
priority: 1
model: opus
depends_on: []
needs: none
outputs: [cad/, lanes/cad/RECORD.md, lanes/cad/findings/T-0121.md]
claimed_by: R-20261205-0156-worker
---

## Goal

`mech` decided what carries an upper level (T-0093, ADR-0016 Amendment 1): cad's front shelf stays, stiffened by a web on each land between front pockets; the top guide rail is carried at its ends by the top tower and cap segments; a loose printed prop lets an upper bin stand while it is clipped. Draw them, so B-005's coupon and the blueprint show the joint that was decided.

## Context

- `docs/decisions/ADR-0016-bin-module-mechanics.md` (Amendment 1), `lanes/mech/findings/T-0093.md`, `lanes/mech/section_check.py` (last block)
- `cad/parts/bin_shell.py` (`_lintel()`, `verify()`), `cad/parts/retriever_envelope.py`, `cad/assembly.py`
- `lanes/cad/findings/T-0067.md` (the shelf as drawn; the 5.5 stiffening figure)
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] A 3 mm web on each land between front pockets, y ≤ 16 mm, from wall top to lintel; a held card clears a web by the figure in the finding (mech derived 2.0 mm) and the webs end in front of the beam tip
- [ ] Two end seats for the top guide rail on the top tower and cap segments; the lids no longer carry the rail; the 59.0 mm prop is a part with an ID
- [ ] `verify()` sweeps a carried card along the rear row only and an empty head as before; the geometry lock, the 250 mm limit and `pytest cad/tests` pass in CI
- [ ] The section's stiffening is re-derived from the drawn web (mech used 5.5; the section alone gave 9.9) and reported
- [ ] `assembly.json` carries the new parts; if a new part appears in the blueprint's inventory rule, the `demo` check stays green
- [ ] The cad report says what changed; it stays at Proposed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The travel rule itself (fw T-0122, sim T-0123).
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0041-synth from finding T-0093 merged on 2026-12-05.

## Amended by R-20261205-0156-synth (2026-12-05)

From T-0095 (merged while this task was running): the B-005 coupon is cut from `bin_shell.build_shell()` and `cad/coupons/_shelf.py` adds its own land web only while `_lintel()` has none. Once this task draws the webs, run the coupon build and re-lock `cad/coupons/manifest.lock.json`; if this task merged without that, the `cad` check on `main` says so and the next cad task re-locks.
