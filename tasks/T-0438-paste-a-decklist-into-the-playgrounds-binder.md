---
id: T-0438
title: Paste a decklist into the playground's binder, so the cards fed are a deck the visitor owns
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0436]
needs: none
outputs: [demo/play/play.js, demo/tests/test_play_in_browser.py, lanes/demo/findings/T-0438.md]
claimed_by: R-20261227-1819-worker-T-0438
---

## Goal

A visitor pastes a decklist (Moxfield's export, or plain lines) beside "Cards to pick from" and gets those cards in hand, as many as the list says.

## Context

- `software/service/decklist.py`: the service's own reader of pasted lists; the page should not grow a second one (ask the worker's Python, or say in the finding why not)
- `demo/play/play.js` (`cardsBox`, `hand`); T-0436 gives the names to match against. Since T-0436 a name has several printings, each with set and number (`CARDS.cards`): a line that names a set and number picks that printing, any other the one the binder leads with. The browser tests' whole sessions run on stand-ins (`playground.restock`)

## Acceptance criteria

- [ ] A pasted list puts its cards in the hand; lines that name no card in the binder are listed, not dropped silently.
- [ ] The browser test pastes one of `software/planner_sim/decks/*.txt` and finds 100 cards in the hand.
- [ ] The browser test also confirms one card on the app's Review screen, in the playground (the stand-ins hold eight names printed twice, set `PLAY2`; T-0441 tested it only against `serve.py`, in `software/app/test_app_in_browser.py`, whose steps can be copied).
- [ ] `demo/build.py --check` and `pytest demo/tests` pass in the `demo` workflow, the playground's two test files included.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Reading a deck from Moxfield's site (ADR-0011 is not in the MVP).

Created by R-20261224-1913-human-assist (2026-12-24) on Tyler's word in chat ("create these"), after ADR-0030 (#539).
