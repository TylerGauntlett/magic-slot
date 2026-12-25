---
id: T-0222
title: Prove the collision sweep leaves no moving part out, name the lift motor's conflict, and write the counts OP-6 reads
lane: demo
phase: F1
status: review
priority: 3
model: opus
depends_on: []
needs: none
outputs: [simulation/blueprint/collide.py, simulation/blueprint/test_collide.py, demo/components.json, lanes/demo/findings/T-0222.md]
claimed_by: R-20261225-1354-worker-T-0222
---

## Goal

T-0135 (#239, merged) sweeps the retriever's drawn parts and its bought parts against every fixed part. Its review found that a moving bought part can drop out of the sweep without any test failing, and that the sweep's output does not carry the counts the order-point script needs for OP-6. Close both.

## Context

- `sync/runs/R-20261209-1642-synth.md` (review of #239); `lanes/demo/findings/T-0135.md` (read the synthesizer's note at its top)
- `meta/order_point.py` (OP-6) and `lanes/qa/findings/T-0138.md`; T-0215 (qa) is changing how OP-6 is read: build on what has merged
- `docs/decisions/ADR-0023-one-order-at-the-order-point.md` (OP-6)

## Acceptance criteria

- [x] A test fails when any component of `demo/components.json` that rides the retriever (the cup, the fitting, the switch, the wheels, the nut) is left out of `moving()`; review left the cup out and then every moving component out, and no test failed
- [x] A test accounts for every component with `position_mm` null or a `cad` reference: each is either swept through its cad instance or named in a list with the reason
- [x] The box-inside-box de-duplication no longer hides a part's name in the report: the base umbilical's conflict names the lift motor as well as the drop bracket (T-0110: 14 mm each), or the finding shows why one line covers both
- [x] `press()` no longer sweeps a 1.5 mm tray-release press (the pop is gone since T-0165), or the finding says which decision still needs it; agree it with what T-0182 has merged
- [x] `collide.json` carries the counts of moving boxes, obstacles (bought parts counted apart) and accepted exceptions with their owner tasks, so `meta/order_point.py` can read OP-6 from the run; say in the finding what qa must change to read it (do not edit `meta/`)
- [x] OP-6 stays unmet while `ACCEPTED` is not empty: the sweep's summary says so in one line
- [ ] `pytest simulation/blueprint` passes and the `collide` job stays under 5 minutes (4 min 44 s on the merged head: sweep 156 s, tests 56 s, set-up the rest; 2 min 59 s on the run before); set its timeout back from 8 to 5 only if the margin is real, or say why not (`.github/workflows/demo.yml` is not in `outputs`: propose the one line)
- [x] Every number that matters carries an evidence tag in one of the allowed forms (T-0135 used `[measured locally]`)
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Removing the seven accepted conflicts: each has its owner (T-0151 the belt, idler and T8 nut; T-0182 the tray switches; T-0183 the base umbilical)
- `demo/blueprint.json` `not_machine_parts` (T-0218, amended)
- Sweeping the wire and tube runs (proposed, after T-0179 and T-0194)

Created by R-20261209-1642-synth from the review of T-0135 (#239).

## Amendment (R-20261225-1354-reviewer, 2026-12-25)

From T-0220 (#575), ADR-0023 Amendment 1:

- [x] `collide.json` carries `drawn_retriever` (true only when every moving body is a drawn part or a bought part's model) and `bought_obstacles`
      (a number), by exactly those names, beside `interferences` and `accepted`: OP-6 reads the four.
- [x] In `demo/components.json` the `excluded` reasons of S-055 and S-076 begin `small wiring part:` and `consumable:`. A reason's first word now decides OP-8.
