---
id: T-0066
title: Bring the ADRs, architecture and risk register in line with ADR-0016 and the real-image results
lane: sys
phase: F1
status: todo
priority: 2
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0003-axes.md, docs/decisions/ADR-0015-enclosed-modular-bins.md, docs/ARCHITECTURE.md, docs/risks.md, lanes/sys/findings/T-0066.md]
claimed_by:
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
