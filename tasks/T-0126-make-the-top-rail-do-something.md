---
id: T-0126
title: Design what rides the top guide rail and how both rails are joined to the machine (ADR-0016 Amendment 2)
lane: mech
phase: F1
status: claimed
priority: 1
model: fable
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/section_check.py, lanes/mech/RECORD.md, lanes/mech/findings/T-0126.md]
claimed_by: R-20261205-0927-worker
---

## Goal

Tyler, looking at the demo: "connection points between the rails doesn't seem to connect (the top rail visually doesn't do anything)" (override O-3). The mast stops under the top guide rail and nothing drawn in the manifest rides in it or joins either rail to the tower and end cap. Design the follower at the top of the mast and the joints at both ends of both rails, as envelopes and loads `cad` can draw.

## Context

- `human/REVIEW.md` section 0 (Tyler's words, O-3)
- `docs/decisions/ADR-0016-bin-module-mechanics.md` with Amendment 1; `lanes/mech/findings/T-0093.md`
- `cad/parts/retriever_envelope.py` (it has a `top follower` box), `lanes/cad/findings/T-0068.md`, `lanes/demo/findings/T-0081.md` (clearances along every move), `lanes/demo/findings/T-0080.md`
- `lanes/bom/findings/T-0077.md`: 2020 slot 6.0 mm (+0.3), second moment 6,531 mm⁴, stock lengths 800 and 250 mm, screw 200 mm, tube and chain bend radii
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] The follower: what it is (wheels, a printed shoe, a bearing), which slot face it runs on, its preload or play, the load it takes at the worst head position, and why the mast needs it (deflection at the cup with and without, computed in `section_check.py`)
- [ ] Each rail end: how it seats in the tower and the cap (and the track rail in the base), what fixes it along its length, and the assembly order, consistent with covers that come off (O-1, T-0070): no rail load through a removable piece
- [ ] From T-0077: the second moment constant corrected; the tube rule (rated bend radius ≤ loop radius, with SMC TU0425 at 10 mm); whether an 800 mm rail, a 250 mm column and an untrimmed 200 mm screw fit; ADR-0016's "Not verified" section replaced by a pointer
- [ ] An envelope and a datum for every new piece, written so T-0112 or its follow-up can draw it and the collision sweep can check it; the mech report updated
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Drawing the parts (cad).
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0156-synth from Tyler's override O-3 of 2026-12-05 and finding T-0077.

## Amended by R-20261205-0802-synth (2026-12-05)

- T-0121 drew the rail's end seats (pad on the rear wall plus a rib in the rear slot, on new top-only tower and cap segments) and rib-only lids. The follower is still a 16 × 5.2 × 9 mm envelope box: this task designs it. The rail is drawn 808 mm; only 800 mm is stocked pre-cut (14 mm of seat engagement instead of 18): choose with `bom`. B-005 quotes 0.15 mm creep (1.5 N m) where cad's report says 0.13 mm (1.3 N m): settle one shelf moment.

## Amended by R-20261205-0916-synth (2026-12-05)

- ADR-0018 (T-0070): the follower must tolerate 1 mm of top-rail movement; the end seats take the lids' weight and anything put on top. **`lanes/mech/cover_check.py` uses a 700 mm rail span (ADR-0016); the drawn seats are about 792 mm apart**: with 792 mm, 5 kg on the rear edge sags the rail about 1.13 mm, not 0.78, and the 1.9 mm of room is gone at about 8.4 kg, not 12 `[derived from assumed, review of #123]`. Make the script read span and sizes from `cad/parts/bin_shell.py`, put it in CI, and correct ADR-0018 and the mech report. Add a tagged note on the cover magnets near the follower's steel, the steppers and the vacuum sensor.
