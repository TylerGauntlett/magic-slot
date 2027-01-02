---
id: T-0599
title: Draw a coupon of three rack teeth and a bench step that hangs weights from one, so the tooth can be tried before the pinion is ordered
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0592]
needs: none
outputs: [cad/coupons/, human/bench/B-003-tolerance-coupon.md, lanes/cad/findings/T-0599.md]
claimed_by: R-20270102-0714-worker-T-0599
---

## Goal

By calculation the printed rack's tooth is just over its limit for a jam's steady push (10.7 of 10 MPa) and for one blow (43 of 40) `[derived from assumed]` (T-0592). B-006 step 4.12 tries it only on the first build, when the pinion S-044 has been bought. A small print with nothing to buy can answer these two rows earlier. It cannot answer the third, a thousand blows.

## Context

- `lanes/mech/findings/T-0592.md` (proposed next tasks: about 3.4 kg is the steady push, 14 kg the worst blow); block "T-0515" of `lanes/mech/section_check.py`; `cad/parts/_rack.py`
- `cad/coupons/` and the bench page that prints them, `human/bench/B-003-*.md` (if another page fits better, say why); `lanes/qa/thresholds.md`, TH-J2t

## Acceptance criteria

- [ ] A coupon with three teeth built from `_rack.py`'s own numbers, printed lying as the base prints, with a way to hold it and to load one tooth at its tip over 10 mm of its width, as the pinion does. It fits the A1 and a test holds its teeth to the rack's.
- [ ] A bench step says how to hang the weights with things found at home, how long each stays, what to look for, and stays safe if the tooth breaks. The weights are computed from `section_check.py`, not copied.
- [ ] A threshold with its source, and what each outcome means: which result asks for a coarser tooth and another pinion before the order, and that a pass says nothing about a thousand blows. A weight that hangs is not a blow: the step says what it stands for.
- [ ] `cad`, `demo`, `release checks`, `board` pass where they start. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing the rack or the pinion. TH-J2t stays as it is.

Created by R-20270101-0058-reviewer (2027-01-01) from the review of T-0592 (#840). It holds nothing at the order point.
