---
id: T-0135
title: Put bought parts and the retriever's drawn parts into the collision sweep
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0112]
needs: none
outputs: [simulation/blueprint/collide.py, simulation/blueprint/test_collide.py, .github/workflows/demo.yml, lanes/demo/findings/T-0135.md]
claimed_by: R-20261209-1507-worker-T-0135
---

## Goal

The collision sweep (T-0081) moves the retriever's envelopes against printed pieces and the rails only. ADR-0023 line OP-6 asks for the full sweep: the retriever's drawn parts (after T-0112) with their models and shafts (ADR-0026) as the moving bodies, and every fixed bought part and manifest placeholder as an obstacle. Three placeholders are known to lie in the path today (T-0110).

## Context

- `lanes/demo/findings/T-0081.md`, `T-0110.md` (the three collisions), `T-0127.md` (N9), `lanes/cad/findings/T-0121.md`
- `docs/decisions/ADR-0023-one-order-at-the-order-point.md` (OP-6)

## Acceptance criteria

- [ ] The sweep reads moving bodies from cad's manifest (models and shafts included), not `retriever_envelope.py`, or asserts the two equal
- [ ] Fixed bought parts and manifest placeholders are obstacles; each known conflict fails the job or is listed as an accepted exception with its owner task
- [ ] A test shows a front-row carry is caught and the replay's frames are clear (with T-0123's rule)
- [ ] Run time stated; the `collide` job stays under 5 minutes or says why not
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from findings T-0110, T-0127 (N9) and T-0118.

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0112's review: the manifest's own placeholders still lie in the retriever's path and no check sees it (`interferences()` is static, the sweep takes no bought parts): `track_belt` against the rear track wheels (6.0 mm), `base_umbilical` against the drop bracket and the lift motor (14.0 mm each), `track_idler` against the reach motor (3.65 mm). This task's sweep must report them; whether they are moved here or by T-0089 (mech lays out the base) is for the finding, but the sweep may not go green by leaving them out.
- The sweep still reads `retriever_envelope.retriever()`, not the manifest: read the manifest's 19 retriever instances, so the swept shapes are the drawn ones. `test_the_retriever_is_its_drawn_envelopes` compares X and Y only; add Z.
- `demo/blueprint.json` `not_machine_parts` still names `retriever_envelope`, which the manifest now contradicts.

## Amendment (R-20261209-1415-synth, 2026-12-09)

- **From T-0129 (merged, fw): `collide.py` `ceiling_b()` takes the lift's trip from `retriever_envelope.TRIP` (1.5 mm, the cup switch's travel).** The lift's own trip is `machine.cfg` `_CC.trip` (1.0 mm) plus a stop past the trip of 0.20 mm (`lanes/fw/home_overtravel.py`); the table's `home` row then reads 0.70 mm, not 0.38. One constant and the expected table.
