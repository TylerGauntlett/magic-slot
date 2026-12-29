---
id: T-0509
title: Say whether the top guide rail stays up with both struts beside one column off, and whether tape is enough to hold the posts
lane: mech
phase: F1
status: review
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/rail_open.py, lanes/mech/findings/T-0509.md]
claimed_by: R-20261229-1941-worker-T-0509
---

## Goal

The user manual's new chapter 19 opens column 2 with its cards in it. With that column open, both posts beside it stand without their struts, and step 19.8 tapes them to the lids beside them.
Nothing has worked out whether the top guide rail stays up in that state. Answer it before B-006's joint frame is printed, so the bench can try the answer.

## Context

- `lanes/docs/findings/T-0462.md`: Impacts (`mech`) and Proposed next tasks; `release/guide/USER_MANUAL.md` chapter 19, step 19.8
- ADR-0026 and ADR-0027 by section (the top rail's pieces, the joint frames, the struts); `cad/parts/` for the frame, the posts and the rail's sockets; `lanes/mech/section_check.py` for the form of a load row
- `human/bench/B-006-base-joint.md` Part B (the two-piece joint frame; "Print no joint frame before Part B's step 3.12")

## Acceptance criteria

- [ ] A script in `lanes/mech/` (run by `cad.yml`) works out what holds the rail's pieces and the two posts with both struts beside one column off: the lift tower's socket, the lids beside it, the rail's own joints. It gives the load on each and the margin, with the mast parked as chapter 19 leaves it and with the cart elsewhere. Inputs carry evidence tags.
- [ ] The finding says plainly: the rail stays up or it does not; tape is enough or it is not; and what the manual should ask for instead if not (a prop, an order of steps, a part).
- [ ] If the answer changes a step of chapter 19, the step is corrected in the same pull request (`check_guides.py` and `guide pages` pass). If it needs a drawn part, that is a proposed cad task, not drawn here.
- [ ] B-006 Part B gains one step that tries it on the printed frame, with a pass mark and what a miss changes (`thresholds.md` row; C-2118's rule: the pull request edits the page and the row itself).
- [ ] ADR-0016 Amendment 3 C7 item 8 says a dry coat of thread locker, as the guide does since T-0477 (one sentence; from `lanes/mech/INBOX.md`).
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- How column 1 is opened. The way out of the bins as a CI check (proposed for sim).

Created by R-20261229-0122-synthesizer (2026-12-29) from the review of T-0462 (#706).
