---
id: T-0285
title: Put C7's screws in the register in place of C6's, with spares
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/bom/, lanes/bom/, human/orders/order-03-one-order.md, demo/components.json, lanes/bom/findings/T-0285.md]
claimed_by: R-20261222-1244-worker-T-0285
---

## Goal

T-0246 (merged, #324) replaced the reach motor mount's lap joint (ADR-0016 Amendment 3, C6) with a flange (C7) and gave the cart bridge its fixings. The screws changed; the register still carries C6's.

## Context

- `lanes/mech/findings/T-0246.md` (Impacts: bom), ADR-0016 C7, `lanes/mech/section_check.py` (the screw sizes and their `[verified]` head dimensions), `lanes/bom/build_bom.py` (`SPARES`, `--changes`), `lanes/bom/price_urls.txt`
- mech's list: flange 2 × M2.5 × 10 ISO 7046 + 2 nuts; motor face 2 × M2.5 × 6 ISO 4762 + 2 × M2.5 × 6 ISO 7046 (C6 had four countersunk); bridge 2 × M3 × 12 ISO 10642 + 2 nuts; lift motor 4 × M3 × 10 ISO 4762. C6's two M3 countersunk and nuts for the lap are dropped. Review: nut sizes and the M3 socket head are tagged `[assumed, not looked up]` in mech's script.
- A new bought row needs `order: O-003`, a `SPARES` entry, a drawn part or an exclusion in `demo/components.json`, and a line in `lanes/bom/price_urls.txt`; then `python3 lanes/bom/build_bom.py` regenerates the order page. Prefer a seller already on the page (T-0214 is cutting sellers).
- T-0266, T-0214 and T-0284 also edit `build_bom.py` and the register: merge `main` first.

## Acceptance criteria

- [ ] Every screw and nut C7 and the bridge need is a register row or is shown to be covered by an existing row's quantity (say which); C6's lap screws are dropped or their row's quantity reduced. Prices and availability read on the seller's page this run, `[verified: url, date]`.
- [ ] `python3 lanes/bom/build_bom.py --check` passes; the finding gives the output of `--changes` against `main` (lines added, dropped, changed and the new totals).
- [ ] Nothing is marked ordered or approved, and nothing is shown as awaiting approval (Tyler orders once, at the order point).
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing the mount and bridge (T-0248); fewer sellers (T-0214)

## Amended by the synthesizer (R-20261213-1623-synth, 2026-12-13)

T-0248 drew C7 and changed the fasteners (`lanes/cad/findings/T-0248.md`): add 2 × M5 × 20 and 2 M5 T-nuts (the mast, in place of the end-bore M5, which goes), 2 × M3 × 16 and 2 M3 nuts (the track motor mount's lug). Wait for T-0286 only if it has not merged and changes the mast's fixing; otherwise price what is drawn.
Also from review of T-0257: the order page's footer still lists the M5 tap under "Not priced yet" though S-075 is priced; the shim strip is 150 × 8 in the register's text and 150 × 7 in cad (`mgn7.py`).

## Amendment (R-20261214-1504-synth, 2026-12-14)

- **From T-0253 (#353, merged):** the lift's stop `bin_tower_stop` (P-032) is held by two M3 × 8 socket or pan head screws into 2.5 mm pilot holes in PLA `[assumed]`, with no register row. Add them (or show an existing row's quantity covers them) with the rest, and report them in `--changes`.

## Amendment (R-20261222-0510-synth, 2026-12-22)

- **From T-0192 (#355, merged):** an add-on column has no tray, so drop the tray line from `ADDON_NOT_PRICED` in `lanes/bom/build_bom.py` (and its two magnets) and say in the finding that the add-on kit's figure is unchanged or what it becomes.
- **From T-0254 (#359, merged):** the tray noses are M2 × 8 in the drawing and in F-010 already; confirm no register or order-page text still says M2 × 6.
