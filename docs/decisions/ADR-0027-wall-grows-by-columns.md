# ADR-0027: The wall grows one 1 × 2 column at a time: a rack in every base, rails in column lengths, a frame at every joint

Status: Proposed
Lanes affected: mech, cad, elec, fw, app, sim, bom, demo, docs, qa, vision
Tier: **headline**. It realises Tyler's override O-5 of 2026-12-05 (requirements R10, R12, R15, R16) and changes what
he sees, buys and handles: the machine is a **starter** (lift tower plus two columns) and **add-on columns**; a narrow
fixed **joint frame** shows across the top and down the back at every column's right edge; the track is driven by a
**pinion on a motor that rides the cart**, not a belt; one starter serves a wall of **at most four columns**.
The fits, tooth form, latch and contact part are incremental.

Run: R-20261205-1825-worker (T-0155). Amends ADR-0003 (track drive), ADR-0015 (the note "no rail per bin") and
ADR-0016 ("Growing the wall", the track row, Amendment 2 parts B3 and B5). Nothing here is measured or drawn.
Frame: ADR-0016's bin frame (x from the first bin's left edge, y from the front of the pocket block, z from the
underside of the bottom bins). `N` is the number of bin columns; the starter is `N = 2`, the MVP `N = 3`.

## What Tyler asked for (2026-12-05, `human/REVIEW.md` section 0, O-5)

> "add a new requirement to the machine to ensure the boxes are modular and new ones can be added to the end. i
> envision the 2x2 being the smallest configuration (meaning all the components must fit in the base of only the
> first 2), then the additional 1x2 boxes can be added (meaning the right most boxes today when looking at it could
> be added). These should connect together such that the rail is automatically extended and contained within the
> box. this would allow the machine to "grow" in 1x2 sets as needed (this increases capacity with each box). the
> system should be able to detect how many boxes are connected and utalize the additional storage"

## Decision in one paragraph

**Nothing that runs the length of the wall is one piece any more.** Each base carries a printed **rack**, 69 teeth
in its 216 mm, and the track motor rides the cart and drives a bought 20-tooth pinion along it, so the drive grows
with the bases and there is no belt. Both 2020 rails are cut to **column lengths**: 543 mm in the starter and 216 mm
in every add-on, each flush with its column's right face. Rail ends meet on one printed **wedge rib** that stands in
the slot of both, and each segment is sprung toward the tower so the ends touch. The top rail can no longer hang
between the tower and the cap, so every column ends in a fixed **joint frame** (a strut at lid height hooked over the
bin fronts, on a post in the plane of the back covers) that holds the joint from above. The **end cap is passive**
and moves to the new right end. The tube and cables stay one rolling loop, stowed inside the starter and long enough
for four columns from the first day. **The machine counts its columns by driving to the cap**: a switch on the cart
meets a printed striker in the cap, and the travel, in steps of 216 mm, is the count. Two spring contacts in each
joint carry ADR-0018's cover loop through the wall, so an open wall cannot move.

## 1. The track drive

A single belt has a fixed length, and R15 allows no belt to be replaced. Five ways were weighed.

| | Way | Meets R15? | Bought for the drive | Accuracy, and across a joint | Cost to switch to it later |
| --- | --- | --- | --- | --- | --- |
| A | **Printed rack in every base; bought pinion on a motor riding the cart** | **Yes.** The rack arrives with the base | One steel pinion, $19.85 | Resolution 0.020 mm a microstep. Backlash about 0.25 mm `[assumed]`, taken out by always arriving from the same side. At a joint the tooth spacing is off by what two printed faces and the gap add up to: budget ±0.15 mm `[assumed]`, bench step below | **Chosen** |
| B | A length of GT2 belt lying teeth-out in every base as the rack; a GT2 pulley on the riding motor | Yes | 216 mm of belt a column, one pulley ($7.95 reference price) | Belt pitch is bought, not printed, and 216 mm is exactly 108 teeth. But the teeth are 0.75 mm deep: the pulley must be held within about ±0.15 mm of the belt `[assumed]`, so it needs a sprung mount. No worked example was found | From A: reprint the bases with a channel in place of teeth, swap pinion for pulley. Motor, cart and cable unchanged |
| C | Motor riding the cart on one long fixed belt (the usual "omega" drive) | **No.** The belt is as long as the wall | Belt, pulley, two idlers | As a belt | — |
| D | Today's loop: motor in the tower, idler in the cap, a longer belt each time (ADR-0016 "Growing the wall") | **No** | Belt, pulley, idler | 0.0125 mm; no joint | — |
| E | A driven wheel rolling on the rail, position corrected at a mark in each column | Yes | Wheel, marks, a sensor | Slips; Klipper has no closed loop on position | A firmware project |

**Why A.** Only A, B and E meet the requirement, and A is the one ADR-0003 already named as the track's fallback,
with the sentence "Tyler prefers a track that grows with each block ... becomes the plan and gets its own bench test
first". That is where we are. Against ADR-0003's three objections to a printed rack:

- *"Tooth spacing must stay continuous across every joint."* 216 mm is not a whole number of module-1 teeth (68.75).
  So the rack is drawn with **69 teeth in 216 mm: pitch 3.1304 mm, 0.36 % under the pinion's 3.1416** `[derived]`.
  Over the two or three teeth in mesh that is 0.02 mm, and a print's own scale error is of the same size (about
  0.4 %, ADR-0003). Every base is then identical and a joint falls on the middle of a tooth gap.
- *"Print scale lands inside the ±0.75 mm budget."* It does not, for the same reason pocket positions do not:
  positions come from a calibration table measured on the machine, one entry per column (ADR-0003, kept). The rack
  is part of the base that carries the column, so rack and column grow and shrink together.
- *"Backlash and wear are unverified."* Still true. No measured figure for a printed rack was found: the one
  mostly-printed machine reviewed gives none `[verified: https://www.printables.com/model/1535121-mprp-v2-a-mostly-printed-rackpinion-cnc-machine, 2026-12-05]`.
  So the service arrives at every pocket moving the same way (a 1 mm overshoot and return when coming from the
  right, about 0.1 s `[assumed]`), and bench request B-006 (proposed) measures backlash, the step at a joint and
  wear on two printed base ends **before any base is printed for the machine**. If it fails, B is the next try.

| Item | Decision | Tag |
| --- | --- | --- |
| Pinion | KHK SS1-20A: module 1, 20 teeth, 5 mm bore H7, 10 mm face, hub with one M4 set screw, steel, pitch diameter 20 mm, outside 22 mm; $19.85, stock not shown | [verified: https://www.zoro.com/khk-usa-steel-spur-gears-ss1-20a/i/G604669976, 2026-12-05] |
| A second source | McMaster 2664N485: module 1, **30 teeth**, 5 mm bore, brass, 6 mm face, set screw, $27.89, in stock. Not a drop-in: the motor moves 5 mm and steps per mm change | [verified: https://www.mcmaster.com/product/2664N485/, 2026-12-05] |
| A plastic pinion (kinder to the rack) | RS PRO 521-7506, acetal, module 1, 20 teeth, 5 mm bore, 6 mm face, £5.84: sold from the UK | [verified: https://uk.rs-online.com/web/p/spur-gears/5217506?gb=s, 2026-12-05] |
| Rack | Printed in one piece with the base floor: a curb about 16 mm high along the trough, teeth on its rear face, tooth form in the print's flat plane (no overhang). 69 teeth, face 10 mm | [assumed]; `cad` |
| Motor | The same NEMA 17 (S-026), upright on the cart, shaft down, on the reach motor's side of the mast, body wholly below the bins (z −49 to −1), in the row the retriever already occupies (76.8 mm each side of the mast) | [assumed]; `mech` checks it against the reach motor's lowest position |
| **Open before drawing** (review, R-20261205-2131-synth) | As placed, at X + 55.65, the pinion stands 19.65 mm past the last column's face when the mast is at the last pocket column (24.65 mm at the striker), where the rack ends; and the motor body (48 mm) plus its 24 mm shaft, or the 20 mm long pinion, exceed the 66 mm under the bins. The 16 mm rack curb may also meet the lift motor's sweep (y 196.5 to 238.8 from z −64). `mech` moves the motor or gives the cap a rack stub (T-0166); until then "the cap is passive" and "tower and cap widths unchanged" are `[assumed]`, and revisit clause 5 (+42 mm each) is the likely outcome | [derived]; shaft and pinion lengths [verified: register S-026 page and the Zoro SS1-20A page, 2026-12-05] |
| Tower and cap width | **Unchanged**, 120 and 50 mm, because the motor sits inside the existing row | [derived from assumed] |
| Travel per motor turn | 20 × 3.1304 = 62.61 mm: 51.1 microsteps per mm, **0.020 mm a microstep** (belt: 0.0125) | [derived] |
| Force at stall | 0.59 N m on a 10 mm radius: 59 N (belt: 93 N). Accelerating 2.5 kg at 2 m/s² needs 5 N | [derived; motor verified in ADR-0005, mass assumed in ADR-0003] |
| Pinion to rack distance | Set by the rail in its saddles against the curb on the same base: ±0.2 mm `[assumed]`, which moves backlash by ±0.15 mm. If B-006 shows that is too much, the motor goes on a sprung pivot | [derived from assumed] |
| What leaves the design | The track belt (about 1.6 m), its pulley, the idler in the cap, the track motor's seat in the tower base, belt tensioning | none of them has a register row yet |

## 2. The rails

### What rides them and what a joint must do

| Rail | What crosses the joint | Limit at the joint | Tag |
| --- | --- | --- | --- |
| Track rail (base) | Four V-wheels, about 24 mm across | Step sideways or up-down ≤ 0.2 mm; a gap up to 3 mm lowers a wheel 0.09 mm | [derived]; step limit [assumed] |
| Top rail (under the lid) | The follower's 5 mm roller on the rear lip of the bottom slot (ADR-0016 Amendment 2) | Step ≤ 0.2 mm; **gap ≤ 1 mm** (the roller dips 0.05 mm; at 3 mm it would dip 0.5 mm and jolt the cup 0.4 mm) | [derived] |

### Lengths: every segment ends flush with its column

The follower never comes nearer than 28 mm to a column's right face and the cart's plate never nearer than 3.5 mm
`[derived: last column centre 36 mm inside the face, follower ±8, plate ±32.5]`. So neither rail is needed past the
face, and:

| Piece | Track rail | Top rail | Tag |
| --- | --- | --- | --- |
| Starter | 543 mm, x −111 (the stop in the tower, the datum) to 432 | 543 mm, the same | [derived from ADR-0016 B3] |
| Each add-on | 216 mm | 216 mm | [derived] |
| MVP total | 543 + 216 | 543 + 216 | was 800 + 800 |
| Bars to buy for the MVP | Two 1.5 m bars as now (S-023, $22.00 each): 543 + 543 + 236 from one, 216 + 216 from the other | | [verified price: register S-023, 2026-12-05] |
| Each later add-on | 432 mm of bar, about $6.34 at S-023's price, or two pieces cut to order | | [derived] |

"Contained within the box" is then literal: an add-on's two rail pieces are exactly as long as the column and do
not stick out of it.

### What locates a joint, and the tolerance at the seam

| Question | Decision | Tag |
| --- | --- | --- |
| What lines two rail ends up | **One wedge rib standing in the slot of both.** The left-hand column owns it and it projects 12 mm past the column's face: on the track rail it is the last saddle's rib (bottom slot), on the top rail the joint frame's rib (top slot). The slot's own V lips sit on the wedge, so there is no fit play; what is left is the difference between two lengths of extrusion | **≤ 0.2 mm step** `[assumed]`; B-006 measures it with a feeler gauge |
| Along the wall | Rail ends **touch**. Each segment slides in its seats and a printed leaf at its right-hand seat pushes it toward the tower; the tower stop is the datum, as in ADR-0016 B3. A cut 1.5 mm out moves every later joint 1.5 mm along the 12 mm rib and nothing else | gap 0 to 0.3 mm `[assumed]`; ends deburred with a 0.5 mm chamfer |
| Does drift along the wall matter | No. Nothing measures along the wall from a rail (ADR-0016 B3); position comes from the rack and the home switch on the tower base | — |
| A pin in the rail's centre bore | Not used: the bore is made for tapping, not fitting, and a pin would need a second fit | [assumed] |
| What each column's pocket positions are measured from | The calibration table, **per column, in X and in Y**: a 0.2 mm step in the track rail moves that column's pockets 0.2 mm front to back | requirement on `fw` and `app` |

### The top rail needs a support at every joint

ADR-0016 hangs the top rail between the tower and the cap. That stops working as the wall grows, whether or not the
rail is in pieces `[derived, `lanes/mech/section_check.py` figures: 70,000 MPa, 6,531 mm⁴, 0.73 N working change,
0.75 mm at the cup per mm at the mast top]`:

| Columns | Span, tower to cap | Give at mid-span | Cup height change | Limit (half of TH-H2) |
| --- | --- | --- | --- | --- |
| 2 | 556 mm | 7.8 µm/N | 4.3 µm | 15 µm |
| 3 (MVP) | 772 mm | 21.0 µm/N | 11.5 µm | 15 µm |
| 4 | 988 mm | 43.9 µm/N | **24.1 µm** | 15 µm |
| 5 | 1,204 mm | 79.5 µm/N | **43.5 µm** | 15 µm |

So a one-piece rail fails at the fourth column, and rail pieces pinned end to end are a chain of hinges with no
stiffness at all. Something fixed must hold each joint. The mast sweeps the whole corridor and the beam every level,
so only two places are free at a column seam: above the lids' underside (z ≥ 200) and the plane of the back covers
(y ≥ 241).

| Option | Verdict |
| --- | --- |
| A post in the back plane alone | 3 mm deep front to back: about 13 mm of give per newton. No |
| A stiff splice inside the rail's slots | A sliding fit has play; a bolted one is hand work with a tool. No |
| No top rail in the add-ons | The mast top free gives 65 µm at the cup (ADR-0016 B1), four times the limit, and undoes O-3 |
| **A joint frame: a strut at lid height from the bin fronts to the rail, on a post in the back plane** | **Chosen** |

**The joint frame.** One per column, fixed at the column's right edge, centred on the seam; printed flat as one L,
about 250 × 205 mm, about 20 mm wide `[assumed]`.

| Member | Does | Figure | Tag |
| --- | --- | --- | --- |
| Strut, in the lids' 5 mm thickness (z 200 to 205), from a hook over the top bin's front to the rail | Takes the mast's backward push (1.7 to 2.65 N) in tension to the bin fronts | The bin fronts give 38.9 µm/N as drawn without webs; with ADR-0016's land webs (5.5 times stiffer) and doubled for creep, **14.1 µm/N: 7.7 µm at the cup against 15** | [derived from assumed]. The clip joint and the lintel are not in that figure: **B-005 measures them** |
| Rib under the strut's rear end, in the top slot of both rail ends, with a snap | Holds the two rail ends in line and up | the wedge rib above | [assumed] |
| Post, in the plane of the back covers (y 241 to 244), standing on the base's rear wall | Carries the weight: about 0.1 kg of rail, the rear edges of two lids, and whatever is put on top | A plain 3 × 20 mm strip buckles at 33 N: `mech` sizes it (wider, or a rib 3 mm proud of the back) with T-0153's lid load | [derived from assumed] |
| What breaks it | The clip joint and lintel giving more than 13 µm/N on top of the necks; a lid load the post cannot carry | — | — |

Consequences Tyler would see: a 20 mm fixed rib across the top and down the back at each column's right edge; lids
and back covers become about 196 mm wide and sit between the ribs; ADR-0018's keepers move onto the rail segments
unchanged. The tower keeps its socket (ADR-0016 B3). **The cap's two rail sockets go**: the last column's joint
frame holds the rail ends, and the cap only closes the end.

## 3. The joint between two columns, and the end cap

A column is added from the right, sideways. One joint, the same between starter and add-on, add-on and add-on, and
last column and cap:

| Feature at a joint | Decision | Tag |
| --- | --- | --- |
| Bases | Two tapered pins and sockets on the facing walls in front of the trough, and a latch that pulls the faces into contact (a printed over-centre latch, or one thumb screw: `cad`). Replaces the drop-in bow-tie keys, which need the bins off | [assumed] |
| Rack | Ends at the face, in the middle of a tooth gap. Tooth spacing across the joint within ±0.15 mm | [assumed]; B-006 |
| Rails | Section 2 | — |
| Trough | Already open from base to base behind y = 128. An add-on's base keeps one clear floor lane for the moving run of the cable loop (y 138 to 153) and is otherwise empty | [derived from `cad/parts/bin_shell.py`] |
| Electrical | **Two spring contacts**, for the cover loop only (section 5) | [assumed] |
| Bins, lid, back cover | As now: bottom bin on the base, upper bin on the prop and clips, then the joint frame, lid and back cover | ADR-0016, ADR-0018 |

**The end cap** (cap base, two cap segments, cap lid) comes off the old end and goes onto the new one. It carries no
rail, no idler, no socket and no wiring except a link that closes the cover loop and the sensor of its own lid. It
gains one printed **striker** on its base, which the cart's wall-end switch meets (section 6). It stays 50 mm wide.

**Adding a column** (replaces "A bin sideways" in ADR-0016):

1. In the app: "Add a column". The retriever parks in the tower and the motors hold. Power stays on.
2. Take off the cap: lid, two segments, base. The cover loop opens; nothing can move.
3. Push the new base against the last one until the latch closes. Its track rail piece, already in its saddles,
   rides onto the wedge rib and springs against the rail before it. Its rack meets the rack before it.
4. Bottom bin; upper bin on the prop, clips, prop out. Joint frame, with the top rail piece on its rib, onto the
   right edge; the piece's left end goes onto the rib of the frame before it.
5. Lid and back cover. Cap onto the new end. The cover loop closes.
6. The machine homes, drives to the cap, finds one more column, calibrates it and touches its twelve pockets
   (section 6). No configuration is edited and nothing is cut, replaced or re-routed.

## 4. Tube and cables

The loop is the one thing that cannot arrive with a column: it is one continuous run, and a rolling loop needs
about half the travel as stowage beside its fixed end. R15 puts that stowage in the starter.

| Item | Decision | Tag |
| --- | --- | --- |
| Shape | One rolling loop lying flat on the floor of the starter's two bases, opening toward the tower. Fixed end at the starter's right edge (x = 425), fixed run in a lane at y 85 to 100, moving run in the trough's front lane (y 138 to 153, under the cart's front wheels), bend radius 26.5 mm | [assumed]; chain rated R18, tube 10 mm [verified, ADR-0016 B4] |
| Length | **One chain of 545 to 642 mm serves 2, 3 and 4 columns unchanged**: at least x_f + 37 + πR so it reaches home, at most x_f + 197 + 1.14R − 10 so the bend stays inside the tower base at home. Use 600 mm. Register row S-039 is 1 m: it still covers this loop and the mast loop | [derived] |
| Why four | A fifth column needs the fixed end at x ≥ 455, 23 mm outside the starter. So **one starter serves at most four columns**; a fifth needs a different stowage (a coiled cord and tube, or a fixed end that reaches into the first add-on) and is a later decision | [derived] |
| In an add-on | The moving run slides along the floor lane, up to about 400 mm of it at four columns. No part, no connector | [derived]; sliding wear [assumed] |
| What is in the chain | Lift, reach and **track** motor cables, the Y, Z and cup switch pairs, the **wall-end switch pair**, the tube: about 44 % of a 10 × 10 mm chain | [derived from assumed wire sizes] |
| Tube and motor leads | Cut for four columns from the start: 216 mm more per column than ADR-0002's 1,806 mm, so 2,022 mm of tube for the largest wall. S-011 is a 100 ft roll | [derived] |
| Keep-out it creates | In the starter's bases: the floor between the two lanes (y 85 to 153), 17 mm high, and a notch at floor level through the side walls between tower base, base 1 and base 2. Electronics over y 85 to 128 stand on a deck 20 mm up | [assumed]; T-0089 |

## 5. Everything fits in the starter (R15), and T-0089

**Reading of R15, a judgment call.** Tyler's words are "all the components must fit in the base of only the first
2". R15 as written lists the motors and the screen among them. Three motors ride the retriever, the camera looks
up at a card, and a 143 mm screen cannot stand in a 70 mm base. Read here as: **nothing wired or powered is in an
add-on; all of it is in the starter (tower and two columns); everything that stands still and is not a sensor or the
screen is in the base under the two columns.** The one exception is the reed sensor of each add-on's own lid and
back cover, which is passive, belongs to that column, and connects by the joint's two contacts.

| Part | Envelope, mm | With room for plugs and wires | Where | Tag |
| --- | --- | --- | --- | --- |
| Control board, SKR Mini E3 V3.0 | 103.75 × 70.25 × 20 | 120 × 85 × 30 | Base 2, front | [verified: demo/components.json `board`] |
| Raspberry Pi 4 | 85 × 56 × 17 | 110 × 70 × 25 | Base 1, front, within the camera's 150 mm cable | [assumed] size |
| Pump | 70 × 35 × 45 | 80 × 45 × 50 | Base 2 (was drawn at x 420) | [assumed]; B-002 measures |
| Valve | 40 × 22 × 30 | 50 × 30 × 35 | Base 2 (was x 500, outside the starter) | [assumed] |
| Tee | 37 × 25 × 10 | 45 × 30 × 15 | Base 2 (was x 500) | [assumed] |
| Vacuum sensor | 17.8 × 16.7 × 7.5 | 25 × 25 × 12 | Base 1 | [verified: demo/components.json] |
| Light regulator | 25 × 25 × 10 | 35 × 35 × 15 | Base 1 | [assumed], not chosen |
| 24 V jack | 14 × 38 × 12 | 20 × 40 × 15 | Rear wall of base 2 (**was in the cap's back wall**) | [assumed] |
| **Sum** | | **270 cm² of floor, 790 cm³** | | [derived] |
| Room: two front compartments, y 0 to 83 | 2 × 210 × 83 × 67 | **349 cm² of floor, 2,336 cm³** | | [derived from `bin_shell.py`] |
| Room on the decks over the loop, y 85 to 125, 47 mm high | | 168 cm² more | | [derived] |

Floor use is 77 % without the decks and 52 % with them; nothing is taller than 50 of the 67 mm. So it fits by area
with every envelope `[assumed]` padded, and nothing has to leave the base. What moves: the pump, valve, tee and jack
come left into the starter; the track motor leaves the tower base for the cart; the belt idler leaves the cap.
Elsewhere in the starter and unchanged: the screen on the tower front (ADR-0025), the home switches, the trays'
switches and the photo station in column 1 (pockets 19 and 1; T-0088 still chooses), the three motors on the
retriever, which parks in the tower. The brick and the Pi's supply stay outside.

**T-0089 is folded in, not replaced.** This table is the budget; T-0089 remains the checked layout (a position for
every part, heat against RK-11, cable entries) and must now work to it: both starter bases only, the loop's
keep-out, the rack curb, the riding track motor, the jack in base 2, the two joint contacts.

## 6. Counting the columns (R16)

| Way | Wiring through a joint | Works before moving | Verdict |
| --- | --- | --- | --- |
| **Measured travel: a switch on the cart meets a striker in the cap** | None | No | **Chosen as the count** |
| Stall against the cap, no switch (the board's drivers can sense a stall) | None | No | Not relied on: a 59 N push into a printed cap, and stall sensing is weakest at low speed |
| A switch in the cap | Two wires per joint to a part outside the starter | No | Rejected by R15 |
| An identity line: a resistor per column read by the board | One more contact per joint and a part in every column | Yes | Not now. The joint's contacts leave room for it if a count before moving is ever wanted |

| Item | Decision | Tag |
| --- | --- | --- |
| Switch | One more Omron D2F-01FL-D (register S-015, $2.96 at 10) on the right-hand side of the cart; its pair rides the track loop to a spare board input (PA0, PC4 or PA1, ICD-02) | [verified: register S-015, 2026-12-05]; pin is `elec`'s |
| Striker | A printed tab on the cap base. With the mast at the last column's centre the lever is 5 mm short of it `[assumed]` | `cad` |
| When | After every `HOME` that follows power-up or the cover loop closing. The cart runs right at the homing speed until the switch trips; travel `T` | proposed to `fw` as a command, `MEASURE_WALL` |
| The count | `N = round((T − T₂) / 216) + 2`, where `T₂` is the starter's travel (433 mm plus the 5). A remainder beyond ±10 mm is a fault, not a count | [derived]; a column is 216 mm, a tooth 3.13 |
| No trip within the travel of four columns plus 20 mm | Fault: the cap is missing or the switch failed. The cover loop should already have refused the move | — |
| The cover loop through the joints | ADR-0018's loop runs out through one contact of every joint, through each column's lid and back-cover sensors, through the cap's link and back through the other contact. **Cap off or a column apart = loop open = no move.** It says the wall is closed; the travel says how long it is | proposed to `elec` (T-0071) |
| Contact part, candidates | A 2-position magnetic spring-contact connector, $6.92, 211 in stock; or a 6-pin magnetic pair, $7.95, 5 in stock (four spare pins) | [verified: https://www.digikey.com/en/products/detail/attend-technology/303D-D080M02/21650138, 2026-12-05, price and stock from a summary of the page]; [verified: https://www.adafruit.com/product/5467, 2026-12-05]. Current rating on neither page |

### What the software does

Pocket numbers must not move when a column arrives. Today's numbering runs along the whole wall row by row, so a
fourth column would renumber every pocket. **Proposed numbering, by column:** `pocket = 12 × column + 6 × level +
3 × row + k + 1`, column 0 at the tower. Nothing is catalogued yet, so the change costs a migration of fixtures only.
The seven kept positions are all in column 0 already (trays, scratch, photo station).

| Event | The service | Tag |
| --- | --- | --- |
| Count equals the catalog's | Carries on | — |
| **One or more columns more** | Adds 12 pockets a column as `uncalibrated`; runs the column calibration (X and Y) and the level table for the new columns only; touches each new pocket and expects a bare floor; then marks them `empty` and usable. A pocket that is not bare is `suspect` and the app asks. Capacity shown rises by 1,200 | proposed to `app`, `fw` |
| **Fewer columns** | Does **not** drop anything. The missing pockets become `absent`; their cards stay in the catalog as "in a column that is not connected" and cannot be requested. The app asks: put it back, or confirm it is gone for good. A column has no identity, so if a middle one was taken the app asks which; the service then checks the stack heights of the remaining columns against the catalog before trusting them | proposed to `app` |
| The user wants to take a column away | "Empty a column" in the app: the retriever moves its cards to free pockets elsewhere if there is room, then says the column can come off | proposed to `app` |
| Count above four, or a bad remainder | Fault with a plain message | — |

## 7. Sizes and capacity

All `[derived from assumed]`: 100 cards a pocket, 12 positions a column, 7 kept back in column 0.

| Wall | Outside width | Track travel | Storage pockets | Cards, full / at 85 % |
| --- | --- | --- | --- | --- |
| **Starter, 2 × 2** | 602 mm | 433 mm | 17 | 1,700 / 1,445 |
| **MVP, starter + 1** | 818 mm | 649 mm | 29 | 2,900 / 2,465 |
| Starter + 2 (the most one starter serves) | 1,034 mm | 865 mm | 41 | **4,100 / 3,485** |
| Each add-on column | + 216 mm | + 216 mm | + 12 | + 1,200 / + 1,020 |

**The starter alone keeps the lift tower and the input/output bin.** The tower is where the retriever changes
level, parks and homes at any width; the input/output bin is the starter's top-left bin; both scratch pockets and
the photo station are in the same column.

**R6 (about 4,000 cards).** Met at four columns with every pocket full, not at 85 % fill, which would take a fifth
column (53 pockets, 4,505). Before O-5 the route to 4,000 was a third level; that is now out of scope.

## What would make us revisit it

1. B-006 shows a printed rack cannot hold ±0.15 mm across a joint or wears: option B, then a bought rack on a
   floating carrier.
2. B-005 shows the bin fronts give more than about 27 µm/N in all: the joint frame needs another path, and the
   only one left is making the lids' plane a fixed frame.
3. Tyler wants more than four columns: the cable stowage (section 4).
4. Tyler reads R15 literally (screen or sensors in the base): ADR-0025 and ADR-0018 reopen.
5. The riding motor does not fit under the reach motor: the tower and cap each grow by up to 42 mm.

## What this asks of other lanes

- **`mech`:** the riding motor's envelope and the pinion's mesh; the joint frame's stiffness and post in
  `section_check.py`; the cable loop's lanes; ICD-01 (numbering by column, travel by `N`, rails in pieces, the
  striker). T-0089 to the budget in section 5.
- **`cad`:** base with rack curb, pins, latch, lane, seam saddle with wedge rib and leaf; joint frame; narrower lids
  and back covers; cap without sockets, with striker; tower base without the motor seat; two coupons for B-006.
- **`elec`:** track motor and wall-end switch in the track loop; the cover loop through two contacts per joint;
  the jack in base 2 (ICD-02).
- **`fw`:** track `rotation_distance` 62.61; `MEASURE_WALL`; arrival from one side; ICD-03.
- **`app`:** the table in section 6; numbering by column in ICD-05; capacity on both screens (ICD-04).
- **`sim`:** the twin's wall width becomes a runtime value; numbering; the suite runs at 2, 3 and 4 columns.
- **`bom`:** add the pinion, one more switch (already in S-015's ten), joint contacts; change S-023's cut list;
  drop belt, pulley and idler from the "decided, no row yet" list.
- **`demo`:** show the starter, a column being pushed on, the rails and rack meeting, the cap moving, the cart
  driving to the cap and the count changing.
- **`docs`:** "adding a column" in the user guide; **`qa`:** B-006 and a pass mark for the joint.
