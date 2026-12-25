---
id: T-0220
title: Amend ADR-0023's OP-10 wording and ADR-0025's decision 4, close ICD-04's rows in the freeze plan, and name `release checks` in the protocol
lane: sys
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0023-one-order-at-the-order-point.md, docs/decisions/ADR-0025-screen-on-the-machine.md, docs/interfaces/README.md, meta/PROTOCOL.md, lanes/sys/findings/T-0220.md]
claimed_by: R-20261225-1210-worker-T-0220
---

## Goal

Three merged findings propose small edits to files `sys` owns. Make them in one pull request so the decisions say what was built.

## Context

- `lanes/qa/findings/T-0138.md` (OP-10 rewording; `release checks` required)
- `lanes/app/findings/T-0150.md` (Impacts → sys: the two bullets for ADR-0025 decision 4; ICD-04 rows 1, 4, 5)
- `lanes/sys/findings/T-0154.md`, `docs/interfaces/README.md`
- `ls docs/decisions/` for the exact file names

## Acceptance criteria

- [ ] ADR-0023 gains an amendment rewording OP-10's "install script runs on a clean Pi OS image" as T-0138's finding proposes, or says why the original wording stays (T-0213 runs the image)
- [ ] ADR-0025 decision 4 names the app's own on-screen keyboard and the two stops ("Stop after this card", "Stop now"; neither is a hardware stop), with the hold time tagged
- [ ] `docs/interfaces/README.md` row ICD-04 and T-0154's count show rows 1, 4 and 5 closed by T-0150; rows 2, 3, 6 and 7 stay open with their tasks
- [ ] `meta/PROTOCOL.md` synthesizer step 1 names `release checks` among the checks that must not be red, and the digest's line that it is "not yet required" can go
- [ ] The changes are listed for `human/REVIEW.md` section 6 in the finding
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Changing what OP-10 requires (only its wording)
- Anything another lane owns: propose it in the finding.

Created by R-20261209-1540-synth from findings T-0138 and T-0150.

## Amendment (R-20261209-2207-synth, 2026-12-09)

- **From T-0215 (#243, merged):** ADR-0023 should also say (a) the four fields OP-6 reads from `collide.json` (`drawn_retriever`, `bought_obstacles`, `interferences`, `accepted`; T-0222 writes them) and (b) which register rows OP-8's "every machine row to an instance" exempts: taken literally it lists 43 machine rows with no instance, most of them fasteners, filament and wire that cad never places → `lanes/qa/findings/T-0215.md`.

## Amendment (R-20261214-1504-synth, 2026-12-14)

- **From T-0261 (#342, merged):** rows 3 and 6 of T-0154's ICD-04 table can close as well (ICD-04 has no open decision left: sections 2e, 2f, the calibration surface and `covers.closed`). The third criterion now reads: rows 1, 3, 4, 5 and 6 closed; say what rows 2 and 7 still wait on.

## Amendment (R-20261223-0609-reviewer, 2026-12-23)

- [ ] From T-0341 (#429): ADR-0008 section 1 says `MAGIC_SLOT_HARDWARE` defaults to `twin`. The program has no default and refuses to start without one
      (C-1615: a simulated machine on a Pi would look like a working one). Amend that line.

## Amendment (R-20261223-1042-reviewer, 2026-12-23)

The fourth criterion is done: T-0173 (#448) names `release checks` in "Checks that must be green" (`meta/PROTOCOL.md`). Only say so in the finding.

## Amendment (R-20261224-0734-synthesizer, 2026-12-24)

Two review notes (T-0353 #467, T-0387 #488) found more of ADR-0008 out of date; correct them here with dated notes, changing no decision:

- [ ] Section 1's table says ICD-03 has eleven named commands and that `MoonrakerMotion` is "not written yet" (also line 187): it exists (`software/service/moonraker.py`, workflow `service moonraker`), ICD-03 has fourteen commands, and `HOME` is given 60 s, not 30.
- [ ] Section 3 describes one wire for all trays; ICD-02 and `hardware.MISSING_ON_A_PI` (`PiInputs`, T-0395) have one input a tray.
