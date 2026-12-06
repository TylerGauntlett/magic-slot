---
id: T-0097
title: Add the missing risks, apply the evidence-audit corrections, and state the machine's cost and depth in the architecture
lane: sys
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [docs/risks.md, docs/ARCHITECTURE.md, docs/evidence-audit.md, docs/interfaces/ICD-06-vision.md, lanes/sys/findings/T-0097.md]
claimed_by: R-20261206-1003-worker
---

## Goal

Four small debts from this run's merges, all in documents sys keeps.

## Context

- `lanes/sys/findings/T-0066.md` (three risks proposed; T-0002's corrections C-09, C-12, C-20 still open)
- `lanes/bom/findings/T-0037.md` (cost wording: at least about $380, incomplete)
- `lanes/vision/findings/T-0073.md` (`candidates`; ICD-06 section 3 figures; RK-14)
- `lanes/cad/findings/T-0067.md` (247 mm)
- `lanes/sys/LANE.md`, `lanes/sys/INBOX.md`

## Acceptance criteria

- [ ] `docs/risks.md` gains: the lift waking with the cup down in a closed bin, the base contents not fitting in 70 mm, the no-soldering promise resting on three unchecked parts; RK-14 reflects 0 of 2,800 in CI and what is still open (unlisted renumbered sets, real photographs)
- [ ] The three evidence-audit corrections are applied or each is declined with a reason
- [ ] `docs/ARCHITECTURE.md` quotes the machine's cost as a floor with what is unpriced, gives the depth as drawn, and its capacity row compares like with like (2,600 at 85 % then, about 2,465 at 85 % now); the changes are listed in the finding under "For `human/REVIEW.md`"
- [ ] ICD-06 and the code agree on what `candidates` holds (vision owns the file: make the edit if vision's inbox agrees it is a correction of fact, otherwise propose the wording)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0037, T-0066, T-0067, T-0073).

## Amended by R-20261204-1828-synth (2026-12-04)

Added on review: tag the 15 untagged ICD rows (ICD-02 eight, ICD-06 five, ICD-01 two; `lanes/sim/findings/T-0084.md`); add a `STYLE.md` row to `release/MANIFEST.md` and mark the guides as skeletons; one line in ADR-0009 for the `pull_request` trigger and its self-edit weakness; ICD-06 section 3 is stale; reword the first sentence of the sys report so it reads as a deliverable.

## Amended by R-20261204-1903-synth (2026-12-04)

From this run's merges: `release/MANIFEST.md` still says the guides are "not started" (the assembly guide is a Draft with 5 of 13 chapters) and should say its checks become CI jobs; `meta/PHASES.md` should define the cold read as the qa report does (a reader who sees only `release/`); finding T-0003's "main unprotected" risk line is out of date; any CI check whose tests read a document should list it in its trigger paths (audit the workflows; `sim-twin.yml` is T-0104's). In `demo/components.json` about 15 `[verified: …]` tags cite `bom.csv` or an ADR rather than a URL: add that pattern to the evidence audit (the fix itself is lane `demo`'s, T-0111).

## Amended by R-20261205-0802-synth (2026-12-05)

- ADR-0023: RK-05's note "keep it visible at G3" becomes G4; RK-22 cites the dropped T-0044.

## Amended by R-20261205-0916-synth (2026-12-05)

- ADR-0018 (T-0070) proposes risk RK-28 (covers and the loop).

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0125 names two new risks for the register (memory and time on the Pi with a browser open; the Pi reaching both the camera's and the display's cables). T-0126 narrows the 'things on top: allowed' claim to the real figures (5 kg on the rear edge sags the rail 1.13 mm; room is gone at 8.4 kg `[derived from assumed]`).
- From T-0111: consider making the evidence-tag form a repo-wide CI check using `demo/build.py`'s `tag_problems`; `docs/` and `release/bom` hold forms that would fail today (for example ARCHITECTURE's `[verified, ADR-0025]` and ADR-0025's `[verified: brief above]`, which this task should also correct).

## Amendment (R-20261206-0448-synth, 2026-12-06)

**T-0165 merged:** `docs/ARCHITECTURE.md:77` gives the depth as 247 mm; the machine is 251 mm over the tray lips and 254 lip to post (C-405). State all four figures with T-0094.
