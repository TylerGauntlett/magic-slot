---
id: T-0301
title: Write what four merges left for the guides: a decklist brings any printing, the stop tab's setting step, the first-power check and the 0.15 mm feeler
lane: docs
phase: F1
status: review
priority: 3
model: opus
depends_on: []
needs: none
outputs: [release/guide/USER_MANUAL.md, release/guide/ASSEMBLY.md, release/guide/SETUP.md, release/guide/STYLE.md, human/orders/order-03-one-order.md, lanes/docs/findings/T-0301.md]
claimed_by: R-20261224-1047-worker-T-0301
---

## Goal

Four merged tasks left one line each for the guides. The Retrieve page must say a pasted decklist brings any printing
of a named card (ICD-04 2e, T-0261). The assembly guide carries the stop tab's setting as an `OPEN`; the part is drawn
now: `bin_tower_stop`, two M3 × 8, loosen, lower onto the 1.0 mm feeler until the switch trips, tighten (T-0253). The
assembly guide has no first-power check (T-0267). The 0.15 mm feeler is on the order page's bench list only; the
guide's tool table should carry it where a step uses it (T-0266).

## Context

- `lanes/docs/INBOX.md`, the lines from T-0261, T-0253, T-0266 and T-0267; the findings they name, "Impacts" only.
- "Add a column" can say the count takes about a minute and a half at four columns and that the check is tried twice
  (inbox, from T-0229 and T-0265) if T-0162 has not written it.
- T-0296 and T-0292 also edit `ASSEMBLY.md`; merge `main` first and do not rewrite their steps.

## Acceptance criteria

- [x] `USER_MANUAL.md`'s Retrieve page says what a pasted decklist brings, in ICD-04 2e's terms, with one example.
- [x] `ASSEMBLY.md` has the stop tab's step with its Check and If not, naming `bin_tower_stop` and its screws; the `OPEN` goes.
- [x] `ASSEMBLY.md` has a first-power check before the covers go on (what lights, what to measure with the multimeter,
      what to do if not), each figure tagged from ICD-02.
- [x] The tool table lists the 0.15 mm feeler against the step that uses it, or the finding says no assembly step does.
- [x] `check_guides.py`, `release checks` and `guide pages` pass; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The top rail steps (T-0296); the bridge, mast and mount steps (T-0292); the setup guide's chapters 2 to 4 (T-0162).

Created by R-20261214-1504-synth (2026-12-14).

## Amendment (R-20261222-0802-reviewer, 2026-12-22)

- [x] **From T-0278 (#374):** `ASSEMBLY.md` gives the print settings beside the parts table and links `lanes/qa/supports.md` for the
      pieces that need supports; its `OPEN` on supports goes. Text to start from: finding T-0278, "Proposed next tasks", [docs].
      Material per piece belongs to the OP-9 print plan; do not invent it.

## Amendment (R-20261222-1508-reviewer, 2026-12-22)

- [x] **From T-0311 (#379):** the two decks are plates of their own now. `ASSEMBLY.md`'s parts table gains `bin_deck_pi` and
      `bin_deck_board` (one each) and its Pi base and board base rows lose the deck and the Pi's posts. Chapter 3 gains the step:
      lay the track loop in its lane, set each deck on its wall and posts, drive three M3 x 8 screws (F-006). Check that the deck does
      not press on the chain (1 mm of air). Say when the Pi goes on: its front left deck screw sits in front of the Pi, and whether a
      driver reaches it with the Pi in place is not known. Source: `lanes/cad/findings/T-0311.md`, "Impacts", docs.

## Amendment (R-20261223-0219-reviewer, 2026-12-23)

- [x] **From T-0324 (#418):** `USER_MANUAL.md` has an entry for "No card data on this machine" (cards can be brought out, none can be read; run the
      install again with the network connected, then restart) and one for "The guide pages are not installed on this machine". Source: ICD-04
      section 1's rows `no_card_data` and `guide_not_installed`.

## Amendment (R-20261223-0506-reviewer, 2026-12-23)

- [x] **From T-0340 (#427):** `USER_MANUAL.md` says what to do when the app says the controller stopped and clearing it does not help, after the
      power went off during a calibration: "Turn the machine off and on, and clear the message if it still shows. You do not need to calibrate
      again." Nothing is typed on the Pi (T-0348 merged, #475). Source: ICD-03 section 3 (c).

## Amendment (R-20261223-0843-reviewer, 2026-12-23)

From T-0352 (merged, #439; `lanes/app/findings/T-0352.md`, Impacts):

- [x] The guides give the app's address as the machine's number or its host name (alone or with `.local`), and say what "Open the app at the
      machine's own address" means.

From T-0342 (merged, #442; `lanes/app/findings/T-0342.md`, Impacts: docs; by R-20261223-0937-reviewer):

- [x] `USER_MANUAL.md` says: take all the cards out of the retrieved tray and push it in; the machine reaches over to look at it by itself, so keep hands out
      once it is shut, and marks the cards as taken out. Take only some and the app asks: "I took them all" or "all back".

## Amendment (R-20261224-0227-reviewer, 2026-12-24)

T-0375 (#487) renumbered the assembly guide: old chapters 6 to 13 are 11 to 18 (a step keeps its own number, 10.5 is 15.5), old 4 and 5 are 4 to 10; table in
`lanes/docs/findings/T-0375.md`. Read every assembly chapter number in this task that way.

## Amendment (R-20261224-0412-reviewer, 2026-12-24)

T-0378 (#493) renumbered the assembly guide again: chapters 0, 4 and 5 are new, and T-0375's chapters 4 to 18 are 6 to 20 (a step keeps its own number, 15.5 is 17.5);
table with all three numberings in `lanes/docs/findings/T-0378.md`. Read every assembly chapter number in this task that way. Chapter 3's deck step (from T-0311) moves to T-0399; the first-power
check stays here.

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0385 (#497) renumbered the assembly guide once more: chapter 1 (sensor wires and joint contacts, at the bench) is new, chapter 0 stays, and T-0378's chapters 1 to 20
are 2 to 21 (a step keeps its own number, 17.5 is 18.5); table in `lanes/docs/findings/T-0385.md`.

## Amendment (R-20261224-1021-reviewer, 2026-12-24)

From T-0399 (merged, #507; `lanes/docs/findings/T-0399.md`):

- The deck step is done (chapter 4). The first-power check stays here.
