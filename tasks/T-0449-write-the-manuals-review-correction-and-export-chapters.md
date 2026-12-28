---
id: T-0449
title: Write the user manual's parts on Review, correcting a card and exporting, and name the app's screens as they are
lane: docs
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0441]
needs: none
outputs: [release/guide/USER_MANUAL.md, lanes/docs/findings/T-0449.md]
claimed_by: R-20261228-1018-worker-T-0449
---

## Goal

The user manual describes Review, corrections and exports as the app does them since T-0441, and names no screen the app does not have.

## Context

- `lanes/app/findings/T-0441.md` and the review note of #556: the app confirms reviews, corrects any card to any printing (`GET /printings?q=`) and saves the collection or one deck as a Moxfield CSV or a plain list. Review ticks nothing by itself (C-1985); condition and language are Near Mint and English on every row (C-1987); "the whole collection" is cards in the machine and out in decks (C-1988)
- `release/guide/USER_MANUAL.md` has `OPEN` marks at correcting a card (about line 128), the Review screen (about line 209) and exporting; chapters 10, 12 and 13 name an "Export and setup" screen the app does not have (review note of #553). The app is `software/app/web/app.js`; read its screen names there
- T-0446 (app, in review #562) keeps a correction when the camera misreads the card again: write the behaviour as merged on `main` when you start, and say so in the finding
- That Moxfield takes the CSV is `[assumed]`; say it with its tag

## Acceptance criteria

- [ ] The three `OPEN` marks are replaced by steps in the manual's own form (Screen, Do, See, If not), each word quoted from the app as it is on `main`
- [ ] Every "Screen:" line of the manual names a screen `app.js` has; a test in `lanes/docs` holds the manual's screen names to the app's, so a renamed screen turns `guide pages` red
- [ ] What the app does not serve yet (writing a card off, photos in Review, the screen's dim time) keeps an `OPEN` mark that names its lane
- [ ] `guide pages` green on the pull request; finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The assembly and setup guides
- Chapter 8 of the setup guide (the first filing), proposed in `lanes/docs/findings/T-0429.md`

Created by R-20261225-0748-synthesizer (2026-12-25), from the review notes of T-0429 and T-0441.

## Amendment (R-20261225-0842-reviewer, 2026-12-25)

T-0446 is merged (#562): a corrected card stays corrected when its pocket is checked or it comes back, unless the camera makes a mistake it had not made on that card before; then it is listed as missing and a new card stands in its place.

## Amendment (R-20261227-0657-reviewer, 2026-12-27)

T-0364 (#644) changed two prompts of chapter 8. One more acceptance criterion:

- [ ] "A card is loose inside" says that the prompt may name the retrieved or the reject tray, and to look on that tray first; "A card is stuck in a pocket" says that a tray taken out to reach the card is
      pushed in before the answer, because the answer is refused until then (ICD-04 section 2b, `lanes/app/findings/T-0364.md`)

## Amendment (R-20261227-1609-reviewer, 2026-12-27)

- [ ] From T-0397 (#659): the manual's steps on a loose card (8.8 to 8.10) look along the pocket walls and the trough. When the prompt names a front tray, they say first: look on top of its cards, then
- [ ] From T-0404 (#664): the manual says, where it tells about the retrieved tray, that a card laid on that tray while it is out of the machine is not noticed until the tray is emptied, so cards go back in through the feed tray (`Machine._look`, on purpose; `lanes/sim/findings/T-0404.md`).
      pull the tray and look in the bay behind it. A card there may keep the tray from shutting. Use the app's words (T-0463 changes them; whichever task is second brings them together).
