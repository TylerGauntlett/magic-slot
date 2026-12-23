---
id: T-0340
title: Read the firmware's saved calibration through a real Moonraker, and say what a damaged variables file does
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0323]
needs: none
outputs: [release/firmware/test-install.sh, lanes/fw/calibration_sim.py, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0340.md]
claimed_by: R-20261223-0319-worker-T-0340
---

## Goal

The service's repair of a lost calibration (T-0323) rests on Moonraker answering for Klipper's `save_variables` object. That is `[assumed]` today;
this shows it on the real software, in CI.

## Context

- `lanes/app/findings/T-0323.md`, Evidence row 2: Klipper's Status Reference has no entry for `save_variables`. ICD-03 section 2, "Saved calibration".
- `.github/workflows/fw-pi-install.yml` and `release/firmware/test-install.sh` already send `HOME` through a real Moonraker to a simulated board.
  T-0213 edits the same script: merge `main` first.

## Acceptance criteria

- [ ] In CI, against the installed Klipper and Moonraker: `SET_POCKET_OFFSET` and `SET_LEVEL_OFFSET` are sent, `save_variables` is read back through
      Moonraker with the names and values ICD-03 section 2 gives, and read again after a firmware restart. If Moonraker does not serve the object, the
      finding names another route (a macro variable, say) and the follow-up task for `app`.
- [ ] The same with the variables file **deleted** (the names are missing, Klipper starts) and **damaged** (cut short in the middle of a line): what
      Klipper does at start-up is shown by the run, not recalled. If it does not start, ICD-03 section 3 says what the person sees and does, and
      the finding proposes the guide's line to `docs`.
- [ ] ICD-03 section 2's "not yet run through a real Moonraker" is updated for this object.
- [ ] `python3 lanes/fw/calibration_sim.py --one-bin` prints a bin's **own** *r* in its first row again: since T-0323 the service's job keeps the
      wall's, so both rows say the same (that row needs `calibration.KEEP_R_MM = -1` while it runs, and a name other than "today").
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The service's own Moonraker client.

Created by R-20261223-0109-reviewer (2026-12-22) from review of T-0323 (#416).
