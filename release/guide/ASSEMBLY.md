# Assembly guide

Status: Draft (T-0106, T-0115, T-0206, T-0257, T-0296, T-0327, T-0292, T-0345, T-0375, T-0378, T-0380, T-0385, T-0399, T-0301, T-0416, T-0409, T-0428, T-0424, T-0450, T-0461, T-0476, T-0419, T-0477, T-0503, T-0510, T-0550, 2026-12-31; read for missing parts and tools, T-0570, 2027-01-01, and once more, T-0616, 2027-01-02; the screen, T-0613, 2027-01-01; the panes and the cover magnets, T-0614, 2027-01-02). Chapters 1, 2, 18 to 21 and 23 to 27 are written from the shell as drawn (`cad/parts/bin_shell.py`): three bin columns, two levels, the bases joined by pins and a snap latch (T-0187). Chapters 3, 7, 8 and 11 to 15 are written from the retriever as drawn (T-0168, T-0060, T-0305, T-0319, T-0338, T-0365, T-0392, T-0408), and so are 16 and 17, the cable chains (T-0406, T-0422, T-0423, T-0445). Chapters 0, 5 and 6 are written from the wiring as designed (ADR-0019, ICD-02 section 8), chapter 4 from the bases as drawn (T-0183, T-0311) and ICD-02 section 7, chapters 9 and 10 from the firmware's own route (T-0117) and what the closed machine hides (T-0300). Nothing has been printed, so every fit is `[assumed]`. Chapter 22 is written from the photo station as drawn (T-0217, T-0274, T-0472). The last chapter is open. The chapters were last numbered anew on 2027-01-02 (T-0614): the window panes and the cover magnets have a chapter of their own, 19, and the chapters after it moved up by one. The day before, the screen's steps had done the same (T-0613). The tables of old and new numbers are in the project's findings T-0613 and T-0614. Steps follow `STYLE.md` and pass `python3 lanes/docs/check_guides.py`. The wall is drawn as a starter of two columns and one column added to it (ADR-0027, T-0192); this guide builds all three at once. The top guide rail's steps follow the rail as cut per column (T-0252).

## Before you start
<!-- source: STYLE.md (reader, directions, how to read a step); release/MANIFEST.md "How the pieces combine" steps 1-3 -->

This guide takes you from a pile of printed and bought parts to a closed machine. Its control board gets
power four times on the way: twice to check the wiring (steps 5.9 and 8.7), once to take its firmware (step 9.5), and once together with
the Pi (step 10.8). No motor turns before the setup guide.

**Directions.** *Front* is the side the trays slide out of. *Left* is the lift tower's end. *Top* is the lid. You
stand at the front.

**Space.** The finished wall is 850 mm wide and 275 mm tall. Leave 271 mm front to back: the bins are 247 mm
deep, the joint frames stand 3 mm proud of their back, the trays' lips 4 mm proud of their front, and the screen's
frame, at the lift tower, 21 mm proud of their front
`[derived from CAD: demo/cad_positions.json, "wall", "frame0", "tray0" and "screen_frame"; end cap 82 mm, T-0191]`.
Build it on a flat table where it can stay.

### The first build needs the whole repository
<!-- source: human/bench/; lanes/qa/findings/T-0550.md; lanes/qa/RECORD.md decision 3 -->

**If you are the first to build this machine, get the whole repository, not only the guides: `https://github.com/TylerGauntlett/magic-slot`, free and without an account.**
Nobody has built it yet, so some things are tested or measured on the way, by the bench pages: B-001, B-002 and B-007 here and in the setup guide. They are
files in the repository's folder `human/bench/`, each named by its number. Follow the guides in that same copy: the pages name their steps by number. Each page lists what it needs.
Write what you find into the page itself, in its record tables and under **Results**: that is the one place where results are kept.

### Readings for the first build
<!-- source: human/bench/B-007-first-build.md (chapter 1 and the table "When"); lanes/qa/findings/T-0481.md -->

Some of the machine's figures can only be read while the first one is built, each at one moment. Bench page
B-007 has these readings, numbered 1.1, 1.2 and so on: they are the steps of that page, not of this guide. A step here that has one ends with
a line that starts **First build:** and gives its number. Look for that line before you start a step: one reading is taken while a screw is still
going in. A missed mark stops the build only where B-007 says "stop".

### Bench first, then print the wall
<!-- source: docs/decisions/ADR-0023-one-order-at-the-order-point.md, Decision point 5; lanes/sys/findings/T-0118.md -->

Run the two bench tests before you print the wall. B-001 tests the camera and lights; B-002 tests the pick head, the
pump and the lift on a few small printed parts. If a test fails, the fix costs a bought part, not a week of printing
the wall's printed pieces (the table below counts them).

### What you need on the table
<!-- source: release/bom/bom.csv; release/print/print-plan.md, made by cad/print_set.py (T-0473, T-0506) -->

The bought parts are in the parts list, `release/bom/bom.csv`. The printed ones are in the **print plan**, `release/print/print-plan.md`: it says where
the print files come from, what goes on each plate and in what order, and for each piece its filament, its grams and its hours. The files are one
download, called `print-set`, with a folder for each filament. **Take every piece of the machine from one print set**: the pieces are
drawn to fit each other as they are in that set. A piece with no `P-` number goes by its file name, here and in the plan.

Every printed piece of the drawn machine, by the name of its file in `cad/parts/`, with the chapter that uses it
`[derived: counts from cad/assembly.py, as listed in demo/cad_positions.json; check_guides.py compares them both ways]`.

| Piece | File name | How many | Chapter | Looks like |
| --- | --- | --- | --- | --- |
| Lift tower base | `bin_tower_base` | 1 | 1, 2 | A narrower tub, 120 mm wide, one pedestal, a round hole in its outer wall, two pins on its right-hand wall; near the back, two thin legs with a small upright plate on top |
| Pi base | `bin_base_pi` | 1 | 1, 2 | An open tub as wide as a bin, with a low wall across its middle for a deck, and two holes in its left wall |
| Board base | `bin_base_board` | 1 | 1, 2 | Like the Pi base, with four round collars on its floor |
| Base | `bin_base` | 1 | 1, 2 | Like the Pi base, with a flat floor: no low wall, no collars |
| End cap base | `bin_cap_base` | 1 | 1, 2 | The narrowest tub, two holes in its left wall |
| Pi deck | `bin_deck_pi` | 1 | 4 | A flat plate, 186 by 64 mm, with standoffs for the Pi; screwed onto the low wall in the Pi base |
| Board deck | `bin_deck_board` | 1 | 4 | A flat plate, 186 by 60 mm, with a short open channel for the tee and four slots round it, two screw holes for the valve and, near one end, four small slots for the ties of the cable chain; screwed onto the low wall in the board base |
| Board tray | `bin_board_tray` | 1 | 4 | A flat tray with short standoffs that carries the control board in the board base; printed in PETG, not PLA |
| Cord bung | `bin_cord_bung` | 1 | 8 | A thumbnail-sized block on a thin flange, with two sprung arms and a half-round notch: it closes the slot in the lift tower base round the Pi's power cord |
| Camera bin | `bin_shell_cam` | 1 | 19, 20 | Like a bin, with a narrow slot through the floor of one pocket |
| Bin | `bin_shell` | 4 | 19, 20, 23 | Six pockets, and a long window opening in its tall front wall |
| Input/output bin | `bin_shell_io` | 1 | 21, 23 | Like a bin, but its front has three openings for trays and no window. One rear pocket has no floor but a thin strip across it: the strip belongs there, leave it in |
| Lens film cap (P-036) | `lens_film_cap` | 1 | 22 | A round cup 23 mm across on a small square foot, with a hole through the middle: it sits on the camera's lens |
| Lens film ring (P-036) | `lens_film_ring` | 1 | 22 | A ring 20 mm across with a square pocket in one face and two thin sprung arms: it turns in the lens film cap |
| Lift tower segment | `bin_tower` | 1 | 18 | Three walls in a U, 120 mm wide, no floor; the screen frame is a piece of its own |
| End cap segment | `bin_cap` | 1 | 20 | Three walls in a U, no floor |
| Top lift tower segment | `bin_tower_top` | 1 | 19, 23 | Like the lift tower segment, with an open-topped socket at the back of its top edge |
| Lift stop (P-032) | `bin_tower_stop` | 1 | 23, 27 | A thin plate, about 50 by 34 mm, with a short leg that has two upright slots; screwed into the top lift tower segment, where it stops the lift |
| Top end cap segment | `bin_cap_top` | 1 | 19, 23 | Like the end cap segment, with two small blocks at the top inside its outer wall, one near the front and one near the back; no socket |
| Assembly prop (P-011) | `bin_prop` | 1 | 23 | An upside-down T, 100 mm long and 59 mm tall: a tool, not part of the machine |
| Clip | `bin_clip` | 9 | 23 | A tiny tapered bow-tie the size of a fingertip |
| Screen frame | `screen_frame` | 1 | 18 | A frame for the 5-inch screen, screwed to the front of the lift tower segment |
| Tray | `bin_tray` | 3 | 21, 23 | A shallow open drawer with a lip at the front to pull it by |
| Window plug | `bin_plug` | 3 | 21 | A small plug, 14 by 6 mm, with a hole through it: it closes the window in the input/output bin's front through which a tray switch went in |
| Window pane | `bin_window` | 5 | 19 | A thin clear strip with round ends |
| Rail keeper | `bin_keeper` | 12 | 19, 25 | A small block with a round hole for a magnet |
| Reed clip | `bin_reed_holder` | 3 | 25 | A sprung clip 35 mm long: a tunnel in the middle, two thin arms at each end, and small ears to pinch |
| Joint frame, rear piece | `bin_frame` | 3 | 24, 25 | A post 205 mm tall and 47 mm deep, with a short plate on top and a rib under it, one at each bin column's right edge |
| Joint frame, strut | `bin_strut` | 3 | 24 | A flat bar 218 mm long with two tabs, screwed onto the rear piece's plate |
| First lid | `bin_lid_first` | 1 | 19, 26 | Like a lid, about 10 mm longer: it runs from the lift tower to the first joint frame |
| Lid | `bin_lid` | 2 | 19, 26 | A flat plate as wide as a bin, with a rib underneath near the back |
| Lift tower lid | `bin_tower_lid` | 1 | 19, 26 | A narrower lid |
| End cap lid | `bin_cap_lid` | 1 | 19, 26 | The narrowest lid |
| First back cover | `bin_back_first` | 1 | 19, 26 | Like a back cover, about 10 mm wider: it runs from the lift tower to the first joint frame's post |
| Back cover | `bin_back` | 2 | 19, 26 | A flat plate as wide as a bin and as tall as the wall, with three raised blocks (bosses) at its top |
| Track motor mount | `track_motor_mount` | 1 | 3, 7 | An 8 mm plate under the track motor's face, with an arm and an upright web for a switch; beside the web a flat tab with two windows for cable ties |
| Loop arm (P-034) | `loop_arm` | 1 | 7 | A bent arm, 87 mm long and 17 mm wide; it stands on the track motor mount and reaches over the track rail to pull the cable chain along; two narrow slots in its foot for cable ties |
| Mast loop foot (P-035) | `mast_loop_foot` | 1 | 7 | A small angle, 37 mm tall, with notches and windows for three cable ties |
| Cart bridge | `cart_bridge` | 1 | 3, 7 | A block about 123 mm long that grips the bought cart plate between a ledge and a narrow stem, with a foot for the mast and a shelf for the lift motor |
| Mast cap | `mast_cap` | 1 | 15 | A small cap pressed onto the top of the mast, with a pin for a roller |
| Beam root block | `beam_root` | 1 | 11 | A block with two columns that carries the steel beam, a lip that goes down the lift plate, an arm with a round hole for the lift nut, and a small post with a window for a cable tie |
| Reach motor mount | `reach_motor_mount` | 1 | 11 | A small plate under the reach motor's face, with a flange that screws to the side of the beam's root block, a thin tongue for a cable chain, and a short tab with two nicks for a cable tie |
| Pick head cage (P-003) | `pick_head` | 1 | 13 | A small open cage that hangs under the beam |
| Pick head mount plate (P-003) | `pick_head_mount` | 1 | 13 | A small plate the cage hangs from; on top a clamp for the belt, and at one corner a block with a narrow hole and a clip for the air tube, whose channel slopes down at its front end |
| Pick head plunger (P-003) | `pick_head_plunger` | 1 | 13 | A short tube with two legs; the cup screws into it |
| Peel post, 2.5 mm (P-004) | `peel_post_2_5` | 2 | 13 | A tiny insert, pushed into each of the plunger's legs |
| **In all** | | **85** | | |

The joint frame is two pieces, screwed together in chapter 24; chapters 25 and 26 handle it as one.

**Some pieces wait for a bench reading.** The print plan marks them, and its table "What waits" says what each one waits for: do not print
one before that. The cart bridge is one of them: it is drawn for one seller's cart plate, and B-002 step 45 reads yours first. The
bridge needs supports at three places: under the shelf, the stem and the stem's root. Keep them out of the hexagonal
nut pocket in the stem `[derived from CAD: PRINT_NOTE in cad/parts/cart_bridge.py]`. The beam root block prints
on its cap side, the flat face opposite the arm, with a brim. It needs supports at three places: under both columns and
under the thin ear beside them. Its arm and its grooves need none `[derived from CAD: PRINT_NOTE in cad/parts/beam_root.py]`.

**Print every piece the way its file opens**, with the slicer's stock 0.20 mm profile. Set the slicer's **Brim type** to
**No-brim** for all but the beam root block, which gets **Outer brim only**: with a brim all round, the bases and lids do not fit the plate. Most pieces
need no supports. These seven do, at the places named and nowhere else
`[derived: lanes/qa/supports.md, a scan of the drawn pieces; nothing has been printed]`:

| Piece | Support this |
| --- | --- |
| `beam_root` | Under both columns and under the thin ear beside them |
| `bin_shell_io` | The top edge of each of the three tray openings, just inside the front |
| `bin_tower_top` | The inner corner of the socket at the back, on its underside; not under the two thin strips in the socket |
| `cart_bridge` | Under the shelf, the stem and the stem's root; not in the nut pocket |
| `mast_cap` | The inner face of the rear prong, at the end where the prong hangs free of the plate |
| `pick_head` | The thin flange between the walls, 9 mm up |
| `pick_head_plunger` | The undersides of the two legs, and two edges under the middle |

In Bambu Studio tick **Enable support**, set **Type** to **tree(manual)**, and paint only these faces as **enforcer**: supports then
grow only there `[verified: https://wiki.bambulab.com/en/software/bambu-studio/support, 2026-12-22]`. Slice, and look at the
preview before you print. Never support the thin springy leaf at a base's right-hand end: a support would weld it to the
piece.

**Print each piece in the filament the print plan names for it**, colour included. A few pieces are PETG and not PLA. The colours
matter near the camera: a shiny card mirrors what lies under it.

### Tools you must own
<!-- source: release/guide/STYLE.md "Who we write for"; ADR-0019 section 6 and decision 8; ADR-0016 Amendment 3 (finding T-0164) and Amendment 4 (D3, D4); findings T-0147, T-0187 (the 2 mm release), T-0205 (hand cuts, the M5 tap), T-0228 (the 0.15 mm feeler) -->

Gathered from the written steps, and for the chapters not written yet from the decisions they will follow
`[derived from the steps and decisions named in each row]`. Four pieces of rail and the mast are cut by hand from two bought
bars, and the lift screw is cut shorter: see "Cut the bought metal" below.

| Tool | For | From |
| --- | --- | --- |
| A Bambu Lab A1 | Every printed piece | `STYLE.md` |
| A metric hex key set that includes 0.9, 1.5, 2, 2.5, 3 and 4 mm | The screws, named as their bags are labelled. 0.9 mm: the trays' M2 grub screws (chapter 21). 1.5 mm: M2 screws (chapters 2, 3, 7, 12, 13, 14, 18, 22, 24, 26 and 27), and most likely the pulley's (chapter 11); it is also the gauge for the reach's home switch (steps 14.10 and 14.11). 2 mm: parting two bases (chapter 2), the pinion's set screw (chapter 3), the coupler's screws (chapters 7 and 15), the reach motor's front screws (chapter 11). 2.5 mm: M3 screws and the M4 button heads (chapters 3, 7, 11, 14 and 15). 3 mm: the cart bridge's M5 button head (chapter 3) and the wheels' axle screws (chapters 3, 8, 11 and 15). 4 mm: the mast's M5 screws (chapter 7) | ADR-0016 Amendment 3 C7 and Amendment 4; findings T-0187, T-0180, T-0328 |
| A small Phillips screwdriver | The reach motor mount's four countersunk screws, F-011 and F-017 (chapter 11); the four screws from the screen's box (chapter 18) | `release/bom/bom.csv`, both rows; [verified: https://www.raspberrypi.com/quickstart/raspberry-pi-touch-display-2-5-and-7/, 2027-01-01] |
| A Phillips screwdriver no. 2 | The valve's two countersunk screws, F-029 (chapter 4) | `release/bom/bom.csv` |
| Open-ended spanners, 7, 8 and 10 mm | 7 mm: the nuts behind the lift plate. 8 mm: the wheels' lock nuts. 8 or 10 mm, whichever fits yours: the eccentric spacers, sold in two sizes (chapters 8 and 15) | F-025; [verified: https://www.makertechstore.com/products/eccentric-spacer, 2026-12-23] |
| A small flat screwdriver | The screw terminals of the power jack and of the control board (chapter 5); pressing the belt into its clamp (chapter 13); opening the large cable chain (chapter 17); the regulator's output (chapter 20) | ADR-0019; finding T-0168 |
| Two Torx screwdrivers: one that fits the M3 × 8 thread-forming screws (F-006), with a bare shaft of at least 65 mm, and one that fits the M2.5 × 6 screws (F-012) | F-006: the control board, its tray, the decks (chapter 4), the screen's frame (chapter 18), the lift stop (chapters 23 and 27; in chapter 27 the whole screwdriver must be shorter than 200 mm). F-012: the Pi and the vacuum sensor (chapter 4) | `release/bom/bom.csv`, F-006 and F-012; the shaft: finding T-0427 |
| A soldering iron of at most 30 W with its tip at about 300 °C, and solder; a heat gun for the heat-shrink (S-080), which covers the back sensors' six joints and six at the plugs | Parts' own lugs and leads, which have no plug: about 80 joints, all at the bench before the part goes into the machine, never inside it (the switches' and the light strips' in chapter 0, the cover sensors', their plugs' and the joint contacts' in chapters 1 and 24). The switches set the iron's limit | ADR-0019 section 6; the iron: [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-24, page 6]; the heat-shrink: ICD-02 section 6 |
| A multimeter | The switches' lugs and the height they click at (chapter 0); the check at the power jack, before the control board is connected: +24 V on the red wire, and which screw of the board's power terminal is minus (chapter 5); the first power at the board (chapter 8); the tray switches, while they are set and once more in the wall (chapters 21 and 23); the five-pin lead's first wire (chapter 6); the pick head's switch (chapter 13); the reach's home switch (steps 14.10 and 14.11); that each cover sensor closes and each joint contact carries (chapters 1, 2 and 24); the home switch's click, if you cannot hear it (step 18.1); the four switch pairs from the cart (chapter 17) | ADR-0019 decision 8; finding T-0060 |
| Feeler gauges, 0.15 mm, 0.9 mm and 1.0 mm | 0.15 mm: setting the tray switches (chapter 21). 1.0 and 0.9 mm together: the lift's height while its home switch is set (step 27.4). 1.0 mm alone: the lift's home switch (steps 27.5 and 27.6) and the lift stop (steps 27.10 and 27.11) | ADR-0016 Amendment 4, D3 and D4; findings T-0228 (0.15, was 0.25), T-0418 |
| A wire stripper | The switches' and the light strips' wires (chapter 0); wire ends for the jack and the lever connectors (chapters 5, 6, 17, 20 and 21), two of them bared early for the meter (steps 13.8 and 14.10); the cover sensors' 28 and 30 AWG wire (chapters 1 and 24) | ADR-0019 section 3; ICD-02 section 6 |
| Scissors | The wires (chapters 0, 5, 6 and 20); the tape on the switches' lugs (chapter 0); the cable ties (chapters 4, 6, 16, 17 and 23); the air tube (chapter 16); cutting the reach belt (chapter 13); the light strip on its marks (chapter 0), the baking paper and the polarising film (chapter 22); the sensors' wires, tape and heat-shrink (chapters 1 and 24); the tape on the USB plugs (chapter 10) and on the screen's cable (chapter 18); the tape and the two strips for the home switch (chapters 2 and 18); the strip that sets the beam square (step 14.7); the filament for the trays' wires (chapter 21) and the tape on them (chapters 6, 21 and 23) | ADR-0019 section 4 |
| A drill, a 2.5 mm bit for metal and an M3 × 0.5 hand tap (S-082, in the parts list) | Two holes in the bought lift plate (chapter 11) | ADR-0016 Amendment 3 C7 item 8 |
| An M2 × 0.4 tap with a tap wrench, and metal bits of 1.6, 2.4, 3 and 4.5 mm | The thirteen holes in the steel beam, ten of them tapped (chapter 12); the 1.6 mm bit's smooth end also checks the reach's home switch (step 14.11) | ADR-0016 Amendment 3, findings T-0164, T-0168, T-0408 |
| A small bench vice | Holding the lift motor's shaft while it is filed and cut (chapter 7); pressing the pin into the mast cap (chapter 15) | ADR-0016 Amendment 3 C8 (T-0374) |
| A centre punch, a small hammer, two small clamps and some scrap wood | Marking and drilling the beam (chapter 12); tapping the pins in (chapters 11 and 12); one clamp for the belt's pull test (chapter 13) | finding T-0375 |
| A strong bag and 3 litres of water in bottles, which weigh 3 kg | Testing that the clamp holds the reach belt (chapter 13) | ADR-0016 Amendment 3 C9 |
| A phone with a tuner app that shows hertz; without one, a luggage scale that reads 2.5 kg | Tightening the reach belt (chapter 14) | ADR-0016 Amendment 3 C9 |
| An M5 × 0.8 hand tap (S-075, in the parts list); the M2 tap's wrench turns it and the M3 tap | The M5 threads in the pick head plunger's ports (chapter 13) | finding T-0205 |
| A fine-tooth hacksaw and a mitre box | Cutting the rails, the mast, the lift screw and the steel beam square ("Cut the bought metal", below); the lift motor's shaft (chapter 7) | finding T-0205 (C-1078) |
| A flat file | Taking the burr off each cut end; lengthening the flat on the track motor's shaft (chapter 3) and on the lift motor's (chapter 7) | findings T-0205, T-0286, T-0374 |
| Calipers with a depth rod (S-034, in the parts list) | Finding the switch for the lift (step 0.4); setting the wall-end switch (steps 2.5, 3.7 and 3.8); the lift motor's shaft and coupler (chapter 7); the beam's holes and the pins (chapters 11 to 15); the strip that sets the beam square (step 14.7) | ICD-01 section 6, hard stop row; ADR-0016 Amendment 3 C8 |
| Baking paper, one sheet; and a stack of books about 200 mm high | The paper spreads the strips' light (chapter 22). The books hold the camera bin up while its wires are joined (step 20.5) | ICD-06 section 1 (P-002); finding T-0476 |
| Tin snips | Cutting the shim strip from the roll (S-071) | finding T-0205 |
| Two sewing needles | Reaching the contacts inside a sensor's plug or socket with the multimeter (chapters 1, 2 and 24) | finding T-0385 |
| A steel ruler, 300 mm or longer, and a fine marker | Marking the cuts and the lift plate's holes; the straight edge the calipers measure from (steps 2.5 and 3.7); the switches' and power wires (chapters 0, 5 and 20); the camera's cable (chapter 20); the paper and the film (chapter 22); the sensors' wires (chapters 1, 24 and 26); the filament (chapters 17 and 21); the switch wires and the air tube (chapter 16); the room in front of the trays' wires (chapter 23); setting the rail keepers (chapter 25); the reach belt (chapter 13) and the beam (chapter 14); where the mast stands while the lift's home switch is set (chapter 27); the dots on the cover magnets (chapter 19); the marker, a permanent one, also numbers the switches (chapter 0) and writes the wire labels (chapters 0, 5, 6, 7, 14, 16, 20 and 21) | findings T-0147, T-0205, T-0330 |
| A whole Magic card you can spare; a card strip, 10 mm wide and as long as the card, cut from another; and a paper strip, 10 mm wide and 180 mm long, cut from printer paper | The whole card: the gap under the coupler (step 7.6). The strips: setting the home switch in the lift tower base (steps 18.1 and 18.2), where a whole card does not fit | ICD-01 section 6, X home row; findings T-0373, T-0380 |
| Small things most homes have: a sharp knife; small pliers; light machine oil; tweezers or a bit of stiff wire; scrap cardboard; two soft cloths; eleven small bags or envelopes; a clock or a phone | Knife: cutting the brim off (step 11.1), scraping plastic and glue off. Pliers: pulling out a pin that went in askew (step 11.2). Oil: a drop on the drill and the taps (chapters 11 and 12). Tweezers or wire: a cable tie out of reach (steps 16.10 and 17.5). Cardboard: holding the coated screws (step 2.10). Cloths: under the lift carriage (chapters 14 and 15), under the screen's glass (chapter 18). Bags: keeping the ten kinds of sensor wire apart (step 1.3), and the coated screws (after step 2.10). Clock: the waits (chapters 9, 10 and 19) | findings T-0570, T-0616 |
| A laser printer, only if you have one | Printing the wire labels instead of writing them (step 0.8). The marker does as well | finding T-0551 |
| Two pieces of printer filament, 1.75 mm thick, 600 mm and 300 mm long, cut from any spool | 600 mm: pulling the cart's cables under the two decks (chapter 17). 300 mm: pulling the tray switches' wires through the input/output bin (chapter 21) | findings T-0424, T-0415 |
| A strip of printer paper, about 15 mm wide and 60 mm long | Setting the screw behind the top guide rail (chapter 26) | finding T-0328 |
| Two narrow strips, each 2 mm wide and about 60 mm long: one cut from a Magic card you can spare, one from printer paper | Laid together they are 0.4 mm thick and set the beam square (step 14.7) | ADR-0016 Amendment 3, "Square"; finding T-0456 |
| A computer with a microSD card reader, Raspberry Pi Imager (version 2 or later) installed, and a command window (Terminal on a Mac or Linux, PowerShell on Windows); your home Wi-Fi's name and password, and the computer on that network | The control board's firmware (chapter 9); the Pi's card and its first start (chapter 10); the setup guide | `release/firmware/README.md` steps 1 and 2 |

### Cut the bought metal
<!-- source: lanes/bom/findings/T-0205.md (C-1078: cut by hand); release/bom/bom.csv rows S-020, S-023, S-071; lengths from cad: track_rail_pieces() and top_rail_pieces() (drawn by T-0187 and T-0252 from ADR-0027 section 2) in cad/parts/bin_shell.py, the 236 mm mast in cad/tests/test_assembly.py, shim() and flat() in cad/parts/beam_root.py; the lift screw's from ADR-0016 Amendment 3 C8, drawn since T-0365 -->

Eight pieces are cut by hand before the chapters start. Mark each length from a square end, cut it in the mitre box,
and file the burr off. The lengths are the drawing's
`[derived from CAD: the files in the source comment]`. The lift motor's shaft is cut later, in chapter 7:

| Piece | Cut from | Length | Tools | Used in |
| --- | --- | --- | --- | --- |
| Track rail, starter piece | S-023, bar 1 | 543 mm | hacksaw, mitre box, file | chapter 8 |
| Top guide rail, starter piece | S-023, bar 1 | 543 mm | hacksaw, mitre box, file | chapter 25 |
| Mast | S-023, bar 1 | 236 mm | hacksaw, mitre box, file | chapter 7 |
| Track rail, add-on piece | S-023, bar 2 | 216 mm | hacksaw, mitre box, file | chapter 8 |
| Top guide rail, add-on piece | S-023, bar 2 | 216 mm | hacksaw, mitre box, file | chapter 25 |
| Lift screw | S-020, bought 200 mm long | 175 mm | hacksaw, mitre box, file | chapter 15 |
| Beam | S-046, a steel strip 457 mm long | 191.5 mm | hacksaw, mitre box, file | chapter 12 |
| Shim strip | S-071, a roll 0.51 mm thick | 150 × 7 mm, the reach rail's length and width | tin snips, file | chapter 12 |

Bar 1 gives 543 + 543 + 236 = 1,322 mm of its 1,500, bar 2 gives 216 + 216 = 432 mm `[derived: the lengths above]`;
the rest, less the saw cuts, is spare.

The lift screw and the beam may each be 0.5 mm too long or too short. Cut the lift screw from one end only: the end you cut goes up,
and the seller's own end goes down through the nut, so the cut thread needs no more than its burr filed off. The beam's strip
is enough for two, so there is one to spare. File the shim strip's edges until it lies flat: a burr would tilt the rail.

> OPEN: how square a rail piece must be cut, and how the builder checks it with the steel ruler. Decided for its length: 1.5 mm too long or too short only moves the next joint by as much, inside the 12 mm that the joint's rib reaches past the seam `[derived: ADR-0027 section 2]`; nothing stands at the top guide rail's right-hand end. Where two top pieces meet, the gap must be 1 mm or less for the roller that runs under them `[derived: ADR-0027 section 2]` → `mech` (proposed in finding T-0257)

> OPEN: the mast's cut: how close to 236 mm, and which end is cut (the cap is pressed onto its top) → `mech` (proposed in finding T-0257)

### How to read a step
<!-- source: STYLE.md -->

Each step is one action. **Parts** lists what you pick up for it. **Way round**, when it is there, says how to hold
the piece. **Do** says where, then what. **Check** says how you can tell it went right. **If not** says what to do
when it did not. Do not go on past a failed check. Each chapter ends with a **Chapter check** of the whole chapter.

## 0. Switches and light strips: solder their wires
<!-- source: ADR-0019 decisions 2, 5, 6 and 11; ICD-02 sections 2, 3, 4 and 8 (W10 to W14, W21 to W23); Omron's D2F data sheet, Cat. No. B036-E1-08, pages 3 to 6; findings T-0378, T-0400; the light strips: ICD-02 section 8 (W09), ICD-06 section 1, cad/parts/photo_station.py LEAD_GAP, finding T-0478 -->

Parts for this chapter: 8 switches, 2 spare switches, 24 AWG wire, white LED strip, polyimide tape, wire labels. Tools: scissors, steel ruler, wire
stripper, multimeter, calipers, fine marker, soldering iron and solder.

Do this chapter first, at the bench. The eight switches are all of one kind, and all go into places where no iron reaches later.
Each gets two wires here, before it is fitted. The parts list has two spare switches. No two of the ten click at quite the same height, and the lift's
home switch must be the one that clicks highest: step 0.4 finds it. The two light strips of
the photo station get theirs here too.

A switch has three metal lugs, and you use two of them. Hold the switch with the lever on top and the lever's hinge at your
left. From left to right the lugs are **C** (common), **NO** (open until the lever is pressed) and **NC** (closed until the
lever is pressed); the same letters stand on the case
`[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-24, contact form on page 3, hinge lever model on page 5]`.

- **Five switches go to the control board and use C and NC,** the two outer lugs. A broken wire then looks like a pressed
  switch, and the machine stops.
- **Three switches sit behind the trays and use C and NO,** the hinge's end and the middle. A tray that is home presses its
  switch. A broken wire then looks like a missing tray, and the machine leaves that tray alone.

Cut the wires to these lengths, two of each. All of it is black: the label tells the wires apart. For the pick head's switch the length does until chapter 14, and for the three tray switches until chapter 21. The trays' wires come in two halves,
because the Pi and the trays' switches are never within reach together: you join the halves in the lift tower, in chapter 23.

| Label | Switch | Lugs | Length of each wire |
| --- | --- | --- | --- |
| `W10 XSTOP` | home, in the lift tower base | C and NC | 1450 mm |
| `W11 YSTOP` | the reach's home | C and NC | 1900 mm |
| `W12 ZSTOP` | the lift's home | C and NC | 1900 mm |
| `W13 PROBE-CUP` | pick head | C and NC | 2150 mm |
| `W14 PROBE-END` | wall end, behind the track motor | C and NC | 1250 mm |
| `W21 TRAY-A` | feed tray | C and NO | 400 mm |
| `W22 TRAY-B` | retrieved tray | C and NO | 500 mm |
| `W23 TRAY-C` | reject tray | C and NO | 600 mm |
| `W21 TRAY-A` once more | none: from the Pi to the lift tower | none | 600 mm |
| `W22 TRAY-B` once more | the same | none | 600 mm |
| `W23 TRAY-C` once more | the same | none | 600 mm |
| `W09 5V-LIGHT`, two pairs | none: one pair to each light strip | none | 350 mm |

The wire comes as pieces of 3 m, and you need nine. Cut them so, and each leaves at least 100 mm over `[derived: the table above]`:

| Piece | Cut it into |
| --- | --- |
| 1 | 2150 + 500 mm |
| 2 | 2150 + 350 + 350 mm |
| 3 | 1900 + 600 + 400 mm |
| 4 and 5 | 1900 + 600 + 350 mm each |
| 6 | 1900 + 600 mm |
| 7 | 1450 + 1450 mm |
| 8 | 1250 + 1250 + 400 mm |
| 9 | 600 + 600 + 600 + 600 + 500 mm |

The lengths and distances in the two tables above and in steps 0.2, 0.7, 1.1, 1.2, 1.4, 1.8, 1.10, 2.9, 2.11, 4.1, 4.2, 5.1, 5.2, 6.2, 6.12, 7.10, 16.1, 16.3, 16.4, 16.6, 16.10, 17.2 to 17.7, 17.10, 17.12, 20.1, 20.3, 20.5, 18.8, 21.4, 21.5, 21.6, 21.7, 21.11, 23.8, 24.4, 24.5, 24.6, 24.9, 24.10 and 24.11, and the lengths in chapter 1's two tables, are design values that nobody has tried yet
`[derived from assumed: ICD-02 sections 4 and 6 to 8 and lanes/elec/scripts/cable_runs.py, whose routing factor is a guess; ADR-0019 decision 3; places from CAD; the tray switches: findings T-0415, T-0228]`.

### Step 0.1 · Cut the twenty-six wires

- **Parts:** 24 AWG silicone wire (S-068, nine pieces of 3 m)
- **Tools:** scissors, steel ruler
- **Picture:** none needed
- **Do:** Cut the wires in the tables above, and tape each two of a pair together at their middle.
- **Check:** There are thirteen pairs: eight for the switches, three more of 600 mm, and two of 350 mm for the light strips. The two wires of a pair are equally long.
- **If not:** If a wire is short, use it for a shorter pair. More wire is sold by the 3 m piece.

### Step 0.2 · Strip one end of each wire

- **Parts:** none
- **Tools:** wire stripper
- **Picture:** none needed
- **Way round:** Only the end that goes to the switch. The other end is stripped when it is joined, and so are both ends of the three pairs of 600 mm: lay those aside, and the two pairs of 350 mm for step 0.10.
- **Do:** At one end of each of the other sixteen wires, strip off about 3 mm of insulation and twist the strands.
- **Check:** The twisted end goes through the small hole in a switch's lug.
- **If not:** If it does not go through, twist it tighter. If strands came off, cut the end off and strip it again.

### Step 0.3 · Find the lugs C, NO and NC on each switch with the meter

- **Parts:** 8 × switch (S-015)
- **Tools:** multimeter
- **Picture:** required (switch with the lever on top and the hinge at the left; the three lugs below it) — `img/A-0.3.png`, not rendered yet
- **Way round:** Lever on top, hinge at your left. Meter on the setting that beeps when its two tips touch.
- **Do:** On each switch, hold the meter's tips on the two outer lugs and press the lever.
- **Check:** It beeps while the lever is up, and is silent while the lever is down. From the left lug to the middle one it is the other way round.
- **If not:** If it is always silent or always beeps, press the tips on harder and try again. If nothing changes, take a spare switch.

### Step 0.4 · Find the switch that clicks highest

- **Parts:** 2 × spare switch (S-015)
- **Tools:** calipers, multimeter, fine marker
- **Picture:** required (the calipers' large jaws round a switch: the flat base on the fixed jaw, the lever's free end under the moving jaw, the lugs beside the jaw) — `img/A-0.4.png`, not rendered yet
- **Way round:** Number all ten switches with the marker. The switch's flat base stands on the fixed jaw, its lugs beside the jaw, and the moving jaw meets only the lever's free end. With the meter on the two outer lugs you hear the moment: the beep stops. Without a free hand for it, listen for the click. Let the lever up again before each new reading.
- **Do:** Over each of the ten switches, close the calipers slowly until the switch clicks, and write down the reading beside its number.
- **Check:** Three readings of one switch agree within 0.1 mm. Mark the switch with the highest reading `Z`. Now measure that switch's case alone, from its base to the flat face under the lever: its reading was at least 1.0 mm more `[derived: finding T-0255, a trip 6.0 mm or more above the screw holes' line, which is 5.0 mm under that face]`.
- **If not:** If readings of one switch differ by more, the jaw pushed the lever beside its end: measure again. If even the highest is less than 1.0 mm over its case, fit none of the ten to the lift: the beam would come too close to the lids. Buy another pack (S-015) and measure those.

### Step 0.5 · Solder two wires to the outer lugs of five switches

- **Parts:** none
- **Tools:** soldering iron and solder
- **Picture:** required (each wire through the hole of an outer lug; the middle lug empty) — `img/A-0.5.png`, not rendered yet
- **Way round:** The pairs W10 to W14, one to a switch. The switch marked `Z` gets the pair W12, 1900 mm long. Put the bare end through the lug's hole first. Either wire takes either lug. The middle lug stays empty.
- **Warning:** Heat ruins the switch. Use an iron of at most 30 W, its tip at about 300 °C and never over 350, for at most 3 seconds a lug `[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-24, page 6, "Terminal Connection"]`.
- **Do:** On each of the five switches, solder one wire of its pair into each outer lug.
- **Check:** With the meter on the wires' free ends, it beeps while the lever is up and is silent while you press it.
- **If not:** If it beeps only when pressed, a wire is on the middle lug: move it to the right-hand one. If it always beeps, solder joins two lugs. If it never beeps, a joint is bad.

### Step 0.6 · Solder two wires to the left and middle lugs of three switches

- **Parts:** none
- **Tools:** soldering iron and solder
- **Picture:** required (wires in the lug at the hinge's end and in the middle one; the right-hand lug empty) — `img/A-0.6.png`, not rendered yet
- **Way round:** The pairs W21 to W23 of 400, 500 and 600 mm, one to a switch. Hinge at your left again. The right-hand lug stays empty.
- **Warning:** The same limits as in step 0.5: at most 30 W, about 300 °C, 3 seconds a lug.
- **Do:** On each of the other three switches, solder one wire into the left lug and one into the middle lug.
- **Check:** With the meter on the wires' free ends, it is silent while the lever is up and beeps while you press it.
- **If not:** If it is the other way round, a wire is on the right-hand lug: move it to the middle one.

### Step 0.7 · Wrap each soldered lug in tape

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors, multimeter
- **Picture:** required (a switch from the side: two lugs wrapped, each by itself, from the case onto the wire's insulation; the third lug bare and without solder) — `img/A-0.7.png`, not rendered yet
- **Way round:** Sixteen lugs, each wrapped by itself. Cut the tape to a strip that reaches from the switch's case over the lug and the bare strands onto 4 mm of the wire's insulation.
- **Warning:** Use no heat-shrink here: hot air harms the switch, and a sleeve is too thick for some of the switches' places. Two bare lugs that touch metal together make the switch lie to the machine.
- **Do:** Around each soldered lug, wrap two turns of tape, from the switch's case onto the wire's insulation.
- **Check:** No bare metal shows at a wrapped lug, and the empty lug carries no solder. With the meter on the free ends, each switch still does what step 0.5 or step 0.6 says.
- **If not:** Peel the tape off and wrap again. Do not add a third turn: the lift's switch and the trays' switches have hardly any room for it `[derived: finding T-0400]`. Take solder off the empty lug with the iron.

### Step 0.8 · Stick the labels on the pairs

- **Parts:** wire labels (S-069)
- **Tools:** fine marker
- **Picture:** required (a label lying flat, white part at the bottom, one line of text at the top edge of the white, next to the clear part; beside it the same label round a pair, the text showing through the clear) — `img/A-0.8.png`, not rendered yet
- **Way round:** Each label is a white part to write on and a longer clear part. They are made for thicker cables: on these wires the white goes round more than twice and covers its own text, all but the last turn. So write **one line only, in the white, within 4 mm of the edge where the clear part begins**, along that edge, with letters 2 to 3 mm high `[derived: finding T-0551]`. The text is the first column of the table above. Write with a permanent marker and let it dry. With a laser printer you can print the sheets instead, in 7 point type at the same place; the maker's page has a Word template. They are not made for an inkjet printer `[verified: https://mr-label.com/product/mr-label-self-laminating-wrap-around-cable-labels-us-letter-sheets-letter-sheet-laser-printer-only-for-wire-marking-identification, 2026-12-29, "Laser Printer Only", "A fine permanent marker is a necessity"]`. Lay the pair's two wires side by side on the sticky side, along the white edge farthest from the clear part. Roll the white on first and the clear part over it, tight, with the text facing out. `W11`, `W12` and `W14` get one label about 50 mm from the switch and one near the free ends, and the three pairs of 600 mm one near each end. `W10` gets only the one near its free ends: beside its switch the wires lie in a place too narrow for a label. `W13` gets none yet: both its wires are pulled through a hole 2 mm wide in step 14.8, and a label does not pass it `[derived from CAD: finding T-0588]`. At 2150 mm they are the longest pair. The three tray switches get no label yet either: their pairs are pulled through a narrow way in chapter 21, and a label, which does not bend, sticks in it `[derived from CAD: finding T-0585]`. Until then their lengths tell them apart: `W21` 400 mm, `W22` 500 mm, `W23` 600 mm. They get theirs in step 21.6.
- **Do:** At each of these places, wrap the pair's label round its two wires.
- **Check:** You can read the whole text on every label through the clear part. There are seven pairs with thirteen labels, not counting the light strips': `W10` has one, the others two. `W13` and the three tray switches have none. The length of each pair fits its label.
- **If not:** If white covers the text, peel the label off and make a new one, with the text closer to the clear part: the sheets have far more labels than you need. If you are not sure which pair is which, measure it. The three loose pairs of 600 mm may be swapped. `W11` and `W12` are equally long too, but they may not: `W12` is the pair on the switch marked `Z`.

### Step 0.9 · Cut two pieces of light strip

- **Parts:** white LED strip (S-004)
- **Tools:** scissors
- **Picture:** required (the strip with its cut marks; a piece of three sections, cut in the middle of the metal pads) — `img/A-0.9.png`, not rendered yet
- **Way round:** The strip may be cut only at its marks, one every 25 mm. Each piece is three sections long, 75 mm.
- **Do:** Cut two pieces from the roll, each three sections long, exactly on the marks.
- **Check:** Both pieces are equally long. At each end half of every metal pad is left, one of them marked +.
- **If not:** If a cut missed its mark, cut that piece's end off and take a new one. The roll is far longer than you need.

### Step 0.10 · Strip both ends of the four short wires

- **Parts:** none
- **Tools:** wire stripper
- **Picture:** none needed
- **Way round:** The two pairs of 350 mm. Strip 3 mm at one end of each wire, for the strip, and 11 mm at the other, for a lever connector.
- **Do:** Strip the four wires at both ends and twist the strands.
- **Check:** In each pair the short bare ends lie side by side, and the two wires are equally long.
- **If not:** If strands came off, cut the end off and strip it again.

### Step 0.11 · Solder two wires to one end of each light strip

- **Parts:** none
- **Tools:** soldering iron and solder, multimeter
- **Picture:** required (the end of a strip from above: a wire flat on each pad, both leaving straight off the end) — `img/A-0.11.png`, not rendered yet
- **Way round:** Light side up. The wires lie flat on the pads and leave straight off the end of the strip, not to a side. If a clear or yellow skin covers the pads, scrape it off first. Put a little solder on each pad and on each 3 mm end, then lay the wire on its pad and melt the two together.
- **Warning:** Heat ruins the strip. No page we read gives its limit, so keep to the switches': about 300 °C, at most 3 seconds a pad. Try it on a spare piece first. Keep the joint low, about 1 mm: paper and film lie over it later.
- **Do:** On the two pads at one end of each strip, solder one wire of a pair to each pad.
- **Check:** No joint moves when you pull lightly. With the meter's tips on the two free ends of a pair it does not beep: no solder joins the pads.
- **If not:** If it beeps, melt the solder between the pads and wipe it away. If a pad came off, take a new piece of strip. `OPEN`: whether a strip bears the iron → B-001, "Power the strips"

### Step 0.12 · Mark the plus wire of each light strip

- **Parts:** polyimide tape (S-085), wire labels (S-069)
- **Tools:** scissors, fine marker
- **Picture:** required (a strip with its two wires: a flag of tape near the free end of the wire from the pad marked +) — `img/A-0.12.png`, not rendered yet
- **Way round:** Both wires are black. The one on the pad marked + gets a flag of tape about 30 mm from its free end. Round both wires goes a label made as in step 0.8, `W09 5V-LIGHT`, about 100 mm from the free ends.
- **Do:** Around the plus wire of each strip, fold a small flag of tape.
- **Check:** Follow each flagged wire back to the strip: it ends on the pad marked +.
- **If not:** Peel the flag off and put it on the other wire. A strip joined the wrong way round stays dark.

**Chapter check.** Test all eight once more from the free ends. The five switches W10 to W14 beep until you press them. The three
tray switches W21 to W23 are silent until you press them. Pull lightly on each wire: no joint moves. Each light strip has two wires at one
end, the plus wire with a flag. Lay both strips where nothing bends them until step 20.6.
## 1. Bench work: sensor wires and joint contacts
<!-- source: ICD-02 section 6 ("Topology", "Joint contact", "Wire", "Reed leads and their joints", "At the post's foot", "The base's two wires on the plug's lead"), lanes/elec/scripts/cable_runs.py; findings T-0289, T-0362 (the plug at the post's foot), T-0202 (the contacts' seats), T-0385, T-0309 (the wires' grooves); pieces bin_tower_base, bin_base_pi, bin_base_board, bin_base, bin_cap_base -->

Parts for this chapter: 8 reed sensors, 3 plug leads, sensor wire, 4 pairs of joint contacts, polyimide tape, heat-shrink,
the 5 bases, 2 cover magnets for the chapter check. Tools: scissors, steel ruler, wire stripper, soldering iron and solder,
heat gun, multimeter.

A reed sensor is a switch in glass that closes when a magnet comes near. Every cover has one: three **back sensors** for
the back covers, and five **lid sensors** for the three bin lids, the lift tower lid and the end cap lid. All eight sit in
one long loop of wire that runs through the whole machine. If a cover comes off, its sensor opens the loop and the machine
stops.

The loop crosses from base to base through **joint contacts**: two halves that press together when the bases meet. It leaves
the base for the sensors above through a small **plug** behind each bin column. Nothing is soldered in the machine, so the wires
of the bases are made here, before the bases go together. The wires of the sensors above follow in chapter 24.

Cut the wires to these lengths. All of it is the same black wire, so keep each kind in a bag with its name on it:

| Wire | How many | Length | From | To | Used in |
| --- | --- | --- | --- | --- | --- |
| BL | 3 | 350 mm | a bin column's plug | the contact at the column's left | chapter 1 |
| BR | 3 | 100 mm | a bin column's plug | the contact at the column's right | chapter 1 |
| Return | 2 | 350 mm | the contact at the left of the Pi base, and of the base | the contact at its right | chapter 1 |
| W15 left | 1 | 350 mm | the contact at the board base's left | the control board | chapter 1 |
| W15 right | 1 | 250 mm | the contact at the board base's right | the control board | chapter 1 |
| T | 2 | 700 mm | the lift tower's lid sensor | the contact at the tower's right | chapter 1 |
| C | 2 | 600 mm | the end cap's lid sensor | the contact at the end cap's left | chapter 1 |
| L | 3 | 750 mm | a bin column's lid sensor | the same column's plug | chapter 24 |
| Link | 3 | 650 mm | a bin column's lid sensor | the same column's back sensor | chapter 24 |
| R | 3 | 450 mm | a bin column's back sensor | the same column's plug | chapter 24 |

That is 23 wires, 10.80 m in all `[derived: the table above]`. Eight short **bridges** of 25 mm, 0.2 m together, are cut from the same wire in
step 1.10. The plugs are cut from ready-made leads:

| Bought lead | How many | Where it is cut | The two pieces |
| --- | --- | --- | --- |
| Plug lead, S-084 (Molex 2181130204): 425 mm of two thin wires, a socket on one end, a plug on the other | 3 | 100 mm from the socket | The socket with 100 mm goes on the joint frame's post (chapter 24). The plug with 325 mm stays with the base (this chapter) |

The lengths in both tables, and the distances in the steps below, are design values that nobody has tried yet; where they come from is said in chapter 0.

### Step 1.1 · Cut the leads of the eight reed sensors

- **Parts:** 8 × reed sensor (S-042)
- **Tools:** scissors, steel ruler
- **Picture:** none needed
- **Way round:** Measure from the sensor's body. Both leads of one sensor get the same length.
- **Warning:** Do not bend a lead right at the body, and never squeeze the body: it has glass inside.
- **Do:** Cut both leads of five sensors to 60 mm, and both leads of the other three to 40 mm.
- **Check:** Five sensors have long leads: these are the lid sensors. Three have short leads: these are the back sensors.
- **If not:** A lead cut too short cannot be used. Take a new sensor: the parts list has two spare.

### Step 1.2 · Cut each of the three plug leads 100 mm from its socket

- **Parts:** 3 × plug lead (S-084)
- **Tools:** scissors, steel ruler
- **Picture:** required (the lead with its two ends: socket with two small holes, plug with two pins inside; the cut near the socket) — `img/A-1.2.png`, not rendered yet
- **Way round:** The socket is the end with two small holes. The plug has two thin pins inside. Measure from the socket.
- **Do:** 100 mm from the socket, cut straight through both wires of each lead.
- **Check:** You have three short pieces with a socket and three long ones, 325 mm, with a plug.
- **If not:** A lead cut near the plug instead leaves too little wire for the base. Take a new lead for it.

### Step 1.3 · Cut the 23 sensor wires

- **Parts:** 28 AWG sensor wire (S-077)
- **Tools:** scissors, steel ruler
- **Picture:** none needed
- **Do:** Cut the wires in the table above, and put each kind in its bag.
- **Check:** Side by side, the wires of one bag are equally long. Ten bags hold 23 wires.
- **If not:** If two kinds got mixed up, measure them: every kind has its own length.

### Step 1.4 · Strip the ends of the wires and the leads

- **Parts:** none
- **Tools:** wire stripper
- **Picture:** none needed
- **Way round:** Leave one end of each L and each R as it is: they are cut again in chapter 24.
- **Do:** At every other end of a wire, a sensor's lead or a plug lead's cut, strip off about 5 mm of insulation.
- **Check:** Bare strands show at every end, and none is cut off or sticks out sideways.
- **If not:** If strands came off with the insulation, use the stripper's next larger notch. On a wire, cut the end off and strip again. On a lead, strip a little further back.

### Step 1.5 · Solder the wires T and C to two lid sensors

- **Parts:** none
- **Tools:** soldering iron and solder
- **Picture:** required (the lead's and the wire's bare ends side by side, pointing opposite ways) — `img/A-1.5.png`, not rendered yet
- **Way round:** Take two sensors with long leads. One gets both wires T, the other both wires C. Either lead takes either wire.
- **Do:** Lay each lead's bare end along the bare end of its wire, and solder the two together.
- **Check:** Each joint is smooth, hardly thicker than the wire, and holds when you pull lightly.
- **If not:** If a joint is a blob or has a spike, melt it again and draw the iron off along the wire. A thick joint does not fit its groove.

### Step 1.6 · Wrap each of the four joints in tape

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** none needed
- **Warning:** Use no heat-shrink here. It is thicker than the groove these joints lie in.
- **Do:** Around each of the four joints, wrap two turns of tape.
- **Check:** No bare metal shows, and the two joints of a sensor cannot touch metal to metal.
- **If not:** Peel the tape off and wrap again. Do not add a third turn.

### Step 1.7 · Lead each long plug lead through its base from behind

- **Parts:** 1 × Pi base (`bin_base_pi`, P- not allocated), 1 × board base (`bin_base_board`, P- not allocated), 1 × base (`bin_base`, P- not allocated)
- **Tools:** none
- **Picture:** required (the base from above: the narrow groove near the right-hand wall, the lead in it under the toothed strip and under the block in front of it, the plug behind the strip, the bare ends out over the right-hand wall) — `img/A-1.7.png`, not rendered yet
- **Way round:** Base open side up, its front toward you. Near the right-hand wall a groove 3 mm wide runs in the floor from the back wall forward. It passes under two things as short tunnels: first the toothed strip, 14 mm long, and then the block in front of it, 24 mm long `[derived from CAD: base_channels() in cad/parts/bin_shell.py]`. The bare ends go in from behind, the plug stays behind the toothed strip.
- **Warning:** Do this before you solder. Neither the plug nor a soldered joint in its sleeve fits through the tunnels.
- **Do:** From behind, push the lead's two bare ends along the groove through both tunnels, and draw them out over the right-hand wall.
- **Check:** About 100 mm of the lead hangs outside the right-hand wall, near the front, and the plug lies inside the base behind the toothed strip.
- **If not:** If the ends catch in a tunnel, push one wire through at a time. If a tunnel is blocked, pull the strings of plastic out with a needle.

### Step 1.8 · Solder a BL and a BR to each long plug lead

- **Parts:** 3/32 inch heat-shrink (S-080)
- **Tools:** scissors, soldering iron and solder
- **Picture:** required (plug, its two wires, one joint on BL and one on BR, the sleeves pushed back) — `img/A-1.8.png`, not rendered yet
- **Way round:** First cut six sleeves of heat-shrink 15 mm long, and slide one onto each BL and each BR, well away from the bare ends: after soldering they no longer go on. Work outside the base, beside its right-hand wall. Either wire of the lead takes either BL or BR.
- **Warning:** Keep the iron away from the printed base: it melts.
- **Do:** Lay the lead's two bare ends along one bare end of a BL and of a BR, and solder them.
- **Check:** Each plug now has one BL and one BR, each with a loose sleeve on it. Each joint is smooth and holds when you pull lightly.
- **If not:** If a joint is a blob, melt it again and draw the iron off along the wire: the sleeve has to pass over it. If a sleeve is missing, melt the joint, slide one on and solder again.

### Step 1.9 · Shrink the six sleeves over the joints

- **Parts:** none
- **Tools:** heat gun
- **Picture:** none needed
- **Warning:** Keep the hot air off the printed base: it goes soft. Hold the joints well outside its wall.
- **Do:** Slide each sleeve over its joint and warm it until it grips the wire all round.
- **Check:** No bare metal shows at either end of a sleeve, and it does not slide.
- **If not:** If metal shows, wrap the gap in two turns of tape.

### Step 1.10 · Solder a short wire across the outer pins of each contact half

- **Parts:** 4 × pair of joint contacts (S-051), 28 AWG sensor wire (S-077)
- **Tools:** scissors, steel ruler, wire stripper, soldering iron and solder
- **Picture:** required (a half from behind: six pins in a row, the short wire arching over the four inner ones) — `img/A-1.10.png`, not rendered yet
- **Way round:** Work on the back, where the six solder pins stand in a row. Cut eight pieces of wire 25 mm long and bare 3 mm at both ends.
- **Warning:** Take the iron off as soon as the solder flows. A pin that gets too hot sinks into the plastic.
- **Do:** On the back of each half, solder a short wire from the first pin of the row to the last.
- **Check:** With the multimeter set to beep, the first and the last pin beep together. The first pin and either middle pin stay silent.
- **If not:** If a middle pin beeps too, bare wire or solder touches it: melt that joint and lift the wire clear.

### Step 1.11 · Solder the wires to the contact halves, outside each base's wall

- **Parts:** 1 × lift tower base (`bin_tower_base`, P- not allocated), 1 × end cap base (`bin_cap_base`, P- not allocated)
- **Tools:** soldering iron and solder
- **Picture:** required (a base's side wall from outside: two wires out through the long opening, soldered to the back of a half; outer pins and middle pins) — `img/A-1.11.png`, not rendered yet
- **Way round:** First lift BL and BR, with their joints, back into the three middle bases. The table below says which wires go to which wall. The wall with two pins and a hooked arm is a base's right-hand wall. A right-hand wall takes the half whose pins stand firm; a left-hand wall takes the half whose pins spring in when you press them. Of the six solder pins, the one named first goes to an outer pin, the other across the two middle pins together. The two pins between stay empty.
- **Warning:** Keep the hot iron away from the printed wall. A half soldered on inside the wall cannot be pushed into its opening.
- **Do:** From inside each base, lead the two wires out through the wall's long low opening, and solder them to the half.
- **Check:** Eight halves hang outside eight walls, each on two wires. The outer and the middle pins of a half do not beep together.
- **If not:** If they beep, look for solder between two pins. In the lift tower and the end cap base, also check that no magnet lies near the sensor.

| Base | Left-hand wall: outer pin, middle pins | Right-hand wall: outer pin, middle pins |
| --- | --- | --- |
| Lift tower base | no opening | T, the other T |
| Pi base | BL, Return | BR, the same Return's other end |
| Board base | BL, W15 left | BR, W15 right |
| Base | BL, Return | BR, the same Return's other end |
| End cap base | C, the other C | no opening |

In each of the three middle bases, BL and BR come from the same plug.

### Step 1.12 · Push each contact half into its opening in the wall

- **Parts:** none
- **Tools:** none
- **Picture:** required (the half going in from outside, its rim on the step; its face level with the wall) — `img/A-1.12.png`, not rendered yet
- **Way round:** From outside the base, the wires first, the contact pins facing out.
- **Do:** Draw the wires back into the base, and push the half into the opening until its rim meets the step.
- **Check:** The half's face is level with the wall, and it stays in when you tip the base.
- **If not:** If it stands out, a wire is caught behind the rim, or the half belongs in the other kind of wall: the opening in a left-hand wall is a little smaller. If it falls out: `OPEN`: whether the halves need a drop of glue → B-006

**Chapter check.** Set the multimeter to beep when its two tips are joined. If a tip is too thick for a plug, hold it against a
needle and touch with the needle. In each of the three middle bases, one pin of the plug beeps with the outer contact pins in
the left-hand wall, and the other pin with those in the right-hand wall. At the lift tower base, the outer and the middle contact pins
are silent; lay one cover magnet (S-041) flat against the sensor, over one half of it and not over its middle, and they
beep. Do the same at the end cap base. A joint that fails is mended now, while the base is still in your hands.

## 2. Bases and their joints
<!-- source: lanes/cad/findings/T-0187.md (the base joint: pins, snap latch, release hole; male at a base's right face); lanes/cad/findings/T-0183.md (the starter's bases bin_base_pi and bin_base_board); the home switch on its stem: findings T-0373, T-0379 (cad/parts/_xhome.py), ICD-01 section 6, ICD-02 section 7; the cover sensors' wires: findings T-0309, T-0573, ICD-02 section 6; pieces bin_tower_base, bin_base_pi, bin_base_board, bin_base, bin_cap_base -->

Parts for this chapter: 1 lift tower base, 1 Pi base, 1 board base, 1 base, 1 end cap base, all with their
wires and contacts from chapter 1; 1 switch, 2 screws M2 × 10, 2 nuts M2, polyimide tape, 2 cover magnets for the chapter check; 1 small tube of thread
locker and the five screws that take it (step 2.10).
Tools: calipers, steel ruler, 1.5 mm hex key, scissors, multimeter, scrap cardboard, 2 mm hex key (only to part two bases).

Every joint between two bases is the same. The piece on the left has two tapered pins and a small hooked arm, the
latch, on its right-hand wall. The piece on the right has two holes and a slot for them in its left-hand wall, and a
small round hole in its front wall, about halfway up, beside the joint: that hole is how the latch is released `[derived from CAD: its centre 36 mm up the 71.6 mm wall, 3 to 5.5 mm from the joint face, finding T-0276]`. So the row is built from the left.

The bases carry their joint contacts and wires from chapter 1. When two bases meet, the contacts' faces meet too. Mind the loose
wires as you push: none may lie between two walls, and no wire may be pulled.

The wires get their places in the bases once the row stands, in steps 2.9 and 2.11.

**Do step 2.10 the evening before you start chapter 3.** It coats five screws for later chapters, and the coat has to dry.

### Step 2.1 · Set the lift tower base at the left end of the table

- **Parts:** 1 × lift tower base (`bin_tower_base`, P- not allocated)
- **Tools:** none
- **Picture:** required (pins and latch on the right-hand wall; the round hole in the outer wall) — `img/A-2.1.png`, not rendered yet
- **Way round:** Open side up, its whole outer wall with the round hole on the left, the pedestal toward the back.
- **Do:** At the left end of the table, set the lift tower base down with room on its right for the four other bases.
- **Check:** Two tapered pins and a small hooked arm stand out of its right-hand wall.
- **If not:** If the pins point left, turn the base round. If there are no pins, you are holding the end cap base: the lift tower base is the wider of the two end pieces.

### Step 2.2 · Push the Pi base onto the lift tower base's pins

- **Parts:** 1 × Pi base (`bin_base_pi`, P- not allocated)
- **Tools:** none
- **Picture:** required (which base is the Pi base; the two holes face the pins) — `img/A-2.2.png`, not rendered yet
- **Way round:** Open side up, the pedestals toward the back, the wall with two holes toward the lift tower base.
- **Do:** From the right, slide the Pi base along the table onto the two pins until the latch clicks.
- **Check:** The two front walls make one straight line with no gap at the joint, and a pull by hand does not part them.
- **If not:** If the latch does not click, look for strings of plastic on the pins and in their holes. To part the two bases, press a 2 mm hex key into the small round hole in the front of the right-hand base, halfway up beside the joint, and pull. `[assumed remedy; no joint has been printed]` Look at both contact halves afterwards, and push one that came out back in as in step 1.12.

### Step 2.3 · Push the board base onto the Pi base's pins

- **Parts:** 1 × board base (`bin_base_board`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Way round:** As in step 2.2: the four round collars on its floor toward the front.
- **Do:** From the right, slide the board base along the table onto the Pi base's two pins until the latch clicks.
- **Check:** As in step 2.2: one straight front, no gap, and the joint holds when pulled.
- **If not:** As in step 2.2.

### Step 2.4 · Push the base onto the board base's pins

- **Parts:** 1 × base (`bin_base`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Way round:** As in step 2.2.
- **Do:** From the right, slide the base along the table onto the board base's two pins until the latch clicks.
- **Check:** As in step 2.2: one straight front, no gap, and the joint holds when pulled.
- **If not:** As in step 2.2.

### Step 2.5 · Measure how far the stop stands behind the leaf in the end cap base

- **Parts:** 1 × end cap base (`bin_cap_base`, P- not allocated)
- **Tools:** calipers, steel ruler
- **Picture:** required (the leaf near the back wall, the square stop behind it, the ruler across the open end, the depth rod on the leaf) — `img/A-2.5.png`, not rendered yet
- **Way round:** The leaf is the thin upright strip near the back wall. The stop is the small square block on the inside of the outer wall. Hold the ruler on edge across the open left end, from the side wall to the back wall.
- **Warning:** The rod must only touch the leaf: the lightest push bends it. Read the leaf three times and keep the smallest.
- **Do:** From the ruler, read the depth to the leaf, 51 mm above the floor, and the depth to the stop's face.
- **Check:** The stop's depth less the leaf's is about 9.0 mm `[derived from CAD: STRIKER and STOP_U in cad/parts/bin_shell.py]`. Write your own figure down as **D**: step 3.7 needs it.
- **If not:** If D is more than 0.5 mm off 9.0, look for strings of plastic on the stop and for a leaf that leans, and read both again. Use the D you read, never 9.0.

### Step 2.6 · Push the end cap base onto the last base's pins

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Way round:** Open side up, its whole side wall on the outside.
- **Do:** From the right, slide the end cap base along the table onto the last base's two pins until the latch clicks.
- **Check:** At the back, one open channel runs through all five pieces and is closed at both ends.
- **If not:** If the end cap base will not go onto the pins, turn it round so the wall with two holes faces the row.

The next two steps fit the **home switch**: it tells the machine where the wall begins. It sits in the lift
tower base on two thin legs that are made to bend. It goes in now, because the cart later covers the groove for its wires.
It is set in chapter 18, once the cart is there to set it against.

The switch goes on with its two wires already on it, from chapter 0. From the lift tower base they run on to the board in step 6.10.

### Step 2.7 · Screw the home switch loosely to the plate on the two legs

- **Parts:** 1 × switch with the wires `W10` from chapter 0 (S-015), 2 × socket head screw M2 × 10 (F-008), 2 × nut M2 (F-009)
- **Tools:** 1.5 mm hex key
- **Picture:** required (switch on edge in front of the small plate, hinge at the top, lever to the right; a nut in each groove behind) — `img/A-2.7.png`, not rendered yet
- **Way round:** Switch in front of the small plate, standing on edge, the lever's hinge at the top, the lever facing right, its wires to the left. The nuts lie in the two grooves in the plate's back, which keep them from turning: no spanner is needed.
- **Warning:** The legs are thin and break if they are bent far. Hold the small plate, not the switch, while you turn a screw.
- **Do:** From the front, drive each screw through the switch and its slot into a nut held in the groove behind.
- **Check:** The switch slides left and right in the slots when you push it, and stays where you leave it. Leave it at the left end, away from where the cart will come.
- **If not:** If a screw does not catch, press its nut into the groove with a fingertip and turn again. If the switch cannot slide, loosen both screws a little.

### Step 2.8 · Tape the home switch's two wires into the groove in the floor

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** required (seen from the left: the wires down behind the small plate, in under its head, down between the legs and into the groove) — `img/A-2.8.png`, not rendered yet
- **Way round:** From the switch the wires go left, down behind the small plate, in under the block it stands on, and down between the two legs. There the groove begins: it runs left to the outer wall, and along that wall to the front.
- **Warning:** Do not twist the two wires: twisted, they stand out of the groove and the cart passes just above.
- **Do:** From the legs to the front wall, press the two wires side by side into the groove and stick short strips of tape across it.
- **Check:** No wire stands above the floor. The switch still slides from one end of its slots to the other without pulling on the wires.
- **If not:** If the wires pull, peel off the tape nearest the legs, give them a little more length and tape them again.

### Step 2.9 · Tape the three plugs and the two sensors over the walls

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** required (seen from behind: a plug hanging over the back wall, 30 mm to the left of the groove in it; a sensor over each outer wall near the front) — `img/A-2.9.png`, not rendered yet
- **Way round:** Each plug's lead goes up the groove in the back wall, near the base's right-hand end, along the wall's top 30 mm toward the lift tower, and out over it. There the plug is clear of the place where a post will stand later. Draw the lead back until its two sleeves lie on the floor close in front of the groove, not in it: about 60 mm of lead then stand over the wall. The sensor of the lift tower base and that of the end cap base hang out over the outer wall, at the front corner.
- **Do:** With one strip of tape each, stick the three plugs and the two sensors to the outside of their walls.
- **Check:** Each plug hangs outside, and no plug or sensor can fall back into a base. In each middle base both sleeves lie in front of the groove's front end.
- **If not:** If a plug does not reach over the wall, a sleeve is caught at a tunnel or the lead is caught inside: free it from the front. Do not pull on the plug.

### Step 2.10 · Put thread locker on five screws and let it dry

- **Parts:** 1 × small tube marked Vibra-Tite VC-3 (S-088), 1 × button head screw M5 × 20 (F-026), 2 × socket head screw M3 × 16 (F-004), 2 × button head screw M4 × 10 (F-024)
- **Tools:** none
- **Picture:** required (five screws standing tip up through a piece of cardboard, the last few turns of each coated all round) — `img/A-2.10.png`, not rendered yet
- **Way round:** Push the screws up through scrap cardboard, tips up and well apart, so that no wet thread touches anything. Shake the tube. The coat reaches from the tip 8 mm down the M5 screw, 6 mm down the M4 and 5 mm down the M3, and fills the grooves a third to a half.
- **Warning:** Keep every printed piece off this table: the wet liquid attacks PETG. It also burns easily. Open a window, do not breathe its vapour, and switch the soldering iron off.
- **Do:** On the tip of each of the five screws, spread the liquid all the way round the thread.
- **Check:** After a night the coat is dry: nothing comes off on a scrap of paper pressed against it. 30 minutes is the least.
- **If not:** If paper still picks something up, leave the screws longer. If a lump stands out over the thread, scrape it off when it is dry.

This is the machine's **thread locker**: a film that keeps a screw from shaking loose. The makers of the liquid ask for at least 30
minutes, a coat 1.5 times as long as the screw is thick, and grooves 30 to 50 % full
`[verified: https://www.eugenefast.com/images/pdf/VC-3%20TDS.pdf, 2026-12-28]`, and a full day's drying where it matters most
`[verified: https://www.ellsworth.com/globalassets/literature-library/manufacturer/vibra-tite/vibra-tite-catalog---bottled-products.pdf, 2026-12-26]`.
Its solvent, MEK, attacks PETG `[verified: https://www.3dfuel.com/blogs/news/pro-pctg-filament-chemical-resistance, 2026-12-26]`;
once dry, the coat is taken to be harmless to a print `[assumed: the maker names other plastics only; settled by the first build]`.

Put the dry screws in a bag marked "coated". They keep as long as you like in a cool, dry place
`[verified: https://www.ndindustries.com/wp-content/uploads/pds_vibra-tite-vc-3.pdf, 2026-12-28]`. One goes in at step 3.12, two at
step 11.6, one at step 11.7 and one at step 15.3. Three things are different about a coated screw:

- It turns stiffly all the way in, from the first turn in the metal thread. That is the coat, not a crossed thread.
- The light pull a step asks for comes only after the head sits. Until then the stiffness says nothing about how tight it is
  `[assumed: enough of the pull still reaches the head in steps 3.12, 11.6, 11.7 and 15.3; settled by B-007, reading 1.1]`.
- It may come out and go back up to five times on one coat; after that, coat it again and let it dry
  `[verified: https://docs.wcproducts.com/welcome/shop-accessories/vibra-tite-vc-3/application/applying-vc-3, 2026-12-28]`.

**If you use an ordinary liquid thread locker instead** (Loctite 242 or 243, for example): it can crack printed plastic, and its
maker says to keep it off plastics such as these
`[verified: https://datasheets.tdx.henkel.com/LOCTITE-THREADLOCKER-BLUE-242-en_US.pdf, 2026-12-28]`. It works wet, so leave out this
step and put it on when you come to each screw. All five screws pass through a printed piece on their way, so wet the metal thread they end in,
not the screw: with a toothpick, a very little inside the nut (steps 3.12, 11.7 and 15.3) or inside the plate's two holes
(step 11.6). Wipe any that touches a print off at once with a damp cloth. The screw then turns easily, not stiffly.

### Step 2.11 · Tape the sensor wires down in all five bases

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors, steel ruler
- **Picture:** required (the five bases from above, each kind of wire drawn in a colour of its own: in the grooves, along the low walls, W15 left and W15 right to the front wall, the loops of spare wire) — `img/A-2.11.png`, not rendered yet
- **Way round:** The table below says where each wire lies. The low wall in it crosses the Pi base and the board base from side to side, about a third of the way back, with three posts in front of it. In a groove, two wires lie side by side, not twisted. Tape goes across a groove wherever it is open, and stays flat.
- **Warning:** Behind the grooves' front ends everything moves later: a cable chain, the cart, and the track motor's shaft, which turns 1 mm above the floor between the toothed strip and the back wall `[derived from CAD: TM_TIP_Z in lanes/mech/section_check.py]`. No wire may lie there outside a groove.
- **Do:** Base by base, lay each wire where the table says and stick short strips of tape across it.
- **Check:** Lay the ruler's edge across each taped groove, above all between the toothed strip and the back wall: it touches the floor on both sides. Behind the grooves' front ends, no wire lies anywhere but in a groove.
- **If not:** If the ruler rocks, peel the tape off there, press both wires to the bottom of the groove and tape again. If a wire is too short for its way, use up its spare loop first.

| Base | Wires | Where they lie |
| --- | --- | --- |
| Pi base, board base, base | the plug's lead | in the groove in the floor and up the back wall |
| Pi base, board base, base | BR | from the sleeves forward to the contact on the right, its spare in a small loop on the floor in front of the sleeves |
| Pi base | BL and Return | along the front face of the low wall, close under its top edge, and round the front of its three posts, slantwise from post to wall where there is room; beside the middle post they pass over the low stop that stands there. Spare: a flat loop on the floor beside the left-hand wall |
| Board base | BL | as in the Pi base |
| Board base | W15 left, W15 right | each from its contact down to the floor, forward beside the side wall, and along the foot of the front wall. Both ends hang out over the front wall, about 60 mm from its right-hand end |
| Base | BL and Return | straight across the floor from contact to contact, spare in a flat loop, all of it in front of the groove's front end |
| Lift tower base | T, both | from the sensor down the groove in the front outer corner, along the foot of the front wall, and back beside the right-hand wall to the contact |
| End cap base | C, both | the same, mirrored: down the front outer corner, along the front wall, and back beside the left-hand wall |

In the two end bases leave 300 mm of wire and lead between the floor of the corner and the sensor, which goes up to the lid's
height later. What is over lies in a flat loop on the floor: in the lift tower base behind the small cradle, and in both not
further back than the contact. `[derived from CAD and the lengths of chapter 1: finding T-0573; no wire has been laid yet, settled by the first build]`

**Chapter check.** Push the left end of the row along the table: all five pieces move as one. At each of the four
joints the front is one straight line with no gap, and a small round hole shows halfway up the front of the right-hand
piece, beside the joint. In the lift tower base the home switch clicks when you press its lever with a fingertip.

Now the contacts, with the multimeter set to beep and a needle at each tip as in chapter 1. One pin of each plug beeps with one
pin of the next plug. With a cover magnet on the lift tower's sensor, one pin of the first plug beeps with the free end of W15
left. With a cover magnet on the end cap's sensor, one pin of the last plug beeps with the free end of W15 right. If one stays
silent, part the bases between the two places and look for a contact half that is not level with its wall.

Last, the five coated screws are dry before you open chapter 3.

## 3. Cart: track motor, cart plate and bridge
<!-- source: ADR-0016 Amendment 3 C7 items 4, 7 and 9 (order, grip), ADR-0027 Amendment 2 and ICD-01 section 6 hard stop row (the switch and its setting); findings T-0305, T-0319, T-0330, T-0336; pieces track_motor_mount, cart_bridge -->

Parts for this chapter: 1 track motor mount, 1 track motor, 1 pinion, 1 switch, 2 screws M2 × 10, 2 nuts M2, 4 screws
M3 × 8, 1 gantry kit, 1 cart bridge, 1 nut M5, 1 button head screw M5 × 20 with its coat of thread locker, 2 cable ties, polyimide tape. Tools: hex
keys 1.5, 2, 2.5 and 3 mm, spanners 8 and 10 mm, flat file, calipers, steel ruler.

All of this is done on the bench. The cart runs along the wall on the track rail. Its motor turns a steel gear wheel, the
pinion, on the toothed strip in the bases. The switch behind the motor tells the machine where the wall ends. **Set it
now:** once the cart is in the wall, no key reaches its screws.

Nothing is drilled in the cart plate.

The screw of step 3.12 needs its thread locker dry. If you have not coated the five screws yet, do step 2.10 now, away from
the printed pieces: they need 30 minutes at the least, and a night is better.

The figures of steps 3.3, 3.7, 3.8 and 3.12, and what is said below about a jam, are design values that nobody has tried
yet. So is the side each motor's socket faces (steps 3.6, 7.7 and 11.10). So are the figures behind steps 18.1 and 18.2, which set the home switch: its click has to come 0.2 to 0.4 mm before the cart
meets the nib, a card is 0.305 mm thick, and a sheet of printer paper is taken as 0.1 mm
`[derived from assumed: ADR-0016 Amendment 3 C7 items 7 and 9; ICD-01 section 6, hard stop row and X home row; finding T-0380]`.

### Step 3.1 · Press a nut into each groove of the track motor mount's web

- **Parts:** 1 × track motor mount (`track_motor_mount`, P- not allocated), 2 × nut M2 (F-009)
- **Tools:** none
- **Picture:** required (the two grooves on the side of the web that faces the motor) — `img/A-3.1.png`, not rendered yet
- **Way round:** Plate flat on the table, the upright web at the back. The arm points left. The grooves are in the web's front, where the motor will stand.
- **Do:** In the web's front face, press one nut flat into each of the two grooves, over the slot.
- **Check:** Each nut lies flat in its groove and cannot turn. Through each slot you see the nut's hole.
- **If not:** If a nut turns, it lies on the groove's edge. If it will not go in, clean strings of plastic out of the groove.

### Step 3.2 · Screw the switch loosely to the back of the web

- **Parts:** 1 × switch with the wires `W14` from chapter 0 (S-015), 2 × socket head screw M2 × 10 (F-008)
- **Tools:** 1.5 mm hex key
- **Picture:** required (switch on edge behind the web, hinge at the top, lever to the right) — `img/A-3.2.png`, not rendered yet
- **Way round:** Switch behind the web, standing on edge, the lever's hinge at the top, the lever facing right, away from the arm.
- **Do:** From behind, drive both screws through the switch and the slots into the nuts until the switch just stays put.
- **Check:** The switch slides left and right in the slots when you push it, and stays where you leave it.
- **If not:** If a screw does not catch, hold its nut in the groove with a fingertip.

### Step 3.3 · File the flat on the track motor's shaft 6 mm longer

- **Parts:** 1 × track motor (S-047, the shorter of the two large motors)
- **Tools:** flat file, steel ruler
- **Picture:** required (the flat before and after) — `img/A-3.3.png`, not rendered yet
- **Way round:** Tape over the gap where the shaft enters the motor, so that no filings get in.
- **Do:** From the flat's inner end, file on toward the motor until the flat is 21 mm long, measured from the shaft's end.
- **Check:** The flat is one level face from the shaft's end to 21 mm. As sold it is 15 mm long.
- **If not:** If there is a step where the new part begins, file it level with the old part. The pinion's screw stands there.

### Step 3.4 · Slide the pinion onto the shaft

- **Parts:** 1 × pinion (S-044)
- **Tools:** none
- **Picture:** required (teeth at the shaft's end, plain hub toward the motor) — `img/A-3.4.png`, not rendered yet
- **Way round:** The plain hub toward the motor, the teeth at the shaft's end. The set screw in the hub faces the flat.
- **Do:** On the motor's shaft, slide the pinion toward the motor until 1 mm of shaft stands out past the teeth.
- **Check:** There is a gap of about 1 mm between the hub and the motor's raised ring `[derived from CAD: PIN_Z and FACE_Z in cad/parts/track_motor_mount.py]`.
- **If not:** If the pinion stops early, turn its set screw back until it no longer shows inside the bore.

### Step 3.5 · Tighten the pinion's set screw onto the flat

- **Parts:** none
- **Tools:** 2 mm hex key
- **Picture:** none needed
- **Do:** In the pinion's hub, tighten the set screw onto the flat.
- **Check:** Hold the motor and twist the pinion: pinion and shaft turn as one. The pinion does not slide on the shaft.
- **If not:** If the pinion slips, its screw stands beside the flat. Loosen it, turn the pinion a little and tighten it again.

### Step 3.6 · Screw the track motor onto its mount

- **Parts:** 4 × socket head screw M3 × 8 (F-021), 2 × cable tie (S-076), polyimide tape (S-085)
- **Tools:** 2.5 mm hex key
- **Picture:** required (pinion through the large hole, screw heads sunk in the plate's underside; the two open ties round the web's tab) — `img/A-3.6.png`, not rendered yet
- **Way round:** First hang two open ties round the tab beside the web, because the motor covers its front: from the left, push each tie's end along the tab's front and out to the back through a window. The heads stay at the left. Tie them shut in step 16.10, not now. The motor goes on top of the plate, the pinion hanging down through the large hole. Hold both over the table's edge, so that the pinion is free. The motor's socket faces front, away from the web.
- **Do:** From below, drive the four screws through the plate into the motor.
- **Check:** The motor's face lies flat on the plate. The four heads are sunk in the plate, and the web stands clear of the motor. Both ties still slide in their windows: tape their ends together on top of the motor, at its left.
- **If not:** If the motor rocks, something lies under it: take it off and look at the plate and at the pilot hole.

### Step 3.7 · Slide the switch until it clicks at the right depth

- **Parts:** none
- **Tools:** calipers, steel ruler
- **Picture:** required (ruler flat on the motor's right side and sticking out behind it, the depth rod on the lever's tip) — `img/A-3.7.png`, not rendered yet
- **Way round:** Lay the ruler flat on the motor's right side, sticking out behind the motor. First read the depth to the plate's right edge, which may be nearly 0. Next push the lever's tip in with the depth rod until the switch clicks, and read that depth from the same ruler.
- **Do:** Behind the motor, slide the switch until its click comes D − 2.5 mm deeper than the plate's edge.
- **Check:** The depth at the click less the depth to the plate's edge is your D from step 2.5, less 2.5 mm: about 6.5 mm.
- **If not:** If the switch reaches the end of its slots first, read D again as in step 2.5.

### Step 3.8 · Tighten the switch's two screws

- **Parts:** none
- **Tools:** 1.5 mm hex key, calipers, steel ruler
- **Picture:** none needed
- **Do:** Behind the web, tighten both screws a little at a time, one after the other.
- **Check:** Read both depths again as in step 3.7. Their difference is still D − 2.5 mm, within 0.05 mm.
- **If not:** The switch moved as it was tightened. Loosen both screws and do step 3.7 again; a few tries are normal.

### Step 3.9 · Bolt four wheels to the cart plate

- **Parts:** 1 × gantry kit (S-024: the plate, 4 wheels with their screws M5 × 25, 2 plain and 2 eccentric spacers)
- **Tools:** 3 mm hex key, 8 mm spanner
- **Picture:** required (order of the parts on one screw; which row of holes gets the eccentric spacers) — `img/A-3.9.png`, not rendered yet
- **Way round:** The row with three wider holes is the front: it gets the two eccentric spacers. The row of five equal holes is the rear: it gets the two plain ones. On each screw: head, plate, spacer, thin washer, wheel, lock nut.
- **Do:** At the plate's four corners, bolt on a wheel, each on the outer hole of its row.
- **Check:** All four heads are on top of the plate and all four wheels under it. Each wheel spins freely and does not wobble.
- **If not:** If a wheel does not spin, its lock nut is too tight or its thin washer is missing.

If a wheel comes in pieces, put it together first: a bearing, a thin washer, a bearing. So each wheel takes two thin washers, one
between its bearings and one against the spacer. The kit's seller does not say so; this is the order in another shop's manual for the same wheel
`[verified: https://makerhardware.net/knowledge-base/build-manuals/actuators/c-beam-actuator-kit/, 2026-12-26]`.

### Step 3.10 · Push the nut up into the cart bridge's stem

- **Parts:** 1 × cart bridge (`cart_bridge`, P- not allocated), 1 × nut M5 (F-027)
- **Tools:** 3 mm hex key
- **Picture:** required (the narrow stem at the front, its six-sided pocket from below) — `img/A-3.10.png`, not rendered yet
- **Way round:** The stem is the narrow piece at the front. Its pocket opens downward and has six sides.
- **Do:** From below, push the nut up into the stem's pocket with the key until it stops.
- **Check:** Look down the hole in the stem's top: the nut's thread fills it. The nut cannot turn.
- **If not:** If the nut stops early, there is support plastic left in the pocket. Pick it out.

### Step 3.11 · Slide the bridge onto the cart plate's rear edge

- **Parts:** none
- **Tools:** none
- **Picture:** required (stem between the two rear wheels, the plate's edge in the bridge's slot) — `img/A-3.11.png`, not rendered yet
- **Way round:** Bridge behind the plate, its stem between the two rear wheels, the plate's rear edge in the bridge's slot.
- **Do:** From behind, push the bridge onto the plate until the two pads in its slot touch the plate's edge.
- **Check:** Both pads touch: no light shows between either pad and the edge. The stem's hole lies under the plate's middle rear hole.
- **If not:** If one pad stands off, the bridge is on askew. Pull it back and push on both sides at once.

### Step 3.12 · Screw the bridge to the cart plate

- **Parts:** 1 × button head screw M5 × 20 (F-026), its thread locker (S-088) dry since step 2.10
- **Tools:** 3 mm hex key
- **Picture:** none needed
- **Way round:** The coat on the screw is dry, so it turns stiffly all the way down. Turn until the head sits on the plate. Only after that comes the light pull, about 0.2 N m: hold the key by its long arm, the short one in the screw.
- **Do:** With both pads held against the plate's edge, drive the screw down through the plate's middle rear hole into the nut.
- **Check:** Both pads still touch the edge. The bridge does not turn on the plate when you push its left end back and forth.
- **If not:** If a pad has moved off, loosen the screw, push both pads home and tighten it again. If the screw pushes the nut down instead of catching, hold the nut up from below with another key.

**First build:** take reading 1.1 of B-007 here, for this M5 screw, while its head is still 2 mm off the plate. If it already sits, turn it back that far. The weight hangs from the key's long arm. Then tighten the screw as above.

**Chapter check.** Two pieces lie on the bench. The track motor on its mount: the pinion turns with the shaft and the
switch clicks when you press its lever. The cart: four free wheels, and the bridge square on its plate.

**If the cart ever jams** and the track motor stalls, the bridge can shift on its one screw. Loosen the screw, push both
pads against the plate's edge as in step 3.11, tighten it and calibrate the machine again. The coat on the screw's thread
serves up to five times (step 2.10).

## 4. Inside the base: control board, Pi, pump and valve
<!-- source: ICD-02 sections 7 and 8 (W16, W20); lanes/mech/base_layout.py (T-0089); findings T-0183, T-0311 (the two decks), T-0399, T-0412 (the tray's screws, the straps' grooves, the higher bosses), T-0427; T-0456 (the three saddles, the valve and the tee 6 mm further back), T-0558 (the tee's seat and its two ties); cad/parts/bin_shell.py "what stands in the bases": DECK_POSTS, DECK_RIBS, PI_HOLES, PI_STANDOFF, SENSOR_C, REG_BODY, TRAY_SCREWS, TRAY_BOSS, PUMP_FEET, STRAPS, tee_seat(), tee_ties(), STRAP_GROOVE, COIL_SADDLES; pieces bin_deck_pi, bin_deck_board, bin_board_tray -->

Parts for this chapter: 1 control board, 1 board tray, 1 board deck, 1 valve, 1 pump, 1 tee, 1 Pi deck, 1 Raspberry Pi, 1 vacuum
sensor, 1 sensor cable, 1 regulator, 1 USB cable, 12 screws M3 × 8, 2 flat head screws #6-32, 6 screws M2.5 × 6, 4 rubber feet, 7 cable ties.
Tools: two Torx screwdrivers, a Phillips screwdriver no. 2, scissors.

Two bases get their electronics now, while they are open from above: the **board base** the control board, the pump, the valve and the
tee; the **Pi base** the Pi, the vacuum sensor and the lights' regulator. A **deck** is a thin plate that lies on the low wall
across the base. Under it, between that wall and the back, the cable chain of the cart will run. **Nothing may lie on the floor under a deck.** The chain goes in with its cables in chapter 17, pushed in
from the lift tower base. Only the two loops of ties that will hold its end are hung now, in step 4.2.

The screws sit deep in the bases: the decks' 47 mm below the rim, the board tray's two 59 mm
`[derived from CAD: BASE_H, DECK_TOP, SHELL and TRAY_BOSS in cad/parts/bin_shell.py]`. You need a screwdriver with a bare shaft of at
least 65 mm. The decks go in first, while nothing tall stands in front of their screws.

Touch something metal that is earthed, such as a radiator, before you pick up a bare circuit board, and hold the board by its edges.
Nothing is plugged into the wall in this chapter. The Pi's power cord comes in later, in steps 8.10 to 8.12.

### Step 4.1 · Screw the control board to its tray

- **Parts:** 1 × control board (S-017), 1 × board tray (`bin_board_tray`, P- not allocated), 4 × thread-forming screw M3 × 8 (F-006)
- **Tools:** Torx screwdriver that fits the screws
- **Picture:** required (the tray's four posts under the board's four outer holes; the middle hole empty) — `img/A-4.1.png`, not rendered yet
- **Way round:** On the bench. The tray's posts point up, the board's parts too. The tray has only four posts, and they meet the board's four outer holes in one way only. The board's fifth hole, near its middle, stays empty.
- **Do:** Through the board's four outer holes, drive one screw each into the tray's posts.
- **Check:** The board does not move on the tray, and no screw head touches a part or a solder joint beside its hole.
- **If not:** If the holes do not meet the posts, turn the board round flat on the tray. If a screw will not pass through the board, do not force or drill it: `OPEN`: the size of the board's holes is read off a drawing, about 3 mm → `elec` (B-002 stage 1 looks at the board)

### Step 4.2 · Screw the valve and tie the tee to the board deck, and hang two loops

- **Parts:** 1 × board deck (`bin_deck_board`, P- not allocated), 1 × valve (S-089), 2 × flat head screw #6-32 × 1/4 in (F-029), 1 × push-in tee (S-014), 6 × cable tie (S-076)
- **Tools:** Phillips screwdriver no. 2, scissors
- **Picture:** required (the deck from above: three small cells at the left, the valve standing in the middle with nothing over the small hole in its top, the tee at the right in its channel, one opening up, a tie over each of its two arms; in front of both, along the deck's front edge, three low saddles with nothing on them; from below: the valve's two screw heads, one behind the other and level with the plate, and the two ties of the tee, each in its groove from slot to slot) — `img/A-4.2.png`, not rendered yet
- **Way round:** Ribs up, the row of three cells at the left, the three screw holes toward you. The three low blocks along the front edge, each with two small holes in its top, are saddles for the motor cables' spare length: they stay empty until step 17.10. The valve and the tee go behind them. The valve stands upright over the two round holes in the middle, its port marked `IN` to the left, its port marked `OUT` to the right. Its two screws come from below: the holes are widened there, so that the heads go in. Stop when the valve no longer turns. The tee stands in the short channel at the right, between its two walls: two of its openings point left and right, the third straight up. Each of its two arms gets one tie. There are two slots beside each arm, one in front and one behind. Push the tie down through one, forward or back under the deck and up through the other: a shallow groove under the deck joins the two, and the tie lies in it. The head stays above, beside the arm. Last come two loops for the cable chain, in the four small slots at the deck's right end, beyond the tee. One tie is too short for a loop: hook two end to end for each. They go down through a front slot, up through the slot behind it, head on top, closed by two or three teeth only.
- **Do:** From below, drive the two screws through the deck into the valve, and close the tee's two ties and the two loops on top.
- **Check:** Valve and tee do not slide, and the tee does not lean. Its third opening points straight up, and its left and right openings are clear of the ties. A finger drawn along the underside meets nothing that stands out, neither a screw head nor a tie: the cable chain passes close under it. All openings for tubes are free, and so is the small hole in the valve's top. At the right end two loose loops hang about 20 mm below the deck.
- **If not:** If the tee does not go down into its channel, clean strings of plastic out of it. If it leans, it does not stand on the channel's floor: cut the ties and press it down first. If a tie stands out below, it lies beside its groove: loosen or cut it, lay it in and pull again. If a tie's head is underneath, pull the tie on through the slot until the head is above. If a screw head stands out, clear the widened hole of stray plastic and turn the screw in again; never put a washer under it.

### Step 4.3 · Screw the board deck into the board base

- **Parts:** 3 × thread-forming screw M3 × 8 (F-006)
- **Tools:** Torx screwdriver that fits the screws
- **Picture:** required (the deck on the low wall, its three screws in front of the wall) — `img/A-4.3.png`, not rendered yet
- **Way round:** The free ends of the wires W15 left and W15 right hang out over the front wall since step 2.11: tape them there, they stay outside until step 6.11. The deck goes in as in step 4.2, its screw holes toward the front, over the three posts in front of the low wall.
- **Do:** In the board base, drive the three screws down through the deck into the posts.
- **Check:** The deck lies flat on the low wall and does not rock. From behind you see an empty space under its whole length, but for the two loops at the right, whose lower ends lie on the floor.
- **If not:** If it rocks, look for a wire or a string of plastic on the wall and the posts. A screw that turns without getting tight has stripped its post: stop there and leave it out. `OPEN`: the repair of a stripped post → `cad`

### Step 4.4 · Screw the board tray to the floor of the board base

- **Parts:** 2 × thread-forming screw M3 × 8 (F-006)
- **Tools:** Torx screwdriver that fits the screws
- **Picture:** required (from above: the tray at the right, a screw in the raised ring beside each end of the board, a finger's width free to the front wall) — `img/A-4.4.png`, not rendered yet
- **Way round:** First lower the tray flat onto the floor at the right-hand end of the base, in front of the low wall. The edge with the screw terminals and the row of sockets faces front, the power terminal is at the left. The tray has a raised ring beside each end of the board: the left one toward the back, the right one near the front wall. Each stands over a small hole in the floor.
- **Warning:** Stop as soon as a head touches its ring. The thread is cut in the thin floor and strips if you turn on.
- **Do:** In front of the low wall, drive one screw down through each of the tray's two raised rings into the floor.
- **Check:** The tray does not move when you push it, and both heads touch their rings. A narrow lane stays free along the front wall, for the 24 V wires.
- **If not:** If the tray's rear edge meets the wire on the low wall, set the rear edge down first and push the wire up to the wall's top edge. If the tray does not lie flat, something is under it, or it touches the deck's post at its right: move it a little to the left. If a screw finds no hole, move the tray until you see the hole through the ring. A screw that turns without getting tight has stripped its hole: as in step 4.3.

### Step 4.5 · Press the pump onto its four feet

- **Parts:** 1 × pump (S-007), 4 × rubber foot (S-072)
- **Tools:** none
- **Picture:** required (the four feet in their collars, sticky side up; the pump over them) — `img/A-4.5.png`, not rendered yet
- **Way round:** The four round collars are on the floor, to the left of the tray. First stand one foot in the middle of each, its sticky side up. The pump is round and lies in the hollow between the feet: its thinner metal end to the front, over the two taller collars, and its two openings for tubes to the back, the one marked `IN` above the one marked `OUT`.
- **Do:** From above, press the pump down onto the four sticky feet.
- **Check:** The pump stands on all four feet, touches neither the board nor a wall, and comes up with its feet when you lift it a little.
- **If not:** `OPEN`: what to do if the pump rocks or its round side does not stick to the feet. The collars are placed from the maker's drawing (finding T-0566); nobody has laid a real pump on them yet → `cad` (T-0413; B-002 looks at the pump)

### Step 4.6 · Cut the threads for the Pi in the Pi deck

- **Parts:** 1 × Pi deck (`bin_deck_pi`, P- not allocated), 4 × thread-cutting screw M2.5 × 6 (F-012)
- **Tools:** Torx screwdriver that fits the screws
- **Picture:** required (the Pi deck from above: the four small bosses at the left, two more at the right) — `img/A-4.6.png`, not rendered yet
- **Way round:** On the bench, ribs up, the screw holes toward you. The Pi's four bosses are at the left. Later the Pi's board lies between each head and its boss, so the screws never go in deeper than this step takes them.
- **Do:** Into each of the Pi's four bosses, drive a screw until the Pi's board would just fit under its head, and take it out again.
- **Check:** By hand you feel the thread: each screw goes in again with little force. The underside of the deck is smooth. Keep the four for step 4.10.
- **If not:** If a tip came out underneath, you went too deep: scrape off the ridge it leaves, or it rubs on the cable chain. If a boss splits, print the deck again. Do not leave this step out: once the deck is in the base, its rear edge hangs free and bends if you push hard on a screw.

### Step 4.7 · Screw the vacuum sensor to the Pi deck

- **Parts:** 1 × vacuum sensor (S-049), 2 × thread-cutting screw M2.5 × 6 (F-012)
- **Tools:** Torx screwdriver that fits the screws
- **Picture:** required (the sensor on its two bosses, one socket to the left, the tube's port up) — `img/A-4.7.png`, not rendered yet
- **Way round:** The two bosses at the right of the deck stand corner to corner. The sensor's port points up, and one of its two white sockets faces left, toward the Pi's place. The two other holes of the sensor stay empty.
- **Do:** On the bench, drive the two screws through the sensor's corners into the two bosses.
- **Check:** The sensor sits level on both bosses and does not turn.
- **If not:** If only one hole meets a boss, turn the sensor by a quarter turn or a half turn. If no way fits, stop there: `OPEN`: the places of the sensor's holes are guessed → `elec` (B-002 stage 1 looks at the sensor)

### Step 4.8 · Screw the Pi deck into the Pi base

- **Parts:** 3 × thread-forming screw M3 × 8 (F-006)
- **Tools:** Torx screwdriver that fits the screws
- **Picture:** required (the deck without the Pi, the left screw in front of the Pi's place) — `img/A-4.8.png`, not rendered yet
- **Way round:** The Pi's bosses at the left, the screw holes toward the front. The Pi stays off for now. The left screw sits close in front of the Pi's corner, and nobody knows yet whether a screwdriver gets to it past the Pi.
- **Do:** In the Pi base, drive the three screws down through the deck into the posts in front of the low wall.
- **Check:** As in step 4.3: flat, no rocking, and an empty space under its whole length.
- **If not:** As in step 4.3.

### Step 4.9 · Lay the regulator between its stops

- **Parts:** 1 × regulator from 24 V to 5 V (S-057)
- **Tools:** none
- **Picture:** required (the regulator on its side, the printed face toward the front wall, the end with the input terminals at the left, the groove for the rail toward the back) — `img/A-4.9.png`, not rendered yet
- **Way round:** Flat on one of its two large sides. The narrow face with the print looks to the front wall, the groove for a metal rail to the back. The end with the input terminals (`-Vin`, `+Vin`) is at the left, the output end at the right: read the print beside the terminals.
- **Do:** In front of the Pi deck, lay the regulator down on the two low rails, between the printed stops.
- **Check:** It lies flat on both rails and does not slide in any direction. Air can pass under it. The lane along the front wall is free.
- **If not:** If it does not go down, it lies the wrong way round: it fits only with the print to the front and the input at the left. If it does lie so, look for strings of plastic at the stops. Nothing holds it from above. That is meant: it comes out again when its wires are screwed on.

### Step 4.10 · Screw the Pi to its deck

- **Parts:** 1 × Raspberry Pi 4 (S-001)
- **Tools:** Torx screwdriver that fits the screws
- **Picture:** required (from above: the USB sockets at the right, the double row of pins at the back) — `img/A-4.10.png`, not rendered yet
- **Way round:** The USB sockets point right, toward the board base. The double row of pins is at the back, the small power socket at the front. The four screws are those of step 4.6.
- **Warning:** Do not lean on the two rear screws: the deck's rear edge hangs free.
- **Do:** Through the Pi's four corner holes, turn the four screws into the threads you cut, until the heads touch.
- **Check:** The Pi sits level on all four bosses. The deck's rear edge still stands straight.
- **If not:** If a screw goes in hard, it has missed its thread: turn it backward until it clicks, and turn it in again.

### Step 4.11 · Plug the sensor's four wires onto the Pi

- **Parts:** 1 × sensor cable with one white plug and four single sockets (S-050)
- **Tools:** none
- **Picture:** required (the Pi's left end from above: red, blue and yellow side by side in the front row, three pins free behind them, black further right in the back row) — `img/A-4.11.png`, not rendered yet
- **Way round:** First push the white plug into the sensor's left socket. Count the Pi's pins from the left end. Front row: red on the 1st, blue on the 2nd, yellow on the 3rd. Back row: black on the 7th. The first three of the back row stay free: they are the screen's.
- **Warning:** Three pins at the left end of the back row are 5 V and ground. Red, blue or yellow on one of them can destroy the sensor or the Pi.
- **Do:** Onto the Pi's double row of pins, push the four single sockets, each on the pin of its colour.
- **Check:** Say it aloud: front row red, blue, yellow; back row, seventh pin, black. The cable runs over the deck's rib, not under it.
- **If not:** If your cable has other colours, stop there: look at the names printed beside the sensor's socket. 3.3V is red's place, SDA blue's, SCL yellow's, GND black's.

### Step 4.12 · Connect the Pi to the control board with the USB cable

- **Parts:** 1 × USB cable of 0.8 m (S-059), 1 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** required (the cable from the Pi's USB sockets through the window between the two bases, over the deck, to the board; the coil in the Pi base) — `img/A-4.12.png`, not rendered yet
- **Way round:** Look on the board, near its small USB socket, for two pins named `SW_USB` (some of the maker's drawings call them `USB_5V`): no small black cap may sit across both. If one does, pull it off. The big plug goes into any USB socket of the Pi, the small one through the window high in the walls between the two bases. Coil and tie the spare length in the front right corner of the Pi base, above the three small cells.
- **Do:** Through the window between the bases, connect a USB socket of the Pi to the small USB socket of the board.
- **Check:** Both plugs sit and do not fall out when you move the cable. No cable hangs behind a deck or lies in the lane along the front walls.
- **If not:** If the small plug does not go in, turn it over: it fits one way only. Do not force it. If you cannot find `SW_USB`, look at the drawing that came with your board.

> OPEN: the tubes from the pump to the valve, the tee and the sensor. The sizes of the pump's and the valve's openings are not known, so which tube fits which, and what joins them, is not decided → `mech`, `docs` (B-002 step 1 measures them; proposed in finding T-0399)

**Chapter check.** Look into the two bases from above. Pi base: the regulator in front, the Pi behind it at the left, the sensor at
the right. Board base: the pump at the left, the board at the right, valve and tee behind them. A lane along both front walls is
empty, and so is the floor under both decks, but for the two loops of ties. Behind the decks nothing hangs down. Two wires hang out over the board base's front wall: W15 left and W15 right.

## 5. Power: jack, fuse and the 24 V wires
<!-- source: ADR-0019 decisions 1, 2, 3 and 8; ICD-02 sections 7 (jack, fuse holder, wire notches, floor wire lane) and 8 (W01; "Plus and minus at the board"); findings T-0183, T-0243, T-0378, T-0400; cad/parts/bin_shell.py JACK, JACK_BODY, FUSE, WIRE_NOTCH -->

Parts for this chapter: 1 power jack, 1 fuse holder, 1 fuse, red and black 18 AWG wire, 1 lever connector, 1 wire label, 1
24 V adapter, 1 mains cord. Tools: scissors, steel ruler, wire stripper, small flat screwdriver, multimeter, fine marker.

The 24 V come in at the jack in the lift tower base's outer wall. The red wire goes through the fuse, both wires run along the
floor to the control board in the board base. Nothing here is soldered. All three bases are still open from above.

**The board has no known protection against swapped wires, so its end of the wires stays free until the meter has shown that red
is plus.** Plug the adapter in only in step 5.9, and pull it out again before step 5.12.

A **lever connector** joins wires without a tool. Lift its lever, push the bare end in, press the lever down. It is clear, so you
can see how far the wire goes. It takes 11 mm of bare wire
`[verified: https://cdn.automationdirect.com/static/specs/221serieslevernuts.pdf, 2026-12-24, 221-412]`.

### Step 5.1 · Cut one red and one black wire

- **Parts:** red 18 AWG wire (S-066), black 18 AWG wire (S-067)
- **Tools:** scissors, steel ruler
- **Picture:** none needed
- **Do:** Cut one red and one black wire, each 1050 mm long.
- **Check:** Side by side the two are equally long. Keep the rest: the pump, valve and lights need it.
- **If not:** If one is short, cut a new one and keep the short one for the lights.

### Step 5.2 · Strip the ends of both wires and of the fuse holder

- **Parts:** 1 × fuse holder (S-061)
- **Tools:** wire stripper, scissors
- **Picture:** required (which end gets 11 mm and which gets 6) — `img/A-5.2.png`, not rendered yet
- **Way round:** If the holder's red lead is one loop, cut it through at its middle first. 11 mm on one end of the red wire and on one lead of the holder; 6 mm on the holder's other lead and on every other end.
- **Do:** On the red wire, the black wire and the holder's two leads, strip all six ends and twist the strands.
- **Check:** Two ends are bare for 11 mm, four for 6 mm. No strand stands out sideways.
- **If not:** If strands came off with the insulation, cut the end off and strip it again with the next larger notch.

### Step 5.3 · Screw the fuse holder and the black wire into the jack

- **Parts:** 1 × power jack (S-033)
- **Tools:** small flat screwdriver
- **Picture:** required (the jack's two terminals with their marks; the holder's lead at plus, the black wire at minus) — `img/A-5.3.png`, not rendered yet
- **Way round:** The terminals are marked + and −. The holder's 6 mm lead goes to +, either 6 mm end of the black wire to −.
- **Do:** In the jack's two terminals, screw down the holder's short-stripped lead at + and the black wire at −.
- **Check:** Neither wire comes out when you pull. No loose strand reaches from one terminal to the other.
- **If not:** If a strand stands out, take the wire out, twist it again and put it back. If you see no marks, go on: step 5.10 shows which is which.

### Step 5.4 · Join the fuse holder to the red wire

- **Parts:** 1 × lever connector for two wires (S-058)
- **Tools:** none
- **Picture:** required (both levers down; both bare ends seen through the clear case, up to the end) — `img/A-5.4.png`, not rendered yet
- **Way round:** Open both levers. The holder's free lead goes into one hole, the red wire's 11 mm end into the other. Then close both levers.
- **Do:** Into the lever connector, push the holder's free lead and the red wire, and press both levers down.
- **Check:** Through the clear case both bare ends reach the end of their holes, and no bare wire shows outside. Neither comes out when you pull.
- **If not:** Lift that lever, pull the wire out, look at its bare length against the gauge on the connector's side and push it in again.

### Step 5.5 · Press the fuse into its holder

- **Parts:** 1 × pink 4 A fuse (S-062)
- **Tools:** none
- **Picture:** none needed
- **Do:** Into the open fuse holder, press the pink fuse until it sits, and close the cap.
- **Check:** With the meter on its beep setting, it beeps between the jack's + terminal and the red wire's free end.
- **If not:** If it is silent, press the fuse in further, and look at the lever connector again as in step 5.4.

### Step 5.6 · Push the jack's socket out through the lift tower base's wall

- **Parts:** none
- **Tools:** none
- **Picture:** required (from inside: the jack in its cradle, the socket in the round hole, its terminals toward the bins) — `img/A-5.6.png`, not rendered yet
- **Way round:** From inside the lift tower base. The hole is in the outer wall, near the front, 11 mm across, with three small ribs inside. Below it is a cradle with two low cheeks. The terminals point toward the bins.
- **Do:** Inside the lift tower base, push the socket between the ribs of the round hole and lay the jack's body between the cheeks.
- **Check:** From outside you can see into the socket, and the jack does not turn. It has no nut: the wall and the cradle hold it.
- **If not:** If the socket does not go in, look for strings of plastic in the hole. The three ribs may be pressed flat, so push firmly; if it still stops, scrape them lower with a knife, a little at a time.

### Step 5.7 · Lay the fuse holder in its cradle

- **Parts:** none
- **Tools:** none
- **Picture:** required (the holder between its two cheeks, to the right of the jack; the spare lead folded beside it) — `img/A-5.7.png`, not rendered yet
- **Way round:** The second cradle is to the right of the jack, on the way to the Pi base. The lever connector lies on the floor to the right of the holder.
- **Do:** To the right of the jack, press the fuse holder down between the two cheeks.
- **Check:** The holder's cap points up or to the side, so that you can open it. The leads lie on the floor and nothing pulls at the jack.
- **If not:** `OPEN`: what to do if your holder does not fit the cradle, which is drawn for a guessed size → `cad` (B-002 measures the holder)

### Step 5.8 · Lay both wires along the front of the floor to the board base

- **Parts:** 1 × wire label (S-069)
- **Tools:** fine marker
- **Picture:** required (from above: through the notch, along the front wall of the Pi base, through the next notch, along the front of the board base) — `img/A-5.8.png`, not rendered yet
- **Way round:** Low in each side wall between two bases is a notch, a little behind the front wall. In the bases the wires lie against the front wall, in front of everything that stands there. The label reads `W01 24V`; make it as in step 0.8 and put it round both wires near their free ends.
- **Do:** From the lift tower base, lead both wires through the two notches and along the front walls, into the board base.
- **Check:** Both free ends come up in the board base and reach the board's left end. No wire crosses the middle of a base, where the cables of the cart will run.
- **If not:** If they are too short, look for a loop beside the fuse holder and pull it straight.

### Step 5.9 · Plug the adapter into the jack

- **Parts:** 1 × 24 V adapter (S-018), 1 × mains cord (S-032)
- **Tools:** none
- **Picture:** required (the two free ends taped apart on the board base's front wall) — `img/A-5.9.png`, not rendered yet
- **Way round:** First tape the red and the black wire to the board base's front wall, 50 mm apart, the bare ends in the air and away from the two W15 wires that hang there. Put the plug into the jack, and the mains cord into the wall last.
- **Warning:** The bare ends are live after this step. 24 V is too low to give you a shock, but if the ends touch each other they spark and can blow the fuse. Keep them off the board.
- **Do:** With the two free ends taped well apart, plug the adapter into the jack and into the wall.
- **Check:** The light on the adapter is on and stays on.
- **If not:** If it is off or blinks, pull the mains cord out at once. The two wires touch somewhere: look at the jack's terminals first.

### Step 5.10 · Measure 24 V with plus on the red wire

- **Parts:** none
- **Tools:** multimeter
- **Picture:** required (red tip on the red wire, black tip on the black wire) — `img/A-5.10.png`, not rendered yet
- **Way round:** Meter on DC volts, on a range above 24. The black lead goes in the socket marked COM.
- **Do:** At the free ends, touch the meter's red tip to the red wire and its black tip to the black wire.
- **Check:** It reads between 23 and 25, **with no minus sign** `[derived from verified: 24 V ± 3 %, centre of the plug positive, https://www.farnell.com/datasheets/3764106.pdf, 2026-12-24]`.
- **If not:** **With a minus sign,** the wires are swapped at the jack: pull the mains cord out, swap them in the two terminals and measure again. If it reads 0, pull the cord out and check the fuse and the lever connector as in steps 5.4 and 5.5.

### Step 5.11 · Unplug the adapter

- **Parts:** none
- **Tools:** multimeter
- **Picture:** none needed
- **Warning:** Do not go on with the adapter plugged in. Take it off the table: it stays out until step 8.7.
- **Do:** Pull the mains cord out of the wall, and the plug out of the jack.
- **Check:** The meter on the two free ends reads 0.
- **If not:** If it still shows some volts, look whether the plug is really out.

### Step 5.12 · Screw both wires into the board's power terminal

- **Parts:** none
- **Tools:** small flat screwdriver, multimeter
- **Picture:** required (the board's left end from above: red at the rear screw, black at the front one; the socket `X-STOP` on the front edge) — `img/A-5.12.png`, not rendered yet
- **Way round:** The terminal is at the board's left end, and the wires go in from the left. The board prints only `POWER` beside it, with no + and no −: **the rear screw is plus, the front one, nearest the board's corner, is minus** `[verified: the maker's pin drawing and top printing, https://github.com/bigtreetech/BIGTREETECH-SKR-mini-E3 at d7fd822, 2026-12-24]`. Prove it first. The adapter is unplugged and the socket `X-STOP` empty: with the meter on its beep setting, hold one tip on the left contact in `X-STOP`. The front screw beeps, the rear one does not.
- **Warning:** Swapped wires can destroy the board as soon as it gets power. If the meter says anything else, do not connect the wires.
- **Do:** In the terminal `POWER`, screw down the red wire at the rear screw and the black wire at the front screw.
- **Check:** Say it aloud: red at the rear, black at the front. Neither wire comes out when you pull, and no strand stands out.
- **If not:** If the meter's pattern was wrong, look whether its tip was in `X-STOP` and on the left contact. A short chirp does not count. If it stays wrong, your board is not the one this guide is written for: leave both wires out and stop here.

**Chapter check.** The adapter lies unplugged, away from the machine. Its next use is step 8.7. Follow the red wire with a finger: jack's +, fuse,
lever connector, both notches, the board's rear screw. Follow the black one: jack's −, both notches, the board's front screw.

## 6. Lever joins: the short leads at the board and the Pi
<!-- source: ADR-0019 decisions 2, 3 and 5 (its table of joins); ICD-02 sections 2, 3, 7 and 8 (W07 to W15, W21 to W23; "Plus and minus at the board"); findings T-0243, T-0378, T-0400, T-0416, T-0591; cad/parts/bin_shell.py XHOME, WIRE_NOTCH, LEVER_RACKS -->

Parts for this chapter: 6 two-pin leads, 1 five-pin lead, 6 jumper wires, 22 lever connectors, wire labels, polyimide tape,
10 cable ties, 1 cover magnet for a check, and the three pairs of 600 mm from chapter 0. Tools: scissors, steel ruler, wire stripper, multimeter, fine marker.

**The adapter stays unplugged through this whole chapter.**

No wire of a part goes into the board itself. Each socket takes a short bought lead with the right plug on it, and a lever
connector joins that lead to the part's wire. Here you make the board's and the Pi's ends ready, and join three kinds of wire: the home
switch's and the cover sensors' `W15`, both already in the bases, and the lower halves of the trays' wires, the three pairs of 600 mm from chapter 0. Do it now: once the
bins stand on the bases, your hand does not get in.

| Label | Socket | Lead | Other side of the join | Lever connectors | Joined |
| --- | --- | --- | --- | --- | --- |
| `W07 FAN0` | FAN0 | two-pin | the valve, red and black 18 AWG | 2 | with the valve |
| `W08 FAN1` | FAN1 | two-pin | the lights' regulator, red and black 18 AWG | 2 | with the regulator |
| `W10 XSTOP` | X-STOP | two-pin | the home switch | 2 | step 6.11 |
| `W11 YSTOP` | Y-STOP | two-pin | the reach's home switch | 2 | step 17.6 |
| `W12 ZSTOP` | Z-STOP | two-pin | the lift's home switch | 2 | step 17.6 |
| `W13 PROBE-CUP` | Z-probe, wires 1 and 2 | five-pin | the pick head's switch | 2 | step 17.6 |
| `W14 PROBE-END` | Z-probe, wires 3 and 5 | the same | the wall-end switch | 2 | step 17.6 |
| `W15 TH0-COVER` | TH0 | two-pin | the cover sensors | 2 | step 6.11 |
| `W21 TRAY-A` | Pi, pins 11 and 9 | 2 jumpers | the feed tray's lower half | 2 | step 6.11 |
| `W22 TRAY-B` | Pi, pins 13 and 20 | 2 jumpers | the retrieved tray's lower half | 2 | step 6.11 |
| `W23 TRAY-C` | Pi, pins 15 and 25 | 2 jumpers | the reject tray's lower half | 2 | step 6.11 |

With the one of step 5.4 that makes 23 connectors for two wires, and six more join the trays' halves in chapter 23: 29 in all
`[derived: ICD-02 section 8, "Lever connectors"]`. Two others, for three wires (S-060), join the regulator to the two light strips (`W09`), in step 20.6. Where a wire comes from a switch, either wire goes on
either side: a switch has no plus and minus.

**A lever connector sits only where its wires are held on both sides and do not bend.** None goes into a cable chain.

> OPEN: the valve, the pump and the regulator are in place since chapter 4, but `W06` to `W08` are not joined yet. `W06`, the pump: the plug at the end of its wires and their length, and so what is cut off before they go into the board's terminal `E0`; the pump has five wires, `Vm` goes to plus and `GND` to minus, **never the other way round**, and what its `PWM` wire is joined to. `W07`, the valve: the same, and whether it has a plus. `W08`, the regulator: nothing is missing but its steps; the wire you mark + in step 6.8 goes to its plus, and it is lifted out of its stops for its wires → B-002 step 1 (`W06`, `W07`), T-0414 (the steps)

The pairs `W11` to `W14` reach the board through the cable chain of the cart. They are joined in chapter 17.

> OPEN: the bases have six cells for lever connectors, and 23 to 33 are used there. The rest lie loose, tied on both sides; where each one lies is not decided → `cad` (proposed in finding T-0243). Two of the three cells in the Pi base are for `W09`, in step 20.7: leave them free. A connector stands on end in its cell, wires up

### Step 6.1 · Cut one plug off each of six jumper wires

- **Parts:** 6 × jumper wire (S-065)
- **Tools:** scissors
- **Picture:** none needed
- **Do:** On six jumper wires, cut one of the two plugs off, close to the plug.
- **Check:** Each wire has a plug with a socket at one end and a cut end at the other.
- **If not:** If you cut both plugs off, take another one: the pack has twenty.

### Step 6.2 · Strip the thin wires and fold them: the leads in half, the jumpers in three

- **Parts:** 6 × two-pin lead (S-055)
- **Tools:** wire stripper, steel ruler
- **Picture:** required (two ends side by side: a lead's, 22 mm bare, folded once, in half; a jumper's, 33 mm bare, folded twice, in three; both 11 mm long) — `img/A-6.2.png`, not rendered yet
- **Way round:** Eighteen ends of two kinds: twelve on the two-pin leads, two each, and six on the jumper wires, one each. Both wires are thinner than a lever connector is made for, so they go in folded. The jumper wire is the thinner of the two: it goes in threefold, a lead's wire double `[derived: threefold 0.27 mm², double 0.26 mm²; the connector takes 0.2 mm² and more, ADR-0019 decision 3]`.
- **Do:** Strip and fold every end: on the leads 22 mm bare, folded once, in half; on the jumpers 33 mm bare, folded twice, in three.
- **Check:** Every folded end is 11 mm long and squeezed flat, with no loose strands. The leads' twelve ends are double, the jumpers' six threefold.
- **If not:** If an end breaks at a fold, cut it off and strip it again. If a jumper's end is only double, unfold it: with less than 33 mm bare, strip the rest and fold it in three.

### Step 6.3 · Plug the six two-pin leads into the board

- **Parts:** none
- **Tools:** none
- **Picture:** required (the six sockets on the board, by the name printed beside each; `FAN1` in the row behind) — `img/A-6.3.png`, not rendered yet
- **Way round:** The leads are all alike. Five sockets are in the row along the board's front edge: `FAN0`, `X-STOP`, `Y-STOP`, `Z-STOP` and `TH0`. The sixth, `FAN1`, stands behind `FAN0`. Each plug goes in one way only. Lay the free ends over the base's front wall, so that no bare ends touch.
- **Do:** On the control board, push one two-pin plug into each of the sockets `FAN0`, `FAN1`, `X-STOP`, `Y-STOP`, `Z-STOP` and `TH0`.
- **Check:** Read the name beside each plug aloud. The two-pin sockets `FAN2`, `PS-ON` and `THB` are empty.
- **If not:** If a plug does not fit its socket, stop there: `OPEN`: the board's plug family is taken as the usual one and has not been seen → `elec` (B-002 stage 1 looks at it)

### Step 6.4 · Plug the five-pin lead into the Z-probe socket

- **Parts:** 1 × five-pin lead (S-063)
- **Tools:** wire stripper
- **Picture:** required (where the socket is on the board, which way the plug goes in) — `img/A-6.4.png`, not rendered yet
- **Way round:** First make sure that all five free ends are bare for 11 mm. The plug goes in one way only.
- **Do:** On the control board, push the five-pin plug into the socket named `Z-PROBE` until it sits.
- **Check:** All five wires stand side by side, and the plug does not rock.
- **If not:** If it does not go in, turn it round. Do not force it.

### Step 6.5 · Find the first of the five wires with the meter

- **Parts:** none
- **Tools:** multimeter
- **Picture:** required (one tip on the screw of the black 24 V wire, the other going along the five wire ends) — `img/A-6.5.png`, not rendered yet
- **Way round:** Adapter unplugged. Meter on its beep setting. Hold one tip on the screw of the black 24 V wire, the front one of the terminal `POWER`. A short chirp does not count. Two of the five wires are joined to that screw inside the board.
- **Warning:** One of the five carries 5 V later. If you count from the wrong side, a switch shorts it. Do not guess from the colours.
- **Do:** With the other tip, touch the five bare ends one after the other, and mark the outer wire that stays silent as 1.
- **Check:** Counted from that wire, the second and the fifth beep, and the first, third and fourth are silent `[verified: https://tickets.th3dstudio.com/help-guides/article/skr-e3-mini-v3-0v3-0-1-pinout, 2026-12-06, order "PC14, GND, PA1, PWR (5V+), GND"]`.
- **If not:** With any other pattern, stop: pull the plug out and look whether it is in the socket `Z-PROBE`. Do not join these wires until the pattern is right.

### Step 6.6 · Tape off the fourth wire

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** required (the fourth wire cut short, taped and folded back along the lead) — `img/A-6.6.png`, not rendered yet
- **Way round:** The fourth from the wire you marked 1. It carries 5 V and is not used. Cut its bare end off first.
- **Do:** Wrap the end of the fourth wire in three turns of tape and tape it back along the lead.
- **Check:** No metal shows at its end. Four wires are left: 1, 2, 3 and 5.
- **If not:** If you are not sure which one you taped, do step 6.5 again: the taped wire is one of the three silent ones and not an outer one.

### Step 6.7 · Press a lever connector onto each of the 22 wire ends

- **Parts:** 22 × lever connector for two wires (S-058)
- **Tools:** none
- **Picture:** none needed
- **Way round:** The eighteen folded ends of step 6.2, and the wires 1, 2, 3 and 5 of the five-pin lead, which are thick enough unfolded. Each wire gets a connector of its own, in one of its two holes. The other hole stays open.
- **Do:** Push each end into a lever connector until it stops, and press that lever down.
- **Check:** Through the clear case the bare wire reaches the end of the hole. A firm pull does not bring it out.
- **If not:** If a folded end comes out, look whether it is folded as step 6.2 says and 11 mm long, squeeze it flat and push it in again. For the other four, look at the bare length against the gauge on the connector's side.

### Step 6.8 · Stick a label on every lead, and a + on two wires

- **Parts:** wire labels (S-069)
- **Tools:** fine marker
- **Picture:** required (the sockets `FAN0` and `FAN1` from above: the printed + at the left of each, and the label + on the wire at that side) — `img/A-6.8.png`, not rendered yet
- **Way round:** Make the labels as in step 0.8, the ones with + too. The text is the first column of the table above; the lead's socket says which. On the five-pin lead, one label round the wires 1 and 2 (`W13`) and one round 3 and 5 (`W14`). Two jumper wires make one pair. At `FAN0` and `FAN1` the board prints a + at the left of the name and a − at the right: the wire on the side of the + is plus. Go by the print, not by the wires' colours.
- **Warning:** Look at the + and − of that socket's own name. Between `FAN2` and `FAN0` the marks of both stand side by side. `FAN0` and `FAN1` carry 24 V later, so no switch may ever be joined to them.
- **Do:** Wrap each pair's label round its two wires, and a label with + round the plus wire at `FAN0` and at `FAN1`.
- **Check:** Eleven pair labels: W07, W08, W10 to W15 and W21 to W23. Two wires carry a +, each at the left contact of its socket.
- **If not:** If you marked the wrong wire, take the label off and put it on the other one now: later nothing shows the mistake.

### Step 6.9 · Press the six jumpers onto the Pi's pins

- **Parts:** none
- **Tools:** none
- **Picture:** required (the Pi's double row of pins from above, counted from the left: which pins the three pairs take) — `img/A-6.9.png`, not rendered yet
- **Way round:** Count from the left end, as in step 4.11. `W21`: front row, 5th and 6th. `W22`: front row, 7th, and back row, 10th. `W23`: front row, 8th and 13th. Within a pair, either wire takes either pin.
- **Warning:** The 9th pin of the front row carries 3.3 V, and so does the 1st. A tray's wire on one of them can short the Pi's supply.
- **Do:** Onto the Pi's pins, push the sockets of the three pairs `W21`, `W22` and `W23`.
- **Check:** Front row: the pins 1, 2, 3, 5, 6, 7, 8 and 13 are taken, and 4 and 9 are empty. Back row: only the 7th and the 10th are taken `[derived: ICD-02 section 8, W20 to W23]`.
- **If not:** Pull the socket off by its plastic, not by its wire, and count again from the left end.

### Step 6.10 · Lay the home switch's and the trays' wires along the floor

- **Parts:** polyimide tape (S-085)
- **Tools:** wire stripper, scissors
- **Picture:** required (from above: `W10` out of the groove at the lift tower base's front wall, through both notches beside the 24 V wires, up at the board; the three tray pairs from the Pi through the left notch and over the lift tower base's front wall) — `img/A-6.10.png`, not rendered yet
- **Way round:** The pair `W10` leaves the groove in the lift tower base's floor at the front wall and goes the same way as the 24 V wires. The three pairs of 600 mm start at the jumpers' connectors in the Pi base. Hang their far ends out over the lift tower base's front wall, close to the Pi base, and tape them to its outside until step 18.8. Strip 11 mm at every free end.
- **Do:** Through the notches, lead `W10` to the board, and the pairs `W21` to `W23` from the Pi into the lift tower base.
- **Check:** All four pairs lie on the floor beside the 24 V wires. The ends of `W10` reach the lead `W10 XSTOP`. Three tray pairs hang outside the lift tower base, and none can fall back into it.
- **If not:** If `W10` is short, look for a loop in the lift tower base. The groove itself holds the wires side by side, not twisted.

### Step 6.11 · Join the home switch, the cover sensors and the trays' wires to their leads

- **Parts:** 1 × cover magnet for the check (S-041)
- **Tools:** wire stripper, steel ruler, multimeter
- **Picture:** required (the board base's front from above: W15 left and W15 right along the foot of the front wall, their connectors at the lead `W15 TH0-COVER`) — `img/A-6.11.png`, not rendered yet
- **Way round:** Label to label: `W10`, `W15`, `W21`, `W22` and `W23`. Within a pair, either wire goes into either connector. `W15` is the two wires W15 left and W15 right: peel them off the front wall, strip 33 mm of each and fold the bare part twice, in three, to 11 mm. This wire is as thin as the jumper wires, so it goes in threefold, as theirs did in step 6.2 `[derived: 7 strands of 0.127 mm, threefold 0.27 mm²; the connector takes 0.2 mm² and more, ADR-0019 decision 3]`.
- **Do:** Into the two open holes at each of the five leads, push the two ends of its pair and press the levers down.
- **Check:** `W10`, adapter unplugged: lift the lead's plug out of its socket. Across its two contacts the meter beeps, and stops while you press the switch. Push the plug back in. `W15`: lift its plug out in the same way and lay the magnet on the lift tower's sensor as in chapter 1. One contact of the lead's plug beeps with one pin of the plug behind the Pi base. With the magnet on the end cap's sensor, the other contact beeps with one pin of the plug behind the last base. Push the plug back in. The trays: of the six ends outside the lift tower base, one wire of each pair beeps with one of each other pair; those three are ground `[derived: ICD-02 section 8, pins 9, 20 and 25]`. The two wires of one pair do not beep together.
- **If not:** If `W10` never beeps, look at both lever connectors. If it does not stop, its wires are on the wrong lugs: do the check of step 0.5 again. If an end of `W15` slips out of its connector, look whether it is folded in three and 11 mm long, squeeze it flat and push it in again until it stops. If it breaks at a fold, cut it off and strip it again. If a tray pair has no ground wire, look at its connectors and count its pins again as in step 6.9.

### Step 6.12 · Tie the wires on both sides of the ten connectors

- **Parts:** 10 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** required (two connectors side by side, a tie round the wires within 30 mm on each side) — `img/A-6.12.png`, not rendered yet
- **Way round:** Two connectors and two ties for each of the five pairs. Snug, not tight: the wire must not be pinched. Cut the ties' tails off. What is over of `W15` lies along the foot of the front wall.
- **Do:** On each side of each pair's two connectors, tie the two wires together within 30 mm of the levers.
- **Check:** Pull at the switch's, the sensors' or the trays' wires: the tie moves, and the wires in the connectors do not.
- **If not:** If a wire slides through its tie, pull the tie one notch tighter.

**Chapter check.** At the board, six two-pin plugs and one five-pin plug sit in their sockets, and each label matches the name
beside its socket. Every lever is down but those of the open holes. No bare metal shows anywhere, and the fourth wire
of the five is taped. At `FAN0` and `FAN1` the wire at the printed + is labelled +. Three tray pairs hang outside the lift tower base's
front wall. The adapter is still unplugged.

## 7. Cart: mast, lift motor and the holders of the cable chains
<!-- source: ADR-0016 Amendment 3 C7 items 3, 5 and 7 (the cart on the bench), C8 "The coupler, the shaft and the lift screw's end"; findings T-0286, T-0319, T-0374, T-0406, T-0422; ICD-02 section 4; pieces cart_bridge, track_motor_mount, loop_arm, mast_loop_foot -->

Parts for this chapter: the cart and the track motor on its mount from chapter 3, 1 mast (236 mm of S-023), 2 tee nuts M5,
2 screws M5 × 20, 2 washers M5, 1 lift motor, 1 coupler, 3 screws M3 × 10, 3 washers M3, 4 screws M3 × 16, 4 nuts M3,
1 loop arm, 1 mast loop foot, 2 screws M2 × 10, 2 nuts M2, 2 motor cables, 2 cable ties, wire labels, polyimide tape.
Tools: hex keys 1.5, 2, 2.5 and 4 mm, scissors, vice, hacksaw, flat file, calipers, steel ruler, fine marker, tape, one Magic card.

The mast and both motors go onto the cart on the bench. In the wall, the toothed strip in the bases covers the lower of
the mast's two screws. The lift motor's shaft is too long for this machine: the lift screw stands on its end, inside the
coupler. So you cut it, in steps 7.4 and 7.5.

The figures of steps 7.4 to 7.6 are design values that nobody has tried yet
`[derived from assumed: ADR-0016 Amendment 3 C8, "The coupler, the shaft and the lift screw's end"]`.

### Step 7.1 · Slide two tee nuts into the mast's front slot

- **Parts:** 1 × mast (236 mm of S-023), 2 × tee nut M5 (F-001)
- **Tools:** steel ruler
- **Picture:** required (two nuts in one slot near the mast's lower end) — `img/A-7.1.png`, not rendered yet
- **Way round:** The slot you choose is now the mast's front, and this end its lower end.
- **Do:** At the mast's lower end, slide both nuts into one slot, to 7 mm and 22 mm from that end.
- **Check:** The distances are to the middle of each nut's thread `[derived from CAD: M5_Z in cad/parts/cart_bridge.py]`. Both threads face out of the slot.
- **If not:** A nut that falls through is the wrong way round, its thread side inward.

### Step 7.2 · Stand the mast in the bridge's foot

- **Parts:** none
- **Tools:** none
- **Picture:** required (mast in the socket at the back of the foot, nuts toward the two holes in front) — `img/A-7.2.png`, not rendered yet
- **Way round:** Cart standing on the bridge's foot on the table. Nuts to the front, toward the two sunk holes in the bridge's front.
- **Do:** Behind the bridge, lower the mast into the foot's socket until it stands on the table.
- **Check:** Through each of the two holes in front you see the thread of a tee nut.
- **If not:** If a nut is out of line, move it in its slot with a hex key through the hole.

### Step 7.3 · Screw the mast tight in the foot

- **Parts:** 2 × socket head screw M5 × 20 (F-020), 2 × washer M5 (F-023)
- **Tools:** 4 mm hex key
- **Picture:** none needed
- **Way round:** A washer under each head. Without it the head sinks into the plastic.
- **Do:** From the front, drive one screw with its washer through each hole into its tee nut, and tighten both.
- **Check:** The mast stands upright and does not move in the foot when you push its top. Its lower end is level with the foot's underside.
- **If not:** If a screw turns without getting tight, its tee nut lies along the slot. Loosen the screw, turn the nut across the slot and tighten it again.

### Step 7.4 · File the flat on the lift motor's shaft further down

- **Parts:** 1 × lift motor (S-026, the longer of the two large motors)
- **Tools:** vice, flat file, calipers, tape
- **Picture:** required (the end of the shaft in the vice, the flat, the tape over the ring) — `img/A-7.4.png`, not rendered yet
- **Way round:** Tape over the raised ring round the shaft, so that no chip gets into the bearing. Grip the last 7 mm of the shaft in the vice, the end that step 7.5 cuts off. Never clamp the motor by its body. Hold the motor's weight with one hand.
- **Warning:** After this step the motor cannot be returned. Turn its shaft by hand first: it should turn in small even steps, with no scraping.
- **Do:** On the shaft, file the flat on toward the motor until it ends 1 mm short of the raised ring.
- **Check:** The new part is level with the old one. The flat ends about 3 mm from the motor's face.
- **If not:** If the new part stands higher, file on: the coupler's lower screws must press on the flat, not on the round.

### Step 7.5 · Cut the lift motor's shaft to 15.5 mm

- **Parts:** none
- **Tools:** vice, hacksaw, flat file, calipers, fine marker
- **Picture:** required (the mark 15.5 mm from the motor's face, the vice on the far side of it) — `img/A-7.5.png`, not rendered yet
- **Way round:** Measure from the motor's face, not from the ring. The vice still holds the end that comes off. Saw by hand: a power tool heats the motor.
- **Do:** At 15.5 mm from the motor's face, saw the shaft through and file its end square.
- **Check:** The shaft stands 15 to 16 mm out of the face, and the coupler's small end slides on without force. Take the tape off and wipe the ring clean.
- **If not:** If the coupler will not go on, file the burr off the cut. If the shaft is shorter than 15 mm, the coupler holds too little of it: use another motor.

### Step 7.6 · Clamp the coupler onto the lift motor's shaft

- **Parts:** 1 × coupler (S-025)
- **Tools:** 2 mm hex key, calipers, one Magic card
- **Picture:** required (5 mm end down, the card between coupler and ring, a lower screw on the flat) — `img/A-7.6.png`, not rendered yet
- **Way round:** The end with the smaller hole, 5 mm, goes down on the motor. Push the card's edge in between coupler and ring, up to the shaft. Turn one of the two lower screws to face the flat. Do it now: once the motor is under the bridge's shelf, no key reaches these screws.
- **Do:** On the lift motor's shaft, press the coupler down onto the card and tighten its two lower screws.
- **Check:** Pull the card out. The coupler's top is 27.3 mm above the motor's face, 27.5 at most, and it turns without touching the ring.
- **If not:** If it stands higher than 27.5 mm, the lift can strike it: loosen both screws and set it again, with one card only.

### Step 7.7 · Screw the lift motor under the bridge's shelf

- **Parts:** 3 × socket head screw M3 × 10 (F-003), 3 × washer M3 (F-022)
- **Tools:** 2.5 mm hex key
- **Picture:** required (three screws and the covered fourth hole; the notch in the rib) — `img/A-7.7.png`, not rendered yet
- **Way round:** Motor upright on the table, coupler up, its socket to the front; the bridge's shelf comes down over it. A washer goes under each head. Only three of the motor's four holes are used: the rib covers the front one beside the mast.
- **Do:** From above, drive the three screws with their washers through the shelf into the motor.
- **Check:** The motor's face lies flat against the shelf's underside. The coupler stands in the middle of the shelf's hole and turns without touching.
- **If not:** For the front screw, reach down through the notch in the rib with the key's long arm. If the coupler touches the hole, loosen the three screws and move the motor.

### Step 7.8 · Slide two nuts into the lug on the bridge's right side

- **Parts:** 2 × thin nut M3 (F-005)
- **Tools:** none
- **Picture:** required (the two slots in the lug's right face) — `img/A-7.8.png`, not rendered yet
- **Way round:** The lug is the low block on the right of the foot. Its two slots open to the right.
- **Do:** From the right, slide one nut into each slot of the lug until it stops.
- **Check:** Look down the lug's two holes: a nut's thread shows in each.
- **If not:** If a nut stops early, push it in with a hex key, or clean plastic out of its slot.

### Step 7.9 · Screw the track motor's mount onto the lug

- **Parts:** 2 × socket head screw M3 × 16 (F-004)
- **Tools:** 2.5 mm hex key
- **Picture:** required (arm on the lug, motor at the right, web and switch at the back) — `img/A-7.9.png`, not rendered yet
- **Way round:** Cart at the table's right edge, so that the pinion hangs free beside the table. The mount's arm lies on the lug, its end against the bridge, the switch at the back.
- **Do:** From above, drive the two screws through the arm into the nuts in the lug.
- **Check:** The arm lies flat on the lug and its end touches the bridge. The motor does not move when you lift its far side.
- **If not:** If a screw finds no thread, its nut is not fully in: push it further, as in step 7.8.

### Step 7.10 · Screw the loop arm onto the track motor's mount

- **Parts:** 1 × loop arm (`loop_arm`, P-034), 2 × socket head screw M3 × 16 (F-004), 2 × thin nut M3 (F-005), 2 × cable tie (S-076)
- **Tools:** 2.5 mm hex key
- **Picture:** required (the arm's foot between the bridge and the track motor, its hook reaching to the front; the two six-sided pockets under the mount; the two open ties in the foot) — `img/A-7.10.png`, not rendered yet
- **Way round:** The arm stands between the bridge and the track motor. Its long foot lies flat on the mount, its hook reaches forward and down. First hang one open tie in each of the two narrow slots of the foot: its end goes down through the slot and out under the foot's right edge, in the groove there, and its head stays on top. Both ends stand up until step 16.11. Next push one nut up into each of the two six-sided pockets in the mount's underside, and hold them there with a fingertip.
- **Do:** From above, drive the two screws through the arm's foot and the mount into the nuts.
- **Check:** The foot lies flat. The arm stands upright, and a slot about 8 mm wide stays free between it and the track motor. Nothing moves when you push the hook left and right. Both ties still slide under the foot.
- **If not:** If a nut turns with its screw, push it deeper into its pocket. If the arm leans, or a tie does not slide, look under its foot: a tie must lie in its groove.

### Step 7.11 · Screw the mast loop's foot in front of the switch's web

- **Parts:** 1 × mast loop foot (`mast_loop_foot`, P-035), 2 × socket head screw M2 × 10 (F-008), 2 × nut M2 (F-009)
- **Tools:** 1.5 mm hex key
- **Picture:** required (the flange flat on the web's front above the motor, the plate pointing forward over the motor, its notches to the front) — `img/A-7.11.png`, not rendered yet
- **Way round:** The web behind the track motor stands higher than the motor and has two small holes there. The foot's low flange lies flat against the web's front, its tall plate points forward over the motor, at the right. Hold each nut behind the web with a fingertip.
- **Do:** From the front, drive the two screws through the flange and the web into the nuts behind.
- **Check:** The plate stands upright, and light shows between it and the top of the motor. The switch behind the web still clicks.
- **If not:** If the plate touches the motor, the flange is upside down or the motor does not lie flat on its mount.

### Step 7.12 · Plug a motor cable into the lift motor and the track motor

- **Parts:** 2 × motor cable of 2 m (S-064), wire labels (S-069), polyimide tape (S-085)
- **Tools:** scissors, fine marker
- **Picture:** required (from the front: the lift motor's cable under the stem and the rear wheels to the front of the slot beside the loop arm, the track motor's cable; the coils on the arm) — `img/A-7.12.png`, not rendered yet
- **Way round:** The six-pin end goes to the motor. Label both ends of the lift motor's cable `W04 ZAM` and of the track motor's `W03 XM`, as in step 0.8. The lift motor's cable runs to the right under the bridge's stem and behind the rear wheels' lower edges, in front of the loop arm's post, and up at the front of the slot between post and track motor. Do not lead it back through the slot. Tape it to the bridge's front at two places, so that it cannot hang forward where the rail will come.
- **Do:** Push one cable's six-pin plug into each motor's socket, and lay both cables to the loop arm.
- **Check:** Both plugs hold when you pull lightly. All wheels spin without touching a cable. Coil both cables and the pair `W14`, and tape the coils on top of the loop arm: they wait there until chapter 16.
- **If not:** If a plug does not fit, turn it over. If it fits neither way, stop there: `OPEN`: the maker does not name the motors' socket → `elec` (ADR-0019 decision 3)

**Chapter check.** Hold the cart by the bridge and turn the coupler by hand: it turns without touching anything. Nothing on
the cart moves when you shake it lightly, and no cable hangs below the cart plate in front of the bridge.

## 8. Cart: onto its rail and into the bases; first power; the Pi's cord
<!-- source: ADR-0016 Amendment 2 B3 steps 1 and 2 (rail and cart lowered together), ADR-0027 section 2 (the rail in pieces); findings T-0286, T-0187; the first power: ICD-02 sections 1 and 8 (W01, W07, W08, W16), ADR-0019 decision 8, finding T-0301; the Pi's cord: ICD-02 section 7 ("Pi's USB-C cord", wire notches), findings T-0412, T-0427, cad/parts/bin_shell.py GROMMET, PLUG_NOTCH, build_cord_bung -->

Parts for this chapter: the cart from chapter 7, 2 track rail pieces (543 and 216 mm of S-023), the 24 V adapter with
its mains cord from chapter 5, 1 USB-C power supply for the Pi, 1 cord bung. Tools: hex key 3 mm, spanners 8 and 10 mm, multimeter.

### Step 8.1 · Slide the cart onto the long track rail piece

- **Parts:** 1 × starter piece of the track rail (543 mm of S-023)
- **Tools:** none
- **Picture:** required (two wheels in the rail's front slot, two in its back slot) — `img/A-8.1.png`, not rendered yet
- **Way round:** Rail under the cart plate, running left to right, two wheels in front of it and two behind it. The loop arm's hook goes over the rail and down in front of it.
- **Do:** From the rail's end, slide the cart on so the wheels' edges run in the slots in the rail's front and back.
- **Check:** All four wheels are in a slot, and the cart rolls to the middle of the rail.
- **If not:** If the cart will not go on, turn both eccentric spacers half a turn, as in step 8.2, and try again.

### Step 8.2 · Turn the two eccentric spacers until the cart has no play

- **Parts:** none
- **Tools:** 3 mm hex key, 8 mm spanner, 10 mm spanner
- **Picture:** required (the spanner on a front spacer, the key in the screw above it) — `img/A-8.2.png`, not rendered yet
- **Way round:** The eccentric spacers are at the front. Loosen a front axle screw a quarter turn, turn its spacer with a spanner, and hold the spacer still while you tighten the screw again.
- **Do:** Under the plate's front, turn each eccentric spacer until its wheel presses lightly on the rail.
- **Check:** The cart does not rock when you tip it by the mast. It rolls freely, and all four wheels turn as it rolls `[derived from verified: https://learn.ooznest.co.uk/Guide/2.+Y-Plate+Assembly/80, 2026-12-23]`.
- **If not:** If the cart rocks, turn a spacer a little further. If it is hard to push, turn both back a little.

### Step 8.3 · Lower the rail and the cart into the bases

- **Parts:** none
- **Tools:** none
- **Picture:** required (rail over the saddles, its left end at the stop in the lift tower base, the pinion over the toothed strip) — `img/A-8.3.png`, not rendered yet
- **Way round:** Mast at the back, lift motor to the left. The rail's left end goes in the lift tower base, its right end at the joint between the second and third bin bases.
- **Warning:** The cart is top-heavy and tips backward. Keep one hand on the mast until step 8.4 is done.
- **Do:** Above the open channel at the back, lower rail and cart straight down until the rail snaps onto its saddles.
- **Check:** The rail lies on every saddle and does not lift. The pinion's teeth stand in the toothed strip.
- **If not:** If the cart stands high, the pinion sits tooth on tooth: roll it a few millimetres. If a snap will not go in, lift the rail out and clear the plastic strings from the pocket round its two legs. If a leg breaks off, take the piece out and go on: the long rail lies on eight saddles, and the other snaps hold it `[derived from CAD: bin_shell.py, saddle_snap()]`

### Step 8.4 · Push the rail toward the lift tower until it stops

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** At the rail's right end, push it along its length to the left until it stops.
- **Check:** In the lift tower base the rail's end touches the stop. Its right end is level with the joint between the second and third bin bases.
- **If not:** If the right end stands past the joint, look for plastic on the stop, and measure the rail: it should be 543 mm.

### Step 8.5 · Press the short track rail piece in beside the long one

- **Parts:** 1 × add-on piece of the track rail (216 mm of S-023)
- **Tools:** none
- **Picture:** required (the springy tongue under the short piece's left end, and the one standing at its right end) — `img/A-8.5.png`, not rendered yet
- **Way round:** Left end against the long piece, right end in front of the small springy tongue that stands up at the far right.
- **Do:** In the third bin base, press the short piece straight down onto the saddles until it snaps in.
- **Check:** The two rails' ends touch. A fingernail drawn along the top, across the joint, does not catch.
- **If not:** If a gap shows, push the short piece left. If your nail catches, look for a burr on either cut end and file it off.

**Now the control board gets its first power,** in steps 8.6 to 8.9, before anything stands over the bases and before the pump, the
valve or a motor is connected. Later a bin stands over the board and the meter does not reach it. If something is wrong, only the board, the
fuse and two wires can be the cause. The Pi stays without its own supply.

### Step 8.6 · Measure that plus and minus do not touch at the board

- **Parts:** none
- **Tools:** multimeter
- **Picture:** required (the two tips on the two screws of the terminal `POWER`) — `img/A-8.6.png`, not rendered yet
- **Way round:** Meter on the setting that beeps. First look: the pump, the valve, the regulator and all three motors are not connected, and the levers of every empty hole are down.
- **Do:** With the adapter unplugged, hold the meter's two tips on the two screws of the board's terminal `POWER`.
- **Check:** The meter does not beep. One short beep that stops by itself is fine: the board fills up like a small battery.
- **If not:** If it beeps on and on, plus and minus touch: do not plug the adapter in. Take the red wire out of the terminal and measure again. If the terminal still beeps, the fault is on the board. If not, look for a strand between the wires, back to the jack.

### Step 8.7 · Plug the adapter into the jack for the board's first power

- **Parts:** none
- **Tools:** none
- **Picture:** required (the board seen from above, its red power light lit) — `img/A-8.7.png`, not rendered yet
- **Way round:** The adapter and mains cord are those of step 5.9. The plug goes into the jack first, the mains cord into the wall last, with one hand ready to pull it out.
- **Warning:** Keep metal and fingers off the board and out of the open lever connectors `W07` and `W08`: 24 V can stand on them. Never plug a motor in or out while the board has power: it can destroy the board.
- **Do:** Plug the adapter into the jack and into the wall, and watch the board.
- **Check:** A small red light on the board comes on and stays on `[verified: https://manuals.plus/grobotronics/btt-skr-mini-e3-3d-printer-controller-board-manual, 2026-12-24, "Power LED = Red. Solid on = Normal power supply"]`. A second red light may blink. Nothing moves, smells hot or gets loud. No light is on at the Pi: the USB cable carries data only `[derived: ICD-02 section 8, W16]`.
- **If not:** Smoke, a smell or heat: pull the mains cord at once, and do not plug it in again. No light: do step 8.8, which tells a missing 24 V from a dead board. If the Pi lights up, pull the cord and look for the cap on `SW_USB` (step 4.12).

### Step 8.8 · Measure 24 V at the board's power input

- **Parts:** none
- **Tools:** multimeter
- **Picture:** required (red tip on the rear screw with the red wire, black tip on the front screw with the black wire) — `img/A-8.8.png`, not rendered yet
- **Way round:** Meter on DC volts, on a range above 24. The black lead goes in the socket marked COM. The rear screw is plus and holds the red wire; the front one, nearest the board's corner, is minus and holds the black wire.
- **Warning:** Touch only the two screws. A tip that slips across both blows the fuse.
- **Do:** On the board's terminal `POWER`, touch the red tip to the rear screw and the black tip to the front screw.
- **Check:** It reads between 23 and 25, with no minus sign `[derived: ICD-02 section 1, 24 V; the adapter's ± 3 % as in step 5.10]`.
- **If not:** With a minus sign, pull the mains cord out at once and do steps 5.10 to 5.12 again. If it reads 0, pull the cord and look at the fuse: a blown one is broken inside. Find the short of step 8.6 before you put in a new one of 4 A `[derived: ICD-02 section 8, W01]`. If it reads 24 and no light is on, the board is dead: exchange it.

### Step 8.9 · Unplug the adapter again

- **Parts:** none
- **Tools:** multimeter
- **Picture:** none needed
- **Warning:** Everything that follows is built with the power off. The adapter comes back in step 9.5.
- **Do:** Pull the mains cord out of the wall, and the plug out of the jack.
- **Check:** The red light goes out, and the meter on the two screws falls to 0 within a few moments.
- **If not:** If some volts stay, the plug is still in the jack.

**Now the Pi's power cord comes in,** in steps 8.10 to 8.12: from outside through the lift tower base's outer wall, and through the
notch to the Pi. **The supply itself stays out of the wall socket** until step 10.5: the Pi has no card yet.

### Step 8.10 · Push the Pi's plug in through the lift tower base's outer wall

- **Parts:** 1 × USB-C power supply for the Pi (S-029)
- **Tools:** none
- **Picture:** required (the slot beside the jack; the cord behind the fuse holder, through the notch over the wires, into the Pi base) — `img/A-8.10.png`, not rendered yet
- **Way round:** The slot is in the outer wall, just behind the jack's round hole, wider than high. Hold the plug flat. Inside, the cord goes behind the fuse holder to the notch between the lift tower base and the Pi base. Wires lie in that notch already: press them flat on its floor, side by side, and the plug passes over them.
- **Do:** From outside, push the plug through the slot, and from inside lead it through the notch into the Pi base.
- **Check:** The plug lies in the Pi base, in front of the Pi's left end. No wire in the notch moved with it.
- **If not:** If it sticks in the notch, two wires lie across each other. If they will not lie flat, pull the three tray pairs back into the Pi base, pass the plug, and lay them again over the cord as in step 6.10. If the plug does not go into the slot, do not force it: `OPEN`: the slot is drawn for a guessed size of plug → `cad` (B-002 stage 1 is to measure plug and cord)

### Step 8.11 · Plug the cord into the Pi

- **Parts:** none
- **Tools:** none
- **Picture:** required (the Pi's front edge: the plug in the socket nearest its left end, the regulator to the right) — `img/A-8.11.png`, not rendered yet
- **Way round:** The power socket is on the Pi's front edge, the one nearest its left end. The two next to it are narrower: they are for screens. The plug fits either way up.
- **Do:** At the Pi's front edge, push the plug into the leftmost socket, with a finger behind the Pi to hold it.
- **Check:** The plug sits up to its collar and does not wobble. No light is on at the Pi. The cord lies in the front half of both bases, clear of the cart and of the channel its cable chain will run in.
- **If not:** If a light is on, the supply is in the wall socket: pull it out. If the cord is pulled tight, feed a little more in from outside.

### Step 8.12 · Press the bung into the slot round the cord

- **Parts:** 1 × cord bung (`bin_cord_bung`, P- not allocated)
- **Tools:** none
- **Picture:** required (from outside: the bung over the cord, its half-round notch down, the thin flange toward you) — `img/A-8.12.png`, not rendered yet
- **Way round:** From outside, the two sprung arms toward the wall, the half-round notch down. Lay the cord into the round dip in the slot's lower edge first; the bung's notch goes over it.
- **Do:** Over the cord, press the bung into the slot until it clicks.
- **Check:** The flange is flush with the wall, and no light comes through round the cord. The cord is not pinched, and the plug still sits in the Pi.
- **If not:** If it does not go in, the cord is not in its dip, or a string of plastic is in the slot. `OPEN`: what to do if it does not hold: nobody has printed it, and how hard it snaps is a guess → `cad` (proposed in finding T-0427)

**Chapter check.** With one hand low on the mast, roll the cart slowly from the lift tower to the last bin base and back.
It crosses both rail pieces without a bump, the pinion turns all the way, and nothing touches. Stop before the end cap.
Leave the cart in the lift tower base. Roll it in gently, and never push it hard to the
left: the home switch's thin legs stand there behind the rail, and in front of the rail the **stop post**, a thick block. The post
is there to catch the cart if the switch fails. It is not a place to push the cart against. The adapter is unplugged.
The Pi's supply lies on the table at the left of the wall, not plugged in, and nothing pulls at its cord.

## 9. Firmware: the control board's one file
<!-- source: release/firmware/README.md step 2; BIGTREETECH's wiki for the board (the update takes 10 s; the red status light blinks while it runs), read 2026-12-13; lanes/fw/findings/T-0117.md; lanes/bom/findings/T-0143.md (no second card: the board first, with the Pi's card); lanes/elec/findings/T-0300.md and ICD-02 section 7 (why here); steps moved from SETUP.md chapter 1 by T-0461; the release page: release/firmware/versions.env FIRMWARE_TAG (T-0356) -->

Parts for this chapter: 1 microSD card, the 24 V adapter with its mains cord from chapter 5. Tools: a computer with a microSD card
reader and Raspberry Pi Imager, a clock or a phone.

The control board runs the motors. It is given its **firmware**, the program it runs, once, by a file on a microSD card: the board
reads the card when it is switched on. You never build that file yourself; you copy a ready-made one.

**Do chapters 9 and 10 now, while the bases are open.** Once a bin stands over the board, its card slot and the USB cable are out of
reach, and its lights out of sight. There is one card for both: first it carries the board's file, and in chapter 10 it becomes the
Pi's own card.

### Step 9.1 · Erase the microSD card as FAT32

- **Parts:** 1 × microSD card (S-028)
- **Tools:** a computer with a microSD card reader, Raspberry Pi Imager
- **Picture:** none needed
- **Warning:** Erasing removes everything on the card.
- **Do:** In Raspberry Pi Imager, choose **Erase** as the operating system and the microSD card as the storage, and write.
- **Check:** Imager reports the write finished, and the computer shows the card as one empty drive.
- **If not:** If Imager does not list the card, take it out of the reader and put it back. `OPEN`: what to do when Imager's erase fails → `docs` (after the first build)

### Step 9.2 · Copy `firmware.bin` onto the empty card

- **Parts:** none
- **Tools:** a computer with a microSD card reader and internet
- **Picture:** none needed
- **Do:** Download `firmware.bin` from the page `https://github.com/TylerGauntlett/magic-slot/releases/tag/firmware-20261227`, where it stands under **Assets**, and copy it onto the card's top folder, keeping its name exactly `firmware.bin`.
- **Check:** The card holds one file, named `firmware.bin`, of about 47 kB (some computers say 46 KB), and nothing else `[verified: https://github.com/TylerGauntlett/magic-slot/releases/tag/firmware-20261227, 2026-12-27: 47,396 bytes]`.
- **If not:** If its size is far from that, the browser saved something else: download it again by clicking the file's name under **Assets**, not one of the two **Source code** lines. If the computer added `.txt` or another ending, or renamed it `firmware(1).bin`, rename it to `firmware.bin`: the board reads that name only.

### Step 9.3 · Eject the card from the computer

- **Parts:** none
- **Tools:** a computer with a microSD card reader
- **Picture:** none needed
- **Do:** In the computer's file browser, eject the card before pulling it out of the reader.
- **Check:** The card's drive disappears from the computer before you pull it out.
- **If not:** If the computer says the card is in use, close the window showing it and eject again.

### Step 9.4 · Insert the card into the control board's card slot

- **Parts:** none
- **Tools:** none
- **Picture:** required (where the board's card slot is, and which way up the card goes) — `img/A-9.4.png`, not rendered yet
- **Warning:** The 24 V plug must be out while the card goes in. Touch something metal that is earthed first, such as a radiator.
- **Do:** With the 24 V plug out, push the card into the control board's microSD slot, contacts first, until it stops.
- **Check:** The card sits in the slot and stays there when you let go. No plug or wire beside it has moved.
- **If not:** If it will not go in, turn it over: it fits one way only.

### Step 9.5 · Plug in the 24 V adapter to switch the board on

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Way round:** As in step 8.7: the plug into the jack first, the mains cord into the wall last.
- **Warning:** Keep metal and fingers off the board and out of the open lever connectors `W07` and `W08`: 24 V can stand on them. Leave the plug in until step 9.6 is done: the board is writing its firmware.
- **Do:** Plug the adapter into the jack and into the wall, and watch the board.
- **Check:** The board's red power light comes on and stays on, as in step 8.7. Nothing moves, and nothing smells hot.
- **If not:** Smoke, a smell or heat: pull the mains cord at once, and do not plug it in again. No light: do step 8.8.

### Step 9.6 · Wait one full minute while the board takes the firmware

- **Parts:** none
- **Tools:** a clock or a phone
- **Picture:** none needed
- **Warning:** Do not pull the plug during this minute. Cut while the board is still writing, the firmware may not take, and the whole chapter must be done again.
- **Do:** With the adapter plugged in and nothing touched, wait one full minute by the clock.
- **Check:** A full minute has passed: six times the 10 s the board's maker gives for the update `[verified: https://global.bttwiki.com/SKR%20MINI%20E3.html, 2026-12-13, "the update will complete after 10S"]`. The board's red status light, the second one, is not blinking.
- **If not:** If the status light is still blinking, wait until it stops: it blinks while the firmware is written `[verified: same page, 2026-12-13]`.

### Step 9.7 · Unplug the adapter to switch the board off

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** Pull the mains cord out of the wall, and the plug out of the jack.
- **Check:** Both red lights on the board go out within a few moments.
- **If not:** If a light stays on, the plug is still in the jack.

### Step 9.8 · Take the card out of the control board

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** Pull the microSD card straight out of the control board's slot.
- **Check:** You hold the card. The board keeps its firmware without it.
- **If not:** If the card is stuck, check that the 24 V plug is out before you pull harder.

**Chapter check.** The card is in your hand, the adapter is unplugged, and every lead still sits in its socket on the board.
Nothing shows yet that the firmware took: step 10.9 shows it.

## 10. The Pi's first start, and the USB cable
<!-- source: release/firmware/README.md step 1 (Raspberry Pi OS Lite 64-bit written with Raspberry Pi Imager; user, Wi-Fi and SSH set in Imager); https://www.raspberrypi.com/documentation/setup/ (Imager's pages in order, the card's way round, five minutes to start), read 2026-12-23; finding T-0162 (why the list's image and not a downloaded one); lanes/elec/findings/T-0300.md "Firmware on the open bases" and its table's step 2.5 row (the lights); release/firmware/install.sh step "board" (the name under /dev/serial/by-id/); steps moved from SETUP.md chapter 2 by T-0461 -->

Parts for this chapter: the microSD card from chapter 9, the 24 V adapter, the Pi's power supply (its cord is in place since chapter 8), polyimide tape.
Tools: a computer with a microSD card reader, Raspberry Pi Imager and a command window, a clock or a phone, scissors.

The Pi is the machine's computer. Its system is written onto the microSD card on your computer, together with your Wi-Fi's name and a
user name, so the Pi needs no keyboard or screen of its own. Then the Pi and the board are switched on together, once, to prove three
things at the same time: the Pi's card, the board's firmware and the USB cable between them.

Your computer must be on the same home network as the Pi. Its **command window** is called Terminal on a Mac or Linux, and PowerShell on
Windows. Type or copy each command exactly, and press Enter.

### What to enter in Raspberry Pi Imager
<!-- source: https://www.raspberrypi.com/documentation/setup/ and https://www.raspberrypi.com/documentation/computers/imager.html (the Customisation pages; the user name's letters; <hostname>.local), read 2026-12-23 -->

| Page | Enter |
| --- | --- |
| Hostname | `card-catalog` |
| Localisation | Your country's capital, time zone and keyboard |
| User | A user name in small letters, for example `cards`, and a password you choose. Write both down: step 10.7 needs them, and so does the setup guide |
| Wi-Fi | Your home Wi-Fi's name and password |
| Remote access | **Enable SSH** switched on, with a password (not a key) |

If Imager offers anything else, such as Raspberry Pi Connect, leave it off: the machine does not use it.

### Step 10.1 · Choose the Pi, its system and the card in Raspberry Pi Imager

- **Parts:** none
- **Tools:** a computer with a microSD card reader, Raspberry Pi Imager
- **Picture:** none needed
- **Do:** With the card in the reader, choose **Raspberry Pi 4**, **Raspberry Pi OS Lite (64-bit)** and the card on Imager's first three pages.
- **Check:** Imager moves on to its **Customisation** page.
- **If not:** If the list shows no Lite system, look inside its other Raspberry Pi OS entry for the one with both **Lite** and **64-bit** in its name. If the customisation page is skipped, you chose a downloaded file: go back and pick the system from Imager's own list.

### Step 10.2 · Fill in Imager's customisation pages

- **Parts:** none
- **Tools:** a computer with a microSD card reader, Raspberry Pi Imager
- **Picture:** none needed
- **Warning:** A spelling mistake in the Wi-Fi's name or password shows only later, as a Pi that cannot be reached. Read both twice.
- **Do:** On Imager's customisation pages, enter the values of the table above, page by page.
- **Check:** Imager reaches its **Writing** page, and the summary there names the Pi, the Lite system and your card.
- **If not:** If a page does not let you go on, it marks the value it refuses: a user name takes small letters, digits, `_` and `-` only, and starts with a letter.

### Step 10.3 · Write the card

- **Parts:** none
- **Tools:** a computer with a microSD card reader, Raspberry Pi Imager
- **Picture:** none needed
- **Warning:** Writing removes everything on the card, `firmware.bin` too. The control board has already taken it.
- **Do:** Press **Write**, confirm that the card may be erased, and leave Imager alone until it has written and checked the card.
- **Check:** Imager shows its **Done** page with no error.
- **If not:** Write the card again from step 10.1. If it fails twice, the card or the reader is bad: try another.

### Step 10.4 · Insert the card into the Pi's card slot

- **Parts:** none
- **Tools:** none
- **Picture:** required (the slot under the Pi's left end, and which way round the card goes) — `img/A-10.4.png`, not rendered yet
- **Way round:** First roll the cart to the third bin base, with one hand low on the mast: in the lift tower base it stands in the way. The card's label faces away from the Pi, its metal contacts toward the Pi's board.
- **Warning:** The Pi's USB-C supply must be out of the wall while the card goes in. A dropped card falls to the floor of the base: pick it out before you go on.
- **Do:** At the Pi's left end, slide the card into the slot on the Pi's underside until it stops.
- **Check:** The card stops without a click and stays in when you let go.
- **If not:** If it will not go in, turn it over; do not force it.

### Step 10.5 · Plug in the Pi's USB-C supply

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** Plug the Pi's USB-C supply, whose cord leaves the base beside the 24 V jack, into the wall.
- **Check:** At the Pi's left end a red light comes on: it has power. A green one flickers: it reads its card. The control board stays dark.
- **If not:** If anything smells hot, unplug the supply at once. No red light: push the plug into the Pi again, as in step 8.11. Red but never green: the Pi does not read its card. Unplug it and do step 10.4 again; if that does not help, write the card again from step 10.1.

### Step 10.6 · Wait five minutes while the Pi starts for the first time

- **Parts:** none
- **Tools:** a clock or a phone
- **Picture:** none needed
- **Warning:** Do not unplug the Pi during this wait: it is setting up its card.
- **Do:** Leave the Pi alone for five full minutes by the clock.
- **Check:** Five minutes have passed, the longest its maker gives a Pi to start `[verified: https://www.raspberrypi.com/documentation/setup/, 2026-12-23, "If your Raspberry Pi doesn't boot within 5 minutes, check the status LED."]`.
- **If not:** There is nothing more to see yet. Step 10.7 shows whether the Pi has started.

### Step 10.7 · Open a login to the Pi from your computer

- **Parts:** none
- **Tools:** a computer with a command window, on the same home network as the Pi
- **Picture:** none needed
- **Do:** In the computer's command window, type this command, with your own user name in place of `cards`:

        ssh cards@card-catalog.local

- **Check:** After you answer `yes` to the question about connecting to a new computer, and type your password, the line ends in `cards@card-catalog:~ $`. The password does not show while you type it.
- **If not:** If it says `Permission denied`, the user name or the password is not the one you gave Imager: type the command again. If the name is not found or nothing answers, wait five more minutes and try again. If it still fails, the Wi-Fi's name or password on the card is wrong: unplug the Pi, take the card out and write it again from step 10.1. If it says the host's identification has changed, because the card was written a second time, type `ssh-keygen -R card-catalog.local` and try again.

### Step 10.8 · Plug in the 24 V adapter beside the running Pi

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Warning:** Keep metal and fingers off both boards and out of the open lever connectors `W07` and `W08`.
- **Do:** Plug the adapter into the jack and into the wall.
- **Check:** The board's red power light comes on. Nothing moves: no motor is connected yet.
- **If not:** Smoke, a smell or heat: pull the mains cord at once. No light: do step 8.8.

### Step 10.9 · Read the board's name on the Pi

- **Parts:** none
- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        ls /dev/serial/by-id/

- **Check:** It prints a name that starts with `usb-Klipper_`. The Pi reads its card, the board has taken its firmware, and the USB cable carries data. `[assumed: the name shows before the machine's own software is installed; settled by B-007, reading 1.2]`
- **If not:** If it prints `No such file or directory`, look at the board's red power light. Then pull the 24 V plug, push both USB plugs home, put the 24 V plug back, and type the command again. Try another USB socket of the Pi next. If that does not help, or if another name shows, the board has not taken its firmware. Do steps 10.10 and 10.11, and chapter 9 again. With a second microSD card for it, the Pi's card stays as it is, and you go on from step 10.5. With this one card, do chapter 10 again as well.

**First build:** this check is reading 1.2 of B-007. Write down whether the name showed.

### Step 10.10 · Switch the Pi off

- **Parts:** none
- **Tools:** the login to the Pi, a clock or a phone
- **Picture:** none needed
- **Warning:** Never pull the Pi's supply while it runs: its card can be damaged.
- **Do:** In the login to the Pi, type this command, and wait one full minute after it:

        sudo poweroff

- **Check:** The login closes by itself, and the Pi's green light no longer flickers.
- **If not:** If it asks for a password, it is the one you gave Imager.

### Step 10.11 · Unplug both supplies

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** Pull the Pi's supply and the adapter's mains cord out of the wall, and the adapter's plug out of the jack.
- **Check:** No light is on, neither at the Pi nor at the board.
- **If not:** Look for a plug still in the wall: there are two.

### Step 10.12 · Tape both USB plugs to their sockets

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** required (one strip over the big plug and the Pi's USB socket, one over the small plug and the board's) — `img/A-10.12.png`, not rendered yet
- **Way round:** Hold each plug in its socket while you tape it. The strip lies along the cable's direction, half on the plug, half on the socket's metal case, and goes round no other plug.
- **Do:** Over each end of the USB cable, press a strip of tape from the plug onto the metal case of its socket.
- **Check:** Pull gently at the cable beside each plug: neither plug moves in its socket.
- **If not:** If the tape lifts, wipe the plug and the socket's case dry and use a longer strip. A plug that works loose later can be reached only by taking bins off again.

**Chapter check.** Step 10.9 printed a name that starts with `usb-Klipper_`, and both USB plugs are taped. The Pi's card stays in the Pi.
Both supplies are out of the wall: put the adapter away, and leave the Pi's supply on the table at the left of the wall. With one hand
low on the mast, roll the cart gently back into the lift tower base. Both are plugged in again in the setup guide.

## 11. Lift carriage: root block and reach motor
<!-- source: ADR-0016 Amendment 3 C7 item 8 (the lift plate, its order), items 1, 2 and 7 (the reach motor mount), C6 item 2 (the idlers on their pins); C9 item 4 (the shim rings); findings T-0318, T-0338, T-0248, T-0365, T-0358, T-0374, T-0410; pieces beam_root, reach_motor_mount -->

Parts for this chapter: 1 beam root block, 2 pins 3 × 16, 1 gantry kit, 2 screws M3 × 16, 2 washers M3, 1 button head screw
M4 × 10, 1 nut M4 (these three screws coated with thread locker in step 2.10), 1 reach motor mount, 2 countersunk screws M2.5 × 10, 2 thin nuts M2.5, 1 reach motor, 2
socket head screws M2.5 × 6, 2 countersunk screws M2.5 × 6, 1 pulley, 2 flanged bearings, 1 shim ring, retaining compound. Tools: hex
keys 2, 2.5 and 3 mm, the key that fits the pulley's screws, small Phillips screwdriver, spanners 7 and 8 mm, hammer and
scrap wood, calipers, drill with a 2.5 mm bit, M3 tap with the tap wrench, light oil, fine marker, steel ruler, knife.

The lift carriage is the second gantry plate. It rides up and down the mast and carries the root block, which carries
everything that reaches into the pockets. Chapters 11 to 14 build it on the bench; chapter 15 puts it on the mast. In all
five *front* is still the side the trays slide out of: the plate stands upright, the root block in front of it, the wheels
behind it. On the block, the long arm with the round hole points *left*, toward the lift tower.

The figures of chapters 11 to 15 (steps 11.2 to 11.12, 12.1 to 12.10, 13.8, 14.1 to 14.11 and 15.4 to 15.9), and what is said about a
jam at the end of chapter 15, are design values that nobody has tried yet. The reach belt's are among them: its length, the
3 kg its clamp must hold, its note and the 2.5 kg pull
`[derived from assumed: ADR-0016 Amendment 3 C1 to C9; the parts' drawings]`.

Two bottles, and each has its own rule. **Thread locker** (S-088) goes on screws and must be **dry** before the screw goes in: you
put it on in step 2.10, and its tube stays closed in this chapter. **Retaining compound** (S-074) goes between a steel pin and a
bearing and goes on **wet**, one small drop, in the step itself. Keep it off the printed parts, because it can crack plastic
`[verified: https://www.maxiparts.com.au/Documents/Information%20Sheets/Applied%20Industrial%20Technologies/LOC641TDS.pdf, 2026-12-24]`.

### Step 11.1 · Clean the supports off the beam root block

- **Parts:** 1 × beam root block (`beam_root`, P- not allocated)
- **Tools:** steel ruler, knife
- **Picture:** required (the supports under the two columns and the thin ear; the flat cap-side face) — `img/A-11.1.png`, not rendered yet
- **Way round:** It was printed lying on its flat right-hand face, the arm upward. Support plastic sits under the two columns and under the thin ear beside them. Look into the two narrow upright channels between the ear and the left-hand column too: nothing may be left in them. The arm, the holes and the grooves have none.
- **Do:** On the root block, break off the supports under both columns and the ear, and cut the brim off the flat face.
- **Check:** The ruler lies flat on the right-hand face with no light under it: the reach motor's mount goes there. The head of an M4 screw (F-024) slides along both grooves in the underside.
- **If not:** If the ruler rocks, the first layer has spread at the edges: scrape that edge flat.

### Step 11.2 · Press two pins into the root block's small round bosses

- **Parts:** 2 × dowel pin 3 × 16 (F-015)
- **Tools:** hammer and scrap wood, calipers
- **Picture:** required (the two bosses on top of the block: one at the front right, one further back) — `img/A-11.2.png`, not rendered yet
- **Way round:** Block upright on scrap wood. Tap through a second piece of wood, and keep the pin upright. No compound here.
- **Do:** From above, tap one pin straight down into each boss until it stops.
- **Check:** Each pin stands 8.5 mm above its boss, upright from the front and from the side, and does not turn.
- **If not:** If a pin leans, pull it out with pliers and start again. If it is loose, its hole printed too wide: print a new block. `OPEN`: how wide this printer makes a 3 mm hole → B-003

### Step 11.3 · Drill two 2.5 mm holes through the lift plate

- **Parts:** 1 × plate of the second gantry kit (S-024)
- **Tools:** drill with a 2.5 mm bit, fine marker, steel ruler
- **Picture:** required (the block hooked over the plate, the marker in one of its two upper holes) — `img/A-11.3.png`, not rendered yet
- **Way round:** The row with three wider holes stands upright on the left. To mark, hook the block over the plate's top edge, line its two lower holes up with the plate's own, and put a dot through each upper hole.
- **Warning:** Take the block off before you drill. Clamp the plate down on scrap wood: a loose plate spins with the bit.
- **Do:** At each of the two dots, drill a hole straight through the plate.
- **Check:** The holes are 5.5 mm below the top edge, 10 mm left and right of the plate's middle. No burr stands up on either side.
- **If not:** If a hole is up to 0.2 mm off, go on: the block's holes have that much room `[derived from CAD: M3_CLEAR in cad/parts/beam_root.py]`. If it is further off, flip the plate over so that its bottom edge is on top and the wider holes stay on the left, and drill two new ones.

### Step 11.4 · Tap an M3 thread in both holes

- **Parts:** none
- **Tools:** M3 hand tap (S-082), tap wrench
- **Picture:** none needed
- **Way round:** Hold the tap square to the plate. One drop of oil helps. Turn half a turn in and a quarter turn back.
- **Do:** In each of the two new holes, turn the tap in until its full thread has passed through the plate.
- **Check:** An M3 × 16 screw (F-004) without a coat turns through both holes by hand and stands square to the plate.
- **If not:** If the tap gets stiff, back it out and clear the chips. Do not force it: it breaks off in the hole.

### Step 11.5 · Bolt four wheels to the lift plate

- **Parts:** the rest of the second gantry kit (S-024: 4 wheels with their screws M5 × 25, 2 plain and 2 eccentric spacers)
- **Tools:** 3 mm hex key, 8 mm spanner
- **Picture:** required (seen from the front: heads in front, eccentric spacers at the left) — `img/A-11.5.png`, not rendered yet
- **Way round:** Heads in front, wheels behind. The eccentric spacers go in the wider holes, at the left, which is the lift tower's side. The parts go on each screw as in step 3.9.
- **Do:** At the plate's four corners, bolt on a wheel, each on the outer hole of its row.
- **Check:** The two new holes are at the top. All four wheels are behind the plate and spin freely.
- **If not:** As in step 3.9.

### Step 11.6 · Screw the root block to the lift plate

- **Parts:** 2 × socket head screw M3 × 16 (F-004), 2 × washer M3 (F-022), the screws' thread locker (S-088) dry since step 2.10
- **Tools:** 2.5 mm hex key
- **Picture:** required (hook over the plate's top edge, lip down its front) — `img/A-11.6.png`, not rendered yet
- **Way round:** Block in front, its hook over the plate's top edge, its lip down the plate's front. A washer under each head: without it a jammed lift can sink the head into the plastic. The coat on both screws is dry, so they turn stiffly all the way. Turn until each head sits on its washer. Only after that comes a very light pull, about 0.06 N m, less than a third of step 3.12's.
- **Do:** From the front, drive the two screws through the block's upper holes into the plate's new threads.
- **Check:** The block lies flat on the plate: no gap at the hook or the lip. The upper wheels' screw heads have gone into its two round pockets.
- **If not:** If the block stands off, an upper wheel's screw is not fully in, or the hook's underside is not flat.

**First build:** take reading 1.1 of B-007 here, for one of these two M3 screws, while its head is still 2 mm off its washer. If it already sits, turn it back that far. Then tighten it as above.

### Step 11.7 · Screw the lip's right-hand side to the plate

- **Parts:** 1 × button head screw M4 × 10 (F-024), 1 × nut M4 (F-025), the screw's thread locker (S-088) dry since step 2.10
- **Tools:** 2.5 mm hex key, 7 mm spanner
- **Picture:** required (the screw's way in along the groove; the nut's flat side against the spacer above it) — `img/A-11.7.png`, not rendered yet
- **Way round:** The head goes in along the right-hand groove. Behind the plate, the nut has a flat side toward the spacer above it: hold it there with the spanner. The coat on the screw is dry, so it turns stiffly all the way. Turn until the head sits in the lip. Only after that comes a light pull, about 0.12 N m. Leave the left-hand hole empty until step 15.3.
- **Do:** From the front, drive the screw through the lip and the plate into the nut behind.
- **Check:** The head is sunk in the lip and the nut lies flat on the plate. The wheel above it still spins.
- **If not:** If the nut will not lie flat, turn it until a flat side, not a corner, faces the spacer.

**First build:** take reading 1.1 of B-007 here, for this M4 screw, while its head is still 2 mm off the lip. If it already sits, turn it back that far. Then tighten it as above.

### Step 11.8 · Push two nuts up into the root block's slots

- **Parts:** 2 × thin nut M2.5 (F-018)
- **Tools:** 2 mm hex key
- **Picture:** required (two narrow slots in the block's underside near its right side) — `img/A-11.8.png`, not rendered yet
- **Way round:** The two narrow slots are in the block's underside, close to its right side, one behind the other.
- **Do:** From below, push one nut up each slot with the key until it stops.
- **Check:** Look into the two small holes in the block's right side: a nut's thread shows in each.
- **If not:** If a nut sticks part way, pull it out and clean the slot. Press gently: the front slot's outer wall is only 0.9 mm thick.

### Step 11.9 · Screw the reach motor mount to the root block

- **Parts:** 1 × reach motor mount (`reach_motor_mount`, P- not allocated), 2 × countersunk screw M2.5 × 10 (F-017)
- **Tools:** small Phillips screwdriver
- **Picture:** required (flange on the block's right side, plate at the top, pointing right) — `img/A-11.9.png`, not rendered yet
- **Way round:** Flange against the block's right side, plate at the top and pointing right. The notch in the plate goes round the lift plate's corner.
- **Warning:** Hold the screwdriver by its bare steel shank, between thumb and one finger, and stop when the head is seated. The same grip on the handle is four times as strong and breaks the nuts' slots.
- **Do:** From the right, drive the two screws through the flange into the nuts in the block.
- **Check:** Both heads are level with the flange or below it. The flange lies flat on the block, and the mount does not move.
- **If not:** If a screw finds no thread, push its nut up again, as in step 11.8. If the slot has cracked, print a new block.

### Step 11.10 · Screw the reach motor under its mount

- **Parts:** 1 × reach motor (S-048), 2 × socket head screw M2.5 × 6 (F-019), 2 × countersunk screw M2.5 × 6 (F-011)
- **Tools:** 2 mm hex key, small Phillips screwdriver
- **Picture:** required (socket heads in the front pair of holes, countersunk heads in the back pair) — `img/A-11.10.png`, not rendered yet
- **Way round:** Motor under the plate, its shaft up through the large hole, its socket to the back. The socket heads go in the front pair of holes, the countersunk ones in the back pair. The motor covers the flange's screws: step 11.9 comes first.
- **Do:** From above, drive the four screws through the plate into the motor.
- **Check:** The motor's face lies flat under the plate. The back pair's heads are level with the plate. The shaft turns without touching the hole.
- **If not:** If the motor will not lie flat, clean the round recess under the plate.

### Step 11.11 · Set the pulley on the reach motor's shaft

- **Parts:** 1 × pulley (S-052)
- **Tools:** hex key that fits the pulley's screws
- **Picture:** required (the pulley's plain end down, the shaft's end level with its top) — `img/A-11.11.png`, not rendered yet
- **Way round:** The plain end with the two small screws goes down, the teeth up. If the shaft has a flat, turn one screw to face it.
- **Do:** On the reach motor's shaft, slide the pulley down until the shaft's end is level with its top, and tighten both screws.
- **Check:** The pulley turns with the shaft. Its underside stands about 4.5 mm above the mount's plate.
- **If not:** If it touches the plate, it is on upside down or too low. If it slips on the shaft, tighten both screws again.

### Step 11.12 · Put two bearings on the rear pin

- **Parts:** 2 × flanged bearing (S-053), 1 × shim ring 3 × 5 × 0.5 mm (F-028), retaining compound (S-074)
- **Tools:** none
- **Picture:** required (shim ring, bearing with its flange down, bearing with its flange up, on the pin further back) — `img/A-11.12.png`, not rendered yet
- **Way round:** Only on the pin further back. From below: the shim ring, one bearing with its flange down, one with its flange up. The two flanges make a channel for the belt. One small drop, on the pin only, wiped off below the ring. Leave the front pin bare until step 14.6.
- **Do:** On the rear pin, stack the shim ring and the two bearings, with a drop of retaining compound between pin and bearings.
- **Check:** Both bearings touch each other and spin freely. The upper one is level with the pin's end.
- **If not:** If a bearing scrapes, measure the ring: it may be 5.1 mm across at most. An M3 washer (F-022) is wrong here: it is 7 mm across and rubs on the bearing's shield, which turns with the outer ring.

**Chapter check.** Leave the retaining compound a day before you load the bearing. The block does not move on the plate, all
four wheels spin, the reach motor's shaft turns by hand with its pulley, and the front pin and the left-hand hole in the
lip are still empty.

## 12. Beam: drill it, and screw the reach rail under it
<!-- source: ADR-0016 Amendment 3 C1 (rail, shim, flat), C2 and C9 item 2 (two screws, round holes, the rail's place), C3 and C6 item 2 (tip idler), C9 item 4 (the shim ring); findings T-0164, T-0168, T-0408, T-0410; cad/parts/beam_root.py flat(), rail_holes(), shim(), FLAT_SCREWS, TIP; the lift's home switch: ADR-0016 Amendment 4 D4, finding T-0418, beam_root.py z_home_cradle(), z_home_screw_check() -->

Parts for this chapter: 1 beam (191.5 mm of S-046), 1 shim strip (150 × 7 mm of S-071), 1 reach rail with its carriage, 10
screws M2 × 5, 1 pin 3 × 10, 2 flanged bearings, 1 shim ring, retaining compound; the root block from chapter 11, the switch marked `Z`
from chapter 0, 2 screws M2 × 10, 2 nuts M2, polyimide tape. Tools: drill with bits of 1.6, 2.4, 3 and
4.5 mm, M2 tap with the tap wrench, centre punch and hammer, two small clamps, flat file, calipers, fine marker, steel
ruler, hex key 1.5 mm, scrap wood, light oil, tape.

The beam is the steel strip that reaches over the pockets. The rail hangs under it, and the head rides on the rail. The
beam lies **underside up** on the table for steps 12.1 to 12.10, its front end toward you. The side that will face the lift
tower is then on your **right**. Mark that side now, and measure every distance from it or from the front end.

**Never let the carriage run off the rail's end: its small balls can fall out.** Put a turn of tape round each end of the rail.

### Step 12.1 · Mark three holes on the beam's underside

- **Parts:** 1 × beam (191.5 mm of S-046)
- **Tools:** calipers, fine marker, steel ruler, centre punch and hammer
- **Picture:** required (the three holes with the front end and the tower side named) — `img/A-12.1.png`, not rendered yet
- **Way round:** From the front end / from the tower side: 6.0 / 28.4 mm for the tip pin; 166.95 / 14.9 and 186.95 / 14.9 mm for the two screws.
- **Do:** On the beam's underside, mark the three holes and punch a small dent at each.
- **Check:** The two rear dents are 20 mm apart, 1 mm off the beam's middle toward the tower side, and the last is 4.5 mm from the rear end. The front one is 3.4 mm from the far side.
- **If not:** If a dent is more than 0.15 mm off, punch it again beside the mark, or start afresh on the beam's other face.

### Step 12.2 · Clamp the shim strip and the rail onto the beam

- **Parts:** 1 × shim strip (150 × 7 mm of S-071), 1 × reach rail with its carriage (S-045)
- **Tools:** two small clamps, calipers, tape
- **Picture:** required (from below: beam, shim strip, rail with its screw holes up; the two distances) — `img/A-12.2.png`, not rendered yet
- **Way round:** Strip between beam and rail, the rail's wide screw holes up. Tape over the carriage, so that no chip gets in. The clamps go on the rail's ends.
- **Do:** On the beam's underside, clamp strip and rail 7.9 mm from the tower side and 3.0 mm from the front end.
- **Check:** Measured at both ends of the rail, the distance to the tower side is the same. The rail's front end is 3.0 mm from the beam's: at 3.5 the carriage would reach the rail's very end. The strip does not stick out beside the rail.
- **If not:** If the two readings differ, the head will run crooked: loosen one clamp and correct it.

### Step 12.3 · Drill through the strip in all ten holes of the rail

- **Parts:** none
- **Tools:** drill with a 2.4 mm bit
- **Picture:** required (the bit in a rail hole, guided by it) — `img/A-12.3.png`, not rendered yet
- **Way round:** The rail's own holes guide the bit. Stop as soon as the bit has made a small cone in the beam: that marks the hole for step 12.4. Move the carriage out of the way as you go.
- **Do:** Through each of the rail's ten holes, drill through the strip until the bit marks the beam.
- **Check:** Unclamp the rail and lift it and the strip off. The strip has ten holes and the beam ten small cones, in one straight line.
- **If not:** If a hole is missing, clamp everything again on two of the finished holes, with a screw or a bit through each, and drill it.

### Step 12.4 · Drill ten 1.6 mm holes through the beam

- **Parts:** none
- **Tools:** drill with a 1.6 mm bit, two small clamps, scrap wood
- **Picture:** none needed
- **Way round:** Beam clamped on scrap wood. A drop of oil, light pressure: a bit this thin snaps when it is pushed or tilted.
- **Do:** At each of the ten cones, drill a 1.6 mm hole straight through the beam.
- **Check:** Ten clean holes, square to the beam. No burr stands up on either side.
- **If not:** If a bit snaps in a hole, tap it out from behind with the punch. Take burrs off with the file.

### Step 12.5 · Tap an M2 thread in the ten holes

- **Parts:** none
- **Tools:** M2 tap, tap wrench
- **Picture:** none needed
- **Way round:** Hold the tap square to the beam, with oil. A quarter turn in, a quarter turn back. A tap this small breaks easily: never force it.
- **Do:** In each of the ten holes, turn the tap in until its full thread has passed through the beam.
- **Check:** An M2 × 5 screw (F-007) turns through each hole by hand.
- **If not:** If the tap gets stiff, back it out and clear the chips. If one of the ten holes is lost, go on with nine, but not without the first or the last.

### Step 12.6 · Drill the two screw holes to 4.5 mm

- **Parts:** none
- **Tools:** drill with 1.6, 3 and 4.5 mm bits, two small clamps, scrap wood
- **Picture:** none needed
- **Way round:** These are the two dents near the beam's rear end. Drill each with the 1.6 mm bit first, with the 3 mm bit next, and with the 4.5 mm bit last, so that the large bit does not wander. The holes stay round and flat: no countersink. They are wider than the screws on purpose, because the beam slides on them to tighten the belt.
- **Do:** At each of the two rear dents, drill a 4.5 mm hole straight through the beam.
- **Check:** Lay the beam on the root block, its rear end toward the plate, its long edge level with the left column's outer face. An M3 × 10 screw (F-003) drops through both holes into the column. No burr stands up on either side.
- **If not:** If a screw meets the beam's edge, the hole is too far off. Do not drill it wider, because the washer would no longer cover it: cut a new beam from the rest of the bar.

### Step 12.7 · Drill the tip pin's hole to 3 mm

- **Parts:** none
- **Tools:** drill with 1.6 and 3 mm bits, two small clamps, scrap wood
- **Picture:** none needed
- **Way round:** This is the dent near the front end. The 1.6 mm bit first. The pin must stand upright, so hold the drill square to the beam.
- **Do:** At the front dent, drill a 3 mm hole straight through the beam.
- **Check:** The pin (F-014) goes in by hand or with a light tap, and stands upright.
- **If not:** If the pin wobbles, go on: the retaining compound fills up to 0.2 mm. If it leans, the belt will climb: cut a new beam from the rest of the bar.

### Step 12.8 · Push the tip pin into the beam

- **Parts:** 1 × dowel pin 3 × 10 (F-014), retaining compound (S-074)
- **Tools:** hammer and scrap wood, calipers
- **Picture:** required (the pin standing 8.5 mm out of the underside) — `img/A-12.8.png`, not rendered yet
- **Way round:** Beam underside up on scrap wood. Wipe oil and chips off first. One drop of compound in the hole.
- **Do:** Into the front hole, push the pin until it stands 8.5 mm out of the beam's underside.
- **Check:** Turn the beam over: the pin's end is about 0.9 mm below the top. It must not stick out there, because the air tube lies on it.
- **If not:** Correct it at once, before the compound sets. Leave it to set for a day.

### Step 12.9 · Screw the reach rail under the beam

- **Parts:** 10 × socket head screw M2 × 5 (F-007)
- **Tools:** 1.5 mm hex key
- **Picture:** required (strip and rail on the underside, the screws from the rail's side) — `img/A-12.9.png`, not rendered yet
- **Way round:** The strip goes back between beam and rail, its holes on the beam's. Start all ten screws before you tighten any. Tighten from the middle outward.
- **Do:** Through the rail and the strip, drive the ten screws into the beam's threads.
- **Check:** No screw end stands out of the beam's top, and no head out of the rail. The carriage rolls from end to end without a rough place.
- **If not:** If the carriage sticks at one place, a chip lies under the rail there: take the rail off and wipe both faces.

### Step 12.10 · Put two bearings on the tip pin

- **Parts:** 2 × flanged bearing (S-053), 1 × shim ring 3 × 5 × 0.5 mm (F-028), retaining compound (S-074)
- **Tools:** none
- **Picture:** required (from the beam: shim ring, bearing with its flange toward the beam, bearing with its flange outward) — `img/A-12.10.png`, not rendered yet
- **Way round:** As in step 11.12: the shim ring against the beam, one flange toward the beam, one outward. One small drop, on the pin only.
- **Do:** On the tip pin, stack the shim ring and the two bearings, with a drop of retaining compound between pin and bearings.
- **Check:** The last bearing is level with the pin's end: nothing stands further out. Both spin freely, and the carriage passes beside them.
- **If not:** If the pin stands out past the bearing, the pockets' walls can catch it: press it further in, as in step 12.8. For the shim ring, see step 11.12.

**While the compound sets, fit the lift's home switch to the root block.** Its seat is beside the left-hand column, on the lift tower's side: a thin
upright wall with two slots in it, the *ear*, and two narrow upright channels between the ear and the column. Do it now. Later the beam lies
over the column. The switch is only fitted here; it is set in chapter 27, under the lids.

### Step 12.11 · Put a nut into each of the two upright channels

- **Parts:** 2 × nut M2 (F-009)
- **Tools:** 1.5 mm hex key
- **Picture:** required (from above and the left: the ear with its two slots, the two channels beside the column, a nut standing in each) — `img/A-12.11.png`, not rendered yet
- **Way round:** The block stands as in chapter 11, its long arm to the left. A nut goes in on its edge, two of its flat sides against the channel's sides, its hole facing the ear.
- **Do:** From above, drop one nut into each of the two channels beside the left-hand column.
- **Check:** Through the low end of each slot in the ear you see the hole of a nut. You can slide the nut up with the key's tip, and it does not turn.
- **If not:** If a nut stops high or stands askew, take it out and push the strings of plastic out of the channel with the key.

### Step 12.12 · Screw the lift's home switch loosely into its seat

- **Parts:** 1 × the switch marked `Z` with the wires `W12` from chapter 0 (S-015), 2 × socket head screw M2 × 10 (F-008), polyimide tape (S-085)
- **Tools:** 1.5 mm hex key
- **Picture:** required (from the left: the switch behind the ear, its lever on top with the hinge at the back; the two screw heads on the ear; one wire leaving at the back, the other at the front and round the ear's front end) — `img/A-12.12.png`, not rendered yet
- **Way round:** Lever on top, its hinge to the back, toward the lift plate; its free end to the front. Bend the wires flat first: there is room for one wire under the switch, not for two. The one at the hinge's end leaves at the back. The other leaves at the front, goes round the ear's front end and comes back along the ear's foot, below the screws `[assumed: a wire fits through the 1.8 mm there; settled by B-007, reading 1.3]`. Let the switch down between the ear and the nuts as far as it goes. The screws' heads are on the ear's left side.
- **Do:** From the left, drive the two screws through the ear's slots and the switch into the nuts, until it only just slides.
- **Check:** The switch slides about 3 mm up and down with its two screws and stays where you leave it. Push it fully down and leave it there. Its lever clicks under a fingertip.
- **If not:** If a screw finds no thread, the switch is not fully down: the nuts wait at the slots' low end. If the switch rocks or does not go down, a wire lies under the other one's lug: lead each out at its own end.

**First build:** take reading 1.3 of B-007 here: whether the front wire fits round the ear. If the switch does not slide and click, stop here. The reading comes once more at step 14.9.

Roll the switch's wires into a coil, tape the coil together and lay it at the left of the block. They get their way in chapter 16.

**Chapter check.** After a day, hold the beam with the rail underneath, as it will hang. The carriage rolls by its own weight when
you tilt the beam, the bearings at the front end do not slide off their pin, and nothing sticks out of the beam's top. On the root block the home switch sits at the low end of its slots.

## 13. Pick head
<!-- source: cad/parts/pick_head.py; findings T-0060 (the head, its trip), T-0111 (the fitting); ADR-0002 (one cup, two posts); human/bench/B-002-pick-rig.md step G (setting the trip); the belt (steps 13.10 to 13.12): ADR-0016 Amendment 3 C9, findings T-0408, T-0375 -->

Parts for this chapter: 1 pick head cage, 1 plunger, 2 peel posts, 1 push-in fitting, 1 switch, 2 screws M2 × 10, 2 nuts M2,
1 suction cup, 1 pick head mount plate, 1 belt (470 mm of S-070), polyimide tape. Tools: M5 tap with the tap wrench, hex key 1.5 mm, calipers, multimeter,
wire stripper, scissors, steel ruler, fine marker, small flat screwdriver, one small clamp, a strong bag with 3 litres of water in bottles.

The head has a fixed cage and a plunger that slides up in it by 4 mm. The suction cup hangs from the plunger. When the cup
touches a card the plunger rises, a small ramp on it moves the switch's lever, and the lift stops. Here the *right* side
of the head is the open one, where the air tube comes out.

If you built the pick rig of bench test B-002, this is the same head: take it from the rig and start at step 13.8.

### Step 13.1 · Clean the supports off the cage and the plunger

- **Parts:** 1 × pick head cage (`pick_head`, P-003), 1 × plunger (`pick_head_plunger`, P-003)
- **Tools:** none
- **Picture:** required (where the support sits: under the cage's thin flange, under the plunger's two legs and hub) — `img/A-13.1.png`, not rendered yet
- **Way round:** In the cage the support is under the thin flange between the walls. On the plunger it is under the two legs' feet and under the edges of the hub.
- **Do:** On cage and plunger, break off all the support plastic.
- **Check:** The plunger drops into the cage from above, and slides up and down in it by its own weight.
- **If not:** If it sticks, look for strings of plastic on the hub and in the slots for the legs, and scrape them off.

### Step 13.2 · Tap an M5 thread in the plunger's two ports

- **Parts:** none
- **Tools:** M5 hand tap (S-075), tap wrench
- **Picture:** required (one port in the underside, between the legs, one in the right side) — `img/A-13.2.png`, not rendered yet
- **Way round:** One port is in the underside, between the two legs. The other is in the right side of the hub. No oil. Keep the tap in line with the hole.
- **Do:** In each of the two ports, turn the tap in by hand until it reaches the bottom.
- **Check:** Blow through one port: the air comes out of the other. The cup's screw end (S-005) turns in by hand.
- **If not:** If no air comes through, chips lie in the narrow passage between the ports: push them out with a 2 mm hex key.

### Step 13.3 · Push a peel post into each leg of the plunger

- **Parts:** 2 × 2.5 mm peel post (`peel_post_2_5`, P-004)
- **Tools:** none
- **Picture:** required (the square peg up, the round tip down and away from the middle) — `img/A-13.3.png`, not rendered yet
- **Way round:** The square peg goes up into the leg, the round tip points down. The tip stands to one side of the peg: turn that side outward, away from the middle. Use the post that did best in B-002 if it was not the 2.5 mm one.
- **Do:** From below, push one post into the square hole in each leg until it stops.
- **Check:** Both tips stand equally far down and 34 mm apart, middle to middle. Neither post falls out when you shake the plunger.
- **If not:** If the tips are closer together, pull the post out and turn it half round. If a post is loose, put a drop of instant glue (S-073) on its peg. If it will not go in, scrape the peg's edges.

### Step 13.4 · Screw the push-in fitting into the plunger's side

- **Parts:** 1 × push-in fitting (S-012)
- **Tools:** none
- **Picture:** none needed
- **Way round:** The fitting points to the right. By hand only: the thread is plastic. If B-002 chose the silicone link, the barb fitting goes in here instead: see "Tube or silicone link at the head" before step 16.1.
- **Do:** Into the port in the plunger's right side, turn the fitting until its shoulder meets the plastic.
- **Check:** The fitting does not wobble. Which way its flat sides point does not matter.
- **If not:** If the fitting keeps turning, the thread is stripped: print a new plunger.

### Step 13.5 · Screw the switch loosely onto the cage's shelf

- **Parts:** 1 × switch with the wires `W13` from chapter 0 (S-015), 2 × socket head screw M2 × 10 (F-008), 2 × nut M2 (F-009)
- **Tools:** 1.5 mm hex key
- **Picture:** required (the switch lying on the shelf at the back, its lever toward the middle) — `img/A-13.5.png`, not rendered yet
- **Way round:** The switch is the one with the longest wires, 2150 mm, and no label yet. The shelf is at the back of the cage. The switch lies on its side, its lever toward the middle. The nuts go in the two slots under the shelf. Leave the screws loose enough for the switch to slide.
- **Do:** From above, drive the two screws through the switch and the shelf into the nuts.
- **Check:** The switch slides about 1 mm forward and back, and does not tip.
- **If not:** If a nut turns with its screw, hold it in its slot from below with a fingertip.

### Step 13.6 · Lower the plunger into the cage

- **Parts:** none
- **Tools:** none
- **Picture:** required (the plunger going in from above, its legs through the slots, the fitting out at the right) — `img/A-13.6.png`, not rendered yet
- **Way round:** Slide the switch back first. The legs go down through the slots at the left and right, the fitting lies in the open right side.
- **Do:** From above, lower the plunger into the cage until its hub rests on the cage's floor.
- **Check:** The switch's lever rests on the back of the hub, above the small ramp. The plunger still rises and falls freely.
- **If not:** If the lever is caught under the hub, lift the plunger, slide the switch back and try again.

### Step 13.7 · Screw the suction cup into the plunger from below

- **Parts:** 1 × suction cup (S-005)
- **Tools:** none
- **Picture:** none needed
- **Way round:** By hand only. Do not touch the cup's lip: grease on it lets cards slip. The cup's soft part is wider than the hole in the cage's floor, so from now on it also keeps the plunger in; do not pull the plunger up hard.
- **Do:** From below, turn the cup into the plunger's port until its shoulder meets the plastic.
- **Check:** Push the cup up: the plunger rises freely and falls back when you let go. Nothing stops it after 4 mm yet: the carriage on the beam does that, and step 14.8 checks it. The posts' tips stand about 2 mm above the cup's lip.
- **If not:** If it does not fall back, the cup's edge rubs in the hole: look for a burr there.

### Step 13.8 · Slide the switch until it clicks at the right height

- **Parts:** polyimide tape (S-085)
- **Tools:** multimeter, calipers, wire stripper, scissors
- **Picture:** required (the meter's two tips taped to the switch's two wires; the way the switch slides) — `img/A-13.8.png`, not rendered yet
- **Way round:** Strip 11 mm at the free ends of the switch's two wires, and tape one of the meter's tips to each, so that your hands are free. Meter on the beep setting: it beeps while the switch is at rest. With the plunger down, slide the switch forward until the beep just stops. From there, back by 0.6 mm.
- **Do:** On its shelf, slide the switch back 0.6 mm from the place where the beep stops.
- **Check:** It beeps again. Push the cup up slowly: the beep stops when the plunger has risen about 1 mm, between 0.5 and 1.5.
- **If not:** If it stops too early, slide the switch back a little; too late, forward a little.

### Step 13.9 · Tighten the switch's two screws

- **Parts:** none
- **Tools:** 1.5 mm hex key, multimeter
- **Picture:** none needed
- **Way round:** Hold the switch still while you tighten.
- **Do:** From above, tighten the two screws in turn, a little at a time.
- **Check:** Do the check of step 13.8 again: the beep still stops after about 1 mm.
- **If not:** If it has changed, the switch slid as you tightened: loosen the screws and do step 13.8 again.

**The last three steps get the belt ready.** It pulls the head along the beam. The plate that the head will hang from holds both its ends in a
clamp, and what follows is easiest while the plate is still loose in your hand.

### Step 13.10 · Cut the belt to 235 teeth

- **Parts:** 1 × belt (S-070)
- **Tools:** scissors, steel ruler
- **Picture:** none needed
- **Way round:** Cut in the middle of the groove between two teeth, at both ends. 235 teeth are 470 mm.
- **Do:** From the end of the roll, cut a piece of belt 235 teeth long.
- **Check:** Laid flat, the piece is 470 mm long, within one millimetre, and both ends are cut square.
- **If not:** If it is too long, cut one tooth off. If it is too short, cut a new piece: the roll is long enough for ten.

### Step 13.11 · Press both ends of the belt into the plate's clamp

- **Parts:** 1 × pick head mount plate (`pick_head_mount`, P-003)
- **Tools:** small flat screwdriver
- **Picture:** required (the two ends on either side of the clamp's post, three teeth of each in its grooves, the teeth toward the plate's right edge) — `img/A-13.11.png`, not rendered yet
- **Way round:** Plate with its clamp up: the clamp, two thin walls with a slot between them, is at the back right, the round boss at the front left. The block that stands outside it, at the plate's right rear corner, is the guide of the air tube: no belt goes into it. A small post divides the slot. One belt end comes from the front and one from the back. The belt stands on its edge, its teeth toward the plate's right edge, where the wall has a groove for each tooth.
- **Do:** Into the slot from above, press the belt's two ends down, one on each side of the post.
- **Check:** Each end stands against the post, with three teeth in three grooves, and lies on the slot's floor. Belt and plate make one loop with no twist and all teeth inside.
- **If not:** If an end stands off the post, it sits one groove too far out: lift it out and press it in again. If the loop is twisted, take one end out and turn it over.

### Step 13.12 · Load each end of the belt with 3 kg

- **Parts:** none
- **Tools:** fine marker, one small clamp, a strong bag with 3 litres of water in bottles
- **Picture:** required (the plate held on edge, one strand hanging straight down out of the clamp, folded into an eye with the bag in it) — `img/A-13.12.png`, not rendered yet
- **Way round:** Draw a thin line across belt and wall where each end leaves the plate's clamp. About 100 mm from the plate, fold one strand back on itself, teeth into teeth, into an eye as wide as your thumb. Hold the fold with the small clamp and put the bag's handle through the eye. Hold the plate by its flat part, on edge, so that this strand hangs straight down.
- **Warning:** Keep the bag a hand's width above the floor and your feet out from under it: the belt may slip out at once.
- **Do:** From each end of the belt in turn, let the bag hang for ten seconds.
- **Check:** Both lines are still whole: neither end has moved. No wall of the plate's clamp is bent or cracked.
- **If not:** If an end has moved, look whether its teeth sat in the grooves, press it in again and repeat the test. If it moves again, or a wall has cracked, print a new plate: a belt that slips here lets the head lose its place.

**Chapter check.** Push the cup up ten times. The beep stops every time, at about the same height, and comes back every time. Blow into
the fitting: the air comes out at the cup. Both ends of the belt sit in the mount plate's clamp, and neither moved under the bag.

## 14. Reach: belt, beam and head on the lift carriage
<!-- source: ADR-0016 Amendment 3 C2, C3 (the L-shaped loop) and C6 item 2; C9 (the belt's length, clamp, tension, note and "Order"); C8 (the lift nut, "Order"); findings T-0408 (the beam's screws, the clamp), T-0392 (the cage's screws), T-0410 (the shim ring), T-0060 (the mount plate), T-0357; the order that lets the closed loop go round the right-hand column is finding T-0375's; the reach's home switch (steps 14.9 to 14.11): ADR-0016 Amendment 4 D6, finding T-0417, cad/parts/beam_root.py y_home_seat(), y_home_check(); the tube's guide on the plate and the way of W13 (steps 14.5 and 14.8): findings T-0558, T-0586, T-0588, cad/parts/pick_head.py tube_guide(), TG_HOLE, PAIR_WAY -->

Parts for this chapter: the carriage from chapter 11, the beam from chapter 12, the head and the mount plate with its belt from chapter 13, 4
thin nuts M3, 3 nuts M2, 8 screws M3 × 10, 2 washers M3, 4 screws M2 × 5, 3 screws M2 × 10, 2 flanged
bearings, 1 shim ring, retaining compound, 1 plunger spring, the switch with the wires `W11` from chapter 0, 1 lift nut, 1 cable tie, polyimide tape, 1 wire label. Tools: steel
ruler, fine marker, calipers, scissors, hex keys 1.5 and 2.5 mm, multimeter, wire stripper, the 1.6 mm drill bit, a folded cloth, a phone with a tuner app that shows hertz (or a luggage scale, one small clamp
and a strip of scrap wood), a Magic card you can spare and a sheet of printer paper.

The belt is one loop. Both its ends sit in a clamp on the head's mount plate. It runs from the head forward round the bearings at the
beam's front end, back beside the beam, and round a corner to the motor's pulley. Its teeth are on the **inside** of the loop.
The block's right-hand column stands inside the loop too, so the loop goes on before the beam does.

**The beam tightens the belt.** It lies loose and right back while the belt goes on, slides forward about a millimetre until the
belt sounds the right note, and is screwed tight there. A tighter belt sounds higher. The right note is 110 Hz, the A2 of a tuner app,
and anything from 105 to 120 Hz is good. Too slack, and the belt jumps teeth; too tight, and it bends the motor's shaft and the printed parts.

### Step 14.1 · Lay a nut in each of the mount plate's three pockets

- **Parts:** 2 × thin nut M3 (F-005), 1 × nut M2 (F-009)
- **Tools:** none
- **Picture:** required (plate with its clamp up: the two large pockets at the right, the small one at the left) — `img/A-14.1.png`, not rendered yet
- **Way round:** The side with the clamp is up. The two large six-sided pockets are at the right, for the M3 nuts. The small one is at the left, for the M2 nut. Keep the plate level from here on, or put tape over the nuts.
- **Do:** On the mount plate's upper side, lay one nut into each of the three six-sided pockets.
- **Check:** No nut stands above the plate's surface, and none can turn.
- **If not:** If a nut stands proud, clean the pocket.

### Step 14.2 · Lay the belt loop round the right-hand column

- **Parts:** 1 × cable tie (S-076), polyimide tape (S-085)
- **Tools:** none
- **Picture:** required (seen from above: the column and the rear bearings inside the loop, the bare front pin outside; the open tie in the small post) — `img/A-14.2.png`, not rendered yet
- **Way round:** First hang an open tie in the small post at the block's right-hand edge, because the belt soon runs past both sides of its window: push its end through the window from the front, and bend both ends up in the post's grooves. Tape the two ends together above the post. They wait there until step 16.7. The plate hangs in front of the block, on the loop's left strand, which runs between the two columns. The other strand passes on the right of the right-hand column.
- **Do:** From above, lower the loop over the right-hand column and the rear pin's bearings.
- **Check:** Seen from above, the column, the post and the rear bearings are inside the loop. The bare front pin is outside it. The tie stands up out of the loop.
- **If not:** If the front pin is inside, lift the loop over it.

### Step 14.3 · Screw the beam loosely onto the left-hand column

- **Parts:** 2 × socket head screw M3 × 10 (F-003), 2 × washer M3 (F-022), 2 × thin nut M3 (F-005)
- **Tools:** 2.5 mm hex key
- **Picture:** required (the left column's two nut slots, one in its front face and one in its back; the beam on the columns, the rail underneath, the loop hanging below it) — `img/A-14.3.png`, not rendered yet
- **Way round:** The nuts go in first, before the beam covers the columns. The left-hand column has two flat slots: one opens at its front, one at its back, toward the lift plate. Push one nut to the end of each, a flat side to the left. The beam comes next: rail underneath, the end with the bearings to the front, its rear end just clear of the rear bearings. A washer goes under each head. The right-hand column only carries the beam and gets no screw.
- **Do:** From above, drive the two screws through the beam's rear holes into the nuts, and turn each back one turn.
- **Check:** The beam lies on both columns, with no wire of `W12` under it, and slides a little over a millimetre forward and back. Push it right back, toward the plate, and leave it there. The rear bearings still spin.
- **If not:** If a screw finds no thread, its nut is not at the slot's end: push it further in with the hex key. If the beam does not slide, a screw is still tight.

### Step 14.4 · Lead the belt round the front bearings and the pulley

- **Parts:** none
- **Tools:** none
- **Picture:** required (the loop from above, past the bare front pin) — `img/A-14.4.png`, not rendered yet
- **Way round:** The belt goes in the channel between each pair of flanges, its teeth on the pulley's. The loop is still loose, because it takes a short cut past the bare front pin.
- **Do:** From below, lead the loop round the beam's front bearings, and from above round the motor's pulley.
- **Check:** The belt lies in both channels and is not twisted anywhere. It hangs slack.
- **If not:** If it is too short to go on, it is caught behind a column or on the front pin.

### Step 14.5 · Screw the mount plate under the carriage

- **Parts:** 4 × socket head screw M2 × 5 (F-007)
- **Tools:** 1.5 mm hex key
- **Picture:** required (the plate under the carriage, the clamp in the gap beside the rail; the belt's right strand between the clamp and the air tube's guide, under the guide's clip) — `img/A-14.5.png`, not rendered yet
- **Way round:** The clamp stands up in the gap at the rail's right. The belt's other strand, outside the beam, goes between the clamp and the guide at the plate's corner: the guide's clip leans over it. As the plate comes up, press that strand toward the beam with a fingertip until it is past the clip. The screws go in from below. The carriage's threads are only 2.5 mm deep: use no longer screw.
- **Do:** From below, drive the four screws through the plate into the carriage.
- **Check:** The plate lies flat under the carriage, and the carriage rolls along the rail with it. The right strand runs under the clip and touches neither clip nor guide. Take the tape off the rail's ends.
- **If not:** If the plate stands off, a nut has come out of its pocket, or the belt lies between plate and carriage.

### Step 14.6 · Press two bearings onto the front pin against the belt

- **Parts:** 2 × flanged bearing (S-053), 1 × shim ring 3 × 5 × 0.5 mm (F-028), retaining compound (S-074)
- **Tools:** none
- **Picture:** required (the belt's smooth back in the channel of the front pin's bearings) — `img/A-14.6.png`, not rendered yet
- **Way round:** The beam must still be right back. The shim ring goes on first, in the same order as in step 11.12. Hold the two bearings together with the belt's smooth back in their channel, start them on the pin's end, and press them down with your thumb.
- **Do:** On the front pin, press the shim ring and the two bearings down, the belt's back in their channel.
- **Check:** The belt runs in every channel and is still a little loose. The head's plate moves when you turn the pulley by hand.
- **If not:** If the bearings do not go on by hand, the beam is not right back, or the belt is caught on an edge. Do not force them: that bends the pin.

### Step 14.7 · Pull the beam forward until the belt sounds right

- **Parts:** none
- **Tools:** 2.5 mm hex key, steel ruler, calipers, scissors, two strips 2 mm wide (one of a Magic card you can spare, one of printer paper), a phone with a tuner app that shows hertz (or a luggage scale, one small clamp and a strip of scrap wood)
- **Picture:** required (from above: the strand to pluck, at the right of the beam; at the rear, the ruler against the left column's outer face and the beam's edge; in front, the narrow strip upright between the beam's edge and the thin wall beside it; the way the beam slides) — `img/A-14.7.png`, not rendered yet
- **Way round:** Tighten the screws until the beam slides only under a firm pull and stays where you leave it. Pull straight forward, a little at a time. After each pull, roll the plate to the front and back, and pluck the strand at the right, outside the beam, sideways in its middle. The plate is not clamped to that one. Hold the phone close to it. The holes do not set the beam square: before the last turn of the screws, a ruler sets it at the rear and a strip in front. **Rear:** stand the ruler on edge against the left column's outer face, behind the lift's home switch, and let it run out to the back over the lift plate. The beam's long edge must touch it too. It meets only the last 16 mm of the beam, too little on its own `[derived from CAD: finding T-0456]`. **Front:** lay the two narrow strips together and close the calipers on them: 0.35 to 0.45 mm is right `[derived from assumed: a card of 0.3 mm and paper of 0.1 mm for a gap of 0.4 mm; settled by B-007, reading 1.9]`. If they read otherwise, make the strip of paper alone, in as many layers as it takes. In front of the home switch's front nut, a short bit of thin wall stands close beside the beam's left edge. Let the strip down there from above, between wall and beam. It goes in only as deep as the beam is thick. It is right when it only just slides: you feel a light drag, and it does not bend as you push. Turn the hex key by its short arm, because the nuts sit in plastic. **Without a tuner:** clamp the wood across the top of the beam's front end, hook the scale to it above the bearings, pull straight forward to 2.5 kg, and tighten.
- **Do:** At its front end, pull the beam forward until the plucked strand sounds 110 Hz, and tighten the two screws.
- **Check:** Pluck again with the screws tight: 105 to 120 Hz. At the rear the ruler still touches the column and the beam's edge together. In front the strip still only just slides. Take both away. The head's plate moves with the pulley, with no jump.
- **If not:** If the note changed as you tightened, loosen the screws and set it again. If the strip drops in with no drag, the beam's front end stands too far to the right. If it does not go in, the front end stands too far to the left. Loosen the screws until the beam just turns, correct it, and listen to the note again. If it stays under 105 Hz with the beam as far forward as it goes, the belt is one tooth too long. Tape over the plate's nuts and take the plate off the carriage. Cut one tooth off one end, press it in, test it as in step 13.12, and go on from step 14.5 with the beam right back. If it is over 120 Hz with the beam right back, the belt is one tooth too short: lift the front bearings off before the compound sets, and cut a new belt of 236 teeth.

**First build:** take reading 1.9 of B-007 here: write down what the calipers read on the strips you ended up using. When the two screws are tight, let the strip down in front once more, and write down whether it still only just slides.

### Step 14.8 · Screw the pick head under the mount plate

- **Parts:** 1 × plunger spring (S-016), 2 × socket head screw M3 × 10 (F-003), 1 × socket head screw M2 × 10 (F-008), 1 × wire label (S-069)
- **Tools:** hex keys 1.5 and 2.5 mm, fine marker
- **Picture:** required (the spring in the plunger's tube, its top end under the plate's boss; the three sunk holes in the cage's underside; from the rear right: the switch's two wires out at the cage's back, round to the right and up through the hole in the guide) — `img/A-14.8.png`, not rendered yet
- **Way round:** Stand the spring in the plunger's narrow tube, at the front left. Its upper end goes into the hole under the plate's boss. The switch is at the back. **Its two wires go in before the screws.** They leave the cage at the back left, through the opening in its rim behind the switch. Lead them one above the other along the cage's back to the right, and round its corner to the guide, the block at the plate's right rear corner. From below, push them one after the other up through the narrow hole in the guide's foot, and pull them through to the end. They come out just in front of the clip, outside the belt, and go on past the clip on its side toward the beam. No other way is free: at the left they would meet the home switch of step 14.9. Wrap a label `W13 PROBE-CUP` round both, near their free ends, as in step 0.8. The screws' heads go into the three sunk holes in the cage's underside: the M3 at the right, the M2 at the left. Start all three before you tighten any.
- **Do:** From below, drive the three screws through the cage and the plate into the nuts.
- **Check:** No gap shows between cage and plate on any side, and no head stands out of its hole. The two wires lie against the cage's back; none is pinched under the plate, and none hangs below the cage. Push the cup up: it moves 4 mm and the spring pushes it back.
- **If not:** If a wire does not go through the guide, twist its bare strands together and clean strings of plastic out of the hole; if somebody put a label on the pair, take it off first. If a wire is pinched or hangs down, loosen the three screws, lay it in the cage's opening and pull it up through the guide. If the cup does not come back, the spring has missed its hole: take the head down and start it again. If a screw finds no thread, its nut has come out of its pocket: take the plate off the carriage and lay it in again.

**Now fit the reach's home switch.** The reach finds its zero by pulling the head back until a low ramp on the head's plate pushes the lever of this
switch aside. The switch stands on edge in front of a thin upright wall with two level slots, at the left of the beam and just in front of the
lift's home switch. A small nose on the left-hand column stops the head 1.5 mm behind the zero. The 1.5 mm hex key fits into that gap and is the gauge.
The way to set the switch and its figures are design values that nobody has tried yet
`[derived from assumed: ADR-0016 Amendment 4 D6, finding T-0417; settled by the first build]`.

### Step 14.9 · Screw the reach's home switch loosely onto its wall

- **Parts:** 1 × switch with the wires `W11` from chapter 0 (S-015), 2 × socket head screw M2 × 10 (F-008), 2 × nut M2 (F-009)
- **Tools:** 1.5 mm hex key
- **Picture:** required (from the front left: the switch on edge in front of the wall, hinge up, lever toward the beam, wires to the left; behind the wall the two level grooves with a nut in each, and the front wire of `W12` low down behind them) — `img/A-14.9.png`, not rendered yet
- **Way round:** Push the head to the beam's front end. Behind the wall, press the front wire of `W12` down to the ear's foot, below the lower slot. From the left, slide a nut into each of the two level grooves in the wall's back, and hold it at the slot's left end with a fingertip until its screw has caught. The switch goes in front of the wall: hinge up, lever toward the beam, wires to the left. The key comes from the front. Where its short arm meets the beam, take it out and put it in again.
- **Do:** From the front, drive the two screws through the switch and the wall's slots into the nuts, until it only just slides.
- **Check:** The switch slides about 3 mm to the left and right and stays where you leave it. Push it fully left. The front wire of `W12` still moves when you pull it lightly, and the lift's switch still slides up and down: push that one fully down again.
- **If not:** If the wire of `W12` does not move, a screw's end presses on it: turn the screw back, press the wire further down and drive the screw again. If a screw finds no thread, its nut has slid away from it: push it back along the groove with the key's tip.

**First build:** take reading 1.3 of B-007 once more, for the lift's switch, now that this one stands in front of it.

### Step 14.10 · Slide the switch toward the beam until it clicks

- **Parts:** polyimide tape (S-085)
- **Tools:** 1.5 mm hex key, multimeter, wire stripper, scissors, a folded cloth
- **Picture:** required (from below and behind: the key in the gap between the end of the belt's clamp and the nose, just left of the belt; the arrow of the switch toward the beam) — `img/A-14.10.png`, not rendered yet
- **Way round:** Lay the carriage on its back on the cloth, so that the beam stands up. The gap is between the rear end of the belt's clamp and the nose on the left-hand column, just left of the belt. Put the key in from the plate's underside, one of its flat sides against the nose. Press the head back onto it with a finger and keep it there. With the meter's tips taped to the free ends of `W11`, bared as in step 13.8, you hear the moment: it beeps until the switch clicks.
- **Do:** With the head pressed onto the key, slide the switch slowly from the left toward the beam until the beep stops.
- **Check:** Pull the head a little forward and press it back onto the key: the beep comes, and stops again.
- **If not:** If the switch went too far, slide it fully left and come again. If the beep never stops, look whether the head really rests on the key. If it never beeps, a wire is on the wrong lug: do the check of step 0.5.

### Step 14.11 · Tighten the home switch's two screws

- **Parts:** none
- **Tools:** 1.5 mm hex key, multimeter, the 1.6 mm drill bit
- **Picture:** required (the smooth end of the drill bit in the gap where the key was) — `img/A-14.11.png`, not rendered yet
- **Way round:** Take the key out of the gap: it turns the screws now. Push the head to the front, out of its way, and hold the switch still while you tighten. For the check, the smooth end of the drill bit goes into the gap: it is 0.1 mm thicker than the key. Before each reading, pull the head about 5 mm forward and press it back.
- **Do:** From the front, tighten the two screws in turn, a little at a time.
- **Check:** With the head pressed onto the drill bit the meter beeps. Pressed onto the key it is silent, and pressed onto the bare nose it is silent too. Pull the head 5 mm forward: it beeps again.
- **If not:** If it is silent on the drill bit, the switch stands too close to the beam, and its lever would be pushed too far. If it beeps on the key, the switch stands too far off. Either way, loosen both screws until the switch just slides, and do step 14.10 again.

### Step 14.12 · Screw the lift nut loosely onto the root block's arm

- **Parts:** 1 × lift nut (S-021), 4 × socket head screw M3 × 10 (F-003)
- **Tools:** 2.5 mm hex key
- **Picture:** required (the nut's flange on top of the arm, its long end down in the hole, the screws from below) — `img/A-14.12.png`, not rendered yet
- **Way round:** The arm is the one with the round hole, at the left. The nut's flange lies on top, its longer end points down in the hole. The screws come from below.
- **Do:** From below, drive the four screws through the arm into the nut, and turn each back one turn.
- **Check:** The nut can shift a little in every direction and does not fall off.
- **If not:** If the nut cannot move, a screw is still tight. It must stay loose until step 15.7, so that it finds its own place on the lift screw.

**Chapter check.** Leave the retaining compound a day. Pluck the strand at the right again: still 105 to 120 Hz. If the note has dropped,
the beam has crept back or the belt has settled: do step 14.7 again, and listen once more a day later. Hold the carriage by its plate
and turn the pulley by hand: the head runs smoothly from the front bearings to the block and back, and passes under the front bearings
without touching them. The belt stays in its channels, and nothing touches it but the bearings, the pulley and the plate's clamp.

**Whenever the beam's two screws have been loose, now or later, do the check of step 14.11 again.** The beam may then stand a little further to one side, and the
head with it. If the check fails, set the switch again from step 14.10.

Roll the wires of `W11` and those of `W13` into a coil each. Tape both and the coil of `W12` on top of the beam, so that they ride along until chapter 16. Before you tape
that of `W13`, push the head to the front end and leave its wires a loose bow, so that the head can still slide.

## 15. Lift: carriage, lift screw and cap on the mast
<!-- source: ADR-0016 Amendment 3 C7 item 8 (the order on the mast), C8 ("The coupler, the shaft and the lift screw's end", "Order"), Amendment 2 B2 and B5 (the mast cap); findings T-0318, T-0338, T-0357, T-0374, T-0147; piece mast_cap -->

Parts for this chapter: the lift carriage from chapter 14, 1 button head screw M4 × 10 (coated with thread locker in step 2.10), 1 nut M4, 1 lift screw (175 mm
of S-020), 1 mast cap, 1 pin 2 × 10, 2 small bearings. Tools: hex keys 2, 2.5 and 3 mm, spanners 7, 8 and 10 mm, steel ruler, vice,
calipers, two folded cloths.

The cart stands in the lift tower base, where chapter 10 left it.

### Step 15.1 · Slide the lift carriage down onto the mast

- **Parts:** none
- **Tools:** none
- **Picture:** required (seen from above: plate in front of the mast, two wheels on each side of it) — `img/A-15.1.png`, not rendered yet
- **Way round:** Root block to the front, plate in front of the mast, two wheels at the mast's left side and two at its right. The cart stands in the lift tower base.
- **Warning:** Nothing holds the carriage up yet, and the beam makes it heavy at the front. Let it down by hand onto a folded cloth on the bridge's foot, and keep a hand under the beam until step 15.2 is done.
- **Do:** Over the mast's top, lower the carriage so its wheels run in the slots in the mast's left and right sides.
- **Check:** All four wheels are in a slot. The carriage slides the length of the mast, and the plate passes behind the bridge's upright web.
- **If not:** If it will not go on, turn both eccentric spacers half a turn, as in step 15.2, and try again.

### Step 15.2 · Turn the lift carriage's eccentric spacers until it has no play

- **Parts:** none
- **Tools:** 3 mm hex key, 8 mm spanner, 10 mm spanner
- **Picture:** required (the key in the way down the block's left side; the spanner on the spacer behind the plate) — `img/A-15.2.png`, not rendered yet
- **Way round:** Both are on the left. The key reaches the upper screw through the round way along the block's left side, the lower one below the lip. Loosen, turn, hold and tighten as in step 8.2.
- **Do:** Behind the plate's left side, turn each eccentric spacer until its wheel presses lightly on the mast.
- **Check:** The carriage does not rock on the mast in any direction. It slides without sticking, and all four wheels turn.
- **If not:** If it rocks, turn a spacer a little further. If it sticks, turn both back a little.

### Step 15.3 · Screw the lip's left-hand side to the plate

- **Parts:** 1 × button head screw M4 × 10 (F-024), 1 × nut M4 (F-025), the screw's thread locker (S-088) dry since step 2.10
- **Tools:** 2.5 mm hex key, 7 mm spanner
- **Picture:** none needed
- **Way round:** As in step 11.7, along the left-hand groove: the dry coat makes the screw stiff all the way, and the light pull comes only after the head sits. It comes last because its nut leaves no room for a spanner on the eccentric spacer above it `[derived: LC_AXLE and LC_M4 in lanes/mech/section_check.py]`.
- **Do:** From the front, drive the screw through the lip and the plate into the nut behind.
- **Check:** The head is sunk in the lip, the nut lies flat, and the carriage still slides as it did in step 15.2.
- **If not:** If the carriage now rocks, the spacer above has turned. Take this screw out and do step 15.2 again.

### Step 15.4 · Turn the lift screw down through the nut

- **Parts:** 1 × lift screw (175 mm of S-020)
- **Tools:** steel ruler
- **Picture:** required (the screw through the nut on the arm, its lower end in the coupler) — `img/A-15.4.png`, not rendered yet
- **Way round:** The end you cut goes up, the seller's own end down. The screw goes down through the nut into the coupler, onto the end of the motor's shaft.
- **Do:** From above, turn the lift screw down through the nut and into the coupler until it stops.
- **Check:** The screw stands on the motor's shaft: its top is 163 mm above the coupler's top, within a millimetre.
- **If not:** If it stands more than 164 mm out, it is not on the shaft: loosen the coupler's upper screws and turn it further down.

### Step 15.5 · Tighten the coupler's two upper screws

- **Parts:** none
- **Tools:** 2 mm hex key
- **Picture:** required (the key coming in from the left, the carriage raised on a second cloth) — `img/A-15.5.png`, not rendered yet
- **Way round:** Raise the carriage by about 20 mm onto a second folded cloth; the screw turns as it rises. The key comes in level from the left. Turn the coupler to bring each screw round.
- **Do:** At the coupler, push the lift screw down onto the shaft and tighten the two upper screws.
- **Check:** The lift screw turns with the motor's shaft. Its top is still 163 mm above the coupler's top.
- **If not:** If it has risen, loosen both screws, push it down and tighten them again: the lift's weight must rest on the shaft, not on the coupler.

### Step 15.6 · Run the carriage up and down once by hand

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Way round:** Take both cloths out. Turn the coupler between two fingers. The nut is still loose on its arm, so it finds its own place on the screw.
- **Do:** With the coupler, turn the carriage up to the top of the lift screw and down again.
- **Check:** It takes about the same effort all the way, and the carriage stays where it is when you let go.
- **If not:** If it gets stiff toward one end, the lift screw leans: check that the nut's four screws are loose. `OPEN`: if the carriage sinks by itself when you let go → B-002 step 19

### Step 15.7 · Tighten the lift nut's four screws

- **Parts:** none
- **Tools:** 2.5 mm hex key
- **Picture:** required (the key from below, the arm high above the coupler) — `img/A-15.7.png`, not rendered yet
- **Way round:** Turn the carriage up first, near the top, so that the key has room between arm and coupler. Tighten crosswise, a little at a time.
- **Do:** From below the arm, tighten the four screws of the lift nut.
- **Check:** Run the carriage down and up once more: it turns as easily as in step 15.6.
- **If not:** If it is stiffer now, loosen the four screws one turn and do steps 15.6 and 15.7 again.

### Step 15.8 · Clean the support off the mast cap

- **Parts:** 1 × mast cap (`mast_cap`, P- not allocated)
- **Tools:** none
- **Picture:** required (the cap's two prongs; the support under the rear one) — `img/A-15.8.png`, not rendered yet
- **Way round:** The face it was printed on is its front. Two prongs point down. The support is on the inner side of the rear prong.
- **Do:** On the rear prong's inner side, break off the support and scrape the face flat.
- **Check:** The two prongs look alike, and no rough plastic is left between them.
- **If not:** If you are not sure it is flat, hold the prong against the end of a rail's slot: it must go in without force.

### Step 15.9 · Press the small pin into the mast cap

- **Parts:** 1 × dowel pin 2 × 10 (F-016)
- **Tools:** vice, calipers
- **Picture:** required (the pin in the round well on the cap's top) — `img/A-15.9.png`, not rendered yet
- **Way round:** The hole is in the round well on the cap's top. Close the vice slowly on the cap's underside and the pin's end, between the prongs. Keep the pin upright.
- **Do:** Into the hole in the cap's top, press the pin until 5 mm of it stands out.
- **Check:** Measured from the small raised ring at its foot, the pin stands out 5 mm. It is upright and does not turn.
- **If not:** If it goes in too far, push it back from below with a 1.5 mm hex key. If it is loose, print a new cap. `OPEN`: how wide this printer makes a 2 mm hole → B-003

### Step 15.10 · Put two small bearings on the pin

- **Parts:** 2 × ball bearing 2 × 5 × 2.5 (S-054)
- **Tools:** none
- **Picture:** required (both bearings on the pin, the upper one level with its end) — `img/A-15.10.png`, not rendered yet
- **Way round:** Nothing holds them on until the top guide rail is over them: from now on, do not turn the cap upside down.
- **Do:** On the mast cap's pin, slide the two bearings one on the other.
- **Check:** The upper one is level with the pin's end, and both spin without touching the wall of the well.
- **If not:** If one rubs, the pin leans: press it straight.

### Step 15.11 · Press the cap onto the mast

- **Parts:** none
- **Tools:** none
- **Picture:** required (the prongs in the mast's front and back slots, the bearings toward the back) — `img/A-15.11.png`, not rendered yet
- **Way round:** The prongs go in the mast's front and back slots, the bearings' side to the back. The left and right slots stay free for the lift's wheels.
- **Do:** On top of the mast, press the cap straight down by its edges until it lies on the mast's end.
- **Check:** No gap shows under the cap, and it does not lift off with a light pull. The lift carriage still runs to the top.
- **If not:** If a prong will not go in, look for a burr on the mast's cut end, or for support left on the rear prong.

The lift's own home switch, fitted in step 12.12, and the stop that belongs to it are set in chapter 27, when the lids are on.

**If the lift ever jams** and its motor stalls, two things can have moved. Check that the lift screw still stands on the motor's
shaft: its top is 163 mm above the coupler's top. If not, do step 15.5 again. The root block can also have slipped a little on its
plate, so calibrate the machine again in either case.

**Do not drive the lift with the pick head over the front row of pockets until chapter 26 has put the top guide rail over
the mast's cap.** Without the rail the cart bridge cannot carry a stalled lift there.

**Chapter check.** Turn the lift up and down by hand through its whole height, with the head at the front, in the middle and at the
back of the beam. Nothing touches, the belt stays in its channels, and the bearings on the cap spin.

## 16. The small cable chain; the cables on the lift and over the cart
<!-- source: ICD-02 section 4 (both loops, the way over the cart, the way on the lift, "What holds it", the lengths); findings T-0406, T-0422, T-0423, T-0445, T-0424 (the order), T-0443 (what holds the cables), T-0450; cad/parts/_loops.py, loop_arm.py, track_motor_mount.py cable_tab(), mast_loop_foot.py, reach_motor_mount.py, beam_root.py cable_post() and corner_slot(); lanes/elec/scripts/cable_runs.py WAY, LIFT_WAY, TO_HOMES, TO_Y_HOME; finding T-0442 (the three wires at the ear); the tube and W13 at the head and along the beam (steps 16.3, 16.4, 16.6, 16.7): findings T-0558, T-0586, T-0587, T-0588, T-0600 (the sloped clip, the link), T-0605, cad/parts/_head_tube.py, lanes/cad/tube_ways.py -->

Parts for this chapter: 1 large cable chain, 1 small cable chain, 1 motor cable, 1 air tube, 11 cable ties, wire labels, polyimide tape. Tools: scissors, steel ruler, calipers, fine marker.

**The adapter and the Pi's supply stay unplugged through this chapter and the next.**

Two cable chains lead the moving cables. The **large** one lies on its side on the floor behind the decks and follows the cart. The
**small** one stands beside the reach motor and follows the lift. A cable chain is a row of links that bends one way only. Its cables
go in from the outer side of the bend: the large chain's crossbars open there, and each crossbar of the small one has a slit through which you
push a cable in from the side `[verified: https://igus.co.uk/info/energy-chains-easy-chain-assembly-instructions, 2026-12-25, "Simply push in the cable"]`.
So no plug has to pass through a chain.

This chapter fills the small chain, ties the cables down on the lift and on the cart, and ends at the loop arm. Chapter 17 fills the large
chain. Do both before any bin stands on the bases.

| Label | What | Large chain | Small chain |
| --- | --- | --- | --- |
| `W03 XM` | track motor's cable | yes | no |
| `W04 ZAM` | lift motor's cable | yes | no |
| `W05 YM` | reach motor's cable | yes | yes |
| `W11 YSTOP`, `W12 ZSTOP` | the reach's and the lift's home switches | yes | yes |
| `W13 PROBE-CUP` | the pick head's switch | yes | yes |
| `W14 PROBE-END` | the switch behind the track motor | yes | no |
| none | the air tube to the cup | yes | yes |

Between and beyond the two chains the cables are tied down with cable ties, so that nothing hangs where the lift comes down. Five of
these ties hang in their places since chapters 3, 7 and 14, open, because no hand reaches behind those places now. From the head to the large chain
the cables go this way:

| Stretch | Held by |
| --- | --- |
| at the pick head | the clip on the guide at the head's right rear corner; no tie |
| along the beam, in one loop | nothing: the loop rolls as the head moves. `W13` is taped to the tube |
| from the beam's rear end over the belt | one tie on the post of the root block, hung in step 14.2 |
| over the reach motor's mount and down **in front of** the small chain | one tie round the mount's tab |
| the two home switches' wires, from the post to the left | one tie through the slot in the root block's corner |
| through the small chain | two ties at each end |
| from the mast loop's foot back and down behind the track motor | one tie on the foot, and two round the tab behind the motor, hung in step 3.6 |
| over the loop arm's foot, under the reach motor, and through the slot beside the arm | two ties in the arm's foot, hung in step 7.10 |
| over the track rail and down to the large chain | two straps round the loop arm |

`W11`, `W12` and `W13` are already screwed on at their switches (steps 14.9, 12.12 and 13.5): take their three coils off the beam and unroll them.

**Tube or silicone link at the head.** The air tube's bow at the pick head must not press the cup too hard onto the cards. Bench test
B-002 decides what the bow is made of: its step 18 weighs the head's push (mark TH-P10: 30 to 80 g when the switch trips, at most 150 g at
the end of the travel). If the head passes with the 4 mm tube, or you have no result, build step 16.3 as it is written. If it passes only
with the **silicone link**, a short piece of soft tube on a barb fitting, do these four steps in place of step 16.3. If it passes with
neither, stop and do what B-002 says. The printed pieces are the same for both
`[derived from assumed: by calculation only the link passes, finding T-0600; settled by B-002]`.

1. Take the push-in fitting (S-012) out of the plunger's right side, if it is in. Turn the barb fitting (S-092) into that port by hand until
   its seal meets the plastic, and a sixth of a turn more, no further: the thread is plastic. If you took the head from the pick rig with
   the barb in it, leave it.
2. Cut 45.5 mm of the silicone tube (S-013), both ends square, no more than half a millimetre longer or shorter
   `[derived from assumed: finding T-0606; settled by B-002]`. Push one end over the barb, up to the fitting's six-sided part.
3. Cut both ends of the air tube (S-011, 2.1 m) square. Mark it 6 mm from one end, and push that end 5 mm into the free end of the silicone:
   1 mm stays bare before the mark.
4. Lead the silicone in one free bow to the right, up and to the rear. Press the air tube from above into the clip, on top of the guide at
   the head's right rear corner, with the mark at the clip's lower front end. Keep the two wires of `W13` on the side toward the beam.

Make step 16.3's check: the plunger falls by itself five times, nothing rubs and nothing has a kink. Here a light pull must move neither the
silicone on the barb, nor the air tube in the silicone, nor the air tube in the clip. If the plunger does not come down all the way, look
whether the mark stands at the clip's front end and the silicone is 45.5 mm long; if not, set the mark again or cut a new piece. In step 16.4
measure the 530 mm from the barb fitting's six-sided part. Where step 16.7 sends you back to step 16.3, put the mark back at the clip's front end.

### Step 16.1 · Take the two chains down to 30 and 13 links

- **Parts:** 1 × large cable chain (S-039), 1 × small cable chain (S-083)
- **Tools:** steel ruler
- **Picture:** required (both chains, the outer side of the bend marked) — `img/A-16.1.png`, not rendered yet
- **Way round:** The large chain is 10 mm wide inside and keeps 30 links. The small one is 7 mm wide inside and keeps 13. Two links of the small one part when you twist them.
- **Do:** Count off the links on each chain and part it there.
- **Check:** Laid straight, the large piece is about 600 mm long and the small one about 217 mm. Both still bend freely one way.
- **If not:** If a pin breaks, start again on the rest: each chain is a metre long. `OPEN`: how two links of the large chain part; the maker's pages that were read do not say → `bom` (its instructions, when the chain is in hand)

### Step 16.2 · Plug a motor cable into the reach motor

- **Parts:** 1 × motor cable of 2 m (S-064), wire labels (S-069)
- **Tools:** fine marker
- **Picture:** required (the reach motor from behind, the plug in the socket at its lower end) — `img/A-16.2.png`, not rendered yet
- **Way round:** The six-pin end goes to the motor. Label both ends `W05 YM`, as in step 0.8. The socket is at the back, at the motor's lower end.
- **Do:** At the back of the reach motor, push the cable's six-pin plug into the socket.
- **Check:** The plug holds when you pull lightly.
- **If not:** If it does not fit, do as in step 7.12.

### Step 16.3 · Push the air tube into the pick head's fitting and its clip

- **Parts:** 1 × air tube (S-011, 2.1 m cut from the roll)
- **Tools:** scissors, steel ruler, fine marker
- **Picture:** required (from the front right: the tube out of the fitting to the right, in one free bow up and to the rear, into the clip on top of the guide, and on over the beam; the two wires on the clip's side toward the beam; the mark at the clip's front end) — `img/A-16.3.png`, not rendered yet
- **Way round:** Turn the lift up by its coupler until your hand fits under the head. Cut both ends of the tube square, and make sure that they are still round. If B-002 chose the silicone link, do the four steps before step 16.1 in place of this one. Mark the tube 53 mm from one end, and push that end into the fitting at the head's right side until it stops. The clip is the open channel on top of the guide, at the head's right rear corner. Its floor slopes down at the front end, toward the fitting, and the tube follows it. The tube goes there in one free bow, to the right, up and to the rear, and on past the clip to the left over the beam. **A bow that is too short holds the plunger up, so its length is set by feel.** You do not see the plunger hang at the top: it comes down, but stops a fraction of a millimetre too high. The sign is this: pull it down by a peel post, lightly, and let go; if it springs up again, the bow holds it. Lay the tube on top of the clip with the mark at the clip's front end, and hold it there with a fingertip. Draw it back a little at a time, and pull the post after each time, until the plunger just begins to spring up. From there, give 0.5 mm back, and do not leave this out: a shorter bow also bends more tightly than the tube's maker allows. The mark should now stand within about a millimetre of the clip's front end `[derived from assumed: 40.0 mm of free bow by calculation, findings T-0600 and T-0605; settled by B-002]`. Keep the two wires of `W13` on the side toward the beam.
- **Do:** With the bow set, press the tube from above into the clip until it lies on the channel's floor.
- **Check:** Push the cup up as far as it goes and let it go, five times. Each time the plunger falls by itself, with no help, until it rests in the cage: a light pull down on a peel post brings it no lower, and it does not spring up when you let go. The bow touches neither the cage nor the belt and has no kink. Pull lightly at the fitting and behind the clip: the tube does not slide.
- **If not:** If the plunger springs up after the pull, or stays higher still, the bow is too short: lift the tube out of the clip, give it 0.5 mm more and press it in again. Give no more than it needs, because a longer bow presses the cup harder onto the cards. If the tube comes out of the fitting, press the fitting's collar in, pull the tube out, cut its end square, mark it again and push it in further. If it does not stay in the clip, clean strings of plastic out of the channel; if that does not help, print a new mount plate `[assumed remedy; no clip has been printed; settled by B-002]`.

### Step 16.4 · Press the lift's cables and the tube into the small chain

- **Parts:** none
- **Tools:** steel ruler, calipers
- **Picture:** required (the chain's outer side with the slits; the tube at one side, the ten wires beside it; what hangs out at the lift end) — `img/A-16.4.png`, not rendered yet
- **Way round:** The chain starts at the thin tongue at the right of the reach motor, its mouth down. Leave this much free above that end: 530 mm of the tube, measured from the head's fitting, and 570 mm of `W13`, from its switch; 400 mm of `W11` and `W12`, from their switches; 90 mm of `W05`, from its motor, round behind it. The tube goes in first, the ten wires after it, side by side and not twisted.
- **Do:** From the chain's lift end on, press the tube and each wire through the slits into all 13 links.
- **Check:** Every link holds one tube and ten wires. Bend the chain: the wires slide in it. The tube, `W11`, `W12` and `W13` hang out at the lift end in one bunch, `W05` beside them.
- **If not:** If the wires jam, measure one wire of `W05`: up to about 1.5 mm across, all ten fit. `OPEN`: how one wire is left out if they are thicker → `elec` (ICD-02 section 4 names which one)

### Step 16.5 · Tie the small chain's lift end to the tongue

- **Parts:** 2 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** required (the chain's end link on the right of the tongue, its mouth down, two ties in the tongue's notches, the bend to the right) — `img/A-16.5.png`, not rendered yet
- **Way round:** Turn the lift up by its coupler until your hand fits under the reach motor's mount. The chain stands at the tongue's right, its mouth down and level with the tongue's lower end. From there it goes up, bends to the right and comes down again. The ties' heads sit at the front.
- **Do:** Round the tongue and the chain's end link, pull one tie tight in each of the two pairs of notches.
- **Check:** The end link does not slide or turn on the tongue. `W05` goes back under the tongue and round behind its motor, and is not tight. Cut the ties' tails off.
- **If not:** If the chain bends to the left, it is on back to front: cut the ties and turn it round.

**The loop on the beam.** The tube and `W13` are not tied to the beam: they lie on top of it in one long loop, which rolls along as the head moves. Lay it
before you close the ties of the next two steps, with the head pushed to the front end of the beam:

- From the clip the tube goes round to the left onto the beam, and forward along its **right** side. This side moves with the head.
- Just behind the beam's front tip it turns round to the left in one round bend, about 25 mm across, and comes back along the **left** side. This side
  lies still. The bend ends about a millimetre behind the tip, and never stands out over it.
- Behind the head it crosses to the right, between the beam's two screws, and leaves the beam over its right edge, onto the post of step 16.7.
- `W13` lies along the tube on the outside of the loop, its two wires one above the other: no higher than the tube. At about five places along the
  loop, wrap one turn of tape round tube and wires, not tight, its ends meeting beside the wires. On top of the tube there is no room for a second turn.

`[derived from assumed: cad/parts/_head_tube.py for the loop's way; that it rolls without being held down, and the tape's places, are guesses; settled by the first build]`

### Step 16.6 · Tie the tube and six wires to the tab of the reach motor's mount

- **Parts:** 1 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** required (from the front right: the tube and the wires out of the chain's mouth, round to the front, up in front of the chain, and to the left over the tab; the tie in the tab's two nicks) — `img/A-16.6.png`, not rendered yet
- **Way round:** The tab is the short ledge at the front right of the mount's plate, in front of the chain. The tube, `W11`, `W12` and `W13` come down out of the chain, make a round bend to the right and forward, go up **in front of** the chain, and turn left over the tab and the plate. Never lead them up behind the motor: the top guide rail comes there. All of them are already fixed at their other ends, so lay them along their way first: the tube and `W13` over the post and in their loop on the beam, as said above; `W11` and `W12` over the post and behind the beam's rear end, as in steps 16.7 and 16.8. Push what is over back into the chain. Push the tie's end down between tab and chain, forward under the tab and up at its front, its head on top.
- **Do:** Round the tab, the tube and the six wires, pull the tie tight in the tab's two nicks.
- **Check:** The tube makes round bends under the chain and up to the tab, with no kink. In front of the tab nothing stands out but the flat strap in its nick. Cut the tail off.
- **If not:** If the head sits at the front, turn the tie until it is on top: the bins stand 2 mm in front of the tab. If the tube kinks, push a little more of it back out of the chain.

### Step 16.7 · Tie the tube and six wires to the post between the belt's strands

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** required (from above: from the tab to the left, over the belt's front strand, across the post; the tube and `W13` on between the beam's two screws to its left side, forward, round behind the tip and back along the right side into the clip; the other four wires behind the beam's end) — `img/A-16.7.png`, not rendered yet
- **Way round:** The post stands between the belt's two strands, right of the beam, and holds the open tie of step 14.2. From the tab, the tube and the wires go left and up over the belt's front strand onto the post: side by side, the wires two high beside the tube, no higher than the tube. The tube and `W13` go on onto the beam, between its two screws and into their loop. With the head at the front end, look once more that the loop's bend stands just behind the beam's tip, and that the tape of the loop is on, before you pull.
- **Do:** On top of the post, close the tie over the tube and the wires and pull it tight.
- **Check:** The tie's head sits beside the cables, above the belt, not on top of them. Push the head slowly to the back and to the front: the loop rolls along on the beam, hangs over neither its tip nor its sides, touches neither the belt nor a screw's head, and nothing pulls tight. With the head at the front and again at the back, push the cup up and let it go: the plunger still falls by itself, all the way, and does not spring up after a light pull at a peel post, as in step 16.3. Cut the tail off.
- **If not:** If the loop pulls tight, cut this tie and the one at the tab, and give it more from the chain. If it stands out over the beam's tip, do the same and push some back. If the plunger no longer comes down all the way, the tube has moved in the clip: set the bow again as in step 16.3. A new tie goes through the post's window from the front, with the belt pressed aside by a fingertip. If the cables lie on the belt, they hang between tab and post: pull them straight.

### Step 16.8 · Tie the home switches' four wires to the root block's corner

- **Parts:** 1 × cable tie (S-076), polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** required (from the rear left: the four wires behind the beam's end, over the left-hand column and down onto the block's corner; the tie through the slanted slot, its head at the left) — `img/A-16.8.png`, not rendered yet
- **Way round:** From the post, `W11` and `W12` go left behind the beam's rear end, over the left-hand column, and down its left side onto the block's top corner. A narrow slanted slot goes through that corner, from the block's left face up to its top. Push the tie's end up through it from the left, and bring it back over the wires. The head stays at the left. From the corner, one wire of `W12` goes to the back end of its switch. The other three wires go forward along the foot of the ear, on its left side and below its screws: the second of `W12` round the ear's front end, and both of `W11` on round the left end of the thin wall to their switch. Leave each switch a short bow, so that it can still slide 3 mm.
- **Do:** Over the four wires at the block's corner, pull the tie tight.
- **Check:** The four wires lie flat on the corner and touch neither the belt nor the lift screw. The beam's end does not pinch them. Beside the ear no wire lies over a screw's head, and none hangs below the block. The switch of `W12` still slides to the top of its slots: push it down again. Cut the tail off, and wrap one turn of tape round the three wires beside the ear.
- **If not:** If the tie does not go through, clean strings of plastic out of the slot. If a wire lies under the beam's end, lift it out: it goes behind the end, not under it. If a wire covers a screw's head, press the three into a bundle, two below and one above.

### Step 16.9 · Tie the small chain's other end to the mast loop's foot

- **Parts:** 2 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** required (the end link on the right of the foot's plate, two ties through the two upper windows, their heads left of the plate) — `img/A-16.9.png`, not rendered yet
- **Way round:** The end link stands against the plate's right side, its mouth down, its upper joint level with the plate's top edge. Each tie goes round the link, through one of the two upper windows behind it and over a notch in the plate's front edge. The heads must sit at the plate's left: at the right, they would meet the end cap.
- **Do:** Round the foot's plate and the chain's end link, pull one tie tight through each of the two upper windows.
- **Check:** The chain stands upright as a narrow arch and does not lean to the front or back. No tie's head shows at its right. Cut the tails off.
- **If not:** If the arch leans, the end link is not flat on the plate: cut the ties and tie it again.

### Step 16.10 · Tie the cables behind the mast loop's foot and behind the track motor

- **Parts:** 1 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** required (from the rear left: out of the chain's lower mouth, back past the foot's plate, to the left behind the web and down behind its tab; the three ties, their heads at the left) — `img/A-16.10.png`, not rendered yet
- **Way round:** Take the coils of step 7.12 off the loop arm, and the tape off the ties on the motor. From the chain's lower mouth the tube and the ten wires go straight back along the right side of the foot's plate, over the switch, left, and down behind the web's tab, left of the switch. First comes the new tie: from the left under the plate's lower edge, up round the cables, and back to the left through the low window. Its head stays at the left. The other two hang open round the tab since step 3.6, about 10 and 25 mm below the base's rim: each end comes out at the back, goes round the cables and into its head at the left. The wires of `W14` come from the switch into the bundle between those two, so the lower one holds them too.
- **Do:** From the foot down, close the three ties over the cables one after the other and pull them tight.
- **Check:** The cables stand flat against the back of the tab, and none touches the switch's lugs or its lever. The switch still clicks. No tie's head shows at the right of the foot or behind the cables. Cut the tails off.
- **If not:** If you do not reach a tie, pull its end up with a bent wire. If a cable touches the lever, it runs too far right: cut the upper tie and lay it again.

**First build:** write down whether your hand reached the ties: it is one row of the table in reading 2.2 of B-007.

### Step 16.11 · Tie the cables down on the loop arm's foot

- **Parts:** none
- **Tools:** scissors
- **Picture:** required (from above: the bundle from behind the track motor forward along the right side of the arm's foot into the slot, the two ties, their heads on the foot) — `img/A-16.11.png`, not rendered yet
- **Way round:** Turn the lift up until your hand fits under the reach motor. From the tab behind the motor the cables go left, and forward along the right side of the arm's foot into the slot between arm and track motor. The wires go to the bottom, the tube on top. The two ties hang open there since step 7.10: each comes up on the motor's side, goes over the cables and into its head on the foot.
- **Do:** Over the tube and the twelve wires, close both ties and pull them tight.
- **Check:** The tube stands about its own thickness above the top of the arm's foot, and is not squeezed flat. Turn the lift down to its lowest by the coupler: the reach motor stops clear above the tube and both ties. Cut the tails off.
- **If not:** If the reach motor touches, a wire lies on top of the tube or a tie is loose: cut that tie, press the wires to the bottom and tie them again with a new one, down through the slot in the foot and out at its right edge.

### Step 16.12 · Lay the cables over the rail and tie them to the loop arm

- **Parts:** 4 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** required (seen from above: out of the slot beside the loop arm, over the rail, down at the front; where `W03` and `W04` come in) — `img/A-16.12.png`, not rendered yet
- **Way round:** The tube and the wires come forward out of the slot, go up behind the rail and forward **over** it along the arm's right side, and down at the arm's front. `W04` comes in at the front of the slot, from the left under the cart's rear wheels; `W03` comes in from the front of its motor. Lay the wires over the rail flat, two high at most. Hook two ties together for each strap.
- **Do:** Lay the cables along this way, and strap them once to the arm's top beam and once to its front leg.
- **Check:** Over the rail nothing stands higher than the bases' rim. No cable lies under the rail.
- **If not:** If a strap's head stands above the arm, turn it to the arm's side: a bin comes over it later. If a cable stands higher than the rim, two wires lie across each other: lay them flat.

**Chapter check.** Follow the tube from the head to the loop arm: it sits in the clip at the head, lies in its loop on the beam, and is tied at the post, at the tab, at both ends of the small chain, behind the
foot, twice behind the track motor, twice on the arm's foot and twice on the arm. Pull lightly between each two ties: nothing slides. Turn the lift up
and down once by hand: the cables in front of the small chain ride with it and rub on nothing.

## 17. The large cable chain; the cart's cables at the board; the run by hand
<!-- source: ICD-02 sections 2, 4 and 8 (the track loop, W03 to W05, W11 to W14); ADR-0019 decisions 2, 3 and 5; findings T-0423, T-0424 (the order), T-0422, T-0445 (what is left at the ends of the travel); cad/parts/_loops.py, loop_arm.py, bin_shell.py LOOP_TIES; the spare length's coil: finding T-0456, bin_shell.py COIL_SADDLES, COIL_TIE, coil_box() -->

Parts for this chapter: 18 cable ties. Tools: small flat screwdriver, wire stripper, multimeter, scissors, polyimide tape, 600 mm of printer filament.

The large chain is filled before it goes into the bases, because under the decks nobody reaches its crossbars.

The adapter stays unplugged. **Never plug a motor in or out while the board has power: it can destroy the board.**

### Step 17.1 · Push the cart to the right-hand end

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Way round:** One hand low on the mast. Keep the loose cables in front of the rail and out of the wheels.
- **Do:** Roll the cart to the right until its mast stands just past the middle of the third bin base.
- **Check:** The loop arm stands in the third bin base, and the cart does not touch the end cap base. Between the decks and the rail a long gap about 25 mm wide is open from above.
- **If not:** If the cart stops, look for a cable on the rail.

### Step 17.2 · Lay all the cables and the tube into the large chain

- **Parts:** none
- **Tools:** small flat screwdriver
- **Picture:** required (the chain lying on the rail, crossbars up and open, its right end at the loop arm) — `img/A-17.2.png`, not rendered yet
- **Way round:** Lay the chain on the rail, to the left of the cart, its outer side up and its right end at the loop arm. Lever every crossbar open. From the arm, each cable makes a round bend to the left into the chain. Leave a hand's width of all of them free at the arm. The tube lies at one side, the wires side by side, not twisted.
- **Do:** Into the open chain, lay the three motor cables, the four pairs and the tube, and press every crossbar shut.
- **Check:** All 30 crossbars are shut. Every cable slides a little when you pull it. At the left end the three plugs, eight wire ends and the tube hang out.
- **If not:** If a crossbar does not shut, a wire lies on its edge. `OPEN`: which way your chain's crossbars open; the maker's pages that were read do not say → `bom`

### Step 17.3 · Tie the chain's right end under the loop arm

- **Parts:** 4 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** required (the chain on its side on the floor under the arm's sole, two straps round both, through the two windows in the leg) — `img/A-17.3.png`, not rendered yet
- **Way round:** First lay two straps, of two hooked ties each, across the floor under the arm's front leg, their ends up at the front and at the back. Turn the chain on its side, crossbars to the back, so that it bends toward the front. Lower it into the gap in front of the rail and push its right end under the arm, over the straps, until it stands out 1 mm at the arm's right. Pull the hand's width of slack back through the chain, until each cable makes one round bend at the arm. The straps' heads sit at the front.
- **Do:** Through the two windows in the arm's leg, close each strap round the chain's end and the arm's sole and pull tight.
- **Check:** The chain's end does not move under the sole. The rest lies flat on the floor in one straight line in front of the rail. Cut the tails off, and roll the cart a little: the chain follows.
- **If not:** If a strap rubs on a holder of the rail, its head is at the back: turn it to the front. If the chain does not go under the sole, a cable lies under it.

### Step 17.4 · Push the chain's left end round and under both decks

- **Parts:** none
- **Tools:** 600 mm of printer filament, scissors, polyimide tape
- **Picture:** required (from above: the filament from the right end of the board deck through the two loops, under both decks to the lift tower base; the chain's end turning there toward the front) — `img/A-17.4.png`, not rendered yet
- **Way round:** Push the filament in at the board deck's right end, through both loops of ties and on under both decks into the lift tower base. Tape the cables' free ends to it one behind the other, as a thin tail: plugs first, the tube, and the four pairs along them where they end. Pull this tail back with one hand while the other turns the chain's end in the lift tower base toward the front and into the low opening under the Pi deck. Roll the cart left a hand's width at a time.
- **Warning:** Do not bend the chain tighter than it goes by itself. Roll the cart into the lift tower base slowly, and stop when it touches the home switch's lever.
- **Do:** Push the chain's end after its cables under both decks, until it stands in the two loops of ties.
- **Check:** At the board deck's right end you see the chain's mouth, with the plugs, the eight wire ends and the tube in front of it. In the lift tower base the chain lies flat in one round bend.
- **If not:** If the chain stops half way, its end has caught at the wall between two bases: press it to the front with the ruler from behind the deck. If the tail comes off, start it again with the filament.

### Step 17.5 · Tie the chain's end up under the board deck

- **Parts:** none
- **Tools:** scissors
- **Picture:** required (from above: the two loops pulled tight through the deck's four small slots, heads on top; the chain's mouth level with the deck's right edge) — `img/A-17.5.png`, not rendered yet
- **Way round:** The chain's end is right when its mouth is 1 mm short of the deck's right-hand edge. Push the deck down with a fingertip beside the slots while you pull.
- **Do:** On top of the board deck, pull both loops tight, one after the other, and cut their tails off.
- **Check:** The chain's end does not move when you pull at the cables. The tube turns to the front in a round bend, clear of the wall at its right. Take the tape off the cables' ends.
- **If not:** If the tube kinks, the chain stands too far right: cut both loops, push it back, and hang new ones through the slots with tweezers or a bent wire.

### Step 17.6 · Join the four switch pairs to their leads

- **Parts:** none
- **Tools:** wire stripper, multimeter
- **Picture:** none needed
- **Way round:** Label to label: `W11`, `W12`, `W13` and `W14`. First make sure that all eight ends are bare for 11 mm: strip those that are not yet. Within a pair, either wire goes into either connector.
- **Do:** Into the two open holes at each of the four leads, push the two ends of its pair and press the levers down.
- **Check:** Lift each lead's plug out of its socket, and hold the meter on its contacts. `W11` and `W12`: it beeps, and stops while you press the switch. `Z-PROBE`: contacts 1 and 2 beep until the cup is pushed up, 3 and 5 until the lever behind the track motor is pressed `[derived: ICD-02 section 8, W13 and W14]`. Push the plugs back in.
- **If not:** If a pair never beeps, look at both lever connectors. If the wrong switch stops the beep, two pairs are swapped: read the labels again.

### Step 17.7 · Tie the wires on both sides of the eight connectors

- **Parts:** 8 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** none needed
- **Way round:** As in step 6.12: two connectors and two ties for each pair, snug and not tight.
- **Do:** On each side of each pair's two connectors, tie the two wires together within 30 mm of the levers.
- **Check:** Pull at the pair on the chain's side: the tie moves, and the wires in the connectors do not.
- **If not:** If a wire slides through its tie, pull the tie one notch tighter.

### Step 17.8 · Plug the three motor cables into the board

- **Parts:** none
- **Tools:** none
- **Picture:** required (the board from above: the sockets `XM`, `YM` and `ZM`, by the names printed beside them) — `img/A-17.8.png`, not rendered yet
- **Way round:** `W03 XM` goes into the socket printed `XM`, `W05 YM` into `YM`, and `W04 ZAM` into the one printed `ZM`: the board leaves the A out `[verified: the maker's silk-screen drawing, 2026-12-24, in ICD-02 section 8]`. Each plug goes in one way only.
- **Warning:** Look first that the adapter is unplugged and the board's red light is off.
- **Do:** On the board, push each motor cable's four-pin plug into its socket: `XM`, `YM` or `ZM`.
- **Check:** Read label and print aloud for all three: only the lift's differ, `ZAM` and `ZM`. The board's other motor sockets stay empty.
- **If not:** If a plug does not go in, turn it round. Do not force it.

### Step 17.9 · Push the air tube into the tee

- **Parts:** none
- **Tools:** scissors
- **Picture:** required (the tube from the chain's mouth round to the right-hand opening of the tee on the board deck) — `img/A-17.9.png`, not rendered yet
- **Way round:** The tube goes into the tee's right-hand opening, the one toward the chain. The left one, toward the valve, and the one on top stay free for the other two tubes. Shorten the tube until it reaches the tee in one round bend, and cut the end square.
- **Do:** On the board deck, push the tube's free end into the tee until it stops.
- **Check:** Pull lightly: the tube holds. It has no kink between the chain and the tee.
- **If not:** If it comes out, press the tee's collar in, pull the tube out, cut its end square again and push it in further.

### Step 17.10 · Tie the motor cables' spare length to its three saddles

- **Parts:** 6 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** required (the board deck from above: the flat coil standing on edge on the three saddles, behind the control board and in front of the valve and the tee, two hooked ties round it at each saddle; beside it one saddle cut open, with the tie's curved way from hole to hole) — `img/A-17.10.png`, not rendered yet
- **Way round:** The three saddles stand along the front edge of the board deck, right behind the control board. A curved way joins the two holes in the top of each. First push one tie into each saddle from above, tail first and teeth inward: down the front hole and up at the rear one. Leave its head standing about 30 mm above the front hole, so that it does not lie under the coil. About 900 mm of `W03`, 700 mm of `W04` and 350 mm of `W05` are over. Wind all three together into one long, flat coil, 11 cm long, 12 mm thick and about 24 mm high: nine or ten turns in all `[derived from assumed: a wire of the cable is 1.5 mm thick; settled by B-002]`. It stands on its long edge, between the two ends of each tie. If the air tube lies across a saddle, lift it: the coil goes under it. One tie is too short to close: hook a second one into it over the coil, tail into head at both joints. Cut the tails off when all three saddles are tied.
- **Do:** On the three saddles, stand the coil and close two hooked ties round it at each, snug and not tight.
- **Check:** The coil does not slide on any saddle. It touches neither the control board nor the valve and the tee, and the coil and the ties' heads stay clearly below the bases' rim, 5 mm or more. All three plugs still sit in their sockets, with a loose bend behind each. Nothing hangs behind the deck or lies in the lane along the front walls.
- **If not:** If a tie does not come up at the rear hole, curve its tip round your fingertip first and push it in again. If the coil stands too high or touches the board, wind it again, tighter and the full 11 cm long.

### Step 17.11 · Run the cart from one end to the other by hand

- **Parts:** none
- **Tools:** none
- **Picture:** required (the large chain at both ends of the travel) — `img/A-17.11.png`, not rendered yet
- **Way round:** Turn the lift to the middle first. One hand low on the mast. At the right, stop before the switch behind the motor touches the end cap base. At the left, stop when the home switch clicks.
- **Do:** Roll the cart slowly to the right-hand end and back into the lift tower base, and watch the large chain.
- **Check:** At both ends of the travel, look at both ends of the chain: no tie has slid, no tube is kinked, no cable is tight. The chain rolls flat on the floor, in front of the rail. At the right almost no straight chain is left at the board deck: that is meant.
- **If not:** If the cart goes hard near the right-hand end, count the links: there must be 30. If the chain climbs or rubs on the rail's holders, its end under the arm is not straight: do step 17.3 again. If a cable pulls tight at a mouth, it was laid too short: open the chain and give it more.

### Step 17.12 · Turn the lift from the bottom to the top by hand

- **Parts:** none
- **Tools:** none
- **Picture:** required (the small chain and the cables in front of it, with the lift at the bottom and at the top) — `img/A-17.12.png`, not rendered yet
- **Way round:** Turn the coupler between two fingers, as in step 15.6. Do it with the head at the front, and once more with the head at the back.
- **Do:** With the coupler, turn the lift down to its lowest and up to its top, and watch the small chain.
- **Check:** At the bottom: the tube under the tongue bends round and stays clear of the track motor's top, and the reach motor stops clear above the cables on the loop arm's foot. At the top: the arch still stands, with about 2 mm of straight chain at each end. At both: no tie has slid, no wire is tight at the beam's rear end, and neither the arch nor the cables in front of it rub on anything.
- **If not:** If the reach motor touches a cable, turn the lift up at once and do step 16.11 again. If the arch pulls straight before the top, count the links: there must be 13. If it leans or rubs, do step 16.9 again. If a wire is tight at the beam, cut the ties at the tab and the post, push more of it back through the chain, and do steps 16.6 and 16.7 again.

**Chapter check.** Look at all four ends of the two chains: each has two ties, and none slides. In the large chain no crossbar stands open.
From above you see the large chain as one flat loop: along the front of the rail, round in the lift tower base, and under both decks. No cable lies
under the rail, on a wheel or on the toothed strip. Every switch pair and every motor cable is at the socket its label names, and only the leads of the valve and the
regulator still have open connectors. Roll the cart into the lift tower base and leave it there. The adapter is still unplugged.

## 18. Home switch, screen and lift tower segment
<!-- source: the home switch: findings T-0373 ("Setting it"), T-0379, T-0380, ICD-01 section 6; the screen: cad/parts/screen_frame.py (frame, slot, screws, cable_path()), findings T-0144, T-0197, ICD-02 sections 3, 5 and 8 (W18, W19); the power lead's way and its jumper wires: screen_lead() in lanes/elec/scripts/cable_runs.py, finding T-0618; its sockets: https://www.raspberrypi.com/quickstart/raspberry-pi-touch-display-2-5-and-7/, read 2027-01-01; the order: finding T-0613 -->

Parts for this chapter: 1 screen, 1 power lead and 4 screws M2.5 from the screen's box, 1 screen frame, 1 long flat cable, 2 jumper wires of 300 mm with a pin at one end, 4 screws M3 × 8,
1 lift tower segment, polyimide tape. Tools: 1.5 mm hex key, card strip, paper strip, steel ruler, small Phillips screwdriver, Torx screwdriver, scissors, a soft cloth.

The lift tower gets its first segment before any bin stands. Until then the home switch is in reach from above, and so is the Pi, where the
screen's cable and its power lead end. Both adapters and the Pi's supply stay unplugged for the whole chapter.

**Set the home switch first,** in the next two steps: once the lift tower segment stands, you can hardly reach it. When the
machine looks for home, the left edge of the cart plate pushes the lever until the switch clicks. One card's thickness later it
meets the **nib**, the right-hand edge of the small plate behind the lever, and pushes that instead of the lever.

If the switch is set wrong, this is what you get later:

- **Too far left:** the cart meets the nib before the switch clicks. It bends the legs over, runs up against the stop post and
  strains there, and the app says that the retriever did not reach home.
- **Too far right:** nothing shows at first. Each time, the cart pushes the lever further than the switch is made for, and
  that can break it. Only the check in step 18.2 finds this.

Nobody has tried these two steps on a printed machine yet. The figures behind them, and where they come from, are at the
start of chapter 3.

### Step 18.1 · Slide the home switch until it clicks against the cart

- **Parts:** none
- **Tools:** 1.5 mm hex key, card strip
- **Picture:** required (seen from the front left: the card strip upright between the cart plate's edge and the nib, behind the lever and not touching it) — `img/A-18.1.png`, not rendered yet
- **Way round:** Start with the switch at the left end of its slots; loosen its screws if it does not slide. Stand the card strip upright between the cart plate's left edge and the nib. Keep it behind the lever: a strip that also covers the lever sets the switch wrong.
- **Warning:** Push the cart with one finger, just until the strip is held. Never push it hard to the left: the legs bend and can break, and the stop post is not there to be pushed against.
- **Do:** With the cart pushed lightly left so that it nips the card strip against the nib, slide the switch right until it clicks.
- **Check:** The strip is still held, and you stopped at the click. Pull the cart back a little: the switch clicks again as the lever lets go.
- **If not:** If you went past the click, slide the switch well back to the left and come again. If you cannot hear it, pull the plug `W10 XSTOP` out of the board and hold a multimeter that beeps on its two contacts: the beep stops at the click. Put both back afterward. If it never clicks, look whether the strip stands in front of the lever.

### Step 18.2 · Tighten the home switch's two screws

- **Parts:** none
- **Tools:** 1.5 mm hex key, card strip, paper strip
- **Picture:** none needed
- **Way round:** Hold the small plate, not the switch. For the check, put the strips where the card strip stood in step 18.1, behind the lever, and push the cart just as lightly.
- **Do:** From the front, tighten both screws a little at a time, one after the other.
- **Check:** With only the paper strip, folded once, between cart and nib, the switch clicks. With the card strip and one layer of paper together, it does not click.
- **If not:** The switch moved as it was tightened. If the folded paper gives no click, it stands too far left; if card and paper together click, too far right. Loosen both screws and do step 18.1 again; a few tries are normal.

**Now the screen.** It is screwed into its frame at the bench, and the frame to the front of the lift tower segment. Its flat cable and its
power lead go through a slot at the left, down inside the segment and across to the Pi. The box holds two short flat cables too: they do
not reach the Pi. Use the long one from the parts list (S-056).

The cable's way is 386 mm long, and the cable 457 mm `[derived from assumed: cable_length() in cad/parts/screen_frame.py; where the socket sits on the screen's back is not published; settled by B-001]`.
How the screen fits its frame, and the frame the segment, is the drawing's `[assumed: 0.3 mm round the screen, holes of 2.6 mm for the frame's screws; settled by the first build]`.

The power lead goes the same way and a little further, to the Pi's back row of pins: up to 460 mm, with room for its plug to sit at either side
of the screen's back `[derived from assumed: screen_lead() in lanes/elec/scripts/cable_runs.py; where the small socket sits is not published; settled by B-001]`. Its maker does not say how long it is. Two jumper wires from
the parts list (S-094) make it longer, without solder; you leave them out if yours turns out long enough.

### Step 18.3 · Plug the long flat cable and the power lead into the screen

- **Parts:** 1 × screen (S-043), 1 × flat cable of 457 mm (S-056), 1 × power lead from the screen's box (S-043)
- **Tools:** soft cloth
- **Picture:** required (the screen's back: the flat cable in its socket, bare contacts up, and the small plug in the socket marked J1) — `img/A-18.3.png`, not rendered yet
- **Way round:** Lay the screen on the cloth, glass down. Slide the clip of the wide, flat socket outward a little at both sides. The cable's bare contacts face up, away from the screen `[verified: https://www.raspberrypi.com/quickstart/raspberry-pi-touch-display-2-5-and-7/, 2027-01-01]`. Both ends of the cable are alike in width. Slide the clip back once the cable is in. The power lead has a small plug at one end and a plug for three pins at the other: the small one belongs in the screen.
- **Warning:** Touch something earthed first, as in chapter 4. The clip is thin: move it with two fingernails, never with a tool.
- **Do:** On the screen's back, push one end of the cable into the open flat socket and the lead's small plug into the socket marked `J1`.
- **Check:** The cable sits straight, its clip is closed, and the small plug is fully in. Neither comes out when you pull lightly.
- **If not:** If the cable sits askew or comes out, open the clip, take the cable out and push it in again. If the small plug does not go in, turn it over: it fits one way only. Do not force it.

### Step 18.4 · Join two jumper wires to the power lead

- **Parts:** 2 × jumper wire of 300 mm with a pin at one end and a socket at the other (S-094), polyimide tape (S-085)
- **Tools:** steel ruler, scissors
- **Picture:** required (the lead's three-pin plug with the pins of two jumper wires in its outer holes, red to red and black to black, the middle hole empty; the same joint with tape round it) — `img/A-18.4.png`, not rendered yet
- **Way round:** Measure the lead first. If it is 460 mm or longer, leave the jumper wires out and go on. Otherwise pull a red and a black wire off the strip of ten `[assumed: the strip has both; the seller says only "ten rainbow colors"; settled by B-001]`. The red wire's pin goes into the hole where the lead's red wire ends, the black one's where its black wire ends. The hole between them stays empty.
- **Warning:** Red and black must not change places here: that can destroy the screen.
- **Do:** Push the two wires' pins into the lead's three-pin plug as far as they go, and wrap tape tightly round plug and pins.
- **Check:** Red runs on into red and black into black. No metal shows at the joint, and it holds when you pull lightly.
- **If not:** If your strip lacks one of the colours, take any other and mark the wire on the red side with a label at both ends. If the lead is shorter than 175 mm, join a second pair to the first in the same way, pins into sockets, with tape round each joint.

### Step 18.5 · Lower the frame over the back of the screen

- **Parts:** 1 × screen frame (`screen_frame`, P- not allocated)
- **Tools:** none
- **Picture:** required (the screen glass down, its flat cable folded toward the slot; the frame above it, open side down, the end with the two side flanges toward you) — `img/A-18.5.png`, not rendered yet
- **Way round:** The screen stays glass down. Turn it so that its lower edge is toward you. The frame comes from above, open side down, the end with the two side flanges toward you too. The slot is then to the right of the middle. Lead the cable flat over the screen's back to that place. Where it has to turn, fold it over at 45 degrees, once, and press the fold flat.
- **Warning:** Never open a fold again: that can break the cable inside. Keep folds clear of the cable's stiff ends.
- **Do:** With the cable and the lead led up through the slot, lower the frame over the screen onto its four stand-offs.
- **Check:** All round, the glass is level with the frame's front edge. Cable and lead come out of the slot and still move in it. Nothing is pinched under the frame.
- **If not:** If the frame does not go down, look for the cable or the lead between a stand-off and the frame. `OPEN`: which edge of the screen is the lower one. The frame is drawn for the flat cable's socket in the lower half → B-001 step 18

### Step 18.6 · Screw the screen to its frame

- **Parts:** 4 × screw M2.5 from the screen's box (S-043)
- **Tools:** small Phillips screwdriver, steel ruler
- **Picture:** required (the frame's back with the four round hollows, a screw in each, and the slot with cable and lead) — `img/A-18.6.png`, not rendered yet
- **Way round:** The four holes are in round hollows in the frame's back. The heads sink into them. The box has eight of these screws; four are left over.
- **Warning:** Stop as soon as a head touches: a screw driven further pulls at the screen's board.
- **Do:** From the frame's back, turn the four screws into the screen's stand-offs, a little at a time and crosswise.
- **Check:** Every head lies below the frame's back: the ruler's edge, laid across it, touches none. The screen does not move in the frame.
- **If not:** If a head stands out, look whether the screen lies level in the frame. `OPEN`: whether the four stand-offs stand where the frame has its holes; the maker gives their places only in a drawing that has not been read → `cad` (proposed in finding T-0144)

### Step 18.7 · Screw the frame to the lift tower segment

- **Parts:** 1 × lift tower segment (`bin_tower`, P- not allocated), 4 × thread-forming screw M3 × 8 (F-006)
- **Tools:** Torx screwdriver that fits the screws
- **Picture:** required (the segment on its back wall, its front up; the frame on it, flanges toward the grooved edge; cable and lead going down into the slot) — `img/A-18.7.png`, not rendered yet
- **Way round:** Lay the segment on its back wall, so that the wall with the slot and four small holes is up. Turn its grooved edge toward you: that is the lower one. The frame lies on that wall with the glass up, its flanges toward you too. Its other end reaches about 60 mm past the segment's edge with the tongues. Lead the cable and the lead down through the segment's slot first.
- **Warning:** The screws cut their thread in a wall 3 mm thick. Stop when the head touches: one turn more strips it.
- **Do:** Through the four holes in the frame's flanges, drive one screw each into the segment's front wall.
- **Check:** The frame lies flat on the segment and does not rock. Inside the segment no screw tip stands out of the wall. The cable and the lead still move in the slot.
- **If not:** If the frame rocks, look for a screw head in step 18.6 that stands out, or for the cable under the frame. If a tip stands out, the flange has not met the wall: back that screw out, press the frame down and drive it again.

### Step 18.8 · Stand the lift tower segment on the lift tower base

- **Parts:** none
- **Tools:** none
- **Picture:** required (which edge is up; open side toward the Pi base; the screen's cable and lead hanging down inside) — `img/A-18.8.png`, not rendered yet
- **Way round:** Open side toward the Pi base, grooved edge down, the screen on the front. Let the screen's flat cable and its power lead hang down inside. First peel the sensor off the base's outer wall, and lead it and its wires T up through the inside of the segment. Peel the three tray pairs `W21` to `W23` off the base's front wall, and lead them up inside too, in the front corner next to the Pi base.
- **Do:** On the lift tower base, stand the lift tower segment so its grooves drop over the tongues on the base's three walls.
- **Check:** Tongues show along the segment's top edge. Its front wall is flush with the front of the base, and its outer wall is flush with the outside of the base. The sensor hangs over the segment's top edge, the ends of the three tray pairs stand about 60 mm above it, and neither a wire nor the screen's cable lies under the segment.
- **If not:** If the top edge shows grooves instead of tongues, the segment is upside down. Turn it over. If a tray pair is short, look for a loop of it on the floor of the Pi base or the lift tower base.

### Step 18.9 · Lead the flat cable and the power lead across to the Pi

- **Parts:** none
- **Tools:** none
- **Picture:** required (from the right, over the open Pi base: cable and lead down the inside of the segment's front wall, back across the lift tower base, folded to the right and through the window to the Pi) — `img/A-18.9.png`, not rendered yet
- **Way round:** Work from the right, over the open Pi base. Inside the segment both come down against the front wall, 20 to 40 mm from the outer wall: further right a carried card passes. In the base they turn to the back, about 20 mm below its top edge, and turn right at the window high in the wall to the Pi base. Before you press that one fold flat, hold the cable's end to the socket marked `DISPLAY`, at the Pi's left end. Its bare contacts must face right, toward the USB sockets.
- **Warning:** Nothing may lie on the track rail or on the floor in front of it: the cart runs there.
- **Do:** Through the window between the lift tower base and the Pi base, lead the flat cable and the power lead to the Pi's left end.
- **Check:** The cable has one fold in the lift tower base, and its end hangs over the socket `DISPLAY` with the bare contacts to the right. The power lead's end, with its jumper wires, reaches the back row of pins without a pull.
- **If not:** If the contacts face left, give the cable one loose half turn on its way across the lift tower base, without a crease. `OPEN`: which way they come out; the seller does not say on which faces the cable has its contacts → B-001 step 18. If the power lead does not reach, add a second pair of jumper wires, as in step 18.4

### Step 18.10 · Plug the flat cable into the Pi's screen socket

- **Parts:** none
- **Tools:** none
- **Picture:** required (the Pi from above: the socket marked DISPLAY at its left end, the cable's contacts to the right) — `img/A-18.10.png`, not rendered yet
- **Way round:** The Pi has two sockets for flat cables. Take the one at the left end, marked `DISPLAY`, not `CAMERA`. Pull its flap up a little at both sides. The bare contacts face right, toward the USB sockets `[verified: https://www.raspberrypi.com/quickstart/raspberry-pi-touch-display-2-5-and-7/, 2027-01-01]`.
- **Warning:** The Pi's supply stays unplugged. The flap is thin: lift it with two fingernails and never tilt it with a screwdriver.
- **Do:** Into the open socket, push the cable's end straight down as far as it goes, and press the flap down.
- **Check:** The cable stands straight in the socket and does not come out when you pull lightly.
- **If not:** If it sits askew or comes out, lift the flap, take the cable out and push it in again.

### Step 18.11 · Plug the screen's power lead onto the Pi's pins

- **Parts:** none
- **Tools:** none
- **Picture:** required (the Pi's left end from above: two single sockets on the first and third pins of the back row, red at the left, the pin between them bare) — `img/A-18.11.png`, not rendered yet
- **Way round:** The three pins that stayed free in step 4.11: the first three of the back row, counted from the left end. The red wire is at the left, on the 1st pin. The black one is on the 3rd. The pin between them stays bare. If you left the jumper wires out, the lead's own three-pin plug goes on all three pins, the same way round; its middle place has no wire.
- **Warning:** Count twice. A socket that sits one pin off, in the front row or on the other's pin can destroy the screen or the Pi. The bare pin carries 5 V once the Pi runs: nothing made of metal may touch it.
- **Do:** Onto the back row, push the red wire's socket on the first pin and the black wire's on the third.
- **Check:** Say it aloud: back row, first pin red, third pin black. No pin stands free to the left of the red wire. Follow each wire back to the lead's plug: red to red, black to black. The four sockets from step 4.11 are still on their pins.
- **If not:** If a pin is free at the left, pull both sockets off and set them one pin further left. If the colours have changed places at the joint, go back to step 18.4.

### Step 18.12 · Tape the spare cable together in the lift tower base

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** required (from above into the lift tower base: the spare cable in two flat layers close behind the front wall, taped; one strip of tape on the segment's front wall) — `img/A-18.12.png`, not rendered yet
- **Way round:** About 70 mm of the flat cable are left over. Lay them in two flat layers, in loose bows without a crease, under the stretch that runs from front to back. They stay in the front half of the lift tower base. The power lead goes along with the cable. Its spare length, up to 330 mm with the jumper wires, lies in flat bows as long as the cable's layers, beside them and under the same tape; the taped joint lies flat, not in a bow.
- **Do:** With one strip of tape round the layers and one on the segment's front wall, hold the cable and the lead in place.
- **Check:** Roll the cart out to the right and back into the lift tower base: the mast and the pick head touch neither the cable nor the lead, and both stay where they are.
- **If not:** If something touches, move the cable further left, toward the outer wall, and tape it again.

**Chapter check.** The screen stands on the front of the lift tower, its glass level with the edge of the frame, and the frame's upper part reaches above the segment
without touching anything. From above you see one flat cable and one lead come down at the left, cross the lift tower base and end at the Pi:
the cable at `DISPLAY`, the red wire on the first pin of the back row and the black one on the third. The home switch clicks when you push the cart lightly to the left.
Both adapters are still unplugged. The screen stays dark until the setup guide.

## 19. Window panes and cover magnets, at the bench
<!-- source: the pane: cad/parts/bin_shell.py PANE_T, SLOT_EDGE, build_window(), finding T-0612; the magnets: ADR-0018 ("Magnet pairs, not magnet on steel"), ADR-0005 Amendment 2 (one sensing magnet in each cover), cover_magnets(), cover_sensors(), _end_boss(), build_lid(), build_back(), build_keeper() in cad/parts/bin_shell.py; the same work for one added column: USER_MANUAL.md chapter 18 -->

Parts for this chapter: 1 camera bin, 4 bins, 5 window panes, 40 cover magnets, glue, 12 rail keepers, 1 top lift tower segment, 1 top end
cap segment, 1 first lid, 2 lids, 1 lift tower lid, 1 end cap lid, 1 first back cover, 2 back covers. Tools: fine marker.

Five bins get a clear pane in their window. The eight **covers**, five lids and three back covers, are held by pairs of magnets: one of each pair
sits in the cover, the other in a small printed **keeper** or in a top segment. A pair pulls only one way round, so you mark the magnets with a
dot first. The rule for the whole machine: **on the part that stays, the dot shows; in a cover, the dot is hidden.** A third magnet
in each cover works that cover's sensor and needs no dot.

| Where | With a dot | Without | Step |
| --- | --- | --- | --- |
| 12 rail keepers | 12, dot showing | — | 19.3 |
| The 2 top segments | 4, dot showing | — | 19.4 |
| The 5 lids | 10, dot hidden | 5 | 19.5 |
| The 3 back covers | 6, dot hidden | 3 | 19.6 |
| **In all, 40** | **32** | **8** | |

Press each joint for 30 seconds and leave it alone for ten minutes; the glue is at full strength the next day
`[verified: https://datasheets.tdx.henkel.com/LOCTITE-Super-Glue-Gel-en_US.pdf, 2027-01-01]`. It sticks to skin at once:
keep it off your fingers and away from your eyes.

### Step 19.1 · Glue a window pane into each of the five bins with a window

- **Parts:** 1 × camera bin (`bin_shell_cam`, P- not allocated), 4 × bin (`bin_shell`, P- not allocated), 5 × window pane (`bin_window`, P- not allocated), instant adhesive gel (S-073)
- **Tools:** none
- **Picture:** required (the bin on its back; the narrow ledge round the window with eight small dots, none beside a view slot; the pane above it) — `img/A-19.1.png`, not rendered yet
- **Way round:** Lay the bin on its back, window up. The pane goes in from outside, either face up, onto the narrow ledge that runs round the window. Spread the dots evenly, none beside one of the slots behind the window.
- **Warning:** Use dots and not a bead: too much glue leaves a white haze on the pane. Never wipe the pane with acetone.
- **Do:** Onto eight small dots of glue on the window's ledge, lay the pane and press it down for 30 seconds.
- **Check:** The pane lies level with the bin's front or a hair below it, all the way round. After ten minutes, a light push from behind, through a slot, does not move it.
- **If not:** If the pane stands out, look for strings of plastic on the ledge or the pane's edge. If it comes loose, scrape the old glue off and glue it again. `[assumed: the glue's maker names neither of the two plastics; settled by the first build]`

Leave the bins lying open until the glue is hard: shut in, its vapour settles on the pane as haze.

### Step 19.2 · Mark the same face of 32 magnets with a dot

- **Parts:** 32 × disc magnet 6 × 3 mm (S-041)
- **Tools:** fine marker
- **Picture:** required (the magnets in one stack, the top one marked and slid off sideways) — `img/A-19.2.png`, not rendered yet
- **Way round:** Put all the magnets of the pack into one stack and never turn the stack over. Take out any spacers between them.
- **Warning:** Keep loose magnets away from children and from each other: they jump together and pinch, and are dangerous if swallowed.
- **Do:** Put a dot on the top face of the stack and slide that magnet off sideways, 32 times.
- **Check:** 32 magnets lie apart, dots up. Any two pull together when a dotted face meets a face without a dot, and push apart dot to dot.
- **If not:** If one does not, its dot is on the wrong face: wipe it off and mark the other side.

### Step 19.3 · Glue a magnet into each of the twelve rail keepers, dot showing

- **Parts:** 12 × rail keeper (`bin_keeper`, P- not allocated), instant adhesive gel (S-073)
- **Tools:** none
- **Picture:** none needed
- **Way round:** The dot looks out of the hole. Set the finished keepers down a hand's width apart.
- **Do:** Into each keeper's round hole, press a marked magnet onto one drop of glue, its dot facing out.
- **Check:** Every keeper shows a dot, and no magnet stands out of its hole. After ten minutes, any two keepers push each other away, dot to dot.
- **If not:** If a dot is hidden, draw the magnet out with another one before the glue sets, and turn it over.

Keep one finished keeper at hand: it is the **test keeper** for the next three steps. Its dot side pushes away every magnet that is
right in a top segment, and pulls every one that is right in a cover. Use it only after the glue has had its ten minutes, and hold it about a finger's
width away, where you feel the pull: let it touch, and it may tear the magnet out of the fresh glue.

### Step 19.4 · Glue two magnets into each of the two top segments, dot showing

- **Parts:** 1 × top lift tower segment (`bin_tower_top`, P- not allocated), 1 × top end cap segment (`bin_cap_top`, P- not allocated), instant adhesive gel (S-073)
- **Tools:** none
- **Picture:** required (a top segment from above: the block inside its outer wall, toward the back, with two round holes side by side, a dot in each) — `img/A-19.4.png`, not rendered yet
- **Way round:** Stand the segment upright. Inside its outer wall, toward the back, a small block has two round holes that open upward. The long pocket in the front corner is for a sensor: put nothing there. The two holes are close together: let the first magnet's glue hold before you bring the second.
- **Do:** Into each of the two holes, press a marked magnet onto one drop of glue, its dot facing up.
- **Check:** Each segment shows two dots, and no magnet stands out of the block. After ten minutes, the test keeper, dot down over each hole, is pushed away.
- **If not:** If a dot is hidden, draw the magnet out with another one before the glue sets, and turn it over.

### Step 19.5 · Glue three magnets into each of the five lids

- **Parts:** 1 × first lid (`bin_lid_first`, P- not allocated), 2 × lid (`bin_lid`, P- not allocated), 1 × lift tower lid (`bin_tower_lid`, P- not allocated), 1 × end cap lid (`bin_cap_lid`, P- not allocated), 5 × disc magnet without a dot (S-041), instant adhesive gel (S-073)
- **Tools:** fine marker
- **Picture:** required (a bin's lid and an end lid, undersides up: on the first, two holes near the back edge, far apart; on the second, two close together near the outer edge; on both, one alone near the front edge) — `img/A-19.5.png`, not rendered yet
- **Way round:** Underside up. The hole that is alone near the front edge takes a magnet without a dot, either way round. The other two take marked magnets, **dot first**, so that it cannot be seen afterwards. On a bin's lid these two are at the back, far apart; on the two end lids they are close together, so let the first one's glue hold before you bring the second.
- **Do:** Into each hole, press its magnet onto one drop of glue, down to the bottom, with the capped end of the marker.
- **Check:** No dot shows, and nothing stands out. The magnet near the front edge lies about 1 mm deep `[derived from CAD: LID_SENSE_REC in cad/parts/bin_shell.py]`. After ten minutes, the test keeper, dot down over each of the other two, is pulled.
- **If not:** If a dot shows, draw the magnet out with another one before the glue sets, and turn it over. If the keeper is pushed away, the dot was on the wrong face: once the glue is hard, break the magnet out with a knife's tip and glue in a spare.

### Step 19.6 · Glue three magnets into each of the three back covers

- **Parts:** 1 × first back cover (`bin_back_first`, P- not allocated), 2 × back cover (`bin_back`, P- not allocated), 3 × disc magnet without a dot (S-041), instant adhesive gel (S-073)
- **Tools:** fine marker
- **Picture:** required (the back cover's inside: three raised blocks at the top, each with a round hole) — `img/A-19.6.png`, not rendered yet
- **Way round:** Inside up. At the top three raised blocks have a hole each. The block between the other two takes a magnet without a dot, either way round. The two outer ones take marked magnets, **dot first**.
- **Do:** Into each hole, press its magnet onto one drop of glue, down to the bottom, with the capped end of the marker.
- **Check:** No dot shows, and nothing stands out of a hole. After ten minutes, the test keeper, dot down over each outer hole, is pulled.
- **If not:** As in step 19.5.

**Chapter check.** Every marked magnet is used: 12 in the keepers, 4 in the top segments, 10 in the lids and 6 in the back covers. Eight without a
dot are in the covers. A pack of 50 leaves ten: six for the trays (chapter 21) and four spare. Put the covers away side by side, not on top of each
other, and away from the reed sensors: their magnets grab each other and close a sensor that is being tested.

## 20. Bottom level: bins and end cap
<!-- source: T-0067: "bottom bins and tower and cap segments" (the tower's: chapter 18); ADR-0016 Amendment 2, B3 step 3; finding T-0183 (bin_shell_cam on column 0, level 0); the cable and the strips' wires: ICD-02 sections 5, 7 and 8 (W09, W17), findings T-0274, T-0478, cad/parts/_camera_cable.py -->

Parts for this chapter: 1 camera bin and 2 bins with their panes, 1 end cap segment, red and black 18 AWG wire, 1 wire label, the
camera's flat cable, the 2 light strips from chapter 0, 2 lever connectors for three wires. Tools: scissors, steel ruler, wire stripper, small flat
screwdriver, fine marker, a stack of books about 200 mm high.

The camera and its lights stand in the camera bin, and their cable and wires go down through a slot in its floor into the Pi base. Join them
before the bin is down: afterward no hand reaches the Pi's camera socket or the regulator. Both adapters stay unplugged.

Keep the input/output bin, the one with three tray openings, for chapters 21 and 23. It can only go on the top level.

### Step 20.1 · Cut one red and one black wire for the lights

- **Parts:** the rest of the red 18 AWG wire (S-066) and of the black (S-067), 1 × wire label (S-069)
- **Tools:** scissors, steel ruler, wire stripper, fine marker
- **Picture:** none needed
- **Way round:** Strip 6 mm at one end of each wire, for a screw terminal, and 11 mm at the other, for a lever connector. Make a label `W09 5V-LIGHT` as in step 0.8 and put it round both wires near the 11 mm ends.
- **Do:** Cut one red and one black wire, each 150 mm long, and strip both ends of each.
- **Check:** Side by side the two are equally long, with the short bare ends together. No strand stands out sideways.
- **If not:** If strands came off with the insulation, cut the end off and strip it again with the next larger notch.

### Step 20.2 · Screw both wires into the regulator's output

- **Parts:** none
- **Tools:** small flat screwdriver
- **Picture:** required (the regulator's output end with the print beside its terminals; red at plus, black at minus) — `img/A-20.2.png`, not rendered yet
- **Way round:** Lift the regulator straight up out of its stops in the Pi base. The output is the end that lay at the right. Read the print beside its terminals: red goes to plus, black to minus, each with its 6 mm end.
- **Warning:** The other end is the input, for 24 V. The lights take 5 V: on 24 V they burn out.
- **Do:** In the two output terminals of the regulator, screw down the red wire at plus and the black wire at minus.
- **Check:** Neither wire comes out when you pull. Lay the regulator back between its stops, print to the front and the output at the right again: the lane along the front wall is still free.
- **If not:** If the print is hard to read, look at the drawing that came with the regulator. If a wire comes out, twist its strands, put it back and tighten the screw again.

### Step 20.3 · Fold the camera's flat cable twice

- **Parts:** 1 × the camera's flat cable of 200 mm (S-002)
- **Tools:** steel ruler
- **Picture:** required (the cable on the table with both folds, like a stair: the camera's end at the left, the long middle toward you, the Pi's end to the right) — `img/A-20.3.png`, not rendered yet
- **Way round:** If the cable is in the camera already, open the flap of the camera's socket and pull it out. Lay it on the table from left to right. At the left end, the camera's, the bare contacts face up; at the right end, the Pi's, they face down. First fold: it begins 7 mm from the left end and turns the cable toward you. Second fold: 90 mm further on, middle to middle; it turns the cable to the right again. Both times the cable goes on underneath itself.
- **Warning:** Fold each place once and never open it again: that can break the cable inside. The stiff ends must stay flat.
- **Do:** At the two places, fold the cable over at 45 degrees and press each fold flat with a fingertip.
- **Check:** The cable lies flat and makes two square corners. The contacts still face up at the left end and down at the right end.
- **If not:** If the contacts face the other way, the cable lay upside down. Do not fold it back: use a new cable of the same kind. `OPEN`: whether the cable bears the two folds → B-001 step 21

### Step 20.4 · Plug the cable's long end into the Pi's camera socket

- **Parts:** none
- **Tools:** none
- **Picture:** required (the Pi from above: the socket marked CAMERA with its flap up, the cable's contacts toward the left) — `img/A-20.4.png`, not rendered yet
- **Way round:** The Pi has two sockets for flat cables. The screen's cable is in the left one. Take the one in the middle of the board, marked `CAMERA`, not `DISPLAY`. This cable goes over the screen's. Pull its flap up a little at both sides. The bare contacts face left, away from the USB sockets.
- **Warning:** The Pi's supply stays unplugged. The flap is thin: lift it with two fingernails and never tilt it with a screwdriver.
- **Do:** Into the open camera socket, push the cable's long end straight down as far as it goes, and press the flap down.
- **Check:** The cable stands straight in the socket and does not come out when you pull lightly. Its short end points to the back.
- **If not:** If it sits askew or comes out, lift the flap, take the cable out and push it in again.

### Step 20.5 · Lead the cable up through the slot of the camera bin

- **Parts:** 1 × camera bin with its pane (`bin_shell_cam`, P- not allocated)
- **Tools:** none
- **Picture:** required (from the back right: the camera bin resting on the Pi base's front wall, its back raised on a stack of books; the short end of the cable coming up through the slot) — `img/A-20.5.png`, not rendered yet
- **Way round:** Stack books behind the Pi base, about 200 mm high. Rest the bin's front edge on the front wall of the Pi base and its back edge on the books: pockets up, window to the front. The slot is in the floor of the left pocket of the rear row, the **photo station**. From the right, over the open board base, your hand gets between bin and base.
- **Warning:** The bin only rests there. Keep a hand near it until step 20.7 is done.
- **Do:** From below, push the short end of the cable up through the right-hand part of the slot until the first fold is through.
- **Check:** The short end and the first fold stand in the photo station. The cable is not twisted between slot and Pi.
- **If not:** The folded end is 23 mm wide and the slot 24 `[derived from CAD: CAM_SLOT in cad/parts/bin_shell.py; cad/parts/_camera_cable.py]`: hold it level and turn it a little. Never squeeze it through.

### Step 20.6 · Join the wires of both light strips to the two wires

- **Parts:** 2 × lever connector for three wires (S-060)
- **Tools:** none
- **Picture:** required (under the raised bin: the two pairs of thin wires coming down at the left of the flat cable, and the two lever connectors, one with the red wire and the two flagged ones) — `img/A-20.6.png`, not rendered yet
- **Way round:** Lay the two light strips from chapter 0 into the photo station, one at each side, their wires toward the front. Push the four bare ends down through the left-hand part of the slot, beside the flat cable. One lever connector takes the red wire from the regulator and the two wires with a flag. The other takes the black wire and the two without.
- **Do:** Into each lever connector push its three wires, and press all levers down.
- **Check:** Through the clear cases every bare end reaches the end of its hole. No wire comes out when you pull. Both flags are at the connector with the red wire.
- **If not:** If a thin wire slips out, lift its lever, fold its bare end double, twist it and push it in again.

### Step 20.7 · Lower the camera bin onto the Pi base

- **Parts:** none
- **Tools:** none
- **Picture:** required (the Pi base from the right, just before the bin is down: the two lever connectors standing in two of the three small cells right of the regulator, the loop of flat cable over the Pi) — `img/A-20.7.png`, not rendered yet
- **Way round:** First stand the two lever connectors in two of the three small cells on the floor, right of the regulator: wires up, the closed end down. The coil of USB cable goes loosely on top. Let the spare length of the flat cable stand as a loose loop over the Pi. Two short grooves under the bin's front wall belong over the two tongues on the base's front wall.
- **Do:** With one hand under its back edge, take the books away and lower the bin until it lies on the base.
- **Check:** The bin's front is flush with the front of its base. It does not slide left or right, and does not rock when you press down on its middle. The flat cable and the four thin wires still move a little in the slot.
- **If not:** If it slides, the grooves have missed the tongues: lift it a little and set it down again. If it rocks or a wire is held fast, something lies under its edge: raise the back again and look: under the bin there are about 48 mm of room over a standing connector `[derived from CAD: lever_checks() in cad/parts/bin_shell.py]`.

### Step 20.8 · Set a bin on the board base and the base

- **Parts:** 2 × bin with its pane (`bin_shell`, P- not allocated)
- **Tools:** none
- **Picture:** required (window to the front; grooves over the two tongues; the camera bin already at the left) — `img/A-20.8.png`, not rendered yet
- **Way round:** Pockets up, window to the front, as the camera bin stands now.
- **Do:** On each base, lower a bin so the two short grooves under its front wall drop over the two tongues on the base's front wall.
- **Check:** The front of each of the three bins is flush with the front of its base. A bin does not slide left or right, and does not rock when you press down on its middle.
- **If not:** If it slides, the grooves have missed the tongues: lift the bin and set it down again a little further back or forward. If it rocks, look for a joint below it that is not pushed fully home (step 2.2).

### Step 20.9 · Stand the end cap segment on the end cap base

- **Parts:** 1 × end cap segment (`bin_cap`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Way round:** Open side toward the bins, grooved edge down. Lead the sensor with the wires C up through the inside, as in step 18.8.
- **Do:** On the end cap base, stand the end cap segment so its grooves drop over the tongues on the base.
- **Check:** Tongues show along its top edge. Its front wall is flush with the front of the last bin. No wire lies under the segment.
- **If not:** Turn it over, as in step 18.8.

**Chapter check.** From the front you see one flat face from the lift tower to the end cap, with three windows.
From above, the space behind the bins is open from one end wall to the other, and the back is open.

## 21. Input/output bin: tray switches and trays, at the bench
<!-- source: ADR-0016 Amendment 4 (D2 the magnet pair, D3 the seated switch); findings T-0182 (seat, plug), T-0228 (M2 × 8, 0.15 mm feeler), T-0415 (the wires' way), T-0428, T-0465 (the strip), T-0585 (no label before the pull); cad/parts/bin_shell.py _io_seats, build_plug, build_tray, tray_wire_cuts; ICD-02 section 8 (W21 to W23) -->

Parts for this chapter: 1 input/output bin, 3 trays, 3 window plugs, 6 disc magnets, 3 grub screws M2 × 8, glue, wire labels, polyimide
tape, and the 3 tray switches with their wires from chapter 0. Tools: fine marker, 300 mm of printer filament, steel ruler, scissors, wire
stripper, 0.9 mm hex key, 0.15 and 0.9 mm feeler gauges, multimeter.

Do this chapter on the table, before the input/output bin goes onto the wall: later nobody reaches the switches' wires. Behind each
tray's lip sits a switch that tells the machine whether the tray is home. From left to right, as you look at the bin's front:

| Tray | Letter | Switch and wires |
| --- | --- | --- |
| Feed tray, left | A | `W21 TRAY-A` |
| Retrieved tray, middle | B | `W22 TRAY-B` |
| Reject tray, right | C | `W23 TRAY-C` |

Above each tray opening the bin's front has a round hole, for a magnet, and above it to the right a small oblong **window**. The switch goes in through
the window. Behind the windows a hollow runs along the whole bin and ends in a hole in the bin's left end: that is the wires' way.
One rear pocket has no floor, only a thin strip across the opening. It is part of the bin, not printing support: **do not break it off**.
Nobody has printed this bin or tried these steps yet.

### Step 21.1 · Glue a magnet into each of the three round holes in the bin's front

- **Parts:** 1 × input/output bin (`bin_shell_io`, P- not allocated), 3 × disc magnet 6 × 3 mm (S-041), instant adhesive gel (S-073)
- **Tools:** none
- **Picture:** required (the bin on its back, a round hole above the middle of each tray opening, the window to its right) — `img/A-21.1.png`, not rendered yet
- **Way round:** Lay the bin on its back, tray openings up. Either face of a magnet may point up here. A small drop at the bottom of the hole is enough.
- **Warning:** Keep the magnets apart from each other and from children: they jump together, pinch, and are dangerous if swallowed. Keep the gel off your skin.
- **Do:** Into each of the three round holes, press a magnet onto a small drop of glue.
- **Check:** No magnet stands proud of the bin's front. Once the glue has set, a steel hex key held to a magnet does not pull it out.
- **If not:** If one stands proud, press it down before the glue sets. Wipe off glue on the bin's front, or the tray will not sit flat. If a magnet comes out, scrape the old glue off and glue it again.

### Step 21.2 · Mark three more magnets on the bin's magnets

- **Parts:** 3 × disc magnet 6 × 3 mm (S-041)
- **Tools:** fine marker
- **Picture:** none needed
- **Way round:** Wait until the glue has set. Two magnets pull each other only one way round, and this step finds it. A is the left hole, B the middle, C the right.
- **Do:** Let a magnet snap onto each magnet in the bin, and write its hole's letter on the face that looks at you.
- **Check:** The three loose magnets carry A, B and C, each on the face away from the bin.
- **If not:** If you took one off before you wrote on it, let it snap on again: it always lands the right way round.

### Step 21.3 · Glue the marked magnets into the trays' lips

- **Parts:** 3 × tray (`bin_tray`, P- not allocated), instant adhesive gel (S-073)
- **Tools:** none
- **Picture:** required (a tray from the front: the round hole in the middle of its lip, the magnet in it with its letter showing; the small hole near the lip's upper right corner empty) — `img/A-21.3.png`, not rendered yet
- **Way round:** The hole opens on the lip's front, the side you pull at. The letter looks out at you. Slide a magnet off the bin sideways. From now on this letter is the tray's name.
- **Do:** Into the round hole in each tray's lip, press a marked magnet onto a small drop of glue, its letter outward.
- **Check:** You can read the letter from the front. Hold the back of the lip near the bin's magnet for the same letter: it is pulled, not pushed away.
- **If not:** If it is pushed away, the magnet is the wrong way round. Before the glue sets, draw it out with another magnet, and press it in with its other face outward.

### Step 21.4 · Push the filament from a switch window to the bin's left end

- **Parts:** none
- **Tools:** 300 mm of 1.75 mm printer filament, scissors, steel ruler
- **Picture:** required (the bin on its back, cut open: the filament in at the right-hand window, along the hollow, out at the hole in the left end) — `img/A-21.4.png`, not rendered yet
- **Way round:** The bin lies on its back. Start with the right-hand window: its wires pass the two others. Cut the filament to 300 mm, straighten it by hand and round off the end that goes first, so that it does not catch.
- **Do:** In the right half of the window, push the filament in, pointing left and down, until it shows at the bin's left end.
- **Check:** You can grip the filament at the left end, and at least 20 mm of its tail still stands out of the window.
- **If not:** If it stops, pull it back a little, turn it between your fingers and push again. If it never comes out, shine a light into the hole at the left end and look for strings of plastic.

### Step 21.5 · Pull the switch's wires through with the filament

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** required (the lap at the window: two wires flat beside the filament's tail, one turn of tape, 15 mm long) — `img/A-21.5.png`, not rendered yet
- **Way round:** The tray switches carry no labels yet: go by the length of their wires. `W23`, 600 mm, goes through the right-hand window, `W22`, 500 mm, through the middle one, `W21`, 400 mm, through the left one. If someone put a label on one of them, take it off first: it does not go through. Lay the free ends of the pair's two wires flat beside the filament's tail, 15 mm of overlap, and wrap one turn of tape round all three. A thicker lap gets stuck.
- **Do:** At the bin's left end, pull the filament out until the wires follow and the switch hangs close to its window.
- **Check:** Both wires come out at the left end, about 300 mm of them or more `[derived from CAD: finding T-0585]`.
- **If not:** If it sticks, do not pull harder: push back at the window, and wrap the lap thinner. If the tape lets go, pull the wires back out and do step 21.4 again. If clearly less than 300 mm comes out, this is another window's pair: pull it back out and take the longer one.

### Step 21.6 · Strip the pair's free ends and label them

- **Parts:** wire labels (S-069)
- **Tools:** wire stripper, fine marker
- **Picture:** none needed
- **Way round:** Take the tape and the filament off first. The window says the text: `W23 TRAY-C` right, `W22 TRAY-B` middle, `W21 TRAY-A` left. Make the label as in step 0.8; it goes about 30 mm from the ends. It is this pair's only label on this side of the lift tower.
- **Do:** Strip 11 mm off both free ends and wrap the pair's label round the two wires.
- **Check:** With the meter on the two ends, it is silent, and beeps while you press the lever of the switch at this window. The label names this window's tray.
- **If not:** If the label names another tray, take it off and make a new one. If the meter stays silent, a wire has come off its lug: take the label off, pull the pair back out and do step 0.6 again, then steps 0.7, 21.4 and 21.5.

Do steps 21.4 to 21.6 twice more for the middle window with `W22` and the left window with `W21`.

### Step 21.7 · Push each switch into its window

- **Parts:** none
- **Tools:** multimeter
- **Picture:** required (a window from the front: the switch going in with its lugs first, the lever toward you, its hinge at the left) — `img/A-21.7.png`, not rendered yet
- **Way round:** Lugs first, lever toward you, the lever's hinge at your left. Look into the window first: no wire of another pair may cross it. If one does, pull that pair tight at the left end. While the switch goes in, take up its own wires there too.
- **Warning:** Push on the switch's case, not on its lever: a bent lever cannot be set.
- **Do:** Into each window, push its switch until the case stops against the back.
- **Check:** The whole lever lies below the bin's front. Press it with the marker's cap: it clicks, and the meter on that pair beeps.
- **If not:** If the case stands higher at one end or stops early, a wire lies under it: draw the switch out, pull its wires tight and push again. If the lever's hinge is at the right, turn the switch round. If the case slides forward by itself, put one small drop of glue (S-073) on the case's right end, low down, clear of the lever.

### Step 21.8 · Press a window plug into each window

- **Parts:** 3 × window plug (`bin_plug`, P- not allocated)
- **Tools:** none
- **Picture:** required (the plug in its window, the hole nearer the right-hand end, the lever visible through it) — `img/A-21.8.png`, not rendered yet
- **Way round:** The plug's hole is nearer one end. That end goes to the right.
- **Do:** Into each of the three windows, press a plug until it is level with the bin's front.
- **Check:** No plug stands proud. Through its hole you see the lever, and it does not touch the plug.
- **If not:** If a plug is tight, scrape its edges a little. If it falls out, put a small drop of glue (S-073) on its short right-hand edge only, so that none runs to the switch.

### Step 21.9 · Tape the three pairs together at the bin's left end

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** none needed
- **Way round:** Close to the hole, two turns round all six wires. The wires may lie loose in the hollow, not stretched.
- **Do:** Where the wires leave the bin, wrap tape round all three pairs together.
- **Check:** Pull lightly at the free ends: the wires do not slide over each other. The tape does not go back into the hole.
- **If not:** If a pair slides alone, take the tape off, wipe the wires and wrap again.

### Step 21.10 · Turn a grub screw into each tray's lip

- **Parts:** 3 × grub screw M2 × 8 (F-010)
- **Tools:** 0.9 mm hex key
- **Picture:** required (a tray from the side: the screw in the small hole at the lip's upper right, its point level with the end of the short round boss behind the lip) — `img/A-21.10.png`, not rendered yet
- **Way round:** From the lip's front, point first, the end with the hexagon toward you. The hole goes through the lip and through the short round boss behind it. The screw cuts its own thread: keep it straight, and go back half a turn when it gets stiff.
- **Do:** Into the small hole at the upper right of each tray's lip, turn a grub screw until its point is level with the boss's end.
- **Check:** About 1 mm of the screw still stands out of the lip's front `[derived from CAD: the hole is 7 mm long, build_tray() in cad/parts/bin_shell.py; the screw 8 mm]`. The point does not stand out of the boss.
- **If not:** If the screw will not start, cut the thread with the M2 tap first. If it turns without any force, its thread is stripped: print the tray again.

### Step 21.11 · Set each grub screw with the 0.15 mm feeler

- **Parts:** none
- **Tools:** 0.9 mm hex key, 0.15 mm feeler gauge, multimeter
- **Picture:** required (the bin standing upright, tray shut; the blade behind the lip from above, between the magnet and the screw; the key in the screw) — `img/A-21.11.png`, not rendered yet
- **Way round:** Stand the bin upright and slide tray A into the left opening, B into the middle, C into the right. Tape the meter's tips to the two ends of that tray's pair. From above, slide the blade down between the lip and the bin's front, between magnet and screw. Press the lip against it with a finger, beside the screw.
- **Do:** With the lip pressed onto the blade, turn the grub screw slowly clockwise and stop at the first beep.
- **Check:** The meter is silent before and beeps after, usually within six to ten turns. Take the blade out and let the tray close: it still beeps.
- **If not:** If you turned too far or are not sure, turn back until it is silent and come again. If it never beeps, look through the plug's hole: the screw's point must meet the lever. If it beeps from the start, turn the screw back out, and see whether two bare ends touch.

### Step 21.12 · Check each tray with the meter, home and out

- **Parts:** none
- **Tools:** multimeter, 0.9 mm feeler gauge
- **Picture:** none needed
- **Way round:** One tray at a time, the meter on the pair with its letter. All three trays are in.
- **Do:** Pull each tray out by its lip as far as a finger's length, and push it back until the magnet takes it.
- **Check:** Home it beeps, out it is silent. With the 0.9 mm blade held between lip and bin it is silent too. Each tray slides freely, is drawn in over the last bit, and stops with its lip flat on the bin's front.
- **If not:** If it still beeps with the 0.9 mm blade in, or is silent at home, do step 21.11 again. If the lip stands off, look for glue behind it. If a different pair answers, two switches or labels are swapped: the pair a tray answers on is its own, so correct the labels.

**Chapter check.** Three pairs come out of the bin's left end, `W21`, `W22` and `W23`, bare at their ends. Each beeps with its own tray home and is
silent with that tray out, whatever the two others do. Now take the three trays out and lay them aside until step 23.6: the bin is
easier to lift without them, and the clips under it go in from the front.

## 22. Photo station: camera, lights and polarising films
<!-- source: ADR-0013 Amendments 1 and 3; ICD-06 section 1 (75 mm strips, the crossed films); ICD-02 section 8 (W09, W17); cad/parts/photo_station.py bay_furniture(), strips_at(), films_at(), lens_film_cap.py; findings T-0217, T-0274, T-0472, T-0478; the cable and the wires came up in steps 20.3 to 20.7. It stands before the upper level, because the input/output bin closes the photo station from above -->

Parts for this chapter: 1 camera, 4 screws M2 × 10, baking paper, 2 squares of polarising film, 1 lens film cap, 1 lens
film ring. Tools: scissors, steel ruler, fine marker, 1.5 mm hex key.

The **photo station** is the left pocket of the rear row in the camera bin. The camera lies in its middle and looks up. Along its left and its
right wall runs a **channel**, open at the top, for a light strip. A card held above it is glossy: without help, the camera would see the
two strips mirrored in it. **Polarising film** takes the mirror image away: one piece over each strip, and one over the lens, turned a quarter
turn against the other two.

Do this chapter now. Once the input/output bin stands on top, your hand does not get in. The lights cannot be switched on yet, and no step here needs them.

Keep your fingers off the lens, and never press on it: its middle moves when the camera focuses.

The two light strips lie in the photo station since step 20.6, with their wires on. Cut these pieces in steps 22.1 and 22.2:

| Piece | How many | Size | Cut from |
| --- | --- | --- | --- |
| Diffuser | 2 | 75 × 5 mm | baking paper |
| Strip film | 3, one of them only for a test | 75 × 5 mm, all side by side from one edge | the first square of film (S-078) |
| Lens film | 1 | 12 × 12 mm | the second square of film |

The lengths are those of the drawing `[derived: ICD-06 section 1; STRIP_W, BAY_STRIP_L and LENS_FILM in cad/parts/photo_station.py]`.

### Step 22.1 · Cut two strips of baking paper

- **Parts:** baking paper (S- not allocated)
- **Tools:** scissors, steel ruler, fine marker
- **Picture:** none needed
- **Way round:** These are the two diffusers in the table above, 75 × 5 mm.
- **Do:** Cut the two strips of paper.
- **Check:** Laid on a light strip, each covers it from end to end and stands out at neither side.
- **If not:** If one is too wide, trim it along its long edge.

### Step 22.2 · Cut the films

- **Parts:** 2 × square of polarising film (S-078)
- **Tools:** scissors, steel ruler, fine marker
- **Picture:** required (the first square with three strips marked side by side along one edge, a dot at the same end of each; the 12 mm square in a corner of the second) — `img/A-22.2.png`, not rendered yet
- **Way round:** Before you cut the first square, make a small dot at the same end of each of its three strips, all on the side that lies up. The dot tells you later which side is up and which end is which. If the film has a thin protective foil, leave it on until the piece goes in.
- **Do:** Cut the three strips of film and the small square of the table above.
- **Check:** Three strips of film with a dot, and one small square of film.
- **If not:** If a piece is too narrow or crooked, cut another from the same edge of the same square: the pieces work only if they all lay the same way.

### Step 22.3 · Plug the flat cable into the camera

- **Parts:** 1 × camera (S-002)
- **Tools:** none
- **Picture:** required (the camera held over the photo station, lens up, its socket at the right underneath; the cable's contacts toward the board) — `img/A-22.3.png`, not rendered yet
- **Way round:** Pull some of the cable's spare length up through the slot, so that you can work above the bin. Hold the camera by its edges, lens up, its socket at the right. The socket is on the underside. The bare contacts face up, toward the camera's board.
- **Do:** Into the camera's socket, push the cable's short end as far as it goes, and close the flap.
- **Check:** The cable sits straight. The first fold begins about 3 mm out of the socket and lies flat.
- **If not:** If the contacts face down, the cable is twisted between here and the Pi: look at it through the slot and turn it back.

### Step 22.4 · Screw the camera onto its four posts

- **Parts:** 4 × socket head screw M2 × 10 (F-008)
- **Tools:** 1.5 mm hex key
- **Picture:** required (the photo station from above: the camera on its posts, lens in the middle, the cable folded to the front at its right) — `img/A-22.4.png`, not rendered yet
- **Way round:** Lens up, the socket to the right. Push the cable's spare length back down through the slot first: the fold lies beside the camera, level with the socket, and the cable runs forward and down through the slot.
- **Warning:** The posts are plastic, and each screw cuts its own thread on the way down: turn slowly, and turn back half a turn when it gets stiff. Stop when a screw's head touches the board: more strips the thread or bends the board.
- **Do:** Through the board's four corner holes, turn the four screws down into the posts until their heads touch.
- **Check:** The camera does not move and lies level. No screw head stands on a part of the board. The cable touches neither the lens nor the camera's edge.
- **If not:** If a screw turns without gripping, its post's thread is torn: three good screws hold the camera. If one does not go in at all, press harder for the first turn. `OPEN`: whether the thread it cuts in a 1.7 mm hole holds → B-001 step 2

### Step 22.5 · Lay a light strip into each channel

- **Parts:** none
- **Tools:** none
- **Picture:** required (the two channels from above, a strip in each, the wires leaving at the front through the gap in the channel's inner rim) — `img/A-22.5.png`, not rendered yet
- **Way round:** Light side up, the wires at the front. There the channel's inner rim has a gap of 7 mm: the wires bend through it and down. Peel the paper off the strip's back, if it has one: it sticks there.
- **Do:** Into the channel at the left and the one at the right, press a strip down flat, against the bin's wall.
- **Check:** Both strips lie on the floor of their channel over their whole length, and begin just behind the gap. The thin wires run over the floor to the slot at the left of the flat cable, in front of the camera and not over it.
- **If not:** If the wires push the front end up, bend them down close behind the joint and press the strip on again. Push the spare wire down through the slot.

### Step 22.6 · Lay paper and film on each strip

- **Parts:** none
- **Tools:** none
- **Picture:** required (one channel in section: strip, paper, film, below the channel's rim) — `img/A-22.6.png`, not rendered yet
- **Way round:** Paper first, film on top. On both films the dot is up and at the front. Keep the third film for step 22.8.
- **Do:** Into each channel, lay a strip of paper on the light strip and a strip of film on the paper.
- **Check:** Both lie flat below the channel's rim and cover the whole light strip. Nothing holds them from above: that is meant.
- **If not:** If a piece stands up at the sides, it is too wide: trim it along its long edge. `OPEN`: whether baking paper spreads the light enough, or a printed diffuser is needed → `vision` (B-001 step 2)

### Step 22.7 · Press the ring with the lens film into the cap

- **Parts:** 1 × lens film cap (P-036), 1 × lens film ring (P-036)
- **Tools:** none
- **Picture:** required (from left to right: the film in the ring's square pocket; the cap upside down over the ring; both turned over, the ring's two notches up) — `img/A-22.7.png`, not rendered yet
- **Way round:** Lay the ring on the table, its square pocket up, and the small square of film in the pocket. Set the cap on it upside down, its round cup over the ring. Hold both together and turn them over, so that the film stays in.
- **Do:** With two fingertips on the ring's rim, press the ring down into the cap until it stops.
- **Check:** The ring stands about 1 mm out of the cap, its two notches up. It turns with a little force and stays where you leave it. Looking through the hole you see only film.
- **If not:** If the film slipped out, lift the ring out and begin again. If the ring does not turn, or turns by itself, look for strings of plastic on its two thin arms.

### Step 22.8 · Turn the ring until two films together are darkest

- **Parts:** none
- **Tools:** fine marker
- **Picture:** required (the cap held up to a window, the test strip across its square foot from the front side to the back side; the marks on those two sides) — `img/A-22.8.png`, not rendered yet
- **Way round:** Hold the cap up to a window or a lamp, its foot away from you. Lay the third strip of film across the square foot, parallel to two of its sides, its dot toward the cap. With the marker, mark the two sides of the foot that the strip crosses: F at the end with the dot, B at the other. Turn the ring by its two notches.
- **Warning:** Do not use a phone or a computer screen as the lamp. Its own light is often polarised already, and the ring would end up in the wrong place.
- **Do:** Looking through both films at the light, turn the ring slowly until the hole is as dark as it gets.
- **Check:** A little further either way it gets lighter again. A quarter turn away it is brightest. Leave the ring at the darkest place.
- **If not:** If it hardly changes over a whole turn, look whether the light is a screen, and whether both pieces are film and not foil. `OPEN`: that this film works this way is not on the seller's page → B-001 step 7d

### Step 22.9 · Lower the cap onto the camera

- **Parts:** none
- **Tools:** none
- **Picture:** required (the photo station from above, finished: the cap over the lens, F toward the front, a film along each side) — `img/A-22.9.png`, not rendered yet
- **Way round:** Hold the cap by the outside of its cup, so that the ring does not turn. The mark F points to the front of the machine, B to the back. The square foot goes over the square block round the lens.
- **Warning:** Let the cap sink by its own weight. If it does not go down, do not push: the lens is under it.
- **Do:** From above, lower the cap over the lens until its foot rests on the square block.
- **Check:** The cap lies level and does not turn when you touch it. It covers no light strip, and the four screws are under or beside it.
- **If not:** If it stands askew, lift it off and lower it again. If the ring moved, do step 22.8 again: the marks are there already.

**Chapter check.** Look straight down into the photo station. The camera lies in the middle under its cap, F toward the front. At each side a strip
of film covers a strip of light. Hold the test strip of film flat over the ring, its dot up and at the front: it lies the same way as the two
films in the channels. Nothing stands higher than the pocket's walls, and nothing loose lies on the ring. Put the test strip away with the rest
of the film.

> OPEN: the look with the lights on: a shiny card held over the photo station shows no bright stripe to the camera. The lights get their power with `W08`, and the first picture is taken in chapter 7 of the setup guide, which has no such look yet → T-0414 (`W08`), `docs` (the look; proposed in finding T-0476)

## 23. Upper level: bins, clips and top segments
<!-- source: T-0067: "upper bins, three clips each"; ADR-0016 Amendment 1, A2 ("Standing before it is fastened": the prop) and Amendment 2, B3 step 3; the input/output bin goes on the top level; the trays' wires: ICD-02 section 7 ("Tray switch wires"), findings T-0400, T-0428; the trays go in once the clips are in, and before their wires are joined, while the meter still reaches them -->

Parts for this chapter: the input/output bin and the three trays from chapter 21, 2 bins with their panes, 9 clips, 1 assembly prop, 1 lift stop,
2 screws M3 × 8, 6 lever connectors, 2 cable ties, polyimide tape, 1 top lift tower segment, 1 top end cap segment.
Tools: Torx screwdriver that fits the screws, multimeter, scissors, steel ruler.

An upper bin stands only on a strip along the front of the bin below. Until its three clips are in, the prop holds
it level. The back of the machine stays open in this chapter: the prop comes out that way.

### Step 23.1 · Stand the prop across the left-hand bin's rear pockets

- **Parts:** 1 × assembly prop (`bin_prop`, P-011)
- **Tools:** none
- **Picture:** required (where the prop stands; which way up) — `img/A-23.1.png`, not rendered yet
- **Way round:** Wide foot down, running left to right, the tall web upright.
- **Do:** On the bin next to the lift tower, stand the prop on the walls of the rear row of pockets, in the middle.
- **Check:** The prop stands by itself and does not rock. Its foot rests on pocket walls, not down inside a pocket.
- **If not:** Move it along until the foot spans the walls between two pockets.

### Step 23.2 · Set the input/output bin on the prop and the bin below

- **Parts:** 1 × input/output bin with its switches in (`bin_shell_io`, P- not allocated)
- **Tools:** none
- **Picture:** required (which bin; grooves over the tongues on the bin below) — `img/A-23.2.png`, not rendered yet
- **Way round:** Tray openings to the front, the trays out. The three tray pairs hang out at its left end: lay them over into the lift tower, so that none lies under the bin.
- **Warning:** The prop holds the bin from below only. A knock from the front tips it backward. Keep a hand near it until step 23.3 is done.
- **Do:** On the bin with the prop, lower the input/output bin so the grooves under its front wall drop over the two tongues below.
- **Check:** The two front faces are flush, the upper bin does not slide left or right, and it rests on the prop without rocking.
- **If not:** Lift it and set it down again until the grooves find the tongues.

### Step 23.3 · Push three clips into the joint under the new bin

- **Parts:** 3 × clip (`bin_clip`, P- not allocated)
- **Tools:** none
- **Picture:** required (three small bow-tie slots across the joint; narrow end goes in first) — `img/A-23.3.png`, not rendered yet
- **Way round:** Narrow end first.
- **Do:** Where the new bin meets the bin below, push a clip by thumb into each of the three front slots until it stops.
- **Check:** Each clip stops a little inside the front face `[assumed: about 1 mm; no clip has been printed]`.
- **If not:** A clip that stops proud of the face is in narrow end last. Pull it out with a fingernail and turn it round.

### Step 23.4 · Pull the prop out through the back

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** From behind the machine, slide the prop backward off the pocket walls and out of the corridor.
- **Check:** The upper bin stays level with nothing under its back. Press down on its back edge: the front does not lift.
- **If not:** `OPEN`: whether the clipped joint carries a full bin is not known → B-005 (T-0095)

Do steps 23.1 to 23.4 twice more for the two other bins, each on a lower bin that has nothing on it yet.

### Step 23.5 · Screw the lift stop loosely into the top lift tower segment

- **Parts:** 1 × lift stop (`bin_tower_stop`, P-032), 2 × thread-forming screw M3 × 8 (F-006)
- **Tools:** Torx screwdriver that fits the screws
- **Picture:** required (the segment on the table seen from its open side: the stop's leg in front of the socket, its plate level with the top edge, its narrow tab toward the bins) — `img/A-23.5.png`, not rendered yet
- **Way round:** Do it on the table. Plate on top, leg down, the leg's two slots over the two small holes in the front of the socket. The narrow tab points to the open side and to the front.
- **Do:** From the segment's front, drive the two screws through the slots into the holes until they just touch the leg.
- **Check:** The stop slides about 1.5 mm up and down when you push it, and stays where you leave it. Leave it pushed fully up: its plate then lies level on the segment's top edge `[derived from CAD: build_tower_stop() and stop_travel() in cad/parts/bin_shell.py]`.
- **If not:** If it drops by itself, turn both screws a little further. If the plate stands well over the edge or below it, the piece is the wrong way up.

### Step 23.6 · Slide the three trays into the input/output bin

- **Parts:** 3 × tray from chapter 21 (`bin_tray`, P- not allocated)
- **Tools:** multimeter
- **Picture:** required (the input/output bin on the wall from the front: trays A, B and C from left to right, one of them half in) — `img/A-23.6.png`, not rendered yet
- **Way round:** Lip to the front, the letter on its magnet toward you: A left, B in the middle, C right. Do it now: the wires' free ends still hang in the open in the lift tower, where the meter reaches them.
- **Do:** Into each opening, slide the tray with its letter straight back until the magnet pulls it shut.
- **Check:** Each tray slides without scraping and stops with its lip flat on the bin's face. With the meter on the pair of the same letter, it beeps while the tray is shut and is silent while the tray is pulled out a little.
- **If not:** If a tray jams or its lip stands off, look for a string of plastic on its runners. If it stays silent, see that the letters match, and do step 21.11 again for that tray. If it beeps with the tray out, look for two bare ends that touch.

### Step 23.7 · Join the two halves of the three tray pairs

- **Parts:** 6 × lever connector for two wires (S-058)
- **Tools:** none
- **Picture:** required (from the front left, over the lift tower segment's top edge: six wires from below and six from the input/output bin meet in six connectors, in the open) — `img/A-23.7.png`, not rendered yet
- **Way round:** Do it now: the top segment closes this place. Six wires come up from below and six out of the input/output bin. All twelve ends are bare: the lower six since step 6.10, the bin's six since step 21.6. Two connectors a pair, label to label. Within a pair, either wire goes to either.
- **Do:** Into each of the six connectors, push one wire from below and one from the bin with the same label, and press both levers down.
- **Check:** Read the two labels at each connector aloud: they are the same. Through the clear case both wires reach the end of their holes, and a firm pull brings none out.
- **If not:** If a wire comes out, look at the bare length against the gauge on the connector's side and push it in again. If a pair from the bin does not reach, pull lightly at the bin's end for more wire.

### Step 23.8 · Tie the trays' wires on both sides of the six connectors

- **Parts:** 2 × cable tie (S-076)
- **Tools:** scissors
- **Picture:** none needed
- **Way round:** Lay the six connectors side by side, their levers the same way. Snug, not tight. Cut the ties' tails off.
- **Do:** Within 30 mm of the levers, tie the six wires from below together, and the six wires from the bin together.
- **Check:** Pull at either bundle: its tie moves, and the wires in the connectors do not.
- **If not:** If a wire slides through its tie, pull the tie one notch tighter.

### Step 23.9 · Tape the six connectors into the lift tower's front corner

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors, steel ruler
- **Picture:** required (from above into the lift tower segment: the connectors flat against the front wall, in the corner next to the bins; the tongues on the top edge free) — `img/A-23.9.png`, not rendered yet
- **Way round:** Inside the lift tower segment, at its front wall, in the corner next to the bins, a little below the top edge. Lay the connectors flat, one above the other, and the spare wire below them.
- **Warning:** The lift runs through this tower. A wire that hangs back into its way is caught and torn off.
- **Do:** Against the inside of the lift tower segment's front wall, stick the connectors and the spare wire down with two strips of tape.
- **Check:** Nothing stands more than 15 mm back from the front wall's inner face `[derived from CAD: BEAM_TIP_Y in cad/parts/bin_shell.py, where the first moving part comes to 18.5 mm]`. No wire lies on the segment's top edge.
- **If not:** If the bundle is too thick, spread the connectors further apart along the wall. If the tape lets go, wipe the wall and use a longer strip.

### Step 23.10 · Stand the top lift tower segment on the lift tower segment

- **Parts:** 1 × top lift tower segment (`bin_tower_top`, P- not allocated)
- **Tools:** none
- **Picture:** required (top segment, not a second lower one; socket at the back, on top) — `img/A-23.10.png`, not rendered yet
- **Way round:** Open side toward the bins, grooved edge down, the socket at the back of the top edge. The screen's frame reaches up in front of it: the segment comes down behind the frame and does not touch it. Lead the sensor with the wires T up through the inside, as in step 18.8.
- **Do:** On top of the lift tower segment, stand the top segment so its grooves drop over the tongues.
- **Check:** The two segments make one flat outer wall. At the back of the top edge, a socket stands open toward the sky.
- **If not:** If there is no socket on top, you are holding the end cap's top segment or the piece is upside down.

### Step 23.11 · Stand the top end cap segment on the end cap segment

- **Parts:** 1 × top end cap segment (`bin_cap_top`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Way round:** Open side toward the bins, grooved edge down, the two small blocks at the top. Lead the sensor with the wires C up through the inside.
- **Do:** On top of the end cap segment, stand the top segment so its grooves drop over the tongues.
- **Check:** The two segments make one flat outer wall. The top edge carries no socket: the top guide rail does not reach into the end cap.
- **If not:** Turn it over, as in step 18.8.

**Chapter check.** The front and both ends are closed to the full height; the back and the top are open. No upper
bin moves when you press down on its back edge. All three trays are shut, their lips flat on the bin. One socket stands open toward the sky, at the back of the lift tower.

## 24. Cover sensors and their wires
<!-- source: ADR-0019 (wiring and protection); ICD-02 section 8 (W01 to W23); the cover sensors: ICD-02 section 6 ("Reed leads and their joints", "Order at a joint frame"), lanes/elec/scripts/cable_runs.py, findings T-0289, T-0332; pieces bin_frame, bin_strut -->

Parts for this chapter: from chapter 1, the 6 reed sensors that have no wires yet, the wires (L, Link and R), and the 3 short plug leads with
their sockets; 3 joint frame rear pieces, 3 joint frame struts, 6 screws M2 × 5, polyimide tape, heat-shrink, 2 cover magnets
for the chapter check. Tools: scissors, steel ruler, wire stripper, soldering iron and solder, 1.5 mm hex key, heat gun, multimeter.

Each joint frame is two prints: the **rear piece** (a post, with a short plate and a rib on top) and the **strut** in
front of it. From step 24.3 on they are one L, and "joint frame" means both. Each frame carries the lid sensor and the
back sensor of the bin column on its left, and at its post's foot the socket that later takes that column's plug. The foot has a narrow pocket with three thin bars across its
front: it takes plug and socket in step 26.11, so put no tape in it. Do all of this on
the bench. Nothing is soldered in the machine. The wires' lengths are in chapter 1's table; the line under it says what they rest on.

### Step 24.1 · Solder an L and a Link to each of the three lid sensors

- **Parts:** 3 × reed sensor with long leads from chapter 1 (S-042), the wires L and Link from chapter 1 (S-077)
- **Tools:** soldering iron and solder
- **Picture:** required (the lead's and the wire's bare ends side by side, pointing opposite ways) — `img/A-24.1.png`, not rendered yet
- **Way round:** Each sensor gets one wire L, at its stripped end, and one Link. Either lead takes either wire.
- **Do:** Lay each lead's bare end along the bare end of its wire, and solder the two together.
- **Check:** Each joint is smooth, hardly thicker than the wire, and holds when you pull lightly.
- **If not:** If a joint is a blob or has a spike, melt it again and draw the iron off along the wire. A thick joint does not fit its groove.

### Step 24.2 · Wrap each of the six joints in tape

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Picture:** none needed
- **Warning:** Use no heat-shrink here. It is thicker than the groove is deep, and the retriever's beam passes just under it.
- **Do:** Around each of the six joints, wrap two turns of tape.
- **Check:** No bare metal shows, and the two joints of a sensor cannot touch metal to metal.
- **If not:** Peel the tape off and wrap again. Do not add a third turn.

### Step 24.3 · Screw a strut onto each of the three rear pieces

- **Parts:** 3 × joint frame rear piece (`bin_frame`, P- not allocated), 3 × joint frame strut (`bin_strut`, P- not allocated), 6 × socket head screw M2 × 5 (F-007)
- **Tools:** 1.5 mm hex key
- **Picture:** required (both pieces on their sides; the strut's thin end on the plate, its ridge in the plate's groove; the two screws) — `img/A-24.3.png`, not rendered yet
- **Way round:** Lay both pieces on their sides, so that they make an L. The strut's thin end lies on the plate, on the side away from the post, with its ridge in the plate's groove. The strut's two tabs point the same way as the post.
- **Warning:** A strut that is only laid in works loose, and the pick head then stands at a slightly different place each time.
- **Do:** Through the two holes in the strut's thin end, turn two screws into each plate until their heads touch.
- **Check:** The screws cut their own thread, so they turn stiffly. Post and strut do not rock against each other.
- **If not:** If they rock, the ridge is beside its groove: take the screws out, slide the strut until the ridge drops in, and screw again.

### Step 24.4 · Lead both wires of a lid sensor through each frame's tunnel

- **Parts:** none
- **Tools:** none
- **Picture:** required (the frame upside down: the groove along the strut, the short tunnel over the rib, the groove down the post) — `img/A-24.4.png`, not rendered yet
- **Way round:** Stand the frame upside down, the strut's top on the table and the post pointing up. A groove runs along the strut. Between plate and rib it becomes a short tunnel. Take a sensor with the wires L and Link.
- **Do:** From the strut's side, push the free ends of L and Link through the tunnel, and draw them on toward the post.
- **Check:** Both wires come out at the post. The sensor is still at the strut's front end: it is too thick to go through.
- **If not:** If a wire stops inside, turn it a little as you push, or send the wires through one after the other.

### Step 24.5 · Tape the wires into the groove of each strut

- **Parts:** polyimide tape (S-085)
- **Tools:** steel ruler
- **Picture:** required (wires side by side in the groove; tape across it in four places; the leads leaving at the front end) — `img/A-24.5.png`, not rendered yet
- **Way round:** The frame is still upside down. At the front end the leads leave the groove, with 36 mm free between groove and sensor. Put no tape within 20 mm of the front end, or on the plate.
- **Do:** Along the strut, press the two wires side by side into the groove and stick short strips of tape across it.
- **Check:** Lay the ruler's edge along the strut, over the groove: it touches the strut all the way. The wrapped joints lie in the groove, about 25 mm from its front end.
- **If not:** If the ruler rocks on a joint, press the joint flat into the groove. If it still rocks, unwrap that joint, melt it flatter and wrap it again: the beam would hit it.

### Step 24.6 · Slide a sleeve of heat-shrink onto each Link and each R

- **Parts:** 3/32 inch heat-shrink (S-080)
- **Tools:** scissors
- **Picture:** none needed
- **Way round:** On the Link, the shorter of the two wires that came through the tunnel, at its free end. On R, at the stripped end.
- **Do:** Cut six sleeves 15 mm long, and slide one onto each wire, well away from the bare end.
- **Check:** Each of the three Links and the three wires R carries one loose sleeve.
- **If not:** After soldering, a sleeve no longer goes on. Count them now.

### Step 24.7 · Solder a back sensor to the Link and an R at each frame

- **Parts:** 3 × reed sensor with short leads from chapter 1 (S-042), the wires R from chapter 1 (S-077)
- **Tools:** soldering iron and solder
- **Picture:** required (the frame with its two sensors: Link and L through the tunnel, the back sensor on Link and R) — `img/A-24.7.png`, not rendered yet
- **Way round:** One lead of the back sensor goes to the Link, the other to R, at the ends with the sleeves. L stays free.
- **Do:** Lay each back sensor's two leads along the bare ends of the Link and R, and solder them.
- **Check:** Each frame now has two sensors that cannot be taken off it, and two long free ends, L and R. L is the longer wire.
- **If not:** If the short Link is the one left free, melt the joint on L and solder the Link there instead.

### Step 24.8 · Shrink the six sleeves over the joints

- **Parts:** none
- **Tools:** heat gun
- **Picture:** none needed
- **Warning:** Keep the hot air off the sensor, the tape and the printed frame: the frame goes soft.
- **Do:** Slide each sleeve over its joint and warm it until it grips the wire all round.
- **Check:** No bare metal shows at either end of a sleeve, and it does not slide.
- **If not:** If metal shows, wrap the gap in two turns of tape.

### Step 24.9 · Tape L and R into the groove of each post

- **Parts:** polyimide tape (S-085)
- **Tools:** steel ruler
- **Picture:** required (the frame on its side; Link and R leaving the groove to the left, 10 mm below the plate; L and R going down) — `img/A-24.9.png`, not rendered yet
- **Way round:** Lay the frame on its side, the post's groove toward you. 10 mm below the plate, Link and R turn out of the groove to the left: the side where the rib ends level with the plate. On the other side the rib stands out 2 mm. Leave 135 mm of both between the groove and the back sensor. The last strip of tape goes 80 mm above the post's foot.
- **Do:** Down the post, lay L and R side by side in the groove and stick strips of tape flat across it.
- **Check:** Below the last strip L and R hang free, and both reach past the post's foot. A light pull on L slides it under the tape: it needs that when a column is added later.
- **If not:** If a wire does not slide, the tape is pressed down onto it. Lift the tape and lay it flat across the edges of the groove.

### Step 24.10 · Cut L and R 60 mm above each post's foot

- **Parts:** none
- **Tools:** scissors, steel ruler, wire stripper
- **Picture:** none needed
- **Way round:** Lay both wires straight down the groove first, without pulling at the sensors. They were cut long on purpose: the plug has to hang at the same place on every post.
- **Do:** 60 mm above the post's foot, cut L and R off level and strip 5 mm of each.
- **Check:** Both bare ends lie side by side in the groove, 60 mm above the foot.
- **If not:** If a wire is too short to reach the mark, it is caught further up: look at the bend under the plate and at the back sensor's 135 mm.

### Step 24.11 · Solder a socket to the L and R of each post

- **Parts:** 3 × short plug lead with its socket from chapter 1 (S-084)
- **Tools:** soldering iron and solder
- **Picture:** required (the post's lower end: two joints side by side in the groove, the socket hanging below the foot) — `img/A-24.11.png`, not rendered yet
- **Way round:** Lift the two bare ends out of the groove and work beside the post. Either wire of the lead takes either L or R. The socket points down.
- **Warning:** Keep the iron off the printed post: it melts.
- **Do:** Lay the short lead's two bare ends along the bare ends of L and R, and solder them.
- **Check:** Each joint is smooth and hardly thicker than the wire. The socket hangs about 40 mm below the post's foot.
- **If not:** A thick joint does not fit the groove: melt it again and draw the iron off along the wire.

### Step 24.12 · Wrap the six joints and tape them into the grooves

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors, steel ruler
- **Picture:** none needed
- **Warning:** Use no heat-shrink here. It is thicker than the groove is deep, and the mast passes just in front of the post.
- **Do:** With two turns of tape round each joint, lay both joints in the groove and stick one strip flat across them.
- **Check:** No bare metal shows. The ruler's edge, laid along the post over the groove, touches the post all the way. A light pull on L still slides it.
- **If not:** If the ruler rocks on a joint, unwrap it, melt it flatter and wrap it again. If the two joints could touch metal to metal, wrap each one again.

**Chapter check.** Set the multimeter to beep when its two tips are joined. Push a thin needle into each of the two holes of one
frame's socket and hold the tips on the needles: it is silent. Lay one spare cover magnet (S-041) flat against each of the
frame's two sensors, over one half of the sensor and not over its middle: it beeps. Take either magnet away: it stops. Do the
same at the other two frames. A frame that stays silent has a bad joint or a broken sensor: find it now, while you can still
reach it. One that beeps with no magnet has two joints touching.

## 25. Top guide rail
<!-- source: ADR-0027 sections 2 and 3 (the rail in column lengths on the joint frames' ribs); findings T-0252 (rail pieces, ribs, tower socket), T-0296 (the order: whole rail lowered at once; the 0.2 mm step and the 0.5 mm of room in the socket are design values, B-006 measures the step), T-0308 (the reed clips) and T-0332 (the frame in two pieces); ADR-0016 Amendment 2, B3 step 4; finding T-0147 "How it goes together" -->

Parts for this chapter: 12 rail keepers with their magnets from chapter 19, glue, 2 top guide rail pieces (543 and 216 mm), 3 joint
frames with their lid sensors and 3 back sensors from chapter 24, 3 reed clips, tape. Tools: steel ruler.

The top guide rail is two pieces, one for the first two columns and one for the third. They hang from the three joint
frames: a rib under the plate of each frame's rear piece snaps into the rail's top slot, and the second frame's rib
stands in both pieces and keeps their ends in line. You put rail and frames together on a table edge and lower them
onto the wall as one. The lift tower's socket leaves the rail a little room in front and behind. One small screw
behind the socket takes up the room behind; you set it in steps 26.4 to 26.6.

The three back sensors sit in the rail's back slot. Each lies in a printed clip that you can pinch out again later, with
only its back cover off. Its two wires leave to the right, to the joint frame: the Link goes up to the strut, R goes on
down the frame's post.

From step 25.4 on, sensors hang from the frames on thin wires. Never lift a frame by a wire, and let no sensor drop.

### Step 25.1 · Slide six keepers into one slot of the two rail pieces

- **Parts:** 1 × starter piece of the top guide rail (543 mm of S-023), 1 × add-on piece of the top guide rail (216 mm of S-023), 6 × rail keeper with its magnet from chapter 19 (`bin_keeper`, P- not allocated)
- **Tools:** steel ruler
- **Picture:** required (keeper in the slot; magnet hole facing out of the slot) — `img/A-25.1.png`, not rendered yet
- **Way round:** The magnet's dot facing out of the slot. The end you slide them in from is now that piece's left end.
- **Do:** From the left end of each piece, slide keepers into one slot, four in the long piece and two in the short one.
- **Check:** From the left end to the middle of each keeper: 133, 305, 349 and 521 mm on the long piece, 22 and 194 mm on the short one `[derived from CAD: demo/cad_positions.json, "keeper_top00" to "keeper_top21"]`.
- **If not:** A keeper that will not slide is turned the wrong way in the slot. Slide it out and turn it over.

### Step 25.2 · Slide six keepers into the slot beside it

- **Parts:** 6 × rail keeper with its magnet from chapter 19 (`bin_keeper`, P- not allocated)
- **Tools:** steel ruler
- **Picture:** none needed
- **Way round:** As in step 25.1, in the slot that faces the back when the first slot faces up and the left end is at your left.
- **Do:** From the same left ends, slide keepers into the back slot, four in the long piece and two in the short one.
- **Check:** From the left end: 147, 291, 363 and 507 mm on the long piece, 36 and 180 mm on the short one `[derived from CAD: demo/cad_positions.json, "keeper_back00" to "keeper_back21"]`. On each piece two slots now hold keepers and two are empty.
- **If not:** As in step 25.1.

### Step 25.3 · Glue each of the twelve keepers where it stands

- **Parts:** instant adhesive gel (S-073)
- **Tools:** none
- **Picture:** none needed
- **Do:** At each keeper, put one drop of glue where the keeper meets the inside of the slot's lip.
- **Check:** Once the glue has set, no keeper moves when you push it along the slot with a finger.
- **If not:** Slide a loose one back to its distance and glue it again.

### Step 25.4 · Press two joint frames onto the long rail piece

- **Parts:** 2 × joint frame from chapter 24 (`bin_frame` with its strut, P- not allocated)
- **Tools:** steel ruler
- **Picture:** required (rail along the table edge, posts hanging down behind it, struts reaching forward over the table, the second frame half over the rail's end) — `img/A-25.4.png`, not rendered yet
- **Way round:** Rail along the table's back edge, top keepers up, back keepers facing off the table, left end at your left. Each frame's post hangs down behind the edge, its strut reaches forward over the table, and its back sensor hangs out to the left of the post.
- **Do:** At 317 and 533 mm from the rail's left end, press a frame's rib down into the top slot until it clicks.
- **Check:** The distances are to each frame's left edge `[derived from CAD: demo/cad_positions.json, "frame0", "frame1" and "top_guide_rail"]`. Link and R come out to the left between rail and post, not pinched. The second frame's middle is over the rail's right end. Lift a frame: the rail comes with it.
- **If not:** If a frame does not click, look for strings of plastic in the slot or on the rib. If it sits at the wrong distance, slide it along the rail. If a wire is pinched, pull the frame off and lead the wire out to the left first.

### Step 25.5 · Press the third joint frame onto the short rail piece

- **Parts:** 1 × joint frame from chapter 24 (`bin_frame` with its strut, P- not allocated)
- **Tools:** steel ruler
- **Picture:** none needed
- **Way round:** As in step 25.4.
- **Do:** At 206 mm from the short piece's left end, press the frame's rib down into the top slot until it clicks.
- **Check:** The distance is to the frame's left edge `[derived from CAD: demo/cad_positions.json, "frame2" and "top_guide_rail_2"]`. The frame's middle is over the rail's right end. Lift the frame: the rail comes with it.
- **If not:** As in step 25.4.

### Step 25.6 · Press the short rail piece up into the second frame

- **Parts:** none
- **Tools:** none
- **Picture:** required (the two rail ends meeting under the second frame's rib) — `img/A-25.6.png`, not rendered yet
- **Way round:** The short piece at the right of the long one, its keepers up and to the back like the long one's.
- **Warning:** One snap holds both rail ends. Until step 26.2 is done, never lift the rail by one end: hold both pieces.
- **Do:** Under the free half of the second frame, press the short piece's left end up onto the rib until it clicks.
- **Check:** The two ends touch. A fingernail drawn along the underside, across the joint, does not catch.
- **If not:** If there is a gap, push the two pieces together along the slot. If your nail catches, look for a burr on either cut end and file it off.

### Step 25.7 · Slide a back sensor into each of the three clips

- **Parts:** 3 × reed clip (`bin_reed_holder`, P- not allocated), 3 × back sensor from chapter 24 (S-042)
- **Tools:** none
- **Picture:** required (the tunnel's open end between the two arms; the wires trailing out) — `img/A-25.7.png`, not rendered yet
- **Way round:** The tunnel is open at one end only. The sensor goes in with its bare end first, its wires last.
- **Do:** At the clip's open end, slide the sensor between the two arms into the tunnel until it stops.
- **Check:** The whole sensor is inside the tunnel. Only its two leads come out, between the arms.
- **If not:** If it stops short, look for strings of plastic in the tunnel. Do not force it: the sensor has glass inside.

### Step 25.8 · Glue the three sensors into their clips

- **Parts:** instant adhesive gel (S-073)
- **Tools:** none
- **Picture:** none needed
- **Warning:** Glue on an arm stops it from bending, and the clip will not go into the rail. Wipe off any that runs.
- **Do:** At each tunnel's open end, put one small drop of glue where the sensor meets the plastic.
- **Check:** Once the glue has set, a light pull on the wires does not move the sensor, and both arms still bend.
- **If not:** If the sensor moves, push it back in and glue it again. If an arm is stuck, cut the glue away.

### Step 25.9 · Press the three clips into the rail's back slot

- **Parts:** none
- **Tools:** steel ruler
- **Picture:** required (the clip half way between two keepers; ears out, wires toward the joint frame) — `img/A-25.9.png`, not rendered yet
- **Way round:** Ears facing out of the slot, wires leaving to the right. Each clip goes to the left of the joint frame its wire comes from.
- **Do:** Half way between each two keepers of a column, press the clip straight into the back slot until both ends click.
- **Check:** From the rail piece's left end to the clip's left end: 201 and 417 mm on the long piece, 90 mm on the short one, each within 1.5 mm `[derived from CAD: demo/cad_positions.json, "reed_holder0" to "reed_holder2"; finding T-0308]`. A light pull does not bring it out.
- **If not:** At the wrong place, slide it along the slot. To take it out, pinch the ears at one end and lift that end, then do the same at the other.

### Step 25.10 · Tape each clip's two wires into the slot, up to the joint frame

- **Parts:** polyimide tape (S-085)
- **Tools:** none
- **Picture:** required (two wires side by side in the slot's mouth, past the keeper, to the post; the spare length folded beside the clip) — `img/A-25.10.png`, not rendered yet
- **Way round:** Fold the spare length, about 30 mm, into the slot between the clip and the keeper. The two sleeves lie there too. Put no tape over a keeper: the back cover rests on the rail there.
- **Do:** From each clip to the post, lay its two wires side by side in the mouth of the back slot and tape them there.
- **Check:** No wire or sleeve stands out past the rail's back face. Both wires pass flat in front of the keeper.
- **If not:** If the wires stand out at the keeper, they are crossed or a sleeve lies on it: lay them flat and pull the spare length back toward the clip.

### Step 25.11 · Tape each lid sensor to the top of its strut

- **Parts:** polyimide tape (S-085)
- **Tools:** none
- **Picture:** required (the leads leaving the groove straight to the left, in front of the tab, round the strut's edge; the sensor on top) — `img/A-25.11.png`, not rendered yet
- **Way round:** The leads run straight out to the strut's left edge, in front of the tab, and up round it. There they drop into a groove in the bin when the rail goes on.
- **Do:** At the front end of each strut, lead the sensor round the left edge and stick it on top with one strip.
- **Check:** Under the strut the two leads lie side by side, square to the edge and without a loop. Nothing hangs below the tabs.
- **If not:** If the leads run askew or hang loose, lift the tape, draw the sensor further over the top and stick it again.

**Chapter check.** Rail and frames lie on the table edge as one set. The top slot holds six keepers, the back slot six
keepers and three clips, and the other two slots are empty. The frames' posts hang free, each with a
socket hanging from its foot. Each strut carries its lid sensor on top.

## 26. Rail onto the wall, lids and back covers
<!-- source: findings T-0296 (the rail lowered as one set), T-0328 (the pad screw and how it is set) and T-0332 (the struts are screwed on), T-0309 (the plug's pocket in the post's foot: plug_pocket() in cad/parts/bin_shell.py); ADR-0016 Amendment 2, B3 step 5; ADR-0018 and finding T-0124 (covers on magnets) -->

Parts for this chapter: the top guide rail with its three joint frames from chapter 25, 1 screw M2 × 5, glue,
tape, and from chapter 19, each with its magnets: 1 first lid, 2 lids, 1 lift tower lid, 1 end cap lid, 1 first
back cover, 2 back covers. Tools: 1.5 mm hex key, strip of printer paper, steel ruler.

The covers lift off: lids straight up, back covers by tipping back about their foot (ADR-0018). Magnets hold them;
grooves, ribs and edges place them. Stand nothing heavier than about 450 g on a lid
`[derived from assumed: ADR-0018 Amendment 2, finding T-0188]`.

Set the screw behind the rail (steps 26.4 to 26.6) while every lid and back cover is still off. Without it the rail's
left end stays loose, and the pick head stands at a slightly different height each time it stops near the lift tower.

### Step 26.1 · Start the screw behind the lift tower's socket

- **Parts:** 1 × socket head screw M2 × 5 (F-007)
- **Tools:** 1.5 mm hex key
- **Picture:** required (the small hole in the lift tower's back wall; the pad inside the socket) — `img/A-26.1.png`, not rendered yet
- **Way round:** From behind the machine, into the small hole in the lift tower's back wall, about 17 mm below its top edge and 29 mm in from the outer wall `[derived from CAD: PAD_SCREW_UP and PAD_SCREW_X in cad/parts/bin_shell.py]`.
- **Do:** Behind the lift tower, turn the screw into the hole until its tip is level with the pad inside the socket.
- **Check:** The screw cuts its own thread, so it turns stiffly. A fingertip on the pad, inside the socket, feels no point standing out.
- **If not:** If the tip stands out, turn it back until it does not: the rail would land on it.

### Step 26.2 · Lower the rail and its three frames onto the wall

- **Parts:** none
- **Tools:** none
- **Picture:** required (left end over the socket, three posts behind the bins, the struts' tabs over their slots) — `img/A-26.2.png`, not rendered yet
- **Way round:** One hand on each rail piece, the empty slot underneath, the posts at the back, the struts to the front, the left end over the lift tower's socket. At each post's place the plug's lead comes out of the groove in the base's back wall: first bend it forward and to the left there, so that it lies in front of the post's foot and not under it.
- **Do:** Above the wall, lower the rail and frames straight down until the struts' tabs drop into their slots and the socket clicks.
- **Check:** Each strut lies flat on the bins' fronts, the leads of its sensor lie in the groove at its left, its post stands on the bases' back walls, and the rail does not lift out of the socket. At the front of each post's foot is a small notch: with a fingernail, the plug's lead goes into it.
- **If not:** A post that stands high has the plug's lead under its foot: lift that frame a little and draw the lead forward. A strut that stands high has a tab beside its slot, or a lead under it. For a tab, slide the frame a little along the rail. For a lead, undo that strut's two screws, lift its front end, lay the leads in the groove and screw it down again as in step 24.3. If the left end stands on the socket's stop, slide the rail right. If the rail stays about 3 mm high at the mast, rock the mast's top until its roller enters the slot underneath `[derived from CAD: demo/cad_positions.json, "mast_cap" and "top_guide_rail"]`.

**First build:** take reading 1.4 of B-007 here: how many struts lay flat at once, before you put any of them right.

### Step 26.3 · Push the rail toward the lift tower until it stops

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** At the end cap, push the rail's right end along its length toward the lift tower until it stops.
- **Check:** At the lift tower the rail's end touches the socket's stop. Under the second frame the two pieces still touch.
- **If not:** If a gap stays under the second frame, push the short piece alone. If the long piece will not reach the stop, look for plastic strings in the socket.

### Step 26.4 · Slide the mast to the second bin column

- **Parts:** none
- **Tools:** none
- **Picture:** required (seen from behind: the mast between the posts of the first and second joint frames) — `img/A-26.4.png`, not rendered yet
- **Way round:** From behind, hold the mast low down, just above the bases. There it leans the rail back on both frames, where it stands when the machine works.
- **Do:** From behind, slide the mast slowly along the wall until it stands half way between the first and second joint frames.
- **Check:** The mast's roller runs in the slot under the rail, and the mast stays where you leave it.
- **If not:** If it jams or the rail lifts, the roller is not in the slot: rock the mast's top as in step 26.2.

### Step 26.5 · Turn the screw in until it holds a strip of paper

- **Parts:** none
- **Tools:** 1.5 mm hex key, strip of printer paper
- **Picture:** required (the paper hanging from above between the rail's back and the pad; the key from behind) — `img/A-26.5.png`, not rendered yet
- **Way round:** The paper hangs from above behind the rail's left end, pushed down until it stops, so that the screw's tip meets it.
- **Do:** With the paper hanging between rail and pad, turn the screw in from behind until the paper drags but still pulls out.
- **Check:** The paper moves up and down with a steady drag and does not tear.
- **If not:** If the paper does not go in, the frames already hold the rail against the pad: leave the screw as step 26.1 set it and go on to step 26.7. If the screw's head reaches the wall and the paper is still loose, do step 26.4 again.

### Step 26.6 · Turn the screw a quarter turn further

- **Parts:** none
- **Tools:** 1.5 mm hex key
- **Picture:** none needed
- **Do:** With the paper pulled out, turn the screw in by one more quarter turn.
- **Check:** At the lift tower, press the rail toward the back with a finger: it does not move.
- **If not:** If it moves, turn the screw back one full turn and do step 26.5 again. If you turned too far, do the same.

### Step 26.7 · Press the five lid sensors into their pockets

- **Parts:** instant adhesive gel (S-073)
- **Tools:** none
- **Picture:** required (the pocket on top of an upper bin's front wall, near its right-hand end; the pocket in the front outer corner of the lift tower) — `img/A-26.7.png`, not rendered yet
- **Way round:** Peel the three sensors off the struts; the two others already hang in the lift tower and the end cap. In a bin: the pocket near the right-hand end of the front wall, the leads toward the strut. In the lift tower (wires T) and the end cap (wires C): the pocket in the front outer corner, the leads toward the outer wall, its wires hanging down inside. The third column's sensor stays without glue because that column can come off again; its lid holds the sensor down.
- **Warning:** Press with a fingertip and never with a tool: the sensor has glass inside.
- **Do:** Press each sensor flat into its pocket, onto one small drop of glue; at the third bin column use no glue.
- **Check:** A finger drawn across each pocket, and across the groove beside it, feels nothing standing out `[derived from CAD: lid_reed_cuts() and end_reed_cuts() in cad/parts/bin_shell.py]`.
- **If not:** If a lead stands out, lay it in the groove beside the pocket. If a sensor stands out, look for strings of plastic under it before the glue sets.

### Step 26.8 · Tape the wires T and C into their corner grooves

- **Parts:** polyimide tape (S-085)
- **Tools:** steel ruler
- **Picture:** required (seen from above into the lift tower: the groove down the outer wall, next to the front wall) — `img/A-26.8.png`, not rendered yet
- **Way round:** The groove runs down the inside of the outer wall, next to the front wall, through both levels.
- **Do:** Inside the lift tower and the end cap, lay the two wires side by side in the groove and stick tape across it.
- **Check:** Down both levels no wire and no wrapped joint stands out of the groove. Pull lightly: the wires stay in.
- **If not:** Where your hand does not reach, hold the tape on the end of the steel ruler and press it on with that.

### Step 26.9 · Lower the five lids onto the bin columns, the lift tower and the end cap

- **Parts:** 1 × first lid (`bin_lid_first`, P- not allocated), 2 × lid (`bin_lid`, P- not allocated), 1 × lift tower lid (`bin_tower_lid`, P- not allocated), 1 × end cap lid (`bin_cap_lid`, P- not allocated)
- **Tools:** none
- **Picture:** required (the rib under the lid goes into the rail's top slot) — `img/A-26.9.png`, not rendered yet
- **Way round:** On a bin column: rib underneath, at the back, so that it drops into the rail's top slot. The first lid, the longer one, goes over the column next to the lift tower. Of the two end lids, the wider is the lift tower's; each lies on the three walls of its top segment.
- **Do:** Over each bin column and over both ends, lower the lid straight down between its neighbours until it lies flat.
- **Check:** Each lid lies flat on the front and at the back, and the magnets pull it down over the last few millimetres.
- **If not:** A bin's lid that rocks has its rib outside the slot: lift it straight up and lower it again. Turn an end lid end for end: the magnets only meet one way. A lid that is pushed up, not pulled, has a magnet the wrong way round: test it as in step 19.5.

### Step 26.10 · Push each base's plug into the socket at the post's foot

- **Parts:** none
- **Tools:** none
- **Picture:** required (seen from behind, no back cover: plug and socket held in the fingers at the foot of a post) — `img/A-26.10.png`, not rendered yet
- **Way round:** From behind, peel the plug's tape off the back wall. Hold both by their housings, never by the wires.
- **Do:** Beside the foot of each of the three posts, push the plug into the socket until it stops.
- **Check:** The two housings meet with no pins showing between them, and a light pull on the housings does not part them.
- **If not:** If the plug does not go in, turn it over. A plug left apart does no harm but stops the machine: it reads "open", as if that column's lid or back cover were off.

### Step 26.11 · Lay each joined plug and its wires into the pocket in the post's foot

- **Parts:** none
- **Tools:** steel ruler
- **Picture:** required (the post's foot seen from the front left: the plug upright between the two lower bars, the spare lead folded beside it, the wires behind the three bars) — `img/A-26.11.png`, not rendered yet
- **Way round:** The pocket opens toward the front of the machine, away from you: reach round the post on the side of the lift tower. The plug stands upright between the two lower bars. The spare lead lies folded beside it, its folds upward: never more than two wires lie on top of each other behind a bar `[derived from CAD: finding T-0574]`. The bars are free at their ends toward the lift tower: slip the wires in there, one at a time. The mast stays where step 26.4 left it, away from all three posts.
- **Warning:** The mast passes 2 mm in front of the post `[derived from CAD: findings T-0362, T-0309]`. A wire that stands out is caught and torn. The bars are thin: do not bend them.
- **Do:** Into each pocket, lay the plug between the two lower bars and slip every wire behind the three bars.
- **Check:** The ruler's edge, held upright along the front of the post's foot, touches the post all the way: no wire and no housing stands out in front of it, and none hangs out at the side.
- **If not:** If the plug or the folded lead stands out, take it out and fold the lead again, beside the plug and not over it, with both folds upward. `OPEN`: whether the plug fits its pocket, and whether the three bars print whole → B-006

### Step 26.12 · Stand a back cover behind each bin column

- **Parts:** 1 × first back cover (`bin_back_first`, P- not allocated), 2 × back cover (`bin_back`, P- not allocated)
- **Tools:** none
- **Picture:** required (the foot on the base's two rear tongues; the head tips in under the lid's rear lip) — `img/A-26.12.png`, not rendered yet
- **Way round:** Bosses at the top, facing the machine. The first back cover, the wider one, goes behind the column next to the lift tower.
- **Do:** Behind each bin column, set the cover's foot on the base's two rear tongues and tip its top in against the rail.
- **Check:** The magnets pull the cover's head onto the rail, and its top edge sits under the lid's rear lip.
- **If not:** A cover that will not close has its foot off the tongues: tip it back, reseat the foot and close it again. If its middle stays out, the reed clip is too far along the slot: check it as in step 25.9.

**First build:** take readings 1.5 and 1.6 of B-007 here, with every cover on: the pull that lifts each lid, and the third column's sensor.

**Chapter check.** The machine is closed on all six sides. Lift any lid straight up and set it back: it lands in the
same place. Tip any back cover open and closed: the rail and the lids do not move.

## 27. Lift: set its home switch, and the lift stop to the switch
<!-- source: ADR-0016 Amendment 4 D4 (T-0198, T-0228, T-0418), ICD-01 sections 4 ("The ceiling at home") and 5 (the stop's row); findings T-0253, T-0301, T-0418 (how the switch is set), T-0247 and T-0460 (the tower's lid on while the cart rolls; a tower that stands low or high); cad/parts/_zhome_line.py setting_room(); piece bin_tower_stop -->

Parts for this chapter: none. Tools: feeler gauges 0.9 and 1.0 mm, 1.5 mm hex key, steel ruler, Torx screwdriver shorter than 200 mm that fits
the M3 × 8 screws.

The lift finds its zero by going up until the lever of its home switch meets something and the switch clicks. Over the bins that is a
lid; in the lift tower it is the **lift stop** from step 23.5. Both have to stop it at the same height, so the switch from step 12.12 is set
under the first lid (steps 27.1 to 27.6), and the stop is set to the switch (steps 27.7 to 27.12).

Two rules hold for the whole chapter:

- **The lift tower's lid is on whenever the mast moves.** It holds the switch's thin lever down. With the lid off, the lever stands up and
  catches on the edges beside it.
- **From the end of step 27.4 until step 27.11 is done, nobody turns the lift screw or its coupler.** The switch and the stop must be set at one
  height of the lift.

The figures here are design values that nobody has tried yet. The switch can only be set once the lids are on, so do this chapter without a
break `[derived from assumed: ADR-0016 Amendment 4 D4, ICD-01 section 4; settled by B-007, reading 1.7]`.

### Step 27.1 · Take off the first two back covers

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** Behind the machine, take off the first two back covers, tipping each one's top toward you and lifting it off its foot.
- **Check:** From behind you reach the mast and the coupler at its foot. All five lids are still on.
- **If not:** If a cover holds, pull at its top edge: only the magnets are there.

### Step 27.2 · Slide the mast to the left end of the first bin

- **Parts:** none
- **Tools:** steel ruler
- **Picture:** required (from behind: the mast just right of the joint between the lift tower and the first bin, the ruler between them) — `img/A-27.2.png`, not rendered yet
- **Way round:** *Left* is still the lift tower's end; from behind it is on your right. The beam must lie over the upper bins. If it is on the lower level, slide the mast into the lift tower first, turn the coupler until the beam is above the upper bins, and slide the mast out again.
- **Warning:** Hold the mast low down, and stop at once if anything catches.
- **Do:** From behind, slide the mast until its lift tower side stands 22 to 50 mm from the joint between lift tower and first bin.
- **Check:** The ruler reads 22 to 50 mm from the joint to the mast's near side `[derived from CAD: SET_X in cad/parts/_zhome_line.py]`.
- **If not:** If the mast does not slide, the beam rests on a bin: turn the coupler until it is clear above it. If a lid rises, the lift stands too high: turn it down until the lid lies flat.

### Step 27.3 · Lift the lid off the lift tower

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** At the left end, lift the lift tower's lid straight up off its magnets and set it aside.
- **Check:** Look down into the open lift tower and to the right, under the first lid: there is the home switch, with the ear's two screw heads toward you. The first lid is still on.
- **If not:** If the lid sticks, lift it at its front edge first. If you see no switch, the mast stands too far to the right: put the lid on again and do step 27.2 once more.

### Step 27.4 · Turn the lift up until two feelers drag under the first lid

- **Parts:** none
- **Tools:** feeler gauges 0.9 and 1.0 mm
- **Picture:** required (from the open lift tower, looking right: the two feelers together on the top of the ear, under the first lid) — `img/A-27.4.png`, not rendered yet
- **Way round:** Stand at the left end: one hand reaches the coupler from behind, the other holds the feelers. Lay the 1.0 and the 0.9 mm feeler together on the top of the ear, the thin wall at the left of the switch, with their ends pointing right, under the lid. They must lie on the ear, not on the lever, a screw or the air tube.
- **Do:** With the feelers on the ear, turn the coupler slowly so that the lift rises, until both feelers just drag.
- **Check:** The feelers slide out with a light drag, and the lid has not risen. Lay them in once more: they drag as before, so the lift has not sunk.
- **If not:** If they are pinched or the lid rises, turn back until they are loose, and come up again. One full turn moves the lift 8 mm, so the last bit is less than a quarter turn. If the lift sinks when you let go, somebody has to hold the coupler until step 27.11 is done `[assumed: it stays where you leave it; settled by B-002]`.

### Step 27.5 · Lift the home switch until it clicks

- **Parts:** none
- **Tools:** 1.5 mm hex key, feeler gauge 1.0 mm
- **Picture:** required (from the open lift tower: the key's long arm in a screw's head, its short arm in the tower; the feeler between the lever's free end and the first lid) — `img/A-27.5.png`, not rendered yet
- **Way round:** The key's long arm goes into the screws' heads, and its short arm is the handle: it turns in the open tower. Loosen both screws a little and push the switch fully down. Lay the 1.0 mm feeler alone on the lever's free end, the front one, under the lid.
- **Do:** With the key in the front and the rear screw's head in turns, lift the switch a little at a time until it clicks.
- **Check:** You stopped at the click, and the switch stands level: both screws are equally high in their slots. The first lid has not risen.
- **If not:** If you went past the click, push the switch fully down and come up anew: never set it on the way down. If it does not click at the top of its slots, look whether the feeler lies on the lever and the lift is still at its height (step 27.4). If it still does not, the switch is not the one marked `Z`. If you cannot hear the click, rest a fingertip on the switch's case and feel for it.

### Step 27.6 · Tighten the home switch's two screws

- **Parts:** none
- **Tools:** 1.5 mm hex key, feeler gauge 1.0 mm
- **Picture:** none needed
- **Way round:** The front screw first, then the rear one, each a little at a time.
- **Warning:** Tighten gently, with two fingers on the key's short arm: these are small screws through a plastic case.
- **Do:** From the open lift tower, tighten the switch's two screws without moving it.
- **Check:** Pull the feeler out: the switch clicks as it lets go. Push it in again: it clicks again.
- **If not:** If it does not click with the feeler in, the switch slipped down. If it does not let go without it, it slipped up. Loosen both screws and do step 27.5 again.

### Step 27.7 · Slide the cart gently into the lift tower

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Way round:** First put the lift tower's lid on again: the magnets pull it flat. From behind, hold the mast low down, and leave the lift at its height.
- **Warning:** Stop when the cart meets its own home switch at the end. Behind that one stand thin legs that break.
- **Do:** With the lift tower's lid on, slide the mast from behind into the lift tower until the cart's home switch clicks.
- **Check:** On the whole way you heard one click only, low down and at the very end: the cart's.
- **If not:** If the lift's switch clicks on the way, up under the lids, the lift tower stands about 1 mm lower than the first bin `[derived from assumed: ICD-01 section 4; settled by B-007, reading 1.7]`. Press the lift tower's segments and its lid down onto each other, look for a wire or a crumb between them, and slide in again. If the mast stops early, look for a wire in its way.

### Step 27.8 · Lift the lid off the lift tower again

- **Parts:** none
- **Tools:** none
- **Picture:** required (from above into the lift tower: the switch's lever under the stop's narrow tab) — `img/A-27.8.png`, not rendered yet
- **Do:** At the left end, lift the lift tower's lid straight up off its magnets and set it aside.
- **Check:** At the back of the lift tower you see the lift stop's plate from above. The lever of the lift's home switch lies under the stop's narrow tab.
- **If not:** If the lever is not under the tab, the cart is not fully in: put the lid on again and do step 27.7 once more.

### Step 27.9 · Push the lift stop fully up

- **Parts:** none
- **Tools:** Torx screwdriver shorter than 200 mm, feeler gauge 1.0 mm
- **Picture:** required (from above: the feeler between the lever's tip and the tab, the screwdriver lying inside the lift tower) — `img/A-27.9.png`, not rendered yet
- **Way round:** Reach in through the open top. Loosen the stop's two screws until it slides, and lay the 1.0 mm feeler on the tip of the lever, under the tab, once the stop is up.
- **Do:** Inside the lift tower, push the lift stop up as far as its slots let it go.
- **Check:** The feeler lies on the lever's tip under the tab, and the switch has not clicked.
- **If not:** If the switch clicks with the stop fully up, the lift tower stands a little lower than the first bin. The switch is right all the same: leave the stop at its top, skip step 27.10, and tighten it there in step 27.11.

### Step 27.10 · Lower the lift stop onto the feeler until the switch clicks

- **Parts:** none
- **Tools:** feeler gauge 1.0 mm
- **Picture:** none needed
- **Do:** With the feeler lying on the lever's tip, press the stop slowly down until the switch clicks.
- **Check:** You stopped at the click, and the stop went down by 1.5 mm at most.
- **If not:** If you went past the click, push the stop fully up again and come down anew: never set it on the way up. If it has not clicked with the stop at its lowest, the lift tower stands a little higher than the first bin: hold the stop down there and tighten it in step 27.11. If you cannot hear the click, rest a fingertip on the switch's case while you lower the stop, and feel for it `[assumed: a fingertip feels it; settled by B-007, reading 2.2]`.

### Step 27.11 · Tighten the lift stop's two screws

- **Parts:** none
- **Tools:** Torx screwdriver shorter than 200 mm, feeler gauge 1.0 mm
- **Picture:** none needed
- **Way round:** Hold the stop where it is with a finger, and turn the two screws in turns, a little at a time.
- **Do:** From inside the lift tower, tighten the stop's two screws without moving it.
- **Check:** Pull the feeler out: the switch clicks as it lets go. Push it in again: it clicks again. Only a stop held at its lowest without a click stays silent here.
- **If not:** If the switch does not let go without the feeler, the stop slipped down. If it does not click with it, the stop slipped up. Loosen both screws and do steps 27.9 and 27.10 again.

### Step 27.12 · Lower the lift tower's lid again

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** Over the lift tower, lower the lid straight down onto the three walls.
- **Check:** The lid lies flat: the stop's plate fits into the hollow in its underside, and the magnets pull it down.
- **If not:** If it rocks, it is turned end for end, or the stop stands crooked: look at step 27.11 again.

**First build:** after the chapter check below, take readings 1.7 and 1.8 of B-007: how high the lift tower stands beside the first bin, and whether the covers stay on when the closed machine is tipped. The second one takes two people.

**Chapter check.** With the lift tower's lid on, the cart rolls out of the lift tower and back in, and only its own switch clicks. Put the two
back covers on again. All lids lie at one height.

## 28. Last check before the setup guide
<!-- source: STYLE.md rule 4 (a check closes each chapter); hands over to SETUP.md; the board's own first power is steps 8.6 to 8.9, its firmware chapter 9 -->

The board had power in chapters 8 to 10, without a motor, the pump, the valve or the lights.

> OPEN: written last, from the chapter checks, with step 8.6's measurement once more when everything is connected → T-0414 (the pump, the valve and the regulator are joined there)

## Growing the machine
<!-- source: requirement R10; ADR-0027 (the wall grows one 1 × 2 column at a time) and its Amendment 1 -->

### Adding a column
<!-- source: docs/decisions/ADR-0027-wall-grows-by-columns.md; lanes/sys/findings/T-0155.md -->

This guide builds the first three columns at once. A column added later goes on a machine that is already running: that
is in the user manual, chapters 12 and 13.
