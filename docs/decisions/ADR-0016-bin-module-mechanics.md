# ADR-0016: Mechanics of the enclosed bin module: fixed beam, lift tower, track in the base

Status: Proposed
Note 2026-12-11 (T-0227): the station pockets "19 and 1" are in the old row-by-row numbering; by column (ICD-01 section 2) they are 7 and 1. The decision is unchanged.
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

**Amended 2026-12-05 (T-0069): see Amendment 4 at the end.** A tray is held shut by one magnet pair and a lip on
its face, not a hook and springs: there is no room for a hook, a spring or a paddle behind or under a tray. It places
the three seated switches (one per tray, three inputs) and the lift's home switch and its stop in the tower (ADR-0020).
**T-0165 (2026-12-06) re-placed** the seated switch (into the lintel, adjusted by a grub screw in the lip), both magnet
seats (a 4.0 mm lip) and the Z home switch (slotted), in place in Amendment 4.

**Amended 2026-12-05 (T-0055): see Amendment 3 at the end.** It chooses the reach guide (a miniature linear rail under a
steel flat beam) and drive (a NEMA 11 beside the lift plate, a 16-tooth GT2 pulley, an L-shaped belt loop), settles
conflicts 2 and 3 of finding T-0103 and the beam root, and drops the lift plate's top under the band.

**Amended 2026-12-05 (T-0126): see Amendment 2 at the end.** It designs what rides the top guide rail (a small roller
on a cap on the mast), seats both rails in drop-in sockets at the tower and the cap, sets both rails to 800 mm and
the mast column to 236 mm, and replaces the "Not verified" section with looked-up figures.

**Note 2026-12-24 (T-0422): where the mast's cables loop.** Not behind the lift screw. That room is 10 mm front to back (y 230 to 240),
and the narrowest chain found is 13.3 mm across, the 10 × 10 mm one 17.2; a loose bundle there would hang next to a turning screw.
T-0406 drew the loop as a second, smaller chain (7 × 7 mm inside, 217 mm, R 15) that stands over the track motor beside the reach motor: its
fixed end on the mast loop's foot (P-035, on the cart), its moving end on the reach motor mount's tongue. A 10 × 10 mm chain does not fit there either: its
loop needs 49.5 mm along the wall and there are 42.8. The tube is rated for 10 mm (Amendment 2, "The tube rule"), so R 15 gives it ×1.5
where the 20 mm loop gave ×2; the track loop is drawn at R 24.9, not 40, ×2.5. Ends, lengths and what goes in: ICD-02 section 4.
*[2026-12-25, T-0443: from the moving end the cables rise in front of the chain and lie on the reach motor mount's tab and on a post between the belt's strands on
the root block; behind the mount the top guide rail stands in their way.]*

**Amended 2026-12-05 (T-0155): see [ADR-0027](ADR-0027-wall-grows-by-columns.md)**, on Tyler's override O-5. Where
the two disagree, ADR-0027 holds. It replaces: the **track belt** (a printed rack in every base and a pinion on a
motor riding the cart); the **one-piece rails** (543 mm in the starter, 216 mm in each add-on column, both rails;
not 800 mm); the **top rail hanging between tower and cap** (a fixed joint frame holds it at every column's right
edge; the cap's sockets go, Amendment 2 parts B3 and B5); the track motor in the tower base and the idler in the
cap; and the whole of **"Growing the wall"** below ("A level" is out of scope, "A bin sideways" is ADR-0027
section 3). Unchanged: the tower, the fixed beam, the mast, the follower, the tower's sockets, the tower and cap
widths, the trays, Amendment 1.

**Restated 2026-12-10 (T-0180).** The cap is 82 mm (ADR-0027 Amendments 1 and 2), not 50, so the MVP is 850 × 247 ×
275 mm; the overhang toward the cap is 107.0 mm in the base and 62.7 above it (64.2 since C7), stated once in ICD-01 section 5; the
follower carries 2.74 to 3.68 N as drawn (B2 and C6 item 5: the drawn 27 g head, T-0060; track motor axis at y 203.62, T-0189; restated by T-0246); Amendment 2's 0.016 mm cup give is for the one 800 mm rail, and as
built (rail pieces on joint frames) it is 0.014 mm. Figures below are left as they were found, each with a pointer.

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
| Mast in segments or one piece? | **One piece per wall height** (2020 column plus T8 screw): 240 mm and 182 mm (175 since T-0374, C8) for two levels, 340 and 282 for three [derived]. A leadscrew cannot be joined mid-travel | Segmented column with a belt lift | Belt does not hold unpowered (ADR-0003 requirement) |
| How the top guide closes | A **second 2020 rail clipped under the lid**, over the corridor; a follower on the mast cap runs in its downward slot and holds the mast top front-to-back only. It is also the straightedge for the top row | A channel printed into each lid piece | A step at every lid joint; reprint lids |
| Where the arm retracts | It does not. Fixed beam; levels change in the **lift tower** | — | — |
| Where tube and cables run | Three rolling loops: along the track **in the base** (flat, beside the rail); up the mast **in the corridor**, behind the screw *[2026-12-24, T-0422: beside the reach motor, over the track motor]*; along the beam inside the 15 mm band. One 2.0 m tube still covers a 4 × 3 wall (1.40 m used) [derived, loop radii assumed] *[2026-12-31, T-0587: one piece still, 2.1 m, ICD-02 section 4]* | Coiled tube on the mast | A part swap |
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
| Mast umbilical loop, over the track motor beside the reach motor *[2026-12-24, T-0422: was "behind the screw", 230 to 240, a 10 mm chain of 20 mm radius]* | 202.5 | 215.5 | 7 × 7 mm chain, 13 mm across *[T-0445: as bought]*, 15 mm radius, X +66 to +106 from the mast [derived from CAD: T-0406] |

A motor fills the corridor from front to back, so the riding parts sit **in a row along the wall**: lift motor and
screw, mast, reach motor. From the mast centre that row reaches 32.5 (half a 65 mm plate) + 2 + 42.3 = **76.8 mm
each way** [derived from assumed]. A column centre is only 36 mm from the end of the last bin, so the retriever
overhangs both ends of the bins. That is why there are end modules, whatever else is decided.

### Along the wall (X)

| Quantity | Value | Working |
| --- | --- | --- |
| Lift tower width | 120 mm | well centre 37 mm left of the first bin (card edge 5.2 mm from the bin's side) + 76.8 + 2 + 3 shell = 118.8 |
| End cap width | 50 mm (**82 mm since ADR-0027 Amendment 1, confirmed by its Amendment 2**: the track motor rides the cart 107.0 mm toward the cap) | 76.8 − 36 + 2 + 3 = 45.8 |
| MVP outside | **818 × 247 × 273 mm** (was 244, Amendment 1). **Now 850 × 247 × 275 (T-0180): the 82 mm cap (ADR-0027 Amendment 1) and the 5 mm lid (ADR-0018 Amendment 1); ICD-01 section 5 is the one statement** | 120 + 3 × 216 + 50; 3 + 194 + 47 + 3; 70 base + 2 × 100 + 3 lid (now + 82 cap, + 5 lid) |
| Track travel | 649 mm (was 576) | well centre to last column centre |
| Track rail | 714 mm under the cart; 812 mm available inside the shell | an **800 mm** rail (Amendment 2; was "a 750 mm rail", drawn 808 by T-0121) |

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

*[2026-12-05, ADR-0027: superseded. Nothing is swapped when a column is added; see ADR-0027 section 3. Kept for the record.]*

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
| Rails | **Two-stage runner under each tray** (a 4 mm plate between the bin floor and the tray floor). There is no room beside a tray: 72 − 64.9 = 7.1 mm between neighbours. Each stage keeps 45 mm engaged at the full 97 mm travel | bin floor 3 + runner 4 + tray floor 2 + 100 cards 30.5 = 39.5 mm, under the 40.8 mm wall top *[2026-12-06, T-0094: the drawn tray's pile floor is 4.8 mm above the underside, not 9.0; ICD-01 section 2]* | [assumed] thicknesses |
| Side-to-side and up-down location | The runner dovetails, 0.25 mm play per joint | ±0.25 mm | [assumed] until B-003 |
| Seat along the slide (**superseded by Amendment 4**) | A **hook** at the rear catches the tray; two eject springs (the head's RS 821-251, already on the proposed order) push the tray forward onto the hook. The hook face is the datum, loaded the same way every time | target ±0.3 mm against the ±0.7 mm requirement; holds shut with 2.9 N | spring rate 0.06 N/mm [verified, finding T-0054]; rest [assumed] |
| Detent | None. The hook is the detent | — | — |
| Push-latch (**superseded by Amendment 4: no push-latch, no pop**) | Pressing the lower part of the tray face lifts the hook; the springs pop the tray **18 mm** when full, about 23 mm when empty; the user pulls it the rest of the way. Push it shut until the hook clicks | pop from friction 0.3 | [derived from assumed] |
| Seated switch (**superseded by Amendment 4: one per tray, each on its own input, in the lintel**) | One switch per tray at the hook, wired normally closed and in series: one input says "all trays seated" | 3 switches | [assumed]; input choice is `elec`'s |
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
    the bin front to the tray face at the same mark. Record the spread. Design target: within 0.6 mm in total
    (±0.3). Pass: within ±0.7 mm of the first (TH-Y1), and only if the lead-in passes at 2.0 mm (TH-P14)
    *[2026-12-06, T-0094, from finding T-0090]*.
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
  guide rail; (6) tray on a two-stage runner, hook, release paddle, three switch seats (*hook and paddle superseded by Amendment 4*).
- **`cad` (T-0060):** the head is at most 40 mm from cup lip to the underside of the beam, with nothing above the
  15 mm band; it carries the release finger (*no finger: superseded by Amendment 4, out of the manifest since T-0472*).
- **`mech` (T-0055):** re-scope. The guide is for a fixed beam inside a 15 mm band, 164 mm cantilever, 117 mm travel.
- **`sim` (T-0063):** the level change is "go to the well, lift, come back", not a retract: about 2.5 s of extra
  track travel on an average cross-level move and 0.7 s when filing from the feed tray, at 200 mm/s [assumed].
  The demo already draws it; the twin does not time it yet. The tray pop replaces the push (*superseded by Amendment 4: no pop*).
- **`app`:** keep a scratch pocket on every level so a dig never crosses levels; plan moves level by level.
- **`fw`:** X travel 649 mm with home at the well; Y travel 117 mm, homing toward the corridor; Z per the table.
- **`elec`:** one more input (trays seated); the track motor sits in the tower's base; cable runs per the loops above.
- **`vision` / `elec`:** the well is a clear shaft 241 mm deep inside (247 outside) and a level tall or more. A camera at its foot would
  give back the two station pockets (19 and 1). Not decided here.
- **`bom`:** two 2020 rails of 800 mm and a 236 mm column (Amendment 2; were "about 750 mm" and 240), a T8 screw of 182 mm (a 200 mm one trimmed; **175 since T-0374, C8**), three
  switches, a small cable chain. None priced: see below.
- **ADR-0003:** the X rail moves into the base and the Y axis becomes a head on a fixed beam; drives are unchanged.

**What would make us revisit it**

1. Tyler does not want the tower: take the fallback (a well in one pocket column per level, 4 pockets lost).
2. The retriever, once drawn, is narrower than 2 × 76.8 mm: shrink the tower and cap.
3. The head, once drawn, needs more or less than 40 mm, or the beam more or less than 15: move the level pitch.
4. Bench steps 23 to 25 fail: one-stage tray with 70 mm travel, or a bought push latch.

## Not verified

Replaced 2026-12-05 (T-0126). The two lookups this section said were skipped have been made: see
`lanes/bom/findings/T-0077.md` (rail lengths and prices, the tube's rated bend radius, the 2020 section, wheel,
pulley, coupler, motor and switch sizes, all with sources) and Amendment 2, part B4, which takes them into the design.
What is still `[assumed]` after that finding: the slot lip's thickness and shape, the T8 nut's flange (read since: C8), and every
figure in this ADR that no page states (loop radii, masses, PLA properties).

## Amendment 1 (2026-12-05, T-0093): what carries an upper level, the top guide rail, and the drawn shell

Run: R-20261204-1925-worker. Tier: incremental, with one thing Tyler would see in the demo: with a card on the cup the
head draws back to the rear row before the track moves. Arithmetic: `lanes/mech/section_check.py` (last block), which
fails if a figure here stops holding. Nothing is measured; PLA values are `[assumed]`. Where this amendment and the text
above disagree, the amendment holds; the numbers above are corrected in place and marked.

### A1. Corrections: the ADR now says what was drawn (finding T-0067)

| Was | Is | Why |
| --- | --- | --- |
| Outside depth 244 mm | **247 mm** = 3 front wall + 194 pockets + 47 corridor + 3 back panel. MVP outside 818 × 247 × 273 mm (now 850 × 247 × 275: ICD-01 section 5); tower and cap segments 247 deep | The first sum left out the front wall. The back panel stands inside the 50 mm, so the corridor is 47 mm clear, as every stack-up above already assumed |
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
| A first 100-card deck pull (about 3,570 card moves, finding T-0082) | about 18 min on about 21 h (20.8 to 21.1 h) *[2026-12-06, T-0094: was "about 38 min"]* | [derived from assumed: the twin, finding T-0123] |
| Firmware | `_GOTO` and `PARK`: one reach move before the track moves and one after, when the pump is on. `HOME` already homes the reach before the track | lane `fw` |
| Twin and demo | `movetime.travel_segments` and the twin's `_travel` take the same rule, so the clock and the demo show it | lane `sim` |

**Standing before it is fastened.** An upper bin tips backward until its clips are in (finding T-0106). A printed
**prop**, 59.0 mm tall, stands on the rear pocket walls of the bin below and holds the upper bin level while the three
clips go in; it then comes out backward through the corridor, which is still open because **the back panels go on
after the bins**. So the order is: bottom bins, upper bin onto the prop, clips, prop out, and the back panels last.
One loose tool, no change to any piece. A bottom bin needs none: its base
carries it forward of y = 128 and two full bins' weight acts at y = 92.

**The lintel's top since it was cut (2026-12-22, T-0287).** The figures above took the lintel whole. Every bin's 4 mm top
plate now has two slots for the joint frames' hooks (x 2 to 10.2 and 205.8 to 214, y 10.4 to 14.4; T-0251) and a lid's reed seat
with its wire channel (T-0270). **The shelf still holds, and no figure above moves by more than a tenth:**

| What | Whole top | As drawn | Limit |
| --- | --- | --- | --- |
| Bearing between two bins | 3,985 mm² | 3,784 mm² (3,920 with the hook slots alone) | — |
| Peak pressure, upper bin full (only the strip behind y 13.8 pushes; the clips pull 27 N each) | 0.40 MPa | 0.41 MPa | 10 |
| The top plate's give, as a share of the neck's | — | 5 % | 10 % |
| Back edge sag, full, after creep, **if both ends outside the slots carried nothing at all** | 0.147 mm | 0.163 mm at most | 1.9 |
| Rear row, empty to full, on the same bound | 0.039 mm | 0.043 mm at most (0.087 at half the modulus) | 0.15 |

The neck sets the sag and has no cut in it; the land webs stand at x 72 and 144 and the nearest clip 22.8 mm from a slot. A
lower bin's slots are empty: hooks are used only on the top level, where nothing stands on the lintel, so a hook's pull and the
shelf's load never meet. `[derived from assumed: lanes/mech/section_check.py, rows "T-0287"]`; how far a clip gives is not known,
and ten times softer or stiffer the cuts still cost the joint face under 1 % of its stiffness. **B-005's coupon** has one slot in
its 72 mm. One printed without it is still a fair test: it can read at most 1.165 times stiffer, so a full back edge of
**0.257 mm or less** (rear row 0.086, after a week 0.429) passes for the slotted bin too; 0.09 is expected.

**What would break it.** Sustained stiffness below 770 MPa (850 on the bound above) (height check) or 120 MPa (touching the level below); a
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

## Amendment 2 (2026-12-05, T-0126): what rides the top guide rail, and how both rails are joined to the machine

Run: R-20261205-0927-worker. Tier: incremental, with two things Tyler would see in the demo, because he asked for them
(override O-3, `human/REVIEW.md` section 0: "connection points between the rails doesn't seem to connect (the top
rail visually doesn't do anything)"): **a roller on top of the mast that runs in the top rail's slot, and each end of
both rails standing in a printed socket.** Arithmetic: `lanes/mech/section_check.py` parts 11 and 12, which fail if a
figure here stops holding. Nothing is measured. Where this amendment and the text above disagree, the amendment holds.

Frame: the bin frame, 3 × 2 wall. `X` is the mast centre (−37 in the well to 612 at the last column). The top guide
rail's section is y 219 to 239, z 180 to 200; the track rail's is y 155 to 175, z −31 to −11 `[cad: bin_shell.py]`.

### B1. Why the mast needs something at its top

The mast stands on a cart whose four wheels grip one 20 mm rail. That holds it along the wall but barely against
tipping front to back, and the head moving along the beam, or pressing on a stack, changes the tipping load each time.

| Cup height change between the two rows and at a touch | Figure | Tag |
| --- | --- | --- |
| Mast top free (nothing in the top rail) | **0.065 mm**, against the 0.030 mm asked of a touch (TH-H2). 0.014 mm of it is the column itself bending, so no wheel however stiff brings it under half of TH-H2 | [derived]; wheel stiffness 1,000 N/mm `[assumed]`, on no page |
| The same with 0.05 mm of play at one wheel row | 0.29 mm more, and not repeatable | [derived] |
| Mast top held by the follower in the top rail | **0.016 mm**, 4.0 times less, and the same at every visit to a pocket, so calibration by touch takes it out; of it, **0.001 mm** is scatter (0.1 N spread in the cup spring's trip force `[assumed]`) | [derived] on the drawn 202.6 mm lever (T-0147, restated by T-0164); rail second moment 6,531 mm⁴ `[verified, finding T-0077]`, supports 772 mm apart. **This is the one 800 mm rail, which ADR-0027 replaces with pieces on joint frames: as built the repeatable part is 0.014 mm and the scatter 0.001 mm (ADR-0027 Amendment 2, `section_check.py` "0027 top rail on joint frames")** |

Free, the mast top would also lean about 0.31 mm backward `[derived from assumed]` and move with every wheel
adjustment. Held, the wheels' play is always taken up the same way.

Amendment 1 asked that the give of the rail move the cup by under a third of TH-H2. **Ruling (T-0164), replacing the
"half" of T-0126:** the give is split in two. Its repeatable part (what changes between rows and with the touch force
itself) is the same at every visit and is taken out by touch calibration, so it may use **all of TH-H2**: 0.016 mm
against 0.030 on the drawn lever. Its scatter part (the trip-force spread acting through the same give) adds to touch
noise, so it must stay **under half of TH-H2**, the limit the beam's give already has in Amendment 3: 0.001 mm against
0.015. Both are checks in `section_check.py`. The repeatable part breaks below a second moment of 3,500 mm⁴.

### B2. The follower: one roller on a printed cap

| Option | Verdict |
| --- | --- |
| A printed shoe sliding in the slot (the 16 × 5 × 9 mm box in cad's envelope) | Works on day one. About 500 km of sliding in the machine's life wears a PLA shoe by 0.4 to 4 mm `[assumed wear rates]`, shifts the cup as it goes and sheds dust over the cards |
| A V-wheel under the rail, sprung upward into the slot's V | The textbook use of this rail, but it needs a spring that holds its force for years, a sprung arm that is stiff front to back, and it climbs out of the V in a crash |
| A slider captive inside the slot | The rail could then only go on lengthwise, and the end walls are in the way |
| **Two small ball bearings stacked on one pin, standing in the slot from below** | **Chosen.** Rolls, so nothing wears or sheds; three bought parts costing a few dollars; the rail drops onto it from above; it does not care how high the rail sits |

| Item | Decision | Tag |
| --- | --- | --- |
| What it is | Two MR52ZZ bearings (2 × 5 × 2.5 mm, shielded) pressed on a 2 × 10 mm steel dowel pin, the pin pressed 5 mm into a printed **mast cap** | bearing size, 190 N dynamic and 60 N static [verified: https://vxb.com/products/mr52zz-bearing-2x5x2-5mm-miniature-shielded, 2026-12-05]; 50 N static on a second maker's page [verified: https://www.zoro.com/ezo-ball-bearing-00787in-dia-11-lb-shielded-smr52zzp6mc3af2/i/G2402255, 2026-12-05]; pin [verified: https://www.zoro.com/i/G3423631/, 2026-12-05] |
| Which slot, which face | The top guide rail's **downward slot**. The roller bears on the edge of the slot's **rear lip** (y = 232), because the mast always pushes backward | slot 6.0 mm, +0.3 [verified, finding T-0077] |
| Preload or play | **No preload part.** The mast's own weight, 64 mm behind the track rail, presses the roller on the rear lip. The roller is 5.0 mm in a 6.0 to 6.3 mm slot: 1.0 to 1.3 mm of play, all of it forward, used only if the machine is knocked | [derived] |
| Load, working | **As drawn: 2.74 to 3.68 N, always backward** (C6 item 5, T-0203, restated here by T-0246: the drawn 27 g head and its 15 g carriage, T-0060; the NEMA 11 reach of Amendment 3; the track motor riding the cart at y 203.62, 38.6 mm behind the track rail, +0.52 N, ADR-0027 Amendment 2; `section_check.py` rows "T-0180 follower"). History, with the assumed 150 g head: the figures that follow are the first reach motor's, without the track motor: **1.98 to 3.14 N** on the drawn 202.6 mm lever (T-0164; 1.7 to 2.65 N was on 240 mm): 2.12 to 2.99 N from where the head is and whether it is touching (Amendment 1), ±0.15 N from the head starting and stopping along the beam at the configured 1,000 mm/s². It would reverse only above 14 m/s², or if head and beam weighed 2.7 times what is assumed. With Amendment 3's lighter reach motor: 1.41 to 2.63 N (C5) | [derived from assumed masses] |
| Worst head position | Touching a stack in the front row (2.99 N); least with the head at the front row and not touching (2.12 N) | [derived] |
| Load, lift stalled on a stack with a dead switch | 80 N, more than one bearing's static rating (50 N on Zoro's page, 60 N on VXB's) and about 69 MPa in the pin's printed seat. So the cap carries a **backstop tongue** beside the roller, 0.2 mm behind the roller's contact line: in a crash the pin gives 0.2 mm and the tongue takes the load on the lip | [derived from assumed]; the lift current limit (T-0052) should make this case go away |
| Height it tolerates | The rail may come **down 1.9 mm** (all the room the beam has under the ceiling) and **up 1.0 mm** with the roller still on the lip and nothing touching. ADR-0018 asks for 1 mm each way | [derived]; slot depth 5.5 mm [verified, finding T-0077]; lip 1.8 mm `[assumed]` |
| Contact on the aluminium | 113 MPa if the lip's edge is square; 257 MPa if the V chamfer leaves a land of only 0.35 mm `[assumed]`, over what the alloy carries without marking (232 MPa). The edge then beds in by about 0.08 mm, once; a knife edge would bed in 0.43 mm, which touch calibration follows | [derived from assumed]; restated on the 202.6 mm lever (T-0164) |

**Why the column is 236 mm, not 240.** The cap needs 5 mm of solid plastic under the roller for the pin. The column
is cut to length in any case (B4), so it ends at z = 172 and the cap fills 172 to 177.8. The top lift wheels touch
the column at z = 163 at their highest (after `HOME`), 9 mm below its end. For another level add 100 mm.

**What would break it.** A real head and beam so heavy that the push on the rail comes near zero (under 0.5 N): the
roller would then rattle between the lips and the cup would jump by up to 0.75 mm per millimetre of play. T-0060
(head) and T-0055 (beam) must keep the sum under 1.1 kg; the check in `section_check.py` holds the margin. And a slot
narrower than 5.5 mm or a lip under 0.8 mm thick on the rail that is bought: a caliper reading settles both.

### B3. The rail ends: drop-in sockets, the same for both rails

T-0121 drew each end of the top guide rail on a rib that enters the rail's **rear** slot, so the rail goes in from the
front and slides 2.8 mm backward. A roller standing in the bottom slot cannot follow that move: a rail that sits on
a follower has to come **straight down**. So the end seats change to open-topped sockets, and the track rail gets the
same thing, which is also what makes the joints look like joints.

| | Top guide rail | Track rail |
| --- | --- | --- |
| Rail | 800 mm, x −111 to 689 | 800 mm, x −111 to 689 |
| Seat at each end | A **socket** on the top tower segment and the top cap segment, 40 mm long from the end wall: a 2 mm ledge under the rail, the rear wall behind it, a 2 mm web in front of it, open above. On the ledge, the rib and snap cad already draws for the base saddles (`_rail_seat`), in the rail's bottom slot | The base saddles as drawn, plus an **end saddle with a stop** in the tower base and the cap base, where the cart never comes |
| What carries the weight, the lids and anything put on top | The ledge, bridging 20 mm: 4.6 MPa with 5 kg on a lid's rear edge | The saddles |
| What takes the mast's push | The rear wall, through a 2 mm pad behind the rail | The saddle ribs in the bottom slot |
| What stops it lifting (a magnetic lid being pulled off) | The snap. It need only hold 5 N `[assumed]` *(T-0333, 2026-12-26: both kinds redrawn so that they can bend, finding T-0333)* | The snaps |
| What fixes it along its length | A **stop** in each socket. The tower end is the datum: the rail is pushed against it. The cap end leaves 2.0 mm for a cut 1.5 mm out and for the shell growing 0.36 mm more than the rail per 10 K | The same two stops, on the end saddles |
| Does it matter if it drifts those 2 mm? | No. Nothing measures along the wall from a rail: the cart's position comes from the belt and the home switch, which must be fixed to the tower base, not to the rail (requirement on T-0089) | No, same reason |
| Through a removable piece? | No. Sockets are on the end segments, which ADR-0018 keeps fixed. Lids and back covers touch the rail and carry nothing of it. The rail's rear and top slots are now free for ADR-0018's keepers and the cover loop's wire | No: bases only |

The longer sockets also bring the rail's supports from 792 mm apart to 772 (between their inner edges, 732).

**Assembly order** (replaces the rail steps of Amendment 1, A3; the rest stands):

1. Bases, keyed together. On the bench, slide the cart onto the track rail from its end; then lower rail and cart
   together onto the saddles until the snaps click, and push the rail against the stop in the tower base.
2. The mast, with the lift carriage on it and the **cap pressed into its top**, onto the cart.
3. Bottom bins; upper bins on the prop, clips, prop out (Amendment 1, A2). Tower and cap segments, the top ones last.
4. **Lower the top guide rail straight down** into its two sockets. Its bottom slot swallows the roller: the slot's
   chamfer leads it in, and the mast top moves the 0.4 mm it was leaning. Click; push toward the tower.
5. Lids, then back covers (ADR-0018).

To add a bin, both rails are swapped for ones 216 mm longer exactly as before; to add a level the top segments move
up, the column and screw are swapped and the same cap goes onto the new column.

### B4. From finding T-0077: what is sold, and what that changes

| Question | Answer | Tag |
| --- | --- | --- |
| Second moment of a 2020 V-slot rail | **6,531 mm⁴** (two makers give 6,531 and 6,890). `section_check.py` used 6,900 `[assumed]` | [verified, finding T-0077] |
| Does an **800 mm rail** fit? | **Yes, both rails are now 800 mm.** The cart needs 714 mm; each socket still holds 34 mm of rail; the follower stays 32 mm clear of both sockets. 800 mm is sold pre-cut, and is one cut from a 1.5 m bar (register row S-023 says 808) | [derived]; lengths [verified, finding T-0077] |
| Does a **250 mm column** fit uncut? | **No.** It stands on the cart 3 mm above the base's floor, so its top would be 6 mm inside the top guide rail. It is cut to **236 mm** (±1). One cut in aluminium stays in the build | [derived] |
| Does an **untrimmed 200 mm screw** fit? | **Not where it is drawn.** Its top would be at z = 194, level with the rail, and the screw is drawn 2.5 mm under the rail's front edge. **It fits uncut if its axis is at y ≤ 211**, 6.5 mm forward of where the envelope has it: then it passes in front of the rail and the socket and ends 6 mm under the lid. The lift motor below it is in the base trough, which has the room. T-0055 and T-0089 place that shaft; until one of them does, the register's "trimmed to 182 mm" stands | [derived] |
| **The tube rule** | *A loop's radius is never smaller than the rated minimum bend radius of what bends in it.* SMC TU0425 is rated 10 mm (at 20 °C): the beam loop, R 12.5 since T-0165 (was 15), has ×1.25, the 20 mm mast loop ×2, the 40 mm track loop ×4. The tube first registered (15.9 mm) fails the beam loop, which is why S-011 changed. The drag chain is rated R18 against the 20 mm mast loop | [verified, finding T-0077]; loop radii `[assumed]` |
| The shelf moment (Amendment 1, A2) | **1.49 N m** with a full bin, the cards taken at their rows. Finding T-0067's 1.3 N m put everything at the bin's centroid; B-005's 0.15 mm after creep is the figure that goes with 1.49 | [derived] |

### B5. Envelopes and datums for `cad` and the collision sweep

Datum for the follower: the mast's axis (x = X, y = 229) and the column's top face (z = 172). Datum for sockets and
stops: the inner face of each end wall (x = −117 and 695) and the lid's underside (z = 200).

| Piece | Kind | Envelope (bin frame, mm) | Notes |
| --- | --- | --- | --- |
| Mast column | bought, cut | x X ± 10, y 219 to 239, z −64 to **172** | 236 mm; was 240 |
| Mast cap, body | printed, new (**P-027**, ADR-0012 section 7; this said "next free ID, P-012", corrected 2026-12-27, T-0372) | x X ± 7.5, y 219 to 239, z 172 to 177.8 | Narrower than the column so the lift wheels' rims pass |
| Mast cap, two prongs | part of the cap | In the column's **front and rear** slot cavities only, z 157 to 172 | A T section slid in from the end, a firm push fit. Nothing in the left and right slots: the lift wheels run there |
| Mast cap, backstop tongue | part of the cap | x X ± 8, y 227.2 to 231.8, z 177.8 to 182.8, with a 5.6 mm well in the middle for the roller | Rear face 0.2 mm in front of the roller's contact line |
| Pin | bought | 2 mm across, axis at (X, 229.5), z 172.8 to 182.8 | 0.5 mm behind the mast axis, so the roller meets the rear lip with the mast upright |
| Roller | bought, 2 bearings | 5 mm across, same axis, z 177.8 to 182.8 | Touches the rear lip by design |
| **Follower, for the sweep** | | x X ± 8, y 219 to 239, z 172 to 177.8, and x X ± 8, y 227 to 232, z 177.8 to 182.8; swept X = −37 to 612 | Replaces `FOLLOWER_BOX`. Must clear everything except the rail's rear lip |
| Top guide rail | bought | x −111 to 689, y 219 to 239, z 180 to 200 | 800 mm |
| Top rail socket, tower | part of `bin_tower_top` | x −117 to −77, y 217 to 241, z 178 to 198; stop block x −117 to −111 | Replaces `_rail_end_seat`. Rib and snap between 10 and 30 mm from the stop *(T-0333: no rib; the snap is two strips along the slot, 1 to 33 mm from the stop)*. Open above. A printing gusset is allowed only under the front web (y 217 to 219); behind it the umbilical passes at z 176 |
| Top rail socket, cap | part of `bin_cap_top` | x 655 to 695, same y and z; stop block x 691 to 695 | 10.5 mm from the lift plate at the last column |
| Track rail | bought | x −111 to 689, y 155 to 175, z −31 to −11 | 800 mm |
| Track rail end saddle with stop, tower base | part of `bin_tower_base` | saddle x −111 to −91, stop x −117 to −111, y 153 to 177, up to z −21 | The cart's plate stops at x −69.5. The saddle at x −30 may stay |
| Track rail end saddle with stop, cap base | part of `bin_cap_base` | saddle x 669 to 689, stop x 691 to 695 | The drawn saddle (668 to 688) moved 1 mm, plus the stop |

Fits are 0.2 mm a side `[assumed]` until B-003, as everywhere. Keep-outs that follow: nothing else in the top rail's
bottom slot between x −77 and 655; an uncut lift screw only at y ≤ 211.

### B6. What this asks of other lanes

- `cad`: draw B5 (one follow-up to T-0112): cap, pin, roller, sockets, stops; rails 800 mm (`RAIL_END_GAP` 6);
  column 236 mm; `retriever_envelope.verify()` sweeps the new follower. `shelf_sag()` takes 1.49 N m.
- `demo`: the roller turns as the track moves and the rails stand in sockets: what O-3 asked to see. Two new bought
  parts in `demo/components.json` once they have register rows.
- `bom`: rows for 2 × MR52ZZ and one 2 × 10 mm dowel pin; S-023's cut list becomes 800 + 236 and 800; S-020's
  "trimmed to 182 mm" stays until the screw's axis is placed.
- `mech` (T-0055, T-0089): lift screw axis at y ≤ 211 if it is to stay uncut; head plus beam under 1.1 kg; the
  track's home switch and belt ends on the tower base, not on the rail.
- `elec`, `fw` (T-0052): a lift current limit that keeps a stall under 15 N at the top guide makes the backstop a spare.
- `docs`: the assembly order above; one cut in aluminium stays (the column), two if the rails come from bars.
- `qa`: one bench line when the rail is bought: slot opening, lip thickness and the width of the lip's flat edge.

## Amendment 3 (2026-12-05, T-0055): the reach guide and drive inside the 15 mm band

> **Corrected 2026-12-10 (T-0203): see C6 at the end of this amendment** (lift plate top b − 10, drive box from y 196,
> cap ledge trimmed, the tip idler, the cart bridge, the motor mount, and the drawn 27 g head).
> **The reach belt's tension, clamp and spacer: C9 (2026-12-24, T-0391).**
> **Lift nut chosen 2026-12-22 (T-0290), its arm settled 2026-12-23 (T-0357): see C8 after C7.** **Lift plate settled 2026-12-22 (T-0318): C7 item 8.**
>
> **Completed 2026-12-13 (T-0246): see C7 after C6** (the motor mount's joint and plate, the heads near edges, what
> carries the lift motor, how the bridge holds the bought cart plate, the mast's stiffness on the foot).

> **Review note (synthesizer, R-20261205-2131-synth).** The rail that was priced, PBC Linear MR07, is not the part the text
> below describes. The seller's own pages give a 24 mm carriage, not 30.8 [verified: https://pbclinear.com/products/mr07c, 2026-12-05],
> and a rail 6.1 mm tall weighing 50 g per 500 mm, so aluminium, not steel
> [verified: https://www.zoro.com/pbc-linear-profile-guide-500mm-l-7-mm-w-61-mm-h-mr07r-0500/i/G2598714/, 2026-12-05]; the maker calls the line
> self-lubricating, so it reads as a plain-bearing slide with running clearance `[assumed]`, not a preloaded ball carriage.
> "No play" and the HIWIN MGN7 sizes are therefore unsupported. What the reviewer recomputed: with those sizes the cup droop is
> 0.166 mm (0.199 mm if the rail adds no stiffness) against 1.9 mm, so the choice stands; but the band check passes only because
> "0.31 in" is read as 7.87 mm: at 8.0 mm the stack is 15.175 mm and both band checks fail, so read "0.04 mm over" as
> "0.04 to 0.18 mm over, unmeasured". An upside-down carriage with clearance can lift at a touch (touch force 1.5 N, head weight
> 1.47 N), which bears on TH-H2. **T-0164** corrects the constants and text and re-decides the rail if it must.

> **Corrected by T-0164 (R-20261205-2308-worker).** The reviewer was right on every count, and the pages say more: the
> PBC MR07 is a 6061-T6 aluminium rail and carriage on a FrelonGOLD sliding liner, "designed without rolling elements",
> with 0.025 to 0.051 mm running clearance and an 8 mm combined height [verified: https://pbclinear.com/products/mr07c,
> https://pbclinear.com/products/mr07-0150-1, https://www.zoro.com/pbc-linear-linear-carriage-carriage-height-620-mm-mr7c/i/G0787927/, 2026-12-05].
> Hung upside down, its carriage crosses that clearance when a 1.5 N touch nears the 1.62 N of head and carriage, so the
> trip height can move by up to 0.051 mm against TH-H2's 0.030 `[assumed]`: 1.5 N is still under 1.62 N, so whether it lifts or only tilts is not known until B-002. **The rail is changed** to a steel ball carriage with
> light preload, LDO MGN7H-1R-150 (Z1), $20.99 in stock against $60.68; the flat goes from 1/8 in to 3/32 in so an
> 8.0 mm rail and its idlers fit the band without rounding; the L loop's idlers become two F623ZZ each and are placed
> by check. C1 to C5 below are restated; `section_check.py` part 13 holds every figure.
>
> **Review note (T-0164 review, 2026-12-06).** The priced page (West3D, SKU LDO0391) states no preload, material or
> dimension. Z1 and stainless steel are on a UK seller's page for LDO's part LDO-SLR7H-1R-150Z1; the sizes, mass,
> load ratings and stiffness are HIWIN's catalogue figures for an MGN7H. That the West3D part is LDO's Z1 part and that
> LDO's rail has HIWIN's sizes and stiffness are `[assumed]`; B-002's carriage-lift line and a calliper on the bought
> rail settle both. The flat's price rises from $9.49 (1/8 in 1018, T-0055) to $38.11.

Run: R-20261205-1714-worker. Tier: incremental. Nothing Tyler sees changes except that the reach motor beside the mast
is smaller. Arithmetic: `lanes/mech/section_check.py` part 13, which fails if a figure here stops holding. Nothing is
measured. Full comparison, prices and judgment calls: `lanes/mech/findings/T-0055.md`. Where this amendment and the
text above disagree, the amendment holds.

### C1. What fits in the band

The band (b to b + 15, where b is the head's top) must carry the guide, the belt and the beam's tube loop (4 mm tube
lying on the beam, Amendment 2's beam loop). A 2020 V-slot arm (20 mm) does not fit at all; an MGN12 carriage (13 mm)
leaves no room for the beam or the tube; two rods with LM6UU bushings fill all 15 mm with the bushing housings.

| Layer, from b up | mm | What | Tag |
| --- | --- | --- | --- |
| b to b + 8.0 | 8.0 | **MGN7H miniature ball rail and carriage, preload Z1, upside down** (LDO MGN7H-1R-150): carriage underneath, the head bolted to its face; rail centred at **x −4.5** (carriage x −13 to 4; was −3, moved for the tip idler); the GT2 belt beside it at b + 1 to b + 7 | H 8, carriage 17 × 30.8 mm and 15 g, rail 7 × 4.8 mm and 0.22 kg/m, M2 holes at 15 mm [verified: HIWIN MG Series catalogue 2025, p. 88, https://s3.amazonaws.com/www.motionusa.com/hiwin/2025/MG Series-2025.pdf, 2026-12-05], HIWIN's figures: that LDO's rail has them is `[assumed]`; Z1 for LDO's part LDO-SLR7H-1R-150Z1 [verified: https://www.onetwo3d.co.uk/product/ldo-linear-rails-mgn7h, 2026-12-05]; $20.99, in stock [verified: https://west3d.com/products/mgn7h-1r-150-linear-rails-with-carriages, 2026-12-05], a page that states no preload: that it is the Z1 part is `[assumed]` |
| b + 8.0 to b + 8.5 | 0.5 | A steel shim strip between rail and flat: it gives the idlers hung from the flat their 8.5 mm | `[assumed]` thickness; not looked up |
| b + 8.5 to b + 10.88 | 2.381 | **The beam: a 3/32 × 1-1/4 in (2.381 × 31.75 mm) ground O-1 steel flat** (Starrett 53981, 18 in, $38.11, in stock), y 18.5 to 210, rail screwed to its underside through the shim | [verified: https://mutualscrew.com/products/3-32-x-1-1-4-x-18-precision-ground-flat-stock-aisi-o-1-oil-hardened-steel_53981, 2026-12-05]; sold annealed, so it drills and taps `[assumed]` |
| b + 10.88 to b + 14.88 | 4.0 | The beam loop's tube lying on the flat | S-011 [verified, register] |

The stack is **0.12 mm under the band**; the full 1.9 mm stays under the bin above. (With the 1/8 in flat and the real
8.0 mm rail it would be 15.175 mm, 0.175 over: the old check passed only by reading "0.31 in" as 7.87 mm.) The rail is
150 mm, y 22 to 172; the carriage (30.8 mm, verified) covers the 117 mm travel with 2.2 mm to spare.

**Why a preloaded ball carriage, not a plain one.** Hung upside down, a carriage with running clearance rests on its
lower faces under the head's weight (1.62 N with the carriage) and is pushed up across the clearance when the touch
force (1.5 N `[assumed]`) comes near it, which is exactly when the switch trips: where it sits at the trip is not
repeatable `[assumed]`: nothing here is measured, and B-002 measures carriage lift at a touch. PBC's MR07 has 25 to 51 µm of
clearance against TH-H2's 30 µm. A Z1 carriage has none (light preload,
0.02 C, table 2-4-6) and gives 0.011 µm at 1.5 N (134 N/µm, table 2-4-7; HIWIN's figures, `[assumed]` for LDO's). The fallback of two 6 mm rods on LM6UU
bushings has the same flaw as the PBC rail and stays a fallback only if the MGN7H cannot be had.

### C2. The beam root (T-0068)

The flat ends at the lift plate's front face (y 210). From y 180 back it is screwed (2 × M3 × 10 on washers into nuts in the left
column, T-0408; was "3 × M3": C9 item 2) to a **printed root block** that stands in front of the plate, bolts to the plate's front face below the band, and reaches up into the
band only in two columns, at **x −15.9 to 4.0 (y 180 to 210) and 9.5 to 15.5 (y 180 to 201)**, so the belt's
strands (x 6.12 to 7.50 and 17.50 to 18.88) pass between and beside them with 2 mm each side, and the inner corner idler
stands behind the right column (T-0164; was x −15.9 to 4.8 and 10.2 to 15.0, both to the plate). Over
y 180 to 194 the columns are in the band above the rear pocket walls, like the beam; nothing of the root is lower
than b in front of y 196.

**The lift plate's top moves under the band: at most b − 2.** Above it, at band height, the belt's root run passes
over the plate. This settles finding T-0103's lift-wheel note the way the demo drew it: the plate hangs below the beam.

### C3. The drive (conflicts 2 and 3 of finding T-0103)

| Item | Decision | Tag |
| --- | --- | --- |
| Motor | **NEMA 11, 28 × 28 × 51 mm, 12 N cm, 0.67 A, 190 g, 5 × 20 mm shaft** (StepperOnline 11HS20-0674S, $10.27), upright, **shaft up**, beside the lift plate on the cap side: centre x +48.6, y 210.1; face at b − 12 | [verified: omc-stepperonline.com page, 2026-12-05] |
| Pulley | **GT2 16 teeth, 5 mm bore** on the shaft, teeth at b + 1 to b + 7; flange to y 216.6 | 16T 5 mm bore [verified: Solarbotics, 2026-12-05]; flange radius 6.5 `[assumed]` |
| Belt path | One 6 mm GT2 belt, an **L-shaped loop**: along the beam on the head's right at x 6.81 (inner strand) and 18.19 (outer), round the tip idler at (12.5, 24.5), back to the root, where each strand turns 90° toward the motor on the pulley's two tangents (y 205.0 and 215.2): the outer strand round a corner idler on its back at (23.88, 199.32), the inner round one on its teeth at (12.5, 209.5); then round the drive pulley (about 175°, 7.8 teeth in mesh). The head clamps the inner strand | placed by check (T-0164), `section_check.py` part 13 |
| Idlers | **Each is two F623ZZ flanged bearings back to back** (3 × 10 × 4 mm, flange 11.5 × 1.0: 8.0 mm tall, a 6.0 mm channel at b + 1 to b + 7), on a 3 mm pin with a 0.5 mm spacer. The tip idler's pin is pressed through the flat (6 mm from its end, 3.4 mm from its edge) and the idler hangs at b + 0 to b + 8.0, nothing below b. The corner idlers stand on bosses of the root block, behind y 196. A 16T toothed idler (13 mm across, 8.5 mm tall) does not fit: 8.5 under an 8.5 mm flat underside leaves nothing for the spacer, and its flange came 0.6 mm from the carriage | bearing sizes [verified: https://www.zoro.com/ezo-ball-bearing-01181in-dia-49-lb-flanged-f623hzzp6mc3srl/i/G2403110, 2026-12-05]; 175 N static [verified: https://vxb.com/products/f623zz-flanged-ball-bearing-3x10x4mm-shielded-chro, 2026-12-05]; 16T idler 13 × 8.5 mm [verified: https://www.bastelgarage.ch/gt2-idler-pulley-with-16-teeth-3mm-bore, 2026-12-05]; belt load 30 N `[assumed]` |
| Klipper | `[stepper_y] rotation_distance: 32` (was 40 for a 20T pulley); 0.01 mm a microstep | [derived] |
| Why not the NEMA 17 | It fills the corridor front to back, so its shaft is at y 217.5: its pulley would stand 6.5 mm in the top guide rail on the top level (conflict 2). A shaft in the band must be at y ≤ 208.5 or so; only a body 28 mm or less can be there and still be 2 mm behind the bins | [derived] |
| Not in line with the beam (conflict 3) | The corner idlers make the strands parallel to the beam over the whole head path; nothing is skewed | [derived] |

Clearances (all checked): pulley 2.4 mm in front of the top guide rail; motor body 2.0 mm behind the bins and 2.0 mm
beside the plate; motor face 6.9 mm under the sockets' ledge on the top level; motor bottom at z −21.2 at the lowest
pick, in the open trough (y ≥ 128). Torque needed 3.4 N mm against 120 holding (×10.6 at 30 % left at speed).

**The cap socket's front web starts at x 670, not 655** (Amendment 2, B5). At the last column the pulley reaches
x 667.1 at band height, which on the top level is the socket's height. The web only steadies the rail's front (the mast
pushes backward); ledge, rear wall, snap and stop stay 40 mm.

### C4. Droop and stiffness (head 0.15 kg at the front row; root block 500 N m/rad `[assumed]`)

| | Figure |
| --- | --- |
| Cup, head at the front row | **0.182 mm down** (T-0164: 3/32 in flat, steel rail; was 0.157), under a quarter of `LID_CLEARANCE_MM` (1.9), and away from the bin above |
| Beam tip | 0.23 mm down: 0.77 mm left over the pocket walls at a pick (1.0 by design) |
| Rows differ by | 0.17 mm: repeatable, taken out by touch calibration per pocket |
| Give at a touch | 78 µm/N; a 0.1 N spread in trip force `[assumed]` scatters the touch by 8 µm, under half of TH-H2 |
| Breaks | Root block under 140 N m/rad (0.5 mm left over the walls) |

Flat and rail are taken as not acting together (lower bound, EI 17 N m²); screwed tight they are 4 times stiffer.

### C5. What it changes elsewhere

- Head plus beam 0.34 kg, under Amendment 2's 1.1 kg. The lighter reach motor lowers the top guide's push to
  **1.56 to 2.48 N** (1.41 N with the head accelerating; T-0164, on the drawn 202.6 mm lever), still over the 0.5 N
  that keeps the roller on the rear lip.
- Above the base the retriever overhangs the mast by 62.7 mm on the cap side now (was 76.8; **64.2 since C7**). In the base the track motor and the
  wall-end switch reach 107.0 mm (ADR-0027 Amendments 1 and 2), so the cap is 82 mm. The overhang is stated once, in ICD-01
  section 5 (T-0180).
- The lift screw stays where it is, trimmed to 182 mm (**175 since T-0374, C8**): moving it to y ≤ 211 is T-0089's, which places the lift motor.
- ADR-0005's "one NEMA 17 per axis" no longer holds for the reach; the driver is the same.
- `cad`: replace the `reach motor` and `reach motor mount` envelopes, add the drive's band-height box (x 5 to 56,
  y 193.5 to 217, the corner idlers now included), the plate's top at b − 2, the web at x 670, keep x 646 to 668, y 196 to 217, above z 183 clear at the
  cap end (T-0124's lid boss). `fw`: `rotation_distance: 32`. `bom`: rows for the rail (LDO MGN7H-1R-150, not PBC MR07), the 3/32 in flat,
  the shim, motor, pulley, six F623ZZ and three 3 mm pins (not three 16T idlers), belt (T-0164). `sim`/`demo`: the drawn reach motor becomes a NEMA 11.

### C6. Correction (2026-12-10, T-0203): the reach as drawn, the cart bridge, the motor mount, the drawn head

Run: R-20261210-2142-worker-T-0203. Tier: incremental. Every figure is a row of `lanes/mech/section_check.py` (block
"T-0203" after part 13, and "11 as drawn" after the T-0180 rows), each of which fails if it stops holding; geometry is
`[derived from assumed design values]` unless tagged. Nothing is measured. Where C1 to C5 disagree with this, this holds.
Judgment calls: `lanes/mech/findings/T-0203.md`.

**1. Three places the drawing (T-0168) differs from C2, C3 and C5, accepted as drawn.**

| Where | C1 to C5 say | As drawn, and now the decision |
| --- | --- | --- |
| Lift plate's top (C2) | at most b − 2 | **b − 10**, level with the lift wheels' envelope; the root block hooks over the top edge (2 × M3 into the plate's front face), with 9 mm of plastic under the inner corner idler, whose boss straddles the plate's face. The belt's root run passes over it at band height as before. `section_check.py` `LIFT_PLATE_TOP` |
| The drive's band-height box (C5) | x 5 to 56, y 193.5 to 217 | **y 196 to 217.** The 0.43 mm sliver in front of 196 is the outer corner idler's flange, inside cad's root clamp envelope (from y 193.5); a box to x 56 in front of y 194 would cross the first bin as the lift changes level |
| The cap socket (C3) | front web from x 670 | **web and the ledge under it** from x 670; the ledge alone left the pulley 0.4 mm from it at the last column |

**2. The tip idler.** The belt round it reaches y 18.12, **0.38 mm in front of the beam-tip line** (18.5). Accepted:
the line exists to keep head and beam behind the lintel, and the belt's back is **2.12 mm behind the lintel** (y 16.0),
over the 2.0 mm passing rule. cad's beam envelope already starts at the belt. If the lintel or the belt ever takes that
under 2.0 mm, `TIP` moves to **y 25.13** (belt and flange both behind 18.5); that costs the head clamp 0.63 mm of its
15.25 mm margin and nothing else. **What keeps the idlers on their pins:** nothing may go below b (the head passes under
the tip idler; an E-clip needs about 0.6 mm `[assumed]`), so there is no clip and no pin head. In service the belt fills
the 6.0 mm channel between each idler's flanges and is held in height by the pulley's flanges, so an idler cannot walk
down its pin; for assembly and a slack belt the bearings' inner races are fixed to the pins with a drop of cylindrical
retaining compound (a bearing-mount grade, removable with heat). The tip pin is pressed into the flat; the corner pins
into the root block's bosses; the inner corner idler also sits under the flat's rear end (0.5 mm).

**3. The lift plate against the cart plate (the "bridge" of finding T-0103).** The 65 mm plate reaches **z −33.2** at the
lowest pick (b 41.8); cad's cart plate envelope is z −8 to −2 from y 133.45 to the mast's back (239), so as one plate
they meet by 31.2 mm. Cutting the plate down does not work: to clear z −2 it may be at most 31.8 mm tall, too short for
two rows of 23.9 mm V-wheels. Nor can anything of the cart reach the mast above the carriage's lowest point: the lift
plate is in front of the mast, its wheels on both sides, the back cover 2 mm behind. So the bridge leaves the path:

| Piece (cart frame, x from the mast) | Where | Why there |
| --- | --- | --- |
| Cart plate | x −32.5 to 32.5, **y 133.45 to 208.0**, z −8 to −2 | ends 2.0 mm in front of the lift plate's face (y 210) |
| Web | x −32.5 to 32.5, **y 198.55 to 208.0** (9.45 mm), z −64 to −8 | 2.0 mm behind the rear track wheels (to y 196.55), 2.0 in front of the lift plate |
| Foot | x −32.5 to 32.5, y 198.55 to 239, **z −64 to −35.2** | 2.0 mm under the lift plate at the lowest pick; holds the mast's lowest **28.8 mm** in a socket, plus an M5 into the column's end bore |
| The window | behind y 208, within x ±34.5, nothing of the cart above z −35.2 | its tower-side edge is the lift motor's side (x −34.5); on the cap side the reach motor (down to z −21.2) passes 2.0 mm beside the plate and web, and the track motor's mount passes under it (ADR-0027, z −46 to −42) |

The root block, the lowest riding part in front of y 210 (underside b − 30), stays 13.8 mm over the cart plate; the lift
wheels 19.0 mm over the foot. All of it lies inside the drop bracket envelope cad already sweeps along the base.
Consequence: below the follower the mast is held only by this foot, about 27 mm lower than a clamp at the cart plate
would hold it. The follower carries the mast top (part 11), so this changes only the "without the follower" figure,
which already does not hold.

**4. Where the reach motor's mount sits.** A **4 mm printed plate on the NEMA 11's face, b − 12 to b − 8**: outline
x 28.0 to 62.7 (from the mast), y 196.0 to 224.2 where x ≥ 32.5, and y 196.0 to 209.5 where x < 32.5 (there the lift
plate stands to b − 10 at the same height, so the plate stays in front of its face); a 22.2 mm hole for the pilot at
(48.6, 210.1); four **countersunk** M2.5 into the face holes at (37.1, 198.6), (37.1, 221.6), (60.1, 198.6), (60.1, 221.6)
(23 mm square `[assumed: cad/bought/nema11.py]`; *2026-12-27, T-0372:* all four M2.5 × 6, the front pair socket heads (C7), 1.1 to 2.1 mm into holes at least 4.0 deep: pinch the driver, do not grip it). Its left end laps onto the **root block, extended to x 32.5 under
it** (x 28 to 32.5, y 196 to 209.5, z b − 30 to b − 12), held by 2 × M3 countersunk at (30.25, 199.5) and
(30.25, 206.5) into captured nuts. So the belt's pull closes inside one printed assembly (pulley, motor, mount, root
block, corner idlers) and does not go through the lift plate. Figures: plate top **2.9 mm** under the sockets' ledge on
the top level (a socket head would leave 0.4, hence countersunk); 5.0 mm under the pulley's hub; 2.0 mm between the
block's extension and the motor; bending where it leaves the lap 5.6 MPa for both strands' 30 N `[assumed tension]`
at b + 4. cad's "reach motor mount" envelope (the 2 mm beside the plate) is no longer needed.

**5. The drawn head (T-0060): 27 g, 42 g with the carriage, not 150 g.** Part 13 and the follower rows use it now:

| Figure | With 150 g | With 27 g + 15 g carriage |
| --- | --- | --- |
| Cup droop at the front row (C4) | 0.182 mm | **0.088 mm** |
| Beam tip over the pocket walls at a pick | 0.77 mm | **0.89 mm** |
| Root block stiffness that still leaves 0.5 mm | 140 N m/rad | **60 N m/rad** |
| Rows differ by (calibrated out) | 0.167 mm | **0.076 mm** |
| Head and carriage hanging (C1) | 1.62 N | **0.41 N**: a 1.5 N touch is 3.7 times it, so a plain carriage would lift at every touch; the preload argument for Z1 is stronger |
| Torque needed at speed | 3.4 N mm | **2.8 N mm** of 120 |
| Head plus beam | 0.34 kg | **0.22 kg** |
| Top guide force, NEMA 11, no track motor (C5) | 1.56 to 2.48 N; 1.41 with acceleration | **2.25 to 3.12 N; 2.21** |
| **Follower load as built, with the track motor** | 1.93 to 3.14 N (history: the assumed 150 g head) | **2.74 to 3.68 N**, always backward |
| Follower: lip land needed / bedding-in | 0.43 / 0.08 mm | **0.50 / 0.15 mm**, over part 11's 0.1 target |

The bedding-in is the one figure that gets worse. It happens once, before calibration (touch calibration follows it, as
the table above says); the backstop tongue rides the same bedded lip, so its 0.2 mm gap stays except where it overhangs
the roller's track at the two ends of travel, where **0.05 mm** is left. cad is asked to stand the tongue 0.3 mm off
(one constant, `mast_cap.py BACKSTOP`); B-003's calliper on the rail's lip settles the land, `[assumed]` 0.35 mm.
`lanes/mech/cover_check.py`'s 1.7 N (least follower load) stays on the safe side of 2.74.


### C7. Completion (2026-12-13, T-0246): the motor mount's joint, heads near edges, the lift motor, the bridge's grip

Run: R-20261213-0748-worker-T-0246. Tier: incremental. Every figure is a row of `lanes/mech/section_check.py` block
"T-0246" (at the end of the file), each failing if it stops holding; geometry is `[derived from assumed design values]`,
printed parts are held to 10 MPa sustained `[assumed limit]`, and nothing is measured. Where C6 items 3 and 4 disagree
with this, this holds. Judgment calls: `lanes/mech/findings/T-0246.md`. **Corrected 2026-12-22 (T-0286)** where marked,
and item 7 (assembly order) added; rows in block "T-0286", calls in `lanes/mech/findings/T-0286.md`. Cad's drawing
(T-0248) does not have T-0286's changes to the bridge yet. Frames as C6: x from the mast, y from the front
of the pockets; z from b for what rides the lift, absolute for what rides the cart.

**1. The motor mount is one print: plate and flange; the root block is not extended.** C6's lap put both M3 on one line
along y in a 4.5 mm lap: the belt's 30 N at b + 4 pried the plate's end over 2.25 mm (93 N a screw), an M3 nut (5.5
across flats `[assumed]`) did not fit a 4.5 mm block, and the M3 heads broke the plate's end at x 28. Instead:

| Piece | Figures |
| --- | --- |
| Plate | **4.5 mm** (b − 12 to **b − 7.5**; was 4.0), x 28.0 to **64.2**, y 196.0 to **225.7** where x ≥ 32.5 (y 196.0 to 209.5 where x < 32.5) |
| Pilot | a **blind recess 22.4 × 2.0 from the underside** (the pilot is 22 × 1.5 `[assumed: cad/bought/nema11.py]`) and an **8 mm shaft hole**, not a 22.2 mm through hole |
| Flange | x 28.0 to 32.5, y 196.0 to 209.5, **b − 30 to the plate's top**, standing against the root block's drawn side face (x 28) |
| Flange screws | 2 × **M2.5 × 10 ISO 7046 countersunk**, along x, at y 199.5 and 206.0, **b − 25.5**; nuts (ISO 4032 `[assumed]`) in slots from the root block's underside, x 22.8 to 25.0 (3.0 mm of block toward the face) |
| Face screws | front pair (y 198.6) **ISO 4762 socket heads**; back pair (y 221.6) **ISO 7046 countersunk** |

The belt presses the flange onto the block; its moment tips the plate's far end up about the flange's top edge, and the
screws 18.0 mm below take it: **11.4 N on the worse screw against 116 N (×10.2; row fails under ×3)**. The flange bends
5.7 MPa where it leaves the plate; the plate 4.1 MPa where it leaves the flange and **8.6 MPa at worst across the recess**
(x 46.2, the motor tipping on its far edge, its near screws pulling down; the 22.2 mm through hole in 4.0 mm would see
15.4 by the same sweep, T-0286). The plate's top is 2.2 mm under the sockets' ledge after the ledge prints 0.2 low `[assumed]`, and 4.5 under
the pulley's hub. Nut slots keep 0.66 mm from the plate bolt's counterbore (x 20, b − 20), 1.3 mm from each other, 14.6
under the corner pins; the screw's tip 0.8 mm from the plate bolt's hole.

*T-0286:* the front slot (y 196.9 to 202.1) leaves **0.9 mm** to the block's front face, and that stays. The 1.0 mm rule is
for a countersink's rim. No screw pulls on this wall: it only stops the nut turning, and two print lines (0.84 mm
`[assumed]`) make it solid. It sees 7.3 MPa while the flange screws are tightened to **0.03 N m** `[assumed design value]`,
so they are tightened by hand and no more; that gives 60 N, 5 times the belt's pull. **Corrected by T-0374:** the screws bought (F-017) are
Phillips, so there is no key's short arm. **Hold the screwdriver by its bare steel shank, between thumb and one finger, and stop when the head is seated.**
A firm pinch there gives the 0.03 N m, a light one half of it (2.6 times the belt's pull); the same pinch on the handle gives 0.12 and breaks
the slot's wall (29 MPa) `[derived from assumed: 10 to 20 N of pinch, 5 mm shank, 20 mm handle, friction 0.3]`. A row now reads
where `beam_root.py` really cuts the slots and holes, and fails if they leave this item's figures by 0.05 mm.

**2. Heads near edges, sizes read from the standards.** ISO 10642 M3: dk 6.72, k 1.86 `[verified:
https://engineersedge.com/hardware/bs_en_iso_10642_14583.htm, 2026-12-13]`; ISO 7046 M2.5: dk 4.7, k 1.5 `[verified:
https://accu-components.com/us/phillips-countersunk-screws/66059-SIK-M2-5-4-A4, 2026-12-13]`; ISO 4762 M2.5: dk 4.5, k 2.5
`[verified: https://accu-components.com/us/metric-cap-head-screws/3804-SSCF-M2-5-6-A2, 2026-12-13]`. Countersinks are cut
0.3 wider than dk `[assumed]`; at least 1.0 mm of plastic to an edge `[assumed]`. Back face pair: 1.6 mm (C6's plate,
ending at the motor's flange, left 0.1). Front face pair countersunk would leave 0.1 to y 196, which cannot move (2 mm
behind the bins), so they are socket heads standing on the plate: the head 0.35 inside the front edge, 16.2 mm in front
of the sockets' ledges (which start at y 217), so the ledge that forced countersinks is not over them. Flange screws: 1.0.

**3. What carries the lift motor** (the drop bracket did). A **shelf** printed with the bridge lies on the motor's face:
**z −16 to −10**, x −76.8 to −34.5 over the motor (y 196.35 to 238.65) and on to the web's face (x −32.5) over y 198.55
to 208.0; a 22.4 mm hole for the pilot and the coupler (1.2 mm a side); **4 × M3 socket heads** on the 31 mm square
`[verified: cad/bought/nema17.py]`. A **rib** along its front, **y 198.55 to 205.5** (2 mm in front of the coupler), **z −16
to +8**, joins it to the web, and the **web rises to z +8** (it stopped at −8 in C6): the root block, the lowest riding
part over it, comes down to 11.8 at the lowest pick (3.8 mm). At a lift stall (139 N, part 5) the rib bends 4.8 MPa and
twists 7.1; the shelf across its hole 9.0. Nothing of it is behind y 208 within x ±34.5 (C6's window holds).

*T-0286:* the rib runs over **x −76.8 to −32.5**, from the shelf's far side to the web. **Three screws hold the motor, not
four.** The rib covers the two front ones. Cad notched it over both, down to the shelf; over the inner one (x −40.15) that
leaves the 6 mm shelf alone to carry the stall 4 mm from the web, **10.4 MPa at best and 29 if only the strip beside the rib
works**, so that notch is refused. The inner front screw is left out and the rib is whole from x −67.65 to the web, where
the 4.8 and 7.1 MPa above hold as written. The outer front screw keeps its notch, opened to 8 mm. The stall then sits on
the line between the outer front and inner rear screws, 70 N each, on **M3 washers** (×4.2; ×2.1 without).

*What the web and rib pass* (T-0286, a row each), from homing's farthest (x −40) to the hard stop: the bins' backs 4.55 mm
(the ledge 2.0), the rack's curb 4.55, the trough floor 3.0, the tower's outer wall 3.2 in the well and 0.2 at homing's
3 mm overtravel (the lift motor's own figure, which the rib does not worsen), a held card going down at the rear row 5.3, and from what rides the lift
the root block and mount flange 3.8, the reach motor 2.0, the lift plate 2.0 as drawn (**6.5 by item 8, its block's lip 2.0**), the nut arm 4.5 (**since T-0357 it passes over the rib, 3.5 clear, not behind it**).

**4. How the bridge holds the bought cart plate**, which ends at **y 197.5** (65 mm on the track rail's centre). In
front of y 196 nothing may stand on the plate (its top, z −2, is 2 mm under the bins), so the bridge grips the plate's
rear edge:

| Piece | Figures |
| --- | --- |
| Ledge | the bridge's front wall over the plate's last 1.5 mm, **y 196.0 to 197.5**, from z −2 up |
| Tongue | under the plate between the rear track wheels: **x ±8.5, y 177.0 to 197.5, z −20 to −8** (2.05 mm from the wheels' rims at x ±22.5 `[assumed]`, 2.0 behind the rail) |
| Screws | **2 × M3 ISO 10642, flush in the plate's top**, at (±4.0, 181.0); nuts in slots in the tongue. The holes are **drilled and countersunk through the bought plate**, the printed tongue as the jig (a build step) |

*Corrected by T-0286 (stall case).* A lift stall is a couple between the ledge and the tongue's front; the screws carry
none of it. T-0246 used the rear row with no help from the follower (366 N) without saying so. The worst case with the
mast cap in its rail is the **front row**, where the follower takes 81 % of the tipping by stiffness: **442 N**, 4.5 MPa on
the ledge and 8.7 on the tongue. (All of it on the follower: 299 N; rear row: 265.) **Without the follower the front row
gives 1,049 N, 10.8 and 20.6 MPa, and does not hold**: the lift is not driven with the head over the front row until the
mast cap is in the top rail. The follower's 3.68 N lifting the bridge's rear is 20.3 N a
screw against 171 (×8.4). A track motor stall (45 N, 55 mm under the plate) is a 60 N couple, ledge's far end to the
tongue's edge, compression only. **The track motor's mount** (ADR-0027) is fixed to the foot's and web's cap-side face,
x 32.5, which replaces the drop bracket's.

*The bought plate is 3 mm, not 6 (T-0286).* The seller states "Thickness: 3mm", 6061-T5, two 6 mm spacers, two 6 mm
eccentric spacers and four low profile M5 × 25 `[verified: https://us.openbuilds.com/v-slot-gantry-kit-20mm, 2026-12-22,
stored copy]`. On those spacers the plate stands at **z −9.5 to −6.5** `[derived; the 1 mm shim between a wheel's bearings is
assumed]`, 1.5 mm over the track rail, not at −8 to −2. This replaces the z figures in the table above:

| Piece | As bought |
| --- | --- |
| Ledge | from **z −6.5** up; y unchanged |
| Tongue | **z −20 to −9.5**; the nuts' tops at z −12; x and y unchanged |
| Screws | **2 × M3 × 12 ISO 4762 socket heads standing on the plate**, 3.5 mm under the bins. The plate is drilled 3.4 mm and **not countersunk** (a flush head would leave 1.14 mm of it) |
| Wheel axles | the kit's own low profile M5 (head 1.5 mm `[verified: https://makertechstore.com/products/low-profile-m5-screws, 2026-12-22]`) pass 5.0 mm under the bins. With the plate's top at z −2 they had 0.5 |

The 3 mm plate bends 115 MPa at the worst stall against 145 `[assumed: 6063-T5, the weakest alloy a seller names]`, and 9
in service. The lift carriage is the same kit, so its plate's front face is at y 214.5, not 210: **item 8 settles it (T-0318)**.

*The tongue and screws above do not fit (T-0318).* The first drawing read of this plate puts the wheels at **x ±20.0**, not ±22.5: the
±8.5 tongue would overlap both rear wheels by 0.45 mm. **Item 9 (T-0336) replaces the tongue's and the screws' rows of both tables**; the
ledge stays. **Drawn 2026-12-23 (T-0319).**

**5. The mast below the follower, held only by the foot** (z −35.2): part 11's "without the follower" figure becomes
**66 µm** (65 with the clamp at the track rail's top; the column's own bending 16 µm, was 14), the printed bridge taken
as rigid `[assumed]` (up to 117 with the 3 mm plate's own bending, T-0286). It still does not hold TH-H2, as before; with the
follower nothing changes.

*How the foot holds the mast (T-0286).* **Two M5 × 20 along y, from the web's front into T-nuts in the column's front slot, at
z −42 and −57**, as cad drew it. C6's M5 into the end bore is dropped: only 1 mm is left for a floor under the column. At a
lift stall the upper one pulls 413 N (rear row, no follower; 395 at the front row with it): 12.5 MPa under a bare head, which
does not hold, and **7.5 on a 10 mm washer**, so both get washers and the counterbores open from 9 to 10.5 mm. *T-0319:* they are also
6.5 mm deep, not 5.5: on its 0.9 to 1.1 mm washer the M5 × 20 then goes 4.95 to 5.15 mm past the column's face (a T-nut wants 4 to 6
`[assumed]`), and 13.75 mm of print is left under it.

**6. The head's mass has one source**, `HEAD_DRAWN_KG` (27 g, `[derived: cad/parts/pick_head.py check()]`, finding
T-0060), which every as-drawn row uses; `pick_head.py` `verify()` asserts against it (T-0248) instead of the 150 g.

**7. The order it goes together (T-0286).** A row fails if a part placed earlier covers a screw's way out.

*The reach, on the bench:*

1. Bolt the root block to the lift plate, off the column: **item 8's order** (T-0318; was two M3 from its front face).
2. Push the two M2.5 nuts up their slots from the block's underside. Stand the mount's flange on the block's side and drive
   the **two flange screws from the cap side**. They go in before the motor, whose body will stand 2 mm in front of them.
3. Bring the motor up under the plate, its shaft through the 8 mm hole. Drive the four face screws from above: socket heads
   in front, countersunk at the back.
4. Then the pulley, then the belt. **How the belt goes on and is tightened: C9 (T-0391).**

*The cart, on the bench, before it goes on the track:*

1. Wheels on the bought plate, **eccentric spacers on the front side** (item 9).
2. An M5 nut up into the bridge's stem. Slide the bridge onto the plate's rear edge between the wheels, push until **both pads touch
   the edge**, and drive the one M5 × 20 down through the plate's own middle hole. Nothing is drilled (T-0336).
3. Two T-nuts in the mast's front slot, the mast into the foot, two M5 with washers from the front. **On the track the rack's
   curb covers the lower one** (z −57); the upper stays reachable.
4. The coupler onto the lift motor's prepared shaft (**C8, "The coupler"**), then the motor up under the shelf, the coupler through its hole, three M3 with
   washers from above. **The coupler goes on first (corrected by T-0374):** its lower set screws end up 0.2 mm below the shelf's top, inside the hole.
5. File the track motor shaft's flat **6 mm longer** (to 21 mm from its end) before the pinion goes on. As sold the flat ends
   at z −51 and the pinion's set screw stands above it; no page read gives the steel SS1-20A's screw height, and at any
   height from 3 to 6 mm down the hub `[assumed]` the longer flat carries it.

**8. The lift carriage on the bought plate (2026-12-22, T-0318).** Run: R-20261222-2219-worker-T-0318. Rows in block "T-0318",
calls in `lanes/mech/findings/T-0318.md`. **Drawn 2026-12-23 (T-0338)**, which added the last two rows of the table: neither thing fits
without them. The bridge's foot (−35.7) is drawn too (T-0319).

**The root block's seat moves back 4.5 mm, to y 214.5. No spacer is added.** On the kit's own 6 mm spacers the 3 mm plate stands at
**y 214.5 to 217.5**, 1.5 mm in front of the column. Bringing it forward to y 210 would need 10.5 mm spacers and longer axle screws
than the kit has, for no gain. The 4.5 mm that opens under the block is used: a **lip** of the same print goes down the plate's face.

*The plate as a seller draws it* `[verified: https://handsontec.com/dataspecs/linear%20motion/V-Slot%20Gantry%20Plate-20mm.pdf, 2026-12-22, page 2]`;
that S-024's plate has the same holes is `[assumed]` until B-002 has it in hand. It is **65.5 mm** square. The wheel holes stand 19.85 mm
either side of the rail's middle and **20.0 mm** either side of the plate's, with more holes at 10 and 0. They are 5.1 mm; three
in one column are 7.2, for the eccentrics. As drawn, the block's plate bolt at (20, b − 20) lands on a wheel's hole.

| Item | Value |
| --- | --- |
| Lift plate | y 214.5 to 217.5, x ±32.75, b − 75.5 to b − 10 (its top does not move). Axles at x ±19.85, b − 22.75 and b − 62.75 |
| Block's body | y 196 to **214.5**; its hook over the plate's top edge ends at y **217.0** |
| Lip | **x −27 to 28, y 210.0 to 214.5, b − 37.5 to b − 10**; 2.0 mm behind the cart's web |
| Lower fixing | **2 × M4 × 10 button heads (ISO 7380) in the plate's own 5.1 mm holes, (±19.85, b − 32.75)**, heads sunk 2.2 in the lip, M4 nuts behind the plate |
| Upper fixing | **2 × M3 × 16 (F-004) into holes drilled 2.5 and tapped in the plate, (±10, b − 15.5)**, an M3 washer (F-022) under each head (T-0358), counterbores 7.5 across and 6.0 deep from y 196 |
| Axle heads | two pockets, 11 across and 2.0 deep, in the seat at (±19.85, b − 22.75). The **eccentric spacers go on the tower side**; a key way for a 3 mm key runs to that upper axle down the block's side |
| Cart bridge's foot | top at **z −35.7** (was −35.2): the plate is 0.5 taller than the 65 mm assumed. The mast is still held over 28.3 mm |
| M4 heads' way in (T-0338) | their 8 mm bores run on to y 196 as grooves in the body's underside, up to b − 28.75: a head's top is at b − 28.95, over that underside |
| Reach motor mount's notch (T-0338) | its inner edge, x 32.5, steps back to x 33.75 over y 213.5 to 218.5, round the plate's corner at x 32.75 |
| Nut arm | one print with this block: **C8, "The arm"** (T-0357, drawn by T-0365) |

*Loads.* Pushed up at the front row, the block's foot is pulled off the plate. The lift's set current, 0.31 A, gives at most 51 N at the
cup `[derived from assumed: screw efficiency 0.4]` (item 9; this said 59): the plate bends **117 MPa against 145**, the M4 heads press 6.4 MPa and the lip bends 7.7 (limit 10).
In service the plate sees 7 MPa. **At the motor's full current (139 N) it does not hold (319 MPa), and neither does the beam's flat (609)**,
so the lift's `run_current` is not raised past the point where it pushes 63 N (*2026-12-27, T-0372:* that is the first limit **with the washers** of T-0365 under
the block's two M3; without them their seats go first, at 60 N, T-0344. A push at speed adds to it, so the slow bench reading is held to **57 N**, T-0358. The check now reads the current from the pin file). The reach's overhang starts at the block's front, y 180,
and does not change; the thin plate and the wheels take the root from 500 to 209 N m/rad `[assumed]`, so the front-row cup droops 0.14 mm
(was 0.09) and the touch height scatters 12.6 µm (was 7.8, limit 15).

*Order, on the bench:* wheels on the plate, eccentrics on the tower side; block on, two M3; two M4 from the front, each nut with a **flat
toward the spacer over it** and a dry coat of thread locker on its screw (T-0477; this said "a drop"); then onto the column, and set the eccentrics.
**Corrected 2026-12-23 (T-0357):** the tower-side M4 goes in **last**, after the eccentrics are set. Its nut leaves 1.5 mm under that spacer, too
little for a spanner's jaw. On the column its own nut is still reached from the tower side, below the nut arm.

**9. The bridge's grip on the cart plate, wheels at x ±20 (2026-12-23, T-0336).** Run: R-20261223-0057-worker-T-0336. Rows in block
"T-0336", calls in `lanes/mech/findings/T-0336.md`. **Drawn 2026-12-23 (T-0319).** The plate is item 8's sheet, turned: on the cart its
wheel holes stand at x ±20, with free holes at x ±10 and 0, in two columns at y 145.15 and 184.85.

**A narrow, deep stem between the wheels, held by one M5 through a hole the plate already has. Nothing is drilled.**

| Item | Value |
| --- | --- |
| Ledge | y 196.0 to the plate's edge (y 197.75; 197.5 if the plate is 65.0), from **z −6.4** up: the slot is 3.1 mm for a 3 mm plate |
| Stem (was the tongue) | **x ±6.0, y 177.0 to the web, z −29.0 to −9.5**: 2.05 mm from the wheels' rims, 2.0 behind the rail, 2.0 over the rail's saddles |
| Haunch | the same width, **y 186.0 to the web, down to z −35.7**, the foot's top, 1.3 mm over the upper mast M5's washer |
| Pads | the slot's back wall stands against the plate's rear edge **at y 197.75 over 20 ≤ \|x\| ≤ 29**, 0.3 further back elsewhere. They square the bridge and set its y; cad moves them if B-002 reads another plate |
| Screw | **one M5 × 20 ISO 7380 button head, at (0, 184.85)**, in the plate's own 5.1 mm hole; 5.2 mm hole in the stem; an M5 nut (DIN 934, 8 × 4 mm) pushed up a hex pocket, **flats toward the wheels**, its top at **z −21.0**. Head 3.75 mm under the bins |
| Preload | 200 N, about **0.2 N m** `[assumed design value]`, and thread locker |
| Eccentric spacers | on the **front** column (y 145.15): they stay in reach with the bridge on, and the rear column then has only 5.1 mm holes |

*The stall, one for the bridge and the lift plate.* **51 N up at the cup**: 40.1 N of motor at the 0.306 A Klipper programs for `run_current` 0.31,
its torque read as peak, screw efficiency 0.4, plus 10.8 N of weight `[derived from assumed: lanes/elec/scripts/lift_current.py]`. The machine
never runs at the full current, and the lift plate and the beam's flat could not take it, so sizing the grip alone for 139 N protects nothing.
T-0318's 59 does not come out of that script and is corrected. The lift plate still yields first, at 63 N (with the M3s' washers, T-0365; 60 N at their seats without; read slowly on the bench, 57 N at most, T-0358): a screw efficiency of 0.52, or
0.74 on the maker's holding torque. The parts item 3 and 5 size for 139 N keep that as spare.

*Loads* (MPa; full current in brackets; print limit 10). The couple is 158 N at the front row with the follower. Stem's front on the
plate 4.5 (12.4), ledge 1.4, stem at its nut's pocket 3.0 (8.1), at the web 2.3 (6.3), web over the foot 3.2 (8.9). Nobody had checked the tongue's bending:
a stem this narrow that stopped at z −20 would see 14, hence the depth and the haunch. The **cart plate, five holes out, bends 52 against 145** (143).
Without the follower the front row still does not hold (11.0), so item 4's rule stays: no head over the front row until the mast cap is in its rail.

*Turning on the plate.* One screw resists it by friction, 2.9 times the drive's own moment in service. If the cart jams on its rail and the
track motor stalls, the screw's shank takes it (9.1 MPa) but the bridge may shift up to 0.8 mm at the front row: **after such a jam, loosen the M5, push both pads home, tighten,
and calibrate again.**

*The other rows that use the wheels' place* hold at ±20: rail left at the hard stop 8.5 mm (was 6.0), least backlash 0.196 (was 0.204, needs 0.172), wheel load 8.6 N (was 7.7).

What it asked of `cad` (T-0248, drawn; T-0286's changes are a task its finding proposes): draw the mount as one print (plate, recess, flange; no root block extension) and the
flange's nut slots and clearance holes in `beam_root.py`; the bridge as one print (ledge, tongue, web to z +8, foot,
shelf, rib) with the track motor mount on its cap-side face; replace the "drop bracket" and "reach motor mount"
envelopes; import the constants from `section_check.py` (`MOUNT_T`, `MOUNT_X1`, `MOUNT_Y1`, `FL_SCREW_*`, `PILOT_REC`,
`RIB_Y`, `WEB_TOP`, `SHELF_T`, `BR_TONGUE`, `BR_SCREWS`). Of `bom`: M2.5 × 10 countersunk ×2 and nuts ×2 for the flange;
M2.5 socket heads ×2 and countersunk ×2 for the motor; M3 × 12 ISO 10642 ×2 and nuts ×2 for the bridge; M3 socket heads
×4 for the lift motor (C6's M3 lap screws go).

### C8. The lift nut: a plain flange nut, seated down in its arm (2026-12-22, T-0290)

**The lift runs on a plain brass T8 × 8 flange nut, not a spring-loaded one** (ADR-0003 named an anti-backlash nut, S-021).
Rows in `section_check.py` block "T-0290", calls in `lanes/mech/findings/T-0290.md`. Frames as C6: x from the mast, z from b.

*Why.* The arm rides 141.6 mm between a pocket's bare floor and travel height, and 1.20 mm more at homing. Between the coupler's top
(z 11.3 since T-0374; this said 9.0) and the tower socket's ledge (z 178) that leaves **23.9 mm** (was 26.2) for the nut, gaps included. A spring-loaded nut with
this flange is **27 mm** long `[verified: https://start3dprint.si/Trapezna-Matica-T8-TR8x8-Medeninasta-prirobnico-Anti-Backlash, 2026-12-22]`.
It fits no way up, even with the socket's gusset cut away. A plain nut is 15 mm
`[verified: https://start3dprint.si/Trapezna-Matica-T8-TR8x8-Medeninasta-prirobnico, 2026-12-22]`, and 10 of them go inside the arm.

| Item | Value |
| --- | --- |
| Nut | Flange 22 × 3.5, barrel 10.2 × 10 from the flange, four holes on 16 mm `[verified: https://www.hta3d.com/en/t8-8-brass-flange-nut-for-8-mm-trapezoidal-lead-screw, 2026-12-22]`; short end 1.5 `[derived]`. Buy **Pololu 2688**, M3 threads in the flange `[verified: https://www.pololu.com/product/2688, 2026-12-22]`; that its outline is this one is `[assumed]` until B-002 has it in hand (its drawing is an image) |
| Seat | Flange on the arm's top (b − 18), barrel **down** in a 10.6 mm hole. The arm's top stays where it is drawn, b − 18; **its underside over the coupler is b − 28 (T-0374; was b − 30)**, level with the barrel's end |
| Gap at the top | **2.55 mm** at the end of homing with the cart at x −40: the flange's edge under the socket's printing gusset (z 172.35 there) |
| Gap at the bottom | **2.20 mm**, arm to coupler, cup on a bare pocket floor, the coupler 0.3 over the motor's 2 mm ring (T-0374; the 2.50 here before had it standing on the motor's face, where the ring does not let it) |
| Screws | 4 × M3 × 10 (F-003) **up** from the arm's underside into the flange, heads in **3.5 mm** deep counterbores (was 5.2): 6.5 mm of print, 3.5 mm of thread |
| Any other nut | Fits if it stands no more than **4.0 mm** over the arm's top at the flange's edge and **9.7 mm** at the barrel, and reaches no more than **10.2 mm** down (was 12.5) |

*What replaces the spring.* The carriage's own weight holds the nut on one flank. The parts whose mass is read come to 3.7 N; at
full downward acceleration, with 1.0 N of drag `[assumed]` and the cup pushing up 1.5 N `[assumed]`, 1.1 N is left. Over 2.1 N of
drag the nut would float while the cup touches, and its play would show. B-002 step 37 measures that play, limit 0.23 mm (TH-H7), and
is read on this nut. The spring's friction also goes, so B-002's check that the unpowered carriage does not sink matters more.

*What would break it.* A nut outside the limits above, more drag than that, or a coupler whose top stands more than **27.5 mm** over the motor's face
(27.3 as settled: ring 2.0, card 0.3, coupler 25.0). A longer coupler, a ring over 2.2 mm or a second card does that. **Remedy if TH-H7 fails:** weight on the
lift plate first; a spring-loaded nut would need the lift motor lowered or a shorter one.

**The coupler, the shaft and the lift screw's end (2026-12-23, T-0374).** Run: R-20261223-1455-worker-T-0374. Rows in block "T-0374", calls in
`lanes/mech/findings/T-0374.md`. z absolute; the lift motor's face is at −16.

*Why.* The motor's shaft is 24 mm long and the coupler 25. This low, the shaft as sold ends at z 8, 3.3 mm under the coupler's top, and the 182 mm screw was
drawn from z −6: 14 mm of both in one place. The coupler cannot go higher, because the arm is over it. **So the shaft is cut.** And the coupler has two
set screws an end and is "a little springy in the X Y & Z linear axis" `[verified: https://www.adafruit.com/product/1176, 2026-12-23, stored copy of
2026-10-22]`, so the lift's push does not go through it: **the lift screw stands on the shaft's end.**

| Item | Value |
| --- | --- |
| Coupler (S-025) | 5 mm end down, z **−13.7 to 11.3**: one Magic card (0.3 mm) between it and the ring while its screws are tightened, then pulled out. Check: its top is 27.3 mm over the motor's face, **27.5 at most** |
| Motor shaft | **cut to 15.5 ± 0.5 mm from the motor's face** (24 as sold), filed square: its end is at z −0.5, just past the middle of the coupler (12.5 mm of grip) |
| Shaft's flat | filed on toward the motor **to 1 mm over the ring** (6 mm more), under the coupler's lower set screws; as sold they would stand on the round |
| Lift screw | **cut to 175 ± 0.5 mm** (was 182), filed square: z −0.5 to **174.5**, 11.8 mm in the coupler, 3.5 under the tower socket's ledge, 3.2 past the nut's top at homing's end (2.5 and 2.2 with both cuts at their worst) |
| Upper set screws | 2 mm key `[verified: same page]`, level, from the tower side, lift up; turn the shaft to bring each round. The screw is pushed down onto the shaft while they are tightened |

*Cutting the shaft.* By hand, with a hacksaw and before anything is mounted: no page of the motor says anything about it; another seller's staff advise a careful
hacksaw and no power tool, for the heat `[verified: https://forum.pololu.com/t/is-it-possible-to-have-a-smaller-shaft-on-nema-17/16494, 2026-12-23]`. Hold the shaft
in the vice **by the end that is cut off**, never the motor by its body; tape over the ring first, so that no chip gets into the bearing `[assumed]`.

*Not taken:* a motor with its lead screw in one piece needs no coupler and would give back 25 mm, but it is another motor, nut and price. **It is the way back if
the cut shaft does not hold.** A shaft end bored into the lift screw needs a lathe.

*What the shaft and the coupler carry, and a stall at speed (2026-12-23, T-0358; rows in block "T-0358", `lanes/mech/findings/T-0358.md`).* The coupler and its set
screws hold a lift stall (246 N against 40 steady, about 92 at a slip) `[derived from assumed]`. The one-piece motor cures only a coupler that slips or stays stretched:
its shaft is given the same 10 N along the axis as an ordinary NEMA 17's, and the lift rests about 11.7 N on it. **C7 item 8's two M3s get an M3 washer each**
(F-022, 7 mm), in counterbores 7.5 mm across and 6.0 deep: without them a head caught while rising at 50 mm/s reaches their seats' limit. Drawn by T-0365, washers included.

**The arm (2026-12-23, T-0357): one print with the root block.** Run: R-20261223-0918-worker-T-0357. Rows in block "T-0357", calls in
`lanes/mech/findings/T-0357.md`. **Drawn 2026-12-23 (T-0365)**, `cad/parts/beam_root.py` `nut_arm()`. It needs no new screw: C7 item 8's two M3 and two M4 hold it.

| Item | Value (x from the mast, z from b) |
| --- | --- |
| Arm | x −66.65 to **x −43.5**, **y 206.5 to 228.5**, **b − 28 to b − 18 (T-0374; was b − 30)**, over the coupler. From x −43.5 to the plate the neck keeps b − 30. At y 210, where the envelope has its front, the front screw heads' counterbores break out of it |
| Neck | **b − 30 to b − 18**, from x −43.5 on (the coupler's room ends 2.15 mm short of it). Its slopes start in the arm. Front: 45° from (−47, 206.5) to (−36.5, 196), then y 196. Back: 45° from (−49.15, 228.5) to (−38.15, 217.5), then y 217.5 |
| Beside the plate | inner face at **x −33.0** over y 214.5 to 217.5, 0.25 off the plate's edge. The hook and screws place the block, not this face |
| Root | x −32.75 to the body at −20, **y 196 to 214.5, b − 30 to b − 10**, joined to the lip behind it; a 45° gusset over the neck, x −40.75 to −32.75 |
| Cut through the root | the tower-side M4's groove (8 mm, to b − 28.75), the axle head's pocket and the 4 mm key way, all as C7 item 8 has them |
| Nut's hole and screws | 10.6 mm through at (−55.65, 217.5). Four 3.4 mm holes on 16 mm **at 45°**, (±5.66, ±5.66) from it, counterbores 6.2 × **3.5** deep from below |
| Preload of the block's screws | M4 150 N (0.12 N m), M3 100 N (0.06 N m) `[assumed design values]`, thread locker |

*Loads* (MPa; full current in brackets; print limit 10). Worst section, bending with twist, a stall either way: **2.8 (9.7), in the arm at x −47 since T-0374** (12 mm tall it was 2.1 (7.1), in the root at x −20).
The nut pushes 55.65 mm beside the cup, so the block wants to turn on the plate in its plane. Friction holds that 2.3 times over in service and 1.15 times at
a stall at the set current `[derived from assumed: friction 0.2]`. At the full current it lets go and an M3's shank stops it (5.9 with T-0358's deeper counterbore; was 5.7), after the cup has shifted 0.24 mm at most:
calibrate again after such a jam.

*Its own print does not work.* It would hang on the plate's free holes under the lip and could only rise through the 5.5 × 4.5 mm between the lip and the
plate's edge: 45 MPa at the set current. Cutting the lip away for it leaves the block one M4 on that side, 12.7 MPa under its head.

**Print the block with its arm on the cap side, the face at x 28, with a brim.** The lip then bends along its layers, not across them (7.8 MPa), and
the arm is pulled across them at only 2.8 (limit 5). The arm asks for no support that way: 340 mm² in three places, 5 cm³, all under the columns and cradle, as without it (the drawn part, T-0365: 342 mm²; `lanes/qa/supports.md`). Standing on the
lip's foot it would be 1,270 mm² and 20 cm³. It stands 94.7 mm tall on about 560 mm². Keep the first layer's squash off that face: the reach motor mount bolts to it.

*Order.* The nut goes on the arm on the bench, four screws a turn loose (0.2 mm of play each way). Run it onto the lift screw, wind the
carriage up and down once, then tighten them from below with the lift high. *To change the nut* with the block on its plate: lift off the lid and the
rail piece over the screw, loosen the coupler's upper set screws, take out the four screws, draw the lift screw up through the arm with the nut on it.

*Asked of `cad`:* the nut's model and place (drawn, T-0322), then the arm as above. *Of `bom`:* Pololu 2688 in S-021's place.

### C9. The reach belt: how tight, how it is tightened, its clamp, the idlers' spacer (2026-12-24, T-0391)

Run: R-20261224-0638-worker-T-0391. Tier: incremental. Rows in `section_check.py` block "T-0391", calls and sources in `lanes/mech/findings/T-0391.md`.
Frames as C6. Nothing is measured. **Drawn 2026-12-24 (T-0408)**, item 2's screws corrected there. Where C3 and C6 item 2 say 0.5 mm "spacer", a clamp or a tension, this holds.

**1. How tight: 11 to 16 N a strand, standing still; aim for 12.4** (C3 assumed 15).

| Limit | N a strand | Tag |
| --- | --- | --- |
| Least: at a stall (the motor slips at 17.2 N) the slack side goes 0.2 mm loose, a quarter of a tooth's height | **10.8** with a soft belt, 7.5 with the stiffer | [derived from assumed: slack limit; belt half as stiff as Gates' sheet] |
| Motor shaft, both strands 4 mm from its end | **16.1** | [derived from assumed]: 25 N at the shaft's end and 34 N at 5 mm are another maker's 28 mm motor [verified: https://www.orientalmotor.com/products/pdfs/opmanuals/HM-7475E.pdf, 2026-12-24] |
| Corner pins in the root block's print, 10 MPa | 20.9 | [derived from assumed] |
| Belt's working tension | 26 | [derived from verified: https://fab.cba.mit.edu/classes/865.21/topics/mechanical_design/reference/BeltTensileProperties.pdf, 2026-12-24], 2M PowerGrip GT2 |

At 16 N the motor mount bends 9.2 MPa (limit 10), and the belt, 5.7 mm under the flat, bends the beam's tip 0.14 mm down: 0.68 mm stay over the pocket walls (limit 0.5).

**2. How it is tightened: the beam slides under its screws' washers.** One tooth at the clamp is 33 to 66 N a strand, so whole teeth cannot land in a range of 5 N. The loop as drawn is
**473.4 mm on the belt's pitch line**, not 472.4 (`beam_root.belt_length()` measures the middle of a 1.38 mm ribbon): 236 teeth on it would pull 23 to 45 N, and 237 hang slack.

| Item | Value |
| --- | --- |
| Beam's screws and holes (corrected 2026-12-24, T-0408) | **two M3 × 10 socket heads (F-003) on M3 washers (F-022), from above, into thin nuts (F-005) in slots of the left column**, at x −1.0, y 186 and 206. The beam has **two round holes, 4.5 mm**, their middles 0.55 mm in front of the screws: it slides from where it is drawn to **1.1 mm further back** with 0.2 mm to spare at each end |
| Travel | 1 mm of beam is one tooth, so any belt lands at some whole tooth. With 236 pitches the beam ends 0.20 to 0.52 mm back. Right back the belt is 0.8 mm loose, and the last two bearings go on by hand |
| Rail on the beam | its front end **3.0 mm** from the beam's (3.5 as drawn), so that the carriage keeps 0.5 mm of rail past each end wherever the beam stands |
| Hold (corrected, T-0408) | **2.5 times** what both strands at 16 N ask of the worse screw, 1.7 times at a stall `[derived from assumed: friction 0.2, print 10 MPa]`. The strands pull 13.5 mm beside the screws' line, and that turn is counted; straight back alone it is 4.3 times |
| Square (T-0408) | the holes do not set it: loose, the tip can stand 12 mm to a side. **Before the screws are tight the beam's long edge goes level with the left column's outer face.** *Corrected 2026-12-28, T-0456:* the switch's cradle leaves a ruler only the rear 20.5 mm of that face, and 16 mm of it beside the beam (y 194 to 210), not 30: 0.1 mm there would be about 1.1 mm at the tip. So the front is set too: **the cradle's thin wall stands 0.4 mm beside the beam's edge, and a strip 0.4 mm thick and 2 mm wide slips in from above at its front end (y 180.5 to 182)**. Level behind and 0.4 in front are 29 mm apart: 0.1 mm there is about 0.6 mm at the tip `[derived from CAD: cad/tests/test_reach_home.py]` |

*Correction (2026-12-24, T-0408, R-20261224-1218-worker-T-0408).* This item asked for slots 3.4 × 4.5 and three F-006. The third screw, at x 12.5, stood under the air tube's right leg, which lies on the
beam (T-0392); a countersunk screw clears the tube but centres itself in its hole, so the beam would not slide. No screw can stand on the right column, so it only carries the beam. Two F-006 alone hold 1.8 times, and
their thread, cut in print, wears each time the belt is set. The heads end 0.6 mm under the band's top, 6 mm beside the tube `[derived]`; that the tube's bend stays in front of y 180 is `[assumed]`.

*Not taken:* slots for the reach motor. It has 2.0 mm to the cart's web on one side and 2.0 to the track motor on the other, and needs 1.0 of travel.

**3. The clamp gets ribs.** As drawn, 6 mm of smooth slot holds about **8 N** an end `[derived from assumed: friction 0.5]`: its 1.7 mm jaw gives way before it squeezes harder. That is less than the belt's
standing tension; a stall asks 30 N for a moment. Same lug, x 4.6 to 9.6, same height, in `pick_head.py`'s frame:

| Item | Value |
| --- | --- |
| Along y | **5.5 to 19.5** (was 7.0 to 19.0): 12.7 mm behind the tip idler, 5.0 in front of the root's columns |
| Post | **1.6 mm solid between the two ends, jaw to jaw, full height** (y 11.7 to 13.3). It holds the thin jaw, and each belt end stops against it |
| Smooth jaw | its face at x 6.05 |
| Toothed jaw | grooves for three belt teeth an end, their middles **2, 4 and 6 mm from the post's middle**, floor at x 7.6; ribs between them to x 6.85, about 0.7 wide at the tip and 1.3 at the root |
| Belt | **235 teeth, 470 mm**, cut in the middle of a groove at both ends; the post stands for the 236th pitch |
| Holds | three teeth, 2.3 times a stall's 30 N `[derived from assumed: 3 MPa on a neoprene tooth]`; the thin jaw 8.9 MPa standing, 17 at a stall (limits 10 and 25), the plate under it not counted |

**4. The spacer is a 3 × 5 × 0.5 mm stainless shim**, one under each idler, against the inner ring only. The widest shoulder a sealed 623 may stand on is 5.1 mm
`[verified: https://docs.rs-online.com/a656/A700000008960882.pdf, 2026-12-24]` (SKF 623-2RS1; NSK's sheet for its 623ZZ says 4.3, so look at the fit). The outer ring's shoulder starts at 8.2 and the
flange at 11.5. **Not an M3 washer (F-022):** 7 mm across, it lies over the shield, which turns with the outer ring; a 3 × 6 shim does too.

**5. The check: a note.** Pluck the **outer strand**, the one the head is not clamped to, sideways in its middle. Its free length is 174 mm. **It should sound at 110 Hz, the note A2, and may be 105 to 120 Hz** on a phone's
tuner. That is 11.3 to 14.7 N for a belt of 8.4 g/m `[verified: https://www.gates.com/content/dam/documents-library/operating-manuals/550c-sonic-tension-meter-manual.pdf, 2026-12-24, a GT3 belt]`, that ours weighs the
same being `[assumed]`; 15 % either way makes it 9.6 to 16.9. Without a tuner: pull the loose beam forward with a luggage scale at **2.5 kg** and tighten. Before the belt goes on, **hang 3 kg from each clamped end**: neither may move.

*Order.* Beam on its columns, right back, screws a turn loose; belt round the pulley and the rear and front bearings; the last two bearings pressed on; pull the beam straight forward until the note is right;
tighten the two screws, the beam's edge level with the column; listen again, and once more the next day.

*What would break it.* A maker's sheet for the reach motor that allows less than 25 N at the belt: then aim for 105 Hz. A loop drawn more than 0.4 mm shorter than here: use one tooth fewer.

**6. The head passes 0.4 mm under the tip idler (2026-12-24, T-0408).** The idler's underside and the top of the head's plate both stood at b, 0.0 mm apart. The plate's front right corner is now 0.4 mm lower and the M3
nut there is sunk as far; 0.8 mm of plate stays under the nut, squeezed between it and the cage. `beam_root.head_gap()` measures the gap, with the beam anywhere in its slide.

*Asked of `cad`, drawn by T-0408:* the beam's holes, the rail's place, the clamp, `belt_length()` on the pitch line. *Of `bom`:* the shim. *Of `docs`:* chapter 12's order and the note.

## Amendment 4 (2026-12-05, T-0069): what holds a tray shut and says it is shut; where the lift's home switch sits

> **Review note (synthesizer, R-20261205-2131-synth).** Four things below do not hold as written; **T-0165** re-places them.
> (1) The seated switch (D3): with its case centred at y 7.0 it spans y 3.75 to 10.25 and z 43.6 to 49.4, under the lintel
> (underside z 48.0 to 54.5 there), not in the bin face; a held card's edge comes to y 2.6 with its top at z 43.1, which leaves
> 0.5 mm against this amendment's own 2 mm rule. The check tests only the nose tip. (2) The lip-side magnet seat is 3.1 mm deep
> in a 3.0 mm lip: a through hole. (3) The bin-side seat breaks out 0.15 mm below z 45.1, where the neck is solid only to
> y 0.85. (4) The Z home switch's operating point is ±1.5 mm against a 1.0 mm trip and 0.9 mm margin and has no adjustment
> drawn. Also: the D2F operating-point datum is `[assumed]` in `cad/bought/d2f.py`, not verified as D3 presents it, and the
> machine's depth over the tray lips grows from 247 to 250 mm, a footprint change (listed for Tyler in `human/REVIEW.md`).
>
> **Re-placed (T-0165, R-20261206-0428-worker).** All four answered in D2 to D4 below, each by a row of
> `lanes/mech/section_check.py` part 14 that can fail, beside a row that keeps the rejected placement as "does NOT hold":
> (1) the switch moves **into the lintel**, above its 45 degree underside, fixed; the adjustment moves to the tray, an
> M2 grub screw as the nose; the case is 14.9 mm from a held card. (2) The lip is **4.0 mm** and its seat opens from its
> front face, leaving a 0.9 mm floor. (3) The bin's seat opens from the bin face and ends at y 0.1, a 0.75 mm floor to the
> neck; the input/output bin's lintel is solid up to z 70, so no seat or pocket opens into its hollow. (4) The Z home switch
> is **slotted ±1.5 mm in z**, set with a 1.0 mm feeler; the beam's tube loop drops to **R 12.5** so it stays on the flat,
> 3.4 mm from that switch (was 0.9). Depth: **251 mm over the lips, 254 mm from a lip to a joint-frame post** (judgment
> call in `lanes/mech/findings/T-0165.md`). The D2F datum is still `[assumed]` (T-0151): the switch's place is computed
> from `SW_OP`, so a different datum moves one constant.

Run: R-20261205-1812-worker. Tier: **headline for one thing Tyler would notice**: a tray no longer pops out when its
face is pressed; it is held by a magnet and pulled out by a 3 mm lip along the top of its face. The rest is incremental.
Arithmetic: `lanes/mech/section_check.py` part 14, which fails if a figure here stops holding. Nothing is drawn or
measured. Where this amendment and the text above disagree, the amendment holds.

Frame: the input/output bin's own (`cad/parts/bin_shell.py`): x across the bin (trays centred at 36, 108, 180),
y from the front of the pocket block (front face at −3), z up from the bin's underside.

### D1. Why the hook, springs and paddle go

The drawn bin leaves them nowhere to be, which is what `cad` reported (T-0079):

| Place | What is there | Verdict |
| --- | --- | --- |
| Behind the tray | 0.3 mm to the bay's end, then a 4.4 mm wall, then the rear pocket | A 20 mm fitted spring (T-0133) or a hook needs a pocket 20 mm deep: none |
| In the lands, behind the runner tails | Lands 7.1 mm wide between rear pockets, each carrying two runner tunnels (one from each neighbouring tray); 3.55 mm at the bin's ends | A 3.3 mm spring bore beside a tunnel leaves 0.15 mm to a pocket; the outer trays have no land at all |
| Under the tray | The bin's 3 mm floor, then **the level below's beam band**, 1.9 mm under it | Nothing may hang there; a magnet there would also pull on the beam's steel flat (Amendment 3) |
| In the lower bin's hollow lintel | Room, but in a different printed piece | Every storage bin would carry an unused latch seat |
| **Above the opening, in front of the lintel** | Front wall 3 mm and the solid foot of the lintel, z 41.4 to about 48 | **Used**: a held card never comes forward of y 2.6 |

A push-latch and pop also needed a release the head could press; T-0068 showed no rigid finger on the head can reach
it. So the MVP drops the pop: the user pulls a tray by its lip, as from a drawer.

### D2. What holds a tray shut: one magnet pair and the face lip

| Item | Decision | Tag |
| --- | --- | --- |
| Lip | The tray face grows a **lip 4.0 mm thick in front of the bin face** (y −7 to −3; was 3.0, T-0165), the tray's full width (x ± 34.85 about its centre; 2.3 mm between neighbouring lips), from the face's foot up to **z 67** (was 54, T-0165: it covers the seated switch's window), overlapping the bin face above the opening by 25.6 mm. Its back face against the bin face **is the tray's seat**, loaded the same way every time | design values `[assumed]` |
| Magnet pair | One 6 × 3 mm N48 pair (S-041, the covers' pack: 32 + 6 = 38 of 50) per tray, axis along y at **x = tray centre, z 47**. **T-0165:** both seats open outward. The lip's opens on the lip's front face, 3.1 deep: a 0.9 mm floor against the bin face, and the pull presses the magnet onto it. The bin's opens on the bin face, the magnet 0.1 mm below it; the seat ends at y 0.1, leaving 0.75 mm to the back of the neck at its lowest edge (z 43.95). 0.9 + 0.1 = 1.0 mm between the faces, as before. (Was: lip seat 3.1 deep in a 3.0 mm lip, a through hole; bin seat to y 1.0, breaking out of the neck) | magnet [verified: apexmagnets.com, via `lanes/cad/magnet_pull.py`]; floors [derived]; 0.6 mm least floor `[assumed]`, B-003 |
| Lintel of the input/output bin | **Solid up to z 70** (its hollow starts there, not at 48.1) over the whole bin, so the magnet seat and the switch pocket sit in plastic (T-0165) | [assumed design value]; about 60 g more, solid (233 mm² of hollow over 210 mm) `[derived from assumed]` |
| Hold | **5.2 N** at 1.0 mm `[derived: magnet_pull.py, recomputed by section_check.py part 14]`: 2.2 times a full tray's weight; it pulls a tray home from 2 mm out (1.75 N against 0.71 N of friction). About 600 g at the lip to open | [derived from assumed friction 0.3] |
| Seat repeatability | Set by two flat printed faces pressed together by 5 N, not by a hook's catch | ±0.3 mm target stands, TH-Y1 ±0.7 |
| Seat in the bin | Opens on the bin face, ends at y 0.1; wall 2.55 mm over the opening; 20 mm under the hollow (T-0165) | [derived] |
| Rear wall | Stays 0.3 mm short of the bay's end; it never touches | as drawn |
| Springs, hook, paddle | **None.** S-016 stays at 2 (head and spare); the demo's six tray springs go | — |

What would break it: a lip that warps more than 0.3 mm off flat (the seat moves); a magnet that comes unglued; a user
who finds 600 g too stiff (one pair at 1.5 mm gives about 3.8 N).

### D3. The seated switches: one per tray, three inputs

| Item | Decision | Tag |
| --- | --- | --- |
| How many | **One switch per tray, each on its own input** (three inputs) | Judgment call: in series would save two inputs, but the service could not say which tray to shut (finding T-0059) |
| Part | Omron D2F-01FL (S-015, already 10 in the register: cup, three homes, three trays, three spares) | [verified, register] |
| Where (**T-0165**) | **In the lintel, above its 45 degree underside**, beside the magnet, fixed (no slots): case 12.8 along x (x centre + 19.35 to + 32.15), 6.5 along y (lever toward −y), 5.8 up z; **case y 4.55 to 11.05, z 58.0 to 63.8**. The pocket's rear-bottom corner keeps 1.6 mm of plastic square to the slope; its top is 6 mm under the hollow (z 70); it ends 4.75 mm in front of the lintel's back (y 16). It goes in from the front through a **window in the bin face, z 57.8 to 64.0**, closed by a printed **plug** (y −3 to −1.5) with a hole for the nose; the read lever rests on its own stop, A no further out than y −0.45, short of the plug *[2026-12-13, T-0255: was "the plug's inner face is the lever's rest"; T-0228 read the lever]*. Lugs and wires go back into the hollow. (Was: case at y 7.0, z 43.6 to 49.4, under the lintel and 0.5 mm over a held card) | case `[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-05]`; place [derived], plug and window [assumed design value] |
| What presses it (**T-0165**; screw T-0228) | An **M2 × 8 cup-point grub screw** (ISO 4029; was M2 × 6, which reaches the latest trip of the read switch with 1.7 mm of thread against 2.0: T-0228) threaded through the lip and a 2.25 mm boss on its back (boss ends at y −0.75), adjusted from the tray's front with a **0.9 mm** hex key (an M2 socket set screw's drive `[verified: https://accu-components.com/au/cup-point-set-screws/398203-SSU-M2-3-A4, 2026-12-06]`; was "1 mm" `[assumed]`, T-0094). Seated, its point stands at y 2.62 to 4.31, wherever the switch's own OP puts the trip (read switch, T-0228; was y −0.25 to 2.75); it stays inside the lip at the nearest setting and keeps 3.7 mm of thread at the farthest | [derived]; screw and 2 mm least thread `[assumed]` |
| Trip | Set at assembly, with a **0.15 mm feeler** under the lip (T-0228; was 0.25, which leaves the switch shut until 0.53 mm out at the worst MD), **by turning the nose** until the input changes, so the switch opens with the tray **0.15 mm out**, 0.43 at the worst MD (TH-Y4: before 0.5); A pressed 0.27 past its trip when seated (OT min 0.55); the lip's face, not the lever, is the stop. The sheet's ±1.5 mm on OP puts A's trip anywhere from y 1.25 to 4.25; A at rest is never further out than y −0.45, so the lever releases on its own | OP 6.8 ± 1.5, OT 0.55, MD ≤ 0.5, FP ≤ 10 `[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-10]`, read by T-0228; the hinge `[assumed]`, no page places it. **Stated here once (T-0297): the lever's hinge is drawn 1.25 mm over the case's lever face and 1.16 mm in from its end** (`cad/bought/d2f.py` `HINGE_UP`, `HINGE_IN`; `section_check.py` holds the same). T-0255 had suggested 0.7 to 1.0 up; T-0254 took 1.25 because from there a hinge 0.5 mm off in any direction still seats, and from 1.0 it would not. The seat breaks under 0.64 up. What settles it: B-002 stage 2 step 31, the tray's opening distance with this seat (it must open before 0.5 mm, TH-Y4); a caliper reading of the hinge itself belongs in B-002 step 41 and is asked of `qa` |
| Clear of a held card | Case 14.9 mm above a held card's path; the window, lever space and plug 14.7 mm. Nothing of the switch is under the lintel's underside | [derived: section_check.py part 14] |
| Wires | From each pocket into the lintel's hollow, along it to the bin's tower end and into the tower | `elec` (ICD-02: three inputs) |
| Covered when shut | The lip covers the window by 3.0 mm above and 2.5 mm each side; with the tray out the lever rests on its own stop, **behind the bin face** (was up to 1.5 mm proud; T-0255: not on the plug, T-0228) | [derived] |

### D4. The lift's home switch and its stop (ADR-0020, items 1 and 3)

ADR-0020 put the switch "on top of the beam, lever up, over the pocket area". With Amendment 3 the beam's top is the
steel flat with the tube loop on it, so the switch stands **beside** the flat:

| Item | Decision | Tag |
| --- | --- | --- |
| Switch | The S-027 switch (an S-015 part), **x −23.7 to −17.9 from the mast** (2 mm left of the flat), **y 181 to 193.8** (over the rear pocket row, in front of the bins' backs), **hinge at the rear (y 193.8), its tip A at y 179.85** (T-0228), case b + 7.6 to b + 14.1 nominal for the read datum (T-0228; was b + 5.85 to b + 12.35; drawn so by T-0254, held by `cad/tests/test_d2f_seats.py`), lever up; the fitted switch is the highest-OP D2F **measured at 6.0 or more** (5.9 true, ±0.1 for the measurement, T-0255); carried by the root block's left column **on two slotted holes, ±1.5 mm in z** (T-0165): set, the case lies between b + 6.1 (OP 8.3) and b + 15.0 (OP 5.9, the least fitted); the slots run b + 6.4 to b + 11.8, 2.4 mm wide, as drawn (`cad/parts/beam_root.py`; T-0297: was b + 4.35 to 13.85 and b + 6.6 to 11.6, the case centred on the slots) | [derived]; slots [assumed design value] |
| Trip | Its lever's tip reaches the ceiling when the lift is 1.0 mm above travel height (ADR-0020); 0.9 mm then remains before the band would touch, against OT min 0.55. **Set at assembly** (T-0165; T-0198): lift **under column 0's top-level lid**, the band's top 1.9 mm under it (a 1.0 + 0.9 mm feeler stack just drags between them), a 1.0 mm feeler on the lever's tip, raise the switch in its slots until it trips, tighten. **The feelers touch the top of the switch's own ear** (T-0418): printed on the root block, 2.5 × 13.5 mm at x −26.3 to −23.8 from the mast, its top at b + 15.0, the band's top, so 1.9 mm under the lid at travel height. It is the highest hard thing on the lift; next are the beam's two screw heads at b + 14.38, and the air tube at b + 14.88 is soft and not to be measured on. **Where**: the mast over column 0 at x 32 to 60 (36 is the first column of pockets), the tower's lid off, column 0's lid on; feelers and key come in from the tower's open top (`cad/parts/_zhome_line.py` `setting_room()`). **Set it from the open side** (T-0129): switch low, raise until it first trips; if it goes past, drop it well below and raise again. A switch lowered until it releases sits up to the 0.5 mm movement differential high, and the band then meets the ceiling at home. Without the slots a switch at OP + 1.5 reads tripped while travelling and one at OP − 1.5 never trips before the band meets the ceiling (both kept as "does NOT hold" rows). The room left at every trip is in ICD-01 section 4, "The ceiling at home" (T-0198) | [derived]; movement differential **0.5 mm** max `[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-09, via T-0129]` (was `[assumed]` under 1 mm); releases at most 0.5 mm below the trip |
| Beam tube loop beside it (T-0165) | The tube's U on the flat drops from R 15 to **R 12.5**: 29.0 mm wide on the 31.75 mm flat, 1.4 mm inside each edge, **3.4 mm from this switch** (at R 15 it was 34 mm wide, off the flat, 0.9 mm from the switch: review of #152). TU0425 is rated to 10 mm, so the margin drops from ×1.5 to ×1.25 | [derived]; S-011 rating [verified, T-0077] |
| Line it rubs | Under every bin above, under the lids and the tower's tab, along **y 178.8 to 181** (A at 179.85; was y 181 to 194): the lever rides it at travel height, pressed, and may be pressed up to 0.55 past its trip, never past its overtravel (ICD-01 section 4, T-0255). Every X-facing edge across it led in 1.0 mm at 45°, and 4.7 mm on both edges of any gap over 2 mm, so at both ends of every bin floor (T-0228, T-0253; ICD-01 section 5) | [derived from assumed] |
| Stop in the tower | A **tab, x −61.7 to −54.9, y 178.8 to 195 (T-0228; was 180), its underside at most in the ceiling plane z 200**, at the end of an arm from the tower's top rail socket (Amendment 2, x −117 to −77, y 217 to 241), lying in a 2 mm recess of the tower lid (2.4 since T-0460, note below). On the tower shell, not the lid, so lifting the lid does not move the zero. ADR-0027 removes the cap's sockets, not the tower's: the stop stands (T-0165). **T-0198: the tab hangs on two slots that let it come 1.5 mm down from that plane and no higher, and is set against column 0**: right after the switch is set, with the lift held at that height, the cart goes into the well, the same 1.0 mm feeler goes on the lever's tip, and the tab is lowered onto it until the switch trips (from the open side again), then tightened. Why: in the well the lever meets the tab, but the reach drive (x 5 to 56 from the mast) is under column 0's lid, and nothing ties the top of the tower's stack to column 0's; a tab fixed in the plane fails when the tower stands more than 0.32 mm higher (worst case 1.1 mm `[derived from assumed]`) | [derived]; 0.28 mm left at the reach drive and 0.27 under the tower lid at the worst corner `[derived from assumed: lanes/mech/lift_tolerance.py]` |
| Screws (T-0418) | Two M2 × 10 socket heads (F-008), **heads on the ear's outer face, toward the tower**, turned by a **1.5 mm hex key** with its long arm in the head; the nuts (F-009) stand in the 2 mm between switch and flat, each in an upright 4.2 mm channel that stops it turning and lets it slide with the switch. Until T-0418 the heads were on the flat's side, 2.0 mm from its edge, where no key goes in. `beam_root.py` `z_home_screw_check()` fails when anything on the lift blocks the key, when a nut can turn or when the screw's length is wrong | [derived]; key 46.5 × 15.5 mm `[verified: https://fasten.it/en/norms/norm/din_iso_2936, 2026-12-24]`, head 3.8 × 2.0 mm `[verified: https://accu-components.com/us/metric-cap-head-screws/3794-SSCF-M2-10-A2, 2026-12-24]` |
| Envelope | The beam band's box grows on its left over y 180 to 194 to **x −28.4** from the mast (T-0418: the heads; −27.5 with the nuts there; first −24.7) | `cad` (`retriever_envelope.py` `ZHOME`) |

> **Note (2026-12-25, T-0247 and T-0460).** (1) **At the tower's seam the lead-in is 2.5 mm**, not 1.0: on the first column's lid at x_bin 0 and on
> the tower's lid. Nothing ties those two stacks, and the two lids may stand up to 1.96 mm apart `[derived from assumed: lanes/mech/lift_tolerance.py
> seam_steps()]`. Every other edge on the line keeps its figure. (2) **The tower's lid stays on while the cart rolls into the well**, and comes off only
> then, to set the stop: between the first lid and the tab nothing else holds the lever down, and it would rise up to 3.1 mm and meet the tab's side.
> (3) The tab leads in **1.85 mm** (was 1.5): with its slots at their bottom end it can stand 1.8 under the tower's lid `[derived from assumed:
> lanes/mech/section_check.py HS_STOP_LOW]`. Its plate is 2.0 mm for that (was 1.6) and lies in a **2.4 mm** recess (was 2). (4) The slots stay 1.5 mm.
> With the tower at its highest the tab wants 1.66; it is then held down at the slots' end and tightened there, which leaves 0.12 mm over the reach drive.

### D5. What this asks of other lanes

- `cad`: the 4.0 mm lip to z 67 with its outward magnet seat and the nose boss; the bin-face magnet seat; the
  input/output lintel solid to z 70; the switch pocket, window and plug; wire path in the lintel (`bin_shell.py` io,
  `build_tray`); the stop and its arm on `bin_tower_top` (the tab on two slots, 1.5 mm down from the ceiling plane and no higher: T-0198), the recess in `bin_tower_lid`; the home switch's slotted seat
  on the root block (with Amendment 3's drawing). The tray's printed face gets taller only in front of the bin face.
  The input/output bin stays one 216 mm bin of three trays in the starter's top level; ADR-0027 does not move it.
- `elec`: three tray inputs, not one (ICD-02); the wire path through the lintel to the tower.
- `app` / `sim`: a tray has no "popped" state; `TRAY_POP_MM` in the twin goes; each tray reports seated on its own.
- `qa`: TH-Y7 (release force, pop, release by head) becomes a pull-out force and a hold mark; steps 24 and 26 of B-002
  are rewritten (this amendment's PR).
- `bom`: S-041 covers 38 magnets; S-016 stays at 2; S-015 stays at 10; **three M2 × 8 cup-point grub screws** (T-0228; T-0165 had M2 × 6), register row F-010.
- `demo`: draw the lip, drop the six tray springs, and draw the three tray switches hidden in the lintel behind the lip
  (T-0165) *[2026-12-06, T-0094: was "move the three tray switches above the openings"]*.

### D6. The reach's home switch, what presses it and the hard stop (2026-12-24, T-0417)

Run: R-20261224-1906-worker-T-0417. Tier: incremental. Rows in `section_check.py` block "T-0417", drawn by `cad/parts/beam_root.py` `y_home_seat()` and `pick_head.py` `striker()`, checked on
the solids by `y_home_check()`. ICD-02 had the switch "on the beam root clamp"; nothing drew it and nothing on the head reached it. Frame: x from the mast, y in the bin frame, z from b; nothing is measured.

| Item | Decision | Tag |
| --- | --- | --- |
| Where it is fixed | On the **root block (P-028)**, not on the beam. The beam slides up to 1.1 mm when the belt is tightened (C9 item 2); the block, the switch and the stop do not, so the zero stays where it was set | [derived] |
| Switch | S-015's D2F, on edge beside the flat on the tower side, in front of the lift's home switch: hinge up, lever toward the head, case **y 168.7 to 174.5, z b + 2.0 to b + 14.8**, its holes' line at **x −25.65, slots ±1.8 along x** (operating point ±1.5, setting 0.1, print 0.2). Two M2 × 10 (F-008) from the front into nuts (F-009) in grooves behind a 3 mm web | [assumed design value]; the switch [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-10] |
| What presses it | A **striker on the pick head's plate** (P-003), 1.6 mm high on its rear corner, which passes under the case. Its 45° ramp pushes the lever's tip A (b + 0.85) toward the tower; the switch trips with the tip at x −18.85, the cup at **y 155.5**; **0.28 mm later the ramp ends in a flat** | [assumed design value] |
| Overtravel | The lever goes **0.03 to 0.53 mm** past its trip, **however far the head runs on**, against 0.55 allowed. Pressed straight on it would not hold: at 40 mm/s the head runs 0.80 mm past the trip | [derived from assumed: setting 0.10, print 0.05, the head 0.10 to a side; run-on as for the X home, T-0373] |
| Hard stop | The belt clamp's rear face (y 175.0 at zero) meets a **nose on the root's left column, y 176.5: 1.5 mm past the trip**, beside the belt, 7.5 mm² and 3 MPa at the reach motor's stall. Before it, a dead switch let the clamp run 5 mm on, the carriage 4.4 mm past its rail's end; now 1.3 mm at most | [derived from assumed] |
| How it is set | On the bench, with block, beam, rail and head together; the belt need not be on. The beam's edge is first set level with the column (C9). Hold **the switch's own 1.5 mm hex key** upright between the clamp and the nose and push the head back onto it. Slide the switch toward the head **until it first clicks**, tighten both screws, take the key out. Push the head onto the stop: it stays pressed. Pull it 5 mm forward: it lets go. If the switch went too far, slide it well back and come again | [assumed], not tried |
| Zero as built | Within 0.5 mm of the drawn place, a fixed offset which calibration takes up. Setting the beam square again after re-tightening may move the head 0.1 mm to a side, and the zero by as much, because the ramp is at 45° | [derived from assumed] |
| Wires | `W11` leaves the lugs on the side away from the head (x −29.9 at the farthest) and goes back along the root block's tower side. **The cup switch's two wires go over the striker's front end and round the beam's edge 9.4 to 13.0 mm behind the cup's middle**; further back they would come under this lever at home | [assumed design value] |
| Envelope | The band's box on that side grows to **x −31.6 over y 166.6 to 180** | `cad/parts/retriever_envelope.py` `YHOME` |

*Not taken:* a lever pressed straight along the reach, in front of the left column. It needs 11 mm of depth where there are 5, takes the front screw's nut out of the column, and needs a seat that bends, as the X
home's does. *Nor* a switch on the beam: each tightening of the belt would move the zero by up to 1.1 mm.

*What would break it:* a D2F whose lever at rest stands higher than the sheet's 10 mm, or a head that shifts more than 0.12 mm to a side after the switch was set. Then set it again.
