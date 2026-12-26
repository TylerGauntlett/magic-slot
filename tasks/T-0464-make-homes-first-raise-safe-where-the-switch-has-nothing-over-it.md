---
id: T-0464
title: Make HOME's first raise safe where the lift's home switch has nothing over it
lane: mech
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [docs/decisions/, docs/interfaces/ICD-01-mechanical.md, lanes/mech/section_check.py, lanes/mech/findings/T-0464.md]
claimed_by: R-20261226-0223-worker-T-0464
---

## Goal

`HOME` started anywhere the machine can stop never drives the lift into a bin. Today it can: ADR-0020 has `HOME` raise the lift until its switch meets the ceiling, and on the bottom level, over the first
pocket column (mast x 36, where position 4 is served), the switch stands under position 7's open floor and meets nothing, so the beam reaches the bin above first and the motor keeps pushing.
It takes a power cut or a stop while position 4 is served.

## Context

- `lanes/cad/findings/T-0460.md`, "`HOME` where the switch has nothing over it": the places, by level and mast x (a one-off script, held by no check)
- ADR-0020 (the switch, the order of `HOME`); ADR-0016 Amendment 4 D4; ICD-01 section 5, row "The Z home line", and "Open in this draft"
- `cad/parts/_zhome_line.py` `ceiling()`; `cad/parts/retriever_envelope.py`; `simulation/klipper/config/machine.cfg` `[homing_override]`; `simulation/klipper/test_macros.py` `ceiling()`, which puts a
  ceiling over every x and so hides the fault from the 2,000 random power cuts
- Ways to weigh (from the finding): a bridge across position 7's opening on the lever's line (the photo station's light path and the falling card use that opening); a second place for the switch; the firmware
  limiting the first raise's height and current, or moving the cart first where that is safe with the head down. Any other is welcome

## Acceptance criteria

- [ ] The places are computed by a check CI runs, for both levels and 2 to 4 columns: where the lift, raised from travel height or from any touch, meets a part before the switch trips. The check fails on today's machine
      or keeps today's case as a "does NOT hold" row.
- [ ] One way is chosen and recorded as an amendment to ADR-0020, with the ways not taken. It covers the first pocket column on the bottom level, the seams between bins (a stop in mid-travel) and the tower's seam on top,
      or says why one of them needs nothing. It takes no light or falling-card room from the photo station without saying how much.
- [ ] ICD-01 section 5 and "Open in this draft" say what is now true; ICD-03 too if a command's behaviour changes.
- [ ] What `cad`, `fw` and `sim` must change is written as child tasks with acceptance criteria (the drawing or the macro; `test_macros.py` and the twin given the open places, so that the random power cuts show today's
      fault and then its absence), unless it fits in this session.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The lead-ins at the tower's seam (T-0460, done). `dz_max`.

Created by R-20261226-0031-reviewer (2026-12-26) from review of T-0460 (#590).
