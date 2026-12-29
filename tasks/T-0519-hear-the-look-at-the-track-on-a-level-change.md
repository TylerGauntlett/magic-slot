---
id: T-0519
title: Let the service hear a stall the firmware finds on a level change, and name the right switch when the track is not found
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0494]
needs: none
outputs: [software/service/, lanes/app/findings/T-0519.md]
claimed_by: R-20261229-0809-worker-T-0519
---

## Goal

Since T-0494 the firmware homes the track alone on every fifth level change with an empty cup, so a travel command can find a stalled track motor, or fail because the cart
never reached its home switch. The service does not know this yet: it reads `track_slips` only after a `HOME`, stops waiting after 30 s where that search takes about 36 s,
and files every `No trigger on` that does not answer `HOME` under the cup's switch, so a person may be sent to the wrong switch.

## Context

- `lanes/fw/findings/T-0494.md`: "If the switch is not found", "Impacts on other lanes" and "Proposed next tasks", first line
- ICD-03 section 3 (b), the row for `No trigger on stepper_x` in reply to a travel; section 4, "A stalled track motor"; ADR-0027 Amendment 6
- `software/service/motion.py`: `COMMAND_TIMEOUT_S`, `timeout_s`, `NO_TRACK_SWITCH`, `classify`; `software/service/pickplace.py`: `_read_slips`, `_owe_home`
- `software/service/STATE_MACHINE.md` sections 4 and 15; `lanes/sim/findings/T-0493.md`, "Impacts on other lanes" (the sentence that is out of date)

## Acceptance criteria

- [ ] `No trigger on stepper_x` or `Endstop stepper_x still triggered after retract` in reply to `GOTO_POCKET`, `GOTO_STATION`, `TRAY_RELEASE` or `CAL_TOUCH` is treated as a failed `HOME` (the calibration counts as lost, a `HOME` is owed) and never named as the cup's switch, to the person or in the log. A test for each command.
- [ ] The wait for a travel command that may change level is longer than the longest such search on the widest wall, with its margin stated and tagged; the other commands keep theirs. A test holds the two against each other.
- [ ] `track_slips` is read after a travel that changed level, by the same rule as after a `HOME`, so a stall found there is acted on before the next pick. A test holds that it is counted once.
- [ ] `STATE_MACHINE.md` section 15 says when a stall is known now, and that only the card in the air at the stall lands beside its pocket (T-0493), not every card after it.
- [ ] `service`, `service moonraker`, `sim e2e` and `sim pi parity` pass on the pull request.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing `pickplace.HOME_EVERY`: T-0520 gives the figures first.
- Changing the firmware's look or `_TRACK.look_every`.

Created by R-20261229-0622-reviewer (2026-12-29) from T-0494's finding (#731).
