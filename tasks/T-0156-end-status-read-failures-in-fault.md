---
id: T-0156
title: Make a failed status read or a cancelled command end in FAULT
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [software/service/, lanes/app/findings/T-0156.md]
claimed_by: R-20261205-2301-worker
---

## Goal

T-0149 made a timeout or dropped connection on a motion *command* end in FAULT (`link_lost`). The review of #150 found the same wedge on status *reads*: `homed` and `last_probe_z` pass through `motion.Link` unwrapped, though ICD-03 section 2 makes both Moonraker queries. A `TimeoutError` from either during intake escapes raw, leaves the state at `TO_SRC`, and every later call (including `fault_cleared()`) answers `busy`. The finding disclosed only the camera and tray-switch reads.

## Context

- `lanes/app/findings/T-0149.md`; `sync/runs/R-20261205-1809-synth.md` (review of #150)
- `software/service/motion.py:75-77` (`LINKED`, `Link.__getattr__`); reads at `pickplace.py:213`, `:239` and in `_recover_steps`; `STATE_MACHINE.md:386-388`
- `docs/interfaces/ICD-03-motion.md` section 2

## Acceptance criteria

- [ ] An exception from `homed`, `last_probe_z`, `tray_seated` or `visible_printing` (camera), on every path T-0149 covered, ends in FAULT with a named cause, never a raw exception or a non-terminal state; one test per read (reproduce the reviewer's probes: `twin.homed` raising during intake; `visible_printing` raising at `STATION` with the card held)
- [ ] `asyncio.CancelledError` from a command (a `BaseException`, so `except Exception` passes it; the reviewer saw the state wedged at `TO_DST`): decide what cancellation means, record it as a judgment call, and leave no wedged state (test)
- [ ] `motion.py:75-76` no longer calls the vacuum read a Moonraker query (ICD-03 section 2: it is on the Pi's I2C bus); `STATE_MACHINE.md` lists what is wrapped truthfully
- [ ] `STATE_MACHINE.md:291` and the T-0149 finding's pump-duty references name B-002, not B-001 (B-001 is the recognition bench)
- [ ] `jam_cleared` and `_confirm_double` under link loss: a test each (review read them only)
- [ ] The service suite passes (110 on `main` today); every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- A real Moonraker client; bounding the pump when the Pi or link is dead (only firmware can: routed to fw)
