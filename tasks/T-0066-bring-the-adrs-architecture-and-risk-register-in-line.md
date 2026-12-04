---
id: T-0066
title: Bring the ADRs, architecture and risk register in line with ADR-0016 and the real-image results
lane: sys
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0003-axes.md, docs/decisions/ADR-0015-enclosed-modular-bins.md, docs/ARCHITECTURE.md, docs/risks.md, lanes/sys/findings/T-0066.md]
claimed_by: R-20261204-1519-worker-sys
---

## Goal

Four merged tasks changed things that older documents still state the old way. Make the documents a cold reader starts from agree with what was decided, without re-deciding anything.

## Context

- `docs/decisions/ADR-0016-bin-module-mechanics.md` (fixed beam, lift tower, track in the base, 100 mm level pitch)
- `lanes/cad/findings/T-0065.md` (separate back panel, tray runners)
- `lanes/vision/findings/T-0058.md` (RK-14 confirmed, RK-17 closable)
- `lanes/app/findings/T-0059.md` (double-pick mitigation; jam and dropped-card access)
- `lanes/sys/INBOX.md`
- `lanes/sys/LANE.md`, `lanes/sys/INBOX.md`

## Acceptance criteria

- [ ] ADR-0003 and ADR-0015 each carry a dated pointer to ADR-0016 beside every statement it replaces (X rail per bin, sliding Y arm, retract into the corridor, retriever pushes the tray, 90 mm level, "buy a 400 mm screw")
- [ ] ADR-0015's concept section records the separate back panel and the tray runners
- [ ] `docs/ARCHITECTURE.md` describes the tower, the fixed beam and the MVP's outside size, with the change listed for `human/REVIEW.md` in the finding
- [ ] `docs/risks.md`: RK-14 updated with the measured 9.2 % and its mechanism, RK-17 closed with its evidence, the double-pick row updated, and a new row for "a card where no hand can reach" (jam, dropped card) pointing at T-0070
- [ ] `python3 demo/build.py --check` still passes
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1503-synth

More for the same pass, from T-0022 and T-0023: (1) `docs/interfaces/README.md` conflict 14 confirms `docs/ARCHITECTURE.md` needs its Concept, subsystem table and build stages rewritten from ADR-0015/0016 and the ICDs, not just a mention of the tower; (2) mark ADR-0003's geometry table superseded (conflicts 1 to 3) and note the settled text edits listed under the conflict table (clearance 0.7 mm, sensor on the Pi, service sequences picks); (3) ADR-0012's table has S-015 = spring and S-016 = switch, while B-002 and `release/bom/bom.csv` have S-015 = switch and S-016 = spring: swap ADR-0012's two rows; (4) RK-26, RK-24 and RK-12 updates from `lanes/bom/findings/T-0022.md` and `lanes/qa/findings/T-0020.md`; (5) ADR-0005's "discontinued" note on the 24 V adapter is out of date (active, 1,351 in stock at Mouser, 2026-12-04).
