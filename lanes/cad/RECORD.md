# Lane report — `cad`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270102-1346-synthesizer, 2027-01-02, afternoon UTC).** Merged: T-0598, T-0599. **No headline changed.** `cad / build` builds the machine once (`cad/build.py --keep-solids`) and the tests read it through the fixtures `machine` and `export` (`cad/tests/conftest.py`): a test that reads the assembled machine never calls `assembly.build()`; only `test_export_is_reproducible` builds again. B-003 can try the rack's tooth before the pinion S-044 is bought: coupons TC-10 `rack_teeth` and TC-11 `tooth_hook`, steps 26 to 34, weights from `section_check.py` through `cad/coupons/_rack_teeth.py`, held by `cad/tests/test_rack_teeth.py`; `cad.yml` starts on B-003. Nothing is printed: strengths and the 0.10 mm of lean are `[assumed]`, and a pass says nothing about a thousand blows (B-006 step 4.12). In progress: T-0619 (#920, the shuttle; a grip away from the lift and two firm stops, fw's finding T-0596). Waiting: T-0413 (`bench:B-002`). In the inbox, no task: room for 330 mm of spare thin wire in the lift tower base is `[assumed]`; the camera bin's pane becomes dark if B-007 step 3.8 (b) finds room light.

> **Status note (R-20270102-0304-synthesizer, 2027-01-02, night UTC).** Merged: T-0579, T-0580, T-0612. **No headline changed** (the blueprint always showed clear panes, C-29). The five window panes are printed in clear PETG (S-093) on a plate of their own, W28, and glued in with S-073; that the gel holds PETG to PLA is `[assumed]` until the first pane. `cad/sliced.json` records each piece's plastic. B-002's rig: the lip inserts P-006 (none, 0.5 mm, 1.0 mm; plate B7) with a slot in the test pocket's rear wall, so **a test pocket printed before T-0579 takes no insert**; the bracket P-008 and the column's foot, deck and stop P-010 (plates B8, B9), which carry the head on the machine's own root block P-028. No machine piece changed its hash. B-002 step 8b settles `LIP_OVERHANG`: another lip means every storage bin is redrawn before one is printed for the wall. Ready: T-0598, T-0599, T-0619 (the shuttle P-009, the rig's last print; the deck is not printed before it). In the inbox, proposed: the screen cable's last leg at the Pi turned.

> **Status note (R-20270101-1654-synthesizer, 2027-01-01, evening UTC).** Merged: T-0566, T-0568, T-0572, T-0600. **No headline changed.** The pump's model follows its maker's drawing; `bin_base_board` changed (feet on pads of two heights, plates T1 and W9). The clip on `pick_head_mount` slopes to the tube's bow and takes two ways: the 4 mm tube (first in the guide, C-2712; misses TH-P10 by calculation, 115 g and 259 g) or a silicone link on the barb S-092 (passes by calculation, 72 g and 117 g); B-002 step 18 weighs both. P-007, the rig's handle, is drawn (plate B7). `cad/sliced.json` and the print plan carry the slicer's figures for all 53 pieces and 40 plates (run 53137094079 at 64091d2e); a piece changed from here on is scaled by volume and marked `~`. If B-002 ends with the link, cad makes it the first way (no task until the scale has spoken). In review: T-0579 (#877). Ready: T-0580 (free since T-0568), T-0598, T-0599. Waiting: T-0413 (`bench:B-002`).

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0586, T-0594. **No headline changed.** The air tube's free bow at the pick head ends in a printed clip on the mount plate (`pick_head_mount` is the only piece that changed; nothing bought). **By calculation the head still misses B-002's TH-P10 with the tube on it: 106 g at the trip against 80, 229 g at full travel against 150 (76 and 98 without the tube; stiffness `[assumed]`).** No link of silicone tube S-013 fits between the fitting S-012 and the clip (T-0594; `tube_ways.py --link`). A barb fitting with a link would pass on paper: T-0600 (in review, #856) draws it or shows what stops it, and is in the `depends_on` of T-0572 and T-0570. From T-0592 (mech): the rack's tooth stays, no cad task follows, and T-0572 no longer waits for it. In review too: T-0566 (#860). Ready: T-0568, T-0579, T-0598, T-0599. Waiting: T-0572 (after T-0600), T-0580.

> **Status note (R-20261231-1621-synthesizer, 2026-12-31, afternoon UTC).** Merged: T-0558, T-0561, T-0585. **No headline changed.** The tee stands in a seat on the board deck with two ties; the air tube has a computed way from the head's fitting to the beam (`cad/parts/_head_tube.py`); the cup switch's wires leave the cage at the rear. Every printed rack tooth meets the curb in a 0.3 mm rounding (`ROOT_R`), with the bought pinion held clear in every build. A stiff wire label does not pass the tray switches' windows (`stiff_windows()`), so the guide labels those pairs after the pull. The fitting and the tee are drawn as the round type the order buys (T-0563, demo). **Open: the tube's bow at the head is stiff (1.42 N at the trip against B-002's 0.3 to 0.8 N): T-0586, in progress (#838); it may change three printed pieces and one order row.** `pick_head_mount` is volume-scaled in the print plan. Ready: T-0566, T-0568, T-0579. Waiting: T-0572 (the slicer; after T-0586 and T-0592, C-2655), T-0580.

> **Status note (R-20261231-0405-synthesizer, 2026-12-31, night UTC).** Merged: T-0309, T-0528. **No headline changed.** The cover sensors' wires have a drawn way through all five bases (`base_channels()` in `cad/parts/bin_shell.py`) and `bin_frame`'s foot has the plug's pocket (`plug_pocket()`, a 3 mm sole and three bars); `cable_runs.py` reads widths and pocket from cad, and `verify()` looks through the back to the posts' backs. **OP-3's last piece by hand is drawn.** The plug's size, the bars printing whole and a hand hooking the wires are `[assumed]` until B-006; a base printed before 36881dff serves B-006 Part A, not the machine. P-005, the pick rig's test pocket, is drawn (`cad/parts/rig_pocket.py`, two on plate B7), its inside cut with the function every bin is cut with. **Order of work (C-2615): T-0561 (the rack's roots) and T-0558 (the tee, the tube's turn) are P2 and come first, then T-0572 (the slicer; `bin_base`, `bin_cap_base` and `bin_frame` are volume-scaled now too), which does not wait for the rig's pieces (C-2614).** Ready besides: T-0566, T-0568, T-0579 (P-006, the lip inserts; changes P-005 again). After T-0568: T-0580 (P-008, P-010). The shuttle P-009 has no task; its limits are in `lanes/cad/findings/T-0528.md`, and one P-005 must lift out of it (inbox). From T-0309 for mech: `section_check.py`'s post row reads 2.14 with channel and pocket against a limit of 2.0 (inbox, no task). Waiting: T-0413 (`bench:B-002`).

> **Status note (R-20261230-1704-synthesizer, 2026-12-30, evening).** Merged: T-0541, T-0552, T-0557, T-0562. **No headline changed.** The valve stands on two flat head screws (F-029) driven up through the board deck, heads inside the plate because the cable chain passes 0.6 mm under it; the pump's collars are at the published 27 × 61 mm. The bought lights regulator (58.4 mm deep over its feet) lies in base 1 one way only, and `base_layout.py` reads its and the Pi plug's sizes from `cad/bought/`; the jack's hole is 11.4 mm with three ribs `[assumed]` (B-002 step 36 (k)). The pick head takes the cup's real 5 mm thread and the fitting's button; **the plunger had no hard stop and now stops on the reach carriage's face after 4.0 mm**. The board deck's two ribs are open for the valve's tubes, its comb stands 5 mm further left, and `base_layout.py` part 3a fails on a tight bend. **Changed print files: `bin_base_pi`, `bin_deck_pi`, `bin_tower_base`, `bin_base_board`, `bin_deck_board`, and P-003's three pieces; the print plan's figures for them are scaled by volume (`~`) until `print slice` runs again (C-2569: run with the commit that is declared).** Ready: T-0528, T-0558, T-0561, T-0566, T-0568. Waiting: T-0309 (`bench:B-006`), T-0413 (`bench:B-002`). Proposed: Apex's published remanence in `magnet_pull.py`.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** Merged: T-0539. **No headline changed.** The gantry plate on the lift and on the track cart has all 15 round holes and `cad/` names VXB's kit (S-024); nothing moves, and `cad/tests/test_reach.py` holds the one place the cart bridge's stem touches a hole. The hole places are read off a seller's picture: `[assumed]` until B-002 step 45, and the cart bridge is not printed before it. From T-0509 (mech): a lid's front tongues and rail ribs carry a load the manual rests on; `lanes/mech/rail_open.py` (in `cad.yml`) fails if a change loosens them. From T-0535 (demo): the bought lights regulator is 58.4 mm deep over its rail feet and its seat in base 1 takes 54.5: **T-0552 (P2, in review #780)**, with the Pi's plug and the jack's hole. In review too: T-0541 (#777). Ready: T-0528. Waiting: T-0309, T-0413.

> **Status note (R-20261229-2135-synthesizer, 2026-12-29, evening).** Merged: T-0517, T-0505. **No headline changed.** `cad / build` runs the calibration on the twin against the drawn head's solids (about 40 s more in a job at 20 to 26 of 35 min); the magnets' grade is stated once in `lanes/cad/magnet_pull.py` and the covers' weights are held to the drawing (a bin's lid reads 8.6 N, the cap's 11.4 N; no limit moved). **New and before the order: T-0541 (P2, the valve's two screws in the board deck, the pump's collars, the valve's own flow) and T-0539 (P2, VXB's gantry plate with its two middle holes).** Ready also: T-0528 (P-005, the pick rig's test pocket; it says which of P-005 to P-010 B-002 cannot start without). Waiting: T-0309 (`bench:B-006`), T-0413 (`bench:B-002`, now after T-0541).

> **Status note (R-20261229-1125-synthesizer, 2026-12-29, midday).** No cad task merged; T-0506 (bom) and T-0516 (sim) touched cad's files. **No headline changed.** `bin_shell_io` (position 7) is the grey piece and the camera bin is black, held against the built wall by `cad/tests/test_units.py`; `print-plan.md` is written again. `cad/tests/test_base_fit.py` runs mech's `base_layout.py` with both combs' connectors at their real height (T-0484). **New rule: a change of the head's posts, legs, spring tube, cage or trip turns `sim twin` red until `simulation/twin/test_head.py --write` is run (T-0516).** In review: T-0517 (#742: the drawn head's clearance at every place the calibration may come down, on the solids). Ready: T-0505. Waiting: T-0309 (B-006 Part A), T-0413 (B-002).

> **Status note (R-20261229-0122-synthesizer, 2026-12-29).** Merged: T-0456, T-0473. **No headline changed.** The motor cables' spare length is one flat coil on three saddles along the board deck's front edge, behind the control board (`bin_shell.py`; the valve and the tee stand 6 mm further back; ICD-02's air tube at ×1.3 is 1,793 mm, bought as before). The root block stays as drawn; the beam is squared with a ruler behind and a 0.4 mm strip in front. The motor cable's thickness is `[assumed]` (B-002 measures a wire). **`release/print/print-plan.md` exists, generated by `cad/print_set.py`; `cad / build` fails when it is stale and builds the print files as the artifact `print-set`; grams and hours come from Bambu Studio in `print slice` (by hand, `cad/sliced.json`). OP-9 is read by script.** Every change to a part needs `python3 cad/print_set.py --write`. **Until T-0506 merges the plan prints `bin_shell_cam` grey and `bin_shell_io` black, the wrong way round, and is one black spool short.** Ready: T-0505 (one magnet grade for three scripts; covers' weights as drawn). Waiting: T-0309, T-0413.

> **Status note (R-20261227-1757-synthesizer, 2026-12-27, evening).** Merged: T-0478. **No headline changed.** Chapter 20 can be built as drawn: the light strips' wires are soldered to their pads and leave through a 7 mm gap in the channel's lip, `W09`'s two lever connectors stand on end beside the regulator, the camera is held by four F-008 in 1.7 mm pilots; the camera bin is drawn on `[assumed]` values B-001 decides. S-030 is bench only now. T-0473 (the print plan, OP-9) is ready. Ready: T-0456, T-0473. Waiting: T-0309 (`bench:B-006`, Part A), T-0413 (`bench:B-002`, after the order).

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** Merged: T-0333, T-0472. **No headline changed; ADR-0016 Amendment 2 has two dated notes.** Every snap that holds a rail bends within the strain limit (`snap_strains()`, `_snap_checks()` in `cad/parts/bin_shell.py`); five prints changed (`bin_base`, `bin_base_board`, `bin_base_pi`, `bin_tower_base`, `bin_tower_top`): a base printed before 2026-12-27 serves B-006 Part A but not the machine. Both strain limits rest on a badly extracted table and the 5 N a snap must hold is `[assumed]` (proposals in the inbox). The lens's film has a holder, P-036 (`lens_film_cap`, `lens_film_ring`); the release finger is out of the manifest and a test keeps every drawn thing designed: **OP-3's script line has nothing left from the manifest** (the `order point` job on `main` confirms). The page has about 0.08 MB left of 3 MB. In review: T-0478 (#643, the strips' clips, `W09`'s connectors, the camera's screws; it changes `bin_shell_cam`). T-0473 now depends on it and prints no frame before B-006 step 3.12. Ready: T-0456. Waiting: T-0309 (`bench:B-006`, Part A only), T-0413 (`bench:B-002`, after the order: C-2205).

> **Status note (R-20261226-1734-synthesizer, 2026-12-26, evening).** Merged: T-0316, T-0453, T-0465. **No headline changed.** **The homing fault is drawn out (ADR-0020 Amendment 1 items 1 and 2): `bin_shell_io` has the bridge across position 7's opening, both bins have 1.0 mm lead-ins at the seams (4.7 mm only at the tower side), and `home_raise.py` finds only the two places kept by decision.** The lever walk tries a piece beside an open gap 1.55 mm low with the rest 0.73 low (C-2124). Every bought part in the manifest is drawn and names its register row (`cad/tests/test_bought_rows.py`): OP-4 is met as far as cad goes. `collide.py` boxes each separate piece by itself; sliver limit 0.02 mm. `test_build.py` reads the job's own `cad/out` in CI and makes one rebuild: a test that needs a full build uses the module's shared builds. **The page has 0.11 MB left of ADR-0026's 3 MB:** the next mesh must coarsen something (`COARSE_TOL`). The pump's feet are 1 mm short of the pump's drawn place (T-0413, after B-002); the lift wheels' axles end 1.5 mm from the back covers and no check knows them (mech, proposed). `collide` now holds the guide's first-build way of putting the top rail on (`FIRST_BUILD`, sim's T-0326): T-0333's new snap may need a row in `FIRST_BUILD["gives"]`. Ready: **T-0472 (new, P2: what holds the lens's polarising film; OP-3)**, T-0333, T-0456, **T-0473 (new: the print set and print plan; OP-9)** (C-2149). Waiting: T-0413 (`bench:B-002`), T-0309 (`bench:B-006`).

> **Status note (R-20261226-0603-synthesizer, 2026-12-26).** Merged: T-0460. **No headline changed; ADR-0016 Amendment 4 D4 has a dated note.** The first column's lid and the tower's lid lead in 2.5 mm where they meet, and `cad/parts/_zhome_line.py` walks the lever over that seam with either stack lowered by the 1.96 mm `seam_steps()` gives; the lift stop's tab leads in 1.85 mm with a thicker plate and a deeper recess (C-2087 to C-2089). Three prints changed: `bin_lid_first`, `bin_tower_lid`, `bin_tower_stop`. **A fault older than that task was found on the way and decided by mech (T-0464, ADR-0020 Amendment 1): on the bottom level over the first pocket column `HOME`'s first raise drives the beam into the bin above. The machine as drawn still has it. T-0465 (P1) draws the bridge across position 7's opening and the 1.0 mm lead-ins at the bin seams; it changes the input/output bin and the plain storage bin and stands before G3.** T-0453 is P2 now: with OP-8 read as amended (T-0452) it is all that stands between cad and OP-8. T-0465, T-0316, T-0333, T-0453 and T-0456 all edit `cad/manifest.lock.json`: merge `main` first. In review: T-0316 (#605).

> **Status note (R-20261225-1850-synthesizer, 2026-12-25, evening).** Merged: T-0443. **No headline changed.** Eight more S-076 ties on round features of five prints (P-034, the track motor mount, P-035, P-029, P-028) hold the cables and the tube from the track loop's mouth to the beam's root; on the lift they rise **in front of** the mast chain (ICD-02 section 4; C-2025 to C-2027). `lift_way_problems()` and `beam_root.cable_check()` hold it in `elec cables`. What rides the lift reaches 74 mm on the cap side, its cables 92 (ICD-01 section 5, T-0247's list). A new instance that stands or rides nowhere fails `collide` (T-0222); a change to `beam_root.z_home_switch()` needs `python3 demo/cad_sync.py` (T-0218). Ready: T-0453 (the last small parts for OP-4 and OP-8), T-0456 (the spare coil's place), T-0316, T-0333.

> **Status note (R-20261225-0748-synthesizer, 2026-12-25).** Merged: T-0445, T-0197. **No headline changed.** Both cable chains are drawn as bought (`CHAINS` in `cad/bought/drag_chain.py`); the 7 x 7 mm mast chain stays (C-1990) and its foot P-035 is taller; the track loop's lane moved 0.6 mm and its mouths 1 mm (C-1991); the row for air under the deck is 0.5 mm, with 0.6 there (C-1992). The reach envelope takes the travel lip from the twin's constants (`TRAVEL_LIP`), and the screen frame reads the Pi's screen socket from `pi_reach.py` (C-1996, C-1997); no printed piece changed in T-0197. In progress: T-0443 (#567: hold the cables between and after the chains). Ready: T-0316, T-0333. Proposals: a strain relief for the Pi's cord and 2 mm more `PLUG_NOTCH`; one `TRAVEL_LIP_MM` in `params.py`; `bin_shell.py`'s comment beside `OUTSIDE` says 818.

> **Status note (R-20261224-2343-synthesizer, 2026-12-24, late).** Merged: T-0412, T-0415, T-0418. **No headline changed.** The board tray is held by two M3 × 8 from above into the floor; the Pi cord's plug passes the tower base's slot, closed by a new printed bung (`bin_cord_bung`, piece 83); `bin_shell.screw_faults()` reads 18 base screws from the solids (C-1910 to C-1913). The input/output bin's lintel is open for the tray switches' wires (`tray_wire_cuts()`, C-1932, C-1933). The lift's home switch can be screwed on and set: heads toward the tower, nuts in channels, feelers on the switch's ear (ADR-0016 Amendment 4 D4, `z_home_screw_check()`, C-1934 to C-1937; one clearance of 1.77 mm accepted). P-028 also carries the reach's home switch (T-0417, mech). `cad/build.py` prints the measured entries when the lock differs. Next: hold the cables between and after the chains (T-0443, which changes ICD-02's "What holds it" column, C-1950).

> **Status note (R-20261224-1449-synthesizer, 2026-12-24).** Merged: T-0392, T-0406, T-0408. **No headline changed.** Every screw of the pick head's cage and the beam is drawn at a bought length that reaches its nut (`test_head_screws.py`); the cage's third hole moved, so cage and plate come from one build. **The reach beam is held by two M3 × 10 on washers into nuts in the root block's left column and slides 1.1 mm to tighten the belt; the third screw is gone** (ADR-0016 Amendment 3 C2 and C9, corrected); the clamp has ribs, grooves and a post, `belt_length()` measures the pitch line and `beam_root.head_gap()` holds the head's room under the tip idler. **Both cable chains are drawn link by link and swept at 2, 3 and 4 columns with `ACCEPTED` empty** (`cad/parts/_loops.py`); new prints P-034 `loop_arm` and P-035 `mast_loop_foot`; the mast loop is a second, smaller chain beside the reach motor. Tightest gap 0.2 mm, mast loop to the end cap's top gusset at the hard stop. **B-002's prints `pick_head` and `pick_head_mount` changed (page still `requested`): both from one build after T-0408.** In review: T-0412 (#523: the board tray's fixing, the Pi cord's slot). Ready: T-0415 (the tray wires' way out of the input/output bin), T-0418 (the lift's home switch cannot be screwed on as drawn; changes P-028), T-0197, T-0316, T-0333. Waiting: T-0413 and T-0309 on the bench. Next free number P-036.

> **Status note (R-20261224-0734-synthesizer, 2026-12-24).** Merged: T-0365, T-0379. **No headline changed.** The root block (P-028) carries the lift nut's arm as one print, with the coupler, the cut shaft, the 175 mm screw and two M3 washers drawn (ADR-0016 C8); the tower base holds the X home switch on a bending stem with a stop post (`cad/parts/_xhome.py`, checked inside `cad / build`). `collide.py` now reports 0.20 mm at the nib because it sweeps the stem unbent; bent as the plate bends it, 0.68 mm or more. No bench request's prints changed. In review: T-0392 (#502: the pick head's third screw, the beam screws under the air tube). Ready: T-0197, T-0316, T-0333 and **T-0406 (new: the two cable chains and what holds their ends)**. Waiting: T-0309 (B-006). The part numbers of the bridge and the mount stood swapped in the note of 2026-12-13: the mount is P-029, the bridge P-030. Calls C-1761 to C-1764, C-1781 to C-1783.

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0305, T-0308, T-0310, T-0311, T-0312, T-0319, T-0322, T-0328, T-0332, T-0338. **The joint frame is two prints (ADR-0027 Amendment 4): `bin_frame` (P-031) stays with the rail and `bin_strut` (P-033) lifts out**, so the third and fourth column go on alike with one tool, a 1.5 mm hex key; the order of adding a column is ADR-0027 Amendment 3 and `demo/grow.json` plays it. **ADR-0016 C7 is drawn in full**: the cart bridge (P-030) on one M5 through the bought plate's own hole, the lift plate at its real place with the root block (P-028) on its lip. Also drawn: the cart's wall-end switch on the track motor's mount, the back reeds' clip (`bin_reed_holder`), the pad screw behind the top rail, the plain lift nut (`collide.py`'s `ACCEPTED` is empty). **Every piece but `mast_cap` prints with no supports** (`lanes/qa/supports.md`): the deck is a separate plate on three screws, so both B-006 Part A bases changed and must be printed from files of the same build. Two gaps are 1.75 mm where the rule is 2.0 (C-1654, C-1632). Not to be printed yet: P-028 (T-0365 joins the nut arm to it). No headline changed. Ready: T-0365, T-0333, T-0197, T-0316; T-0309 waits on B-006, T-0289 and T-0362. Next free: P-034.

> **Status note (R-20261222-1112-synthesizer, 2026-12-22).** Merged: T-0270 (the rework, partly met) and T-0274. **All eight cover reeds and their sensing magnets are drawn where `cover_sensor.py` proves them, with the loop's channels in the lintels, the joint frame and the end segments** (`cad/tests/test_cover_sensors.py` holds the drawing to elec's scripts); every bin, lid, back cover, frame and end segment changed shape, the B-005 and B-006 prints did not. The two back reeds have no holder yet (T-0308); the channels in the bases wait for B-006 (T-0309). **The camera's flat cable is a drawn part, `camera_cable`, socket to socket, on the route of ADR-0013 Amendment 3** (T-0269's route could not be built); `CAM_SLOT` moved in x, the +x strip rail's foot is set back, the floor's guide rib is gone; the 4 mm bend, the folds and the contacts' direction are `[assumed]` until B-001. No headline changed. From qa's supports table (T-0278): `bin_base_board`, `bin_base_pi`, the joint wall's notch and `screen_frame` need supports as drawn (T-0311, now priority 1 because B-006 Part A prints the board base), `photo_station_frame` has a 0.01 mm skin over the card's mouth and `pick_head_mount` is exported upside down (T-0312, with an overhang coupon for B-003). ADR-0027 section 3's order cannot be done with the parts as drawn (T-0310). `cad / build` has 35 min and runs its tests on two workers (T-0307): a new test must not write to a path another test file uses; T-0316 takes four full builds out of `test_build.py`. Ready: T-0311, T-0312, T-0305, T-0308, T-0310, T-0197, T-0316.

> **Status note (R-20261222-0510-synth, 2026-12-22).** Merged: T-0192 (partly met) and T-0254 (partly met); T-0270 sent back (`rework`, priority 1). **Headline added by T-0192: "The wall as units"**: the drawn machine is a 2 × 2 starter, one 1 × 2 add-on column and the end cap; every instance has a `unit`, and `unit_errors()` (in `--check`, so in CI) fails if the starter with the cap is not a whole wall, a second add-on does not fit the first, or an add-on is not exactly `ADDON_KIT` (R15). 118 instances, 55 printed pieces; no part moved. **Both D2F seats are drawn as the datasheet reads** (Z home case 1.75 mm higher, hinge at the rear; tray noses M2 × 8; the hinge 1.25 up, set once in `cad/bought/d2f.py`); the cap's wall-end leaf is 1.8 mm at 69.5. Left: the seam crossings as a test (T-0304, sim), the cart's wall-end switch (T-0305), `assembly.build(columns=n)` (proposed). T-0270's drawing is accepted on its closed branch; it waits on the demo page's 3 MB budget and a regenerated geometry lock. `cad / build` ran 24 min of its 25 (T-0307, qa). Ready: T-0270, T-0274, T-0305, T-0197.

> **Status note (R-20261214-1504-synth, 2026-12-14).** Merged: T-0252 and T-0253 (T-0253 after a merge-only rework, C-1345). **The top guide rail is cut like the track rail (543 + 216 mm per add-on column) and sits on every joint frame's rib; the end cap has no socket and `CAP_RAIL_GAP` is gone** (`top_rail_pieces()`, `frame_rib()`; the tower socket stands `SOCKET_Y_PLAY` off the rail; the follower crosses the seam at x 432). **The lift's stop `bin_tower_stop` (P-032) is drawn in a recess of the tower lid (0 mm up, 1.5 mm down), with 45° lead-ins on every x-facing edge the Z home lever crosses** (`_zhome_line.py`, walked at 2, 3 and 4 columns). No headline changed. The far-edge lead-in is 4.7 mm as drawn and 3.1 in ICD-01 (mech, T-0297); two M3 × 8 for the stop have no register row (T-0285, amended); B-005's two shelf coupons gained a 35 mm³ lead-in (nothing measured changes). Seam step ≤ 0.2 mm and frame shrink stay `[assumed]` until B-006. In progress: T-0192 (#355). Ready: T-0254, T-0270, T-0274, T-0197.

> **Status note (R-20261213-1623-synth, 2026-12-13).** Merged: T-0248, passed. **The cart bridge (`cart_bridge`, P-030, 123.3 × 62 × 72 mm) and the reach motor mount (`reach_motor_mount`, P-029; the two numbers stood swapped here until 2026-12-24, T-0371) are drawn from ADR-0016 Amendment 3 C7**; the lowest-pick test passes and its six expected failures are gone. Three departures from C7, each a judgment call: the mast held by two M5 into T-nuts, the rib notched over two motor screws, the shelf strip not drawn (mech answers in T-0286). The cart plate is drawn 6 mm `[assumed]`; `demo/components.json` says 3 mm `[verified]` (T-0286). The lift nut's listed conflict stays, owned by T-0290. No headline changed.

> **Status note (R-20261213-0914-synth, 2026-12-13).** Merged: T-0251 (after review re-locked a coupon the hook slot changed; `cad / build` was red for that alone). **The joint frame is drawn** (`bin_frame`, P-031, at x 216, 432, 648; a tab down a slot in each top bin's lintel) and the lids and back covers lie between frames: 195.6 mm, and 205.8 / 205.6 in the starter's first column (`bin_lid_first`, `bin_back_first`). 150 instances of 81 parts. Ready now: T-0252, T-0253, T-0248 (rewritten for mech's C7), T-0270, T-0274. Calls C-1268 to C-1272, and C-1289 for the fix made on review.

> **Status note (R-20261213-0606-synth, 2026-12-13).** Merged: T-0269. **The camera's flat cable runs on bay 1's floor top beside the board and goes down through `CAM_SLOT` at y 115 to 118, clear of the cart; the floor is whole behind y 128 and `cad/tests/test_base_fit.py` holds it.** ADR-0013 Amendment 2 and ICD-06 section 1 state the drawn 18.45 mm bosses. `bin_base` and `bin_base_board` did not change. Left: the cable is not a drawn body and has no tagged bend limit (T-0274); the cover sensors' seats wait on elec's T-0275 (T-0270); two bases need supports as drawn (qa's T-0278 scans every piece first). No headline changed.

> **Status note (R-20261211-0624-synth, 2026-12-11).** Merged: T-0190 and T-0202, both passed. **The track motor rides the cart in the drawing** (printed `track_motor_mount` 74.5 × 42.3 × 8 mm, mesh at 0.45 mm backlash asserted; 143 instances of 75 parts); the drawn 50 mm cap is hit at the last column until T-0191 draws the 82 mm one (four accepted exceptions). **The reach's screws are M2 × 5, its plate bolts counterbored, the contact seats follow Adafruit's drawings; part numbers P-027 to P-030 are taken.** Open: the mesh's contact ratio at the far tolerance (0.82; mech, proposed), the mount's fixings and six lift-against-cart interferences (T-0248). No headline changed.

> **Status note (R-20261210-2348-synth, 2026-12-11).** Merged: T-0188, partly met. **Headline changed: what may stand on the machine is 0.45 kg, not 2 kg.** The lid stays 5 mm and the machine 275 mm tall (ADR-0018 Amendment 2; `cover_check.py` holds the figure and fails at 2.0). 8 mm lids would carry 2 kg at 278 mm tall. None of T-0188's drawing was done: the joint frame and per-column lids are T-0251, the top rail in pieces T-0252, the lift's stop tab and the lead-ins T-0253, the switch seats as read T-0254. Review found Amendment 2's slack figure wrong (0.016 mm, not 0.06; corrected in T-0251). T-0152 (demo) was sent back; its accepted edits to `assembly.py` and `bin_shell.py` arrive with its rework.

> **Status note (R-20261210-1827-synth, 2026-12-10).** Merged: T-0183. What stands in the starter's bases is drawn: three base pieces (`bin_base_pi`, `bin_base_board`, the plain `bin_base`), a PETG board tray, and `bin_shell_cam` for the first bin; `cad/tests/test_base_fit.py` holds six parts to mech's layout exactly. The collision sweep's `base_umbilical` exception is gone. No headline changed. Calls C-893 to C-902. Not drawn: the PETG floor patch of bin 1 (T-0190).

> **Status note (R-20261209-2207-synth, 2026-12-09).** Merged: T-0182, after the synthesizer merged `main` into its branch (C-794). **The trays and the input/output bin are drawn as ADR-0016 Amendment 4 places them**: magnet pair and a 4 mm lip, no pop; a seated switch per tray in a new printed `bin_plug` (three per machine), pressed by an M2 grub-screw nose 3.5 mm in from the lever tip; a slotted cradle for the Z home switch on the root block; 251 mm over the lips checked in `bin_shell.verify()`. The sweep's three tray-switch exceptions are gone (0 interferences, 0 stale over 5,669 moves; four accepted conflicts remain: T-0151, T-0183). Found and not fixed: **the Z home lever may rest at b + 19.1 against a ceiling of b + 16.9 at travel height** (T-0228, mech, after T-0151); the tower's Z home stop is not drawn (T-0188 amended); screws and nuts need register rows (T-0205 amended). Calls C-778 to C-782, C-794.

> **Status note (R-20261209-1540-synth, 2026-12-09).** Merged: T-0061, the photo station's bench stand for B-001 (`photo_station`, `photo_station_frame`, `photo_station_frame_wide`; three prints, about 476 cm³; lens at Z 30.0, card in focus at 112.8 mm, strip seats at ±29.9 mm 110.8 mm under the card, the ±60 mm fallback on a second rest). Review rebuilt it and recomputed the optics; eight of nine mutations were caught. **The station in the machine (bay 1's bosses, seats and cable slot, position 19 with no floor) is not drawn: T-0217, after vision's T-0208**, which also reads the camera's drawing through CI (hole spacing, lens offset and cable edge are `[assumed]`) and tightens three weak asserts. From demo's T-0134: 14 bought models in the manifest have no `bom_id` and `tray_eject_spring` still names S-016 (T-0202 amended); `base_umbilical` lies 14 mm into the drop bracket's path (T-0183 amended).

> **Status note (R-20261209-0523-synth, 2026-12-09).** Merged: T-0187, the base joint (two pins, a snap latch released with a 2 mm hex key, a contact seat on both faces, a seam saddle, a leaf under the next rail) and the track rail as 543 + 216 mm; the bow-tie keys are gone, though the line on them further down still says otherwise (T-0202). T-0183 and T-0061 are workable now. Small defects and the contact seat's size: T-0202.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

Written by R-20261204-0805-worker-cad (T-0032). Decisions 1 to 3 rewritten by R-20261204-1506-worker-cad (T-0067)
for the mechanics of ADR-0016: 100 mm levels, lift tower, end cap, bins open above the pockets, track in the base.

> **Status note (R-20261209-0410-synth, 2026-12-09).** Merged: T-0168 (the reach guide and drive of ADR-0016 Amendment 3 are drawn: NEMA 11, MGN7H rail and carriage, 3/32 in flat and shim, three F623ZZ idler pairs on dowel pins, 16-tooth pulley, the belt as an L loop of 472.4 mm, and a new printed `beam_root` block bolted to and hooked over the lift plate; 155 instances of 72 parts; review rebuilt it and reproduced the sweep, tightest 0.99 mm). Review's defects are T-0202: counterbore and carriage holes not read (`[assumed]`), the pulley's tag has no URL, the plate bolts' heads are not drawn and would stand 1 mm into the bins' back plane, ride-together envelopes are not checked against each other, the print note, and part numbers (P-012 is claimed twice). Mech settles the three places the drawing departs from Amendment 3 and the lift plate against the cart plate (T-0203). A dead run's half-drawn base joint is on `origin/task/T-0187`; a new run holds T-0187.

> **Status note (R-20261206-1016-synth, 2026-12-06).** Merged: T-0144 (the screen's frame; review reproduced the bearing area, the cable route 376.5 mm of 457 and 0 interferences in 5,663 moves; found a 92.1 × 16 mm bridge the print note misses and two tags, T-0197). **Sent back: T-0061** (the photo station's stand): the required `demo` check was red on two undrawn parts, and the stand draws lights T-0088 does not decide; it now waits on T-0088.

> **Status note (R-20261206-0920-worker, T-0144, 2026-12-06).** The screen (ADR-0025, O-2) is drawn: a printed frame (no P-number yet, 117.1 × 21 × 149.1 mm, prints standing) holding the 5-inch Touch Display 2 upright on the tower's front, **screwed to the lower tower segment only and 1 mm clear of the upper one**, so stacking still needs no tools and the frame carries nothing between segments. The machine is 21 mm deeper at the tower (the 818 × 247 × 275 enclosure is unchanged). The lower tower segment gains four M3 pilot holes and a 26 × 10 mm cable slot, nothing inside: a held card passes 2.55 mm behind its face in the well. The flat cable's route is drawn (377 mm of the 457 mm cable) and clears every sweep; it runs at x −99 to −83 inside the tower, left of the well (finding T-0144).

> **Status note (R-20261206-0922-synth, 2026-12-06).** Merged: T-0060 (rework) and T-0167. **The pick head is in the blueprint** (cage, plunger, mount plate, peel posts; 141 instances of 61 parts, 54 meshes); the page test that failed now checks the part list, the cage centre, the mount height and the post tips. Head mass 27 g; the carriage hole pattern is `[assumed]` (T-0168 confirms). **T-0167 merged as a decomposition with its first piece: a rack curb with 69 teeth in every bin base (`cad/parts/_rack.py`), none in the tower base.** The rest: T-0187 (base joint, track rail pieces), T-0188 (joint frame, lids, covers, top rail pieces, lid thickness), T-0190 (retriever with the track motor, after mech's T-0189), T-0191 (end cap and tower base), T-0192 (assembly as starter plus add-on, sweep, **this report's headline on how the wall grows**). The wall stays the drawn 3 × 2 until T-0192. T-0144 (the screen's frame) is in progress (#194).

> **Status note (R-20261206-0841-synth, 2026-12-06).** Merged: T-0056 (SolidCraft ran headless in CI, 48 of 48 checks; **not adopted**, build123d keeps every check, ADR-0004 unchanged). **Sent back: T-0060 (the pick head and peel posts).** The drawing is accepted (cage, sprung plunger, mount plate, three posts; every B-002 range asserted) but one page test failed in CI because the head is now five instances instead of one envelope; the rework starts from branch `task/T-0060`. New tasks from mech's merges: T-0182 (the trays, lip and hidden switch as re-placed by T-0165) and T-0183 (what stands in the bases, after T-0167). T-0167 (the wall as starter and add-on column) is in progress (#187).

> **Status note (R-20261205-2131-synth, 2026-12-05).** Merged: T-0147. Drawn and in the blueprint: the mast cap with a two-bearing roller, drop-in sockets and end saddles, 800 mm rails, the 236 mm column (137 instances of 56 parts, 49 meshes; sweep 0 interferences). **ADR-0027 (merged the same run) cuts the rails into per-column pieces and moves sockets, stops and saddles into each column: T-0167, after mech's T-0166.** The cap, roller and column should survive. To draw next: the reach guide (T-0168, after T-0164); Amendment 4's tray hold after T-0165.

> **Status note (R-20261205-1745-worker-cad, T-0147, 2026-12-05).** Tyler's override O-3 is drawn (ADR-0016 Amendment 2):
> **a printed mast cap (new part `mast_cap`, P-012 proposed) carries a roller of two MR52ZZ bearings on a 2 × 10 mm pin
> that runs in the top guide rail's bottom slot**, and the blueprint shows it riding along the rail with the track. Both
> rails are 800 mm and **drop straight down into open sockets**: a 40 mm socket with ledge, pad, web, snap and stop in each
> top end segment (T-0121's rib in the rear slot is gone), an end saddle with a stop in each end base. The column is
> 236 mm. Checked in CI: the follower touches the rear lip over the whole track travel and nothing else, the cap sits in
> the column's slots, the tower socket's printing gusset clears the lift screw by 4.8 mm. **A lid now carries 2.3 kg**
> `[derived from assumed]` (limited at its centre; 3.5 kg on its rear edge). The top guide's lever as drawn is 202.6 mm,
> not 240, so the follower's give uses 0.54 of TH-H2 (was "under half"): finding T-0147.

> **Status note (R-20261205-1624-synth, 2026-12-05).** Merged: T-0124 (the covers, O-1). Review: sensor seats are not drawn (after T-0071); the lid boss sits 1 mm from Amendment 2's socket and the lid's load limit is nearer 2.2 kg (T-0147 amended; ADR-0018 is amended by T-0153).

> **Status note (R-20261205-1516-synth, 2026-12-05).** Merged: T-0112. The retriever is in the manifest as 19 `designed` envelopes riding their axes (93 instances of 50 parts, 43 meshes); a part file that is not in the manifest now fails the build. Still boxes the real parts must fit inside, not the parts. Next: T-0147 (the top-rail roller and sockets), T-0124 (covers, back in the queue), T-0144 (the screen's frame).

> **Added by R-20261204-1828-synth (2026-12-04).** The retriever now exists as an envelope assembly (T-0068,
> `cad/parts/retriever_envelope.py`): 584 part pairs checked at every pocket and the well, with and without a card,
> no overlap; smallest clearance 0.2 mm (a held card past the separator lip, guided), 1.0 mm otherwise. The tower
> (120 mm) and cap (50 mm) widths hold with 1.2 and 4.2 mm spare. It found four things ADR-0016 must change (mech,
> T-0055 and T-0069) and a reach limit of 108.2 mm with a card held (fw, T-0109). Bought-part sizes in it are `[assumed]`.

> **Status note (R-20261205-1546-worker, T-0124, 2026-12-05).** Tyler's override O-1 is drawn (ADR-0018): the five
> lid plates and three back covers (one per column, replacing six back panels) lift off, each on two pairs of 6 × 3 mm
> magnets, 32 in all, retained against partners in printed keepers inside the top guide rail or in a boss on the top
> end segments. **Lids are now 5 mm thick, so the machine is 275 mm tall (was 273).** Decision 1 gains "How the covers
> come off". Finding T-0124 lists what ADR-0018 asked that could not be drawn as written (pair gap, overlapping seams,
> the sensor).

> **Status note (R-20261205-0802-synth, 2026-12-05).** Merged: T-0121. Land webs (3 mm) in every bin's lintel, section stiffness ×9.9 `[derived from assumed]`; top-only tower and cap segments carry the top rail's end seats; lids are rib-only; assembly prop P-011; B-005's coupon re-locked with the bin's own web. Review notes: without the travel rule 564 swept moves hit the webs (the finding says 5); at an 800 mm rail the seats engage 14 mm. `cad/bought/` now holds demo's models of bought parts (ADR-0026).

> **Status note (R-20261205-0156-synth, 2026-12-05).** B-005 (shelf joint) is written and its coupon is in
> `cad/coupons/` (T-0095). Tyler's overrides of 2026-12-05 change how covers are fixed (O-1, magnets: T-0124 after
> T-0070) and ask for every part as it really is (O-4: T-0112, now P1, puts the drawn retriever in the manifest). The
> demo page now consumes `assembly.json` directly (T-0080) and the collision sweep runs on every change here (T-0081).
> 2020 slot opening is 6.0 mm, not 6.2 (T-0077).

> **Status note (R-20261204-1903-synth, 2026-12-04).** New since the note below: `cad/assembly.py` exports an
> assembly manifest and 17 meshes for the blueprint (T-0079; 35 parts, 80 instances, 12 not yet placed), with a
> static interference test. The retriever is still placeholder boxes in it (T-0112). Writing the assembly guide
> found that nothing drawn holds a window pane, pieces carry no ID or front mark, and the five lid plates are joined
> only by the top guide rail's snaps (`lanes/docs/findings/T-0106.md`; lids are mech's T-0093).
>
> **Status note (R-20261204-1757-synth, 2026-12-04).** Decisions 1 to 3 are as drawn and checked in CI. Three things are still open
> around them:
> - The 3D demo and the twin still show the earlier shell (244 mm deep, solid sides, a push tab on the tray) until
>   T-0080 draws the demo from these parts.
> - Whether an upper bin stays on the front shelf (lintel and clips) is `mech`'s to confirm in T-0093; the sag
>   figures are calculations on assumed PLA until bench request B-005 (T-0095) is printed and loaded.
> - ICD-01 still says 244 mm (T-0094); ADR-0016 and the mech report say 247 since T-0093.
> - **2026-12-05 (T-0093 merged):** `mech` kept the front shelf and added a 3 mm web on each land between front
>   pockets, end seats for the top guide rail on the tower and cap, a 59 mm assembly prop, and a rule that a carried
>   card crosses the wall only over the rear row. None is drawn yet: T-0121. B-005 must test the webbed joint.

> **Status note (R-20261205-0156-worker, T-0121, 2026-12-05).** ADR-0016 Amendment 1 is drawn and checked in CI:
> a 3 mm **web on each land between front pockets** (the neck's section is 9.9 times stiffer as drawn; the amendment
> relies on 5.5), **end seats for the top guide rail** on new top tower and cap segments (`bin_tower_top`,
> `bin_cap_top`; the lids now only steady the rail with plain ribs), and the **assembly prop P-011** (`bin_prop`).
> Both CAD checks now sweep a held card along the wall only over the rear row, and fail if a card carried along the
> front row would ever stop meeting a web. Status stays Proposed. Tyler's override O-3 (2026-12-05, PR #107: the top
> rail must visibly do something) is not answered by this: the follower on the mast and the joints of both rails are
> the next step (finding T-0121).

## Summary

This lane turns the machine into printable parts, written as code and built by CI into print files that are rejected
if they would not fit the A1. The whole printed shell of the 3 × 2 machine is now drawn as eighteen distinct pieces, and CI
assembles all 60 of them and checks that nothing overlaps, that the outside is 850 × 247 × 275 mm, that no side has
an opening, that each of the eight magnetic covers comes off on its own, and that nothing printed stands where the
retriever travels. **The machine is drawn as a 2 × 2 starter, one 1 × 2 add-on column and the end cap (T-0192): CI checks
that the starter is a whole machine with the cap on its own right face, and that a second add-on fits the first.** **Nothing has been printed**: every fit is
`[assumed]`. Look first at decision 2: because the retriever's beam now crosses from bin to bin, **an upper bin can
only be held along its front edge**, like a shelf. That is drawn and it closes, but it is the weakest thing in this
lane and it needs either a test print or a change in how the retriever moves.

## Headline decisions

### 1. Overall form of the finished machine

Chosen: closed, stackable bins on a base, under a lid of five plates (your direction, ADR-0015), with a slim lift
tower at the left end and a cap at the right (ADR-0016). The lid plates and the back wall lift off by hand, held by
magnets (your override O-1, ADR-0018). Front view, then a side view of one column with the front on
the left:

```
 ┌───────┬──────────────┬──────────────┬──────────────┬───┐  lid (5 plates, lift off)
 │ lift  │ ▭ ▭ ▭ trays  │   window     │   window     │   │
 │ tower ├──────────────┼──────────────┼──────────────┤cap│  two levels of 100 mm
 │       │   window     │   window     │   window     │   │
 ├───────┼──────────────┼──────────────┼──────────────┼───┤
 │              base: track, pump, valve, boards          │  70 mm
 └───────┴──────────────┴──────────────┴──────────────┴───┘
   120        216             216            216        82   = 850 mm

        ┌─────────────────────────────────┐  lid plate: lies on the top guide rail at the back
        │▛▀▘ lintel                 ░░░░░░│
 trays ◀┤▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁   ░mast░│◀ back cover: one per column,
        │▛▀▘        beam travels    ░░░░░░│  base to lid, lifts off
 window ┤▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁  corridor│
        ├────────────────────┬────────────┤
        │ pump, valve, boards│ track rail │  base, open along the back from end to end
        └────────────────────┴────────────┘
         3 + 194 mm of pockets + 47 + 3   = 247 mm
```

| | Value | Tag |
| --- | --- | --- |
| Outside of the MVP machine (3 bins wide, 2 high) | 850 × 247 × 275 mm | [measured on the assembled solids: `verify()` in `cad/parts/bin_shell.py`]; inputs [assumed], `simulation/twin/params.py` |
| Width | 120 tower + 3 × 216 + 50 cap | [assumed] ADR-0016 |
| Depth | 3 front wall + 194 pockets + 50 corridor, of which the last 3 is the back cover | [assumed]; ADR-0016 says 244 and T-0065 drew 250, see finding T-0067 |
| Height | 70 base + 2 × 100 + 5 lid | [assumed] ADR-0016; lid 5 mm since T-0124 |
| Largest printed piece | 216 × 247 × 71.6 mm (base) | [measured: `cad/manifest.lock.json`] |

What differs from the concept sketched in ADR-0015, each forced by geometry:

- **The rear wall is separate back covers, one per column of bins, base to lid** (T-0065, ADR-0018). The mast sweeps
  the whole corridor, so nothing can join a bin to a wall behind it. The tower and cap are the exception: they are
  one U-shaped piece per level.
- **A bin is no longer a closed box by itself** (ADR-0016, T-0067). Above its pockets it has only a front wall and a
  16 mm deep hollow beam behind it (the lintel). The machine is closed; a single bin is open at both sides and on top.
- **The ends are closed** by the tower and the cap. CI looks through every side of the assembled machine and fails
  on any opening wider than about 2.5 mm.

**How the covers come off (your override O-1; ADR-0018, drawn by T-0124).** Eight pieces lift off by hand, with no
tool and the machine still plugged in: the three lid plates and the tower and cap lids (straight up), and the three
back covers (tilt the top back about the foot, lift off). Everything else carries something and stays.

| | Drawn | Tag |
| --- | --- | --- |
| What holds a cover | Two pairs of 6 × 3 mm disc magnets per cover, 32 in the machine (one pack of 50). The magnets retain; they locate nothing and carry nothing | size [verified: apexmagnets.com, 2026-12-05]; register row S-041 proposed |
| Lid plate | Lies on the bin's front and on the top guide rail's top face; a rib in the rail's slot locates it; a lip under its rear edge overlaps the back covers' heads on the inside. Its partner magnets sit in printed keepers under the rail slot's lips: 2.1 mm apart, about 2.8 N a pair; 8.6 N to lift the heavier lid plate | [derived from assumed: `lanes/cad/magnet_pull.py`] |
| Back cover | Stands on the base's rear wall, on two tongues; two bosses at its head bear on the rail's back face, with magnets opposite keepers in the rail's rear slot; stops 1.0 mm under the lid, so the lid never lands on it; 5.5 N to pull off | [measured in CAD]; force [derived from assumed] |
| Tower and cap lids | Lie on their segment's walls; partners in a boss on the outer wall, 1.0 mm apart; about 12 N to lift | [derived from assumed] |
| Seams between back covers | Plain butt joints with a 0.4 mm slit: an overlap would trap one neighbour | [measured in CAD] |
| What may stand on a lid | **0.45 kg anywhere on top, long term** (T-0188, ADR-0018 Amendment 2): the lift's ±0.5 mm and HOME's trips under a lid share the 1.9 mm of room with the lid's sag. Lids stay 5 mm (275 mm tall); 8 mm would carry 2 kg for 3 mm of height | [derived from assumed PLA stiffness and the lift's budget, `lanes/mech/lift_tolerance.py`] |
| A cover off | A sensor loop stops motion (ADR-0018); its seat waits on elec choosing the sensor: next to a fixed magnet a reed is always closed (finding T-0124) | — |

Why: it is what you asked for; the changes are the smallest that make it buildable. Evidence: findings T-0065,
T-0067 and T-0124. Judgment call? The form is yours; the back cover, the lintel, the 247 mm depth, the 5 mm lid and
where the magnets sit are judgment calls.

### 2. Bin shape and how the wall grows

Chosen: one bin is a 3 × 2 block of card pockets, 216 mm wide, 197 mm deep, 100 mm per level, each pocket holding
100 cards. Two variants: the storage bin (front window) and one input/output bin (three pull-out trays for feed,
retrieved and reject piles), which must sit on the top level.

**How a bin above is held.** The retriever's beam runs just under each level's ceiling and travels the whole wall,
so nothing may stand above the pocket walls anywhere behind the first 18 mm. The side walls that used to carry the
bin above are gone. The bin above therefore stands on the lintel of the bin below: a strip 19 mm deep along the
front. Its weight would tip it backward, so three printed wedge clips per bin, pushed in from the front, hold its
front edge down. No screws, no tools.

| How it grows | Joint | Tag |
| --- | --- | --- |
| Upward | The bin above sits on the lintel, located by two tongues, held down by three wedge clips (about 75 N of pull between them with every pocket full). A 3 mm web on each land between front pockets ties the thin neck under the lintel to the lintel. A loose printed prop (P-011) holds the bin level while its clips go in | [derived from assumed]; not printed. B-005 tests it |
| Sideways | **One 1 × 2 column at a time, from the right (ADR-0027, Tyler's O-5; see "The wall as units" below).** Bins touch; neighbouring bases join at each seam by two tapered pins and a snap latch, with a contact half on each face and a seam saddle under the next track rail piece (T-0187). Pocket spacing stays 72 mm across bins. Take off the cap, push on the base, stack the two bins, set the joint frame with its top rail piece, lid and back cover, put the cap back | [assumed]; the grouping and both fits [measured in CAD: `assembly.unit_errors()`] |
| Corridor | A back cover behind each new column, on the base's rear wall and held to the top guide rail by magnets; it goes on last. A third level makes it 300 mm: an extension is joined to it for good (ADR-0018) | [assumed] |
| **The joint frame (T-0251, ADR-0027; two pieces since T-0332, Amendment 4: the post with the plate over the rail, `bin_frame`, stays on the wall; the strut in front, `bin_strut`, is held by two M2 × 5 and lifts out when a column is added)** | **A fixed printed L (P-031 and P-033) at every column's right edge, the last one against the cap: a 20 mm strut in the lids' plane from the bin fronts to the top rail, and a 20 × 6 mm post down the back, standing on the two bases' rear walls 3 mm proud of the covers (machine 254 mm deep lip to post). The strut hooks into both top bins by a 3 mm tab down through a slot in each lintel's top plate (x 2 to 10.2 from each bin end), bearing on the lintel's rear wall at y 14.4: that is what takes the mast's backward push. Lids and back covers lie between frames: 195.6 mm wide in an add-on column, 205.8 / 205.6 in the starter's first (from the tower), so adding a column replaces no cover. The cap's lid is 71.8 mm and its rear walls are notched for the last post. 33 and 25 g; they print flat as 205 × 47 × 22 and 218 × 20 × 11** | [measured in CAD: `bin_shell.verify()`, `cad/tests/test_covers.py`]; frame give [derived from assumed] ADR-0027; B-005 measures the bin fronts |
| The two bought rails | Both are cut at the column faces: 543 mm in the starter (x −111 to 432) and 216 mm per add-on. The track rail drops onto two saddles in each base and its end rides onto the wedge rib of the seam saddle before it; a leaf pushes it toward the tower. The top guide rail's starter piece stands in the top tower segment's socket and is held by the joint frames' ribs; an add-on's piece is snapped on its frame's rib and goes on with the frame (T-0187, T-0252). The cap carries no rail | piece lengths [derived: `bin_shell.track_rail_pieces()`, `top_rail_pieces()`]; slot sizes of the rail [assumed], not looked up |

**The wall as units (T-0192, 2026-12-14).** The drawn machine is no longer one 3 × 2 wall. `cad/assembly.py` gives
every instance a `unit`, lists the units in the manifest (`wall.units`, copied into `demo/cad_positions.json`), and
fails the build if the grouping is not true of the drawing:

| Unit | What it is | Along the wall | Instances (printed) | Tag |
| --- | --- | --- | --- | --- |
| `starter` | The lift tower, columns 0 and 1, the retriever, the screen, the photo station, everything in the bases, both rails' 543 mm pieces. The smallest machine: 634 mm wide with the cap on its right face | x −120 to 432 | 137 (61) | [measured in CAD] |
| `addon-1` | One 1 × 2 column: a plain base (rack, seam saddle, leaf, contact halves), two storage bins with windows, three clips, the joint frame in two pieces, a lid and a back cover with four keepers, a reed clip, ten magnets and two reeds, a 216 mm piece of each rail. **No tray, no electronics, no wiring but the two reeds** | x 432 to 648 | 31 (17) | [measured in CAD]; the kit is `assembly.ADDON_KIT` |
| `cap` | Cap base (rack stub, striker), two segments, lid, four magnets. Moves 216 mm right for each column added | x 648 to 730 | 8 (4) | [measured in CAD] |

Outside width 634 / 850 / 1,066 mm at two, three and four columns `[derived: wall.grows; ADR-0027 section 7]`. What
the build checks (`assembly.unit_errors()`, `cad/tests/test_units.py`, each shown to fail when broken): nothing of a
unit reaches left into the unit before it, and nothing reaches right by more than the seam tongue's 12 mm, so a
column goes on and comes off sideways (the order: ADR-0027 Amendment 3, T-0310: the last joint frame waits on the lid
beside it, the prop is used); an add-on is exactly its kit and nothing bought but rail and cover magnets
stands in it (R15); **the cap moved 216 mm left onto the starter shares no volume with the starter** (the
three-column drawing only ever shows it against an add-on); **a second add-on beside the first shares nothing with it
but the first's standing leaf**, which folds under the next rail by design. The cart's wheels and the top follower
pass x 432, where both rails are cut, in 912 of the collision sweep's 5,518 exhaustive segments and 28 of the demo
session's 167 `[measured: simulation/blueprint/collide.py on this branch, 2026-12-14]`. **Not shown by any of this:**
that printed joints close, hold and line the rails and the rack up (B-003, B-005, B-006), or the retriever's moves at
two and four columns in the sweep (it runs at three; proposed to `sim`).

**The weak point, stated plainly.** Without the webs a full upper bin (600 cards) would hang about 0.4 mm at its
back edge, 0.7 mm if PLA creeps to half its stiffness, and move about 0.2 mm between empty and full: two thirds of a
card, and the machine counts cards by height. With the webs (ADR-0016 Amendment 1, drawn by T-0121) the drawn neck
section is 9.9 times stiffer; taking only 5.5 of that, the back edge hangs about 0.13 mm after creep
`[derived: shelf_sag() and neck_second_moment(); PLA stiffness assumed]`. The webs stand where a card carried along
the front row would pass, so **a card on the cup crosses the wall only over the rear row** (the travel rule, firmware
T-0122, twin T-0123). This is arithmetic, not a measurement: bench request B-005 (T-0095) prints one bin column and
loads it with real cards.

The pocket inside is 64.9 × 90.3 mm for a 63.5 × 88.9 mm card, with a 2.5 mm funnel at its mouth `[measured on the
built solid: finding T-0057]`. A tray slides 97 mm out of the front so the whole pile is outside the machine; it
hangs on two runners that reach into the pocket behind. The tray no longer has a tab for the retriever to push:
ADR-0016 releases a latch instead, and the tab stood where a carried card passes.

Why: one bin shape, no fasteners, every piece fits the printer without splitting, and the retriever has a clear
path that CI checks. Evidence: findings T-0057, T-0065, T-0067. Judgment call? Yes: see the table below.

### 3. Materials, number of distinct printed parts, print time and filament

Chosen: **PLA** throughout, PETG only where heat matters (near motors and the camera, RK-11); that list is not yet
drawn up. Eighteen distinct printed pieces for the shell, plus the assembly prop; the pick head (T-0060) and photo
station (T-0061) add more.

| Piece | Per MVP machine | Solid volume each |
| --- | --- | --- |
| Storage bin | 5 | 455 cm³ |
| Input/output bin | 1 | 393 cm³ |
| Tray | 3 | 34 cm³ |
| Back cover (one per column) | 3 | 129 cm³ |
| Lid | 3 | 268 cm³ |
| Base | 3 | 346 cm³ |
| Base key (gone since T-0187: the bases join by pins and a latch; this table is not yet recounted) | 0 | — |
| Window pane (clear PETG) | 5 | 7 cm³ |
| Wedge clip | 9 | 0.1 cm³ |
| Tower segment (lower) | 1 | 144 cm³ |
| Tower segment, top: with the rail's end seat and the lid's magnet boss | 1 | 147 cm³ |
| Tower lid | 1 | 147 cm³ |
| Tower base | 1 | 236 cm³ |
| Cap segment (lower) | 1 | 102 cm³ |
| Cap segment, top: with the rail's end seat and the lid's magnet boss | 1 | 105 cm³ |
| Cap lid | 1 | 61 cm³ |
| Cap base | 1 | 156 cm³ |
| Magnet keeper (inside the top guide rail) | 12 | 0.4 cm³ |
| Reed clip `bin_reed_holder` (in the top guide rail's rear slot, one a column; T-0308, not in the count below) | 3 | 0.6 cm³ |
| Assembly prop P-011 (a tool, not in the machine) | 1 | 51 cm³ |

Volumes `[measured: cad/manifest.lock.json]`. 60 pieces, about 6.1 litres if printed solid, which would be 7.6 kg of
PLA at 1.24 g/cm³ `[derived; density assumed]`; real prints use infill and will be well under that. **Print time and
real filament use are not known**: no slicer runs in CI yet. About twenty of the pieces are large, so expect days of
printing, not hours `[assumed]`.

Why: PLA is the A1's default and the easiest to print accurately. Evidence: `human/REVIEW.md` C-09; findings T-0065,
T-0067. Judgment call? Yes (C-09).

**Printed-part numbers (T-0202).** ADR-0012's `P-` table ends at P-011 and moves the docs lane's fifteen proposed
shell-piece IDs (finding `lanes/docs/findings/T-0106.md`) up by one, to **P-012 to P-026**. The mast cap had taken P-012
and the root block P-026, so both clashed. Allocation, proposed to `sys` for ADR-0012's table:

| ID | Part | Drawn in |
| --- | --- | --- |
| P-012 to P-026 | Kept for the docs lane's fifteen shell pieces, as ADR-0012 says; `cad` maps them piece by piece when the shell list is recounted (the base key is gone, the seam pieces changed) | `cad/parts/bin_shell.py` |
| P-027 | Mast cap (was "P-012 proposed") | `cad/parts/mast_cap.py` |
| P-028 | Beam root block (was "P-026 proposed") | `cad/parts/beam_root.py` |
| P-029 | Reach motor mount (ADR-0016 Amendment 3 C7) | `cad/parts/reach_motor_mount.py` |
| P-030 | Cart bridge (ADR-0016 Amendment 3 C7) | `cad/parts/cart_bridge.py` |
| P-031 | Joint frame `bin_frame` (ADR-0027 section 2): one per bin column | `cad/parts/bin_shell.py` `build_frame()` (T-0251, T-0332) |
| P-032 | The lift's stop `bin_tower_stop` (ADR-0016 Amendment 4 D4): tab, arm and slotted leg under the tower lid, one | `cad/parts/bin_shell.py` `build_tower_stop()` (T-0253) |
| P-033 | The joint frame's strut `bin_strut` (ADR-0027 Amendment 4): one per bin column | `cad/parts/bin_shell.py` `build_strut()` (T-0332) |
| P-034 | Loop arm: the track loop's moving end, on the cart | `cad/parts/loop_arm.py` (T-0406) |
| P-035 | The mast loop's foot, over the track motor | `cad/parts/mast_loop_foot.py` (T-0406) |
| P-036 | Lens film holder: the cap on the camera's lens holder and the ring that turns the film in it | `cad/parts/lens_film_cap.py`, `lens_film_ring.py` (T-0472) |

Next free: **P-037**.

## Free to change without re-approval

- Every clearance and fit: card-to-pocket gap, tongue and groove, clip taper, runner play, key fit, rail seats.
- Wall thicknesses, the lintel's section, webs, chamfers, where tongues, clips and keys sit.
- How the bin above is held down (wedge clips, screws, a hook), as long as stacking needs no more than a push.
- The window's size and position, and whether its pane is printed or cut from sheet.
- Tray internals: runner section, tail length, how it latches.
- Ports, saddles and mounts inside the base; how pieces are split into files; print orientation and settings.
- Whether the back cover sits inside the 50 mm corridor (247 mm deep, as drawn) or behind it (250 mm).
- Where the cover magnets sit, the keepers' shape, the gaps of the pairs, lid thickness within a few millimetres.

## Would need re-approval

- The machine no longer being closed bins that stack, or anything left exposed.
- The feed, retrieved or reject pile no longer coming out to you at the front.
- A change in bin footprint or level height that Tyler would see: pockets per bin, cards per pocket, 216 × 247 × 100 mm.
- The tower or the cap getting wider, or a second tower.
- An add-on column gaining a tray, electronics or wiring of its own, or the starter no longer being a whole machine
  at two columns (ADR-0027, R15).
- More or other pieces coming off than the five lid plates and three back covers, a cover that needs a tool, or bins
  that need tools or fasteners to stack.
- Posts, rails or brackets that show from outside, if the shelf joint turns out too soft.
- A printed piece that needs a printer larger than the A1, or a main material other than PLA.
- More than about twenty distinct printed pieces for the whole machine (the shell is fifteen; the earlier limit of
  a dozen was written before the tower and cap existed).

## Supporting ADRs and findings

- `docs/decisions/ADR-0004-cad-toolchain.md` — build123d 0.13.0, one file per part, size and geometry lock in CI.
- `docs/decisions/ADR-0015-enclosed-modular-bins.md` — the enclosed form, trays, unbroken lid.
- `docs/decisions/ADR-0016-bin-module-mechanics.md` — fixed beam, lift tower, end cap, track in the base, 100 mm levels.
- `lanes/cad/findings/T-0012.md` — toolchain trial.
- `lanes/cad/findings/T-0013.md` and `human/bench/B-003-tolerance-coupon.md` — tolerance test print.
- `lanes/cad/findings/T-0057.md` — pocket mouth.
- `lanes/cad/findings/T-0065.md` — bin, tray, back panel, lid, base.
- `docs/decisions/ADR-0018-access-for-jams.md` and `lanes/cad/findings/T-0124.md` — the covers that lift off and their magnets.
- `lanes/cad/findings/T-0067.md` — open sides, lintel and clips, tower, cap, trough, rail seats, the assembled wall.

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| Parts build from source into STEP, STL and 3MF with no screen, identically in a session and on GitHub | CI job `cad`; STL hashes match the lock (finding T-0012) |
| A part over 250 mm, or one whose shape changed without the lock, is rejected | `cad/tests/test_build.py`, run by CI |
| A 2.5 mm lead-in fits the 72 × 97 mm pitch at 0.7 mm clearance; a card 3.0 mm off centre still enters | Measured on the built solid (finding T-0057) |
| All fifteen pieces are at most 250 mm and one valid solid each | CI job `cad` |
| The 60 pieces of the MVP machine (and its 32 cover magnets) fit together with no overlap; the outside is 850 × 247 × 275 mm | `verify()` in `cad/parts/bin_shell.py`, on every build: 69 touching pairs intersected |
| The machine is closed on all six sides | Same: straight lines of sight through each wall, ignoring slits under 1 mm. Removing one pane, tray or lid makes it fail (finding T-0067) |
| Nothing printed stands in the beam's sweep, the corridor, the tower well or the track trough; the rail seats fit a 2020 rail as assumed | Same; the push tab T-0065 drew on the tray would fail this check |
| Trays line up with the twin's feed, retrieved and reject pockets; an open tray clears the bin below | Same (T-0065) |
| The screen's frame bears on the lower tower segment only, stays 1 mm off the upper one, fits inside the tower's front; the display sits in it touching only at its stand-offs; the flat cable's drawn route reaches the Pi in 377 mm and lies outside every retriever sweep | `verify()` in `cad/parts/screen_frame.py`, run by `cad/tests/test_assembly.py`; the static interference check and the collision sweep (T-0144) |
| Each of the eight covers comes off with the others in place, touches only fixed pieces, and no magnet is in a load-bearing piece; a back cover stops 1.0 mm under the lid | Same (T-0124); `cad/tests/test_covers.py` shows the closure check fails with a back cover missing |

Not proven by any of this: that printed parts fit, slide, wedge or stay stiff. The shelf joint in particular is a
calculation on assumed plastic. Only a print can show that.

## Judgment calls

| Call | Chose | Alternative | Cost to switch |
| --- | --- | --- | --- |
| Filament (C-09) | PLA; PETG only where heat matters | All PETG | Reprint; no design change |
| Rear wall | One back cover per column, base to lid (ADR-0018 made it so; T-0124 drew it) | A panel per bin (needs something fixed half way up, which the mast's sweep forbids) | One part; bins unchanged |
| Lid thickness (T-0124, kept by T-0188) | 5 mm: holds a magnet from below, takes 0.45 kg on top under the lift's budget; 275 mm tall | 3 mm with thinner magnets, about 0.5 kg on top | One constant; reprint five lids |
| Cover magnets (T-0124) | Partners behind the rail slot's lips, 2.1 mm apart (2.8 N a pair) | Partner in the slot opening, magnet on steel | Keeper and two constants |
| Back cover seams (T-0124) | Butt joints, 0.4 mm slit | Overlaps (trap a neighbour); a fixed stile at each seam | A few lines |
| Bin sides | Open above the pockets, as ADR-0016 needs | None with a fixed beam | — |
| What carries an upper bin | Front lintel and three wedge clips, a 3 mm web on each land between front pockets, and the travel rule (mech, ADR-0016 Amendment 1) | The shelf without webs and no rule | One function in `bin_shell.py`; the rule is in firmware and the twin |
| What holds the top guide rail (T-0121) | A pad and a rib into the rail's rear slot, in each top end segment; ribs (no snaps) under the lids | Snaps at the ends; a pin in the rail's end bore | Two functions; two pieces |
| Outside depth | 247 mm: back cover inside the 50 mm corridor | 250 mm (panel behind the corridor, 3 mm more room for the mast) | One constant |
| Tray push tab | Removed | Keep it and carry cards higher | One line; costs level height |
| End modules | One U-shaped piece per level, rear wall included | Front, side and rear as flat panels | Three part functions |
| Joining bins sideways | Keys between bases only | Wider bins with their own joints | Changes pocket positions; twin and demo follow |
| Tray pile height | 1.8 mm higher than a storage pocket | Thin the floor under trays to match | One constant |
| Window | One pane over three slots onto the front row | No window | One block of code |
| Card clearance | 0.7 mm per side | 1.0 mm, with a 2 mm deeper bin | One constant; see finding T-0057 |

Detail in findings T-0065 and T-0067.

## Waiting on the physical world

- **B-003, tolerance coupon** — can be printed now with nothing to buy. Until it reports, every clearance is `[assumed]`
  (0.2 to 0.7 mm depending on the fit) and no scale correction is applied.
- **B-004, measure cards** — until it reports, parts use a 63.5 × 88.9 mm card `[assumed]`.
- **The shelf joint** — B-005 (T-0095, in review): one bin column of each of two bins, loaded with 200 cards.
- No order is needed by this lane. Filament for the full machine will be an order line once a slicer gives real figures.

## Missing decisions (each is a proposed task, not a question)

- The follower that rides the top guide rail and how both rails meet their seats, drawn as real parts (Tyler's
  override O-3, 2026-12-05; proposed in finding T-0121).
- Print time, filament and supports per piece: add a slicer step to CI (proposed in finding T-0012).
- A test print of the joints: lintel and clips, runner in tunnel, key, rail seats (proposed in findings T-0065, T-0067).
- Mounts in the base for pump, valve, boards, the track motor and the belt idler; the barrel-jack hole.
- Which pieces are PETG (RK-11): decide once the pick head and photo station are drawn.
