# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-31, night (UTC), R-20261231-0405-synthesizer (12 merges by the reviewer since the last page, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** No lane report is newly ready for a
   final read (bom's, `lanes/bom/RECORD.md`, can be read as it stands). **Bench work with nothing to buy
   (section 4): B-006 Part A, B-004, B-005 and B-003.** None of them holds the design.
2. **One thing to tell us if it applies: the air valve's seller (AHE) does not ship to California and
   takes no returns** (T-0534). If that is where you are, say so in any chat and another seller is found.
3. **Put right since the last page (2026-12-30, evening UTC):**
   - **The wire channels in all five bases and the pocket for each column's plug are drawn** (T-0309), on
     assumed sizes that B-006 confirms, and **both guides now lay the cover sensors' wires and the plug as
     drawn** (T-0573). That was the last piece of the machine still to draw before the order, apart from
     the pump's seat, which follows the order by decision.
   - **The 10 kΩ resistor for the pump's speed wire is on the list** (T-0565; section 3).
   - **The app:** the calibration's time is right wherever you read it (up to 30 minutes for the whole
     wall; T-0523); the tower's screen goes back to Home after two minutes without a touch (T-0530); a
     card the camera could not read at a pocket check keeps its own row when only one card can be it,
     instead of becoming a missing card and a stranger (T-0532).
   - **The README's pictures no longer fail on a slow screenshot** (T-0526): nine runs in a row green.
   - **Bench pages:** B-002's test pocket is drawn (T-0528) and its touch on a slope uses it (T-0527); how
     often the machine must check its cart is asked in B-002 step 58 and B-007 step 4.3 (T-0525); the
     tower's screen is in B-007 and B-001 (T-0529); a check holds the calibration figures the bench pages
     quote to their source (T-0531).
4. **Found in these merges and not yet put right:**
   - **The cover sensors' thin wire (28 AWG), folded once as decided, is under what the lever connector
     takes** (T-0581, being worked on); it edits one guide step.
   - B-006's page still describes the plug's pocket as it was before it was drawn (T-0574).
   - The tower's browser asks `www.google.com` twice when it starts (T-0575).
   - The bench rig for B-002: the handle that stops the plunger (T-0568), the lip inserts (T-0579), the
     bracket and column (T-0580) are not drawn; the shuttle has no task yet.
   - From earlier pages: the pump's speed wire is left to B-002 step 3; the rack's teeth at a stiff jam are
     accepted until B-006 step 4.12, and T-0561 rounds their roots before the bases are printed; the cup's
     fitting and the tee are drawn as the oval type where the order buys the round one (T-0563); the
     tubes beyond the tee (T-0414, after B-002); the pump's own drawing (T-0566); the wire labels on thin
     cables (T-0551); cards refused at the camera's calibration (T-0548); the camera's settings over a
     restart (T-0547); the bench pages outside the release folder (T-0550); the browser's 510 MB on a 2 GB
     Pi (T-0544; the order buys 4 GB); the pinned card data, first index on 2027-01-05 (T-0538, in
     review); the track chain's 1.1 mm to spare at four columns; pulling its plug is still the only way to
     turn the Pi off.
5. **The parts lists changed by one line and one quantity (section 3): 20 resistors of 10 kΩ were added
   (S-091, $1.50) and the three-way lever connectors are four instead of three (S-060, +$0.57).** Nothing
   dropped or swapped. Everything on the page is now **$1,780.78** for 109 lines at 32 sellers (was
   $1,778.71 for 108).
   **The design has not reached the point you named** ("fully integration tested and plans finalized"),
   **and it is closer.** The last full reading (commit d5792308) had every automatic check green and 11 of
   the fourteen order-point lines met. Closed since: the resistor's row and the bases' wire channels.
   What still stands between here and the order: the rack's rounded roots (T-0561) and the tee (T-0558),
   then the slicer's figures (T-0572); the round fitting and tee on the page (T-0563); the guides' last
   edits (T-0581, T-0542, T-0549 to T-0551); one cold read of the three guides (T-0570); the guide pages
   pinned for the Pi (T-0571); and the list of what stays unproven. This page will say at the top when
   all fourteen are met.
6. **Calls you may want to look at first (`human/calls/CALLS.md`; section 5 lists only the newest):**
   **C-2603 (an unread card is taken to be the pocket's one missing card, by its place)**; C-2607 to
   C-2609 (which resistors, a fourth connector, how they are counted); C-2610 to C-2613 (how the sensor
   wires cross the bases with the electronics); **C-2614 (this run: the slicer's figures before the order
   do not wait for the bench rig's prints)** and C-2615 (gate G3 and what holds it). **From the last
   page:** C-2571 (the wire channels did not wait for your B-006 Part A); the rack's teeth accepted until
   the bench (T-0515's calls); the pump's speed wire left to the bench (T-0556's); the plunger's stop on
   the carriage (T-0557's).
   **Still standing:** ADR-0002 Amendment 1 (the pump and the valve); C-2471 (card data only with a
   release); C-2400 (the track motor's shaft over its sheet at a jam, accepted); C-2415 to C-2417 (how
   often the machine checks its cart); C-2421 (a written-off card cannot be brought back in the app);
   C-2344 (gate G2); C-2340 (the back cover for a dropped card); 0.8 mm at the
   calibration's last reading (C-2293); photos are in the first machine (C-2272); the machine tidies by
   itself after a minute (C-2234 to C-2238); the pump does not stop by itself when the control board loses
   its USB link (C-2226); a power cut with the cart half out of the tower on the bottom level ends in an
   error and a move by hand (C-2102); every printed part black (C-2142); the control board cannot be reached
   by hand once the machine is closed (C-2081); the pump's seat is drawn after the order (C-2205); thin
   margins where the tower meets the first column (0.03 to 0.12 mm, B-003 measures); C-2356 (N48 stays);
   C-2365 (the print files come from the check's artifact, which needs a GitHub login); the three guides in a
   browser: https://tylergauntlett.github.io/magic-slot/guide/ (drafts, C-2098); one setting only you can
   change (C-212): require a pull request on `main`.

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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188).** **The sensor that tells the machine a cover is off is drawn: eight reed switches (chosen in T-0178, in the parts list since T-0232), their magnets and the wire's channels (T-0270, merged; through all five bases since T-0309, 2026-12-30); it sees a lid lifted 15 mm (T-0283).** The two back sensors' printed clip is drawn (T-0308, merged). The lids are one column wide between joint frames (T-0251). **The demo shows each cover lifting away and going back (T-0152, merged)**. The snaps that hold the rails are redrawn so they bend without breaking (T-0333, merged 2026-12-26) |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged). **It goes back to Home after two minutes without a touch (T-0530, merged 2026-12-30)** |
   | O-3 | The top rail must do something; the rails must visibly connect | **Drawn and in the demo (T-0147):** a roller on a cap at the mast's top rides the top rail; both rails sit in drop-in sockets. **The track rail is now drawn in per-column pieces (T-0187);** the frames the top rail's pieces sit on are drawn (T-0251, merged); **the top rail is drawn in pieces on those frames (T-0252, merged)**; the assembly guide builds it as drawn (T-0296, merged) |
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. The reach's motor, ball rail, bearings and pulley are real shapes (T-0168). **Every drawn bought part now names its parts-list line (T-0134, merged): 21 of 55 bought parts are real shapes, the rest are still boxes of the right size.** **The lift's screw, coupler and nut and the track's pinion are real shapes now, and the micro-switch follows its datasheet (T-0151, merged): 26 of 56 bought parts are real shapes**. **The camera's flat cable is a drawn part (T-0274, merged)**. **The lift's nut, the wheel plates, the cart bridge and the lift side are drawn as bought and as built (T-0322, T-0319, T-0338, merged)**. **Counted on 2026-12-29 (T-0504): 13 of the 55 bought parts were still boxes. T-0535 and T-0536 (merged 2026-12-30) drew them: all 55 are real shapes, and the collision check uses them (T-0554)** |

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
   C-388 to C-392). The rack is drawn in every base (T-0167) and **the joint between bases is drawn (T-0187: pins, a snap latch, the contact seat, the rail in pieces)**; **the track motor rides the cart on the rack (T-0190, merged)**; **the 82 mm end cap with the rack's last stub is drawn (T-0191, merged)**; **the whole assembly is drawn as a starter, an add-on column and the cap, held by a check (T-0251 to T-0253 and T-0192, merged)**; **the demo opens with a column joining and the machine counting it (T-0171, merged)**; **the order a column goes on is corrected and the joint frame is two prints, so every column goes on alike with one hex key (T-0310, T-0332, merged)**; **the user manual has the chapters (T-0172, merged), and since 2026-12-27 three more on making up an added column on the table (T-0363)**. **The app starts "Add a column" and "Empty a column" since 2026-12-27 (More › Columns, T-0479).** **A column added mid-collection and a middle column taken off and put back both run end to end in simulation (T-0229, merged).** **The machine detects the columns and uses them in simulation: firmware (T-0169), service (T-0170), the whole suite at two, three and four columns (T-0177); the count now survives every kind of controller restart (T-0235); what stands in the starter's bases is drawn (T-0183).**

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
    correction that survives a repeated misreading (T-0446). **Merged 2026-12-27 and 28:** a pasted
    decklist (T-0438) and a machine kept over a reload (T-0439). **Merged 2026-12-28:** a plug to pull, a column added through the app's own job, a choice of fault rates (T-0440). Nothing is left of your list. **Merged 2026-12-29:** a column taken off again and put back (T-0501), which was proposed beyond your list. **Calls to look at first: C-1971**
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
watching it: https://tylergauntlett.github.io/magic-slot/play/ (section 0, item 9).** Both are published from
`main` by the `demo` workflow. Its newest green run built and published them at commit caa7b664 (run 52885894247,
2026-12-31); the runs for the two newest commits were still going when this page was written. The README's
pictures have rendered in every run since T-0526 merged.
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the pages with these merges:** the five bases show their wire channels and the joint frame's foot its
pocket for the plug; the app in the playground gives the calibration's new times and Review knows a card the camera could not read.

**Where the page is behind the design:**

- The drawn cables follow the ways kept clear for them (T-0444), but the feed from the board to the track's
  loop is placed by judgement and where the motors' connectors sit is assumed. The wires and tubes
  on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured (T-0413). The cup's fitting and the tee are
  the oval type where the order buys the round one (T-0563); the regulator's wires are drawn to the wrong
  ends (T-0560); the tubes beyond the tee turn in corners, and no check sees a tube through a print (T-0564).
- The growing wall is shown from two columns to three; a fourth column is not drawn (proposed, not a task).
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates' six edge slots are not drawn.
- The guides' new chapters and the new wire steps ask for pictures nobody has drawn yet (demo, proposed).
- The demo lane's own list of what the page does not show is current again (T-0504); the track's pinion and the
  reach belt are drawn twice, the page's plain shape over the real one (proposed).
- **In the playground:** a column that still holds cards cannot be taken off, which a real machine allows (C-2429);
  Stop now over an open tray still asks for the lid (proposed); the firmware's check of the cart on a level change is in the simulated machine now (T-0520), though its short move is not drawn.
  What is not real is listed in `demo/play/README.md`. The page needs Scryfall's picture host and
  Pyodide's CDN. The walk-through's page is at 1.87 MB of the 3 MB the design allows itself.

**Collision check:** green with **no** listed conflict; it fails when any drawn part is left out of it
(T-0222). Its tightest pass is 0.2 mm, between the mast's chain and the end cap's top gusset, only with the
cart against its hard stop. Wires and tubes are not in that check; separate checks fail when a drawn part
stands in the cables' way over the cart or on the lift (T-0443). It also lowers the top rail onto the wall the
way the guide's first build does (T-0326), and moves the prop along the way the page plays (T-0334). **Since
T-0554 it takes every bought part at its real shape, and no known misfit is left (T-0557).**

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
moved in these merges. **bom's report can be read as it stands.**

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 90 of 93 | Proposed. **Merged: the calibration's times, the screen back to Home, an unread card's own row.** Next: T-0547, T-0569, T-0575 | not yet |
| [bom](../lanes/bom/RECORD.md) | 30 of 30 | Proposed. **Merged: the pump's resistor.** Nothing queued | not yet |
| [cad](../lanes/cad/RECORD.md) | 75 of 83 | Proposed. **Merged: the bases' wire channels and plug pockets, the bench rig's test pocket.** Next: the rack's roots (T-0561), the tee (T-0558), then the slicer's figures (T-0572); the rig's pieces after | not yet |
| [demo](../lanes/demo/RECORD.md) | 38 of 42 | Proposed. **Merged: the README pictures' timeout.** Next: the round fitting and tee (T-0563), T-0560, T-0564 | not yet |
| [docs](../lanes/docs/RECORD.md) | 41 of 45 | Proposed. **Merged: the sensor wires and the plug in both guides.** Next: T-0542, T-0551, then T-0549 | not yet |
| [elec](../lanes/elec/RECORD.md) | 25 of 27 | Proposed. Nothing merged. Being worked on: the thin wire in the lever connector (T-0581). Next: T-0543 | not yet |
| [fw](../lanes/fw/RECORD.md) | 38 of 41 | Proposed. Nothing merged. In review: T-0538. Next: T-0553 | not yet |
| [mech](../lanes/mech/RECORD.md) | 48 of 48 | Proposed. Nothing merged, nothing queued | not yet |
| [qa](../lanes/qa/RECORD.md) | 41 of 46 | Proposed. **Merged: four bench-page tasks (the held cart, the slope touch, the tower's screen, the quoted figures held by a check).** Next: T-0550, T-0574, T-0576, T-0578 | not yet |
| [sim](../lanes/sim/RECORD.md) | 49 of 51 | Proposed. Nothing merged. Next: B-002's scripts on the simulated machine (T-0546) | not yet |
| [sys](../lanes/sys/RECORD.md) | 25 of 28 | Proposed. Nothing merged. In review: T-0537. Next: T-0567, T-0577 | not yet |
| [vision](../lanes/vision/RECORD.md) | 26 of 28 | Proposed. Nothing merged. Next: T-0544, T-0548 | not yet |

**Gate G2 (the agents' own) was ticked on 2026-12-28 (C-2344):** the six interface documents are frozen, so a
new name, pin or field needs a decision record naming every lane it touches; measured values and tuning stay
free (section 6 lists what changed). **The project is in phase F3**, which ends at the order point (section 3).

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-30, evening UTC)**, from `python3 lanes/bom/build_bom.py --changes 5e1085ab`:

- **Added: S-091**, a bag of 20 resistors, 10 kΩ, with thick leads, $1.50 at SparkFun (a seller already in
  the order, whose cart ships free; T-0565). B-002 step 3 uses one only if the pump runs only with its speed
  wire at plus.
- **Quantity: S-060**, the three-way lever connector, four pieces instead of three (+$0.57): step 3 uses
  the third, and one stays spare.
- **Dropped: none. Swapped: none.**

**Queued, and each may add or change a line before the order:**

- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

The magnets stay at Apex (T-0514): moving them would have saved about $1.49 and cost margin at the tower's lid.

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,618.36 | **$1,620.43**, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,778.71 for 108 lines | **$1,780.78 for 109 lines**, before shipping (about $290 `[assumed: $10 a paid parcel]`, 32 sellers, 3 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,560.15 for 93 lines | **$1,560.72 for 93 lines** `[derived: build_bom.py, on the order page]` |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 62 lines, $1,336.88 | **64 lines, $1,340.67** |

**How sure the prices are.** Of the 24 rows that would have passed 30 days in January, 22 were read again at the same
price and the labels moved (T-0540); the order page gives each line's page and date. One row keeps its older date
because no reader could open its page: the thread locker (S-088, look for $6.69 at Zoro); it passes 30 days on
**2027-01-25**, nearly every other row on 2027-01-28. The whole list is read once more in the week before you
order. The order page's "Re-read before ordering" list says for each line what to look at: among them Adafruit
first for S-051 (back in stock there it saves the UK parcel and about $20), whether AHE ships to you, and that SB
Components shows no stock count. The pump's ports, plug and starting current are `[assumed]` until B-002.

**Decided and still unpriced: none.** Tools the guides ask you to own, not lines: a soldering iron, a
multimeter, feeler gauges (0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including
1.5 mm, calipers; the order page's tool list is generated from the guide.

**Has the design reached the point you named? No, and it is closer.** The point (ADR-0023, C-147) is fourteen
lines that must all hold at one commit. The newest full reading is still the one at commit d5792308
([run 52798461354](https://github.com/TylerGauntlett/magic-slot/actions/runs/52798461354)): **11 lines met, one
not met, two by hand, and every automatic check green at that one commit.** It is read again when the last
change before the order has merged (T-0571), not before. Gate G3 is not ticked (C-2615).
**Closed since that reading:** the pump's resistor on the list (T-0565); the wire channels and plug pockets
in the bases (T-0309) and the guide steps for them (T-0573); the calibration's times in the guides (T-0523).
**The road now:** the rack's rounded roots (T-0561) and the tee (T-0558), then the slicer's figures for the
changed prints (T-0572); the cup's fitting and the tee drawn as the type that is bought (T-0563); the
guides' last edits (T-0581, T-0542, T-0549 to T-0551); one cold read of the three guides (T-0570); the guide
pages pinned last (T-0571); and the list of what stays unproven (OP-14), written when the rest holds. Prices
hold until 2027-01-25.

| | Line | Now (the reading at d5792308, with what changed since and what it does not see) |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met** |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met:** all green at d5792308 |
| OP-3 | No part is a box | **met by the script** (all 201 drawn things designed). **The channels and plug pockets in the bases are drawn since (T-0309).** The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met by the script:** every bought part has a model. The cup's fitting and the tee are the oval type where the order buys the round one (T-0563); the script reads one of the two lists that place parts (T-0537, in review) |
| OP-5 | Every position stated once | **met** |
| OP-6 | The full collision check, bought parts included | **met:** green, with the bought parts at their real shapes (T-0554), no listed exception. Tubes are not in it; 42 bought parts rest on a size nobody has read yet (T-0567 makes the line say so) |
| OP-7 | The demo shows everything you asked for | **met:** all 34 tasks from your requests done, every bought part lifelike |
| OP-8 | One priced parts list, read within 30 days | **met:** every machine line drawn or exempt, nothing unpriced; oldest price 2026-12-26, good until 2027-01-25. The resistor's row came in since (T-0565) |
| OP-9 | Print files and a print plan | **met.** Grams and minutes of eleven changed pieces are scaled by volume until the slicer runs again (T-0572) |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** both installs are green; the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages. Closed by publishing and pinning them as the last change (T-0571) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand: no cold read yet (T-0570, after the guides' last edits; the wire channels' steps are written, T-0573). Behind an open mark by decision: the air tubes and the pump's wiring (T-0414, after the order) |
| OP-12 | The bench tests can start the day parts arrive | **met:** both pages name only parts on the list. Left for the day itself: B-002's six scripts have run only against stand-ins (T-0546); of its rig's printed pieces the test pocket is drawn (T-0528); the handle, the lip inserts, the bracket and column have tasks (T-0568, T-0579, T-0580), the shuttle none yet |
| OP-13 | Every bench result you have sent is used | met: none sent yet (seven pages, all requested) |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand; written in full when the other thirteen are met. It will carry the pump's seat and its speed wire |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Do this one first if you do one: the
  base joint is drawn on values only it can confirm.** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2),
  nothing bought: one `bin_base_board` and one `bin_base` (the machine's columns 1 and 2; stock 0.20 mm PLA, no
  brim, no supports; the page gives filament and time, corrected on 2026-12-26 for the new snaps; `[assumed]`,
  not sliced). **Both bases changed on 2026-12-26 (T-0333, the rail snaps): a pair printed before still serves
  Part A but does not go into the machine.** If you print now, take both files from the same run of the `cad`
  workflow's `print-files` artifact, dated 2026-12-27 or later (the print plan, `release/print/print-plan.md`,
  lists them under its bench plates). Then join them and read, with calipers over two
  filament rods: the leaf's height, the gap between the bases (pass at 0.30 mm or less), the tooth spacing
  across the seam (±0.10 mm), the step across the seam (0.20 mm or less) and 20 latch cycles `[pass marks
  computed from assumed]`; about 2 hours. You need calipers with a depth rod, a 2 mm hex key, a sheet of paper,
  a book or block at least 15 mm thick and a strap or belt of at least 1.5 m. **Parts B and C are written now
  (T-0331) and need parts from the order:** the back sensor's clip in a rail offcut, the joined plug, the
  two-piece joint frame under 1.5 kg, one plug apart stopping the machine. Print no joint frame before Part B's step 3.12. **Part C has two newer steps: 4.11 (T-0509: with column 2 open and no tape, does the top rail stay up) and 4.12 (T-0515: the cart driven against its hard stop on purpose, then a look at the rack's teeth).** **All five bases changed again on 2026-12-30 (T-0309, the wire channels): a pair printed before 22:00 UTC that day serves Part A but not the machine, and the page's step 3.12 and Part C are being brought in line with the drawn pocket (T-0574).**
- **B-005 — the shelf joint:** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. A lower piece printed before 2026-12-22 has no slot for the cover's hook and still
  counts (T-0239); pieces printed before the floor edges changed (T-0465) count too. For bins you mean to keep
  in the machine, print from files made after 2026-12-26.
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print, then measure): `human/bench/B-003-tolerance-coupon.md`. Nine files
  (T-0312). If the slicer says over two hours, step 3 says what to leave off.

**Also possible any time, at a computer:** save a deck from the playground as a Moxfield CSV and try to import it
at Moxfield; that it is accepted is `[assumed]` (T-0441). Tell any chat what happened.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

**Do not print yet:** the block that carries the reach and the lift nut (P-028): the nut it grips is measured
with calipers first, and the nut comes with the order (B-002). The cart bridge (P-030) is printed after B-002
step 45 reads the bought plate. The photo station's bin changed on 2026-12-27 (T-0478): print it only from files made after 2026-12-27 18:00 UTC, and it is drawn on values B-001 decides, so it is better left until B-001. **Print these for the machine only from files made after 2026-12-30 22:00 UTC: all five bases, the end cap's base and the joint frame (T-0309), both decks of columns 1 and 2, the tower's base, and the pick head's three pieces (T-0541, T-0552, T-0557, T-0562); the bases' rack changes once more with T-0561, so the bases are better left until it merges.** Anything else for the machine: only from files made on 2026-12-27 or later (five bases and tower pieces changed on 2026-12-26 with
T-0333; bins, lids and the lift stop on 2026-12-26 with T-0465 and T-0460).

**The print plan** (`release/print/print-plan.md`, T-0473) has every plate in order, with filament and time
from the slicer. Its two bins are in their right colours since T-0506 (the input/output bin grey, the camera
bin black), so plates W5 and W6 are no longer held back; the camera bin itself is still better left until B-001.

After you order: **B-001** (recognition; two small prints for the lens's film, a part row and a trial piece for
soldering a strip, and since T-0474 a look at the pale cable and the black prints in the picture, step 7f),
**B-002** (pick rig, both stages) and then **B-007, new: the first build** (`human/bench/B-007-first-build.md`,
T-0481), which you read while you follow the guides. None has a verdict; a copy of B-001, B-002 or B-007 printed
before 2026-12-31 04:00 UTC is stale. **B-002's first step reads the pump's and the valve's labels and the pump's five wires before power; step 3 tries the pump's speed wire three ways (T-0556); step 36 measures the power jack before the tower's base is printed (T-0552); step 45 measures the bought wheel plate's holes, which are drawn from a seller's picture (T-0539).** B-007's typed commands have been run on the real control software (T-0507). B-002's rig needs printed pieces of which only the test pocket is drawn yet (T-0528; T-0568, T-0579, T-0580). **New in B-002: step 3 names the resistor and the connector for each wire (T-0565); step 11b touches a slope in the rig's own test pocket after a look at the outer peel post (T-0527); step 58 picks a card off its pile's middle (T-0525). New in B-007: readings 1.9 (the strip that squares the beam) and 3.7 (the tower's screen), and step 4.3 counts real stalls over the first 3,000 moves (T-0525, T-0529). B-001 steps 13 to 18 run the machine's own screen program (T-0529).** **B-002:** step 10 sends you to step 38 (how far a held card hangs, and now how far
the cup closes) before the 500 cycles; it starts with the 2.5 mm posts and says which pair to try next after
doubles or drops (T-0482); step 23 is judged by the spread between any two closings; steps 56 and 57 are new;
it measures one motor wire, which decides whether the spare coil fits. It takes the board's firmware file from
the release page (T-0356). Stage 1 also needs five small printed parts (T-0060) and assumes a soldering iron,
a multimeter, a phone charger, a spare USB cable, a stiff board, a kitchen scale and a scale that reads to
5 kg. B-002's touch error also decides whether one touch is enough to read a pocket's floor (T-0492). Step 11c is gone (T-0522). **Nobody has run the calibration on a real machine, and the first one to do so
should use software from 2026-12-29 or later.**

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2573 to C-2615 are the newest (the reviewer's 12 merges and this run's two); start with C-2603 (an unread card taken to be the pocket's one missing card), C-2607 to C-2609 (the resistor and the fourth connector), C-2610 (how the sensor wires cross the bases with the electronics) and C-2614 (the slicer's figures do not wait for the bench rig's prints).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2616** | Whether a bought part only the page's list places must be drawn as it is before you order (T-0537) | Yes: you asked for lifelike parts, and a box means nobody has settled the shape | Let such a part stay a box, since cad's manifest is complete without it | One condition in `op4()` and a paragraph in ADR-0023 |
| **C-2617** | Whether those parts must also move into cad's manifest, as ADR-0023 first said (T-0537) | No: a check that holds the place is enough, and each part's is listed by name | Give all twelve an instance in cad | A cad task for twelve parts; then `HELD` empties |
| **C-2618** | A part the page draws twice, plain over real (the track pinion) (T-0537) | OP-4 says so and stays met: the part's shape is known | Not met until the page is tidied | One line in `op4()` |
| **C-2619** | Wires, tubes and cords (T-0537) | Not judged by OP-3 or OP-4: they are lines at their own thickness, not boxes | Ask for a model of each | A rule for what a wire's model is, then a model per run |
| **C-2620** | Where the warning stands (T-0538) | In `board`, which every pull request runs, because a new index arrives by a schedule with no pull request of its own | In `fw-pi-install`, which starts only when someone already edits the install | Move one step between two workflow files |
| **C-2621** | What a pin that is behind does (T-0538) | Warns; nothing turns red and the order point does not read it | Red, or OP-10 `not met`, so every pull request or the order waits on a monthly event | One flag in `board.yml`; a few lines in `meta/order_point.py` |
| **C-2622** | Who moves the pin (T-0538) | A person or a session, by three written steps with a script that checks and prints the lines | A workflow that opens the pull request by itself each month | One more workflow with a write token; the script is what it would call |
| **C-2623** | Which heading of a chapter has to hold the word (T-0542) | Its title or any heading between its steps, because manual chapter 10 is called "Maintenance" and its card data part has its own heading | Only the title: then the chapter or the app's sentence has to be reworded | One line in `headings()` |
| **C-2624** | How the test knows what a sentence is about (T-0542) | A small table in the test, one row for each number, and the word must stand in the app's sentence too | Guess it from the words the sentence and the heading share: no table to keep, but common words would let a wrong chapter pass | Replace the table; two rows today |
| **C-2625** | How far the check reads (T-0542) | The app's two files only. The install's and the firmware's messages are fw's, as the task says | Every program that prints a guide's number | Add the files to `app_and_guides()` and their paths to `guide-pages.yml` |
| **C-2626** | How the bench pages reach the first builder (T-0550) | The guides say that the first build needs the whole repository, and where it is | Publish the three pages with the guide release | Two paragraphs, plus a page builder that takes `human/bench/` and its links |
| **C-2627** | What the cold reader is given (T-0550) | `release/` only; a pointer to a bench page is not a gap | Give it the three pages too, about 215 kB more to read, whose part IDs CI already checks | One paragraph in `lanes/qa/RECORD.md` |
| **C-2628** | How the wire labels get their text (T-0551) | Written by hand with the fine permanent marker already in the tool list; printing is named as the other way | Printing first, with a sheet made for it | Reword step 0.8; draw the sheet |
| **C-2629** | The label at the home switch (`W10`) (T-0551) | Left out: no room between the stem's legs or in the groove | A label cut narrower, or a wider groove in the lift tower base | One sentence and a count in step 0.8; a wider groove changes a printed base |
| **C-2630** | How the tee is held (T-0558) | A channel beside its ears and a tie over each arm, all from what is on the order | Two M3 screws through its own holes into a wall: firmer, but screws and nuts to add | Reprint the board deck (31 g) |
| **C-2631** | Where the tube is held at the head (T-0558) | A guide that is part of the mount plate, outside the 40 × 40 mm head | Leave it free from the beam to the fitting: the loop's push would then lean on the plunger | Reprint the mount plate (5 g) |
| **C-2632** | A stiff bow now, or another fitting first (T-0558) | Draw the bow with the fitting that is on the order, and say what it costs | Stop and redraw the plunger for an elbow fitting | Reprint plunger, cage and plate, and one order row |
| **C-2633** | Which way the cup switch's wires go (T-0558) | With the tube, at the right | Their old way at the left, over the tube's fixed side: no height for it | Reprint the mount plate |
| **C-2634** | How a guide names a step of another guide (T-0549) | By chapter and title ("Run the install" in chapter 3 of the setup guide), because the pages would link the number to the wrong step | Keep the step number and teach the page builder first (demo's file) | Two sentences and a STYLE.md rule |
| **C-2635** | Where the user manual explains B-007 (T-0549) | A short section in chapter 1, "What nobody has tried yet"; owners of a later machine are told that they do not need the page | A note at the first tag, which stands inside a table in chapter 8 | Move four lines |
| **C-2636** | How the check knows that a number still leads to the right chapter (T-0549) | A table of 14 rows in the test, each with a word the heading must hold | Only that the number exists, which misses most renumberings | Delete the table |
| **C-2637** | Working beside #819 and #825, which also edit `ASSEMBLY.md` and wait in review (T-0549) | Started: they touch steps 0.8 and 6.11, this one 14.7 and one line of chapter 20 | Stop until both are merged | None |
| **C-2638** | How the thinnest wire goes into a lever connector (T-0581) | Folded in three | Folded in half, which the maker's fine-stranded range may allow; or a thicker tail soldered on | One sentence in the guide and one in the ADR |
| **C-2639** | BL's length (T-0581) | One length, 350 mm, for all three middle bases | 350 in two bases and 300 in the third: 50 mm less spare there, one more kind of wire to mix up | Two rows in the guide |
| **C-2640** | Return's length (T-0581) | 350 mm, by the rule of the other taped wires | Leave it at 400: it reaches too, with 50 mm more to stow | One row in each guide |
| **C-2641** | How round the rack's roots are (T-0561) | 0.3 mm | 0.38 mm, the usual rack's: about 3 % less stress, but only 0.12 mm of flat between two roundings, less than a joint may close | One number in `_rack.py`; four base pieces printed again |
| **C-2642** | The tooth may be over its limits once the corner is counted (T-0561) | Keep the tooth, say so, and let B-006 step 4.12 decide, as T-0515 did | A coarser tooth now | A new pinion (S-044), the motor's axis and the bases redrawn, ICD-01 section 6 |
| **C-2643** | How prices are kept from going stale in elec's pages (T-0543) | Taken out; the register has them | Keep them and hold each equal to the register by a test, which makes every price change edit two lanes' files | Put a column back and one comparison in the script |
| **C-2644** | Elec's report has no price column for its nine main parts (T-0543) | A register row in its place; a script prints the sum | A total in the text, right on one day only | One line |
| **C-2645** | The report's own cost limit of about $240 is passed (T-0543) | Kept at $240 and said to be passed, for you to see when you read the report | Raise it to a quarter over today's total (about $340), which would hide that it was passed | One number |
| **C-2646** | Dated status notes in the report keep their old prices (T-0543) | Left as history | Rewrite them | Delete the figures |
| **C-2647** | The round button's diameter, which SMC does not print for this size (T-0563) | 7.7 mm, by the maker's other sizes, for all three fittings | 7.3 to 7.6, scaled off the drawings | One number in `cad/bought/kq2.py` |
| **C-2648** | The pick head's slot, now 3.3 mm wider than the round button (T-0563) | Left as it is, as the task says; a test holds that the oval type fits too | Narrow it, for a stiffer cage | Reprint cage and mount plate |
| **C-2649 to C-2652** | The 2 GB Pi's memory sum: TH-R6's marks stay, B-001 step 16 may be skipped, how the sum counts, the script started by hand (T-0544) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2653 to C-2654** | The tray switches' wires get no label before the pull and none near the switch: their lengths tell them apart (T-0585) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2655** | Whether the slicer run before the order point (T-0572) waits for mech's recount of the printed rack's tooth with its corner (T-0592, from T-0561's review) (synthesizer) | Yes: T-0592 is in T-0572's depends_on. With the corner counted the steady push and a single blow are over their limits by about a fifth, and if the recount asks for a coarser tooth, every base and the pinion S-044 change; the slicer's figures would be taken twice | Leave T-0572 as the reviewer left it and take the figures again if the tooth changes: one cad task sooner, a second print slice run and a second pull request if it does | Take T-0592 out of T-0572's depends_on |
| **C-2656** | Gate G3 after the thirteen merges to ca75ecff, and what still holds the order point (synthesizer) | Not ticked, and no order point reading started (the last, run 52798461354 at d5792308, stands; the next is at T-0571's merge commit). Closed since the last page: T-0537, T-0542, T-0549, T-0550, T-0551, T-0558, T-0561, T-0563, T-0581, T-0585. Holding now: T-0586 (cad, in progress), T-0592 (mech, in progress), then T-0572; T-0591 (elec, in review), T-0587 (elec), T-0588 (docs), then T-0570 and T-0571; T-0567 (sys); OP-14's list | Start a reading now to see the new OP-3 and OP-4 on main: about 35 minutes of every gate workflow for a result that OP-10 and OP-11 already decide | Dispatch the order point workflow by hand |
| **C-2657** | A task for the prices in vision's report (from T-0543's review, which proposed it to ride along with the next task there) (synthesizer) | T-0593 (vision, P3): the fallback camera's price is already wrong on a page Tyler reads, and no open vision task edits the report | Wait for a task that edits the report anyway | Drop T-0593 |

<!-- calls:previous -->
The run before: C-2573 to C-2615, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` did not change** since the last page.

Decisions and interfaces that changed since then (the six interface documents are Frozen since 2026-12-28; each
change below is a value or a sentence with a change-log line, no new name, shape or pin):

- **ICD-02 (electrical), section 6 (T-0309):** where the cover sensors' wires and the plug lie in the bases,
  places and shapes only; **section 8 (T-0565):** the resistor and connectors by name, and which wire goes
  in which.
- **ICD-04 (the app's interface):** the calibration's times in words (T-0523); what `ReviewItem.reason`
  says of a card given back by its place (T-0532).
- **ICD-05 (the catalog), sections 3.3 to 3.5 (T-0532):** the same rule in words; no table or column.
- **ADR-0027 Amendment 6 (T-0525):** names the two bench steps that settle how often the cart is checked.
- **From the last page, unchanged:** ICD-02 sections 7 and 8 (the valve's screws, the regulator, the pump's
  five wires); ADR-0019's remark on the regulator; ADR-0006 Amendment 2; ADR-0002 Amendment 1.
- Still behind: ADR-0025 decision 4 says the screen's backlight "dims" where it goes fully off (T-0521);
  ADR-0006 and ADR-0013 say "matte black" where ICD-06 says plain black (ICD-06 wins); ICD-02 section 6
  quotes an old price for the joint contacts (T-0543); ADR-0002 Amendment 1's 0.15 s to grip leaves the
  valve out (0.17 s with it); "up to 36 of a list" in ICD-03 section 4 is too low (T-0569); ICD-03 section
  6's row for a touch on a slope still names the B-003 coupon (B-002 step 11b uses the rig's pocket);
  ADR-0019 decision 3 folds the thin wire once, which the connector does not take (T-0581).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
