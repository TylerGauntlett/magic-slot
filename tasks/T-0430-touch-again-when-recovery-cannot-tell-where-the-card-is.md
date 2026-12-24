---
id: T-0430
title: Touch a pocket again when recovery's one touch lies between two answers
lane: app
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0421]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, software/service/STATE_MACHINE.md, simulation/e2e/test_e2e.py, simulation/e2e/COVERAGE.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0430.md]
claimed_by:
---

## Goal

After a power cut or a firmware shutdown the service finds the card by touching each of its two pockets once. A reading up to 0.15 mm from "nothing changed" is taken for that, though a card makes only 0.305 mm, so two
touches 0.08 mm off in opposite ways leave the catalog with the card where it is not and no pocket in doubt. After this task a reading that lies between two answers is touched again before anything is written.

## Context

- `lanes/sim/findings/T-0421.md` ("The service's fault"): how often, the four ways it goes wrong, and a mend that was tried on a copy
- `software/service/pickplace.py` `_recover_steps` (`near(at_src, h0)`, `there`, `near(at_dst, before)`), `_probe`; `STATE_MACHINE.md` section 7's table
- `simulation/e2e/test_e2e.py` `test_two_touches_a_little_off_do_not_hide_where_a_card_went`: 12 strict expected failures, whose mark this task takes off
- `lanes/qa/thresholds.md` TH-H1 and TH-H2; `simulation/e2e/interrupt_sweep.py`, the sweep that found it (`--noise 0.05` shows it often)

## Acceptance criteria

- [ ] A recovery touch of the source or the destination that is not clearly one of the expected heights is repeated, and what is still not clear puts the pocket in doubt. The limit for "clearly" is `[derived]` in the finding from TH-H1 and TH-H2.
- [ ] The 12 cases of `test_two_touches_a_little_off_do_not_hide_where_a_card_went` pass with the expected-failure mark taken off, and `COVERAGE.md` is generated again.
- [ ] `interrupt_sweep.py --cards 1` at 0.030 and at 0.050 mm: the silent ends before and after are in the finding, with how many more pockets are put in doubt.
- [ ] A tray that is a new seat is still judged by `dst_h` alone (T-0347). A motion error in the added touch starts recovery again as any other.
- [ ] `STATE_MACHINE.md` section 7's table, and ICD-05 3.6's if it says otherwise, say it; `service`, `sim e2e` and `sim pi parity` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Three-sample touches in ordinary work (C-1848).

Created by R-20261224-1915-worker-T-0421 (2026-12-24), as T-0421's criteria ask.
