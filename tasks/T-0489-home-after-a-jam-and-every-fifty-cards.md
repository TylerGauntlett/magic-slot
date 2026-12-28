---
id: T-0489
title: Send HOME after every answered jam, at the start of a job and after every 50 cards
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0420]
needs: none
outputs: [software/service/pickplace.py, software/service/jobs.py, software/service/STATE_MACHINE.md, docs/interfaces/ICD-03-motion.md, lanes/app/findings/T-0489.md]
claimed_by: R-20261228-0136-worker-T-0489
---

## Goal

A stalled track motor is found by the first jam it causes, or within 50 cards when nothing jams. Today a jam at a front tray is answered by drawing the tray out, no cover opens, the service sends no `HOME`, and on the
twin it asks about the same card up to ten times in a row and more `[computed from assumed]`.

## Context

- `lanes/sim/findings/T-0420.md`: the tables, "Why 50", "A jam at a front tray sends no `HOME`", Impacts: app
- `software/service/pickplace.py`: `Machine.jam_cleared`, `must_home`; `software/service/jobs.py`; `STATE_MACHINE.md` section 15; ICD-03 section 4, "A stalled track motor"
- `simulation/e2e/stall_study.py`: `home_every` and `home_after_a_jam` are the study's stand-ins for this change

## Acceptance criteria

- [ ] After every answered jam the service homes before it checks the answer or moves a card, wherever the jam was. A test with a stalled track and the tray drawn out asks once; it fails on the code before the change.
- [ ] A job homes before its first card and after every 50 cards moved (one named constant, `[assumed]`, with its source), but not for the look that finds the feed tray empty. A card on the cup and an open tray or cover are handled as
      the rules for `HOME` already say.
- [ ] `STATE_MACHINE.md` section 15 and ICD-03 section 4 say when `HOME` is sent. ICD-03's "ready to freeze" mark is kept or withdrawn in the same pull request, with the reason in its change log.
- [ ] `simulation/e2e/test_stalled_track.py`'s person uses `lids = "tray"`, and its docstring no longer says that the service asks again and again.
- [ ] `software/service/test_icd03.py` quotes Klipper's own name in `Endstop stepper_z still triggered after retract`.
- [ ] The finding gives the seconds this adds to filing 100 cards on the twin, beside T-0420's 25 to 32 s.
- [ ] `service`, `sim e2e`, `sim-klipper` and `sim pi parity` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- How a real motor stalls (B-002). The wall with a card that never existed (T-0420, "Seen, and not the stall's").

Created by R-20261227-2339-reviewer (2026-12-27) from review of T-0420 (#672).
