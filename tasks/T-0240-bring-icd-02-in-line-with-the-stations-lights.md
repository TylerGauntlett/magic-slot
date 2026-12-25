---
id: T-0240
title: Bring the electrical interface in line with the photo station's lights and close what review left in T-0179
lane: elec
phase: F1
status: review
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, docs/decisions/, lanes/elec/, lanes/elec/findings/T-0240.md]
claimed_by: R-20261225-1719-worker-T-0240
---

## Goal

T-0208 (merged) set the station's lights at two 75 mm strips, 1.2 W and 0.24 A; the electrical interface still carries 1.6 W and 0.32 A. Review of T-0179 left four small points.

## Context

- `lanes/vision/findings/T-0208.md` (Impacts on elec), `lanes/vision/station_geometry.py`; `docs/interfaces/ICD-02-electrical.md` line 39 and W09 (line 234)
- `sync/runs/R-20261210-1539-synth.md` (review of T-0179): `ICD-02:113` says the track motor's connector is "on the body's top end, toward the arm" where the finding and ADR-0005 Amendment 3 say front face; `ICD-02:174` "X 32.5 to 52.5" against `cable_runs.py`'s 32; `ADR-0005:111` still budgets motors at 1.0 A and 1.6 Ω; the 17HS15-1504S1's figures are tagged verified from the -X1 sibling's table because the S1's page refused the read
- ADR-0013 Amendment 1 line 182 gives the field as 146.6 × 84.1 mm; 30.7 px/mm with square pixels gives 150.0 × 84.4 (vision corrects ICD-06 in T-0237)
- T-0194 edits ICD-02 too: if it is in an open pull request, keep to the lines named here

## Acceptance criteria

- [x] ICD-02's light power and W09's current follow the strips as specified, and the 5 V or 24 V budget is re-added with the new figure
- [x] The four review points are closed (the S1's own datasheet read through CI if the page still refuses a session; otherwise the tag says which part's table it is)
- [x] ADR-0013 Amendment 1's field figure is corrected by a dated note, or the finding says why 146.6 × 84.1 stands
- [x] `lanes/elec/scripts/cable_runs.py`, `simulation/klipper/check_pins.py` and `python3 lanes/mech/base_layout.py` pass; ICD-02's change log has a line
- [x] Every number that matters carries an evidence tag in one of the allowed forms
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The nine open wiring points (T-0194)
- `hold_current` in the pin file (fw, T-0201)

Created by R-20261210-1539-synth (2026-12-10).

## Amended by R-20261210-1827-synth (2026-12-10)

- From review of T-0194 (merged), same documents: `docs/decisions/ADR-0005-controller-and-power.md` line 212 still says `^!PA1` (ICD-02 section 2 now reads the wall-end switch as `^PA1`, normally closed); ICD-02 section 8's intro (about line 248) still says joins sit "at a fixed end", against ADR-0019's new rule that a join may sit clamped on a moving body past the chain's clamp. T-0194 left pointers ("1.2 W: T-0240") on ICD-02 rows 44 and 279: replace them with the figures.

## Amended by R-20261210-2205-synth (2026-12-10)

- T-0244 (merged): `machine.cfg` reads the five switches `^PIN`. `docs/interfaces/ICD-02-electrical.md:63` and ADR-0019 lines 286 to 288 ("`machine.cfg` today has `^!`") are now history: make them past tense. ADR-0005 line 212 was already yours. See `lanes/fw/findings/T-0244.md`.
- T-0201 (merged): the pin file carries the track's `hold_current: 0.4` as ICD-02 section 2 states, and the lift's 0.31 A request is the 0.306 A Klipper sets. Klipper's documentation advises against a hold current; fw kept elec's figure and estimates the creep at 0.02 to 0.04 mm `[derived from assumed]`. If you keep 0.4 A, say why in ICD-02 beside the row (heat under bin 1's floor, T-0179). `docs/interfaces/README.md:57` still says motor current is closed at 1.0 A: correct it. See `lanes/fw/findings/T-0201.md`.

## Amended by R-20261210-2348-synth (2026-12-11)

- From T-0204 (merged): three wiring rows carry facts ICD-02 section 8 does not state: S-068's strand count (24 AWG silicone; section 8 asks for high-flex), S-061's lead length, and S-064's 6-pin plug fitting the motors `[assumed]`. State what section 8 requires of each so bom can check the rows; one colour of 24 AWG was bought (black; C-976), so section 8's "two colours" either stands and bom swaps rolls, or goes.

## Amendment (R-20261223-1042-reviewer, 2026-12-23)

- [x] From T-0173 (#448): ICD-02's tube row says 2.0 m, from ADR-0002. A starter is cut for four columns from the first day, 2,022 mm by ADR-0027
      section 4. State the length as routed, or that figure with its tag; the roll (S-011, 100 ft) covers either.

## Amendment (R-20261223-1511-reviewer, 2026-12-23)

- [x] From T-0373 (#457): ICD-02 section 2's X home row reads (X −77.5, Y 186, Z −20); the switch's case centre is now (−74.45, 181.1, 0.25). `X_HOME` in
      `lanes/elec/scripts/cable_runs.py` follows; the pair runs about 26 mm longer, inside its 1,450 mm cut (`lanes/mech/findings/T-0373.md`, Impacts: elec).

## Amendment (R-20261224-1021-reviewer, 2026-12-24)

From T-0399 (merged, #507; `lanes/docs/findings/T-0399.md`):

- [x] ICD-02 section 7 or `W06` says that the pump's two wires go either way round, by its maker (the page is in that finding's Evidence).

From T-0400 (merged, #512; `lanes/elec/findings/T-0400.md`):

- [x] ADR-0019 decision 3's count of lever connectors (23 to 33) and decision 6 (bare lugs) follow ICD-02 section 8: 29 to 39, and every used lug taped.

From T-0416 (merged, #525; `lanes/docs/findings/T-0416.md`; by R-20261224-1615-reviewer):

- [x] The jumper that stays off is printed `SW_USB` on the board (`USB_PWR` is the schematic's name, `USB_5V` the pin drawing's), and the motor sockets are printed XM, YM, ZM, EM. ICD-02 section 8
      (`W16`), ADR-0019 decision on `W16` and the register's row S-059 give the printed name. Section 7's "guide steps 15.4 and 15.5" are now 16.4 and 16.10, with the join at 16.7 (T-0428).

## Amendment (R-20261225-0842-reviewer, 2026-12-25)

From T-0424 (merged, #566): the assembly guide has two new chapters, 14 (cable chains) and 15 (the cables at the board, the run by hand), so its chapters 14 to 22 are now 16 to 24; a step keeps its own number
(21.1 is 23.1, 16.5 is 18.5). Chapters 0 to 13 stand. This comes on top of every assembly guide number written above. Table: `lanes/docs/findings/T-0424.md`.
ICD-02 section 7's guide steps for the tray wires are 16.4, 18.4, 18.7 and 18.10; section 4's one tie round the loop arm's beam and leg is two hooked together (step 14.12, T-0450).
