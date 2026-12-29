---
id: T-0493
title: Let the twin's held card hang where it was picked, as the stall study's rule does
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0492]
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0493.md]
claimed_by: R-20261229-0324-worker-T-0493
---

## Goal

In the twin a held card is carried as if it sat centred under the cup wherever the head was when it picked. T-0420's study used a truer
rule (`card` in `simulation/e2e/stall_study.py`): a card picked with the cart off its place hangs off by that much, and lands off by
it. The rule belongs in the twin itself, so every suite sees it. It changes which seeded runs jam, which is why it has its own pull request.

## Context

- `lanes/sim/findings/T-0420.md`, "Proposed next tasks", third line; `simulation/e2e/stall_study.py`, rule `card`
- `simulation/twin/`: `Twin._rise_takes` and `Twin._landing`
- ICD-01 section 4 (the placing budget, ±0.75 mm) and `lanes/qa/thresholds.md` TH-P16 (how far a held card may hang; a different quantity: do not mix them)
- T-0492 first: it may change the same touch model, and its seeded case must stay reproducible

## Acceptance criteria

- [ ] `Twin._rise_takes` records where the card was against the cup when it left the pile, and `Twin._landing` puts it down with that offset; a test in `simulation/twin` holds both with a cart deliberately off by a stated amount.
- [ ] With no build error and no stall the offset is zero and every existing test of `sim twin` passes unchanged; the finding lists each seeded scenario in `simulation/e2e` whose course changed and says why the new course is right.
- [ ] `stall_study.py` uses the twin's rule instead of its own copy, and the finding says whether its tables moved (they cannot be rerun by CI: give the command and the new figures, `[computed from assumed]`).
- [ ] `sim twin`, `sim e2e` and `sim-klipper` pass on the pull request; if `demo/play` runs the same twin, `demo`'s `build` passes too.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- A bowed or curled card (contact physics: the bench decides).
- Changing any pass mark.

Created by R-20261228-0458-synthesizer (2026-12-28) from the review note of T-0420 (#672).
