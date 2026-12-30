---
id: T-0520
title: Give the twin the firmware's look at the track on every fifth level change, and say whether HOME every 50 cards may grow
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0493, T-0494, T-0519]
needs: none
outputs: [simulation/twin/, simulation/e2e/stall_study.py, software/service/test_track_look.py, lanes/sim/findings/T-0520.md]
claimed_by: R-20261230-1342-worker-T-0520
---

## Goal

The firmware homes the track alone on every fifth level change with an empty cup (T-0494). The twin has neither that look nor its time, so a job on the machine takes about 13 s per
100 cards longer than the twin says, and a stall lasts longer on the twin than it will on the machine. With the look in the twin, `stall_study.py` can say what the service's own `HOME`
every 50 cards (T-0489) still buys.

## Context

- `lanes/fw/findings/T-0494.md`; `simulation/klipper/config/machine.cfg`, `_TRACK_LOOK` and `_TRACK`; ICD-03 section 4, "A stalled track motor"
- `simulation/twin/twin.py`: `home`, `track_slips`, `stall_track`; `simulation/twin/params.py`; `simulation/twin/test_track_stall.py`, `test_the_twins_limit_is_the_firmwares` (how a number is held equal to `machine.cfg`)
- `simulation/e2e/stall_study.py`; `lanes/sim/findings/T-0493.md`, "The study's tables"

## Acceptance criteria

- [ ] The twin looks when the firmware does (every `look_every`th level change with the pump off, before the lift moves; any count starts the number again), adds the look's time to its clock, ends a stall it finds and adds 1 to `track_slips`. A test holds `look_every` equal to `machine.cfg`'s.
- [ ] A look that does not find the switch fails the travel with ICD-03's message, motors off and the lift where it was; a test holds it.
- [ ] `software/service/test_track_look.py` uses the twin's own look: its stand-in (`Look`, T-0519) goes, so no travel looks twice, and every case it holds still passes.
- [ ] The finding gives the study's tables with the look, for `HOME` never and every 50 cards, `[computed from assumed]` with the command, and recommends whether `pickplace.HOME_EVERY` may grow and to what. The change itself is a proposed `app` task.
- [ ] The finding lists the seeded scenarios of `simulation/e2e` whose course changed. No pass mark changes.
- [ ] `sim twin`, `sim e2e`, `sim-klipper`, `service` and `demo` pass on the pull request.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- How a real motor stalls (B-002).

Created by R-20261229-0622-reviewer (2026-12-29) from T-0494's finding (#731).
