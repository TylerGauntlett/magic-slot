---
id: T-0586
title: Make the air tube's bow at the pick head softer, or show that it may stay, before the head is ordered and printed
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0558, T-0563]
needs: none
outputs: [cad/parts/pick_head.py, cad/parts/_head_tube.py, lanes/cad/findings/T-0586.md]
claimed_by: R-20261231-1439-worker-T-0586
---

## Goal

Since T-0558 the tube has a drawn way from the fitting to the beam, and its free bow pushes the plunger down: about 0.7 N at the switch's trip and 2.1 N at the hard stop, on top of the plunger's own 0.75 N at the trip `[derived from assumed]`. B-002 allows 0.3 to 0.8 N at the trip and at most 150 g at full travel. Half a millimetre of tube changes the push by 0.3 N. After this task the head has a tube that hardly pushes, or the finding shows that no cheap change does better.

## Context

- `lanes/cad/findings/T-0558.md`, Result, "How the push depends on the free length" and Judgment calls; `push_n()`, `bow()`, `check_bow()`, `check_wall()` in `cad/parts/_head_tube.py`
- `human/bench/B-002-pick-rig.md`: TH-P10 and "Head geometry", the row "Push on the stack when the switch trips"
- `lanes/demo/findings/T-0563.md`: the round fitting the head really gets. An elbow (SMC KQ2L, M5, 4 mm) is not looked up: size, price and stock need a page

## Acceptance criteria

- [ ] At least three ways are compared by `push_n()` at rest, at the trip and at the hard stop, with the push for 0.5 mm more and less of tube: the bow as drawn, an elbow fitting, and one that buys nothing (another place or height of the guide, a longer free length).
- [ ] The chosen one is drawn and holds every check of `_head_tube.py` (bend, air in the pockets, root, loop). If the bow stays as drawn, the finding says what it costs and which reading of B-002 would overturn it.
- [ ] A bought part that changes is a proposed register row with `[verified: <url>, <date>]` for bom, and the order page is not marked approved.
- [ ] `demo/components.json` and `release/print/print-plan.md` follow. `cad`, `demo`, `release checks`, `board` pass.
- [ ] Finding with evidence tags, Impacts (say what elec, docs and qa must take over), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guide's text (T-0588), the tube's cut length (T-0587), B-002's page (T-0589).

Created by R-20261231-0807-reviewer (2026-12-31) from the review of T-0558 (#823). It may change three printed pieces and an order row, so T-0572 waits for it.
