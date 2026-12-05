# ADR-0016: Mechanics of the enclosed bin module: fixed beam, lift tower, track in the base

Status: Proposed
Lanes affected: mech, cad, sim, elec, fw, app, vision, bom, docs
Tier: **headline** for three things Tyler would see: a slim **lift tower** at the left end and an **end cap** at the
right, bins **100 mm** tall instead of 90, and a retriever that **releases** a tray instead of pushing it out. The
rest (where rails, motors, tube and cables sit) is incremental.

Run: R-20261204-0743-worker-mech (T-0064). Realises ADR-0015; changes how ADR-0003's X and Y axes are built.
All arithmetic is in `lanes/mech/section_check.py`, which reads `simulation/twin/params.py` and fails if a
stack-up stops fitting. Nothing here is measured. No web lookups succeeded in this run (see "Not verified").

**Amended 2026-12-05 (T-0093): see Amendment 1 at the end.** It corrects the depth to 247 mm, records the front lintel,
decides what carries an upper level (a shelf with land webs and one travel rule) and moves the top guide rail's
support from the lids to the tower and cap.

## Decision in one paragraph

The 50 mm corridor stays, but it holds only the **mast**. A rigid arm cannot retract into it and a held card cannot
pass through it, so the reach axis becomes a **fixed beam** that runs from the lift carriage over the pockets to the
front row, with the head travelling along it, and the retriever changes level in a **lift tower**: a floorless
module, 120 mm wide, at the left end of the wall next to the input/output bin. The **track** (one bought 2020 rail
and its cart) moves into the **base module** under the rear pockets; a second 2020 rail under the lid guides the top
of the mast. The **mast is one piece** per wall height. The **level pitch grows from 90 to 100 mm** so the beam,
its guide and the reach belt have a 15 mm band above the pocket walls. Trays ride **two-stage runners**, seat
against a **hook under spring load**, and open when the hook is released: by a press on the tray face (MVP) or by
the head pressing the same release from inside (upgrade), after which springs pop the tray about 18 mm.

## Two things the ADR-0015 concept cannot do

Coordinates used throughout: Y from the front of the pocket block (0) to the outside back face (244), with the
outside front face at −3 (Amendment 1); pockets end at 194; Z up from the
underside of the bottom bins; X along the wall from the first bin's left edge.

| Claim in ADR-0015 | Arithmetic | Result |
| --- | --- | --- |
| "The arm … retracts into the corridor to change level" | The cup must reach the front-row centre at Y 48.5 from a bearing behind Y 194: 145.5 mm of arm, plus about 40 mm held in the bearing [assumed] = 185.5 mm that must fit behind the pockets when retracted. The corridor is 50 − 3 (shell) = 47 mm clear | **Short by 138 mm.** A sliding arm has no travel at all; a telescoping arm would need four or more stages |
| A held card rides up the corridor with the head | The design card is 63.5 mm across its narrow side [assumed, ADR-0012]; the corridor is 47 mm clear | **Does not pass**, flat, in any orientation |

The bin cannot give more: 250 − 194 = 56 mm is all the printer leaves behind two rows of pockets. Options weighed:

| Option | Why not |
| --- | --- |
| Telescoping or folding arm | Stages or a hinge inside a 47 mm space; droop and play multiply; no worked example found |
| Swing arm stowed along the corridor | Still cannot carry a 63.5 mm card through 47 mm; adds a rotary axis Klipper has no kinematics for |
| Pockets turned 90° (4 per bin, 100 mm corridor) | Loses a third of the capacity per bin and still leaves a rigid arm 50 mm short |
| A well inside one pocket column of each level | Works, and changes nothing outside; costs 2 pockets per level (4 of 36) and a second bin variant. **The fallback** |
| **A lift tower at one end** | Chosen. All storage bins stay identical, no pockets lost, and the end modules are needed anyway (below) |

## The open questions of ADR-0015, decided

| Question | Decision | Alternative | Cost to switch |
| --- | --- | --- | --- |
| Is 50 mm enough for mast, carriage, retracted head, tube and cables? | Enough for mast, lift carriage, both riding motors, tube and cables. **Not** for a retracted head, which no longer exists: the head parks in the tower well | Well inside a bin column | Twin roles, one bin variant; the tower shrinks to a cap |
| Rail per bin: printed segments or a bought rail? | **One bought 2020 rail per wall, in the base module**, under the rear pockets (rail centre near Y 165). The bins carry no rail. A cart on V-wheels across a rail is 63 mm wide and does not fit a 47 mm corridor, and its lower wheels need room below the bins' underside | Printed rail segment in each bin | Unproven joints every 216 mm inside a ±0.75 mm budget; needs its own bench test first |
| How segments join | They do not. Each base module has two saddles the rail drops into; the rail is the straightedge that lines the bases up (ADR-0003's argument, kept) | Butt-joined 216 mm pieces | As above |
| Mast in segments or one piece? | **One piece per wall height** (2020 column plus T8 screw): 240 mm and 182 mm for two levels, 340 and 282 for three [derived]. A leadscrew cannot be joined mid-travel | Segmented column with a belt lift | Belt does not hold unpowered (ADR-0003 requirement) |
| How the top guide closes | A **second 2020 rail clipped under the lid**, over the corridor; a follower on the mast cap runs in its downward slot and holds the mast top front-to-back only. It is also the straightedge for the top row | A channel printed into each lid piece | A step at every lid joint; reprint lids |
| Where the arm retracts | It does not. Fixed beam; levels change in the **lift tower** | — | — |
| Where tube and cables run | Three rolling loops: along the track **in the base** (flat, beside the rail); up the mast **in the corridor**, behind the screw; along the beam inside the 15 mm band. One 2.0 m tube still covers a 4 × 3 wall (1.40 m used) [derived, loop radii assumed] | Coiled tube on the mast | A part swap |
| Feed pile in a plain top pocket or raised? | Superseded by addendum 2: front trays, below | — | — |
| Tray rails, detent, latch, switch, droop, arm reach and push | "Trays" below | — | — |

## The section, as numbers

### Across the corridor (Y), clear 194 to 241 mm

| Item | Y from | Y to | Tag |
| --- | --- | --- | --- |
| Mast: 2020 column, standing on the cart | 219 | 239 | 20 mm section [verified by name, ADR-0003]; position [assumed] |
| Lift carriage plate on the mast's front face, V-wheels on its left and right faces | 210 | 219 | 3 mm spacers + 6 mm plate [assumed] |
| Beam root clamp and reach belt, in front of the plate | 194 | 210 | [assumed] |
| Lift motor (in the base trough) and reach motor (riding the lift carriage), upright, **beside** the mast along X | 196.5 | 238.8 | 42.3 mm flange [assumed, NEMA 17]; 48 mm long [verified, ADR-0005] |
| T8 screw, above the lift motor | 214.5 | 222.5 | 8 mm [verified by name, ADR-0003] |
| Top guide rail under the lid | 219 | 239 | as the mast |
| Mast umbilical loop, behind the screw | 230 | 240 | 10 mm chain, 20 mm radius [assumed] |

A motor fills the corridor from front to back, so the riding parts sit **in a row along the wall**: lift motor and
screw, mast, reach motor. From the mast centre that row reaches 32.5 (half a 65 mm plate) + 2 + 42.3 = **76.8 mm
each way** [derived from assumed]. A column centre is only 36 mm from the end of the last bin, so the retriever
overhangs both ends of the bins. That is why there are end modules, whatever else is decided.

### Along the wall (X)

| Quantity | Value | Working |
| --- | --- | --- |
| Lift tower width | 120 mm | well centre 37 mm left of the first bin (card edge 5.2 mm from the bin's side) + 76.8 + 2 + 3 shell = 118.8 |
| End cap width | 50 mm | 76.8 − 36 + 2 + 3 = 45.8 |
| MVP outside | **818 × 247 × 273 mm** (was 244, Amendment 1) | 120 + 3 × 216 + 50; 3 + 194 + 47 + 3; 70 base + 2 × 100 + 3 lid |
| Track travel | 649 mm (was 576) | well centre to last column centre |
| Track rail | 714 mm under the cart; 812 mm available inside the shell | a 750 mm rail [length availability not verified] |

All [derived] from [assumed] inputs. Swapping the lift's V-wheel plate for a miniature rail block (27 mm wide)
would narrow both end modules by about 19 mm each; left to the task that draws the retriever.

### Up the headroom (Z), per level

| Layer, from the pocket wall top (40.8 mm, [measured: finding T-0057]) upward | mm | Tag |
| --- | --- | --- |
| Gap under a held card when travelling | 2.0 | [assumed]; B-002 informs it |
| Card | 0.3 | [verified, ADR-0003] |
| Head: relaxed cup lip to the underside of the beam | 40.0 | [derived] 37.8 pocket depth − 0.3 + 1.5 switch trip and stop + 1.0 beam above the walls |
| Beam band: beam, guide, reach belt | 15.0 | [assumed] |
| Left under the bin above | 1.9 | [derived] |
| **Headroom needed** | **59.2** | so level pitch = **100 mm** |

At the 90 mm pitch the same sum leaves a 5 mm band: thinner than a 6 mm GT2 belt, and nothing bought guides a
head in it. Each millimetre of pitch is a millimetre of band. The head must fit 40 mm below the beam plus the band
itself: with the cup about 15 mm tall, the 34 mm spring of B-002 has to sit beside the plunger, not above it.

Lift travel is 141.3 mm for two levels, 241.3 for three, 341.3 for four [derived]. The beam is fixed, 163.5 mm from
its root to the front-row cup; a 40 × 5 mm steel flat or two 8 mm steel rods droop about 0.03 mm under a 150 g head
[derived; head mass assumed]. The head travels 117 mm along it (one row pitch plus 10 mm at each end), not 200.

## Growing the wall

**A bin sideways** (the wall grows to the right; the tower stays put):

1. Power off with the head parked in the tower. Take off the end cap segments, the right-hand lid piece and the cap's base.
2. Set the new base module against the last one, then the new bins on it. Bins are identical and carry no track parts.
3. Swap both 2020 rails (track and top guide) for ones 216 mm longer, and the track belt for one 432 mm longer.
   Drop the track rail into the saddles of every base; it pulls them into line.
4. Refit the cap, with the belt idler, at the new right end. Tension the belt.
5. Re-calibrate: home X; run the column calibration for **every** column (the rail and belt changed), then the
   level table for the new columns only. Y and Z are untouched.

**A level:**

1. Power off, parked low. Lift off the lid pieces together with the top guide rail.
2. Add a row of bins, one tower segment and one cap segment.
3. Swap the mast column and the screw for the next length (100 mm longer); move the lift motor, nut and carriage
   across. Lengthen the mast umbilical loop by 50 mm; the tube is already long enough.
4. Refit the lid and top guide on the new top row.
5. Re-calibrate: home Z; set the lift travel in the firmware config; run the level table for **all** levels (the mast
   changed) and the column calibration for the new level. X is untouched.

## Trays

Requirements for the input/output bin and its three trays. Geometry is `cad`'s (T-0065); these are the mechanics.

| Item | Decision | Numbers | Tag |
| --- | --- | --- | --- |
| Rails | **Two-stage runner under each tray** (a 4 mm plate between the bin floor and the tray floor). There is no room beside a tray: 72 − 64.9 = 7.1 mm between neighbours. Each stage keeps 45 mm engaged at the full 97 mm travel | bin floor 3 + runner 4 + tray floor 2 + 100 cards 30.5 = 39.5 mm, under the 40.8 mm wall top | [assumed] thicknesses |
| Side-to-side and up-down location | The runner dovetails, 0.25 mm play per joint | ±0.25 mm | [assumed] until B-003 |
| Seat along the slide | A **hook** at the rear catches the tray; two eject springs (the head's RS 821-251, already on the proposed order) push the tray forward onto the hook. The hook face is the datum, loaded the same way every time | target ±0.3 mm against the ±0.7 mm requirement; holds shut with 2.9 N | spring rate 0.06 N/mm [verified, finding T-0054]; rest [assumed] |
| Detent | None. The hook is the detent | — | — |
| Push-latch | Pressing the lower part of the tray face lifts the hook; the springs pop the tray **18 mm** when full, about 23 mm when empty; the user pulls it the rest of the way. Push it shut until the hook clicks | pop from friction 0.3 | [derived from assumed] |
| Seated switch | One switch per tray at the hook, wired normally closed and in series: one input says "all trays seated" | 3 switches | [assumed]; input choice is `elec`'s |
| Droop fully out, 100 cards (0.24 kg) | 0.93 mm at the front edge with two stages; a one-stage tray limited to 70 mm travel droops 0.65 mm | sill clearance needed: 1.5 mm | [derived from assumed play] |

**Can the arm eject a tray?** Reach is not the limit: the head runs to the front-row centre, 48.5 mm from the front
face, on every level. A full push is not possible, though. A pusher low enough to catch a tab on the tray would hit
that tab, or the pocket walls, when the head travels with a card 2 mm above the walls; a tab tall enough to catch a
high pusher blocks the card. So the upgrade is: a finger beside the cup (34 mm off centre, outside the card's width)
**presses the hook release** at the tray's rear corner by lowering the lift 1.5 mm with no card held, and the springs
present the tray 18 mm proud. Force needed is about 1 N [assumed]; the lift can give far more. Unproven until
measured. A whole-pile powered eject would need a constant-force spring and a soft stop: not in the MVP.

### Bench steps proposed for B-002 (need the printed tray and its bay from T-0065)

23. **Tray seat.** Shut the tray 30 times with 50 cards on it. Each time measure, with the calipers' depth rod, from
    the bin front to the tray face at the same mark. Record the spread. Pass: within 0.6 mm in total (±0.3).
24. **Release and pop.** Kitchen scale against the release: record the force at which the hook lets go, three times
    each with 0, 50 and 100 cards. Each time measure how far the tray comes out by itself. Pass: under 150 g on the
    scale; at least 12 mm out with 100 cards.
25. **Droop.** Pull the tray fully out with 100 cards. Measure the drop of its front edge against the shut position.
    Pass: under 1.5 mm, and the tray slides back in without lifting.
26. **Release by the head** (stage 2, lift rig). With the release tab under the head's finger, lower the lift in
    0.5 mm steps until the hook lets go. Record the step, and whether the head's contact switch tripped first.
    Then measure, with the ruler, how far the cup centre can travel along the beam and where the tab sits in that range.

## Consequences

- **`cad` (T-0065, in progress in parallel):** (1) level pitch 100 mm; (2) bins need **no rail features**, and their
  sides must be **open above the pocket walls behind a 16 mm front lintel** (was "over the full depth", Amendment 1), not only in the corridor, because the beam
  crosses from bin to bin with the head; (3) two new parts per level, a tower segment (120 × 247 × 100, no floor) and
  a cap segment (50 wide), plus their lid and base pieces; (4) the base carries two rail saddles and is open under
  the corridor to at least 20 mm depth, deeper (64 mm) where the lift motor travels; (5) the lid carries the top
  guide rail; (6) tray on a two-stage runner, hook, release paddle, three switch seats.
- **`cad` (T-0060):** the head is at most 40 mm from cup lip to the underside of the beam, with nothing above the
  15 mm band; it carries the release finger.
- **`mech` (T-0055):** re-scope. The guide is for a fixed beam inside a 15 mm band, 164 mm cantilever, 117 mm travel.
- **`sim` (T-0063):** the level change is "go to the well, lift, come back", not a retract: about 2.5 s of extra
  track travel on an average cross-level move and 0.7 s when filing from the feed tray, at 200 mm/s [assumed].
  The demo already draws it; the twin does not time it yet. The tray pop replaces the push.
- **`app`:** keep a scratch pocket on every level so a dig never crosses levels; plan moves level by level.
- **`fw`:** X travel 649 mm with home at the well; Y travel 117 mm, homing toward the corridor; Z per the table.
- **`elec`:** one more input (trays seated); the track motor sits in the tower's base; cable runs per the loops above.
- **`vision` / `elec`:** the well is a clear shaft 241 mm deep inside (247 outside) and a level tall or more. A camera at its foot would
  give back the two station pockets (19 and 1). Not decided here.
- **`bom`:** two 2020 rails of about 750 mm, a 240 mm column, a T8 screw of 182 mm (a 200 mm one trimmed), three
  switches, a small cable chain. None priced: see below.
- **ADR-0003:** the X rail moves into the base and the Y axis becomes a head on a fixed beam; drives are unchanged.

**What would make us revisit it**

1. Tyler does not want the tower: take the fallback (a well in one pocket column per level, 4 pockets lost).
2. The retriever, once drawn, is narrower than 2 × 76.8 mm: shrink the tower and cap.
3. The head, once drawn, needs more or less than 40 mm, or the beam more or less than 15: move the level pitch.
4. Bench steps 23 to 25 fail: one-stage tray with 70 mm travel, or a bought push latch.

## Not verified

Two lookups were attempted (2020 rail lengths and prices; the tube's rated bend radius) and both stopped at an
approval prompt that nobody could answer, so they were skipped. Therefore: the 750 mm rail length, the 20 mm and
15 mm loop radii against the tube's rating, every new part's price and stock, and the V-wheel and motor flange sizes
are `[assumed]`. Prices already verified in ADR-0003 (2020 rail €3.27 for 500 mm, €4.57 for 700 mm, 2026-12-01)
are the only cost evidence for the rails.

## Amendment 1 (2026-12-05, T-0093): what carries an upper level, the top guide rail, and the drawn shell

Run: R-20261204-1925-worker. Tier: incremental, with one thing Tyler would see in the demo: with a card on the cup the
head draws back to the rear row before the track moves. Arithmetic: `lanes/mech/section_check.py` (last block), which
fails if a figure here stops holding. Nothing is measured; PLA values are `[assumed]`. Where this amendment and the text
above disagree, the amendment holds; the numbers above are corrected in place and marked.

### A1. Corrections: the ADR now says what was drawn (finding T-0067)

| Was | Is | Why |
| --- | --- | --- |
| Outside depth 244 mm | **247 mm** = 3 front wall + 194 pockets + 47 corridor + 3 back panel. MVP outside 818 × 247 × 273 mm; tower and cap segments 247 deep | The first sum left out the front wall. The back panel stands inside the 50 mm, so the corridor is 47 mm clear, as every stack-up above already assumed |
| "Y from the bin's front face (0)" | Y = 0 is the front of the pocket block. The outside front face is at −3, the back panel's inner face at 241, the outside back at 244 | Pocket positions are unchanged |
| Bin sides "open above the pocket walls over the full depth" | Open **behind a 16 mm front lintel**: each bin keeps a hollow beam behind its front wall, from 45.1 mm above its underside to its top | It is the only place a bin can touch the one above (A2) |
| (not stated) | **Head and beam stay behind y = 18.5 mm** at every height; nothing on the head may pass under a lintel | 2.5 mm behind the lintel's back. Binds T-0055 (beam) and T-0060 (head) |
| Tray with a rear push tab | **No push tab.** The tray face ends level with the pocket walls | The retriever releases a latch; it never pushes a tray |
| (not stated) | **The input/output bin is on the top level** | Its front is cut away for three trays and cannot carry a bin |

### A2. What carries an upper level: a front shelf, stiffened by webs on the lands, and one travel rule

The beam is fixed, reaches from the corridor to the front row and travels the whole wall on every level, and the mast
fills the corridor. So a bin can meet the bin below only in the first 18.5 mm behind the front wall: an upper bin is
a shelf, 194 mm deep, standing on a 19 mm strip, with its weight about 90 mm behind that strip. No arrangement of
this retriever avoids that; the fallback well-in-a-bin does not either, because it is the beam that sweeps, not the tower.

| Option | Back edge sag, full, after creep | Rear-row height change, empty to full | Verdict |
| --- | --- | --- | --- |
| Shelf as drawn: lintel, three wedge clips | 0.81 mm of 1.9 mm room | **0.215 mm**: more than half a card (0.15), the limit of the service's height check | Clears, but the machine would see a bin filling as a miscount. Passes only above 4,200 MPa; PLA is taken as 3,000 |
| **The same shelf with a 3 mm web on each land between front pockets, and the travel rule** | 0.15 mm | **0.04 mm** | **Chosen.** Passes the height check down to 770 MPa, a quarter of the assumed modulus |
| A bought rail or bracket under each upper level | — | — | No place for it: anything along the wall crosses the tower well or the corridor |
| Solid bin sides and a retracting reach | — | — | Reopens this ADR's first decision (a rigid arm is 138 mm short) |

All `[derived from assumed]`: bin 0.56 kg `[volume measured in CAD, finding T-0067; density assumed]`, 600 cards 1.09 kg
`[verified card weight]`, moment 1.49 N m full with the cards taken at their rows (T-0067 took 1.3 with everything at
the bin's centroid), PLA 3,000 MPa halved for creep, the neck bending alone. The webs make the neck 5.5 times stiffer
by cad's figure and 9.9 by the section's second moment; 5.5 is used. With the webs in, the neck is no longer the soft
part, and what is left (the clip joint, the lintel) is not calculated: **bench request B-005 measures it** and its
coupon must carry the webs.

**The webs.** One on each land between two front pockets, 3 mm thick, from the pocket wall top up into the lintel,
no further back than the lintel (y ≤ 16). A card going down into its own pocket passes 2.0 mm from each. A card
carried sideways along the front row would hit them, hence:

**The travel rule.** *While the pump is on, the track moves only with the head over the rear row.* The head draws
back along the beam first, the track (and the lift, in the well) moves, then the head goes forward. With the pump
off the head travels as before. The firmware enforces it, keyed on the pump, because a wrong move breaks plastic.

| Cost of the rule | Figure | Tag |
| --- | --- | --- |
| A carried travel between two storage pockets | 0.64 s longer on average, 1.37 s at worst | [derived] `movetime.py` on the configured limits, all `[assumed]` |
| Filing one card | 0.31 s longer: 0.5 min per 100 cards. The feed tray and the photo station share a column, so only the last leg pays | [derived] |
| A first 100-card deck pull (about 3,570 card moves, finding T-0082) | about 38 min on about 21 h | [derived] |
| Firmware | `_GOTO` and `PARK`: one reach move before the track moves and one after, when the pump is on. `HOME` already homes the reach before the track | lane `fw` |
| Twin and demo | `movetime.travel_segments` and the twin's `_travel` take the same rule, so the clock and the demo show it | lane `sim` |

**Standing before it is fastened.** An upper bin tips backward until its clips are in (finding T-0106). A printed
**prop**, 59.0 mm tall, stands on the rear pocket walls of the bin below and holds the upper bin level while the three
clips go in; it then comes out backward through the corridor, which is still open because **the back panels go on
after the bins**. So the order is: bottom bins, upper bin onto the prop, clips, prop out, and the back panels last.
One loose tool, no change to any piece. A bottom bin needs none: its base
carries it forward of y = 128 and two full bins' weight acts at y = 92.

**What would break it.** Sustained stiffness below 770 MPa (height check) or 120 MPa (touching the level below); a
clip joint that opens under 1.5 N m (B-005); and a crash: if the cup's switch fails and the lift stalls on a stack,
139 N at the cup `[59 N cm motor verified; screw efficiency 0.3 assumed]` puts 20 N m on an upper bin's shelf,
14 times its working load, and it will break at the neck. The lift motor's current should be set so it stalls well
under that; `fw` and `elec` own the number, B-002 stage 2 measures it.

### A3. The top guide rail is carried by the tower and the cap, not by the lids

As drawn, five loose lid plates hang on the rail by eight snaps, and the lids rest on the bins' front shelf and on
3 mm back panels. Checked by hand:

| Question | Answer | Tag |
| --- | --- | --- |
| How hard does the mast push on the rail? | 1.8 to 2.5 N, always backward: the mast and its motors stand 64 mm behind the track rail and outweigh the head and beam in front of it. It would reverse only if head and beam weighed 2.7 times what is assumed | [derived from assumed masses] |
| Can the back panels take it? | **No.** A 3 mm panel pushed at its top edge, with a tongue joint half way up, is a hinge. They close the corridor and carry nothing front to back | by inspection of the drawn joints |
| Can the lids on the bin fronts take it? | Poorly: both shelf necks bend, 39 µm per newton, 78 after creep. The 0.7 N that changes between rows and at a touch would move the cup 0.04 mm, more than the 0.030 mm touch repeatability asked for (TH-H2) | [derived from assumed] |
| Can the rail itself, held at the two end modules? | **Yes.** Spanning 700 mm between tower and cap it gives 15 µm per newton at mid-span: 0.008 mm at the cup. Breaks only below a second moment of 1,900 mm⁴; a 2020 section is taken as 6,900 | [derived]; section property [assumed], not looked up |

So: **each end of the top guide rail sits in a seat on the top tower segment and the top cap segment**, near the corner
where their rear and outer walls meet (the mast never reaches there). The steady backward push holds the rail against
those seats. The lids no longer carry the rail; their snaps only steady it between the ends.

That settles how the lids go on. The rail is laid into its two end seats **first**, with the mast's follower already in
its slot, lids off and everything in view; then each lid plate is pressed down onto the rail from above. No joint
between lid pieces is needed, nothing is turned over, and to add a bin or a level the lids lift off and the rail stays
or is swapped by itself (steps 1 and 4 of both lists in "Growing the wall" change accordingly).

### A4. What this asks of other lanes

- `cad`: the land webs in `_lintel()`; the two rail end seats on the tower and cap segments; the prop; B-005's coupon
  with webs (T-0095); `verify()` sweeps a carried card along the rear row only and the empty head along both.
- `fw`: the travel rule in `_GOTO` and `PARK`, a check in `test_macros.py`, ICD-03 section 4; a lift current limit.
- `sim`: the same rule in `movetime.travel_segments` and the twin; the demo then shows it.
- `docs`: assembly chapter 12 (rail first, lids pressed on) and the prop in the upper-bin steps.
- `mech` (T-0094): ICD-01 takes the 247 mm depth, the y = 18.5 line and the rule's geometry.
