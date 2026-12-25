---
id: T-0445
title: Draw both cable chains as bought and raise the mast loop's foot to the bought chain's pitch
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0422, T-0423]
needs: none
outputs: [cad/bought/drag_chain.py, cad/parts/retriever_envelope.py, cad/parts/mast_loop_foot.py, lanes/mech/base_layout.py, docs/interfaces/ICD-02-electrical.md, lanes/cad/findings/T-0445.md]
claimed_by: R-20261225-0205-worker-T-0445
---

## Goal

The drawing holds the two chains the one order buys. Today it draws others: the mast chain's links are 15 mm long in the drawing and 16.7 mm on the seller's page, so the printed foot (P-035) does not fit the chain it holds.

## Context

- `lanes/bom/findings/T-0423.md` ("Does the drawing still take them?", Impacts: cad, mech); `CHAINS` in `cad/bought/drag_chain.py` (`bought` beside the drawn sizes)
- `lanes/elec/findings/T-0422.md` and ICD-02 section 4, "What goes into the 7 × 7 mm chain": the tube and ten wires fill it to 62 %, with 5 % play where a chain maker asks 10 %
- `ML_*` in `cad/parts/retriever_envelope.py`, `TIE_Z` in `mast_loop_foot.py`, `cad/tests/test_loops.py`; `CHAIN_H` and the loop's room in `lanes/mech/base_layout.py`

## Acceptance criteria

- [ ] First, one decision: keep the 7 × 7 mm chain, or take one 7 mm high and 10 mm or more wide inside from the same maker, now that its foot is redrawn anyway. The finding gives the play round the bundle, the price read on the seller's page
      and what else would have to move. If the chain changes, S-083 and the order page change in the same pull request.
- [ ] Both chains are drawn at the bought outside and pitch; `bought` and the drawn figures are one set again. The mast loop's foot, its tie windows and the tongue follow, and the lift runs from its lowest to its home switch with the bend clear of the end cap.
- [ ] The track chain at 15 × 17.4 mm passes the deck's slots with its ties, the loop arm and the standing walls at two, three and four columns; `base_layout.py`'s height and room for it follow, and a row that gets less air than it asks for is explained.
- [ ] ICD-02 section 4 and `cable_runs.py` give the ends and lengths as drawn. If a cut length of `W11` to `W14` or the reach motor's lead changes, the finding says so for T-0424.
- [ ] `cad`, `demo`, `elec cables`, `sim twin`, `bom` and `board` are green; support rows and print notes follow.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- What holds the cables between the chains (T-0443, after this one); the guide's steps (T-0424).

Created by R-20261225-0027-reviewer (2026-12-24) from review of T-0423 (#541).
