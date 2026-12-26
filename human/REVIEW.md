# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-25 about 19:30 UTC, R-20261225-1850-synthesizer (12 merges by the reviewer since this morning's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing new needs your hands or a decision.** No gate (G4, G5) and no lane report is waiting for you. The
   bench work you can do with nothing bought is the same four pages (section 4): B-004, B-005, B-003 and B-006
   Part A. One note was added to B-005: a lower shelf piece printed before 2026-12-22 still counts, with
   slightly stricter pass lines.
2. **One of your two times is missed by half a minute in simulation.** You said filing 100 cards in about 30
   minutes is fine (Q-008). On the simulated machine's clock, filing 100 cards onto both levels of a wall 85 %
   full takes **30.4 minutes**; to the top level alone 25, to the bottom level alone 34, into an empty wall
   33. Your number stays the pass mark and nothing was rounded to meet it (C-2055). All of it rests on
   `[assumed]` speeds that the pick-rig bench test measures; taking 25 s off a filing run is proposed for the
   simulation lane, not yet a task. Say so if "about 30" should be read more strictly, or more loosely.
3. **The parts lists changed: fewer sellers and a little cheaper (section 3).** Eight lines moved to a seller
   already in the order, so it has **27 sellers, not 33**, and everything on the page is **$1,501.41** (was
   $1,524.13). Four of the eight are another make of the same part; no line was added or dropped.
   **The design has not reached the point you named** ("fully integration tested and plans finalized"): gate
   G2 is not met and most of the fourteen order-point lines are open. This page will say at the top when all
   fourteen are met.
4. **A new machine no longer moves before a person has checked it (T-0448).** The software installs but does
   not start until you have pressed each of the four switches and seen each axis move 5 mm the right way
   (setup guide steps 4.7 to 4.12). **One call to look at: C-2030,** that small move is the only one that runs
   with a cover open (5 mm at 5 mm/s, low current), because you have to see the axis.
5. **Mended or built in these merges:**
   - **Every stretch of cable is now held** by eight more small cable ties on five printed pieces, and the
     assembly guide ties them; its ban on driving the lift by motor is gone (T-0443, T-0450). On the lift the
     cables rise in front of the small chain, not behind the motor mount as first written (C-2025). **The
     assembly guide's chapters 14 to 22 are now 16 to 24** (two new chapters on the cables).
   - **A card you corrected keeps your answer when the camera misreads it again** (T-0446).
   - **The recognition index refreshes itself on the 5th of each month and publishes only past two quality
     gates (T-0238; C-2048).** The first real run is due on 2027-01-05. A machine takes a new index only when
     its install is told to. Nobody reads a failed scheduled run today; T-0457 (new) makes one visible.
   - The bench pages for the photo station and the pick rig ask for everything the design has left for them,
     each new reading with a pass mark (T-0239). Nothing is measured yet.
6. **Other calls in these merges you may want to know about, each one you can override (section 5):**
   - **Which bought parts need not be drawn before you order (C-2034):** screws, consumables and wire; magnets,
     film, feet and contacts must be drawn. It amends the order-point decision (ADR-0023; section 6).
   - **Four parts are another make (C-2015 to C-2019):** idler bearings with rubber seals where metal shields
     were drawn (same size); T-nuts not sold as V-slot nuts; a Creality matte grey for the photo station in
     place of PolyTerra; a Gates belt. Whether the bearing's flange and the T-nut's seat fit is on the order
     page's re-read list.
   - **Cable ties hold the cables, not printed clips (C-2026).** The guide uses 49 ties; the pack is 100.
   - **A restart may take 30 s on the bench** though the service waits 120 (C-2052); the floor over the track
     motor may rise 15 °C over the room (C-2051).

7. **Your four changes of 2026-12-05.** Your words, recorded by the human-assist session R-20261205-0135 after
   you looked at the demo:

   > "I'm considering things like magnetic covers around the body so the external walls can be quickly removed to get to
   > the bins. Also potentially an lcd attached to the machine that lets you see the catalog, similar to a 3d printer
   > screen. Also connection points between the rails doesn't seem to connect (the top rail visually doesn't do
   > anything). The demo should be as life like representation as possible compared to the real thing"
   >
   > Asked which of the three to take up: "All 3. All components should be a visually similar and functional to real
   > life as possible. This is a integration env that shows the real dimensions of the pieces and the functionality"



   | | What you asked | Where it stands |
   | --- | --- | --- |
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188).** **The sensor that tells the machine a cover is off is drawn: eight reed switches (chosen in T-0178, in the parts list since T-0232), their magnets and the wire's channels (T-0270, merged); it sees a lid lifted 15 mm (T-0283).** The two back sensors' printed clip is drawn (T-0308, merged). The lids are one column wide between joint frames (T-0251). **The demo shows each cover lifting away and going back (T-0152, merged)** |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged) |
   | O-3 | The top rail must do something; the rails must visibly connect | **Drawn and in the demo (T-0147):** a roller on a cap at the mast's top rides the top rail; both rails sit in drop-in sockets. **The track rail is now drawn in per-column pieces (T-0187);** the frames the top rail's pieces sit on are drawn (T-0251, merged); **the top rail is drawn in pieces on those frames (T-0252, merged)**; the assembly guide builds it as drawn (T-0296, merged) |
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. The reach's motor, ball rail, bearings and pulley are real shapes (T-0168). **Every drawn bought part now names its parts-list line (T-0134, merged): 21 of 55 bought parts are real shapes, the rest are still boxes of the right size.** **The lift's screw, coupler and nut and the track's pinion are real shapes now, and the micro-switch follows its datasheet (T-0151, merged): 26 of 56 bought parts are real shapes**. **The camera's flat cable is a drawn part (T-0274, merged)**. **The lift's nut, the wheel plates, the cart bridge and the lift side are drawn as bought and as built (T-0322, T-0319, T-0338, merged)** |

   I read "no rendering software, no physics engine" (ADR-0017) as still standing, and "considering" and
   "potentially" as decided, since you answered "All 3" (C-140). Say so if either is wrong.
8. **Your change of 2026-12-05, later (O-5): the wall grows one 1 × 2 column at a time.** Recorded by human-assist
   R-20261205-1900. Your words:

   > "add a new requirement to the machine to ensure the boxes are modular and new ones can be added to the end. i
   > envision the 2x2 being the smallest configuration (meaning all the components must fit in the base of only the
   > first 2), then the additional 1x2 boxes can be added (meaning the right most boxes today when looking at it could
   > be added). These should connect together such that the rail is automatically extended and contained within the
   > box. this would allow the machine to "grow" in 1x2 sets as needed (this increases capacity with each box). the
   > system should be able to detect how many boxes are connected and utalize the additional storage"

   **Requirements changed** (`docs/REQUIREMENTS.md`): R10 (grows by 1 × 2 columns at the right end; smallest is 2 × 2)
   and R12 (the MVP 3 × 2 is now built as the starter plus one add-on) amended; R15 (all components in the starter's
   base; each column carries its own rail, extended by joining) and R16 (the machine detects the columns and uses
   them) added. **How the design meets it: ADR-0027 (calls C-275 to C-289) and its Amendment 1 (C-331 to C-338).** The track
   motor has a place that fits, and everything the starter must hold is shown to fit in its bases (T-0089, merged;
   C-388 to C-392). The rack is drawn in every base (T-0167) and **the joint between bases is drawn (T-0187: pins, a snap latch, the contact seat, the rail in pieces)**; **the track motor rides the cart on the rack (T-0190, merged)**; **the 82 mm end cap with the rack's last stub is drawn (T-0191, merged)**; **the whole assembly is drawn as a starter, an add-on column and the cap, held by a check (T-0251 to T-0253 and T-0192, merged)**; **the demo opens with a column joining and the machine counting it (T-0171, merged)**; **the order a column goes on is corrected and the joint frame is two prints, so every column goes on alike with one hex key (T-0310, T-0332, merged)**; **the user manual has the chapters (T-0172, merged)**. **A column added mid-collection and a middle column taken off and put back both run end to end in simulation (T-0229, merged).** **The machine detects the columns and uses them in simulation: firmware (T-0169), service (T-0170), the whole suite at two, three and four columns (T-0177); the count now survives every kind of controller restart (T-0235); what stands in the starter's bases is drawn (T-0183).**

9. **Your request of 2026-12-24: a playground, to use the machine before building it.** Recorded and built by
    human-assist R-20261224-1913 (ADR-0030). Your words:

    > "Further improve the demo to offer as-close-as-possible experience to using thre final product. This could be an
    > alternative, interactive mode (possibly selectable via a toggle in the top right?). if the complexity for such a
    > runmode is too high, it could also be it's own playground sub app. When in this mode, you'd be able to use the
    > system as you would in real life. This includes allowing you to select a subset of cards, add them to the feed
    > input, start the storage/sorting, then use a fully working 1:1 interactive app (the same that a user would use in
    > the final product from a remote source) to see the cards entered and return back specific selected cards. The goal
    > is to have a fully virtualized env (beyond the existing integration demo env) provide a e2e experience of having
    > and using such a machine with total flexibility offered by actually using such a system"

    **What there is now:** https://tylergauntlett.github.io/magic-slot/play/ (merged and published),
    behind a Walk-through / Playground switch at the top right of the demo. The machine in it is the repository's
    service on the twin, running in your browser; the app in the phone is new (`software/app/web`, from the wireframes)
    and is the one the Pi now serves at its own address. First steps and what is not real: `demo/play/README.md`.

    **Since then (merged 2026-12-25):** real cards with their pictures (T-0436, ADR-0030 Amendment 1), a machine
    that starts filled with 800 or 2,000 cards (T-0437), Review, corrections and exports in the app (T-0441), and a
    correction that survives a repeated misreading (T-0446). Still to come: a pasted decklist (T-0438), a session
    kept over a reload (T-0439), a power cut and an added column (T-0440). **Calls to look at first: C-1971**
    (Wizards' card pictures on the published page, under their Fan Content notice) **and C-1985** (Review ticks
    nothing by itself).

    **Calls you can override** (all in ADR-0030): its own page, not a mode of the replay; the app polls once a second in
    the playground and reads `/events` on the Pi; real card pictures on the published page, loaded from Scryfall by
    your browser (C-1971); a new machine starts empty with its wall already calibrated (C-1958), so its first job is "Calibrate the
    camera". **Checked in CI, not from the session:** the page's download of Pyodide from its CDN. The session could not reach
    it and ran the page against a local copy of the same release; the `demo` workflow's browser test then ran a whole
    session against the CDN on pull request #539 and passed (run 51658755705).

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. **To use the machine instead of
watching it: https://tylergauntlett.github.io/magic-slot/play/ (section 0, items 2 and 9).** Both are published from
`main` by the `demo` workflow. Its last finished run built and published them at commit d746154b (run 51820674341,
2026-12-25 about 17:50 UTC, green); runs for the three merges after it were under way or queued when this was
written. This run could not open the pages (the session's network refuses the address).

**What changed on the page with these merges:** the Conflicts list is empty and true; every drawn wire and
cable names the parts-list line bought for it; a click on a shaft says which way it turns; the lift's home
switch stands where the CAD has it; the eight new cable ties and the pieces changed for them.

**Where the page is behind the design:**

- The drawn cables pass through four drawn pieces over the cart, and on the lift through the top guide rail
  (T-0444). The wires and tubes on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is as before (T-0413); the spare coil of motor cable has no drawn place (T-0456).
- The printed prop that holds things while a column goes on is not shown (T-0334). The growing wall is shown
  from two columns to three; a four-column replay is proposed, not a task.
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (showing each switch as it really stands is proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug (T-0309, after your B-006), the lens
  joint contacts, pump feet and polarising film (T-0453) are not drawn. About half of the bought parts
  are still plain boxes of the right size.
- The guide pages are not beside the demo yet (T-0303); the guide's new steps ask for pictures nobody has drawn yet (demo, proposed).
- **In the playground:** a decklist cannot be pasted (T-0438); a reload starts
  over (T-0439); writing a card off, photos and the screen's dim time are not served. What is not real is listed
  in `demo/play/README.md`. The page needs Scryfall's picture host and Pyodide's CDN when you open it.

**Collision check:** green with **no** listed conflict. It now fails when any drawn part is left out of it
(T-0222), which found the three tray switches missing; they are in, with no interference. Its tightest pass is
0.2 mm, between the mast's chain and the end cap's top gusset, only with the cart against its hard stop. Wires
and tubes are not in that check; separate checks fail when a drawn part stands in the cables' way over the cart
or on the lift, at every height (T-0443).

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
changed in these merges. No lane has finished its tasks, so none is at "report ready for final review".

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 61 of 73 | Proposed. **Merged: a correction kept when the camera misreads again.** Next: corrections in the long random test (T-0451), four routes the interface names and the service lacks (T-0454). Look first at C-2011 to C-2014 | not yet |
| [bom](../lanes/bom/RECORD.md) | 21 of 23 | Proposed. **Merged: 27 sellers, not 33.** Next: the cover wire, connectors and switch wire (T-0284), thread locker (T-0350). Look first at C-2015 to C-2020 | not yet |
| [cad](../lanes/cad/RECORD.md) | 57 of 63 | Proposed. **Merged: every cable tied down.** Next: the last small bought parts named or drawn (T-0453), a place for the spare motor cable (T-0456). Look first at C-2025, C-2026 | not yet |
| [demo](../lanes/demo/RECORD.md) | 22 of 28 | Proposed. **Merged, two: the page's words follow the parts list; a collision check that leaves no part out.** Next: the drawn cables on the free way (T-0444), a pasted decklist (T-0438) | not yet |
| [docs](../lanes/docs/RECORD.md) | 30 of 35 | Proposed. **Merged, two: the chains laid and every cable tied (new chapters 14 and 15).** Next: both home switches (T-0419, T-0442), the manual's Review and exports (T-0449). Look first at C-2007 to C-2010 | not yet |
| [elec](../lanes/elec/RECORD.md) | 20 of 23 | Proposed. Nothing merged. In review: the station's lights (T-0240). Next: reaching the Pi's plugs (T-0300), a stronger magnet in the cover sums (T-0459, new) | not yet |
| [fw](../lanes/fw/RECORD.md) | 31 of 35 | Proposed. **Merged: motors and switches checked by hand before the first homing.** Next: two sentences of the motion interface (T-0405), the board's firmware as a download (T-0356). Look first at C-2028 to C-2033 | not yet |
| [mech](../lanes/mech/RECORD.md) | 38 of 41 | Proposed. Nothing merged. In review: the tower standing low (T-0247). Next: T-0372, T-0393 | not yet |
| [qa](../lanes/qa/RECORD.md) | 27 of 32 | Proposed. **Merged: pass marks for every new bench reading; filing at 30.4 min stated.** In review: the order point's parts line read as amended (T-0452). Look first at C-2051 to C-2056 | not yet |
| [sim](../lanes/sim/RECORD.md) | 34 of 41 | Proposed. Nothing merged. Next: a stalled track at random (T-0420), a tray pulled under a held card (T-0397) | not yet |
| [sys](../lanes/sys/RECORD.md) | 19 of 22 | Proposed. **Merged: three decisions brought up to what was built; how three order-point lines are read (section 6).** In review: T-0250. Next: a failed scheduled run made visible (T-0457, new), one stale note (T-0458, new). Look first at C-2034 to C-2037 | not yet |
| [vision](../lanes/vision/RECORD.md) | 20 of 23 | Proposed. **Merged, two: a camera scoring job that fails when it should; the index refreshed each month.** Next: the station's offset and the calibration (T-0325). Look first at C-2044 to C-2050 | not yet |

**Gate G2 (the agents' own) is not met (C-2060).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: no test is held back and the collision check lists no conflict and leaves no
part out; what is left is to show every check green at one commit, which is run at the commit that freezes the
documents. On the second: the vision document (ICD-06) is ready; the motion one (ICD-03) is ready but for one
row (T-0405); the mechanical one needs T-0247 (in review) and T-0393; the electrical one T-0240 (in review) and
T-0300; the service's API (ICD-04) has no open decision but four routes to build (T-0454); the catalog's
(ICD-05) is not yet marked by the app lane.

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-25, about 08:30 UTC)**, from `python3 lanes/bom/build_bom.py --changes 208c7eac`
(T-0214; each price read on the new seller's page, links and dates on the order page):

- **Added: none. Dropped: none.**
- **Swapped for another make, four lines:**
  - **S-053**, the reach idlers' bearings: West3D F623-2RS, sold singly, 8 at $0.79; it was VXB's F623ZZ, a
    pack of 10 at $39.99. Same 3 × 10 × 4 mm, rubber seals where the drawing has metal shields (C-2016).
  - **F-001**, M5 T-nuts: KB-3D's roll-in nut for a 6 mm slot, 25 at $0.17; it was Rat Rig's V-slot nut, a
    pack of 25 at $5.24. The page does not name V-slot (C-2017).
  - **S-081**, the photo station's grey filament: Creality CR-PLA Matte Grey at Zoro, $31.69; it was
    Polymaker PolyTerra Fossil Gray at U.S. Plastic, $21.94 plus a parcel (C-2018).
  - **S-070**, the reach belt: Gates LL-2GT-6 RF at West3D, 5 m as 50 × $0.49; it was goBILDA's at ServoCity,
    $14.99.
- **Same part, another seller, four lines:** S-057, the regulator, Jameco $20.50 (was TRC Electronics $26.27;
  C-2015); S-079, Adafruit $14.95 (was Jameco $19.55); S-043, the screen, Adafruit $58.00 (was PiShop.us
  $54.95; C-2019); S-009, Mouser at the same price (was DFRobot).
- Six sellers leave the order (33 to 27). The rails stay hand cut. Seven sellers' free-shipping lines are on
  the order page.

**Queued, and each may add or change a line before the order:**

- A 2-pin plug lead for each column's sensor wires (Molex 2181130204, one a column, three in the first build;
  its US price is not read yet), the cover loop's wire lengths and tape, **nine** 3 m pieces of switch wire
  (the register has seven) and four packs of lever connectors instead of three (all T-0284).
- Thread locker for the joints that take a drop, the beam's two screws, washers and nuts in the register's
  texts, and the lift screw's row, which still says 182 mm where the design cuts it to 175 (T-0350, T-0284).
- The pump's seat (T-0413), if it needs something bought. The cables are held by ties already on the list
  (the guide uses 49 where the register counts 28; one pack of 100 serves; T-0284 corrects the count).
- The magnets may move to a seller already in the order if a stronger grade passes the cover sums (T-0459).

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,365.87 | **$1,347.75**, all in O-003 |
| Only if you do not own one | $16.56 | $16.56 |
| Optional lines | $141.70 | **$137.10** |
| Everything on the page | $1,524.13 for 101 lines | **$1,501.41 for 101 lines**, before shipping (about $250 `[assumed: $10 a paid parcel]`, 27 sellers, 2 of them free; it was about $310 for 33) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,310.84 for 89 lines | $1,292.72 for 89 lines; 3 decided lines unpriced, so not yet a total |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 54 lines, $987.19 | **58 lines, $1,082.09** (the mast's cable loop and the track motor's heat are tried on the bench now, T-0239; C-2056) |
| One more column, as a kit | $62.96; $95.94 alone | not recomputed this run (the T-nut's price moved by cents); the plug lead is not in it yet |

**How sure the prices are.** The eight moved lines were read at their new sellers by their task; S-081's Zoro
page keeps its read of 2026-12-11. The oldest read (2026-12-04) passes 30 days on 2027-01-03, nine days from
now; from then every line older than 30 days is re-read before ordering. On the order page's "Re-read before
ordering" list: the reed sensor's US price, Mouser's price for the regulator, the idler bearing's flange and
whether the T-nut seats in V-slot. Many prices rest on one session's read, because those sellers' pages refuse
the automatic reader. The wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974).

**Decided and still unpriced, three lines** (the page lists them under "Not priced yet"): the cord grommet; PLA
filament other than the grey (about 3 kg at the assumed fill, under 9 kg if printed solid; $22.99 a kilo read);
one spool of PETG. Tools the guides ask you to own, not lines: a soldering iron, a multimeter, feeler gauges
(0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including 1.5 mm, calipers; the order
page's tool list is generated from the guide.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. `python3 meta/order_point.py` on this run's tree: **1 met, 6 not met, 7 it leaves to a person
or to the hand-started job** (the same counts as the last update; three of the open lines moved closer, below).
The hand-started job has run once on `main` (T-0225: run 48686220295 at commit bb880b3) and not since. It
reports; it declares nothing. How three of the lines are read is now written down (ADR-0023 Amendment 1; section 6).

| | Line | Script | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: the whole-process run holds no test back; two of six interface documents are marked ready, two more have their last tasks in review (section 2) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | met at commit bb880b3 in the recorded run (T-0225); run again at the commit that is declared |
| OP-3 | No part is a box | by hand | not met. Drawn since the last update: what holds the cables. Not drawn: the pump's seat (T-0413), the spare motor cable's place (T-0456), the channels and plug pockets in the bases (T-0309), the joint contacts, pump feet and polarising film (T-0453) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model; eight rows still need their parts-list line named or a drawing (T-0453) |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo; the travel height is now worked out in one place (T-0197) |
| OP-6 | The full collision check, bought parts included | not met | **nothing is left against it in the check itself (T-0222):** no accepted conflict, no part left out, and its report carries the four counts this line reads. The script judges it from the hand-started job's output at the declared commit |
| OP-7 | The demo shows everything you asked for | not met | the script reads one note in the sys report that names a task since finished (T-0458 settles it); the playground's remaining follow-ups are tasks (section 0, item 9) |
| OP-8 | One priced parts list, read within 30 days | not met | 3 lines unpriced; the plug lead is not on the list yet (T-0284). Screws, consumables and wire no longer have to be drawn (C-2034), the script is being brought to that reading (T-0452, in review), and eight rows wait for cad (T-0453) |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder |
| OP-10 | Firmware and Pi software at draft in the release folder | by hand | rests on the install checks being green at the declared commit. The check by hand before a first homing is built (T-0448). The board's firmware has no download address (T-0356) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: both cable chains, every cable tie, the check of motors and switches. Not written or behind an open mark: both home switches (T-0419, T-0442), the air tubes (T-0414), the wires' way through the bases (T-0309), the spare motor cable (T-0456), an added column on the table (T-0363), the manual's Review and exports (T-0449). No cold read by a second reader (T-0355) |
| OP-12 | The bench tests can start the day parts arrive | by hand | **both pages are up to date with the design and every reading has a pass mark (T-0239).** Left: their six scripts have run only against stand-ins, not on a Pi; the lift rig needs two seats from cad and a config file from fw (until then its steps say what to clamp) |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Both bases from one build of the files, no
  supports.** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2), nothing bought: one
  `bin_base_board` and one `bin_base` (the machine's columns 1 and 2; stock 0.20 mm PLA, no brim; up to about
  1 kg for the pair if printed solid and 11 to 19 hours a base `[assumed]`, not sliced; both are kept if they
  pass). The board base changed on 2026-12-24 (T-0412: two floor holes moved for the tray's screws); the page says a
  pair printed before still serves the test. If you print now, take both files from the same run of the
  `cad` workflow's `print-files` artifact, dated after 2026-12-24. Then join them and read, with
  calipers over two filament rods: the leaf's height, the gap between the bases (pass at 0.30 mm or less), the
  tooth spacing across the seam (±0.10 mm), the step across the seam (0.20 mm or less) and 20 latch cycles
  `[pass marks computed from assumed]`; about 2 hours. You need calipers with a depth rod, a 2 mm hex key, a
  sheet of paper, a book or block at least 15 mm thick and a strap or belt of at least 1.5 m. Part B (with
  parts from the order) prints the end cap's base. More steps are being added to Parts B and C (the sensor
  clip, the rail's snap; T-0331); Part A will not change.
- **B-005 — the shelf joint:** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. A lower piece printed before 2026-12-22 has no slot for the cover's hook and still
  counts: do not print it again; the page gives its slightly stricter pass lines (T-0239).
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print, then measure): `human/bench/B-003-tolerance-coupon.md`. Nine files
  (T-0312): seven as before and two small ladders, one for bridges and one for overhangs. If the slicer says
  over two hours, step 3 says what to leave off.

**Also possible any time, at a computer:** save a deck from the playground as a Moxfield CSV and try to import it
at Moxfield; that it is accepted is `[assumed]` (T-0441). Tell any chat what happened.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

**Do not print yet:** the block that carries the reach and the lift nut (P-028): the nut it grips is measured
with calipers first, and the nut comes with the order (B-002). Five pieces changed on 2026-12-25 for the cable
ties (P-028, P-029, P-034, P-035 and the track motor mount, T-0443): print them only from files made after that.
The cart bridge (P-030) is printed after B-002 step 45 reads the bought plate. The input/output bin: only from
files made after 2026-12-24. The tower's base carries the X home switch's stem and the cord's slot; no bench
page prints it.

After you order: **B-001** (recognition; three prints, the frame from files made after 2026-12-22) and **B-002**
(pick rig, both stages). Neither page has a verdict. **Both were brought up to the design on 2026-12-25
(T-0239): a copy printed before that is stale.** B-002 now has steps 49 to 55: among them the mast's cable
loop, the track motor's heat under the floor, how long a restart takes, and "Stop now" with a card held (by
hand on the rig; the app's button waits for the first build). Its step 49 stands before the root block is
printed. On the lift rig the cables are laid in front of the chain. Stage 1 also needs five small printed parts
(T-0060) and assumes a soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board, a
kitchen scale and a scale that reads to 5 kg. Proposed and not yet written: a bench page for the first build (qa).

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2007 to C-2061 are the newest (the reviewer's 12 merges and this run's two); start with C-2055 (filing at 30.4 minutes against your 30), C-2030 (the one move with a cover open), C-2034 (which bought parts need not be drawn before the order), C-2016 to C-2018 (three parts of another make), C-2025 and C-2026 (where the lift's cables rise; ties, not clips), C-2048 (the index publishes by itself each month) and C-2060 (gate G2 not ticked).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2062** | How much slack the X home pair's drawn part gets (T-0240) | A third of the routing spread, as the drawn ways over the cart have: the pair is pressed into a groove, so it cannot wander; the cut stays 1,450 mm | The whole spread, which asks for 1,500 mm: two of those use up a 3 m piece with nothing to spare | One line in `cable_runs.py`, two rows of the guide |
| **C-2063** | The length of the air tube (T-0240) | 2.0 m, from the way as drawn (1,950 mm) | ADR-0027's 2,022 mm, from before the loops were drawn | None: the roll is 100 ft |
| **C-2064** | What the moving signal wire must be (T-0240) | Strands of 0.1 mm or thinner, a limit I set from the strain at the tightest loop | Only "high-flex", which nobody can check | A sentence in ICD-02 |
| **C-2065** | The lift motor's socket name (T-0240) | Keep the label `W04 ZAM` and say beside it that the board prints `ZM` | Rename the label everywhere to `ZM`: clearer, but it touches the guide, the setup guide, the firmware's check and two scripts | A search and replace across five files |
| **C-2066** | How the home lever gets past a tower lid that stands lower or higher than the first lid (T-0247) | Deeper lead-ins (2.5 mm) on those two edges | Tie the tower's top to column 0, or shim the tower at assembly | Two edges in cad; nothing is printed yet |
| **C-2067** | What to do when a level needs more than +0.9 mm of offset (T-0247) | Leave `dz_max` at 0.9 and take the rest from the room under a held card (0.07 mm left at worst) | Raise `dz_max` (at most 0.07 of room), or make 2.0 mm of card clearance 2.5, which moves the level pitch | One constant for the first; a new bin height for the second |
| **C-2068** | Which lift error that sum uses (T-0247) | The drive's own terms added up (0.37 mm) | The whole ±0.5 mm allowed, which misses by 0.06 | One word in `lift_tolerance.py`; the row would then fail |
| **C-2069** | A bin whose pockets end past 3.0 mm in the worst case (T-0247) | Accept that the calibration stops and names it; reseat the bin | Tighter tongues, or a pair at the rear to hold the turn | A cad change to every bin and base |
| **C-2070** | Does `board` keep installing PyYAML from PyPI? (T-0250) | Keep it: `demo` also needs PyPI on every pull request, so a PyPI outage stops merges either way | A hand-written reader of the workflow files | Replace one function, `load()` |
| **C-2071** | Which checks to recommend as required on `main` (T-0250) | `board` and `release checks` first, `demo` last, no path-filtered one | Make every check start on every pull request and require them all: hours of runs for each one | A repository setting (Tyler's) |
| **C-2072** | F-strings outside a glob (T-0250) | Leave them unseen and say so; the four there are were read by hand | Read `{…}` as "anything": 24 reports for one real gap, each needing an exception | A few lines in `_chain()` |
| **C-2073** | What counts as human input (T-0250) | Every commit to `human/` but the three kinds of agent merge | Hide all merged pull requests, as before | One pattern in `bookkeep.py` |
| **C-2074** | A row number written on a part but outside its `model` block (T-0452) | Does not count, as the amendment says; cad moves it (five parts have one, some with a remark in it) | Accept it too, which would close S-042 today | One condition in `manifest_rows` |
| **C-2075** | A broken `demo/components.json` when cad's manifest was not given either (T-0452) | OP-8 says not met | Leave it at "by hand" until the manifest is there | One line |
| **C-2076** | Whether polyimide tape is bought or taken as owned (T-0284) | A row, $9.99: the guide uses it in over 20 steps, and ICD-02 needs it thin (two turns in a 1.5 mm groove) | Ask you to own it | Drop one line |
| **C-2077** | Which tape (T-0284) | SparkFun PRT-25578, 12.7 mm wide, a seller already in the order whose cart ships free | Adafruit 3057, $4.95, once it is in stock again; Bertech at Zoro, $21.19, the only one with its thickness and silicone adhesive stated | One line |
| **C-2078** | Plug leads bought (T-0284) | Four, one spare, which is also the first added column's | Three, $3.18 less, and a second parcel if one is cut wrong | A quantity |
| **C-2079** | The plug lead's price, whose own US page could not be opened (T-0284) | $3.18 as DigiKey's US site lists it on a sister part's page, flagged "re-read before ordering" | Leave the line unpriced, which keeps the order point's OP-8 open | One number |
| **C-2080** | Signal wire with no strand count on its page (T-0284) | Keep S-068 and count on arrival: $13.05 at risk | Look for a maker that states 26 strands or more, at 1.51 mm or less over the insulation | One line; the chain's fill is computed for 1.51 mm |
| **C-2081** | How the control board is reached once the machine is closed (T-0300) | Not by hand: everything it needs is done on the open bases, and a loose cable later means opening column 2 with one hex key | A hatch in the board base's front wall, held by magnets: quick to open, but a seam in the front, one more cover sensor or a cover the machine does not watch, and a new printed piece | One changed base and one new piece; nothing else moves |
| **C-2082** | How the lift stop is set by someone who cannot hear the switch (T-0300) | By fingertip, or later with the Pi's screen text | A test point for a meter: two more joins in the lift's wire | Two lever connectors and one guide step |
| **C-2083** | ICD-02 marked ready to freeze (T-0300) | Now, with values and undrawn channels (T-0309) still open | Wait for T-0309, which waits for a bench print | None: the mark is taken off in one line |
| **C-2084** | How long Stop now is held (T-0302) | 1 s, as drawn and built | 0.5 s, quicker in a hurry but easier to set off by a brush | One number in ICD-04, one timer and label in `app.js` |
| **C-2085** | What a person does when `recovery_failed` keeps coming back (T-0302) | Stop now, then carry on; turning the machine off and on only if that fails | Straight to pulling both plugs: one rule fewer, but it risks the Pi's memory card and takes longer | Two texts and one ICD-04 row |
| **C-2086** | When the app says so (T-0302) | Always, as "if this comes back" | Only from the second time, which needs the service to count | A field in ICD-04 and a counter |
| **C-2087** | How the stop's tab takes the tower at its highest (T-0460) | A deeper lead-in (1.85 mm), its plate 2.0 and the lid's recess 2.4 | Leave 1.5 mm and accept a catch when every term is at its worst | Two small prints, before anything is printed |
| **C-2088** | The stop's slots end 0.16 mm short in that same worst case (T-0460) | Keep 1.5 mm and tell the builder to hold it down at the end | 1.7 mm slots: a deeper lead-in again, a thicker plate, a narrower flat under the lever | One constant and the same two prints |
| **C-2089** | The lever rising up to 1.15 mm between the two 2.5 mm lead-ins (T-0460) | Keep mech's 2.5 mm on both edges | 2.0 on the lid and 1.6 on the tower's (rise 0.45 mm), with 0.04 and 0.1 mm to spare | One constant split in two |
| **C-2090** | Where a red scheduled run shows up (T-0457) | A line of `lock.py capacity`, which every session already runs | A GitHub issue opened by each workflow | One function; an issue would also need a write token in each workflow |
| **C-2091** | Who acts on it (T-0457) | The synthesizer only; workers and reviewers copy the line into their run log | Whoever sees it first | A sentence in the protocol. Two sessions at once could then make the same task |
| **C-2092** | The 60-day switch-off (T-0457) | Do nothing now; a switched-off schedule gets its own line | A monthly keep-alive commit | One small workflow. It would keep a finished project running for ever |
| **C-2093** | The first monthly run (T-0457) | A one-time sentence in the synthesizer's step 9 | A task now, which a worker would pick up before 5 January | Delete the sentence |
| **C-2094** | Where the new steps stand (T-0461) | Two chapters right after the first power, so sixteen chapters change number | Just before the bins go on (chapter 16): fewer numbers move, but the cables and the chain then lie round the board | A renumbering by script |
| **C-2095** | `SETUP.md`'s numbers (T-0461) | Chapters 3 to 8 keep theirs; chapter 1 becomes a list of what is done, chapter 2 two steps | Renumber from 1: tidier, but the programs on the Pi print these step numbers | One script and about ten files |
| **C-2096** | When the board has another release's firmware (T-0461) | Another microSD card, so the Pi's own card stays as it is | Reuse the Pi's card: nothing to find, but the whole setup is done again | A paragraph |
| **C-2097** | What holds the USB plugs (T-0461) | Tape | A printed clip or a tie at each plug (T-0300's proposal to cad): firmer, one more piece | One step |
| **C-2098** | Which guide the site shows (T-0303) | The newest `main`, drafts included, with their status lines | The last released archive, or nothing until the guides are Released | A few lines in `demo.yml` |
| **C-2099** | Where a guide failure stops the site (T-0303) | In `build`, so the demo is not published either until the guide is right | A separate job that leaves the guide out and publishes the demo alone | Move one step |
| **C-2100** | A way back from the guide to the demo (T-0303) | None: the same page is read on the Pi with no internet, where the demo is not | A build option that adds the link on the site only | One option in `build_guide.py` |
| **C-2101** | How the switch gets a ceiling at the first pocket column (T-0464) | A 3.2 mm strip of floor across the photo station's opening | A second switch, or giving up the storage pocket beside the camera | One print, the input/output bin |
| **C-2102** | The cart stopped half out of the tower (T-0464) | Accept it: a gentle push, a failed `HOME`, and the person slides the cart in by hand | An automatic low-force move into the tower, in the macro | A few macro lines and their tests; no part changes |
| **C-2103** | The bin seams (T-0464) | Shallower lead-ins on every bin edge but the one at the tower | Leave them, since only a stop in mid-travel meets them | One constant, before anything is printed |
| **C-2104** | Four task files written although most lanes have enough waiting (T-0464) | Wrote them, because the task asked for them | Leave them as proposals for the synthesizer | None |
| **C-2105** | Whether gate G2 can be ticked (2026-12-26) (synthesizer) (synthesizer) | No. Criterion 1 is as before: shown at the freezing commit by the order point workflow. Criterion 2: ICD-06 and ICD-02 are marked ready (ICD-02 since T-0300, C-2083); ICD-03 is ready but not frozen before T-0405 and T-0465; ICD-01 waits on T-0393 and T-0465 (the machine as drawn drives the lift into a bin at one place, T-0464); ICD-04 on T-0454 and T-0463; ICD-05 is not marked by app | Freeze the four that are ready now; the protocol freezes all six in one commit, and ICD-01 would freeze a known fault | None: the gate is ticked when the criteria hold |
| **C-2106** | Which follow-ups of the 12 notes become tasks (synthesizer) (synthesizer) | Three. T-0469 (bom, P2): price the three decided lines with no price, the last thing bom owes OP-8, with F-002 and the plug lead's own page. T-0470 (sys, P3): the architecture's parts figures (89 rows, an older total) and the lock sweep's stated period. T-0471 (qa, P2): the bench mark for a hanging card passes 1.5 mm where the mechanical budget leaves 1.07. T-0453 (cad) raised to P2. The other proposals stay in the lanes' inboxes: a first-build bench page (qa holds four), the demo's pictures job that times out, firmware over USB (fw holds five) | Make every proposal a task: lanes that hold four or more would be flooded | None: a proposal can become a task in any later run |
| **C-2107** | Whether ICD-03's ready mark stands after ADR-0020 Amendment 1 (T-0464) (synthesizer) (synthesizer) | It stands: sections 1 and 4 changed in words, no command or value. But the document is not frozen before T-0405 and T-0465, so that it states one behaviour of HOME and not today's and tomorrow's side by side; if T-0466 finds the 22 s of pushing wrong, the figure is the ADR's, not the document's | Take the mark off until T-0465 merges: one more line for fw to put back, and nothing reads the mark before G2 | One line in the document and in docs/interfaces/README.md |

<!-- calls:previous -->
The run before: C-2007 to C-2061, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed since the last update.** (The architecture's
cost and depth were restated this morning, T-0200: about $1,311 then, 271 mm deep at the tower; C-1998 to C-2000.)

Decisions and interfaces that changed since the last update (all six interface documents are still Draft):

- **ADR-0023 Amendment 1 (sys), the order point:** how three of its lines are read. OP-6 names what the
  collision check must report. **OP-8 no longer asks that every screw, glue and wire is drawn (C-2034)**; ten
  parts that must be drawn or named were left, eight of them still open (T-0453). OP-10 names the two install
  checks. Nothing that must be true before you order changed.
- **ADR-0025 decision 4 (sys):** the machine's screen has the app's own keyboard and two stops ("Stop after
  this card", and "Stop now", held for one second). **ADR-0008 Amendment 1:** brought up to the code; no
  decision changed. **ADR-0016:** one sentence on where the lift's cables rise (T-0443).
- **ICD-02 (electrical):** section 4 writes down the cables' way on the lift for the first time, in front of
  the mast chain, and the eight ties (T-0443). **ICD-01 (mechanical):** unchanged; what rides the lift now
  reaches 74 mm on the cap side, to be written in by T-0247.
- **ICD-03 (motion):** `CHECK_MOTOR`, a move outside the fourteen commands that the service never sends, and
  the one exception to "no move with a cover open" (T-0448; C-2030).
- **ICD-05 (catalog):** sections 3.3 to 3.5, how a corrected card is recognised again (T-0446); no table
  changed, old catalogs open. **ICD-06 (vision):** section 5, the monthly refresh as built and the file that
  says the motors were checked. **ICD-04 (service):** no open decision left; four routes to build (T-0454).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
