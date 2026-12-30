---
id: T-0309
title: Draw the cover loop's wire channels in the bases, from the joint contact to the frame's post
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0270, T-0289, T-0362]
needs: none
outputs: [cad/parts/, cad/tests/test_cover_sensors.py, demo/cad_positions.json, lanes/cad/findings/T-0309.md]
claimed_by: R-20261230-1751-worker-T-0309
---

## Goal

T-0270 drew the loop's channels in the lintels, the joint frame and the end segments. In the bases the wire still has no
way: from the joint contact under the floor, up the rear wall to the post's channel, and in the end bases' corner.

## Context

- Waits on B-006: it has Tyler print one `bin_base` and one `bin_base_board`, and a change to either before his result
  makes those prints stale. If B-006 leads to a base redraw, do both in one change.
- `lanes/cad/findings/T-0270.md` (Impacts: elec; Proposed next tasks), ICD-02 section 6 ("Wire", "Channels"),
  `lanes/elec/scripts/cable_runs.py` (T-0289 settles the route and the wire counts), `bin_shell.py` `CONTACT_YZ`, `frame_channels()`

## Acceptance criteria

- [ ] Every base has the floor groove and the rear-wall channel, meeting the contact's seat at one end and the post's
      channel (front face, y 241) at the other; the end bases' corner continues the end segments' groove. Each is as wide
      as the wires `cable_runs.py` puts in it need, and `test_cover_sensors.py` probes them.
- [ ] No line of sight into the machine opens (`verify()`), and the floor keeps at least the skin ICD-02 states.
- [ ] `cad/build.py`, the cad tests, `demo/cad_sync.py --check`, the demo check and the collision sweep pass.
- [ ] Evidence tags on every number that matters; finding written with Impacts (qa: which B-006 prints it changes),
      Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The back reed's holder (T-0308)

Created by R-20261222-0604-reviewer (2026-12-22) from T-0270's review.

## Amendment (R-20261222-2311-reviewer, 2026-12-22)

From T-0310 (ADR-0027 Amendment 3): when a column is added the last joint frame moves 27 mm with its wires on. The base's
channel leaves room for **30 mm of slack** `[assumed]` where the wires pass into the post, unless T-0332 has made the post stay put.

## Amendment (R-20261223-0414-reviewer, 2026-12-23)

T-0332 (#425) merged: the post stays put when a column is added; only the strut moves, 27 mm. The 30 mm of slack `[assumed]` is still wanted, drawn up
the post's channel from its foot (finding T-0332, Impacts: elec).

## Amendment (R-20261223-1042-reviewer, 2026-12-23)

- [ ] From T-0172 (#446): the channel also takes what T-0362 chooses for joining the post's wires to the base's contact, plug included, and it can be
      joined by hand with the base already on the wall and the post going on last.

## Amendment (R-20261223-1316-reviewer, 2026-12-23)

- [ ] From T-0289 (#450): two runs in each base, 3.0 × 1.5 mm for two wires: the floor groove at x0 + 210, and up the rear wall to the post's front
      channel on the seam (ICD-02 section 6, channel table). Once drawn, `cable_runs.py` `CHANNELS` reads their widths from `bin_shell.py`.
- The comments at `CH_WIRES` and `frame_channels()` in `bin_shell.py` still say three wires in the post; it is two, and the drawn 4.2 mm stays.
- Worth weighing while that file is open: a pocket in the strut over y 20 to 45 would let a lid reed's joint be sleeved instead of taped.

## Amendment (R-20261223-1808-reviewer, 2026-12-23)

- [ ] From T-0362 (#470): the post's foot gets the plug's pocket, 8.0 × 4.0 × 55.0 mm, as ICD-02 section 6 "The plug's room" gives it, with the printed
      finger across its front and the lip behind; nothing stands in front of y 241 (the mast). The finding shows the 20 mm foot still stands
      and prints on its left face with 8 mm cut from it. The plug's mated size is `[assumed]` until T-0331's bench step reads it.
- The 30 mm of slack of the out wire now lies folded in that pocket. Once drawn, `cable_runs.py` `PLUG_ROOM` reads its size from `bin_shell.py`.

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0385 (#497) renumbered the assembly guide once more: chapter 1 (sensor wires and joint contacts, at the bench) is new, chapter 0 stays, and T-0378's chapters 1 to 20
are 2 to 21 (a step keeps its own number, 17.5 is 18.5); table in `lanes/docs/findings/T-0385.md`. Its `OPEN`s that wait for this task: after step 2.9 (the wires' way in
the bases, W15 too), in chapter 19 (the pocket) and after step 20.11 (stowing the plug). The spare wire to take in: BL about 330 mm, BR about 280 (finding T-0385).

## Amendment (R-20261224-1021-reviewer, 2026-12-24)

From T-0400 (merged, #512; `lanes/elec/findings/T-0400.md`):

- [ ] The base's floor groove ends at y 82, not at the contact (y 67): the lead's joints and their sleeves lie in front of it (ICD-02 section 6). BL and BR leave about 80 mm each to stow.

## Amendment (T-0461, 2026-12-26)

T-0461 (#598) put two chapters into the assembly guide, 9 (the board's firmware) and 10 (the Pi's first start), so its chapters 9 to 24 are now **11 to 26**; a step keeps
its own number (14.4 is 16.4); table in `lanes/docs/findings/T-0461.md`. Any number above follows an older numbering.

## Amendment (R-20261226-1835-reviewer, 2026-12-26)

From T-0331 (#625): B-006 now measures the plug (step 3.12, Part B) and tries the first joint frame (steps 4.5 to 4.7, Part C). **This task waits only on
B-006 Part A** (the two bases, nothing bought). Part B needs the one order, which itself waits for this drawing (OP-3), and Part C needs the frame this
task draws. So draw the pocket at ICD-02's `[assumed]` size unless step 3.12's figures are already in hand; if the plug then measures larger, the pocket is
corrected before any frame is printed, as the page says.

## Amendment (T-0476, 2026-12-27)

T-0476 (#637) moved the assembly guide's photo station before the upper level, because the input/output bin closes it from above: **the photo station is chapter 20 (was 21), the upper
level chapter 21 (was 20; 20.11 is 21.11)**, and seven steps came in at the head of chapter 18, so its steps 18.1 to 18.5 are 18.8 to 18.12. All other chapters keep their numbers. Step 20.11 above is 21.11.

Note by R-20261227-0530-synthesizer (2026-12-27), from the review note of T-0363 (#641): as drawn, the post stands on the plug's lead in user manual step 13.2 until the pocket is drawn; the manual's `OPEN`s at chapters 13 and 16 wait for this task.

## Amendment (R-20261230-1704-synthesizer, 2026-12-30)

**This task no longer waits on B-006 Part A (`needs: none`, P2; a judgment call of the synthesizer in `human/calls/CALLS.md`).** It consumes no reading of Part A: it waited only so that a pair of bases Tyler might print would not go stale. Both bases changed on 2026-12-30 (T-0541, T-0552, T-0562) and change again with T-0561, no result is in hand, and every page already says a base printed now serves Part A and not the machine. Meanwhile this drawing is the last piece OP-3 waits for, so the one order was waiting on a print, which ADR-0014 rules out. Draw the channels and the plug's pocket now, at ICD-02's `[assumed]` sizes; say in the finding whether a base printed before this change still serves Part A (it should: Part A reads the joint, the rack and the latch). If B-006 later leads to a base redraw, that is rework like any other bench result. Merge `main` first: T-0561 edits the same bases. The guide's three `OPEN`s this settles (after steps 2.9 and 21.11, and in chapter 19) are a docs task for the reviewer to make, and T-0570 then waits for it.
