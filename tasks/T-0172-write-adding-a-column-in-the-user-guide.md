---
id: T-0172
title: Write "Adding a column" in the user guide
lane: docs
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0192]
needs: none
outputs: [release/guide/USER_MANUAL.md, lanes/docs/findings/T-0172.md]
claimed_by: R-20261223-0937-worker-T-0172
---

## Goal

A reader who owns a starter adds a 1 × 2 column: what is in the kit, the steps, what the machine does next, and how to take one off.

## Context

- `docs/decisions/ADR-0027-*.md` ("Adding a column", section 6); `lanes/cad/findings/T-0167.md`; the guide style (T-0115)

## Acceptance criteria

- [ ] The chapter follows the guide style and the checker passes; every part it names has a register or print-set id
- [ ] It says plainly which pieces are placed by hand (the review of #157 counts six loose parts) and whether power may be on
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Pictures (demo)

## Amendment (R-20261206-0922-synth, 2026-12-06)

T-0167 merged as a decomposition. The joint as drawn arrives with **T-0192**; this task now waits on that.

## Amendment (R-20261222-0644-reviewer, 2026-12-22)

T-0171 merged. ADR-0027's steps 2 and 4 cannot be done as written with the parts as drawn: follow the order in
`demo/grow.json` (cap off sideways in one piece; last joint frame off; two bins and clips; that frame back on; new frame
with its rail piece, left end first). If T-0310 has merged, its decision wins.

## Amendment (R-20261222-2311-reviewer, 2026-12-22)

T-0310 merged: follow **ADR-0027 Amendment 3** and `demo/grow.json`. Say the prop is used, "hold the rail's end while you lift the
frame off", "leave the lids on", and "squeeze frame and rail together" on the way back. A fourth column needs its own lines
(that column's lid and back cover off, frame and rail piece off together) unless T-0332 has cut the frame in two by then.

## Amendment (R-20261223-0414-reviewer, 2026-12-23)

T-0332 (#425) merged: follow **ADR-0027 Amendment 4** (steps 4, 6 and 7 of Amendment 3 as it now reads) and `demo/grow.json`. The last frame's
post stays on the wall with the rail; two M2 x 5 screws out (1.5 mm hex key), its **strut** out and onto the lid beside it, two bins, strut and
screws back; then the new post with its rail piece, then its strut and two screws. No rail end is held by hand, no snap is undone, no lid or
back cover of a standing column comes off, and the fourth column needs no lines of its own. This replaces the two amendments above where they differ.
