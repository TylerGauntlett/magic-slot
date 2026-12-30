---
id: T-0554
title: Sweep the bought parts at their real shapes in CI, not as the boxes their seats keep
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0536, T-0552]
needs: none
outputs: [simulation/blueprint/, demo/, .github/workflows/demo.yml, lanes/sim/findings/T-0554.md]
claimed_by: R-20261230-1158-worker-T-0554
---

## Goal

OP-6 reads "the full clearance sweep passes, bought parts included", and `collide` passes with 93 bought parts as obstacles. But it sweeps each bought part as the box cad keeps for it. T-0535 drew seven of them from their makers' drawings and found one larger than its box: the lights regulator is 58.4 mm deep over its rail feet where its seat takes 54.5 (T-0552). T-0535's worker set the real shapes against cad's solids and every move once, by a script that was not committed. After this task CI does that on every pull request that changes a bought part's model, its place or a drawn part near it, so a bought part that does not fit turns a check red before the order, not at the first build.

## Context

- `lanes/demo/findings/T-0535.md`, "What was checked" (line found with `grep -n 'not committed'`) and its calls C-2514 to C-2518; `lanes/demo/findings/T-0536.md` for the six air parts.
- `cad/bought/` (the models; several bodies a part), `demo/components.json` (where each stands), `simulation/blueprint/collide.py` and `NOT_SWEPT`, `demo/build.py --check`.
- `collide` has 20 min and `cad / build` runs at 20 to 26 of 35: say what the new sweep costs and put it where it has room. A model's heights that no page gives (the control board's connectors, the DC jack's body) are `[assumed]`: a pass on them is a pass on assumed shapes; say so in the output.
- Wires, ties and tubes stay outside every sweep (ICD-02 section 7); this task does not add them.

## Acceptance criteria

- [ ] A check in CI sets every model in `cad/bought/` at its place against cad's solids, standing and through every move the sweep makes, and fails on an interference that is not listed with an owner and a reason; planted faults (a model grown by 2 mm, a model moved into a wall) turn it red.
- [ ] The regulator's old misfit is reproduced on the commit before T-0552 (in the finding, from one run) and absent after it.
- [ ] A bought part still drawn as a box, or a model with an `[assumed]` outer size, is named in the check's output, so OP-6's line can say on what it rests.
- [ ] `meta/order_point.py`'s OP-6 line is left alone or changed in one line with its test (`--test`); if it should read the new check, that is proposed to sys in the finding, not done here.
- [ ] `demo`, `board` and the checks of the files changed pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Redrawing a seat that turns out too small: a cad task each, proposed in the finding. The way out of column 2's bins (`bins_out.py`, T-0513) stays in `elec cables`.

Created by R-20261230-0641-synthesizer (2026-12-30) from the review note of T-0535 (#772).
