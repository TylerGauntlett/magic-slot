---
id: T-0501
title: Take a column off in the playground, and name each calibration there as the app does
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [demo/play/, demo/tests/, lanes/demo/findings/T-0501.md]
claimed_by: R-20261229-0840-worker-T-0501
---

## Goal

In the playground a visitor can add a column (T-0440) and can start "Empty a column" in the app, but can then only answer "Leave it on". After this task the column comes off, the wall is
counted again, and the machine goes on with the narrower wall: the whole of R10 in both directions, as Tyler asked of the playground (2026-12-24).

## Context

- `lanes/demo/findings/T-0440.md`, "Proposed next tasks": `Twin.remove_column` and the walk-through's poses played backward would do it
- `demo/play/play.js`, `demo/play/README.md`, `demo/tests/test_play_vm.py`, `test_play_in_browser.py`; a new walk-through test takes the fixture `built` from `demo/tests/conftest.py`
- **The page is at 2.93 MB of the 3 MB ADR-0026 allows (T-0444): measure first, and add no mesh.** The page keeps a visitor's machine over a reload (T-0439)
- `play.js` says "Calibrating" for every calibration; the app says "Calibrating the wall" or "Calibrating the camera" since T-0491

## Acceptance criteria

- [ ] After "Empty a column" has emptied the last column, the visitor can take it off with a person's steps shown as for adding one; catalog and twin agree afterwards; a reload comes back on the
      narrower wall. The starter's two columns cannot be taken off, and the page says why.
- [ ] Adding it again works in the same session. Tests in `test_play_vm.py` and one in the browser.
- [ ] The playground's words for a calibration are the app's.
- [ ] The finding gives the page's size before and after. `demo/play/README.md` lists what is still not real.
- [ ] `demo` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- A fourth column (cad's manifest is three wide). A column taken out of the middle.

Created by R-20261228-1511-synthesizer (2026-12-28) from the review notes of T-0440 (#684) and T-0491 (#690).
