---
id: T-0535
title: Draw the boards and the power parts on the page as they are, not as boxes
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0524]
needs: none
outputs: [cad/bought/, demo/components.json, lanes/demo/RECORD.md, lanes/demo/findings/T-0535.md]
claimed_by: R-20261230-0207-worker-T-0535
---

## Goal

ADR-0026 (Tyler's O-4) says every bought part is drawn as it is. Seven boards and power parts are still boxes: the Pi, its card, the control board, the lights regulator, the DC jack, the 24 V adapter and the Pi's
supply. After this task the page shows each as a recognisable part: outline, holes and connectors as blocks. It is part of what the order point's OP-7 waits for by hand.

## Context

- `lanes/demo/findings/T-0504.md` (the 13 parts, why no task held them); `lanes/demo/findings/T-0127.md`, the family table's rows 7 and 8 and N5
- ADR-0026, decisions 1 to 6; `demo/README.md`, the `model` key; a model already placed that way (`grep -n '"model"' demo/components.json`)
- T-0524's finding: how many bytes the page has left, and the allowance for one model
- the `url` column of `release/bom/bom.csv`, by row (`grep`), for the pages the sizes come from; the camera, light strips and screen are models already

## Acceptance criteria

- [ ] Each of the seven is drawn from a model whose dimensions carry a tag: `[verified: <url>, <date>]` where a drawing or seller's page gives them, `[assumed]` where none does, with the page looked for named in the finding.
- [ ] Each keeps the place it has now, or the finding says why it moved; no new conflict and no accepted exception in the collision sweep.
- [ ] A part that cannot be modelled within the page's byte allowance is named in the finding with the reason, and stays in the report's section.
- [ ] `lanes/demo/RECORD.md`: the family table, the count of models and "What it does not show yet" say what is true; `demo/README.md` agrees.
- [ ] `cad`, `demo`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The air parts (T-0536). Moving any part's place into cad's manifest. Drawing small components, text or logos on the boards.

Created by R-20261229-1643-reviewer (2026-12-29) from review of T-0504 (#750).
