---
id: T-0436
title: Real cards in the playground: Scryfall's data for the binder and the index, and its pictures loaded by the visitor's browser
lane: demo
phase: F1
status: claimed
priority: 1
model: fable
depends_on: []
needs: none
outputs: [demo/play/cards.py, demo/play/play.js, demo/play/worker.mjs, demo/tests/test_play_vm.py, lanes/demo/findings/T-0436.md]
claimed_by: R-20261224-2343-worker-T-0436
---

## Goal

The playground's cards are real printings: real names, sets and collector numbers, with reprints, read by the camera from the real pictures. Today they are 216 stand-ins with real names and drawn pictures (`demo/play/cards.py`), so every card is read exactly and Review stays empty.

## Context

- `demo/play/README.md` ("What is not real"), ADR-0030 decision 6; `demo/play/cards.py`, `worker.mjs` (`pictures`), `vm.py` (`master`)
- `.github/workflows/vision-index.yml` and `software/recognition/full_index.py`: CI already reads Scryfall's bulk file and builds an index; ICD-06 section 5 is the index's format
- `software/planner_sim/decks/`: three decklists, each `[verified]`; a first set of real printings can be every printing of their 216 names
- Tyler, 2026-12-24: "Consider things like adding real cards, using real artwork"

## Acceptance criteria

- [ ] Before anything is built: the finding quotes, with `[verified: <url>, <date>]`, what Scryfall's API and image guidelines and Wizards' Fan Content Policy say about showing card images on a free page, and whether Scryfall's image host answers a cross-origin read (the camera needs the pixels, not only an `<img>`). Reach the pages by search.
- [ ] No card picture is stored in this repository or in `demo/dist`: the page loads each from its source as the card is picked. If the guidelines do not plainly allow that, or the pixels cannot be read, the pictures stay drawn, the data still becomes real, and `human/REVIEW.md` says what was found.
- [ ] The binder lists real printings (set and collector number shown), built in CI from the bulk file; the index the service loads is built from the same printings by the recognition's own code. A session with no network to Scryfall still builds, on the stand-ins, and says so.
- [ ] A card with more than one printing in the index is filed `name_only` when the camera cannot tell them apart, and shows in the app's Review: a test in `test_play_vm.py` or the browser test holds one such card.
- [ ] `demo/play/README.md` and ADR-0030 (an amendment) say what is real now.
- [ ] `demo/build.py --check` and `pytest demo/tests` pass in the `demo` workflow, the playground's two test files included.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Photos of physical cards; the full index of every printing in the browser (say in the finding what it would weigh).

Created by R-20261224-1913-human-assist (2026-12-24) on Tyler's word in chat ("create these"), after ADR-0030 (#539).
