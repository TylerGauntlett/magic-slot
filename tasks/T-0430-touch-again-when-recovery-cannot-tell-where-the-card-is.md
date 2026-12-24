---
id: T-0430
title: Touch a pocket again when the one touch that decides where a card is lies between two answers
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0421]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, software/service/STATE_MACHINE.md, simulation/e2e/test_e2e.py, simulation/e2e/COVERAGE.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0430.md]
claimed_by: R-20261224-2343-worker-T-0430
---

## Goal

After a power cut or a firmware shutdown the service finds the card by touching each of its two pockets once. A reading up to 0.15 mm from "nothing changed" is taken for that, though a card makes only 0.305 mm, so two
touches 0.08 mm off in opposite ways leave the catalog with the card where it is not and no pocket in doubt. The check of a double at its source (`_confirm_double`) decides by one touch in the same way, with no power cut needed. After this task a reading that lies between two answers is touched again before anything is written.

## Context

- `lanes/sim/findings/T-0421.md` ("The service's fault"): how often, the ways it goes wrong, and a mend that was tried on a copy
- `software/service/pickplace.py` `_recover_steps` (`near(at_src, h0)`, `there`, `near(at_dst, before)`), `_confirm_double`, `_probe`; `STATE_MACHINE.md` section 5 rule 2 and section 7's table
- `simulation/e2e/test_e2e.py` `test_two_touches_a_little_off_do_not_hide_where_a_card_went` and `…_do_not_clear_the_pocket_a_pair_came_from`: 15 strict expected failures, whose marks this task takes off
- `lanes/qa/thresholds.md` TH-H1 and TH-H2; `simulation/e2e/interrupt_sweep.py`, the sweep that found it (`--noise 0.05` shows it often)

## Acceptance criteria

- [ ] A recovery touch of the source or the destination, or `_confirm_double`'s of the source, that is not clearly one of the expected heights is repeated, and what is still not clear puts the pocket in doubt. The limit for "clearly" is `[derived]` in the finding from TH-H1 and TH-H2.
- [ ] The 15 cases of the two tests above pass with the expected-failure marks taken off, and `COVERAGE.md` is generated again.
- [ ] `interrupt_sweep.py` with one card and with two, at 0.030 and at 0.050 mm: the silent ends before and after are in the finding, with how many more pockets are put in doubt.
- [ ] A tray that is a new seat is still judged by `dst_h` alone (T-0347). A motion error in the added touch starts recovery again as any other.
- [ ] `STATE_MACHINE.md` sections 5 and 7, and ICD-05 3.6's if it says otherwise, say it; `service`, `sim e2e` and `sim pi parity` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Three-sample touches in ordinary work (C-1848).

Created by R-20261224-1915-worker-T-0421 (2026-12-24), as T-0421's criteria ask.
