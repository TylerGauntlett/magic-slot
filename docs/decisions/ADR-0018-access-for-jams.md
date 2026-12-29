# ADR-0018: The top and the back come off, held by magnets; that is how a jam and a dropped card are reached

Status: Proposed
Lanes affected: mech, cad, elec, fw, app, bom, docs, demo, sim, qa, sys
Tier: **headline**. It realises Tyler's override O-1 of 2026-12-05 and changes what he sees and handles: the five top
plates and the back wall lift off by hand. It changes decision 3 of `lanes/mech/RECORD.md` and the cad report's
decision on how covers are fixed. Where the magnets sit and how a cover is located are incremental (T-0124, `cad`).

Run: R-20261205-0901-worker (T-0070). Closes conflict 11 of `docs/interfaces/README.md` and risk RK-28.
Arithmetic: `python3 lanes/mech/cover_check.py`, which fails if a figure here stops holding. Nothing is measured.

**Amended 2026-12-05 (T-0153): see "Amendment 1: the covers as drawn" at the end.** The covers are drawn (T-0124) and
differ from the text below. Figures it replaces are marked **[superseded: Amendment 1]** where they stand; the one
figure for a load on top is **0.45 kg** (Amendment 2, T-0188), not 5 and not Amendment 1's 2.

**Corrected 2026-12-05 (T-0126, after the review of this ADR):** the top-load figures used a 700 mm rail span; the
seats are drawn 792 mm apart. The script now reads the span from `cad/parts/bin_shell.py` and runs in CI. Changed
below and marked: the sag figures, the 5 kg claim, the follower sentence, and a note on what the magnets pass near.

**Note 2026-12-23 (T-0173): [ADR-0027](ADR-0027-wall-grows-by-columns.md) (2026-12-05) changes what the covers hang on and how the loop
runs.** Which pieces are covers, and how they are held, stand. Superseded below, with the text left as written:

- **The loop** was eight switches on one run of wire. It now also passes through **every joint of the wall on two spring
  contacts** and closes in the end cap, so a wall that is apart reads as "open" too (ADR-0027 sections 3 and 5). One
  sensor per cover makes 2N + 2 for N columns: 6, 8 or 10 `[derived]`; eight is the three-column MVP.
- **The keepers** sat in one rail from tower to cap. The top rail is now a piece per column, 543 mm in the starter and 216 mm in an
  add-on `[derived: ADR-0027 section 2]`; the keepers sit in those pieces, otherwise unchanged. The cap has no rail socket.
- **"Nothing fixed" at a seam** ("Why a back cover is one piece per column") no longer holds: a fixed **joint frame** stands at each
  column's right edge, across the top and down the back. It stays when covers come off. Covers are still one per column.
- **The pinch figure**, "about 93 N at the belt", is 45 N at the rack `[derived: ADR-0027 section 1]`; there is no belt in the trough.

## What Tyler asked for (2026-12-05, `human/REVIEW.md` section 0)

> "I'm considering things like magnetic covers around the body so the external walls can be quickly removed to get
> to the bins."

## Decision in one paragraph

**Eight outside pieces are covers: the five top plates (three lids, the tower lid, the cap lid) and three back
covers, one per column of bins, each running from the base to the lid.** Each is held by two pairs of small magnets
and comes off by hand, with no tool, in a few seconds. **Everything else stays**, because it carries something: the
bins and their front walls, the tower and cap segments, every base, and both rails. **No cover carries anything but
itself**: the rear edge of the lids, which rested on the back panels, now rests on the top guide rail. A card jammed
on the top level is reached from above with a lid off; one on the bottom level from behind with a back cover off;
a card dropped into the corridor or the base from behind as well. **The machine is not unplugged for any of this.**
One loop of magnet-operated switches tells the firmware and the service that a cover is off, and nothing moves
until every cover is back.

## What comes off and what stays

Sizes `[measured in CAD: lanes/cad/findings/T-0067.md]`; weights `[derived]` at 1.24 g/cm³ `[assumed]`.

| Outside piece | Count | Today | Decision | Why |
| --- | --- | --- | --- | --- |
| Lid plate over a bin, 216 × 247 × 8 mm, 198 g **[superseded: Amendment 1]** | 3 | Lies on the top bin's front and on the back panels; a rib steadies the top rail | **Cover.** Lifts straight up | Carries only itself. Opens all six pockets of a top bin, and the trays' piles, from above |
| Tower lid, cap lid | 1 + 1 | Lie on the top tower and cap segments | **Cover.** Lift straight up | Carry only themselves. Open the well (head, cup, tube, the home stop) and the rail ends |
| Back panel, 216 × 101.6 × 3 mm | 6 | One per bin, stacked on a tongue; the lid's groove holds the top ones; they carry the lid's rear edge | **Cover, redrawn as one per column**: 216 × 200 × 3 mm, 161 g **[superseded: Amendment 1]**, three in the MVP | Carries only itself once the lids rest on the rail. One piece per column because there is nothing fixed to hold a seam half way up (below) |
| Bin front wall with its lintel, pane and tray faces | 6 | The only place an upper bin stands (ADR-0016 Amendment 1) | **Stays** | Load-bearing. Nothing is gained by opening it either: the lintel fills the height above the front pockets |
| Tower segment and cap segment (front, outer and rear wall in one U) | 2 + 2 | Carry the top rail's end seats (T-0121), the home stop (ADR-0020) and their lids | **Stay**, all three walls | Load-bearing; a U with a wall missing is not a U |
| Bases, tower base, cap base, rear walls included | 3 + 1 + 1 | Carry the machine and the track rail | **Stay** | Load-bearing. The base's rear wall is also the seat a back cover stands in |
| Top guide rail and track rail | 2 | Bought 2020 rail between tower and cap | **Stay** | They are the structure the covers hang on |

**Why a back cover is one piece per column.** The mast sweeps the whole corridor, at every position along the wall
and every height (finding T-0065). So between the tower's rear wall and the cap's, 648 mm apart, nothing fixed can
reach the back wall except at its foot (the base's rear wall) and its head (the top guide rail, 2.0 mm in front of
the cover's inner face `[derived: rail y 219 to 239, cover from 241]`). A cover that ends half way up would have to
hang on another cover. A cover per column touches fixed structure at both ends, any one comes off alone, and one
opening shows both levels, the corridor and the trough. At 216 × 200 mm it prints flat on the A1.
*A third level* makes it 300 mm, over the 250 mm limit: the cover then gets a 100 mm extension joined to it for
good (a dovetail and glue, `cad`), still handled as one piece.

## How a cover is held

- **Back cover.** Its foot stands in a groove along the top of the base's rear wall (the tongue cad already drew,
  turned into a seat). The groove takes its weight and locates it. Two magnet pairs at its head hold it to the top
  guide rail. To take it off: pull the top edge back, lift it out. The edges it shares with its neighbours and
  with the tower and cap overlap **[superseded: Amendment 1]**, so no side has an opening (cad's closure check), but do not lock: any one comes
  off with the others in place.
- **Lid plate.** Front edge on the top bin's front as now; rear edge **on the top guide rail**, on the rib T-0121
  already drew in the rail's top slot. Two magnet pairs at the rear hold it to the rail. It lifts straight up, with
  no hook that needs tilting, because the machine may stand under a shelf.
- **Tower lid and cap lid.** On the top edges of their segment's three walls; two magnet pairs each.
- **Magnet pairs, not magnet on steel.** One part number; a pair holds across the plastic skin better than a
  magnet holds steel; and a pair centres the cover as it lands. The cost is polarity: the guide has the builder seat
  each second magnet by letting it jump onto the first through a strip of tape, which cannot go in the wrong way
  round.
- **The magnets locate nothing and carry nothing.** Grooves, ribs and edges locate; gravity seats; magnets retain.

| Figure | Value | Tag |
| --- | --- | --- |
| Magnet | Disc, 6 mm × 3 mm, N48, nickel plated, 0.64 g; 50 per pack | [verified: https://www.apexmagnets.com/magnets/6mm-x-3mm-disc-neodymium-magnets, 2026-12-05] |
| Pull, one magnet on thick steel, no gap | 2.28 lb = 10.1 N, calculated by the seller | [verified: same page, 2026-12-05] |
| Pull of a pair through 1 mm of plastic and air | 2.5 N, a quarter of the figure above **[superseded: Amendment 1]** | **[assumed]**; no distance figure was on the page. B-003's next print can carry a pair and a kitchen scale reads it |
| Pairs | 2 on each of 8 covers = 16 pairs, **32 magnets**: one pack of 50 | [derived] |
| Price | $10.99 a pack, in stock | [verified: same page, 2026-12-05] |
| What a back cover asks of its two pairs | 0.20 N, with the machine tipped 15° while it is turned round | [derived from assumed]; held 25 times over **[superseded: Amendment 1]**. Fails only below 0.10 N a pair |
| Force to lift a lid plate | 7.0 N (about 715 g): its weight plus two pairs **[superseded: Amendment 1]** | [derived from assumed] |
| A second source | K&J D42-N52: 6.35 × 3.17 mm, 2.85 lb to steel, $0.52 each. **Not a drop-in**: the seat is 0.35 mm wider | [verified: https://www.kjmagnetics.com/d42-n52-neodymium-disc-magnet, 2026-12-05] |

### The seats: what `cad` draws in T-0124

| Item | Envelope |
| --- | --- |
| Magnet seat | A blind hole 6.1 mm across and 3.1 mm deep `[assumed fit, B-003]`, opened from the face that is hidden when the cover is on, with at most 0.5 mm of plastic left between the two magnets of a pair and no more than 1.0 mm of plastic and air in all **[superseded: Amendment 1]** |
| Back cover, head | Two seats within 40 mm of the cover's upper corners, level with the top guide rail (the top 20 mm of the cover). Their partners sit in a printed keeper pressed into the rail's rear slot (slot 6.0 mm `[verified: lanes/bom/findings/T-0077.md]`). Cover, magnets and keeper together stay between the rail's rear face and the outside: 5.0 mm, 2.0 of it in front of the cover `[derived]`. A local boss up to 2.0 mm proud of the cover's inner face is allowed there and only there |
| Back cover, everywhere else | Nothing proud of the inner face: the mast's cable loop passes 1.0 mm from it `[lanes/demo/findings/T-0081.md]`. Pressed at its middle with 5 N the 3 mm plate gives about 0.6 mm `[derived, simple bending, PLA 3,000 MPa assumed]`; stiffen it on the outside or with a thicker rim, not inward |
| Lid plate | Two seats on the underside within 40 mm of each end of the rail rib, partners in a keeper in the rail's top slot beside the rib |
| Tower lid, cap lid | Two seats each over the outer wall of the segment below; partners in that wall's top edge, clear of the rail's end seat |
| Switch seat **[superseded: Amendment 1]** | Beside one magnet of every cover, on the fixed side: room for a body 30 × 8 × 8 mm `[assumed until elec picks the part]` within 4 mm of the cover's magnet, and a wire path that stays on fixed pieces |
| Not allowed | A magnet or keeper in any face a load passes through: the bin fronts, the clip joints, the rail's end seats, the saddles |

## Nothing carries load through a cover

| Load | Was | Is |
| --- | --- | --- |
| Rear edge of the lids | On the back panels, which stood on each other and the base | **On the top guide rail**, itself seated in the tower and cap (ADR-0016 Amendment 1, T-0121) |
| Top guide rail, and the mast's 1.8 to 2.5 N push on it | Tower and cap | Unchanged |
| Upper bins | The front shelf of the bin below | Unchanged |
| A back cover | The stack below it | Its own weight only, into the base |

The rail, spanning **792 mm between the middles of its seats as drawn** (corrected; was 700), sags 0.04 mm under the
three lids. Something heavy put on top bends it more: 5 kg in the middle of the middle lid, 0.56 mm; **5 kg on its
rear edge, 1.13 mm** (was 0.78), against the 1.9 mm between the beam and the ceiling there. Half that room is used
at 4.2 kg on the rear edge and **all of it at 8.4 kg** (was 12) `[derived; aluminium 69,000 MPa assumed; second
moment 6,531 mm⁴ verified in finding T-0077; span read from cad]`. So the claim is narrower than first written: 5 kg
anywhere on top still clears **[superseded: Amendment 1]**, but only a load in the middle of a lid stays under half the room. With the 40 mm
sockets of ADR-0016 Amendment 2 the span becomes 772 mm and the figures 1.04 mm and 9.1 kg; the script follows
the drawing. The lid plate's own bending between its front and the rail is not calculated here and is `cad`'s to
check (T-0124). The follower (ADR-0016 Amendment 2) lets the rail come down 1.9 mm, the whole of that room, and
rise 1.0 mm without lifting or binding the mast.

**What the magnets pass near** (added by T-0126; `cover_check.py`, last block; all `[derived from assumed]`, field
on the magnet's axis, N48 taken at 1.40 T). The follower's two steel bearings pass about 13 mm under a lid magnet,
through the aluminium rail: 6 mT there and at most 1 mN of pull, against the 1.7 N the follower always carries.
The reach motor's steel body passes about 9 mm from a back cover's head magnet at the top of the lift: 15 mT and at
most 9 mN, a four-hundredth of the motor's weight and nothing against its 0.59 N m. The vacuum sensor sits in the
base with the pump, over 150 mm from any cover magnet, and is not a magnetic part. Two things for T-0124 and
T-0071: keep a lid magnet at least 10 mm from where the lift's home switch meets the ceiling (38 mT at 6 mm), and
check each reed sensor against its neighbours' magnets, not only its own.

**Assembly order.** Unchanged up to the rail: bases, bottom bins, upper bins on the prop, clips, prop out through the
back, top guide rail lowered into its end sockets and onto the follower (ADR-0016 Amendment 2, B3). Then the lids are laid on the rail (they
were "pressed on"; there has been nothing to press since T-0121 removed the snaps), and **the back covers go on last
and no longer have to precede the lids**: no lid groove holds them any more.

## What stands of ADR-0015's unbroken lid

ADR-0015 is Tyler's own direction, so plainly:

- **Stands:** the top has no opening. Cards go in and come out through the front trays only, and "the user does
  not reach inside in normal use" (requirement 5) holds. From outside the machine is still closed boxes, with every
  moving part inside (requirement 1).
- **Stands:** the lid is plates that lift off, as ADR-0016 already had it for adding a bin or a level.
- **Changes:** the plates are held by magnets and are meant to be lifted, where they were lifted only to rebuild the
  wall. And the reason ADR-0015 gave for the unbroken lid, "more bins can stack on it", was already narrowed by
  ADR-0016 Amendment 1: the input/output bin is on the top level.
- **New consequence:** with a lid off anyone can move cards the catalog does not know about. The cover loop below is
  what keeps "quick to open" from making the catalog silently wrong.

## Reaching a jammed card (`JAMMED`: a card lodged in a pocket mouth)

| Option | Works? | Verdict |
| --- | --- | --- |
| **Lid plate off, hand from above** | Top level only: every pocket and tray of that bin in full view | **Chosen for the top level** |
| **Back cover off, hand from behind** | Both levels. A slot 59.2 mm tall over the pocket walls; a rear-row card's edge is 54 mm in, a front-row card's edge 151 mm, the front-row centre 196 mm `[derived]`. A hand is taken as 30 mm thick and 190 mm long `[assumed]` | **Chosen for the bottom level.** The machine has to be turned or pulled forward to get behind it |
| A window or flap in the bin front | No. The lintel that carries the bin above fills the front wall from 4.3 mm above the pocket walls to the top | Rejected: reopens ADR-0016 Amendment 1 |
| Take the upper bin off | Three clips, a prop, and up to 600 cards in it | Rejected |
| The retriever clears it: one press with the cup, pump off, then a touch to see whether the card went down | Unknown; it is contact physics | **Not relied on. Proposed** as a bench step and, if it works, a first try before the prompt |

## Reaching a dropped card (`LOOSE`)

A dropped card ends on top of the pocket walls (reached exactly as a jam), down the corridor in the base's trough,
or at the foot of the tower well. The corridor cannot have a floor, a slope or a catch: the mast fills it.

| Option | Works? | Verdict |
| --- | --- | --- |
| **Back cover off; reach over the base's rear wall into the trough** | The trough is 67 mm deep and one channel from tower to cap; 36 mm under the track rail for a flat hand `[assumed height, T-0067]`. With the motors released the retriever slides along by hand, so it is never in the way, and the tower's foot is reached from the first column's opening | **Chosen** |
| The base's rear wall as a fourth kind of cover | A straight view into the trough | Not now: three more pieces and twelve more magnets, and the back cover loses its fixed seat. The first thing to add if B-002 shows cards go down there often |
| A clean-out slot in the base floor, or a floor sloping to the front | The trough holds the rail, saddles, belt and cable chain, and the front of the base holds the electronics; a card does not slide past them | Rejected |
| The retriever sweeps the card to the well | Nothing on the head reaches the trough, and a card under the rail is out of its sight | Rejected |
| Tower lid off, hand down the well | The beam and head are parked across it and the foot is 270 mm down | Kept for reaching the head and cup, not for cards |

## Power, and what the service is told

**The machine stays plugged in.** It is 24 V inside, with no mains (elec report, decision 2). What must not happen
is a move with a hand inside: at stall the track pulls about 93 N at the belt `[derived; 59 N cm motor verified,
20-tooth pulley assumed]` and the lift presses 139 N at the cup `[ADR-0016 Amendment 1]`. That is a pinch against the
tower or cap wall or under the cup, and a broken shelf.

| Question | Decision | Tag |
| --- | --- | --- |
| Is a missing cover sensed? | **Yes: one loop.** A reed switch beside one magnet of each cover, on the fixed side, closed by that magnet **[superseded: Amendment 1]** (where and what the sensor is: T-0071); all eight in series on one input. Closed = every cover on. A broken wire reads as "open" | [assumed] part and wiring; `elec` chooses |
| The switch | Littelfuse 59140 series flange-mount reed sensor, normally open form. The normally closed sibling 59140-040 is listed at $5.21, 5,280 in stock, operates within 4.4 mm; the normally open part's page could not be opened in this run | Sibling [verified: https://www.digikey.com/en/products/detail/littelfuse-inc/59140-040/412710, 2026-12-05, read from a summary of the page]; **the part itself [assumed]**, `bom` looks it up |
| Free input? | The board lists PA0, PC4 and PA1 spare; the Pi reads the trays on GPIO 17 | `docs/interfaces/ICD-02`, which input is `elec`'s |
| With the loop open | The firmware **starts no move**. The service accepts "done" on a jam or loose-card prompt only with the loop closed | proposed to `fw`, `app` |
| A cover lifted during a move | The move in progress **finishes** (at most about 3.5 s: 649 mm at 200 mm/s `[assumed speed]`), then everything holds. It is not an emergency stop: the firmware's only stop cuts the pump too, and would drop the card being carried and turn a look inside into a loose card | Judgment call; `fw` and `elec` may tighten it |
| A cover lifted when no prompt asked for it | The service pauses the job. When the loop closes it asks whether any card was moved and touches the pockets of the opened column before trusting them | proposed to `app` |
| `JAMMED` | The service parks the retriever in the tower, then names the pocket and the cover to open. Motors stay on and hold | proposed to `app` |
| `LOOSE` | The service parks if it can, then **releases the motors** so the retriever slides by hand. The lift stays where it is on its screw `[assumed; B-002 steps 19 and 20]`. `HOME` follows the prompt, as it already does | proposed to `app`, `fw` |

## Consequences

- **`cad` (T-0124):** three back covers in place of six back panels; the seat at the base's rear wall; magnet seats
  and rail keepers to the envelope above; switch seats; overlapping edges; the lid's rear groove goes. The closure
  check and the 250 mm check still apply. The retriever's sweep must still clear the keepers on the top rail.
- **`mech` (T-0126):** the follower lets the rail move 1 mm vertically; the rail's end seats carry half the lids'
  weight, 2.9 N, plus whatever is put on top; keepers share the rail's top and rear slots with nothing else.
- **`elec`:** one more input and a wire loop past eight switches, three low at the back and five at the top; the
  top run climbs the tower's rear corner and lies in the top rail's rear slot.
- **`fw`:** a `gcode_button` (or the Pi) for the loop; every motion command refuses while it is open; ICD-03.
- **`app`:** the rows of the table above; the two prompts name a cover; `STATE_MACHINE.md` gains "cover opened".
- **`bom`:** two register rows, proposed as S-041 (magnets, one pack) and S-042 (eight reed sensors).
- **`docs`:** the cover steps and the tape trick in the assembly guide; "what to do when the app says a card is
  stuck or loose" in the user guide, with which side to open.
- **`demo` (the blueprint, ADR-0017):** three tall back covers; lids and covers that lift off in the walk-through
  for the jam and loose-card steps; the magnets and switches as drawn parts once cad has them.
- **`sim`:** a cover-loop input in the twin and the simulated controller, so the service's new rows can be tested.
- **`qa`:** a pass mark for a cover (stays on when the machine is carried and tipped 15°; comes off under 15 N).
- **`sys`:** conflict 11 closed; RK-28 retired to "needs the back of the machine"; ICD-01 lists the covers.

## What would make us revisit it

1. Tyler wants the tower's or cap's end wall, or the bin fronts, to come off as well: each carries load today, so
   that is a redesign of what carries the top rail or the upper bins, not a cover.
2. Jams on the bottom level turn out common (B-002, then real use): turning a machine that holds 5.3 kg of cards when full
   `[derived: 2,900 cards at 1.814 g]` each time is not acceptable, and the bottom level needs a front route or a self-clearing head.
3. A pair holds under 0.1 N through the drawn skin, or a lid needs more than 15 N: change the magnet or the skin.
4. The rail's sag under things left on top matters in use: add a printed stile at each bin seam in the back wall.

## Amendment 1 (T-0153, R-20261205-2357-worker, 2026-12-05): the covers as drawn, and one figure for a load on top

Tier: incremental, except the load figure, which Tyler would notice: **2 kg, where this ADR said 5.** **[superseded:
Amendment 2, 0.45 kg]** The decision
itself stands: eight covers, two magnet pairs each, nothing else comes off, no cover carries load, one sensed loop.
`cad` drew the covers in T-0124 and the rail sockets in T-0147; this amendment brings the text to the drawing.
Arithmetic: `python3 lanes/mech/cover_check.py`, which now reads the drawn covers (`cad/parts/bin_shell.py`) and
cad's pull model (`lanes/cad/magnet_pull.py`) and fails if a figure here moves. Nothing is measured.

### The drawn figures

| Item | This ADR said | As drawn | Tag |
| --- | --- | --- | --- |
| Lid plate | 3 mm plate, 198 g | **5 mm plate, 332 g**: a 3 mm plate cannot hold a 3 mm magnet from its hidden face, and sagged about 3 mm per kg | [measured in CAD: finding T-0124]; weight [derived] at 1.24 g/cm³ [assumed] |
| Machine height | 273 mm | **275 mm** | [measured in CAD] `bin_shell.OUTSIDE` |
| Back cover | 161 g | 159 g; tower lid 182 g, cap lid 76 g | [derived] as above |
| Where a rail-side magnet sits | Within 1.0 mm of its partner | In a printed keeper **behind the rail slot's 1.8 mm lips: 2.1 mm between the faces** (12 pairs). Tower and cap lids: on a boss, 1.0 mm (4 pairs). Aluminium does nothing to the field | [measured in CAD: T-0124] |
| Pull of a pair | 2.5 N at 1.0 mm | **2.76 N at 2.1 mm, 5.18 N at 1.0 mm** | **[assumed]**: cad's model, scaled to the seller's 10.1 N at contact [verified: Apex page above, 2026-12-05]. No distance figure is published. **Bench item below** |
| What a back cover asks of its pairs | 0.20 N, held 25 times over | 0.20 N; a quarter of two pairs is 1.38 N: **7 times over**. Fails below 0.10 N a pair | [derived from assumed] |
| Force to take a cover off | Lid plate 7.0 N | **Lid plate 8.8 N** (about 0.9 kg on a scale); tower lid 12.1 N; cap lid 11.1 N; back cover 5.5 N at its head. All under the 15 N mark | [derived from assumed] |
| Seams between back covers | Overlap, do not lock | **Butt joints** with a 0.4 mm slit (0.2 mm at tower and cap). An overlap in depth traps one of two covers that both come off backward. The top edge does overlap: the lid's lip covers the cover's head by 2.5 mm | [measured in CAD: T-0124] |
| Gap, back cover's top to the lid | Not stated | 1.0 mm (`COVER_TOP_GAP`) | [measured in CAD] |
| Cover sensor | A reed switch beside one magnet of each cover, on the fixed side, in a 30 × 8 × 8 mm seat | **Cannot work as written.** With pairs, the fixed-side magnet is always there, so a reed beside it never opens; and no 30 × 8 × 8 mm body fits near a cover's magnet (slots 3.5 mm deep under the lips, 2.0 mm behind the rail). The loop stands; **the sensor, its magnet and its seat are `elec`'s to choose in T-0071**, then `cad` draws the seat. cad's suggestion: a third, sensing magnet in each cover and a small reed or Hall part in a holder in the rail's slot | finding T-0124; out of this task's scope |
| Magnets | 32 of a pack of 50 | Unchanged: 32 drawn | [measured in CAD] `cover_magnets()` |

*T-0505 (2026-12-29): as drawn since the joint frames (T-0251), the heavier lid plate is 316 g and takes 8.6 N; the back cover is 152 g; the
tower lid 180 g, 12.1 N; the cap lid 109 g, 11.4 N `[derived from assumed: lanes/cad/magnet_pull.py]`. Read these for the table's.*

### What may be put on top: 2 kg **[superseded: Amendment 2, 0.45 kg]**

**One figure: 2 kg, anywhere on top, left there for months** `[derived from assumed]` **[superseded: Amendment 2]**. It replaces "5 kg anywhere on
top still clears", which counted only the rail and no lid.

| Where the load stands | What gives | Limit | Stops at |
| --- | --- | --- | --- |
| Centre of a lid, mid-wall | The 5 mm plate sags 0.67 mm per kg between the bin front and the rail (222.5 mm; PLA at 1,500 MPa, half its short-term stiffness, for creep); its rear support comes down with the rail (772 mm between socket centres, 0.209 mm per kg at mid-span, a quarter of it counts here); the rail's seats may print 0.2 mm low; the plate sags 0.12 mm under itself | **2.28 kg** | The plate meets the beam's band, 1.9 mm under it |
| Rear edge of a lid, mid-wall | All of the load goes into the rail; seat drop 0.2 mm; 0.06 mm under the lids alone | **3.52 kg** | The lid lands on the back covers' heads, 1.0 mm under it, and the covers start to carry: the rule "no cover carries load" is what breaks first, not the beam's room |
| Quoted | The smaller, rounded down | **2 kg** **[superseded: Amendment 2, 0.45 kg]** | margin 1.14 at the centre, 1.76 at the rear edge |

**What would break it** `[derived]`: PLA's long-term modulus under 1,315 MPa (1,500 taken); the rail's seats 0.6 mm
low (0.2 taken, B-003); the room over the beam under 1.70 mm (1.9 taken); a lid thinner than drawn. Over the limit
nothing breaks at once: the beam's band rubs the lid at the top level's travel height, the lift stalls or loses
steps, and the next touch reads wrong.

**Is 2 kg enough? A judgment call.** ADR-0015 pictured boxes that stack, and a full 800-count card box weighs about
1.5 kg `[derived: 800 × 1.814 g]`; two of them, or a monitor, are over the figure. It is kept at 2 kg here because
that is the machine as drawn and this task does not redraw. The way to more, and its cost `[derived from assumed]`:

| Lid | Centre limit | Lid weight | To lift | Height |
| --- | --- | --- | --- | --- |
| 5 mm (drawn) | 2.3 kg | 332 g | 8.8 N | 275 mm |
| 6 mm | 3.8 kg | 398 g | 9.4 N | 276 mm |
| **7 mm** | **5.8 kg** | 464 g | 10.1 N | 277 mm |
| 8 mm | 8.0 kg | 531 g | 10.7 N | 278 mm |

Ribs under the lid are not possible (the beam sweeps all of it 1.9 mm below); ribs on top would stop things lying
flat. A thicker lid lifts only the centre limit: **the rear edge stays at 3.5 kg while the rail hangs between the
tower and the cap.** ADR-0027 changes that (below), so the cheap moment to go to 7 mm and a round 5 kg is when `cad`
redraws the lids for ADR-0027 (T-0167): about 130 g more plastic a lid and 2 mm of height.

**What ADR-0027 will change** (decided, not drawn; T-0166 in review, T-0167 draws it). Lids become 196 mm wide, one
per column, between joint frames that hold the rail at every column seam. The rail then spans 216 mm and gives
0.005 mm per kg, so it leaves the sum; a 196 mm lid's centre limit is still 2.28 kg (narrower plate, stiffer
support: they cancel) and **the figure stays 2 kg**. The rear edge is then limited by the joint frame's post, which
T-0166 sizes for 5 kg. "Revisit" item 4 below (a stile at each seam) is what ADR-0027's joint frame is.

### The magnet pull is a bench item

Every force above rests on a modelled pull. **Bench item (proposed to `cad` and `qa` for B-003's next print, nothing
to buy beyond the magnets of S-041):** a magnet-pair coupon: a 2020 offcut, one keeper, one back-cover boss and one
lid seat, two magnets. Hang the boss from a kitchen scale and read the pull at which the pair lets go, five times,
through the rail's lips (2.1 mm) and at 1.0 mm. Pass: at least 0.4 N a pair (four times what a back cover needs) and
no more than 5.8 N a pair at 2.1 mm (a lid plate then still comes off under 15 N). The same coupon tells whether
6.1 × 3.1 mm is the right seat.

### What else stands or moves

- Stands: which pieces are covers; one back cover per column; grooves and edges locate, magnets retain; the reach
  figures; the machine stays plugged in; the loop and what the service does with it; the notes on what the magnets
  pass near.
- "The rail may come down 1.9 mm on the follower" stands, but the lid's 1.0 mm gap over the back covers closes first.
- `ICD-01` still says 273 mm (T-0094).

## Amendment 2 (T-0188, R-20261210-2324-worker, 2026-12-10): the lid stays 5 mm, and what it carries is 0.45 kg

Tier: **headline figure** (Tyler sees what may stand on the machine); the lid's thickness and the machine's height do
not change. Arithmetic: `python3 lanes/mech/cover_check.py`, which takes the figure from `bin_shell.lid_load_kg()`, which
takes it from mech's `lanes/mech/lift_tolerance.py` (ICD-01 section 5's lid row). Nothing is measured.

**What was wrong with 2 kg.** Amendment 1 let a loaded lid sag into the whole 1.9 mm between the beam's band and the lid.
That room is not the lid's alone: the lift sits ±0.5 mm about its calibrated travel height, and both of `HOME`'s
first-approach trips meet a lid on the top level, with 0.9 mm of room at the trip (ICD-01 sections 4 and 5, T-0198).
With that budget a 196 mm lid (ADR-0027) on a rail held at every seam carries, at its middle `[derived from assumed:
lift_tolerance.py, PLA at 1,500 MPa]`:

| Lid | Travel | Home under a lid | Home in the well | Allowed | Lid | To lift | Machine |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **5 mm (drawn, kept)** | 1.30 kg | **0.51 kg** | 0.57 kg | **0.51 kg** | 332 g | 8.8 N | **275 mm** |
| 6 mm | 2.34 | 0.96 | 0.98 | 0.96 | 398 g | 9.4 N | 276 mm |
| 7 mm | 3.80 | 1.60 | 1.56 | 1.56 | 464 g | 10.1 N | 277 mm |
| 8 mm | 5.76 | 2.47 | 2.33 | 2.33 | 531 g | 10.7 N | 278 mm |

**Decision: the lid stays 5 mm and the quoted figure is 0.45 kg, anywhere on top, left there for months**
`[derived from assumed]`, rounded down from 0.51 at a lid's middle and the review's 0.49 anywhere (T-0198). The rear
edge (rail into the back covers' heads) allows 3.5 kg on today's 772 mm span and more once the joint frames hold the
rail at every seam; it is not the limit. **What breaks it:** PLA's long-term modulus under about 1,370 MPa (1,500
taken), or anything in the lift's budget growing by more than **0.016 mm** (the home margin kept at the worst corner
going from 0.10 to 0.116 mm; at 0.12 the lift allows 0.44 kg) `[derived from assumed: cover_check.py, which now
bisects it]`. *Corrected by T-0251: this line said 0.06 mm; review of T-0188 recomputed 0.016 and `cover_check.py`
gives the same and asserts it.*

**T-0251 (the joint frames drawn): the lids are now 195.6 mm wide between frames, 205.8 in the starter's first
column** (from the tower to the first frame), the back covers 195.6 and 205.6. The heavier first-column lid weighs
**316 g and takes 8.6 N to lift** (the table's 332 g and 8.8 N were the 216 mm lid's); an add-on's weighs 300 g
`[measured in CAD: cad/manifest.lock.json, PLA 1.24 g/cm3 assumed]`. The figure stays 0.45 kg: `lift_tolerance.py`
already budgeted a 196 mm lid, and the rail's span is still 772 mm until T-0252 cuts it into pieces on the frames.

**Why 5 mm, a judgment call.** It is the cheapest to reverse: 275 mm is the height in ICD-01, the twin, the blueprint
and the guides, and the lid is 332 g as weighed in every magnet and pull figure. A thicker lid changes all of them for a
figure nobody has asked for yet: the machine is a closed box whose top is a cover that comes off for jams, not a shelf.
0.45 kg is a deck box or a phone, not a full 800-card box (about 1.5 kg) or a monitor. **Should Tyler want things
stacked on top**, 8 mm carries 2 kg for 3 mm of height and about 200 g more plastic a lid: one constant (`LID_T` in
`cad/parts/bin_shell.py`, `LID_T_DRAWN` in `lift_tolerance.py`), and the height in ICD-01, the twin's lid figures and
`cover_check.py`'s two asserts. A lid also carried along its sides by the joint frames' struts would do better than a
one-way plate; it needs a ledge on each strut under the lid's edge and was not drawn.

**What happens over the figure:** nothing breaks at once. The lid sags onto the beam's band at the top level's travel
height, or `HOME`'s first trip under a lid comes too late; the lift stalls or a touch reads wrong. The app's and
guide's wording: "Do not stand anything heavier than about 450 g on top" (`docs`, proposed).
