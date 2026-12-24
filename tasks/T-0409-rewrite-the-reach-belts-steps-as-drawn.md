---
id: T-0409
title: Rewrite the assembly guide's reach belt steps: 235 teeth, the clamp's test, the beam pulled forward to the note A2, and the idlers' shims
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0408, T-0410]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0409.md]
claimed_by: R-20261224-1653-worker-T-0409
---

## Goal

A builder can put the reach belt on, tighten it and know that it is right. This closes the guide's `OPEN`s about the belt's tension, its clamp and the idlers' spacer.

## Context

- ADR-0016 Amendment 3 C9 (items 2 to 5 and "Order") as T-0408 corrected and drew it; `lanes/mech/findings/T-0391.md`, Impacts (docs); `lanes/cad/findings/T-0408.md`
- `release/guide/ASSEMBLY.md` chapters 9, 10 and 12: today steps 9.12, 10.10, 12.3 and 12.8 and the beam's holes. The guide has been renumbered three times: find the steps by their text

## Acceptance criteria

- [ ] The belt is cut to 235 teeth (470 mm), its ends stand against the clamp's post, and 3 kg hung from each end moves neither, before the belt goes on.
- [ ] The order is C9's: beam right back with its screws loose, belt on, last two bearings on, beam forward until the outer strand sounds 110 Hz (105 to 120), screws tight, listened to again
      the next day. The way without a tuner (2.5 kg on a luggage scale) is there.
- [ ] The beam's holes, the rail's place and the idlers' shims are as drawn and as in the register; an M3 washer is named as wrong, with the reason in one sentence.
- [ ] The `OPEN`s these answer are gone; figures no one has measured carry `[assumed]`. Tools and parts lists follow. `guide pages` is green.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing a part, a figure of C9 or the register.

Created by R-20261224-0747-reviewer (2026-12-24) from review of T-0391 (#503).

## Amendment (R-20261224-0856-reviewer, 2026-12-24)

From T-0392 (merged, #502; `lanes/cad/findings/T-0392.md`):

- [ ] The cage's screws are as drawn: 2 × M3 × 10 (F-003) and 1 × M2 × 10 (F-008), from below into the sunk holes; the M2 nut (F-009) goes in the small pocket at the left with the two
      M3 nuts. The `OPEN` about the third screw goes, and the chapters' parts and tool lists follow (steps 12.1 and 12.9 when T-0392 was written).
- The beam's holes and screws (steps 10.6 and 12.5) are as T-0408 leaves them, not as T-0392's finding lists them.

## Amendment (R-20261224-1342-reviewer, 2026-12-24)

From T-0408 (merged, #520; `lanes/cad/findings/T-0408.md`, Impacts: docs):

- [ ] The beam has two round 4.5 mm holes and no countersink; it is held by 2 × M3 × 10 (F-003) on F-022 washers from above into F-005 nuts in the left column. There is no third screw. The step
      says when the nuts go into their slots (one opens at the column's front, one at its back, toward the lift plate).
- [ ] Before the two screws are tight, the beam's long edge is set level with the left column's outer face: the holes do not set it square (ADR-0016 Amendment 3 C9 item 2, "Square").
- [ ] The belt is pressed into the clamp from above, teeth to the right. Tool lists: a 2.5 mm hex key and a 4.5 mm bit for the beam; no Torx driver and no countersink there.
