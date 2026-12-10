---
id: T-0203
title: Settle the reach drive as drawn against Amendment 3: tip idler, lift plate against cart plate, and where the motor mounts
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0180]
needs: none
outputs: [docs/decisions/ADR-0016-*.md, lanes/mech/section_check.py, lanes/mech/findings/T-0203.md]
claimed_by: R-20261210-2142-worker-T-0203
---

## Goal

The reach guide and drive are drawn (T-0168) and differ from ADR-0016 Amendment 3 in three places, and the drawing exposed one clash nobody had checked: at the lowest pick the lift plate passes through the cart plate's envelope. Decide each point with numbers so cad can draw the motor mount and the cart bridge.

Waits on T-0180 because both edit `section_check.py` and the same decision.

## Context

- `lanes/cad/findings/T-0168.md` (Impacts for mech and its judgment calls C-515 to C-522 in `human/REVIEW.md`)
- ADR-0016 Amendment 3; `lanes/mech/section_check.py` parts 11, 13; `cad/parts/beam_root.py`, `cad/retriever_envelope.py`
- `lanes/mech/findings/T-0103.md` (the cart bridge, not designed)
- cad's T-0202 adds a check of the lift plate against the cart plate: use its result if merged
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] A dated correction under Amendment 3 for the three points drawn differently: lift plate top at b − 10 (not b − 2) with the root block hooked over it, the drive box from y 196 (not 193.5), the cap socket's ledge trimmed with the web; or a reasoned request to cad to redraw one
- [ ] The tip idler: either `TIP` moves to y 25.13 in part 13 (the belt then stays behind the beam-tip line; costs 0.63 mm of head-clamp margin) or the 0.38 mm overrun is accepted with the lintel clearance stated; and how the idler is kept on its pin (today nothing holds it) is decided
- [ ] The lift plate (65 mm, reaching z −33.2 at the lowest pick) against the cart plate envelope (z −8 to −2): shown clear with a drawn cart bridge outline, or the plate is cut down, with the section check failing if they meet
- [ ] Where a 4 mm face-mount plate for the NEMA 11 can sit (2.9 mm of 6.9 mm remains to the socket ledge), as figures cad can draw from
- [ ] Sections 11 and 13 use the head's 27 g (T-0060), not 150 g, or say why not
- [ ] `python3 lanes/mech/section_check.py` passes; every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Drawing any of it (cad)
- The wall-end switch (T-0180); the lift's clearance at home (T-0198)

Created by R-20261209-0410-synth (2026-12-09).
