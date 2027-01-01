# ADR-0027: The wall grows one 1 × 2 column at a time: a rack in every base, rails in column lengths, a frame at every joint

Status: Proposed
Note 2026-12-11 (T-0227): the station pockets "19 and 1" are in the old row-by-row numbering; by column (ICD-01 section 2, this ADR's own proposal) they are 7 and 1. The decision is unchanged.
Lanes affected: mech, cad, elec, fw, app, sim, bom, demo, docs, qa, vision
Tier: **headline**. It realises Tyler's override O-5 of 2026-12-05 (requirements R10, R12, R15, R16) and changes what
he sees, buys and handles: the machine is a **starter** (lift tower plus two columns) and **add-on columns**; a narrow
fixed **joint frame** shows across the top and down the back at every column's right edge; the track is driven by a
**pinion on a motor that rides the cart**, not a belt; one starter serves a wall of **at most four columns**; the end cap is **82 mm wide** (Amendment 1; was 50), so the machine is 634, 850 or 1,066 mm wide.
The fits, tooth form, latch and contact part are incremental.

Run: R-20261205-1825-worker (T-0155). **Amended by T-0166 (R-20261205-2328-worker): see "Amendment 1" at the end; the track motor, the end cap's width and the outside widths changed.** Track motor axis corrected to y 203.62 by T-0189 (Amendment 1 and section 1, in place). Amends ADR-0003 (track drive), ADR-0015 (the note "no rail per bin") and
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

*[2026-12-23, T-0371: "hooked over the bin fronts" above, and "a hook over the top bin's front" in section 2, are not what
is drawn. Nothing goes over the front: a tab under the strut's front end, one on each side of the seam, drops through a slot in
the top plate of each top bin's lintel, 10.4 to 14.4 mm behind the bin's front, and bears on the slot's rear face
(`cad/parts/bin_shell.py` `SLOT_Y`, `_tab()`; T-0251). Since Amendment 4 the strut is a part of its own, `bin_strut` (P-033), and the
post with its plate is `bin_frame` (P-031).]*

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
| Rack | Printed in one piece with the base floor: a curb along the trough (about 16 mm high as first written; **13 mm, Amendment 1, row "Rack curb" below**), teeth on its rear face, tooth form in the print's flat plane (no overhang). 69 teeth, face 10 mm | [assumed]; `cad` |
| Motor | **Amendment 1:** a 39 mm NEMA 17, StepperOnline 17HS15-1504S1 (45 N cm, 1.5 A, shaft 24 mm, 280 g; $9.13, 52 in stock in China, no US price shown), upright on the cart, **shaft down**, beyond the reach motor on the cap side: axis 85.85 mm from the mast centre at **y 203.62** (T-0189: the rack's pitch line 193 + the pinion's pitch radius 10 + 0.62 to open the 0.45 mm of backlash; was 203, which gives none), body z −42 to −3. S-026 (48 mm body + 24 mm shaft = 72 mm) cannot stand upright in the 66 mm under the bins, and the rack can only be reached from under them | [verified: https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-63-74oz-in-1-5a-42x42x39mm-4-wires-w-1m-cable-connector-17hs15-1504s1, 2026-12-05]; place [derived], `lanes/mech/section_check.py` |
| Rack curb | **Amendment 1:** y 180 to tooth tips at 194, 13 mm high (z −67 to −54): in front of the corridor, 2.35 mm from the lift motor's sweep | [derived] |
| Tower and cap width | **Amendment 1: tower unchanged at 120 mm; the cap grows from 50 to 82 mm** and carries a 22-tooth rack stub, because the motor stands 107 mm from the mast centre and the pinion is 56 mm past the last face at the striker | [derived from assumed] |
| Travel per motor turn | 20 × 3.1304 = 62.61 mm: 51.1 microsteps per mm, **0.020 mm a microstep** (belt: 0.0125) | [derived] |
| Force at stall | **Amendment 1:** 0.45 N m on a 10 mm radius: 45 N (belt: 93 N). Moving 2.8 kg at the configured 1 m/s² against 3 N of drag `[assumed]` needs 5.8 N; 13.5 N is there at 0.3 of holding torque, 2.3 times | [derived; motor verified above; mass and drag assumed] |
| Pinion to rack distance | Set by the rail in its saddles against the curb on the same base: ±0.2 mm `[assumed]`, which moves backlash by ±0.15 mm. **Amendment 1:** the motor is 86 mm out from the cart, so wheel play and the mount add ±0.14 mm: ±0.34 mm in all, backlash 0.20 to 0.70 mm around a drawn 0.45 (not 0.25), so that a seam 0.15 mm out cannot bind. **The 0.45 is drawn in the centre distance, not the teeth** (T-0189): the rack's teeth are full size and the axis stands 0.45 / (2 tan 20°) = 0.62 mm back from one pitch radius, at y 203.62; the pinion's tips are then 0.87 mm off the rack's roots (0.53 at the closest centre distance). If B-006 shows that is too much, the motor goes on a sprung pivot | [derived from assumed] |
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

**Amendment 2 (T-0180):** this table used half of TH-H2 for the whole give. The one rule (ADR-0016 Amendment 2,
ruling T-0164) lets the repeatable part use all of it, 30 µm, and holds the scatter part to half. Read so, a one-piece
rail holds to four columns and fails at the fifth; the joint frame is chosen all the same, because rail pieces pinned
end to end have no stiffness and the wall is added to a column at a time.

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
| Strut, in the lids' 5 mm thickness (z 200 to 205), from a hook over the top bin's front to the rail *[T-0371: drawn as a tab in a slot in the lintel; see the note under "Decision in one paragraph"]* | Takes the mast's backward push (**2.74 to 3.68 N** as drawn: the 27 g head, the NEMA 11 reach, the track motor riding the cart at y 203.62 and the reach's acceleration; ADR-0016 C6 item 5, restated by T-0246; was 1.7 to 2.65 before Amendment 2) in tension to the bin fronts | The bin fronts give 38.9 µm/N as drawn without webs; with ADR-0016's land webs (5.5 times stiffer) and doubled for creep, **14.1 µm/N: 12.8 µm at the cup for the 0.92 N working change (Amendment 1; 7.7 for the 0.73 N first assumed), against 30 (Amendment 2's one give rule)** | [derived from assumed]. The clip joint and the lintel are not in that figure: **B-005 measures them** |
| Rib under the strut's rear end, in the top slot of both rail ends, with a snap | Holds the two rail ends in line and up | the wedge rib above | [assumed] |
| Post, standing on the base's rear wall | Carries the weight: about 0.1 kg of rail, the rear edges of two lids, and whatever is put on top | **Amendment 1: 20 × 6 mm, y 241 to 247, so 3 mm proud of the back covers.** It buckles at 133 N with the creep modulus, 2.5 times 5 kg on top; a plain 3 mm strip would carry 17 N | [derived from assumed] `section_check.py` |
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
gains one printed **striker** on its base, which the cart's wall-end switch meets (section 6), and **a rack stub of
22 teeth (68.9 mm)**, because the pinion runs 56 mm past the last column's face. **It is 82 mm wide (Amendment 1; was 50).**

**Adding a column** (replaces "A bin sideways" in ADR-0016). **Steps 2 and 4 cannot be done with the parts as drawn: the order
that can is Amendment 3 (T-0310), with Amendment 4's strut, and `demo/grow.json`.** The steps below are kept as first written.

1. In the app: "Add a column". The retriever parks in the tower; the motors hold it for ten minutes, then let go (Amendment 5; this said "hold"). Power stays on.
2. *(Amendment 3: in one piece, to the right.)* Take off the cap: lid, two segments, base. The cover loop opens; nothing can move.
3. Push the new base against the last one until the latch closes. Its track rail piece, already in its saddles,
   rides onto the wedge rib and springs against the rail before it. Its rack meets the rack before it.
4. *(Amendments 3 and 4: the last frame's strut comes out first and goes back before the new frame.)* Bottom bin; upper bin on the prop, clips, prop out. Joint frame, with the top rail piece already snapped on its
   rib, onto the right edge: left end first, up under the rib of the frame before it, then the frame down onto the
   bin front and the base's rear wall. **The top rail is placed by hand with its frame; only the track rail joins
   by itself** (Amendment 1).
5. Lid and back cover. Cap onto the new end. The cover loop closes.
6. The machine homes, drives to the cap, finds one more column, calibrates it and touches its twelve pockets
   (section 6). No configuration is edited and nothing is cut, replaced or re-routed.

## 4. Tube and cables

The loop is the one thing that cannot arrive with a column: it is one continuous run, and a rolling loop needs
about half the travel as stowage beside its fixed end. R15 puts that stowage in the starter.

| Item | Decision | Tag |
| --- | --- | --- |
| Shape | One rolling loop lying flat on the floor of the starter's two bases, opening toward the tower. Fixed end at the starter's right edge (x = 425), fixed run in a lane at y 85 to 100, moving run in the trough's front lane (y 138 to 153, under the cart's front wheels), bend radius 26.5 mm. *[2026-12-28, T-0470: as drawn since T-0406, the fixed end's mouth is at **x 416**, the bend is **R24.6** and the moving end's mouth is **61 mm from the mast**, `cad/parts/_loops.py`; `lanes/mech/section_check.py` reads them from there (T-0393)]* | [assumed]; chain rated R18, tube 10 mm [verified, ADR-0016 B4] |
| Length | **One chain of 545 to 642 mm serves 2, 3 and 4 columns unchanged**: at least x_f + 37 + πR so it reaches home, at most x_f + 197 + 1.14R − 10 so the bend stays inside the tower base at home. Use 600 mm. Register row S-039 is 1 m: it still covers this loop and the mast loop | [derived] |
| Why four | A fifth column needs the fixed end at x ≥ 455, 23 mm outside the starter. So **one starter serves at most four columns**; a fifth needs a different stowage (a coiled cord and tube, or a fixed end that reaches into the first add-on) and is a later decision | [derived] |
| In an add-on | The moving run slides along the floor lane, up to 485 mm of it at four columns (Amendment 1; was "about 400"). No part, no connector | [derived]; sliding wear [assumed] |
| What is in the chain | Lift, reach and **track** motor cables, the Y, Z and cup switch pairs, the **wall-end switch pair**, the tube: about 44 % of a 10 × 10 mm chain | [derived from assumed wire sizes] |
| Tube and motor leads | Cut for four columns from the start: 216 mm more per column than ADR-0002's 1,806 mm, so 2,022 mm of tube for the largest wall. S-011 is a 100 ft roll. *[2026-12-27, T-0372: **2.0 m** as routed, `cable_runs.py` `tube_run()`, T-0240, C-2063; 2,022 was written before the loops were drawn. 2026-12-31, T-0587: **2.1 m**, counted to the stop in the head's fitting]* | [derived] |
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
| 24 V jack | 14 × 38 × 12 | 20 × 40 × 15 | **Amendment 1: the tower base's left end wall, in front of y 85.** Not a rear wall: the cart sweeps to 2 mm from the rear wall of every base (**was in the cap's back wall**) | [assumed]; `elec` (T-0071), T-0089 |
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
keep-out, the rack curb, the riding track motor, the jack (Amendment 1: on the tower base's left end wall, not in base 2), the two joint contacts.

## 6. Counting the columns (R16)

| Way | Wiring through a joint | Works before moving | Verdict |
| --- | --- | --- | --- |
| **Measured travel: a switch on the cart meets a striker in the cap** | None | No | **Chosen as the count** |
| Stall against the cap, no switch (the board's drivers can sense a stall) | None | No | Not relied on: a 45 N push (Amendment 1; 59 N with S-026) into a printed cap, and stall sensing is weakest at low speed |
| A switch in the cap | Two wires per joint to a part outside the starter | No | Rejected by R15 |
| An identity line: a resistor per column read by the board | One more contact per joint and a part in every column | Yes | Not now. The joint's contacts leave room for it if a count before moving is ever wanted |

| Item | Decision | Tag |
| --- | --- | --- |
| Switch | One more Omron D2F-01FL-D (register S-015, $2.96 at 10) on the cart; **Amendment 2: behind the track motor, on its mount, in slotted holes, set on the bench with calipers (T-0330, ICD-01 section 6; was a 2.5 mm hex key)**; its pair rides the track loop to a spare board input (PA1, ICD-02) | [verified: register S-015, 2026-12-05]; pin is `elec`'s |
| Striker | **Amendment 2: a printed leaf on the cap base's floor (2 × 8 mm), which bends so the lever never has to go past its 0.55 mm of overtravel; a stop face on the cap base 2.5 mm past the trip is the furthest the cart can go.** With the mast at the last column's centre the switch trips 5 mm further `[assumed]` | `cad`; ICD-01 section 6 |
| When | After every `HOME` that follows power-up or the cover loop closing. The cart runs right at the homing speed until the switch trips; travel `T`. **It must stop within 0.98 mm of the trip and never be at travel speed within the striker's window (Amendment 2)** | `MEASURE_WALL` (fw, T-0169: a stepped search that stops within 0.5) |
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
| **Starter, 2 × 2** | 634 mm (was 602) | 433 mm | 17 | 1,700 / 1,445 |
| **MVP, starter + 1** | 850 mm (was 818) | 649 mm | 29 | 2,900 / 2,465 |
| Starter + 2 (the most one starter serves) | 1,066 mm (was 1,034) | 865 mm | 41 | **4,100 / 3,485** |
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
5. ~~The riding motor does not fit under the reach motor: the tower and cap each grow by up to 42 mm.~~ **Happened
   (Amendment 1): the cap grew 32 mm, the tower did not.** Now: the reach motor moves or shrinks (T-0164, T-0168) so
   that nothing of the lift comes below z −1 at x +34.5 to +76.8 from the mast and y 182 to 224; then the track
   motor moves in beside the cart plate and the cap goes back to 52 mm.
6. B-002 or B-006 shows 45 N cm is too little for the track: no stronger NEMA 17 fits (a 48 mm body is 9 mm too
   tall); the next step is a 15-tooth pinion or a lower track acceleration.

## What this asks of other lanes

- **`mech`:** the riding motor's envelope and the pinion's mesh; the joint frame's stiffness and post in
  `section_check.py`; the cable loop's lanes; ICD-01 (numbering by column, travel by `N`, rails in pieces, the
  striker). T-0089 to the budget in section 5.
- **`cad`:** base with rack curb, pins, latch, lane, seam saddle with wedge rib and leaf; joint frame; narrower lids
  and back covers; cap without sockets, with striker; tower base without the motor seat; two coupons for B-006.
- **`elec`:** track motor and wall-end switch in the track loop; the cover loop through two contacts per joint;
  the jack on the tower base's left end wall (Amendment 1; was base 2) (ICD-02).
- **`fw`:** track `rotation_distance` 62.61; `MEASURE_WALL`; arrival from one side; ICD-03.
- **`app`:** the table in section 6; numbering by column in ICD-05; capacity on both screens (ICD-04).
- **`sim`:** the twin's wall width becomes a runtime value; numbering; the suite runs at 2, 3 and 4 columns.
- **`bom`:** add the pinion, one more switch (already in S-015's ten), joint contacts; change S-023's cut list;
  drop belt, pulley and idler from the "decided, no row yet" list.
- **`demo`:** show the starter, a column being pushed on, the rails and rack meeting, the cap moving, the cart
  driving to the cap and the count changing.
- **`docs`:** "adding a column" in the user guide; **`qa`:** B-006 and a pass mark for the joint.

## Amendment 1 (T-0166, R-20261205-2328-worker, 2026-12-05): where the track motor goes, and what it costs

Tier: **headline** for the cap's width and the outside widths; the rest is incremental. All of it is arithmetic in
`lanes/mech/section_check.py` (block "T-0166"), each line a check that fails if a figure moves. Nothing is drawn.

**What was wrong.** The review of T-0155 found the motor did not fit as placed. It is worse than a matter of
place: with the pinion's axis upright (which the rack's printed tooth form needs), **the registered motor cannot be
used for the track at all.**

| Constraint | Figure | Tag |
| --- | --- | --- |
| The rack must be in front of the corridor | The lift motor rides the cart at y 196.35 to 238.65 from z −64, 3 mm over the floor, along every base; the drop bracket, mast foot and cart plate fill the rest of the corridor to 2 mm from the rear wall. A fixed rack fits only between the saddles (y 177) and y 194.35 | [derived: `cad/parts/retriever_envelope.py`] |
| So the rack's tips are at y 194.35 or less, and the pinion's axis at 203.35 or less **plus the backlash's opening** (T-0189: the bound is on the fixed rack, not the riding axis; at 0.45 mm of backlash the axis is 203.62, inside 203.97) | and any NEMA 17 on it reaches forward to y 182.5, under the rear pocket row | [derived] |
| Under the bins there is 66 mm | S-026 is 48 + 24 = 72 mm, shaft up or down. Growing the cap (old clause 5) would not have helped | [verified: register S-026]; [derived] |
| Beside the cart plate the reach motor comes down to z −21.2 | 42.8 mm is left under it: no NEMA 17 with a 24 mm shaft fits there either | [derived: Amendment 3 of ADR-0016] |

**Decision.** (1) The track motor is the 39 mm motor of the same maker and frame (table in section 1): 39 + 24 = 63 mm
in 64. (2) It stands beyond the reach motor, 64.7 to 107.0 mm from the mast centre, so the retriever's overhang on
the cap side grows from 76.8 to 107.0 mm. (3) The cap grows to 82 mm and carries a 22-tooth rack stub; the tower
base needs no rack (at home the pinion is 46 mm into base 1). (4) The rack curb is at y 180 to 194, 13 mm high.

| Weighed | Verdict |
| --- | --- |
| **39 mm motor beyond the reach motor; cap 82 mm** | **Chosen.** One catalogue part swapped for its shorter sibling; the machine 32 mm wider |
| Motor lying down, rack teeth up on the floor | No. 72 mm of motor and shaft does not fit front to back between the saddles and the rear wall (62 mm), and teeth printed across the layers are the worse tooth |
| A 20 mm "pancake" motor under the reach motor, cap unchanged | No. About 44 mm in 42.8 and about a third of the torque `[assumed: typical catalogue figures, no page read]` |
| A 48-tooth pinion, so the motor stands wholly in the corridor | No. The pinion would reach 1.4 mm into the back cover, and the cap grows anyway |
| Move the reach motor so the track motor fits beside the cart plate | Not this task's to do (T-0164, T-0168 are redrawing the reach). It is the way back to a 52 mm cap: new clause 5 |

**Also settled here** (each a row in the sections above or a check in the script):

- **Mesh across a seam.** Backlash is drawn at 0.45 mm so that its least value (0.20) exceeds the seam's tooth
  spacing error (0.15 `[assumed]`) plus the rack's short pitch over two teeth (0.02): the pinion cannot bind at a
  seam. Placing along the wall is 0.24 mm with one-sided arrival even when a seam was re-made and not recalibrated,
  inside ±0.75; without one-sided arrival it is 0.94 and fails. **One-sided arrival is a requirement.**
- **Which rack a pocket is placed from.** The pinion is 86 mm right of the cup. The third pocket of every bin
  column is therefore placed from the **next** base's rack, and the last column's third pocket from the cap's
  stub. When a column is added or the cap refitted, that pocket column is recalibrated too, not only the new ones.
- **Joint frame.** One L, 249 × 205 mm, inside the printer's 250 with 1 mm to spare, not split. Post 20 × 6 mm,
  3 mm proud of the back covers (depth 250 mm at a post, 247 elsewhere). Give 15.7 µm/N, 12.8 µm at the cup for
  today's working change of 0.92 N, against 15 (half of TH-H2); 13.9 µm at mid-span. The margin is thin and rests on
  the land webs and on B-005. **Amendment 2:** under the one give rule these 13.9 µm are the repeatable part, against
  30; the scatter part is 0.9 µm against 15.
- **The top rail piece is placed by hand with its joint frame** (step 4). It cannot ride in with the column: the
  only fixed path to it is the strut at lid height, which goes on after the upper bin. R15's "rail is automatically
  extended" is met by the track rail and the rack, not by the top rail. A judgment call.
- **Cable loop.** As section 4, with the moving end on an arm 44 mm toward the cap from the mast. A 600 mm chain
  works from 536 to 683 mm at 2, 3 and 4 columns; at four columns 485 mm of the moving run lies in its lane (was
  "about 400"); a fifth column does not reach.
- **The 24 V jack** cannot be on any base's rear wall (section 5). It is proposed on the tower base's left end wall.
  That reads R15 as "in the starter", not "under the two columns": a judgment call, `elec`'s to confirm.
- **Travel and count** are unchanged: 216 N + 1 mm to the last pocket column, the striker 5 mm further.

**Not settled:** the motor's mount (an extension of the drop bracket under the reach motor, z −46 to −42 at the
motor's face: `cad`); `retriever_envelope.py` still carries a NEMA 17 reach motor and no track motor (`cad`,
T-0167); whether 45 N cm is enough is `[assumed]` until B-002 stage 2 and B-006.

## Amendment 2 (T-0180, 2026-12-10): the switch, the striker, the stop; one give rule; the follower's load

**Status:** Proposed (agent decision, ADR-0014). Incremental: no headline figure changes. **The end cap stays 82 mm**
(not 84). Figures and checks: `lanes/mech/section_check.py` block "T-0180"; envelopes: ICD-01 section 6.

1. **The wall-end switch rides behind the track motor**, the only free place on the cart that the cap can reach and
   nothing fixed in a base stands in (ICD-01's trough keep-out): Y_bin 230.1 to 235.9, Z_bin −14.8 to −2.0, datum
   X +94.0 from the mast in holes slotted ±3.0. In the rail's line beside the cart plate (the place first proposed)
   the switch would ride over the track rail with 7 mm between the rail's top and the bins' plane, gaps included, for
   a 5.8 mm case and the screws through it; on the motor's far face it leaves 2 mm to the cap wall.
2. **The striker is a printed leaf**, 2.0 × 8 mm, from the cap base's floor to Z_bin −10. The D2F's hinge lever is
   guaranteed only 0.55 mm past its trip, and `MEASURE_WALL` steps 0.5 mm: a rigid striker would leave 0.05 mm. The
   leaf trips the lever (it bends at most 1.12 mm under the lever's 0.25 N) and then bends instead of it: at most
   1.14 N on the lever at the hard stop, where an annealed lever yields at 1.71.
3. **A hard stop 2.5 mm past the trip** is the furthest the cart can go: the track motor's mount on a stop face on the
   cap base, the motor's body 0.5 mm off the wall. The switch is set to it on the bench with calipers (ICD-01 section 6, T-0330; this said
   a 2.5 mm hex key at assembly, but no key reaches its screws there). So the
   cap's 82 mm is 107.0 − 36 + 5 + 2.5 + 0.5 + 3 exactly. An 84 mm cap would add room nobody needs.
4. **Stopping distance:** `MEASURE_WALL` must stop within **0.98 mm** of the trip (it stops within 0.5). The trip sits
   within ±2.9 / ±3.4 / ±3.8 mm of its nominal at 2 / 3 / 4 columns, inside the ±10 mm window. A dead switch at the
   search's 40 mm/s ends on the stop (a stall: `HOME` after); **at travel speed it must never be met** (56 mJ), which
   is what T-0223 must hold for an unmeasured wall.
5. **One give rule** for the top rail, mast and beam (ADR-0016 Amendment 2, ruling T-0164): the repeatable part of a
   give may use all of TH-H2, its scatter half. The joint frame's checks now use it: 13.9 µm against 30, 0.9 µm
   against 15 (were both held to 15).
6. **The follower's load** with the track motor riding the cart at y 203.62 (T-0189), 38.6 mm behind the track rail: **2.74 to
   3.68 N** as drawn (the 27 g head of T-0060; ADR-0016 C6 item 5, restated by T-0246), always backward (+0.52 N over the same
   machine without the track motor). The working change is
   unchanged, so no give figure moves.

**Revisit if:** B-006 or B-002 shows the D2F trips at more than 0.25 N or the leaf prints weaker than 20 MPa across its
layers; the reach motor moves (clause 5 above), which frees x +34.5 to +76.8 and would bring the switch forward.

## Amendment 3 (T-0310, R-20261222-2208-worker, 2026-12-22): the order a column goes on

**Status:** Proposed (agent decision, ADR-0014). Incremental: no piece, width or count changes. It replaces section 3's
steps 2 and 4. `demo/grow.json` states the same order as poses, and `simulation/blueprint/join_check.py` moves cad's
solids through them in CI.

**Why.** Two of section 3's steps pass plastic through plastic (finding T-0171). The last joint frame covers 10 mm of the
new column and hooks into its upper bin, so that bin cannot go in under it. The cap's upper segment sits under the same
frame, so the cap cannot come apart upward.

**From two columns to three**

1. In the app: "Add a column". The retriever parks, held for ten minutes and then not (Amendment 5; this said "and holds"); the power stays on.
2. Slide the **whole end cap** off to the right, in one piece. The cover loop opens; nothing can move.
3. Push the new base on from the right until the latch clicks.
4. *(Amendment 4; was: lift the whole last frame off.)* Undo the two screws of the last joint frame's **strut** with a 1.5 mm hex
   key and lift the strut out: 12 mm up, 24 mm left. Set it down **on the lid beside it**. The post behind it, the rail and every
   lid and back cover of the standing columns stay where they are. The strut's wires stay on.
5. Bottom bin. **The prop on it**, the upper bin on the prop, three clips from the front, the prop out at the back.
6. *(Amendment 4.)* Put the strut back the way it came, with its two screws. It now hooks into both columns' bins.
7. The new frame with its rail piece on it: left end first, up under the frame before it until the snap there clicks, then the right
   end down. Its strut drops in in front; two screws.
8. Lid and back cover. The cap onto the new end in one piece. The loop closes, and the machine counts (section 6).

| Question | Decision | Tag |
| --- | --- | --- |
| What holds the starter's top rail while its last frame is off *(no longer arises: Amendment 4)* | The tower socket and the first joint frame (x 216). The rail's tower end stays pressed on the socket's ledge: 311 N mm holds it down about the first frame, 253 N mm lifts it, with the last frame lying on the second lid. The margin needs the first lid **on**; if it is off, the socket's snap has to hold about 0.4 N. The first frame's snap carries about 5.9 N meanwhile | [derived from assumed: PLA 1.24 g/cm³, lids bearing at y 5; rail section 162.1 mm² verified in `cad/bought/vslot2020.py`] `cad/tests/test_units.py` |
| Where the last frame waits *(now the strut alone, 25 g, on its hook tabs, its tail on the same lid)* | On the lid beside it, not in the hand and not on a table: its hook tabs lie on the lid's top, its weight (58 g) falls between them and its rib, and it clears the new bins | [measured in CAD: `join_check.py`, `test_units.py`, 2026-12-22]; weight [derived from assumed density] |
| The frame's wires (T-0270) | Both ends stay connected. The post's foot moves 27 mm, so the wires need **30 mm of slack where they leave the base for the post**. The two sensors they run to lie to the left, so those ends come closer | 27 mm [measured in CAD]; 30 mm [assumed] |
| Undoing the frame's snap *(no longer done: Amendment 4)* | **Accepted.** A wall grows at most twice (two columns to four), so a snap lets go at most twice in the machine's life: the starter's last frame at the first growth, and again, for its right-hand rail end, at the second as drawn (below). It happens in the hand with nothing moving | [derived: section 4's four-column limit] |
| Whether that snap survives even one use *(redrawn: Amendment 4)* | **Not shown, and doubtful as drawn.** Each leg is 1.9 mm thick and has to give 0.7 mm at 3.2 mm from its root: about 20 % strain by the beam formula, where printed PLA takes roughly 2 %. The formula is rough for a leg this short, but not by a factor of ten. The shape has to change whatever the order is | dimensions [measured in CAD: `_rail_seat()`]; strain [derived]; limit [assumed]; B-006 step 4.5 tries it |
| The prop | **Used**, as in the first build (ADR-0016 Amendment 1). The upper bin's weight lies about 80 mm back and only its front 16 mm is carried, so it tips backward until the clips are in. With the last frame off and no back cover yet, the prop goes in from above and comes out at the back clear of everything. The starter's own prop serves | [measured in CAD: `test_units.py`] |

**From three columns to four: the same steps (Amendment 4).** What follows is why the frame was cut; it is no longer the order.

With the frame in one piece the last frame could not come off alone. The add-on's rail piece is 216 mm and hangs from two
frames only. With the right-hand one off it is a lever on 12 mm of the other frame's rib, and that rib is no hinge: its own
weight, its lid and the parked frame are about 350 N mm, some 30 N at the snap `[derived from assumed]`. So, as drawn:

- Take that last column's lid and back cover off, peel its loop wires out of the post's channel, and take the last frame
  **off together with its rail piece**, the way it went on, backward. It clears everything on the way
  `[measured in CAD: one-off sweep of `frame_on` reversed, T-0310]`.
- Bins and prop as in step 5. That frame and rail piece go back on, then the new frame with its own, then lids and covers.

It works, but it opens a finished column. **The way out is to cut the frame in two**: the post, the rib and the snap stay on
the wall and only the strut in front lifts out. Cut at y 195 or further back, the part that stays (35 g) clears the new bins on
their way in, which end at y 194 `[measured in CAD: one-off sweep, T-0310]`. Then the rail is never unsupported, no snap is
ever undone, and the third and fourth column go on the same way. The joint between the halves must carry the mast's push (2.74 to
3.68 N, Amendment 2) with no play backward. That redraw is Amendment 4.

**Taking a column off** is the same list backward.

**Revisit if:** B-006 step 4.5 shows the snap breaks, or that the rail's end cannot be held by hand while the frame goes on.

## Amendment 4 (T-0332, R-20261223-0311-worker, 2026-12-23): the joint frame in two pieces, and a snap that can bend

**Status:** Proposed (agent decision, ADR-0014). Incremental: no width, count or outline changes but two screw heads on each strut.
It replaces "one printed L per column seam" in section 2 and steps 4 and 6 of Amendment 3.

| Question | Decision | Tag |
| --- | --- | --- |
| The cut | At Y_bin 200, 6 mm behind the bins (194). **`bin_frame`** (P-031, 33 g) is the post, a plate over the top rail, the rib and the snap: it stays. **`bin_strut`** (P-033, 25 g) is everything in front, with the two hook tabs: it lifts out | [measured in CAD: `verify()`, `join_check.py`]; weights solid, [derived from assumed: PLA 1.24 g/cm³] |
| The joint | A lap 16.4 mm long in the 5 mm thickness: the strut's 2 mm tongue on 3 mm of plate, a 0.7 mm ridge under the tongue in a groove across the plate. The groove's front face bears on the ridge as drawn, so the mast's push meets **no play backward**; 0.2 mm of room everywhere else lets it drop in. It adds 2.0 µm/N: 14.5 µm at the cup of the 30 allowed (13.0 before) | [derived from assumed: `section_check.py`, block "T-0332"] |
| Two screws | M2 × 5 (F-007, already on the list), from above, 6 mm either side of the seam. **A joint that only drops in is a hinge.** The rail hangs 12 mm in front of the post, so the post would lean forward with about 0.4 N whenever the mast is elsewhere, take up the joint's 0.2 mm and the tabs' 1.0 mm, and move the cup by up to about 0.2 mm between places. Screwed, the lap carries the frame's bending (74 N mm at most, 3 N a screw). They also keep a person from lifting a strut out by hand: no sensor watches it | [derived from assumed: the same block, row "with the screws left out"] |
| The snap | Each leg is rooted 4 mm up in the plate, in a pocket, so it is 6 mm long instead of 3.2; 0.9 mm thick instead of 1.9; it gives 0.4 mm instead of 0.7. **1.5 % strain** by the same beam formula that gave 19.5 % | [derived: `snap_leg_strain()`] |
| The strain limit | **1.74 %**: 60 % of the 2.9 % at which Prusament PLA printed flat yields. 60 % is what the snap-fit guide allows for repeated use, 70 % for one use | yield [verified: https://cdn.shopify.com/s/files/1/1745/6181/files/PRUSA_PLA_TechSheet_ENG.pdf, 2026-12-23; the table extracts badly, a tentative reading]; rule [verified: https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf, 2026-12-23]; that the filament bought behaves alike [assumed] |
| What the snap gives up | The barb reaches 0.4 mm under each lip of a 6.0 mm slot, 0.25 mm of a 6.3 mm one, where it reached 0.7 and 0.55 | slot 6.0 to 6.3 [verified: `cad/bought/vslot2020.py`]; whether 0.25 mm holds is B-006 step 4.5's to show |

**Every column now goes on the same way**, the third and the fourth: no rail piece is ever on one frame only, no snap is ever
undone, no lid or back cover of a standing column comes off.

**Revisit if:** B-006 shows a rail end pulled off the 0.25 mm barb, or a leg broken; the M2 thread strips in the 3 mm plate
(then an M2 nut under it, or a longer lap over the rail).

## Amendment 5 (T-0369, R-20261223-2043-worker-T-0369, 2026-12-23): the motors hold for ten minutes, and need not

**Status:** Proposed (agent decision, ADR-0014). Incremental: words only; no part, order or width changes.

**What was wrong.** Section 3 and Amendment 3 said the motors hold the retriever while a column goes on or comes off. The firmware
lets every motor go after 600 s without a command (ICD-03 section 4), and a person can take longer.

**Decision: keep the 600 s; `HOME` follows in any case.** The end cap coming off opens the cover loop, and from then on the firmware
refuses every move until `HOME` and `MEASURE_WALL`, whether the motors held or not. So holding on would save nothing, and it would keep
the track motor warm under printed plastic for as long as a person leaves the job.

| When the motors let go, parked in the tower | What happens | Tag |
| --- | --- | --- |
| Lift | Probably stays: the unpowered motor resists 2.1 times what the carriage's weight can turn the screw with, no friction counted. If it does sink, it goes down at most 143 mm in the empty lift tower, under the tower's lid | [derived from assumed: 1.1 kg, resting torque 5 % of holding; `python3 lanes/fw/idle_hold.py`]; below 2.3 % it could sink. B-002 steps 19 and 20 measure it (TH-P11) |
| Cart | Stays: it takes about 5 N by hand to start it, and by itself it rolls only on a slope over 6 degrees | [derived from assumed: 2.8 kg, 3 N of drag; same script] |
| Head, along the beam | Stays: the beam is level and nothing pushes it. Wherever it stood, the lift tower is clear for it | [derived: ICD-01 section 5, a level change is made there with the reach anywhere] |
| Anything in a person's way | No. The cart's far edge is 362 mm from the seam where a third column goes on, further for a fourth, and the lift tower's lid stays on | [derived: same script; Amendment 3's steps] |

This is no new case: the same happens after every ten idle minutes and every power cut, and `HOME` is safe from any position (ADR-0020).

**Revisit if:** B-002 shows the carriage sinking fast enough to be heard or to hurt something at the bottom (then ADR-0003's 2 mm screw).

## Amendment 6 (T-0494, R-20261229-0340-worker-T-0494, 2026-12-29): the track is looked at on level changes too

**Status:** Proposed (agent decision, ADR-0014). Incremental: firmware only; no part, order, width, name or command changes.

**What was wrong.** A stalled track motor shows only at the next `HOME`: at a job's start and every 50 cards (T-0489), 16 to 20 s each.

**Decision: every fifth level change with nothing on the cup homes the track alone, in the tower, before the lift moves** (about 1.2 s), and counts
a stall in `track_slips` as `HOME` does. Reading the switch without a homing move was rejected: a parked cart stands on the switch's trip point,
so a sound cart may read either way (finding T-0494).

**Lanes affected** (ICD-03 is frozen; ADR-0021 decision 5): `app` (a travel command can answer that the X switch was not found, and `track_slips` can
go up without a `HOME`; today's service stays correct, only later than it could be), `sim` (the twin has neither the look nor its time), `qa` (B-002 step 58
and B-007 step 4.3 settle `look_every`). `mech`, `cad`, `elec`: nothing; the cart meets the switch as `HOME` has it do.

**Revisit if:** B-007 step 4.3 shows that a cart hardly ever loses a step (then `look_every: 0`), or the X switch repeats worse than 0.6 mm.
