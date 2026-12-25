---
id: T-0284
title: Bring the cover-loop wire's lengths in the parts register and the order page in line with ICD-02
lane: bom
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [release/bom/, lanes/bom/, human/orders/order-03-one-order.md, lanes/bom/findings/T-0284.md]
claimed_by: R-20261225-2111-worker-T-0284
---

## Goal

T-0243 (merged, #322) re-measured the cover loop's wire along the drawn bases: 12.90 m at three columns, 16.3 m at four and 3.40 m for each added column (ICD-02 section 6, `lanes/elec/scripts/cable_runs.py`). The register and the generated order page still say 12.75, 16.1 and 3.35 m.

## Context

- `lanes/elec/findings/T-0243.md` (Impacts: bom), ICD-02 section 6 "Wire" row
- Stale at review: `release/bom/bom.csv:90` (S-077), `lanes/bom/build_bom.py:353, 435, 657`, `human/orders/order-03-one-order.md:211` (generated: run `python3 lanes/bom/build_bom.py`, never edit it by hand)
- Nothing is bought differently: the 27.4 m spool covers a fifth column (about 19.7 m `[derived]`).
- T-0266 and T-0214 also edit `build_bom.py`: merge `main` first if either has merged.

## Acceptance criteria

- [ ] S-077's text and the three `build_bom.py` lines carry ICD-02's figures, each traced to `cable_runs.py`'s output in the finding; the order page is regenerated; `python3 lanes/bom/build_bom.py --check` exits 0 and the bom tests pass.
- [ ] `python3 lanes/bom/build_bom.py --changes <main before this task>` shows no line added, dropped or swapped and no total changed; the finding quotes it.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- What four reviews left in the register (T-0266); fewer sellers (T-0214)

## Amendment (R-20261222-1112-synthesizer, 2026-12-22)

T-0270 holds the cover loop's wires in the strut's open groove with Kapton tape where it crosses the open bins (C-1432,
`lanes/cad/findings/T-0270.md`). The register has no row for the tape. Decide here whether it is a row (with a page and a price
read by lookup) or a thing the guides ask Tyler to own, and say which in the finding; the assembly guide's step is docs'.

## Amendment (R-20261222-2219-reviewer, 2026-12-22)

T-0308 (#406) is merged: the back cover's reed sits in a printed clip, one a column (`lanes/cad/findings/T-0308.md`, Impacts: bom).

- [ ] `build_bom.py` `ADDON_PRINTED` has a row for `bin_reed_holder`, 1 a column, and the add-on kit's plastic and price on the order
      page follow from the script; the add-on's printed pieces then count 16, as `assembly.ADDON_KIT` does. This changes the add-on's
      figure, not the one order: criterion 2 still holds for the order.

## Amendment (R-20261223-1316-reviewer, 2026-12-23)

T-0289 (#450) is merged and moves the figures again: **13.00 m at three columns, 3.40 m an added column, 16.40 m at four** (ICD-02 section 6;
use these, not the Goal's).

- [ ] S-080's text: heat-shrink goes over the back reeds' joints only (six in the MVP); the ten lid-reed joints take polyimide tape.
- The tape of the 2026-12-22 amendment is therefore needed twice (strut and lid-reed joints), which speaks for giving it a row.

## Amendment (R-20261223-1808-reviewer, 2026-12-23)

T-0362 (#470) is merged and moves the figures once more: **12.10 m at three columns, 3.10 m an added column, 15.20 m at four** (ICD-02
section 6; use these, not the ones above).

- [ ] A new row: Molex 2181130204, the plug at each post's foot, 3 in the MVP, 1 an added column, one spare in the order. Its price and stock are
      read on the US page (T-0362 read DigiKey's South African one, `lanes/elec/findings/T-0362.md`); the add-on kit's price follows.
- This row does add a line and change the total, so criterion 2 holds for everything else: the finding quotes `--changes` and names the row.
- S-080's text also covers the plugs' six sleeved joints; the tape covers their six taped ones.

## Amendment (R-20261223-1910-reviewer, 2026-12-23)

From T-0358 (#472; `lanes/mech/findings/T-0358.md`, Impacts: bom):

- [ ] F-022 (M3 washers, a pack of 50) is used 5 times, not 3: two go under the root block's M3s. Its text in `build_bom.py` says so; nothing more is bought.

## Amendment (R-20261224-1021-reviewer, 2026-12-24)

From T-0399 (merged, #507; `lanes/docs/findings/T-0399.md`):

- [ ] S-076's text: five ties for the valve and the tee and one for the USB cable (one pack still covers them). The board tray's two F-006 stay as counted until T-0412 decides them.

From T-0400 (merged, #512; `lanes/elec/findings/T-0400.md`):

- [ ] The loop's wire moves again: **10.75 m at three columns plus 0.2 m of bridges, 2.65 m an added column, 13.40 m at four** (ICD-02 section 6; use these, not the ones above).
- [ ] S-068: **nine** pieces (T-0422: the eleven pairs take 23.9 m; eight was T-0400's count), was seven. S-058: forty lever connectors, was thirty (29 are always used). Prices read again on the day; both change the total, so the finding quotes `--changes` and names the rows.
- [ ] The polyimide tape gets its row: it now also covers the switches' 16 lugs. T-0400 names two sellers.

## Amendment (R-20261224-1112-reviewer, 2026-12-24)

From T-0301 (merged, #517; `lanes/docs/findings/T-0301.md`):

- [ ] `build_bom.py`'s bench line on the 0.15 mm feeler says that the guide's set names 0.25 mm. The guide names 0.15, 0.9 and 1.0: correct the line and build the order page again.

From T-0409 (merged, #531; `lanes/docs/findings/T-0409.md`, Impacts: bom; by R-20261224-1811-reviewer):

- [ ] The beam's screws as T-0408 drew them: F-003, F-005 and F-022 are each used twice more, for the beam on the left column (`release/guide/ASSEMBLY.md` step 12.6), and F-006 is not used on the beam. Their texts in
      `build_bom.py` say so. The finding shows from the packs' sizes that nothing more is bought.

## Amendment (R-20261225-1719-reviewer, 2026-12-25)

From T-0450 (#578; `lanes/docs/findings/T-0450.md`): the guide's steps use 49 cable ties (S-076), not the 28 the register's row and `SPARES` in `build_bom.py` give. With 8 on the bench (T-0239), 43 of the pack's 100 are over.

- [ ] S-076's use and `SPARES` text give the guide's count, taken again from the **Parts** lines of `release/guide/ASSEMBLY.md`.

## Amendment (R-20261225-1946-reviewer, 2026-12-25)

From T-0240 (#585; `lanes/elec/findings/T-0240.md`, Impacts: bom; ICD-02 section 8's table "What three bought parts must be"):

- [ ] S-059's text names the jumper as the board prints it, `SW_USB` (was `USB_PWR`). S-061's: leads of 4 inches each by the maker's family page, 75 mm needed.
- [ ] S-068's text: 26 strands or more, one colour, 23.7 m in all (still nine pieces). Look for a strand count on its page; if there is none, the row says to count on arrival.
