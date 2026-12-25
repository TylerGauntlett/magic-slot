---
id: T-0441
title: Serve what the app's screens ask for and cannot get: confirming a review, correcting a card, the two exports
lane: app
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/service/api.py, software/app/web/app.js, software/service/test_serve.py, lanes/app/findings/T-0441.md]
claimed_by: R-20261225-0150-worker-T-0441
---

## Goal

The app (`software/app/web`, ADR-0030) says "not in the service yet" on Review, on a copy's correction and where the exports would be. Their routes are in ICD-04 and `openapi.yaml` and not in `api.py`.

## Context

- `software/app/web/app.js` (`review`, `copies`, `more`), `software/app/wireframes.html` screens 6 and 8 and "Correcting a card"
- ICD-04: `POST /review`, `POST /cards/{card_id}/identity`, `GET /export/moxfield.csv`, `GET /export/decklist.txt`; open tasks that touch them (T-0302, T-0383, T-0384, T-0398, T-0425): take over, depend on, or leave what they hold, and say which in the finding
- `demo/play/vm.py`: the service must keep running on one thread; `demo/tests/test_play_vm.py` fails otherwise

## Acceptance criteria

- [x] Each route this task builds answers as ICD-04 says, with tests in `software/service`; the app's screen for it works against it and loses its "not yet" line. A route left to another task keeps the line, naming nothing the visitor cannot use.
- [x] The playground's browser test confirms one review or corrects one card through the app, if T-0436 has given it a card to review (it has: the stand-ins the test runs on hold eight names printed twice, set `PLAY2`); else a test on `serve.py --hardware twin --stand-in-cards`, whose stand-ins have reprints.
- [x] `pytest software` and the `service` workflow pass; ICD-04 and `openapi.yaml` change together if they change.
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Photos (ICD-04 2f) and the screen's dim time.

Created by R-20261224-1913-human-assist (2026-12-24) on Tyler's word in chat ("create these"), after ADR-0030 (#539).
