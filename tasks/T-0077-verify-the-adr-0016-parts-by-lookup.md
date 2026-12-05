---
id: T-0077
title: Verify the ADR-0016 parts by lookup: rail, column, screw, chain, switches, tube bend radius
lane: bom
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [lanes/bom/findings/T-0077.md]
claimed_by: R-20261205-0127-worker
---

## Goal

ADR-0016 names bought parts whose sizes, prices and stock were not looked up, because two lookups stopped at an approval prompt. Verify them, through a GitHub Actions job if the session cannot fetch a page (PROTOCOL ladder, rung 2).

## Context

- `docs/decisions/ADR-0016-bin-module-mechanics.md` ("Not verified")
- `lanes/mech/findings/T-0064.md`
- `meta/PROTOCOL.md` self-unblock ladder; reach pages by search first
- `lanes/bom/LANE.md`, `lanes/bom/INBOX.md`

## Acceptance criteria

- [ ] For each of: 2020 rail near 750 mm, a 240 mm column for the mast, a T8 screw near 182 mm (8 mm lead), a 10 mm cable chain, three more Omron D2F-01FL switches — a US vendor link, price and stock, each `[verified: <url>, <date>]`, or the nearest stocked size and what it changes
- [ ] The PU tube's rated minimum bend radius from its datasheet, against ADR-0016's 15 mm loop
- [ ] Any value that contradicts ADR-0016 is raised to `mech` in the finding's Impacts
- [ ] Nothing is added to an order here; O-001 is T-0022's
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1757-synth

- Verify the 2020 extrusion's slot width (6.2 mm assumed) and lip (1.8 mm assumed) that the rail seats in `cad/parts/bin_shell.py` rely on (`lanes/cad/findings/T-0067.md`).

## Amended by R-20261204-1828-synth (2026-12-04)

From T-0068: also verify the sizes the retriever envelope assumes (T8 nut, coupler, V-wheel, pulley, reach shaft); the pulley and shaft decide a clearance.

## Amended by R-20261204-1903-synth (2026-12-04)

Raised to priority 1: **G1 waits on this and T-0086** (the last open exit criterion is B-002 stage 2's parts list). From T-0079: the rails are drawn 808 mm long (ADR-0016 says about 750); price what is drawn. From T-0090: B-002 stage 2 names S-020, S-023, S-026 and F-001, which have no register row; S-019 is retired; give the top guide rail and the track rail `S-` IDs. From T-0103: the 45 or so `[assumed]` envelopes in `demo/components.json` (switch, wheel, nut, tee, fitting, board height) can be read off the same seller pages while you are there; list what you find in the finding for lane `demo`.

## Amended by R-20261205-0041-synth (2026-12-05)

From T-0093: look up the 2020 extrusion's second moment of area (6,900 mm⁴ `[assumed]`; the top guide rail's support breaks below 1,900 mm⁴).
