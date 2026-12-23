# Assembly guide

Status: Draft (T-0106, T-0115, T-0206, T-0257, T-0296, T-0327, T-0345, 2026-12-23). Chapters 1, 6, 7, 11, 12 and the cover sensors' part of 10 are written from the shell as drawn (`cad/parts/bin_shell.py`): three bin columns, two levels, the bases joined by pins and a snap latch (T-0187). Nothing has been printed, so every fit is `[assumed]`. The other chapters are open. Steps follow `STYLE.md` and pass `python3 lanes/docs/check_guides.py`. The wall is drawn as a starter of two columns and one column added to it (ADR-0027, T-0192); this guide builds all three at once. The top guide rail's steps follow the rail as cut per column (T-0252).

## Before you start
<!-- source: STYLE.md (reader, directions, how to read a step); release/MANIFEST.md "How the pieces combine" steps 1-3 -->

This guide takes you from a pile of printed and bought parts to a closed machine that has never been switched on.

**Directions.** *Front* is the side the trays slide out of. *Left* is the lift tower's end. *Top* is the lid. You
stand at the front.

**Space.** The finished wall is 850 mm wide and 275 mm tall. Leave 271 mm front to back: the bins are 247 mm
deep, the joint frames stand 3 mm proud of their back, the trays' lips 4 mm proud of their front, and the screen's
frame, at the lift tower, 21 mm proud of their front
`[derived from CAD: demo/cad_positions.json, "wall", "frame0", "tray0" and "screen_frame"; end cap 82 mm, T-0191]`.
Build it on a flat table where it can stay.

### Bench first, then print the wall
<!-- source: docs/decisions/ADR-0023-one-order-at-the-order-point.md, Decision point 5; lanes/sys/findings/T-0118.md -->

Run the two bench tests before you print the wall. B-001 tests the camera and lights; B-002 tests the pick head, the
pump and the lift on a few small printed parts. If a test fails, the fix costs a bought part, not a week of printing
the wall's printed pieces (the table below counts them).

> OPEN: the bench procedures B-001 and B-002 live in `human/bench/`, outside `release/`, so a builder holding only this folder cannot run them → `sys`, `qa` (proposed in finding T-0115)

### What you need on the table
<!-- source: release/bom/bom.csv, release/print/print-plan.md (does not exist yet) -->

> OPEN: the full list comes from the print plan, which does not exist, and most printed pieces have no `P-` ID yet → `cad`, `bom` (proposed in finding T-0106)

Every printed piece of the drawn machine, by the name of its file in `cad/parts/`, with the chapter that uses it
`[derived: counts from cad/assembly.py, as listed in demo/cad_positions.json; check_guides.py compares them both ways]`.
A piece drawn only as the box it must fit in is marked so; its shape is not known yet.

| Piece | File name | How many | Chapter | Looks like |
| --- | --- | --- | --- | --- |
| Lift tower base | `bin_tower_base` | 1 | 1 | A narrower tub, 120 mm wide, one pedestal, a round hole in its outer wall, two pins on its right-hand wall |
| Pi base | `bin_base_pi` | 1 | 1 | An open tub as wide as a bin, with a raised deck across its middle, four short posts for the Pi, and two holes in its left wall |
| Board base | `bin_base_board` | 1 | 1 | Like the Pi base, with four round collars on its floor and no posts |
| Base | `bin_base` | 1 | 1 | Like the Pi base, with a flat floor: no deck, no posts, no collars |
| End cap base | `bin_cap_base` | 1 | 1 | The narrowest tub, two holes in its left wall |
| Board tray | `bin_board_tray` | 1 | 3 | A flat tray with short standoffs that carries the control board in the board base; printed in PETG, not PLA |
| Camera bin | `bin_shell_cam` | 1 | 6 | Like a bin, with a narrow slot through the floor of one pocket |
| Bin | `bin_shell` | 4 | 6, 7 | Six pockets, and a long window opening in its tall front wall |
| Input/output bin | `bin_shell_io` | 1 | 7 | Like a bin, but its front has three openings for trays and no window |
| Lift tower segment | `bin_tower` | 1 | 6 | Three walls in a U, 120 mm wide, no floor, with a frame for the screen on its front |
| End cap segment | `bin_cap` | 1 | 6 | Three walls in a U, no floor |
| Top lift tower segment | `bin_tower_top` | 1 | 7 | Like the lift tower segment, with an open-topped socket at the back of its top edge |
| Top end cap segment | `bin_cap_top` | 1 | 7 | Like the end cap segment, with two small blocks at the top inside its outer wall, one near the front and one near the back; no socket |
| Assembly prop (P-011) | `bin_prop` | 1 | 7 | An upside-down T, 100 mm long and 59 mm tall: a tool, not part of the machine |
| Clip | `bin_clip` | 9 | 7 | A tiny tapered bow-tie the size of a fingertip |
| Screen frame | `screen_frame` | 1 | not written | A frame for the 5-inch screen, screwed to the front of the lift tower segment |
| Tray | `bin_tray` | 3 | 9 | A shallow open drawer with a lip at the front to pull it by |
| Window plug | `bin_plug` | 3 | 9 | A small plug with a hole through it that closes the window behind each tray switch in the input/output bin's front |
| Window pane | `bin_window` | 5 | 11 | A thin strip with round ends |
| Rail keeper | `bin_keeper` | 12 | 11 | A small block with a round hole for a magnet |
| Reed clip | `bin_reed_holder` | 3 | 11 | A sprung clip 35 mm long: a tunnel in the middle, two thin arms at each end, and small ears to pinch |
| Joint frame, rear piece | `bin_frame` | 3 | 10, 11 | A post 205 mm tall and 47 mm deep, with a short plate on top and a rib under it, one at each bin column's right edge |
| Joint frame, strut | `bin_strut` | 3 | 10 | A flat bar 218 mm long with two tabs, screwed onto the rear piece's plate |
| First lid | `bin_lid_first` | 1 | 12 | Like a lid, about 10 mm longer: it runs from the lift tower to the first joint frame |
| Lid | `bin_lid` | 2 | 12 | A flat plate as wide as a bin, with a rib underneath near the back |
| Lift tower lid | `bin_tower_lid` | 1 | 12 | A narrower lid |
| End cap lid | `bin_cap_lid` | 1 | 12 | The narrowest lid |
| First back cover | `bin_back_first` | 1 | 12 | Like a back cover, about 10 mm wider: it runs from the lift tower to the first joint frame's post |
| Back cover | `bin_back` | 2 | 12 | A flat plate as wide as a bin and as tall as the wall, with two bosses at its top |
| Track motor mount | `track_motor_mount` | 1 | 2 | An 8 mm plate under the track motor's face, with an arm |
| Cart bridge | `cart_bridge` | 1 | 2, 4 | A block about 123 mm long that grips the bought cart plate between a ledge and a tongue, with a foot for the mast and a shelf for the lift motor |
| Lift carriage | `lift_carriage` | 1 | 4 | Only the box it must fit in: not drawn yet |
| Lift nut arm | `lift_nut_arm` | 1 | 4 | Only the box it must fit in: not drawn yet |
| Mast cap | `mast_cap` | 1 | 4 | A small cap pressed onto the top of the mast, with a pin for a roller |
| Beam root block | `beam_root` | 1 | 5 | A block with two columns that carries the steel beam |
| Reach motor mount | `reach_motor_mount` | 1 | 5 | A small plate under the reach motor's face, with a flange that screws to the side of the beam's root block |
| Pick head cage (P-003) | `pick_head` | 1 | 5 | A small open cage that hangs under the beam |
| Pick head mount plate (P-003) | `pick_head_mount` | 1 | 5 | A small plate the cage hangs from |
| Pick head plunger (P-003) | `pick_head_plunger` | 1 | 5 | A short tube with two legs; the cup screws into it |
| Peel post, 2 mm (P-004) | `peel_post_2` | 2 | 5 | A tiny insert, pushed into each of the plunger's legs |
| **In all** | | **79** | | |

> OPEN: which printed pieces need supports, and with what settings each is printed: the pieces that need supports, and where, are in `lanes/qa/supports.md`; the settings are not written here yet → T-0301

### Tools you must own
<!-- source: release/guide/STYLE.md "Who we write for"; ADR-0019 section 6 and decision 8; ADR-0016 Amendment 3 (finding T-0164) and Amendment 4 (D3, D4); findings T-0147, T-0187 (the 2 mm release), T-0205 (hand cuts, the M5 tap), T-0228 (the 0.15 mm feeler) -->

Gathered from the decisions the chapters will be written from, not yet from written steps
`[derived from the decisions named in each row]`. Four pieces of rail and the mast are cut by hand from two bought
bars, and the lift screw is cut shorter: see "Cut the bought metal" below.

| Tool | For | From |
| --- | --- | --- |
| A Bambu Lab A1 | Every printed piece | `STYLE.md` |
| A metric hex key set that includes 0.9 mm, 1.5 mm, 2 mm and 2.5 mm | The screws, named as their bags are labelled; 0.9 mm for the tray switch's M2 grub screws; 1.5 mm for the M2 × 5 screws of the joint frames' struts (chapter 10) and the one that steadies the top guide rail (chapter 12); 2 mm to part two bases (chapter 1); 2.5 mm to set the wall-end switch in its slots | ADR-0016 Amendment 4, findings T-0187, T-0180, T-0328 |
| A small flat screwdriver | The power jacks' screw terminals | ADR-0019 |
| A soldering iron, solder and a heat gun for the heat-shrink (S-080) | Parts' own lugs and leads, which have no plug: about 64 joints, all at the bench before the part goes into the machine, never inside it (the cover sensors' in chapter 10; the back sensors' six joints alone take heat-shrink) | ADR-0019 section 6 |
| A multimeter | The check at the power jack, before the control board is connected: +24 V on the red wire; that each cover sensor closes (chapter 10) | ADR-0019 decision 8 |
| Feeler gauges, 0.15 mm, 0.9 mm and 1.0 mm | Setting the tray switches (0.15), the lift's home switch and its stop (1.0 + 0.9) | ADR-0016 Amendment 4, D3 and D4; finding T-0228 (0.15, was 0.25) |
| A wire stripper | Wire ends for the lever connectors; the cover sensors' 28 and 30 AWG wire (chapter 10) | ADR-0019 section 3; ICD-02 section 6 |
| Scissors | Cutting the light strip on its marks; the sensors' wires, tape and heat-shrink (chapter 10) | ADR-0019 section 4 |
| An M2 tap with a tap wrench, and a drill with the bit the tap names | Ten M2 holes in the steel beam | ADR-0016 Amendment 3, finding T-0164 |
| An M5 × 0.8 hand tap (S-075, in the parts list); the M2 tap's wrench turns it | The M5 threads in the pick head plunger's ports (chapter 5) | finding T-0205 |
| A fine-tooth hacksaw and a mitre box | Cutting the rails, the mast and the lift screw square ("Cut the bought metal", below) | finding T-0205 (C-1078) |
| A 3.2 mm drill bit and a 90° countersink | Two holes through the bought cart plate, drilled through the cart bridge's tongue as a jig (chapter 2) | finding T-0246 |
| A flat file | Taking the burr off each cut end | finding T-0205 |
| Tin snips | Cutting the shim strip from the roll (S-071) | finding T-0205 |
| A steel ruler, 300 mm or longer, and a fine marker | Marking the cuts; the sensors' wires (chapters 10 and 12); setting the rail keepers (chapter 11) | findings T-0147, T-0205 |
| A strip of printer paper, about 15 mm wide and 60 mm long | Setting the screw behind the top guide rail (chapter 12) | finding T-0328 |

> OPEN: how the three 3 mm dowel pins (one 3 × 10, F-014; two 3 × 16, F-015) are pressed into the reach's steel flat, and the 2 mm roller axle (F-016) into the mast cap, and with what → `mech` (proposed in finding T-0115; pins named by T-0205)

### Cut the bought metal
<!-- source: lanes/bom/findings/T-0205.md (C-1078: cut by hand); release/bom/bom.csv rows S-020, S-023, S-071; lengths from cad: track_rail_pieces(), top_rail_pieces() and the 236 mm mast in cad/parts/bin_shell.py and cad/tests/test_assembly.py, LENGTH in cad/bought/t8_screw.py, shim() in cad/parts/beam_root.py -->

Seven pieces are cut by hand before the chapters start. Mark each length from a square end, cut it in the mitre box,
and file the burr off. The lengths are the drawing's `[derived from CAD: the files in the source comment]`:

| Piece | Cut from | Length | Tools | Used in |
| --- | --- | --- | --- | --- |
| Track rail, starter piece | S-023, bar 1 | 543 mm | hacksaw, mitre box, file | chapter 2 |
| Top guide rail, starter piece | S-023, bar 1 | 543 mm | hacksaw, mitre box, file | chapter 11 |
| Mast | S-023, bar 1 | 236 mm | hacksaw, mitre box, file | chapter 4 |
| Track rail, add-on piece | S-023, bar 2 | 216 mm | hacksaw, mitre box, file | chapter 2 |
| Top guide rail, add-on piece | S-023, bar 2 | 216 mm | hacksaw, mitre box, file | chapter 11 |
| Lift screw | S-020, bought 200 mm long | 182 mm | hacksaw, file | chapter 4 |
| Shim strip | S-071, a roll 0.51 mm thick | 150 × 7 mm, the reach rail's length and width | tin snips, file | chapter 5 |

Bar 1 gives 543 + 543 + 236 = 1,322 mm of its 1,500, bar 2 gives 216 + 216 = 432 mm `[derived: the lengths above]`;
the rest, less the saw cuts, is spare.

> OPEN: how square a rail piece must be cut, and how the builder checks it with the steel ruler. Decided for its length: 1.5 mm too long or too short only moves the next joint by as much, inside the 12 mm that the joint's rib reaches past the seam `[derived: ADR-0027 section 2]`; nothing stands at the top guide rail's right-hand end. Where two top pieces meet, the gap must be 1 mm or less for the roller that runs under them `[derived: ADR-0027 section 2]` → `mech` (proposed in finding T-0257)

> OPEN: the mast's cut: how close to 236 mm, and which end is cut (the cap is pressed onto its top) → `mech` (proposed in finding T-0257)

> OPEN: the lift screw's cut: where to cut it so the nut still runs on from the cut end, and how to clean the thread; or no cut at all if the lift can use the screw at its bought 200 mm → `mech` (proposed in finding T-0205)

> OPEN: the shim strip's cut and how it is laid under the reach rail are written with chapter 5's steps → `docs` (proposed in finding T-0206)

### How to read a step
<!-- source: STYLE.md -->

Each step is one action. **Parts** lists what you pick up for it. **Way round**, when it is there, says how to hold
the piece. **Do** says where, then what. **Check** says how you can tell it went right. **If not** says what to do
when it did not. Do not go on past a failed check. Each chapter ends with a **Chapter check** of the whole chapter.

## 1. Bases and their joints
<!-- source: lanes/cad/findings/T-0187.md (the base joint: pins, snap latch, release hole; male at a base's right face); lanes/cad/findings/T-0183.md (the starter's bases bin_base_pi and bin_base_board); pieces bin_tower_base, bin_base_pi, bin_base_board, bin_base, bin_cap_base -->

Parts for this chapter: 1 lift tower base, 1 Pi base, 1 board base, 1 base, 1 end cap base. Tools: 2 mm hex key
(only to part two bases).

Every joint between two bases is the same. The piece on the left has two tapered pins and a small hooked arm, the
latch, on its right-hand wall. The piece on the right has two holes and a slot for them in its left-hand wall, and a
small round hole in its front wall, about halfway up, beside the joint: that hole is how the latch is released `[derived from CAD: its centre 36 mm up the 71.6 mm wall, 3 to 5.5 mm from the joint face, finding T-0276]`. So the row is built from the left.

> OPEN: each joint has two seats for the halves of a magnetic contact (Adafruit 5467); how a half is held in its seat is not drawn, and the step that fits them is not written → `cad` (proposed in finding T-0187)

### Step 1.1 · Set the lift tower base at the left end of the table

- **Parts:** 1 × lift tower base (`bin_tower_base`, P- not allocated)
- **Tools:** none
- **Picture:** required (pins and latch on the right-hand wall; the round hole in the outer wall) — `img/A-1.1.png`, not rendered yet
- **Way round:** Open side up, its whole outer wall with the round hole on the left, the pedestal toward the back.
- **Do:** At the left end of the table, set the lift tower base down with room on its right for the four other bases.
- **Check:** Two tapered pins and a small hooked arm stand out of its right-hand wall.
- **If not:** If the pins point left, turn the base round. If there are no pins, you are holding the end cap base: the lift tower base is the wider of the two end pieces.

### Step 1.2 · Push the Pi base onto the lift tower base's pins

- **Parts:** 1 × Pi base (`bin_base_pi`, P- not allocated)
- **Tools:** none
- **Picture:** required (which base is the Pi base; the two holes face the pins) — `img/A-1.2.png`, not rendered yet
- **Way round:** Open side up, the pedestals toward the back, the wall with two holes toward the lift tower base.
- **Do:** From the right, slide the Pi base along the table onto the two pins until the latch clicks.
- **Check:** The two front walls make one straight line with no gap at the joint, and a pull by hand does not part them.
- **If not:** If the latch does not click, look for strings of plastic on the pins and in their holes. To part the two bases, press a 2 mm hex key into the small round hole in the front of the right-hand base, halfway up beside the joint, and pull. `[assumed remedy; no joint has been printed]`

### Step 1.3 · Push the board base onto the Pi base's pins

- **Parts:** 1 × board base (`bin_base_board`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Way round:** As in step 1.2: the four round collars on its floor toward the front.
- **Do:** From the right, slide the board base along the table onto the Pi base's two pins until the latch clicks.
- **Check:** As in step 1.2: one straight front, no gap, and the joint holds when pulled.
- **If not:** As in step 1.2.

### Step 1.4 · Push the base onto the board base's pins

- **Parts:** 1 × base (`bin_base`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Way round:** As in step 1.2.
- **Do:** From the right, slide the base along the table onto the board base's two pins until the latch clicks.
- **Check:** As in step 1.2: one straight front, no gap, and the joint holds when pulled.
- **If not:** As in step 1.2.

### Step 1.5 · Push the end cap base onto the last base's pins

- **Parts:** 1 × end cap base (`bin_cap_base`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Way round:** Open side up, its whole side wall on the outside.
- **Do:** From the right, slide the end cap base along the table onto the last base's two pins until the latch clicks.
- **Check:** At the back, one open channel runs through all five pieces and is closed at both ends.
- **If not:** If the end cap base will not go onto the pins, turn it round so the wall with two holes faces the row.

**Chapter check.** Push the left end of the row along the table: all five pieces move as one. At each of the four
joints the front is one straight line with no gap, and a small round hole shows halfway up the front of the right-hand
piece, beside the joint.

## 2. Track rail and cart
<!-- source: ADR-0016 Amendment 2, B3 assembly order step 1; ADR-0027 (the rail in pieces, one per column) -->

> OPEN: the order is decided (on the bench, slide the cart onto the track rail from its end; lower rail and cart onto the saddles until the snaps click; push the rail against the stop in the tower base), and the rail pieces are drawn (543 and 216 mm, T-0187); the cart bridge that the track motor mount hangs from is not. Decided for it: the bridge's tongue is the jig for two 3.2 mm holes drilled through the bought cart plate and countersunk 90° to 6.7 mm `[decided: ADR-0016 Amendment 3 C7, finding T-0246]` → T-0248, then `docs` (proposed in finding T-0257)

## 3. Inside the base: control board, Pi, pump and valve
<!-- source: lanes/mech/base_layout.py (T-0089); ICD-02 sections 7 and 8; ADR-0019 -->

> OPEN: where everything sits is decided (T-0089, T-0159) and drawn in the bases: the Pi's posts, the board tray on the board base's collars, the plug and cord holes (T-0183); the steps are not written → `docs` (proposed in finding T-0257)

## 4. Retriever: mast and lift
<!-- source: docs/ARCHITECTURE.md "The retriever"; ADR-0016 Amendment 2, B3 step 2 (the mast, with the lift carriage on it and the cap pressed into its top, onto the cart) -->

> OPEN: the mast cap and the cart bridge are drawn (`mast_cap`, T-0147; `cart_bridge`, T-0248); the lift carriage is not drawn as a part; the steps are not written → T-0292

> OPEN: to be written as steps now that T-0248 has drawn the cart bridge (ADR-0016 Amendment 3 C7): the mast's lower end goes into the bridge foot's socket; **as drawn it is held by two M5 screws into T-nuts in the mast's front slot, not by one M5 into the mast's end bore** (finding T-0248; mech confirms in T-0286) → T-0292

> OPEN: decided (ADR-0016 Amendment 4 D4, ICD-01 section 4): the lift's home switch is set under column 0's top-level lid, so after chapter 12. With a 1.0 + 0.9 mm feeler stack just dragging between the lift's band and the lid, a 1.0 mm feeler on the lever's tip, the switch is raised in its slots from below until it trips (from the open side: if it goes past, drop it well below and raise it again). The slotted stop tab in the well is then lowered onto the same feeler until the switch trips `[decided: ADR-0016 Amendment 4 D4, ICD-01 section 4]`. Use for it the D2F whose lever trips highest of the four (finding T-0228). The tab and the switch's seat are being drawn (T-0253, T-0254); where these steps go, and how the trip is seen, are not written → `docs` (proposed in finding T-0206)

## 5. Retriever: beam, reach and pick head
<!-- source: ADR-0016 Amendment 3 (reach: MGN7H rail on a steel flat, NEMA 11, three idler pairs; T-0168); T-0060 (pick head) -->

> OPEN: the reach and the pick head are drawn (T-0168, T-0060); the steps, including the ten tapped M2 holes `[decided: ADR-0016 Amendment 3, finding T-0164]`, the M5 ports in the plunger (S-075) and the pressed pins (F-014, F-015), are not written. Decided for them (ADR-0016 Amendment 3 C7): a drop of retaining compound on each idler pin before its bearings go on. Which goes first, the reach motor onto its mount or the mount's flange onto the beam root block, is being corrected (the motor hides the flange's screws) → T-0286, T-0248, then `docs` (proposed in finding T-0206)

## 6. Bottom level: bins, lift tower and end cap
<!-- source: T-0067: "bottom bins and tower and cap segments"; ADR-0016 Amendment 2, B3 step 3; finding T-0183 (bin_shell_cam on column 0, level 0) -->

Parts for this chapter: 1 camera bin, 2 bins, 1 lift tower segment, 1 end cap segment. Tools: none.

Keep the input/output bin, the one with three tray openings, for chapter 7. It can only go on the top level.

### Step 6.1 · Set a bin on the Pi base, the board base and the base

- **Parts:** 1 × camera bin (`bin_shell_cam`, P- not allocated), 2 × bin (`bin_shell`, P- not allocated)
- **Tools:** none
- **Picture:** required (window to the front; grooves over the two tongues; the camera bin next to the lift tower) — `img/A-6.1.png`, not rendered yet
- **Way round:** Pockets up, window to the front. The camera bin, the one with a slot through a pocket's floor, goes on the Pi base, next to the lift tower.
- **Do:** On each base, lower a bin so the two short grooves under its front wall drop over the two tongues on the base's front wall.
- **Check:** The front of each of the three bins is flush with the front of its base. A bin does not slide left or right, and does not rock when you press down on its middle.
- **If not:** If it slides, the grooves have missed the tongues: lift the bin and set it down again a little further back or forward. If it rocks, look for a joint below it that is not pushed fully home (step 1.2).

### Step 6.2 · Stand the lift tower segment on the lift tower base

- **Parts:** 1 × lift tower segment (`bin_tower`, P- not allocated)
- **Tools:** none
- **Picture:** required (which edge is up; open side toward the bins) — `img/A-6.2.png`, not rendered yet
- **Way round:** Open side toward the bins, grooved edge down, the screen frame on the front.
- **Do:** On the lift tower base, stand the lift tower segment so its grooves drop over the tongues on the base's three walls.
- **Check:** Tongues show along the segment's top edge. Its front wall is flush with the front of the first bin, and its outer wall is flush with the outside of the base.
- **If not:** If the top edge shows grooves instead of tongues, the segment is upside down. Turn it over.

### Step 6.3 · Stand the end cap segment on the end cap base

- **Parts:** 1 × end cap segment (`bin_cap`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Way round:** Open side toward the bins, grooved edge down.
- **Do:** On the end cap base, stand the end cap segment so its grooves drop over the tongues on the base.
- **Check:** Tongues show along its top edge. Its front wall is flush with the front of the last bin.
- **If not:** Turn it over, as in step 6.2.

**Chapter check.** From the front you see one flat face from the lift tower to the end cap, with three windows.
From above, the space behind the bins is open from one end wall to the other, and the back is open.

## 7. Upper level: bins, clips and top segments
<!-- source: T-0067: "upper bins, three clips each"; ADR-0016 Amendment 1, A2 ("Standing before it is fastened": the prop) and Amendment 2, B3 step 3; the input/output bin goes on the top level -->

Parts for this chapter: 1 input/output bin, 2 bins, 9 clips, 1 assembly prop, 1 top lift tower segment, 1 top end
cap segment. Tools: none.

An upper bin stands only on a strip along the front of the bin below. Until its three clips are in, the prop holds
it level. The back of the machine stays open in this chapter: the prop comes out that way.

### Step 7.1 · Stand the prop across the left-hand bin's rear pockets

- **Parts:** 1 × assembly prop (`bin_prop`, P-011)
- **Tools:** none
- **Picture:** required (where the prop stands; which way up) — `img/A-7.1.png`, not rendered yet
- **Way round:** Wide foot down, running left to right, the tall web upright.
- **Do:** On the bin next to the lift tower, stand the prop on the walls of the rear row of pockets, in the middle.
- **Check:** The prop stands by itself and does not rock. Its foot rests on pocket walls, not down inside a pocket.
- **If not:** Move it along until the foot spans the walls between two pockets.

### Step 7.2 · Set the input/output bin on the prop and the bin below

- **Parts:** 1 × input/output bin (`bin_shell_io`, P- not allocated)
- **Tools:** none
- **Picture:** required (which bin; grooves over the tongues on the bin below) — `img/A-7.2.png`, not rendered yet
- **Way round:** Tray openings to the front.
- **Warning:** The prop holds the bin from below only. A knock from the front tips it backward. Keep a hand near it until step 7.3 is done.
- **Do:** On the bin with the prop, lower the input/output bin so the grooves under its front wall drop over the two tongues below.
- **Check:** The two front faces are flush, the upper bin does not slide left or right, and it rests on the prop without rocking.
- **If not:** Lift it and set it down again until the grooves find the tongues.

### Step 7.3 · Push three clips into the joint under the new bin

- **Parts:** 3 × clip (`bin_clip`, P- not allocated)
- **Tools:** none
- **Picture:** required (three small bow-tie slots across the joint; narrow end goes in first) — `img/A-7.3.png`, not rendered yet
- **Way round:** Narrow end first.
- **Do:** Where the new bin meets the bin below, push a clip by thumb into each of the three front slots until it stops.
- **Check:** Each clip stops a little inside the front face `[assumed: about 1 mm; no clip has been printed]`.
- **If not:** A clip that stops proud of the face is in narrow end last. Pull it out with a fingernail and turn it round.

### Step 7.4 · Pull the prop out through the back

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** From behind the machine, slide the prop backward off the pocket walls and out of the corridor.
- **Check:** The upper bin stays level with nothing under its back. Press down on its back edge: the front does not lift.
- **If not:** `OPEN`: whether the clipped joint carries a full bin is not known → B-005 (T-0095)

Do steps 7.1 to 7.4 twice more for the two other bins, each on a lower bin that has nothing on it yet.

### Step 7.5 · Stand the top lift tower segment on the lift tower segment

- **Parts:** 1 × top lift tower segment (`bin_tower_top`, P- not allocated)
- **Tools:** none
- **Picture:** required (top segment, not a second lower one; socket at the back, on top) — `img/A-7.5.png`, not rendered yet
- **Way round:** Open side toward the bins, grooved edge down, the socket at the back of the top edge.
- **Do:** On top of the lift tower segment, stand the top segment so its grooves drop over the tongues.
- **Check:** The two segments make one flat outer wall. At the back of the top edge, a socket stands open toward the sky.
- **If not:** If there is no socket on top, you are holding the end cap's top segment or the piece is upside down.

### Step 7.6 · Stand the top end cap segment on the end cap segment

- **Parts:** 1 × top end cap segment (`bin_cap_top`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Way round:** Open side toward the bins, grooved edge down, the two small blocks at the top.
- **Do:** On top of the end cap segment, stand the top segment so its grooves drop over the tongues.
- **Check:** The two segments make one flat outer wall. The top edge carries no socket: the top guide rail does not reach into the end cap.
- **If not:** Turn it over, as in step 6.2.

**Chapter check.** The front and both ends are closed to the full height; the back and the top are open. No upper
bin moves when you press down on its back edge. One socket stands open toward the sky, at the back of the lift tower.

## 8. Photo station: camera and lights
<!-- source: ADR-0013, docs/ARCHITECTURE.md section 3. Position decided (7 over 1 by column), heights not (T-0088) -->

> OPEN: the heights are not settled and nothing is drawn → T-0088, T-0061

## 9. Trays and tray switches
<!-- source: ADR-0016 Amendment 4 (magnet pair, 4 mm lip, no pop); docs/ARCHITECTURE.md (three trays, seated switches) -->

> OPEN: the tray seat of ADR-0016 Amendment 4 is not drawn → T-0182

## 10. Cables and tube
<!-- source: ADR-0019 (wiring and protection); ICD-02 section 8 (W01 to W23); the cover sensors: ICD-02 section 6 ("Reed leads and their joints", "Order at a joint frame"), lanes/elec/scripts/cable_runs.py, findings T-0289, T-0332; pieces bin_frame, bin_strut -->

> OPEN: the wiring is designed (ICD-02 section 8; ADR-0019, T-0194, T-0243), and of this chapter only the cover sensors' part is written; the rest needs chapters of its own. Decided for it: every power wire is 18 AWG `[decided: ADR-0019 decision 2]`; every soldered joint, about 64 (eight switches, eight reeds, the joint contacts), is made at the bench before the part goes into the machine, never inside it `[derived: ADR-0019 section 6]`; the jack, fuse and power run are wired with the board end free, and a meter on the two free ends reads +24 V on red before they go into the board's `POWER IN` `[decided: ADR-0019 decision 8]` → `docs` (proposed in finding T-0206)

> OPEN: the switches' wiring. Each of the five switches on the control board (X, Y and Z home, the cup, the wall end) is soldered on its common (C) and normally-closed (NC) lugs, so a broken wire reads as pressed and the machine stops; the three tray switches on the Pi use the contact that is closed while the tray is home `[decided: ADR-0019 decision 11, ICD-02 sections 2 and 3; the firmware reads them so since T-0244]`. Which lug is which on the D2F, and the step that checks it with the meter, are not written → `docs` (proposed in finding T-0257)

> OPEN: the joins. Every join between a part's run and the short pre-crimped lead at the board (S-055) is a lever connector: WAGO 221-412 (S-058) for two wires, 23 of them always and up to 33, and 221-413 (S-060) for three, two of them, where the light regulator's output meets the two strip clips (`W09`) `[derived: ADR-0019 section 3's count]`. A lead thinner than 24 AWG is stripped twice the length and folded back before it goes in. A join sits only where the wire is clamped on both sides; none rides in a cable chain. The steps are not written → `docs` (proposed in finding T-0257)

Parts for this chapter: 8 reed sensors, sensor wire, 3 joint frame rear pieces, 3 joint frame struts, 6 screws M2 × 5,
polyimide tape, heat-shrink, 2 cover magnets for the chapter check. Tools: scissors, steel ruler, wire stripper,
soldering iron and solder, 1.5 mm hex key, heat gun, multimeter.

A reed sensor is a switch in glass that closes when a magnet comes near. Every cover has one: three **back sensors** for
the back covers, and five **lid sensors** for the three bin lids, the lift tower lid and the end cap lid. If a cover comes
off, its sensor opens and the machine stops.

Each joint frame is two prints: the **rear piece** (a post, with a short plate and a rib on top) and the **strut** in
front of it. From step 10.6 on they are one L, and "joint frame" means both. Each frame carries the lid sensor and the
back sensor of the bin column on its left. Do all of this on the bench. Nothing is soldered in the machine.

Cut the wires for the sensors to these lengths:

| Wire | How many | Length | From | To |
| --- | --- | --- | --- | --- |
| L | 3 | 1450 mm | a bin column's lid sensor | the joint at the column's left |
| Link | 3 | 650 mm | a bin column's lid sensor | the same column's back sensor |
| R | 3 | 900 mm | a bin column's back sensor | the joint at the column's right |
| T | 2 | 700 mm | the lift tower's lid sensor | the joint at the tower's right |
| C | 2 | 600 mm | the end cap's lid sensor | the joint at the end cap's left |

The wire lengths, and the distances in steps 10.1, 10.3, 10.8, 10.9 and 10.12, are design values that nobody has tried yet
`[derived from assumed: ICD-02 section 6 and lanes/elec/scripts/cable_runs.py, whose routing factor is a guess; places from CAD]`.

> OPEN: how the free ends of the wires L, R, T and C, and the wires that run straight from joint to joint, meet the magnetic contacts in the bases; no plug or connector between them is named → T-0362

### Step 10.1 · Cut the leads of the eight reed sensors

- **Parts:** 8 × reed sensor (S-042)
- **Tools:** scissors, steel ruler
- **Picture:** none needed
- **Way round:** Measure from the sensor's body. Both leads of one sensor get the same length.
- **Warning:** Do not bend a lead right at the body, and never squeeze the body: it has glass inside.
- **Do:** Cut both leads of five sensors to 60 mm, and both leads of the other three to 40 mm.
- **Check:** Five sensors have long leads: these are the lid sensors. Three have short leads: these are the back sensors.
- **If not:** A lead cut too short cannot be used. Take a new sensor: the parts list has two spare.

### Step 10.2 · Cut the thirteen sensor wires

- **Parts:** 28 AWG sensor wire (S-077)
- **Tools:** scissors, steel ruler
- **Picture:** none needed
- **Do:** Cut the wires in the table above, and lay each kind in a heap of its own.
- **Check:** Side by side, the wires of one heap are equally long. There are three each of L, Link and R, and two each of T and C.
- **If not:** All the wire is black. If two got mixed up, measure them: every kind has its own length.

### Step 10.3 · Strip the ends of the wires and the leads

- **Parts:** none
- **Tools:** wire stripper
- **Picture:** none needed
- **Do:** At both ends of every wire and at the end of every lead, strip off about 5 mm of insulation.
- **Check:** Bare strands show at every end, and none is cut off or sticks out sideways.
- **If not:** If strands came off with the insulation, use the stripper's next larger notch. On a wire, cut the end off and strip again. On a lead, strip a little further back.

### Step 10.4 · Solder two wires to each of the five lid sensors

- **Parts:** none
- **Tools:** soldering iron and solder
- **Picture:** required (the lead's and the wire's bare ends side by side, pointing opposite ways) — `img/A-10.4.png`, not rendered yet
- **Way round:** Three sensors get one wire L and one Link each. The fourth gets both wires T, the fifth both wires C. Either lead takes either wire.
- **Do:** Lay each lead's bare end along the bare end of its wire, and solder the two together.
- **Check:** Each joint is smooth, hardly thicker than the wire, and holds when you pull lightly.
- **If not:** If a joint is a blob or has a spike, melt it again and draw the iron off along the wire. A thick joint does not fit its groove.

### Step 10.5 · Wrap each of the ten joints in tape

- **Parts:** polyimide tape (S- not allocated)
- **Tools:** scissors
- **Picture:** none needed
- **Warning:** Use no heat-shrink here. It is thicker than the groove is deep, and the retriever's beam passes just under it.
- **Do:** Around each of the ten joints, wrap two turns of tape.
- **Check:** No bare metal shows, and the two joints of a sensor cannot touch metal to metal.
- **If not:** Peel the tape off and wrap again. Do not add a third turn.

### Step 10.6 · Screw a strut onto each of the three rear pieces

- **Parts:** 3 × joint frame rear piece (`bin_frame`, P- not allocated), 3 × joint frame strut (`bin_strut`, P- not allocated), 6 × socket head screw M2 × 5 (F-007)
- **Tools:** 1.5 mm hex key
- **Picture:** required (both pieces on their sides; the strut's thin end on the plate, its ridge in the plate's groove; the two screws) — `img/A-10.6.png`, not rendered yet
- **Way round:** Lay both pieces on their sides, so that they make an L. The strut's thin end lies on the plate, on the side away from the post, with its ridge in the plate's groove. The strut's two tabs point the same way as the post.
- **Warning:** A strut that is only laid in works loose, and the pick head then stands at a slightly different place each time.
- **Do:** Through the two holes in the strut's thin end, turn two screws into each plate until their heads touch.
- **Check:** The screws cut their own thread, so they turn stiffly. Post and strut do not rock against each other.
- **If not:** If they rock, the ridge is beside its groove: take the screws out, slide the strut until the ridge drops in, and screw again.

### Step 10.7 · Lead both wires of a lid sensor through each frame's tunnel

- **Parts:** none
- **Tools:** none
- **Picture:** required (the frame upside down: the groove along the strut, the short tunnel over the rib, the groove down the post) — `img/A-10.7.png`, not rendered yet
- **Way round:** Stand the frame upside down, the strut's top on the table and the post pointing up. A groove runs along the strut. Between plate and rib it becomes a short tunnel. Take a sensor with the wires L and Link.
- **Do:** From the strut's side, push the free ends of L and Link through the tunnel, and draw them on toward the post.
- **Check:** Both wires come out at the post. The sensor is still at the strut's front end: it is too thick to go through.
- **If not:** If a wire stops inside, turn it a little as you push, or send the wires through one after the other.

### Step 10.8 · Tape the wires into the groove of each strut

- **Parts:** polyimide tape (S- not allocated)
- **Tools:** steel ruler
- **Picture:** required (wires side by side in the groove; tape across it in four places; the leads leaving at the front end) — `img/A-10.8.png`, not rendered yet
- **Way round:** The frame is still upside down. At the front end the leads leave the groove, with 36 mm free between groove and sensor. Put no tape within 20 mm of the front end, or on the plate.
- **Do:** Along the strut, press the two wires side by side into the groove and stick short strips of tape across it.
- **Check:** Lay the ruler's edge along the strut, over the groove: it touches the strut all the way. The wrapped joints lie in the groove, about 25 mm from its front end.
- **If not:** If the ruler rocks on a joint, press the joint flat into the groove. If it still rocks, unwrap that joint, melt it flatter and wrap it again: the beam would hit it.

### Step 10.9 · Slide a sleeve of heat-shrink onto each Link and each R

- **Parts:** 3/32 inch heat-shrink (S-080)
- **Tools:** scissors
- **Picture:** none needed
- **Way round:** On the Link, the shorter of the two wires that came through the tunnel, at its free end. On R, at either end.
- **Do:** Cut six sleeves 15 mm long, and slide one onto each wire, well away from the bare end.
- **Check:** Each of the three Links and the three wires R carries one loose sleeve.
- **If not:** After soldering, a sleeve no longer goes on. Count them now.

### Step 10.10 · Solder a back sensor to the Link and an R at each frame

- **Parts:** none
- **Tools:** soldering iron and solder
- **Picture:** required (the frame with its two sensors: Link and L through the tunnel, the back sensor on Link and R) — `img/A-10.10.png`, not rendered yet
- **Way round:** One lead of the back sensor goes to the Link, the other to R, at the ends with the sleeves. L stays free.
- **Do:** Lay each back sensor's two leads along the bare ends of the Link and R, and solder them.
- **Check:** Each frame now has two sensors that cannot be taken off it, and two long free ends, L and R. L is the longer wire.
- **If not:** If the short Link is the one left free, melt the joint on L and solder the Link there instead.

### Step 10.11 · Shrink the six sleeves over the joints

- **Parts:** none
- **Tools:** heat gun
- **Picture:** none needed
- **Warning:** Keep the hot air off the sensor, the tape and the printed frame: the frame goes soft.
- **Do:** Slide each sleeve over its joint and warm it until it grips the wire all round.
- **Check:** No bare metal shows at either end of a sleeve, and it does not slide.
- **If not:** If metal shows, wrap the gap in two turns of tape.

### Step 10.12 · Tape L and R into the groove of each post

- **Parts:** polyimide tape (S- not allocated)
- **Tools:** steel ruler
- **Picture:** required (the frame on its side; Link and R leaving the groove to the left, 10 mm below the plate; L and R going down) — `img/A-10.12.png`, not rendered yet
- **Way round:** Lay the frame on its side, the post's groove toward you. 10 mm below the plate, Link and R turn out of the groove to the left: the side where the rib ends level with the plate. On the other side the rib stands out 2 mm. Leave 135 mm of both between the groove and the back sensor.
- **Do:** Down the post, lay L and R side by side in the groove and stick strips of tape flat across it.
- **Check:** L and R leave the groove at the post's foot. A light pull on L slides it under the tape: it needs that when a column is added later.
- **If not:** If a wire does not slide, the tape is pressed down onto it. Lift the tape and lay it flat across the edges of the groove.

**Chapter check.** Set the multimeter to beep when its two tips are joined, and hold them on the bare ends of L and R
of one frame: it is silent. Lay one spare cover magnet (S-041) flat against each of the frame's two sensors, over one
half of the sensor and not over its middle: it beeps. Take either magnet away: it stops. Stick a flag of tape with its
letter on each of the two ends, and do the same at the other two frames. Check the two sensors with the wires T and C
with one magnet each. A sensor that stays silent has a bad joint or is broken: find it now, while you can still reach
it.

## 11. Window panes and top guide rail
<!-- source: ADR-0027 sections 2 and 3 (the rail in column lengths on the joint frames' ribs); findings T-0252 (rail pieces, ribs, tower socket), T-0296 (the order: whole rail lowered at once; the 0.2 mm step and the 0.5 mm of room in the socket are design values, B-006 measures the step), T-0308 (the reed clips) and T-0332 (the frame in two pieces); ADR-0016 Amendment 2, B3 step 4; finding T-0147 "How it goes together"; piece bin_window -->

Parts for this chapter: 5 window panes, 12 rail keepers, glue, 2 top guide rail pieces (543 and 216 mm), 3 joint
frames with their sensors from chapter 10, 3 reed clips, tape. Tools: steel ruler.

The top guide rail is two pieces, one for the first two columns and one for the third. They hang from the three joint
frames: a rib under the plate of each frame's rear piece snaps into the rail's top slot, and the second frame's rib
stands in both pieces and keeps their ends in line. You put rail and frames together on a table edge and lower them
onto the wall as one. The lift tower's socket leaves the rail a little room in front and behind. One small screw
behind the socket takes up the room behind; you set it in steps 12.4 to 12.6.

The three back sensors sit in the rail's back slot. Each lies in a printed clip that you can pinch out again later, with
only its back cover off. Its two wires leave to the right, to the joint frame: the Link goes up to the strut, R goes on
down the frame's post.

From step 11.4 on, sensors hang from the frames on thin wires. Never lift a frame by a wire, and let no sensor drop.

> OPEN: where the wires L and R go on from the foot of each joint frame's post: the bases have no channel for them yet, so as drawn the post would stand on them in step 12.2 → T-0309

> OPEN: what holds a window pane. A ledge is drawn for it to be glued to, and no glue is named → `cad`, `bom` (proposed in finding T-0106)

> OPEN: the 32 magnets in the lids, back covers, keepers and top segments: which of each pair goes in first, and the tape trick that sets the second one the right way round (ADR-0018) for each piece → `docs`, after T-0188 settles the lids (proposed in finding T-0115)

### Step 11.1 · Slide six keepers into one slot of the two rail pieces

- **Parts:** 1 × starter piece of the top guide rail (543 mm of S-023), 1 × add-on piece of the top guide rail (216 mm of S-023), 6 × rail keeper with its magnet in (`bin_keeper`, P- not allocated)
- **Tools:** steel ruler
- **Picture:** required (keeper in the slot; magnet hole facing out of the slot) — `img/A-11.1.png`, not rendered yet
- **Way round:** Magnet facing the slot's opening. The end you slide them in from is now that piece's left end.
- **Do:** From the left end of each piece, slide keepers into one slot, four in the long piece and two in the short one.
- **Check:** From the left end to the middle of each keeper: 133, 305, 349 and 521 mm on the long piece, 22 and 194 mm on the short one `[derived from CAD: demo/cad_positions.json, "keeper_top00" to "keeper_top21"]`.
- **If not:** A keeper that will not slide is turned the wrong way in the slot. Slide it out and turn it over.

### Step 11.2 · Slide six keepers into the slot beside it

- **Parts:** 6 × rail keeper with its magnet in (`bin_keeper`, P- not allocated)
- **Tools:** steel ruler
- **Picture:** none needed
- **Way round:** As in step 11.1, in the slot that faces the back when the first slot faces up and the left end is at your left.
- **Do:** From the same left ends, slide keepers into the back slot, four in the long piece and two in the short one.
- **Check:** From the left end: 147, 291, 363 and 507 mm on the long piece, 36 and 180 mm on the short one `[derived from CAD: demo/cad_positions.json, "keeper_back00" to "keeper_back21"]`. On each piece two slots now hold keepers and two are empty.
- **If not:** As in step 11.1.

### Step 11.3 · Glue each of the twelve keepers where it stands

- **Parts:** instant adhesive gel (S-073)
- **Tools:** none
- **Picture:** none needed
- **Do:** At each keeper, put one drop of glue where the keeper meets the inside of the slot's lip.
- **Check:** Once the glue has set, no keeper moves when you push it along the slot with a finger.
- **If not:** Slide a loose one back to its distance and glue it again.

### Step 11.4 · Press two joint frames onto the long rail piece

- **Parts:** 2 × joint frame from chapter 10 (`bin_frame` with its strut, P- not allocated)
- **Tools:** steel ruler
- **Picture:** required (rail along the table edge, posts hanging down behind it, struts reaching forward over the table, the second frame half over the rail's end) — `img/A-11.4.png`, not rendered yet
- **Way round:** Rail along the table's back edge, top keepers up, back keepers facing off the table, left end at your left. Each frame's post hangs down behind the edge, its strut reaches forward over the table, and its back sensor hangs out to the left of the post.
- **Do:** At 317 and 533 mm from the rail's left end, press a frame's rib down into the top slot until it clicks.
- **Check:** The distances are to each frame's left edge `[derived from CAD: demo/cad_positions.json, "frame0", "frame1" and "top_guide_rail"]`. Link and R come out to the left between rail and post, not pinched. The second frame's middle is over the rail's right end. Lift a frame: the rail comes with it.
- **If not:** If a frame does not click, look for strings of plastic in the slot or on the rib. If it sits at the wrong distance, slide it along the rail. If a wire is pinched, pull the frame off and lead the wire out to the left first.

### Step 11.5 · Press the third joint frame onto the short rail piece

- **Parts:** 1 × joint frame from chapter 10 (`bin_frame` with its strut, P- not allocated)
- **Tools:** steel ruler
- **Picture:** none needed
- **Way round:** As in step 11.4.
- **Do:** At 206 mm from the short piece's left end, press the frame's rib down into the top slot until it clicks.
- **Check:** The distance is to the frame's left edge `[derived from CAD: demo/cad_positions.json, "frame2" and "top_guide_rail_2"]`. The frame's middle is over the rail's right end. Lift the frame: the rail comes with it.
- **If not:** As in step 11.4.

### Step 11.6 · Press the short rail piece up into the second frame

- **Parts:** none
- **Tools:** none
- **Picture:** required (the two rail ends meeting under the second frame's rib) — `img/A-11.6.png`, not rendered yet
- **Way round:** The short piece at the right of the long one, its keepers up and to the back like the long one's.
- **Warning:** One snap holds both rail ends. Until step 12.2 is done, never lift the rail by one end: hold both pieces.
- **Do:** Under the free half of the second frame, press the short piece's left end up onto the rib until it clicks.
- **Check:** The two ends touch. A fingernail drawn along the underside, across the joint, does not catch.
- **If not:** If there is a gap, push the two pieces together along the slot. If your nail catches, look for a burr on either cut end and file it off.

### Step 11.7 · Slide a back sensor into each of the three clips

- **Parts:** 3 × reed clip (`bin_reed_holder`, P- not allocated), 3 × back sensor from chapter 10 (S-042)
- **Tools:** none
- **Picture:** required (the tunnel's open end between the two arms; the wires trailing out) — `img/A-11.7.png`, not rendered yet
- **Way round:** The tunnel is open at one end only. The sensor goes in with its bare end first, its wires last.
- **Do:** At the clip's open end, slide the sensor between the two arms into the tunnel until it stops.
- **Check:** The whole sensor is inside the tunnel. Only its two leads come out, between the arms.
- **If not:** If it stops short, look for strings of plastic in the tunnel. Do not force it: the sensor has glass inside.

### Step 11.8 · Glue the three sensors into their clips

- **Parts:** instant adhesive gel (S-073)
- **Tools:** none
- **Picture:** none needed
- **Warning:** Glue on an arm stops it from bending, and the clip will not go into the rail. Wipe off any that runs.
- **Do:** At each tunnel's open end, put one small drop of glue where the sensor meets the plastic.
- **Check:** Once the glue has set, a light pull on the wires does not move the sensor, and both arms still bend.
- **If not:** If the sensor moves, push it back in and glue it again. If an arm is stuck, cut the glue away.

### Step 11.9 · Press the three clips into the rail's back slot

- **Parts:** none
- **Tools:** steel ruler
- **Picture:** required (the clip half way between two keepers; ears out, wires toward the joint frame) — `img/A-11.9.png`, not rendered yet
- **Way round:** Ears facing out of the slot, wires leaving to the right. Each clip goes to the left of the joint frame its wire comes from.
- **Do:** Half way between each two keepers of a column, press the clip straight into the back slot until both ends click.
- **Check:** From the rail piece's left end to the clip's left end: 201 and 417 mm on the long piece, 90 mm on the short one, each within 1.5 mm `[derived from CAD: demo/cad_positions.json, "reed_holder0" to "reed_holder2"; finding T-0308]`. A light pull does not bring it out.
- **If not:** At the wrong place, slide it along the slot. To take it out, pinch the ears at one end and lift that end, then do the same at the other.

### Step 11.10 · Tape each clip's two wires into the slot, up to the joint frame

- **Parts:** polyimide tape (S- not allocated)
- **Tools:** none
- **Picture:** required (two wires side by side in the slot's mouth, past the keeper, to the post; the spare length folded beside the clip) — `img/A-11.10.png`, not rendered yet
- **Way round:** Fold the spare length, about 30 mm, into the slot between the clip and the keeper. The two sleeves lie there too. Put no tape over a keeper: the back cover rests on the rail there.
- **Do:** From each clip to the post, lay its two wires side by side in the mouth of the back slot and tape them there.
- **Check:** No wire or sleeve stands out past the rail's back face. Both wires pass flat in front of the keeper.
- **If not:** If the wires stand out at the keeper, they are crossed or a sleeve lies on it: lay them flat and pull the spare length back toward the clip.

### Step 11.11 · Tape each lid sensor to the top of its strut

- **Parts:** polyimide tape (S- not allocated)
- **Tools:** none
- **Picture:** required (the leads leaving the groove straight to the left, in front of the tab, round the strut's edge; the sensor on top) — `img/A-11.11.png`, not rendered yet
- **Way round:** The leads run straight out to the strut's left edge, in front of the tab, and up round it. There they drop into a groove in the bin when the rail goes on.
- **Do:** At the front end of each strut, lead the sensor round the left edge and stick it on top with one strip.
- **Check:** Under the strut the two leads lie side by side, square to the edge and without a loop. Nothing hangs below the tabs.
- **If not:** If the leads run askew or hang loose, lift the tape, draw the sensor further over the top and stick it again.

**Chapter check.** Rail and frames lie on the table edge as one set. The top slot holds six keepers, the back slot six
keepers and three clips, and the other two slots are empty. The frames' posts hang free, each with the
wires L and R leaving its foot. Each strut carries its lid sensor on top.

## 12. Rail onto the wall, lids and back covers
<!-- source: findings T-0296 (the rail lowered as one set), T-0328 (the pad screw and how it is set) and T-0332 (the struts are screwed on); ADR-0016 Amendment 2, B3 step 5; ADR-0018 and finding T-0124 (covers on magnets) -->

Parts for this chapter: the top guide rail with its three joint frames from chapter 11, 1 screw M2 × 5, glue,
2 lid sensors with the wires T and C from chapter 10, tape, 1 first lid, 2 lids, 1 lift tower lid, 1 end cap lid, 1 first
back cover, 2 back covers. Tools: 1.5 mm hex key, strip of printer paper, steel ruler.

The covers lift off: lids straight up, back covers by tipping back about their foot (ADR-0018). Magnets hold them;
grooves, ribs and edges place them. Stand nothing heavier than about 450 g on a lid
`[derived from assumed: ADR-0018 Amendment 2, finding T-0188]`.

Set the screw behind the rail (steps 12.4 to 12.6) while every lid and back cover is still off. Without it the rail's
left end stays loose, and the pick head stands at a slightly different height each time it stops near the lift tower.

### Step 12.1 · Start the screw behind the lift tower's socket

- **Parts:** 1 × socket head screw M2 × 5 (F-007)
- **Tools:** 1.5 mm hex key
- **Picture:** required (the small hole in the lift tower's back wall; the pad inside the socket) — `img/A-12.1.png`, not rendered yet
- **Way round:** From behind the machine, into the small hole in the lift tower's back wall, about 17 mm below its top edge and 29 mm in from the outer wall `[derived from CAD: PAD_SCREW_UP and PAD_SCREW_X in cad/parts/bin_shell.py]`.
- **Do:** Behind the lift tower, turn the screw into the hole until its tip is level with the pad inside the socket.
- **Check:** The screw cuts its own thread, so it turns stiffly. A fingertip on the pad, inside the socket, feels no point standing out.
- **If not:** If the tip stands out, turn it back until it does not: the rail would land on it.

### Step 12.2 · Lower the rail and its three frames onto the wall

- **Parts:** none
- **Tools:** none
- **Picture:** required (left end over the socket, three posts behind the bins, the struts' tabs over their slots) — `img/A-12.2.png`, not rendered yet
- **Way round:** One hand on each rail piece, the empty slot underneath, the posts at the back, the struts to the front, the left end over the lift tower's socket.
- **Do:** Above the wall, lower the rail and frames straight down until the struts' tabs drop into their slots and the socket clicks.
- **Check:** Each strut lies flat on the bins' fronts, the leads of its sensor lie in the groove at its left, its post stands on the bases' back walls, and the rail does not lift out of the socket.
- **If not:** A strut that stands high has a tab beside its slot, or a lead under it. For a tab, slide the frame a little along the rail. For a lead, undo that strut's two screws, lift its front end, lay the leads in the groove and screw it down again as in step 10.6. If the left end stands on the socket's stop, slide the rail right. If the rail stays about 3 mm high at the mast, rock the mast's top until its roller enters the slot underneath `[derived from CAD: demo/cad_positions.json, "mast_cap" and "top_guide_rail"]`.

### Step 12.3 · Push the rail toward the lift tower until it stops

- **Parts:** none
- **Tools:** none
- **Picture:** none needed
- **Do:** At the end cap, push the rail's right end along its length toward the lift tower until it stops.
- **Check:** At the lift tower the rail's end touches the socket's stop. Under the second frame the two pieces still touch.
- **If not:** If a gap stays under the second frame, push the short piece alone. If the long piece will not reach the stop, look for plastic strings in the socket.

### Step 12.4 · Slide the mast to the second bin column

- **Parts:** none
- **Tools:** none
- **Picture:** required (seen from behind: the mast between the posts of the first and second joint frames) — `img/A-12.4.png`, not rendered yet
- **Way round:** From behind, hold the mast low down, just above the bases. There it leans the rail back on both frames, where it stands when the machine works.
- **Do:** From behind, slide the mast slowly along the wall until it stands half way between the first and second joint frames.
- **Check:** The mast's roller runs in the slot under the rail, and the mast stays where you leave it.
- **If not:** If it jams or the rail lifts, the roller is not in the slot: rock the mast's top as in step 12.2.

### Step 12.5 · Turn the screw in until it holds a strip of paper

- **Parts:** none
- **Tools:** 1.5 mm hex key, strip of printer paper
- **Picture:** required (the paper hanging from above between the rail's back and the pad; the key from behind) — `img/A-12.5.png`, not rendered yet
- **Way round:** The paper hangs from above behind the rail's left end, pushed down until it stops, so that the screw's tip meets it.
- **Do:** With the paper hanging between rail and pad, turn the screw in from behind until the paper drags but still pulls out.
- **Check:** The paper moves up and down with a steady drag and does not tear.
- **If not:** If the paper does not go in, the frames already hold the rail against the pad: leave the screw as step 12.1 set it and go on to step 12.7. If the screw's head reaches the wall and the paper is still loose, do step 12.4 again.

### Step 12.6 · Turn the screw a quarter turn further

- **Parts:** none
- **Tools:** 1.5 mm hex key
- **Picture:** none needed
- **Do:** With the paper pulled out, turn the screw in by one more quarter turn.
- **Check:** At the lift tower, press the rail toward the back with a finger: it does not move.
- **If not:** If it moves, turn the screw back one full turn and do step 12.5 again. If you turned too far, do the same.

### Step 12.7 · Press the five lid sensors into their pockets

- **Parts:** instant adhesive gel (S-073), 1 × lid sensor with the wires T and 1 × lid sensor with the wires C from chapter 10 (S-042)
- **Tools:** none
- **Picture:** required (the pocket on top of an upper bin's front wall, near its right-hand end; the pocket in the front outer corner of the lift tower) — `img/A-12.7.png`, not rendered yet
- **Way round:** Peel the three sensors off the struts. In a bin: the pocket near the right-hand end of the front wall, the leads toward the strut. In the lift tower (wires T) and the end cap (wires C): the pocket in the front outer corner, the leads toward the outer wall, its wires hanging down inside.
- **Warning:** Press with a fingertip and never with a tool: the sensor has glass inside.
- **Do:** Into each of the five pockets, press its sensor flat onto one small drop of glue.
- **Check:** A finger drawn across each pocket, and across the groove beside it, feels nothing standing out `[derived from CAD: lid_reed_cuts() and end_reed_cuts() in cad/parts/bin_shell.py]`.
- **If not:** If a lead stands out, lay it in the groove beside the pocket. If a sensor stands out, look for strings of plastic under it before the glue sets.

### Step 12.8 · Tape the wires T and C into their corner grooves

- **Parts:** polyimide tape (S- not allocated)
- **Tools:** steel ruler
- **Picture:** required (seen from above into the lift tower: the groove down the outer wall, next to the front wall) — `img/A-12.8.png`, not rendered yet
- **Way round:** The groove runs down the inside of the outer wall, next to the front wall, through both levels.
- **Do:** Inside the lift tower and the end cap, lay the two wires side by side in the groove and stick tape across it.
- **Check:** Down both levels no wire and no wrapped joint stands out of the groove. Pull lightly: the wires stay in.
- **If not:** Where your hand does not reach, hold the tape on the end of the steel ruler and press it on with that.

### Step 12.9 · Lower a lid onto each of the three bin columns

- **Parts:** 1 × first lid (`bin_lid_first`, P- not allocated), 2 × lid (`bin_lid`, P- not allocated)
- **Tools:** none
- **Picture:** required (the rib under the lid goes into the rail's top slot) — `img/A-12.9.png`, not rendered yet
- **Way round:** Rib underneath, at the back. The first lid, the longer one, goes over the column next to the lift tower.
- **Do:** Over each bin column, lower a lid straight down between the struts so its rib drops into the rail's top slot.
- **Check:** Each lid lies flat on the bin's front and on the rail, and the magnets pull it down over the last few millimetres.
- **If not:** A lid that rocks has its rib outside the slot. Lift it straight up and lower it again.

### Step 12.10 · Lower the lift tower lid onto the lift tower

- **Parts:** 1 × lift tower lid (`bin_tower_lid`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Do:** Over the top lift tower segment, lower the lift tower lid straight down onto its three walls.
- **Check:** The lid lies flat and the magnets pull it down.
- **If not:** Turn it end for end: the magnets only meet one way.

### Step 12.11 · Lower the end cap lid onto the end cap

- **Parts:** 1 × end cap lid (`bin_cap_lid`, P- not allocated)
- **Tools:** none
- **Picture:** none needed
- **Do:** Over the top end cap segment, lower the end cap lid straight down onto its three walls.
- **Check:** The lid lies flat and the magnets pull it down.
- **If not:** Turn it end for end, as in step 12.10.

### Step 12.12 · Stand a back cover behind each bin column

- **Parts:** 1 × first back cover (`bin_back_first`, P- not allocated), 2 × back cover (`bin_back`, P- not allocated)
- **Tools:** none
- **Picture:** required (the foot on the base's two rear tongues; the head tips in under the lid's rear lip) — `img/A-12.12.png`, not rendered yet
- **Way round:** Bosses at the top, facing the machine. The first back cover, the wider one, goes behind the column next to the lift tower.
- **Do:** Behind each bin column, set the cover's foot on the base's two rear tongues and tip its top in against the rail.
- **Check:** The magnets pull the cover's head onto the rail, and its top edge sits under the lid's rear lip.
- **If not:** A cover that will not close has its foot off the tongues: tip it back, reseat the foot and close it again. If its middle stays out, the reed clip is too far along the slot: check it as in step 11.9.

**Chapter check.** The machine is closed on all six sides. Lift any lid straight up and set it back: it lands in the
same place. Tip any back cover open and closed: the rail and the lids do not move.

## 13. Check before first power
<!-- source: STYLE.md rule 4 (a check closes each chapter); hands over to SETUP.md -->

> OPEN: written last, from the chapter checks → `docs` (once chapters 2 to 5 and 8 to 10 are written)

## Growing the machine
<!-- source: requirement R10; ADR-0027 (the wall grows one 1 × 2 column at a time) and its Amendment 1 -->

### Adding a column
<!-- source: docs/decisions/ADR-0027-wall-grows-by-columns.md; lanes/sys/findings/T-0155.md -->

This guide builds the first three columns at once. A column added later goes on a machine that is already running: that
is in the user manual, chapters 12 and 13.
