---
id: T-0266
title: Mark every bought part the pick-rig bench names for the bench subset, correct the magnet share and three stale lines, and read the cut-to-length rail price
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0205, T-0231]
needs: none
outputs: [lanes/bom/, release/bom/bom.csv, human/orders/order-03-one-order.md, demo/components.json, lanes/bom/findings/T-0266.md]
claimed_by: R-20261213-1807-worker-T-0266
---

## Goal

The bench subset of the one order holds every bought part B-001 and B-002 name, and what the reviews of T-0205 and T-0231 left in the register is closed.

## Context

- Reviews of #298 and #304 in `sync/runs/R-20261211-0846-synth.md`; `lanes/bom/findings/T-0205.md`, `lanes/bom/findings/T-0231.md`.
- **Subset.** `human/bench/B-002-pick-rig.md:47` lists S-058 (lever connectors, step 36) under what the bench subset delivers; lines 286 and 288 list S-059 (USB cable, Pi to board) and S-055 (pigtails) for stage 2. None of the three is marked for the bench. B-002 also needs the M5 tap S-075, whose `used_in` starts "tool:". T-0161's optional second microSD is not mentioned.
- **Magnets.** `build_bom.py`'s add-on kit counts ten magnets as a $2.20 share of the ordered pack, but T-0178 puts 46 of 50 in use at three columns, so a fourth column needs a second pack ($10.99). "56 at four" is not in T-0178's finding. S-041's spares text (`build_bom.py`, "38 used: 12 spare") predates T-0178.
- **Stale lines.** S-020's spares text still says "On Demand" against its corrected re-read line; `lanes/bom/RECORD.md` gives shipping as about $220 in one place and about $260 in two; S-010's "At risk if" still names B-002 stage 1 though no bench uses it; `lanes/bom/price_urls.txt` lists the ZYLtech pulley page twice.
- **IDs.** T-0205 took S-070 to S-076, T-0231 took S-078 and S-079; S-077 was skipped. `lanes/bom/LANE.md` and RECORD decision 2 still say the next free is S-077.
- **Cut to length.** T-0205 kept "cut by hand" for the rails without reading OpenBuilds' cut-to-order price (its criterion 3, partly met). Read it through CI if the session reader is refused (ladder rung 2), and decide.
- **Zoro.** Sixteen rows now rest on Zoro pages no CI reader can open, and Zoro showed no stock figure for S-078. S-079 (Jameco) read "338 ship on Dec. 28". Say on the order page which lines were read by a session only.

## Acceptance criteria

- [ ] Every `S-` or `F-` ID that B-001 or B-002 cites as bought is in the bench subset or named on the page as owned; a test fails when a bench page cites a bought ID outside it.
- [ ] The add-on kit's magnet line follows T-0178's counts with the count at four columns derived and tagged; S-041's spares text agrees.
- [ ] The stale lines above are corrected; `LANE.md` and RECORD name the next free `S-` ID.
- [ ] The cut-to-order price is read `[verified: <url>, <date>]` or listed as not readable with the route tried, and the hand-cut decision is restated against it.
- [ ] `python3 lanes/bom/build_bom.py --check`, `pytest lanes/bom` and `python3 lanes/qa/release_checks.py` pass; the order page is regenerated, never edited; no line is marked approved, placed or awaiting approval; the finding states the change to each total.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The cover sensors (T-0232), the grey filament (T-0236), PLA and PETG by mass (after a slicer run), fewer sellers (T-0214).

Created by R-20261211-0846-synth (2026-12-11).

## Amendment (synthesizer R-20261211-0948-synth, 2026-12-11)

From review of T-0232 (#307, merged; heat-shrink is S-080, next free `S-` ID is S-081):

- [ ] The add-on kit's S-042 line prints "$19.26 of $9.629" (`ADDON_BOUGHT` in `build_bom.py`): make it read as a quantity and a price. The two spare reed sensors are also a fourth column's pair: say so, or count them.
- [ ] S-042's US price is T-0178's read of 2026-12-10 and its stock came from a page summary of DigiKey Canada: keep it under "Re-read before ordering" and say so in the row.
- [ ] `lanes/bom/findings/T-0232.md` uses `[derived: …]` and `[verified in repo: …]`: note the allowed forms in the lane's record so the next finding uses them.

## Amendment (synthesizer R-20261213-0606-synth, 2026-12-13)

From review of T-0236 (#315, merged; the grey filament is S-081, next free `S-` ID is S-082) and T-0234 (#311, merged):

- [ ] `lanes/bom/price_urls.txt` has no line for S-081's U.S. Plastic page, so the CI price reader never re-reads it: add one (T-0232 added its pages the same way).
- [ ] `lanes/bom/findings/T-0236.md:33` gives "Bench only $202.59" where the order page's "Bench only" line is $8.69: say in the lane record which definition each figure uses, or print one.
- [ ] S-042, S-041 and S-051 are used by B-002 steps 43 and 44 (the cover loop on the bench): name B-002 in their `used_in` and give S-042 and S-051 the bench-subset mark; add a 0.15 mm feeler to the owned-tools list (`human/orders/order-03-one-order.md:340` lists 0.25, 0.9, 1.0; T-0228 uses 0.15). T-0277 (qa) lists the same rows from the bench page's side.

## Amendment (synthesizer R-20261213-0914-synth, 2026-12-13)

From this run's merges (nothing here changes a bought line; the screws are T-0285):

- [ ] `lanes/bom/build_bom.py:447` no longer says the joint frame is "not drawn yet": `bin_frame` (P-031), `bin_lid_first` and `bin_back_first` are in the printed set and the filament mass (T-0251: an add-on column prints one `bin_frame`; the starter prints `bin_lid_first`, `bin_back_first` and two `bin_frame` beyond its add-on).
- [ ] S-002's row says its 200 mm cable comes in the box, `[verified: <the seller's page>, <date>]` by lookup; T-0272 verified the cable's drawing, not that SparkFun's SEN-21331 includes it. If it does not, that is a new line: say so at the top of the finding.
- [ ] F-010 (the tray's M2 × 8 nose, B-002 step 31) joins the bench subset with S-042, S-041 and S-051 (T-0277's finding).
