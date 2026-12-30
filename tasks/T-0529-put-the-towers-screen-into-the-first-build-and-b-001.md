---
id: T-0529
title: Put the tower's screen into the first build's bench page, and run B-001's browser the way the machine does
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0521]
needs: none
outputs: [human/bench/B-007-first-build.md, human/bench/B-001-recognition-bench.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0529.md]
claimed_by: R-20261230-1924-worker-T-0529
---

## Goal

The Pi now opens the app on the tower's screen by itself and switches the backlight with the page (T-0521), proven only on a stand-in. The first build asks what only the real panel can show,
and B-001 measures memory with the browser started the way the machine starts it.

## Context

- `lanes/app/findings/T-0521.md`: "What only the real panel can show" is the list; "Two traps" says why `--force-device-scale-factor` must not be used; the browser's 510 MB
- `human/bench/B-007-first-build.md` (after S-5.2; `SETUP.md` step 5.3 is the step the reading belongs to), `human/bench/B-001-recognition-bench.md` steps 13 to 18 and their record rows
- `lanes/qa/thresholds.md` rows TH-R6 (300 MB left with Klipper on a 2 GB Pi) and TH-E2: find them with `grep -n`
- B-001 runs before the machine exists and on a desktop image, because its camera steps want one: decide whether its memory steps move to Lite with `cage`, or stay and say what the difference is worth
- T-0525 (same lane) also touches B-007, other rows

## Acceptance criteria

- [ ] B-007 has a reading at step S-5.3 that covers each point of the finding's list, with a pass line or "record only", and a threshold row where a pass line needs one. One touch waking the dark panel is a pass line.
- [ ] B-001 steps 13 to 18 no longer start the browser with a flag or on a system the machine does not use, or the page says what that costs the reading. "The app does not exist yet" is corrected.
- [ ] B-001 step 18's answer (which way up the picture stands) is routed to the `OPEN` in `SETUP.md` step 5.3.
- [ ] `board`, `guide pages`, `release checks` and `bom` pass where they start. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing `screen.py` or the unit. Whether a 2 GB Pi is bought: that follows the reading.

Created by R-20261229-1344-reviewer (2026-12-29) from T-0521's finding (#740).
