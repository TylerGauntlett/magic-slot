---
id: T-0267
title: Close what review left in the setup guide and the user manual, and write the loose-card steps and the fault entries
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0207]
needs: none
outputs: [release/guide/SETUP.md, release/guide/USER_MANUAL.md, release/MANIFEST.md, lanes/docs/, lanes/docs/findings/T-0267.md]
claimed_by: R-20261213-1814-worker-T-0267
---

## Goal

The two guides drafted by T-0207 are safe to follow where they are written, and the user manual covers a loose card and every fault the machine can show.

## Context

- `lanes/docs/findings/T-0207.md` and the review of #299 in `sync/runs/R-20261211-0846-synth.md`.
- **A reader can cut power in mid-flash.** `SETUP.md` steps 1.5 to 1.6 go from plugging in straight to pulling the plug; `release/firmware/README.md:18` says "power the board, wait, power off". The time is rightly `OPEN`, but the step must say to wait and what to wait for.
- `USER_MANUAL.md:46` states "hold 1 s" as fact; ICD-04 tags it `[assumed: T-0150]`.
- `SETUP.md:170` says a file with the wrong checksum is "refused" and opens an `OPEN` for a message. `release/firmware/install.sh` skips a non-matching `incoming/` file without a word and ends with its ordinary `NOT DONE` line. Write what happens; ask fw for a message in Impacts if one is wanted.
- `SETUP.md:160,167`: commands inline in **Do**; `STYLE.md` wants each alone in a code block.
- `USER_MANUAL.md:159` "can take many hours" rests on 21 h `[derived from assumed speeds]`; `SETUP.md:90` says the Pi may still be running while its card is in the board; `SETUP.md:82` points at an assembly chapter that is still `OPEN`.
- The user manual never says what may stand on the lid: 0.45 kg (ADR-0018 Amendment 2).
- `release/MANIFEST.md` still calls both guides "Skeleton".
- Not written yet: the loose-card steps and the entries for the firmware's and the service's fault names (ICD-03, ICD-04, `software/service/STATE_MACHINE.md`).

## Acceptance criteria

- [ ] Each defect above is corrected or is an `OPEN` line with an arrow to its owner; the flash chapter cannot be followed into cutting power early.
- [ ] The user manual has steps for a loose card and one entry per fault name a person can see, each saying what the screen shows, what to do and what the machine does next; names are read from ICD-03, ICD-04 and `openapi.yaml`, none invented.
- [ ] `python3 lanes/docs/check_guides.py`, `pytest lanes/docs` and `python3 lanes/qa/release_checks.py` pass (`[assumed]` under `release/` stays at 16 or fewer).
- [ ] Every number that matters carries an evidence tag or points at its source; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The setup guide's chapters 2 to 4 (T-0162). The assembly guide (T-0257). Publishing the guides (T-0262).

Created by R-20261211-0846-synth (2026-12-11).

## Amended by the synthesizer (R-20261213-1623-synth, 2026-12-13)

Review of T-0258: `release/guide/SETUP.md`:151 still says the install takes the "newest release" of the card data; it takes the pinned release and keeps a newer one already installed (ICD-06 section 5, `lanes/fw/findings/T-0256.md`). Correct section 6.2.
