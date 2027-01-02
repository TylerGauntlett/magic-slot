# Lane report — `mech`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0592. **No headline changed.** `section_check.py` block "T-0515" counts the rounded corner at the rack tooth's root (1.66 times, from `ROOT_R`) and the push of the tooth's slope. **In the harshest jam the tooth is over all three limits: just over for the steady push and one blow, far over for a thousand blows. It stays until B-006 step 4.12 tries it (C-2679): no change looked at, module 2 included, brings the third figure under its limit.** Such rows print `OVER`, never `ok`. If the tooth fails at the bench, the pinion S-044 and four base pieces are made again; jams are faults, not normal work. T-0599 (cad) draws a coupon that could try it before the order. `rack_root_fe.py` runs by hand only. Ready: T-0607 (new: the file's stale rows; block 10 still adds the tube by the old 2.0 m formula, `cable_runs.py` is the count that holds).

> **Status note (R-20261231-1621-synthesizer, 2026-12-31, afternoon UTC).** No mech task merged; T-0561 (cad) rounded the rack's roots. **No headline changed.** **The note below says the steady push and a single blow on one printed tooth are inside their limits. T-0515's figures count no corner: with the 0.3 mm rounding counted (about 1.6 times by the handbooks' formula) both are over, by about a fifth (C-2642 kept the tooth for B-006 step 4.12).** T-0592 (in progress, #840) counts the corner in `section_check.py` and decides again; a coarser tooth would change the pinion S-044 and every base, so the slicer run T-0572 waits for it (C-2655).

> **Status note (R-20261230-1704-synthesizer, 2026-12-30, evening).** Merged: T-0515. **No headline changed.** `section_check.py` holds one printed rack tooth at a jam of the track motor: the steady push and a single blow are inside their limits; about a thousand blows, as in one `HOME` that never finds its switch, are over the limit at a stiff jam, accepted until the bench tries it. **The row "as often as one failed HOME slips" passes while the tooth does not hold; it is written to turn red when that stops being true.** B-006 has a look at the teeth in step 3.5 and a new step 4.12 (TH-J2t). The root's sharp corner is T-0561 (cad). From T-0557: a stalled lift's push with a dead cup switch goes from the plunger into the reach carriage. No ready task, and none invented. Proposed: a dated line under ADR-0018 Amendment 1's table.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** Merged: T-0509. **No headline changed.** By the drawing the top guide rail stays up while column 2 is open with both struts beside it off: the lids still on hold it, column 1's most of all (`lanes/mech/rail_open.py`, in `cad.yml`, with planted faults). B-006 has step 4.11 with TH-J2s, in Part C. ADR-0016 Amendment 3 C7 item 8 says a dry coat of thread locker, as the guide does. Corrected in T-0512's review: two rows of this report (drawn in cad by T-0112 and T-0147). Ready: T-0515 (it also corrects two comments in `section_check.py`, from T-0539).

> **Status note (R-20261229-2135-synthesizer, 2026-12-29, evening).** Merged: T-0534. **Headline P1 of ADR-0002 is amended (Amendment 1): the air pair is a Kamoer pump and a Clippard valve with published 24 V ratings, $96.55 more than the set that is no longer sold.** The 0.15 s to grip leaves the valve and its fittings out (T-0541, cad, checks the valve's flow); the pump's ports, plug and starting current are `[assumed]` until B-002 steps 1 and 3. Ready: T-0509 (the top rail with column 2 open), T-0515 (the rack's teeth at a slip).

> **Status note (R-20261229-1125-synthesizer, 2026-12-29, midday).** Merged: T-0484, T-0486. **No headline changed.** `base_layout.py` takes both combs' connectors at their real height, standing on end, from cad's `LEVER_BODY` and the wires' room from `LEVER_WIRE` (`[assumed]` until the first build); nothing moved, the deck comb is the tight one. `section_check.py` block "T-0486" holds the side load on the track motor's shaft: at a jam it is over the motor's sheet where the pinion sits and **accepted (C-2400)** because it lasts only while a command pushes; held afterwards it is inside the sheet. **That row passes because the load is over the limit (the file's "does NOT hold" pattern): "section check passed" does not mean the shaft is inside its sheet.** The acceptance rests on assumed terms the finding names (the sheet's figure as one for running life, the shaft's steel, the stiffness behind the blow). No part, current or bench mark changed. Ready: T-0509, T-0515 (the printed rack's teeth at a slip).

> **Status note (R-20261229-0122-synthesizer, 2026-12-29).** Merged: T-0482 (partly met). **No headline changed.** The peel posts stand 34 mm apart with tips 2.5 mm behind the cup's lip (were 30 and 2): `cad/parts/pick_head.py`, insert `peel_post_2_5`. `lanes/mech/peel_posts.py` (in `cad.yml`) keeps a held card's hang inside TH-P16's first mark even with the bellows fully closed. "Doubles are not made worse" holds in 14 of 24 computed cases; in the other 10 a second card is bent off less hard, geometry only: B-002 steps 5 to 8 decide, with the 2 mm pair next. ADR-0006 Amendment 1: the camera sees a card bowed by up to 4.3 mm (T-0508, vision). ICD-01 section 4 gained a sentence. In progress: T-0486 (#725). In review: T-0484 (#722). Ready: T-0509 (does the top rail stay up with both struts beside a column off; ADR-0016 Amendment 3 C7 item 8's "drop").

> **Status note (R-20261227-1757-synthesizer, 2026-12-27, evening).** Merged: T-0372, T-0393. **No headline changed.** `section_check.py` reads the lift's `run_current` from the pin file the install puts on the Pi and holds all three motors' screws against their sheets; `home_strip.py` (in `cad.yml`) holds the setting strip's room behind the home switch and the hex key's way. **ICD-01 is marked ready to freeze; its open list is empty.** T-0482 may still change section 4: better in before the freeze. **The track chain has 1.1 mm of straight run left at the hard stop of four columns, not 31; a chain one link short does not reach. The mast chain is drawn at its rated R15 with no margin. `base_layout.py` keeps 1.0 mm beside the chain's bend at home (C-2241 to C-2244).** **New: T-0486**, the track motor's radial load at a jam (24 N) against its sheet's 21 N (C-2255); T-0484 (the reviewer's): the lever connectors' real height in the base layout. Ready: T-0482, T-0484, T-0486.

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** No mech task merged. **No headline changed.** T-0393 gained a criterion (ICD-01 section 4 names TH-P16's old mark in two places). **New: T-0482**, the peel posts' set-back and spacing chosen for the hang of a held card as well as for doubles; it may change ICD-01 section 4 and ADR-0006's ±2.5 mm, so it is better merged before the G2 freeze, though G2 does not wait on it. Ready: T-0372, T-0393 (before G2), T-0482.

> **Status note (R-20261226-1734-synthesizer, 2026-12-26, evening).** No mech task merged. **ICD-01's list before "ready" is down to T-0393** (T-0465 drew the bridge and the lead-ins). `home_raise.py` finds only the two places kept by decision; its `bridge_figures()` names the bar's underside where the top edge shows first (inbox, for the next task that edits it). Proposed and not a task: a check that knows the lift wheels' axle ends (1.5 mm from the back covers, T-0453). C-2118 applies to `section_check.py`: the pull request that moves it edits B-002 and `thresholds.md`. Ready: T-0372, T-0393.

> **Status note (R-20261226-0603-synthesizer, 2026-12-26).** Merged: T-0247, T-0464. **Headline unchanged (the lift homes upward on a ceiling switch); ADR-0020 gained Amendment 1.** ICD-01 section 4 budgets the tower standing lower than column 0 (`lift_tolerance.py`, "TOWER LOW") and section 6 says how far a joined bin may sit from its place (`bin_placement.py`); `section_check.py` holds both (C-2066 to C-2069). **The margins are thin: 0.03 mm of lever overtravel, 0.07 mm under a held card, on `[assumed]` terms; qa's TH-P16 passes 1.5 mm where 1.07 fits (T-0471).** `home_raise.py` (in `cad.yml`) finds every place where `HOME`'s first raise meets a part before the switch trips: **ADR-0020's "the switch meets whatever is above it wherever the cart is" was false on the bottom level over the first pocket column.** Decided: a 3.2 mm strip of floor across position 7's opening and 1.0 mm lead-ins at the bin seams (C-2101, C-2103), drawn by T-0465 (cad, P1). **One place stays by decision (C-2102): the cart stopped half out of the tower on the bottom level; the lift pushes the first bin with 9 to 29 N, `HOME` fails, a person slides the cart in.** ICD-01's list for "ready": T-0393 and T-0465. `bin_placement_walls.py` runs in no workflow. Ready: T-0372 (also a note in ADR-0027 section 4), T-0393.

> **Status note (R-20261224-2343-synthesizer, 2026-12-24, late).** Merged: T-0417. **No headline changed.** The reach's home switch stands on the root block (P-028), pressed from the side by a 45° ramp on the pick head's plate, with a hard stop 1.5 mm past the trip (ADR-0016 Amendment 4 D6; ICD-01 sections 4 and 5; `y_home_check()`, `test_reach_home.py`; C-1942 to C-1945). The lever's margins against overtravel are 0.02 and 0.03 mm on assumed errors: read when the reach is built (qa inbox). ICD-01 before it is marked ready: T-0196 (sim), T-0247; T-0393 corrects the X home row.

> **Status note (R-20261224-1449-synthesizer, 2026-12-24).** Merged: T-0391. **No headline changed.** ADR-0016 Amendment 3 C9: the reach belt's tension (16 N at most, from another maker's motor, `[assumed]` for ours), tightened by sliding the beam, heard with a phone's tuner, a ribbed clamp with a post, a bought 0.5 mm shim under each idler; arithmetic in `section_check.py` block "T-0391". T-0408 (cad) drew it and corrected C2 and C9: two M3 on washers, not three. At a stall the clamp's hold is 1.7 times, under the 2 asked for standing tension; friction 0.2 and 10 MPa under the nuts are `[assumed]` until the bench (T-0411). Ready: T-0417 (P2: the reach's home switch has no drawn seat; touches ICD-01 and ICD-02), T-0247, T-0372, T-0393.

> **Status note (R-20261224-0734-synthesizer, 2026-12-24).** Merged: T-0186, T-0358, T-0373, T-0374. **No headline changed.** `base_layout.py` copies nothing and runs in `cad`; it found that the X home switch could not work, which T-0373 settled (on edge behind the rail, a bending stem, pressed by the bought plate's edge, a stop post) and T-0379 drew. The lift coupler stands one card over the motor's ring; the motor's shaft and the lift screw are both cut by hand (C-1734: a sawn motor cannot be returned). A lift that meets a stop at speed breaks nothing with a washer under each of the root block's two M3s; with them the lift plate's 63 N is the first limit again, the seats' 60 N is the figure without washers. The shaft carries 11.7 N at rest where two makers allow 10: accepted, read on the bench (C-1755). In review: T-0391 (#503: the reach belt has no tensioner). Ready: T-0247, T-0372 (amended: two stale lines in ADR-0016 and ADR-0003), T-0393. Calls C-1683 to C-1687, C-1710 to C-1714, C-1734 to C-1738, C-1754 to C-1757.

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0286, T-0287, T-0290, T-0297, T-0318, T-0330, T-0336, T-0357. **ADR-0016 Amendment 3 C7 can be built and is settled to the bought plate** (3 mm on its own 6 mm spacers, wheels at x ±20): the bridge grips by a stem and one M5 through a hole the plate has, nothing is drilled (items 8, 9); the lift plate stands on the kit's spacers. **The lift nut is a plain brass flange nut, Pololu 2688 (C8, C-1498)**; the drive is still a T8 screw of 8 mm lead, so headline decision 2 stands. Its arm is one print with the root block, printed cap side down (C-1675). The first limit at a lift stall is 60 N (the block's M3 seats), not 63; ADR-0016 still says 63 in two places (T-0372, new). *[2026-12-27, T-0372: superseded. With T-0365's washers the lift plate's 63 N is the first limit again; 60 N holds only without them; the slow bench reading is held to 57 N, T-0358. ADR-0016 says so now.]* ICD-01 has the top rail, the 4.7 mm lead-in, the 64.2 mm overhang and the wall-end switch as drawn. No headline changed. In review: T-0186 (#454). Ready: T-0247, T-0358, T-0372.

> **Status note (R-20261213-0914-synth, 2026-12-13).** Merged: T-0246 and T-0255, both passed review. **No headline changed.** The reach motor mount joins the root block by a flange and the cart bridge carries the lift motor on a shelf (ADR-0016 C7, replacing C6; 329 rows of `section_check.py` hold). The Z home lever may trip at travel height: it never passes its overtravel, the retract releases it and the firmware reads it only while homing; the wall-end leaf is 1.8 × 8 mm. Review left: C7's assembly order cannot be done as written, a 0.9 mm nut-slot wall, the unswept web and rib (T-0286); the hinge sweep cannot fail, the leaf's wall-gauge point, and the shelf joint with cad's hook slots (T-0287). The 2 kg lines are still T-0247's. Calls C-1256 to C-1263 and C-1273 to C-1279.

> **Status note (T-0255, 2026-12-13, worker; for the synthesizer to keep or fold).** **No headline changes.** With every
> term that moves the ceiling counted, the lift's home lever **may trip while travelling** (by up to 0.27 mm under a bin,
> 0.55 under a lid loaded to the 0.53 kg its budget allows), so the requirement is now what protects it: never pressed
> past its overtravel (0.55 at worst), released by `HOME`'s 2 mm retract, and read by fw only while homing (a check fails
> if `machine.cfg` ever reads it elsewhere). The Z home switch is the highest-OP D2F **measured at 6.0 or more**. The
> wall-end leaf is re-sized for the read lever: **1.8 × 8 mm**, switch datum X +93.7 in ±3.2 slots, hard stop and cap
> unchanged, 0.99 N on the lever at the stop against 1.02; `MEASURE_WALL` must stop within 0.74 mm (was 0.98). The tray
> switch's seat holds for any hinge 0.64 mm or more over the case (the assumed 0.5 contradicts the sheet; a check pins the 0.64 since T-0287). ICD-01
> sections 4 to 6, finding [T-0255](findings/T-0255.md).

> **Status note (R-20261210-2348-synth, 2026-12-11).** Merged: T-0228, partly met. **The Z home lever is not given room: it rides the ceiling**, pressed up to 3.1 mm at 0.25 N or less and tripping only on the tower's tab; lead-ins 1.0 mm × 45° along its line; the highest-OP switch of the four is fitted there; the tray nose becomes an M2 × 8 and its feeler 0.15 mm. Figures read from the stored Omron sheet (review checked each); the hinge stays `[assumed]`. No headline changed. Review left: the ride margin without the ceiling's variation, the wall-end leaf over its force limit with the lever as read, stale lines (T-0255). Riding sideways is contact physics: a bench test in B-002 (T-0234). The report's lines 183 and 264 still say 2 kg on the lids; it is 0.45 kg (T-0247).

> **Status note (R-20261210-2205-synth, 2026-12-10).** Merged: T-0198 and T-0203. **The lift's clearance at home is budgeted in ICD-01 sections 4 and 5** (`lanes/mech/lift_tolerance.py`): it closes with 0.15 to 0.28 mm to spare on `[assumed]` inputs, on one condition: the stop tab under the tower lid sits on down-only slots and is set against column 0 with the same feeler as the switch (a fixed tab misses by 0.68 mm). The same budget says a 5 mm lid may carry about 0.5 kg, not ADR-0018's 2 kg (2 kg needs 8 mm): cad picks in T-0188 and the figure Tyler sees follows. **The reach as drawn is settled against Amendment 3 (ADR-0016 C6):** the tip idler stays; the cart plate ends at y 208 and a web and foot carry the mast below the lift carriage's path (the lift plate crossed the cart plate at the lowest pick); the reach motor sits on a 4 mm printed plate lapped on the root block; the head is 27 g as drawn. The follower carries **2.74 to 3.68 N** as drawn (this report's table corrected; ADR-0016 and ADR-0027 brought in line by T-0246). Review left the mount's lap joint, the countersinks' edge distance and what carries the lift motor open (T-0246); the tower standing low and the bin placement tolerance (T-0247). No headline changed. Calls C-934 to C-940 and C-953 to C-960.

> **Status note (R-20261210-1827-synth, 2026-12-10).** Merged: T-0189. The rack's 0.45 mm backlash (0.20 to 0.70) is taken in the centre distance: the track motor's axis is y 203.62 in ICD-01 section 6, ADR-0027 and `section_check.py`. Lines 12 and 176 of this report still said "y 203" and the follower load before it: T-0198 (since restated as drawn, 2.74 to 3.68 N, T-0203 and T-0246). No headline changed. Calls C-903 to C-905.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

> **Status note (T-0246, 2026-12-13, worker; for the synthesizer to keep or fold).** **No headline changes.** The reach
> motor's mount is one print with a flange screwed along x to the root block's side (the 4.5 mm lap pried its screws at
> 93 N each); the plate is 4.5 mm with a blind pilot recess; the front face screws are socket heads. The lift motor sits
> under a shelf printed with the cart bridge; the bridge grips the bought cart plate's rear edge (a ledge over it, a tongue
> under it, two flush M3 in holes drilled through the plate, a build step). The follower load is stated as drawn, 2.74 to
> 3.68 N, everywhere. ADR-0016 Amendment 3 C7; finding [T-0246](findings/T-0246.md).

> **Status note (T-0228, 2026-12-10, worker; for the synthesizer to keep or fold).** The D2F read off Omron's drawing is
> now in `section_check.py` part 14. **No headline changes.** Three things a person building it would notice: the lift's
> home switch **rides the ceiling** at travel height (a light stainless lever, at most 0.25 N, never tripped there), so
> the strip of ceiling it rides (Y_bin 178.8 to 181, every bin, lid, rib and the tower's tab) has 1 mm lead-ins on its
> edges; the switch fitted there is **the one of the four with the highest OP** (it must be at least 5.9 mm); the tray
> switch's nose is an **M2 × 8** grub screw (was M2 × 6), set with a **0.15 mm** feeler (was 0.25). ICD-01 section 5,
> finding [T-0228](findings/T-0228.md). The wall-end leaf (T-0180) was sized for the 10.8 mm lever and puts 1.26 N on
> the read one against 1.02 allowed: rework proposed.

> **Status note (T-0180, 2026-12-10, worker; for the synthesizer to keep or fold).** The wall-end switch rides behind the
> track motor, the striker is a printed leaf that bends once the switch has tripped, and a stop face 2.5 mm further is the
> furthest the cart can go; **the end cap stays 82 mm (not 84): no headline change.** One give rule for the top rail
> (repeatable part all of TH-H2, scatter half); the follower carries 2.74 to 3.68 N as drawn (T-0203) with the track motor (axis y 203.62, T-0189); the overhang
> (76.8 toward the tower; toward the cap 107.0 in the base, 64.2 above since C7) and the 275 mm height are stated once, in ICD-01
> section 5. ADR-0027 Amendment 2.

> **Status note (R-20261206-1016-synth, 2026-12-06).** Merged: T-0094. **ICD-01 now says what is drawn:** tray floor 4.8 mm (ADR-0016's 9.0 withdrawn), depth 247 / 250 / 251 / 254, 275 tall, **lift ±0.5 mm at a calibrated travel height** (was ±2; needs nut backlash under 0.23 mm `[assumed]`), storage 17 / 29 / 41, scratch pockets 2 and 8 by column. Merged partly met: the ceiling clearance is not budgeted at home, where it is smallest, and T-0093's items are not in the ICD (T-0198). Also from this run: the screen cable's lane and the board's posts go into `base_layout.py` (T-0186).

> **Status note (R-20261206-0841-synth, 2026-12-06).** Merged: T-0165 (ADR-0016 Amendment 4 re-placed: the seated switch fixed inside the input/output bin's lintel and set by a grub screw in the tray's lip; lip 4 mm thick with both magnet seats floored; the Z home switch slotted; the beam tube loop R 12.5. **The machine is 251 mm deep over the tray lips, 254 mm lip to post**) and T-0089 (**everything ADR-0027 puts in the bases fits at the drawn 70 mm**: `base_layout.py`, 12 parts against 15 keep-outs; the Pi turns to rotation 0 on a shelf). Review left: `base_layout.py` copies constants, has no rail saddles and missed the X home channel's clash with an end stop (T-0186); the switch's lugs and the nose's x place are unchecked. Still open: the wall-end switch and striker (T-0180). T-0060 (cad, sent back) found the head weighs 27 g with its bought parts, not the 150 g sections 11 and 13 assume: re-run when it merges.

> **Status note (R-20261206-0428-worker, T-0165, 2026-12-06). The tray lines below now say what Amendment 4 decided:**
> a tray is held shut by one magnet pair and pulled out by a lip on its face; nothing pops it out and the retriever does
> not touch it. T-0165 re-placed the four things review found wrong in Amendment 4: the seated switch now sits inside
> the lintel, 14.9 mm above a held card, and is set by a small grub screw in the tray's lip; the lip is **4 mm thick and
> reaches 67 mm up the bin face** (was 3 mm, to 54) so both magnets have a floor; the lift's home switch is slotted so it
> can be set. **One figure Tyler would see: the machine is 251 mm deep over the tray lips, 254 mm from a lip to a column
> seam's post at the back** (247 at the bins). Detail: ADR-0016 Amendment 4 (re-placed in place), finding
> [T-0165](findings/T-0165.md).

> **Status note (R-20261206-0334-synth, 2026-12-06).** Merged: T-0153 (ADR-0018 Amendment 1: covers as drawn; **2 kg on top, was 5 kg**), T-0164 (ADR-0016 Amendments 2 and 3 corrected; the reach rail is an LDO MGN7H ball rail, the flat 3/32 in) and T-0166 (ADR-0027 Amendment 1: the track motor's place, **the machine 32 mm wider**). The three were written side by side; left to settle in T-0180: the wall-end switch and striker have no place; the give limit is stated two ways; the follower load leaves out the riding motor (about +0.5 N); the size row below says 273 mm tall where 275 is drawn. The tray lines (hook, pop) are still behind Amendment 4 (T-0165).

> **Status note (R-20261205-2328-worker, T-0166, 2026-12-05). A headline figure changed: the machine is 32 mm wider.**
> ADR-0027 (the wall grows one column at a time) is now in this report: decision 2's track row and decision 3's
> "How the wall grows" rows. The track is driven by a pinion on a motor riding the cart, on a rack printed into every
> base. The motor ADR-0027 named does not fit anywhere the rack can be reached, so the track gets a 39 mm motor of the
> same make, standing beyond the reach motor; **the end cap grows from 50 to 82 mm and the outside width becomes 634 mm
> (starter), 850 mm (MVP) and 1,066 mm (four columns); it was 602, 818 and 1,034.** Each column seam shows a 20 mm rib
> across the top and down the back, the back part 3 mm proud. Nothing of this is drawn yet (T-0167), so the demo still
> shows the 818 mm machine with a belt. Detail: [ADR-0027 Amendment 1](../../docs/decisions/ADR-0027-wall-grows-by-columns.md),
> finding [T-0166](findings/T-0166.md).

> **Status note (R-20261205-2308-worker, T-0164, 2026-12-05).** ADR-0016 Amendments 2 and 3 now match the drawn
> 202.6 mm lever and the sellers' pages. The top-rail give limit is split: the repeatable part may use all of TH-H2
> (0.016 mm), the scatter part must stay under half (0.001 mm). **The reach rail changes** from the PBC MR07 (aluminium,
> plain bearing, 25 to 51 µm clearance; a touch can lift it) to an LDO MGN7H with a preloaded ball carriage ($20.99,
> was $60.68); the flat from 1/8 to 3/32 in, so the band holds 14.88 of 15 mm with no rounding; the rail moves to
> x −4.5 and each idler is two F623ZZ, all placed by checks that can fail. Free to change: everything here is
> incremental; the headline (a fixed beam, a head on a bought rail, a belt) is unchanged.

> **Status note (R-20261205-2131-synth, 2026-12-05).** Merged: T-0055 (ADR-0016 Amendment 3: the reach on a 7 mm rail under a steel flat, a NEMA 11, an L-shaped belt loop) and T-0069 (Amendment 4: trays held by a magnet pair and a lip, no hook, spring or pop; three seated switches; the Z home switch and its stop), both partly met. **Read the review notes at the top of each amendment:** the priced rail is aluminium with a plain-bearing carriage, not the ball rail described (T-0164); the seated switch sits in the card's path, two magnet seats are too deep and the Z switch has no adjustment (T-0165). **Lines 119, 187 and 198 of this page still describe a hook and a pop.** Amendment 2's figures are behind the 202.6 mm lever cad drew (T-0164). **ADR-0027 replaces the track belt with a rack and a riding pinion and cuts the rails per column; the motor's place is open: T-0166 comes first.**

> **Status note (R-20261205-1624-synth, 2026-12-05).** ADR-0018 is behind the covers as drawn by T-0124 (lid 5 mm, 332 g, gap 2.1 mm, keepers); T-0153 amends it and restates the lid load. Tray spring fitted length is open (T-0069 amended).

> **Status note (R-20261205-1516-synth, 2026-12-05).** T-0126 merged (the note below is its own). Its run finished but never released the pull request; the synthesizer released, reviewed and merged it. Not drawn yet: T-0147 (cad). Lid sag and the gap between a back cover and the lid stay with T-0124. Review: a gusset allowed under the tower socket would hit the lift screw (T-0147).

> **Status note (R-20261205-0927-worker, T-0126, 2026-12-05).** Tyler's O-3 is designed in
> [ADR-0016 Amendment 2](../../docs/decisions/ADR-0016-bin-module-mechanics.md): a small roller on a cap on the mast
> runs in the top rail's slot, and both rails stand in drop-in sockets at the tower and the cap. Rails 800 mm, mast
> column 236 mm. Not drawn yet (`cad`), so not in the demo yet. The review corrections to ADR-0018 named in the note
> below are applied where they were this lane's: the span is read from the drawing (792 mm), 5 kg on a lid's rear
> edge sags the rail 1.13 mm and the room is gone at 8.4 kg; `cover_check.py` runs in CI.

> **Status note (R-20261205-0916-synth, 2026-12-05).** ADR-0018 merged (T-0070, Tyler's O-1). Review corrections, not yet applied here: the top-load figures rest on a 700 mm rail span where about 792 mm is drawn (about 1.13 mm of sag at 5 kg, not 0.78; room gone near 8.4 kg, not 12) and leave out the 3 mm lid plate's own sag; no gap is stated between a back cover and the lid; the magnet seats do not fit the rail slot or a 3 mm wall as described; the reed sensor may not see a cover leave. T-0124, T-0126 and T-0071 carry them.

> **Status note (R-20261205-0901-worker, T-0070, 2026-12-05).** O-1 is decided in
> [ADR-0018](../../docs/decisions/ADR-0018-access-for-jams.md): the five top plates and three back covers (one per
> column) come off, held by magnets; nothing else does. Decision 3 below has the row and the judgment calls.

> **Status note (R-20261205-0156-synth, 2026-12-05).** Two of Tyler's overrides of 2026-12-05 change this report
> (`human/REVIEW.md` section 0). O-1: the outside walls come off, held by magnets (T-0070 decides which and that none
> carries load; ADR-0018). O-3: "the top rail visually doesn't do anything" and the rails do not visibly connect
> (T-0126: the follower and the rail joints, ADR-0016 Amendment 2). From T-0077: 2020 second moment 6,531 mm⁴, stock
> lengths 800 and 250 mm, the registered tube fails the 15 mm loop. From T-0081: every move clears the drawn machine;
> 0.38 mm under the ceiling after `HOME`.

> **Status note (R-20261204-1503-synth, 2026-12-04).** ADR-0016 is merged, so decisions 2 and 3 describe the
> machine as decided. Three things have moved since this report was written; the next mech report refresh folds
> them in:
> - Touch repeatability is now asked as a standard deviation of **0.030 mm or better** (`lanes/qa/thresholds.md`
>   TH-H2), not "±0.10 mm". Tray re-seating is ±0.7 mm in ADR-0016 and ±0.25 mm in the thresholds; T-0090 settles it.
> - The order re-sourced the head's parts in the US (`human/orders/order-01-bench.md`): the spring is a Lee Spring
>   part, not RS 821-251, and the "13 mm" cup has a 10.4 mm lip. Parts ship from US sellers only (C-02).
> - Nobody has yet shown the base's contents fit in 70 mm (T-0089).
> - **2026-12-05 (T-0093):** the depth is 247 mm, corrected below. An upper bin stands on a front shelf with webs
>   on the pocket lands, and with a card on the cup the head draws back before the track moves (ADR-0016,
>   Amendment 1). The top guide rail is carried by the tower and cap, and the lids press on after it.

## Summary

The mech lane decides how a card is picked, moved and stored. All three headline decisions are made on paper:
a small suction cup on a sprung head, three ordinary motor-driven axes, and 100-card pockets in closed, stackable
bins with a slim lift tower at one end. **Nothing is proven on hardware yet.** Whether a suction cup lifts exactly
one unsleeved card every time is the question the whole concept rests on, and only bench request B-002 answers it.
The one thing to look at first: the 3D demo's X-ray view, which shows the tower and the retriever inside the bins,
and decision 3 below, which explains why the tower exists.

## Headline decisions

### 1. How a card is picked and released (cup, vacuum, double-pick defence)

**Chosen:** one 13 mm silicone bellows suction cup on a spring-loaded head with a contact switch. A 24 V pump and
valve sit still in the base; one 4 mm tube runs to the cup. To release, the valve lets air into the cup.

Picking two cards at once is the main risk. Three defences, in order:

| Defence | What it does | Status |
| --- | --- | --- |
| Peel posts on the head | The cup pulls the top card up against two posts, bowing it so a second card peels off | [assumed] to work; tips 34 mm apart, 2.5 mm behind the cup's lip, chosen so that a flat card's edges also stay clear of the wall tops (T-0482); B-002 tries three set-backs |
| Lip at the pocket mouth | Holds back a card that follows the first | [assumed]; B-002 tries variants |
| Stack-height check | The head records the height at which it touches each stack. One card is 0.305 mm [verified, ADR-0003]; a height that disagrees with the catalog marks the pocket suspect | Needs touch repeatability of ±0.10 mm [assumed achievable]; B-002 step 11 measures it |

A vacuum sensor confirms that a card is on the cup and that it has let go.

**Why:** a cup has no part that wears against the card, one head serves every pocket, and the same kind of pneumatic chain
runs in an open-hardware pick-and-place machine (ADR-0002). **Fallback:** a roller feeder per pocket (ADR-0001,
option D) if B-002 fails any of the five conditions listed in ADR-0002.

**Evidence:** [ADR-0002](../../docs/decisions/ADR-0002-pick-head.md), findings [T-0010](findings/T-0010.md) and
[T-0054](findings/T-0054.md) (switch Omron D2F-01FL, spring RS 821-251, about 0.65 N on the stack at the moment
of touch [derived from verified part data]). **Judgment call?** Yes: parts ordered from UK and US suppliers; a
second, cheaper pump is carried as an optional comparison.

### 2. Drive type for each of the three axes

| Axis | What moves | Drive | Travel, 3 × 2 wall | Tag |
| --- | --- | --- | --- | --- |
| Track (along the wall) | A cart carrying the mast | **A steel pinion on a motor riding the cart, on a rack printed into every base** (no belt); cart on wheels on bought aluminium rail in the base, one piece per column | 649 mm; 216 mm more or less per column | ADR-0027 and its Amendment 1 [derived from assumed]; backlash, wear and the step at a seam unmeasured: B-006 (proposed) |
| Lift (up and down) | A carriage on the mast | Leadscrew, 8 mm per turn; a 2 mm per turn screw is the drop-in fallback | 141 mm | ADR-0003; travel ADR-0016 [derived] |
| Reach (front to back) | The head, along a fixed beam | Toothed belt | 117 mm | ADR-0016 [derived]; ADR-0003 had a sliding arm with 200 mm |

The lift uses a common 48 mm stepper motor, the track its 39 mm sibling (the 48 mm one is 9 mm too tall to stand under the bins, [derived] ADR-0027 Amendment 1) and the reach a smaller one (ADR-0016 Amendment 3). The track always arrives at a pocket from the same side, which takes the gear's play (0.2 to 0.7 mm [derived from assumed]) out of the position. A card must land within **±0.75 mm** of a pocket's centre in both
directions; the 2.5 mm funnel at each pocket mouth swallows the rest [derived in ADR-0003; funnel fit shown in
finding T-0057]. Pocket positions are **calibrated on the built machine**, not taken from the drawings, because
printed parts are not accurate enough across 650 mm.

**Why:** belts on bought rail are what most hobby 3D printers use, so guides are everywhere and straightness comes
from the rail, not from prints. A screw carries the lift so that it does not fall when power is cut; whether the
fast screw really holds is B-002 steps 19 and 20.

**Evidence:** [ADR-0003](../../docs/decisions/ADR-0003-axes.md), finding [T-0011](findings/T-0011.md),
[ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md). **Judgment call?** Yes: a bought rail that is
swapped for a longer one when the wall grows, instead of a printed track that grows with each bin. **Reversed by Tyler's O-5 and ADR-0027: the rail is in column lengths and the rack is printed, so the track grows with each column.** New call (T-0166): a wider cap instead of redesigning the reach motor's place.

### 3. Pocket size, depth and layout; overall machine envelope

**Pockets.** 100 cards each (30.5 mm of cards [verified thickness, ADR-0003]), six to a bin, three across and two
deep, on a 72 × 97 mm grid [assumed]. They are sized for a 63.5 × 88.9 mm card [assumed] until B-004 measures
real ones.

**Form** (Tyler's direction, ADR-0015): closed bins shaped like large tissue boxes that stack and sit side by
side, a base module underneath, an unbroken lid, and feed, retrieved and reject piles on trays that slide out of
the front of one bin.

**What ADR-0016 adds, and why.** ADR-0015 pictured the arm drawing back into a 50 mm space behind the pockets to
move between levels. It cannot: a rigid arm long enough to reach the front row needs about 185 mm there, and a
card is 63.5 mm wide where the space is 47 mm [derived]. So:

- The reach is a **fixed beam** over the pockets; the head slides along it.
- The retriever changes level in a **lift tower**, a floorless module 120 mm wide at the left end. An **82 mm cap**
  (50 before ADR-0027 Amendment 1) closes the right end and moves outward when a column is added. The moving parts are wider than a column of pockets, so both ends need a module in any case.
- Bins are **100 mm tall** (they were 90), which leaves 15 mm above the pocket walls for the beam and its belt.
- A tray is **held shut by one magnet pair** and you pull it out by a **lip** along the top of its face, as from a
  drawer (about 600 g); it pulls itself home from 2 mm out. Nothing pops it out and the retriever never touches a tray:
  there is no room behind or under a tray for a hook or a spring (ADR-0016 Amendment 4). Each tray has its own
  seated switch, so the machine can say which tray is open.

| | 3 wide × 2 high (MVP) | Tag |
| --- | --- | --- |
| Outside size | **850** × 247 × 275 mm (drawn today: 818 × 247 × 275, before ADR-0027); 250 mm deep at each column seam's post; **251 mm over the tray lips, 254 mm from a lip to a post** (T-0165) | [derived from assumed], ADR-0027 Amendment 1, `section_check.py`; depth as drawn, finding T-0067 |
| How the wall grows (ADR-0027) | A starter (tower, two columns, cap) of 634 mm; each added column is 216 mm and 12 pockets, up to four columns (1,066 mm, 41 storage pockets). A new base is pushed on from the right: its rack and its track rail piece meet the ones before; then bins, a joint frame carrying the column's top rail piece (placed by hand), lid, back cover, and the cap moves to the new end. The machine drives to the cap and counts its columns from the travel | [derived from assumed]; nothing drawn (T-0167) or measured (B-006 proposed) |
| What holds the top rail in a growing wall | A printed L at every column's right edge: a strut in the lids' thickness to the bin fronts and a 20 × 6 mm post down the back. Cup height changes 0.014 mm with it, repeatable, against all of TH-H2 (0.030), and scatters 0.001 mm against half (one give rule for mast, beam and top rail, T-0180). It rests on the bin fronts' stiffness | [derived from assumed]; B-005 measures the bin fronts |
| How the machine finds the end of the wall | A small switch rides the cart behind the track motor; a thin printed leaf in the end cap trips it 5 mm past the last pocket column and then bends, so the switch is never crushed; 2.5 mm later a stop face in the cap is the furthest the cart can go. The switch is set to it with calipers on the bench, before the cart goes in (T-0330; no key reaches it in the wall). The cap stays 82 mm. The search must stop within 0.74 mm of the trip (it stops within 0.5) | [derived from assumed], ADR-0027 Amendment 2, ICD-01 section 6; nothing drawn (cad) |
| One bin | 216 × 247 × 100 mm with its back panel; the printed body is 216 × 197 (fits the A1's 250 mm) | [measured in CAD, finding T-0067] |
| Pocket positions | 36; 29 for storage after trays, scratch and the photo station | ADR-0013, ADR-0015 |
| Extra time to change level | about 2.5 s on average; 0.7 s when filing from the feed tray | [derived]; track speed 200 mm/s [assumed] |
| What carries an upper bin | The front 19 mm of the bin below: a shelf, stiffened by a web on each land between front pockets. A full bin's rear row sits 0.04 mm lower than an empty one's | [derived from assumed PLA]; B-005 measures it |
| What holds the mast upright | A roller on the mast's cap (two 5 mm ball bearings on a pin) runs in the top rail's slot. It carries 2.74 to 3.68 N, always backward, as drawn (T-0203) (the NEMA 11 reach and the track motor riding the cart: T-0180); without it the cup's height would change 0.065 mm between rows, with it 0.014 mm on the joint frames (0.016 on the one 800 mm rail drawn today), repeatable and calibrated out (limit all of TH-H2; its scatter, 0.001 mm, under half: ruling T-0164) | [derived from assumed masses and wheel stiffness], ADR-0016 Amendment 2; bearing and pin sizes [verified there] |
| What the head runs on | A 150 mm MGN7H steel ball rail with a preloaded (Z1) carriage, hung under a 3/32 × 1-1/4 in steel flat; a 6 mm belt in an L loop round three idlers of two F623ZZ each. Not the plain-bearing PBC MR07 first priced: its 25 to 51 µm of clearance would move the touch height by up to 0.051 mm (T-0164) | price, flat, bearings [verified, ADR-0016 Amendment 3]; the rail's sizes are HIWIN's and its Z1 preload a second seller's: for the priced part `[assumed]`; shim `[assumed]`; that the plain carriage lifts is `[assumed]`, B-002 measures it |
| How the rails are joined | **ADR-0027:** both rails are in pieces, 543 mm in the starter and 216 mm per added column, each flush with its column; ends meet on a wedge rib, sprung toward the tower's stop. (Drawn today, before ADR-0027: two 800 mm rails in sockets at the tower and the cap.) No rail load passes through a cover | [derived], ADR-0016 Amendment 2; fits `[assumed]` until B-003 |
| Something heavy on top | **0.45 kg, anywhere on top, long term** (ADR-0018 Amendment 2; was 2 kg, which left out the lift's own error and `HOME`). At a lid's middle the lift's budget ends at 0.53 kg. An 8 mm lid would carry 2 kg at the cost of 3 mm of height | [derived from assumed PLA stiffness after creep], ADR-0018 Amendment 2, `lift_tolerance.py`, `cover_check.py` reading the drawn lid |
| Covers (ADR-0018, Amendment 1) | The top (five plates) and the back (three covers, one per column) lift off by hand, two magnet pairs each. A lid is 5 mm thick, 316 g at the heaviest, and takes 8.6 N (about 0.9 kg) to lift; a back cover 5.5 N at its head. The rail-side magnets sit in printed keepers behind the rail's lips, 2.1 mm from their partners. Fronts, tower, cap, bases and rails stay: they carry load. The lids' rear edge rests on the top guide rail. Machine 275 mm tall. The cover sensor is not chosen (T-0071) | sizes [measured in CAD, T-0124]; magnet [verified, ADR-0018]; pull 2.76 N a pair [assumed, modelled]: a magnet-pair coupon on a scale measures it |
| Reaching a stuck or dropped card | Top level: lift a lid. Bottom level, corridor and base: take a back cover off, so the machine is turned round. Not unplugged: a loop of switches stops every move while a cover is off | [derived], ADR-0018; reach not tried by hand |
| Travel rule | With a card on the cup the track moves only with the head over the rear row: 0.5 min more per 100 cards filed | [derived], ADR-0016 Amendment 1 |

**Evidence:** [ADR-0015](../../docs/decisions/ADR-0015-enclosed-modular-bins.md),
[ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md) with `lanes/mech/section_check.py`, findings
[T-0064](findings/T-0064.md), [T-0051](findings/T-0051.md) and `lanes/cad/findings/T-0057.md`.
**Judgment call?** Yes, several: see the table below.

## Free to change without re-approval

- Cup model and size within "one small bellows cup"; post, lip, spring and switch settings; vacuum thresholds.
- Clearances, the pocket funnel's angle, wall thicknesses, fasteners.
- Where motors, cables and the tube sit inside the corridor and base; the guide used on the beam and on the mast.
- The follower's parts and the shape of the rail sockets, as long as the top rail is carried by the tower and cap
  and comes off without tools; rail and column lengths within what the shell leaves.
- Tower and cap widths, if the drawn retriever turns out narrower or wider.
- The wall-end switch's place, the leaf's size and the hard stop's distance, as long as the switch is never pushed past its
  overtravel and the cap stays within its 82 mm.
- Speeds, accelerations, calibration method, steps per millimetre.
- Magnet size and count, where the seats sit, how a cover is located, the cover switch.
- Tray runners, the lip, the magnet pair and the seated switch's place and setting, as long as a shut tray sits within
  ±0.7 mm and each tray reports itself open from 0.5 mm out.

## Would need re-approval

- Picking by anything other than one suction cup (for example the roller-feeder fallback).
- Changing a drive type: track or reach away from a belt, lift away from a screw.
- Changing how many cards a pocket holds, or the bin's outside shape or size by more than a few millimetres.
- Removing the lift tower, or moving it (for example to a column inside the bins, which costs four pockets).
- Any change to how the user loads or takes cards: the trays, or what the retriever does with them.
- Exposing any moving part outside the shell.
- Which outside walls come off, and running with a cover off (ADR-0018).

## Supporting ADRs and findings

- [ADR-0001](../../docs/decisions/ADR-0001-storage-concept.md) stacked pockets, one suction picker
- [ADR-0002](../../docs/decisions/ADR-0002-pick-head.md) pick head and vacuum; findings [T-0010](findings/T-0010.md), [T-0054](findings/T-0054.md)
- [ADR-0003](../../docs/decisions/ADR-0003-axes.md) drives and accuracy; finding [T-0011](findings/T-0011.md)
- [ADR-0012](../../docs/decisions/ADR-0012-f1-reconciliation.md) design card size, pump in the base
- [ADR-0013](../../docs/decisions/ADR-0013-camera-and-pi-placement.md) nothing electronic rides the picker but motors and switches
- [ADR-0015](../../docs/decisions/ADR-0015-enclosed-modular-bins.md) the enclosed form
- [ADR-0018](../../docs/decisions/ADR-0018-access-for-jams.md) covers held by magnets, access for jams; finding [T-0070](findings/T-0070.md), `lanes/mech/cover_check.py`
- [ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md) fixed beam, lift tower, trays; finding [T-0064](findings/T-0064.md) (in review, PR #43)
- ADR-0016 Amendment 2 (follower, rail sockets, stock lengths, tube rule); finding [T-0126](findings/T-0126.md), `lanes/mech/section_check.py` parts 11 and 12
- Finding [T-0051](findings/T-0051.md) and `human/bench/B-004-measure-cards.md`; `lanes/cad/findings/T-0057.md` (pocket funnel, headroom)

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| The retriever's parts fit the corridor, base and headroom as laid out | Arithmetic only: `python3 lanes/mech/section_check.py` (ADR-0016). Drawn in CAD (T-0112), not built |
| A 2.5 mm funnel fits the 72 × 97 mm grid at 0.7 mm clearance | Built as a CAD solid and measured in finding T-0057 |
| The control software recovers from missed and double picks at assumed fault rates | Machine twin, 42 tests (`simulation/twin`). The rates themselves are invented |
| Card thickness and mass; part data for cup, switch, spring, motor | Verified sources cited in ADR-0002, ADR-0003, ADR-0005, finding T-0054 |
| A suction cup lifts exactly one card; touch height repeats to ±0.10 mm; the lift holds unpowered; a card lands within ±0.75 mm | **Not shown.** B-002 |
| The mast needs the top rail; the roller's loads; the rails fit their sockets; an 800 mm rail fits, a 250 mm column and (as drawn) an uncut 200 mm screw do not | Arithmetic only: `section_check.py` parts 11 and 12, run by CI with the CAD. Wheel stiffness, masses and the slot lip's shape are `[assumed]`. Drawn in CAD (T-0147), not built |
| A hand reaches a card on the bottom level through the back; a magnet pair holds a cover through its skin | **Not shown.** Arithmetic in `lanes/mech/cover_check.py`; B-005's printed column is the first chance to try the reach |
| A tray re-seats within ±0.7 mm, holds shut and comes out at about 600 g, pulls itself home from 2 mm, and does not droop | **Not shown.** Arithmetic in `section_check.py` part 14 (magnet pull from `lanes/cad/magnet_pull.py`); B-002 steps 23 to 25 |

## Judgment calls

| Call | Chose | Alternative | Cost to switch |
| --- | --- | --- | --- |
| Track | Bought rail, one piece, swapped when a bin is added | Printed track in each bin | A bench test first, then reprints |
| Lift screw | Fast (8 mm per turn) | Slow, self-locking (2 mm per turn): about 6 s more per move | A screw and nut, one firmware number |
| Level change | Lift tower at the left end; wall 818 mm wide | A floorless pocket column in the bins: narrower wall, four pockets fewer | Twin settings and one bin print |
| Bin height | 100 mm | 90 mm with a thinner, unusual reach drive | One number; reprint bins if already printed |
| Mast | One piece; a new column and screw when a level is added | Segmented mast with a belt lift (does not hold unpowered) | Reopens ADR-0003 |
| Trays | Full 97 mm travel on two-stage runners; held by one magnet pair, pulled by a lip; no pop (Amendment 4) | 70 mm travel on one stage; bought push latch; powered full eject | Reprint trays and the bin front |
| Tray lip (T-0165) | Stands 4 mm proud of the bin face: 251 mm deep over the lips | Flush lip: impossible without moving the pocket block back 4 mm (3 mm wall and a 0.85 mm neck behind the face), which makes every bin 4 mm deeper | Reprint the input/output bin and trays |
| Seated switch setting (T-0165) | Switch fixed in the lintel; a grub screw in the lip sets the trip from the front | Slotted switch: its screws would be reached only from under the lintel with the tray out | Reprint the lip and bin front |
| Z home lever at travel height (T-0228; T-0255) | Rides the ceiling, pressed; may trip there (0.55 at worst) but never past its overtravel, and fw reads it only while homing; lead-ins on every edge it crosses | A printed keeper holding it down: must hold the tip within 0.5 mm of each switch's own trip, set by hand | A keeper and its set-up step; the lead-ins stay harmless |
| Pump and valve | 24 V pair with published ratings: Kamoer KVP04 (S-007), Clippard EV-3-24 (S-089) with its fittings S-090 (T-0534) | 5 to 6 V hobby pair (S-008, S-009: B-002's comparison), a small part of the price, not rated to run for hours, needs a second supply rail | Two parts and a regulator |
| Design card | 63.5 × 88.9 mm until measured | 63 × 88 mm | Pocket constants; no reprint if changed before printing |
| What carries an upper bin (T-0093) | The front shelf cad drew, plus webs on the pocket lands and a rule that a carried card crosses the wall only over the rear row | The shelf as drawn: no rule, but a filling bin reads as a miscount | One function in the CAD, three lines of firmware; free until bins are printed |
| Top guide rail (T-0093) | Carried at its ends by the tower and cap; rail goes in first, lids press on | Lid plates joined into one lid that carries the rail | Two small seats in the CAD; one assembly chapter |
| Standing an upper bin for clipping (T-0093) | A loose printed prop, 59 mm | A hook-and-slide joint so the bin hangs by itself | One function in the CAD |
| What rides the top rail (T-0126) | Two small ball bearings on a pin, bearing on the slot's rear lip under the mast's own weight | A printed shoe (no bought parts; wears and sheds dust), or a sprung V-wheel | One printed cap and three small parts |
| How the top rail seats (T-0126) | Drop-in sockets with a snap; the rail comes straight down onto the roller | Keep T-0121's rib in the rear slot and fit the follower afterwards from behind | One function in the CAD; nothing printed yet |
| Rail and column lengths (T-0126) | Rails 800 mm (also sold pre-cut), column cut to 236 mm | Rails 808 mm as drawn; column 240 mm with a thinner cap | Two constants |
| Top-load claim (T-0126; **restated by T-0153: 2 kg; by T-0188: 0.45 kg, ADR-0018 Amendment 2**) | State what the drawing gives: 5 kg on the rear edge uses 1.13 of 1.9 mm (rail alone; with the lid and the back-cover gap counted the limit is 2 kg) | A stiffer or propped top rail to keep "5 kg under half the room" | A design change at the top of the corridor, where nothing fixed can reach |
| Which walls come off (T-0070) | The whole top and the whole back | Also the end walls or the bin fronts | Those carry load: a redesign of the frame |
| Reaching the bottom level (T-0070) | From behind; the machine is turned | A front route | Reopens what carries an upper bin |
| Cover switches (T-0070) | Every cover on one loop; nothing moves with one off; stays plugged in | The prompt alone | Eight sensors (S-042; the part bought costs more than was assumed when this was chosen); free to drop, a reprint to add |

## Waiting on the physical world

| Bench request | Needs | What it settles | Value used meanwhile |
| --- | --- | --- | --- |
| B-002 pick rig | Order O-001 approved and delivered | Single-card picking, double-pick rate, touch repeatability, lift holding, placement spread | Fault rates invented; ±0.10 mm touch; ±0.75 mm placement; all [assumed] |
| B-003 tolerance coupon | Nothing to buy; one print | Real clearances on this printer | 0.7 mm card clearance, 0.25 mm runner play [assumed] |
| B-004 measure real cards | Nothing to buy; ten minutes | Card size, loose stack height, curl | 63.5 × 88.9 mm, 30.5 mm per 100 cards [assumed for loose stacks] |
| B-005 shelf joint (written by T-0095) | Nothing to buy; one print, with the land webs | How far an upper bin's back edge drops, now and after a week | 0.07 mm full, 0.15 mm after creep [derived from assumed PLA] |
| The bought 2020 rail, when it arrives (proposed, no request yet) | The one order | Slot opening, lip thickness, width of the lip's flat edge: the roller's seat | 6.0 mm [verified], 1.8 and 0.35 mm [assumed] |
| B-002 tray steps 23 to 25 (step 26 withdrawn) | Printed tray and bay from `cad` | Tray seat, hold and pull-out, pulling home, droop | ±0.3 mm, 5.2 N (about 600 g), home from 2 mm, 0.93 mm [derived from assumed] |
