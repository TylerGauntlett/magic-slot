---
id: T-0087
title: Design the wiring and protection, and settle the three no-solder doubts
lane: elec
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0019-wiring-and-protection.md, docs/interfaces/ICD-02-electrical.md, lanes/elec/findings/T-0087.md]
claimed_by: R-20261206-0904-worker
---

## Goal

The elec report's decision 3 is five rules and no design. Choose the fuse, wire gauges, connectors, lead lengths through the three cable loops and the label scheme; decide stop button yes or no; and check by lookup whether the vacuum sensor board, the cut light strip and the 24 V to 5 V regulator connect without soldering. Record it as ADR-0019 (number reserved) and put the wiring table in ICD-02.

## Context

- `lanes/elec/RECORD.md` decision 3 and "Missing decisions"; `lanes/elec/findings/T-0033.md`
- `docs/interfaces/ICD-02-electrical.md` (you own it), `docs/decisions/ADR-0005-controller-and-power.md`, `docs/decisions/ADR-0016-bin-module-mechanics.md` (cable loops)
- `lanes/bom/findings/T-0022.md` (S-004 strip with clip leads S-030, S-033 jack-to-terminal adapter, Adafruit 3965 sensor)
- `meta/PROTOCOL.md` self-unblock ladder; reach pages by search first
- `lanes/elec/LANE.md`, `lanes/elec/INBOX.md`

## Acceptance criteria

- [ ] Each of the three doubtful parts has a verified no-solder route (`[verified: <url>, <date>]`) or the report's "no soldering" promise is narrowed and the change listed for `human/REVIEW.md`
- [ ] Fuse rating and position, wire gauge per circuit and connector per lead are stated with the current each carries
- [ ] ICD-02 has one wiring table naming every lead and its board socket or Pi pin, including the trays-shut input
- [ ] Stop button or inline switch: decided, with the alternative and cost as a judgment call
- [ ] New bought parts are listed for `bom` in the finding, not added to an order
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1503-synth from the findings merged on 2026-12-04 (T-0020, T-0022, T-0023, T-0031, T-0033, T-0075).

## Amendment (R-20261205-1809-synth, 2026-12-05)

From T-0142 and T-0052 (merged): the wiring table gains the screen's cable and its three-wire power lead on pins 2, 4 and 6 (sensor ground moves to pin 14 `[assumed]`), the separate 24 V to 5 V regulator (C-256), and the rule that the light strip never goes on a fan output.
