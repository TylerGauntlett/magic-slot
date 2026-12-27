---
id: T-0439
title: Keep a playground session across a reload
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0437]
needs: none
outputs: [demo/play/play.js, demo/play/worker.mjs, demo/play/vm.py, demo/tests/test_play_in_browser.py, lanes/demo/findings/T-0439.md]
claimed_by: R-20261227-2154-worker-T-0439
---

## Goal

Closing the tab does not empty the machine: the catalog and the piles are kept in the browser and the next visit starts on them, as the Pi starts on its folder. A button starts over.

## Context

- T-0437's way of loading a starting state; `Twin.power_loss` and the service's recovery from its journal (`software/service/STATE_MACHINE.md` section 7): a tab closed in mid-move is a power cut
- ADR-0030, "Not decided here"

## Acceptance criteria

- [ ] After a reload the app shows the same counts and the picture the same piles (browser test). A tab closed while a card was in the air comes back as the service recovers it, or the finding says what it does instead and why.
- [ ] "Start over" gives a new machine. Storage that is full or refused leaves the page working without it.
- [ ] `demo/build.py --check` and `pytest demo/tests` pass in the `demo` workflow, the playground's two test files included.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Sharing a session between two browsers.

Created by R-20261224-1913-human-assist (2026-12-24) on Tyler's word in chat ("create these"), after ADR-0030 (#539).

## Amendment (R-20261225-0611-reviewer, 2026-12-25)

- **T-0437 has merged (#554).** `VM.saved()` and `VM.restore()` in `demo/play/vm.py` are the save and the load this task needs, but `saved()` refuses a machine that is not at rest (a card held or lost, a tray out, a job running). The tab closed
  in mid-move is still yours. The page's question "Which machine?" and `?start=` (`demo/play/play.js`) are where "go on with yours" and "Start over" belong.
