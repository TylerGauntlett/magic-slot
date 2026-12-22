---
id: T-0296
title: Rewrite the assembly guide's top rail steps for the cut rail on the frames' ribs and the cap with no socket
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0296.md]
claimed_by: R-20261222-1700-worker-T-0296
---

## Goal

`release/guide/ASSEMBLY.md` still builds ADR-0016's one-piece top rail in two sockets. Since T-0252 (merged) the top rail
is cut 543 + 216 mm per add-on column, each piece snaps onto the joint frames' ribs, the tower socket stands 0.5 mm off
the rail across, and the top end cap segment has no socket. The guide must say what is drawn.

## Context

- `lanes/cad/findings/T-0252.md` ("Result", "Impacts on other lanes", docs bullet); `cad/parts/bin_shell.py`
  `top_rail_pieces()`, `frame_rib()`; ADR-0027 section 3 step 4 (the add-on piece goes on with its frame).
- Stale today (lines as of review R-20261214-0011-reviewer): the parts table row "Top end cap segment … with a socket";
  step 7.5's checks about the socket; step 11.4 "Lower the top guide rail into its two sockets" and its 2.0 mm cap-gap
  check (line ~426, ADR-0016 Amendment 2, B3, which no longer holds).
- T-0292 also touches rail cut lengths; do not duplicate its tags, link them.

## Acceptance criteria

- [ ] No step or table row in ASSEMBLY.md says the top end cap segment carries a socket or the top rail is one piece.
- [ ] The top rail steps follow ADR-0027 section 3: the starter's 543 mm piece snaps onto the ribs of the frames at
      x 216 and 432 and its tower end goes against the tower socket's stop; each add-on's 216 mm piece snaps onto its
      frame's rib before the frame goes on; each has a Check and an If not.
- [ ] Every figure carries the tag its source gives (`[assumed]` for the seam step and the socket play); the release
      checks and `board` pass; finding written.

## Out of scope

- The mast and bridge steps (T-0292); measuring the seam step (B-006).

Created by R-20261214-0011-reviewer (2026-12-14), from review of T-0252.
