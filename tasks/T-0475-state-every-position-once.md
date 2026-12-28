---
id: T-0475
title: State every position once, so the order point's line OP-5 can be met, or say what the line should read
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [demo/, meta/order_point.py, lanes/demo/findings/T-0475.md]
claimed_by: R-20261228-2031-worker-T-0475
---

## Goal

OP-5 of ADR-0023 is met when `stated_twice` in `demo/blueprint.json` is empty. It has 29 entries (track_rail, top_guide_rail, track_motor, track_cart, mast …), has had since before 2026-12-24, and no task holds it: the `order point` job at 606bfbf1 (run 51983566354) reads 7 lines met and OP-5 among the five that are not. Each entry is a part whose place is given both by cad's manifest and by `demo/components.json`. Either the second statement goes, or the finding shows that what is left is not a second statement and the line is read accordingly.

## Context

- ADR-0023, the OP-5 row and Amendment 1 (how OP-6, OP-8 and OP-10 are read): grep `OP-5`, read those rows only
- `demo/blueprint.json` `stated_twice`; `demo/build.py` near lines 597 to 630 (how the pairs are made and checked) and 1239 to 1270; `demo/README.md` lines 95 to 105; `demo/cad_positions.json` and `demo/cad_sync.py` (T-0110: bought parts take their place from cad)
- `meta/order_point.py`, the OP-5 check; T-0452's finding for how an order-point line was re-read by amendment, with its test
- Earlier work: T-0110, T-0134, T-0197 (grep their findings for "stated")
- The page must not change what it shows: `demo`'s tests and `collide` are the proof. `demo/components.json` is also edited by T-0444: merge `main` first

## Acceptance criteria

- [ ] The finding lists the 29 entries by kind: a place typed twice (two numbers that can disagree), or a component that only *names* cad's instance and takes its place from it (one number).
- [ ] Every place typed twice is typed once after this task: the component reads cad's place, and a test fails when a component in the list carries a position of its own.
- [ ] If entries of the second kind remain, OP-5 is read as "no position typed twice" by a dated amendment to ADR-0023 (a draft in the finding if the task does not own the ADR's wording), with `order_point.py` and its test changed to match: a judgment call with its alternative. If none remain, `stated_twice` is empty.
- [ ] `python3 meta/order_point.py` reads OP-5 as met, or the finding says exactly what is still held against it and proposes the task.
- [ ] `demo`, `collide` and `board` are green in CI. Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Redrawing any part. The playground.

Created by R-20261226-1734-synthesizer (2026-12-26): the `order point` job this run started names OP-5 as not met and no task held it (C-2152).
