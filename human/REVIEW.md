# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-30 about 07:15 UTC, R-20261230-0641-synthesizer (12 merges by the reviewer overnight, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** No lane report is newly ready for a
   final read (bom's, `lanes/bom/RECORD.md`, can be read as it stands). The one bench test that design work
   before the order waits on is still **B-006 Part A** (section 4; nothing to buy, two prints, about 2 hours):
   the wire channels and plug pockets in the bases are drawn after it (T-0309). B-004, B-005 and B-003 can
   also be run with nothing bought.
2. **One thing to tell us if it applies: the air valve's seller (AHE) does not ship to California and
   takes no returns** (T-0534). If that is where you are, say so in any chat and another seller is found.
3. **Put right since last night's page:**
   - **Seven more bought parts are drawn as they are** (T-0535): the Pi and its card, the control board, the
     lights regulator, the power jack, the 24 V adapter and the Pi's supply, from their makers' drawings. 49 of
     the 55 bought parts are real shapes now; the six air parts are drawn and wait in review (T-0536).
     The walk-through's page has room again: 1.87 of the 3 MB it allows itself (T-0524).
   - **The top rail stays up with column 2 open** (T-0509): by the drawing, the lids still on hold it. The
     manual says so and warns that a light upward pull lifts the rail; the bench page B-006 has a new step
     that tries it on the built wall. Nothing about the joint frame changed.
   - **The camera is focused for a card as the head really holds it, slightly bowed** (T-0508), and the
     reader is told the held card's size. On real card scans the bow costs no names.
   - **The guides name every reading of the first build's bench page at the step where it is due**
     (T-0510), and chapter 0 points at the print plan. **The first build's typed commands were run on the real
     control software** (T-0507): none was wrong; the page now says 11 minutes where it said ten.
   - **With column 2 open, its two bins come out past everything drawn** (T-0513). **The bought wheel plate is
     drawn with all its holes** (T-0539); nothing moved. **A stop while the machine's program is starting
     always stops it** (T-0545). The release folder's index no longer copies figures (T-0511).
   - **Prices: no line is older than 30 days before 2027-01-25** (T-0540; it was 2027-01-09).
4. **Found in these merges and not yet put right:**
   - **The lights regulator that is bought does not fit its seat in the first base:** 58.4 mm deep over its
     rail feet, the seat takes 54.5 (found by drawing it as it is). T-0552 redraws the seat, with the Pi's
     plug and the jack's hole; it waits in review. **Print no first base for the machine until it has merged**
     (one printed now still serves B-006 Part A).
   - The automatic collision check still takes each bought part as a plain box; the regulator was caught by
     a check run once by hand. T-0554 puts the real shapes into the check, before the order.
   - **Nothing holds the valve yet** (T-0541, in review; it may add a line of screws).
   - The wire labels on the list are made for thicker cables: on our thin pairs the white area laps over
     the text. T-0551 says how to print and wrap them. Two of ten sets of five real cards were refused at the
     camera's calibration (T-0548). Nothing on the machine looks for the camera's focus yet, and its
     settings do not survive a restart (T-0547).
   - The bench pages live outside the release folder, where a reader of the guides alone cannot open them (T-0550).
   - Still open from earlier pages: the bench rig's printed pieces (T-0528); the screen back to Home after
     two minutes (T-0530); the browser's 510 MB on a 2 GB Pi (T-0544; the order buys the 4 GB board); the
     pinned card data when the monthly index appears, first on 2027-01-05 (T-0538); the calibration's time
     in the app and the manual (T-0523); the printed rack's teeth at a slip (T-0515); the track chain's
     1.1 mm to spare at four columns; the README's pictures failed once more on a slow screenshot (T-0526);
     pulling its plug is still the only way to turn the Pi off.
5. **The parts lists changed by one line (section 3): the cable labels come from their maker's own shop,
   $24.99 instead of $34.29.** Nothing added, dropped or swapped. Everything on the page is now **$1,775.42**
   for 107 lines at 32 sellers (was $1,784.72).
   **The design has not reached the point you named** ("fully integration tested and plans finalized"). Last
   night's full reading had every automatic check but one green (that one failed by accident, T-0553) and 10
   of the fourteen order-point lines met. What still stands between here and the order: the six air parts,
   the valve's screws and the regulator's seat (all three in review), the collision check at the bought
   parts' real shapes (T-0554), the wire channels after your B-006 Part A (T-0309), the guides' last open
   steps and their cold read, and the guide pages pinned for the Pi (published last). This page will say at
   the top when all fourteen are met.
6. **Calls you may want to look at first (`human/calls/CALLS.md`; section 5 lists only the newest):** C-2514
   to C-2518 (how the seven parts are drawn; the control board's connector heights are assumed); the focus
   2.0 mm beyond a flat card (ADR-0006 Amendment 2, T-0508's calls); B-006's new step sits in Part C, not B
   (T-0509); C-2519 to C-2521 (what a stop during the start does); C-2529 (what holds the order point).
   **From yesterday:** the pump and the valve (ADR-0002 Amendment 1, up to C-2485); C-2471 (card data only
   with a release); C-2400 (the track motor's shaft over its sheet at a jam, accepted); C-2415 to C-2417 (how
   often the machine checks its cart); C-2421 (a written-off card cannot be brought back in the app).
   **Still standing:** C-2344 (gate G2); C-2340 (the back cover for a dropped card); 0.8 mm at the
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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188).** **The sensor that tells the machine a cover is off is drawn: eight reed switches (chosen in T-0178, in the parts list since T-0232), their magnets and the wire's channels (T-0270, merged); it sees a lid lifted 15 mm (T-0283).** The two back sensors' printed clip is drawn (T-0308, merged). The lids are one column wide between joint frames (T-0251). **The demo shows each cover lifting away and going back (T-0152, merged)**. The snaps that hold the rails are redrawn so they bend without breaking (T-0333, merged 2026-12-26) |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged) |
   | O-3 | The top rail must do something; the rails must visibly connect | **Drawn and in the demo (T-0147):** a roller on a cap at the mast's top rides the top rail; both rails sit in drop-in sockets. **The track rail is now drawn in per-column pieces (T-0187);** the frames the top rail's pieces sit on are drawn (T-0251, merged); **the top rail is drawn in pieces on those frames (T-0252, merged)**; the assembly guide builds it as drawn (T-0296, merged) |
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. The reach's motor, ball rail, bearings and pulley are real shapes (T-0168). **Every drawn bought part now names its parts-list line (T-0134, merged): 21 of 55 bought parts are real shapes, the rest are still boxes of the right size.** **The lift's screw, coupler and nut and the track's pinion are real shapes now, and the micro-switch follows its datasheet (T-0151, merged): 26 of 56 bought parts are real shapes**. **The camera's flat cable is a drawn part (T-0274, merged)**. **The lift's nut, the wheel plates, the cart bridge and the lift side are drawn as bought and as built (T-0322, T-0319, T-0338, merged)**. **Counted on 2026-12-29 (T-0504): 13 of the 55 bought parts were still boxes. T-0535 (merged 2026-12-30) drew seven as they are; T-0536 draws the six air parts (in review)** |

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
`main` by the `demo` workflow. Its newest green run built and published them at commit 6a38dbbe (run 52686374218,
2026-12-30); the run after it (9f566791) published the pages too and failed only to render the README's
pictures, on a slow screenshot (T-0526); the run for the newest commit was still going.
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the pages with these merges:** the Pi with its card in the slot, the control board, the lights regulator, the
power jack, the 24 V adapter (turned so its lead reaches the jack) and the Pi's supply are real shapes; the wheel plates show their holes.

**Where the page is behind the design:**

- The drawn cables follow the ways kept clear for them (T-0444), but the feed from the board to the track's
  loop is placed by judgement (T-0309) and where the motors' connectors sit is assumed. The wires and tubes
  on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured (T-0413); the valve has no screw holes yet (T-0541).
- The lights regulator is drawn at its real size in a seat that is too small for it (T-0552).
- The growing wall is shown from two columns to three; a fourth column is not drawn (proposed, not a task).
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates' six edge slots are not drawn.
- The wire channels in the bases and the pocket for each column's plug are not drawn (T-0309, after your
  B-006 Part A). **Six of the 55 bought parts, the air parts, are boxes of the right size (T-0536, in review).**
- The guides' new chapters ask for pictures nobody has drawn yet (demo, proposed).
- The demo lane's own list of what the page does not show is current again (T-0504); the track's pinion and the
  reach belt are drawn twice, the page's plain shape over the real one (proposed).
- **In the playground:** a column that still holds cards cannot be taken off, which a real machine allows (C-2429);
  Stop now over an open tray still asks for the lid (proposed); the firmware's new check of the cart on a level change is
  not in the simulated machine yet (T-0520). What is not real is listed in `demo/play/README.md`. The page needs Scryfall's picture host and
  Pyodide's CDN. The walk-through's page is at 1.87 MB of the 3 MB the design allows itself.

**Collision check:** green with **no** listed conflict; it fails when any drawn part is left out of it
(T-0222). Its tightest pass is 0.2 mm, between the mast's chain and the end cap's top gusset, only with the
cart against its hard stop. Wires and tubes are not in that check; separate checks fail when a drawn part
stands in the cables' way over the cart or on the lift (T-0443). It also lowers the top rail onto the wall the
way the guide's first build does (T-0326), and moves the prop along the way the page plays (T-0334). **It takes each
bought part as its box, not its real shape (T-0554).**

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
moved in these merges. **bom's report can be read as it stands.**

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 87 of 91 | Proposed. **Merged: a stop during the start.** Next: the calibration's times (T-0523), back to Home (T-0530), an unread card's own row (T-0532), the camera's scale and focus (T-0547) | not yet |
| [bom](../lanes/bom/RECORD.md) | 28 of 29 | Proposed. **Merged: the rows due in January read again.** Next: whether the magnets move seller (T-0514) | not yet |
| [cad](../lanes/cad/RECORD.md) | 69 of 74 | Proposed. **Merged: the bought wheel plate.** In review: the valve's screws (T-0541), the regulator's seat (T-0552). Next: the rig's test pocket (T-0528) | not yet |
| [demo](../lanes/demo/RECORD.md) | 35 of 37 | Proposed. **Merged: room in the page; seven bought parts as they are.** In review: the six air parts (T-0536). Next: the pictures' timeout (T-0526) | not yet |
| [docs](../lanes/docs/RECORD.md) | 40 of 44 | Proposed. **Merged: the first build's readings named in the guides.** Next: the chapter numbers the app names (T-0542), the wire labels (T-0551) | not yet |
| [elec](../lanes/elec/RECORD.md) | 24 of 25 | Proposed. **Merged: column 2's bins come out past everything drawn.** Next: prices out of its interface document (T-0543) | not yet |
| [fw](../lanes/fw/RECORD.md) | 38 of 40 | Proposed. Nothing merged. Next: a warning when the pinned card data falls behind (T-0538), the install test's accident (T-0553, new) | not yet |
| [mech](../lanes/mech/RECORD.md) | 47 of 48 | Proposed. **Merged: the top rail with column 2 open.** Next: the rack's teeth at a slip (T-0515) | not yet |
| [qa](../lanes/qa/RECORD.md) | 37 of 42 | Proposed. Nothing of its own merged. Next: T-0525, T-0527, the screen in the first build's page (T-0529), T-0531, the bench pages in the release (T-0550) | not yet |
| [sim](../lanes/sim/RECORD.md) | 46 of 50 | Proposed. **Merged: the first build's commands on the real control software.** Next: T-0518, T-0520; then the collision check at real shapes (T-0554, new) | not yet |
| [sys](../lanes/sys/RECORD.md) | 25 of 26 | Proposed. **Merged: the release folder's index; the order point reads every report's wording.** Next: T-0537 | not yet |
| [vision](../lanes/vision/RECORD.md) | 26 of 28 | Proposed. **Merged: focus and reader on a bowed card.** Next: the memory sum beside the browser (T-0544), cards refused at the camera's calibration (T-0548) | not yet |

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

**Changes since the last update (2026-12-29, about 22:00 UTC)**, from `python3 lanes/bom/build_bom.py --changes 97d4cd8`:

- **Added: none. Dropped: none. Swapped: none.**
- **Another seller and price: S-069**, the cable labels, at their maker's own shop (Mr-Label), $24.99; it was
  $34.29 on eBay (T-0540).

**Queued, and each may add or change a line before the order:**

- The valve's two screws (T-0541, in review).
- The magnets may move to a seller already in the order, saving about one parcel (T-0514).
- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,624.37 | **$1,615.07**, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,784.72 for 107 lines | **$1,775.42 for 107 lines**, before shipping (about $290 `[assumed: $10 a paid parcel]`, 32 sellers, 3 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,566.16 for 92 lines | $1,556.86 for 92 lines `[derived: build_bom.py, on the order page]` |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 62 lines, $1,336.88 | unchanged |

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

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen
lines that must all hold at one commit. The last finished reading was last night at commit eb9c9292
([run 52618612050](https://github.com/TylerGauntlett/magic-slot/actions/runs/52618612050)): 10 lines met, two not
met, two by hand; the table below is that reading corrected by hand for what the merges since showed. It was
not started again this morning, because three of the pieces it waits for are still in review (C-2528). The job
ends red on purpose while any line is unmet.
**The road now:** the six air parts (T-0536), the valve's screws (T-0541) and the regulator's seat (T-0552), all
in review; the collision check at the bought parts' real shapes (T-0554); the wire channels (after your B-006
Part A); the guides' open steps and their cold read; the guide pages pinned last; and the list of what stays
unproven (OP-14), written when the rest holds.

| | Line | Now |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met:** G2 ticked, the six interface documents frozen (C-2344) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met at eb9c9292 but for one check**, the Pi install on one of its two system images, which failed by accident (T-0553); run again at the commit that is declared |
| OP-3 | No part is a box | **met for printed parts:** all 199 drawn things in cad's list are designed. Still to draw: the channels and plug pockets in the bases (T-0309, after B-006 Part A), the valve's screw holes (T-0541) and a seat the regulator fits (T-0552). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met by the script, not by hand:** 49 of the 55 are real shapes, the six air parts wait in review (T-0536), and the script reads only one of the two lists that place parts (T-0537) |
| OP-5 | Every position stated once | **met:** all 47 parts and runs the drawing places take their place from it (T-0475) |
| OP-6 | The full collision check, bought parts included | **met by the script, not by hand:** green with 93 bought parts as obstacles, but each as its box; one real part is larger than its box (T-0552, T-0554) |
| OP-7 | The demo shows everything you asked for | **not met:** O-4 asks for every bought part lifelike and six are boxes until T-0536 merges. The script now reads this line as it is (T-0512) |
| OP-8 | One priced parts list, read within 30 days | **not met at the reading:** the valve's fittings (S-090) had no place in the drawing; T-0536 gives them one. Prices hold until 2027-01-25 |
| OP-9 | Print files and a print plan | **met** |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages. Closed by publishing and pinning them once more, as the last change; the card data's pin is looked at with it (T-0538) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand, read when the other lines are met. Written since last night: the first build's readings and the print plan (T-0510), the rail with a column open (T-0509). Not written or behind an open mark: the air tubes (T-0414, after the order), what T-0309 draws, the calibration's new time (T-0523), the valve's mounting (T-0541), the wire labels (T-0551), where the bench pages are (T-0550). No cold read yet |
| OP-12 | The bench tests can start the day parts arrive | **met:** both pages name only parts on the list. Left for the day itself: B-002's six scripts have run only against stand-ins (T-0546); the lift rig needs two seats from cad and a config file from fw |
| OP-13 | Every bench result you have sent is used | met: none sent yet (seven pages, all requested) |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand; partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met. It will carry the pump's seat (C-2205) |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Do this one first if you do one: the wire
  channels in the bases wait for it (T-0309).** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2),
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
  two-piece joint frame under 1.5 kg, one plug apart stopping the machine. Print no joint frame before Part B's step 3.12. **Part C has a new step 4.11 (T-0509): with column 2 open and no tape, does the top rail stay up.** A first base printed now serves Part A but not the machine (its regulator seat changes, T-0552).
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
step 45 reads the bought plate. The photo station's bin changed on 2026-12-27 (T-0478): print it only from files made after 2026-12-27 18:00 UTC, and it is drawn on values B-001 decides, so it is better left until B-001. Anything else for the machine: only from files made on 2026-12-27 or later (five bases and tower pieces changed on 2026-12-26 with
T-0333; bins, lids and the lift stop on 2026-12-26 with T-0465 and T-0460).

**The print plan** (`release/print/print-plan.md`, T-0473) has every plate in order, with filament and time
from the slicer. Its two bins are in their right colours since T-0506 (the input/output bin grey, the camera
bin black), so plates W5 and W6 are no longer held back; the camera bin itself is still better left until B-001.

After you order: **B-001** (recognition; two small prints for the lens's film, a part row and a trial piece for
soldering a strip, and since T-0474 a look at the pale cable and the black prints in the picture, step 7f),
**B-002** (pick rig, both stages) and then **B-007, new: the first build** (`human/bench/B-007-first-build.md`,
T-0481), which you read while you follow the guides. None has a verdict; a copy of B-001 or B-002 printed
before 2026-12-30 is stale. **B-002's first step reads the pump's and the valve's labels before power (the pump has a right way round); step 45 measures the bought wheel plate's holes, which are drawn from a seller's picture (T-0539).** B-007's typed commands have been run on the real control software (T-0507). Its rig needs printed pieces not drawn yet (T-0528). **B-002:** step 10 sends you to step 38 (how far a held card hangs, and now how far
the cup closes) before the 500 cycles; it starts with the 2.5 mm posts and says which pair to try next after
doubles or drops (T-0482); step 23 is judged by the spread between any two closings; steps 56 and 57 are new;
it measures one motor wire, which decides whether the spare coil fits. It takes the board's firmware file from
the release page (T-0356). Stage 1 also needs five small printed parts (T-0060) and assumes a soldering iron,
a multimeter, a phone charger, a spare USB cable, a stiff board, a kitchen scale and a scale that reads to
5 kg. B-002's touch error also decides whether one touch is enough to read a pocket's floor (T-0492). Step 11c is gone (T-0522). Its held-cart row will also say how often the machine
must check its cart (T-0525). **Nobody has run the calibration on a real machine, and the first one to do so
should use software from 2026-12-29 or later.**

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2489 to C-2530 are the newest (the reviewer's 12 merges and this run's three); start with C-2514 to C-2518 (how seven bought parts are drawn), the calls of T-0508 (the camera's focus on a bowed card), C-2519 to C-2521 (a stop during the start), and C-2529 (what holds the order point).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2531** | Where the cover magnets are bought (T-0514) | Stay at Apex, N48, $10.99 and a parcel of its own | West3D's N52 disc, about $1.49 less, with stiffer lids and a diameter nobody has confirmed | One register row, one word (`GRADE`), five figures in ICD-02, and ICD-01 and ADR-0018, any time before the order |
| **C-2532** | How the tee is drawn (T-0536) | Standing, where its tube can get out, though it is taller than the room cad keeps | Lying in that room, with a tube through the cable coil | One line in `kq2t04.py`, one tube in `demo/components.json`; cad's holder decides it |
| **C-2533** | The pump's ports, which its maker does not publish (T-0536) | Those of the maker's sister pump, marked `[assumed]` | Plain stubs, or none until B-002 | Three numbers in `kvp04.py` |
| **C-2534** | The gap between cup and plunger (T-0536) | Shown: the lip stays where the twin and cad have it | Close it by lifting the cup 1 mm, away from cad's figures | One offset; goes away when cad corrects the thread |
| **C-2535** | The clear silicone cup (T-0536) | Drawn solid, pale | See-through, which needs a new kind of colour on the page | A few lines in `demo/template.html` |
| **C-2536** | What holds the valve (T-0541) | Two countersunk screws from below, 100 for $3.29, two used | A printed clip round its body: no screws to buy, but one more shape to try, and close to the vent hole | One plate printed again |
| **C-2537** | The pump's collars before anyone has seen the pump (T-0541) | Moved to its published size now | Wait for B-002, and print a base known to be wrong | The board base printed again, about the same either way |
| **C-2538** | Which way round the regulator lies (T-0552) | Printed face to the front, feet to the back: the lane stays free and the case's own steps give the front stops their place | Face to the back, with the feet 3 mm into the wires' lane | The seat in `bin_base_pi`, one rotation on the page, three guide steps |
| **C-2539** | Where the 3.9 mm come from (T-0552) | The Pi's shelf, 3 mm shorter in front; the Pi, its screws and the deck's posts stay | A narrower wire lane, or moving the Pi | One number in `bin_shell.py` and a new print of the deck |
| **C-2540** | The jack's hole while nobody knows its size (T-0552) | 11.4 mm with three ribs that a tight end presses flat | Leave 10 mm and have the builder file it open, or 11.4 mm plain, which would not grip | One number, a new print of `bin_tower_base` |
| **C-2541** | A rack tooth may break if a hard jam goes on for a whole failed `HOME` (T-0515) | Accept it and try it on the first build | A coarser tooth now: another pinion in the order, the motor's axis and every base redrawn, for a jam that may never be that stiff | Four base pieces printed again, a new pinion (S-044), ICD-01 section 6 |
| **C-2542** | Where the slip is tried (T-0515) | On the end cap's hard stop, on purpose: the stiffest jam, over the smallest base | Only look at the teeth after the hand-rolled pinion in Part B, which loads them hardly at all | Drop step 4.12; if a tooth breaks there, one end cap base (about 180 cm³) is printed again |
| **C-2543** | The tubes that cross the deck's ribs (T-0555) | Drawn through them, said in the runs' notes, the report and here; no entry in the page's Conflicts list, because the task allows no new one | An entry in that list, which has been empty since T-0218 | One entry in `demo/components.json` |
| **C-2544** | How the pump's tube meets the valve (T-0555) | A 4 mm tube with a silicone sleeve at the pump, as B-002 describes it | One silicone tube all the way, with a barb in the valve instead of S-090 | Two runs in `demo/components.json` |
| **C-2545** | The cup's fitting and the tee, found to be the wrong type (T-0555) | Left as they are, proposed as a task | Correct them here, outside this task | None: the task is small |
| **C-2546** | Where a tray's own offset is kept (T-0518) | In `hang_mm`, one place for all that makes a card hang; `carry_offset_mm` is gone | Keep it as a second number with a sign | One line in each of three functions |
| **C-2547** | The two end-to-end tests that need a jam (T-0518) | A stall of four pole pairs, which no chance error can cancel | Keep two pole pairs and look for seeds that jam | One constant |
| **C-2548** | The twin's chance error on top of the calibration's rest (T-0518) | Left as it is, stricter than ADR-0003's budget | Draw less at each visit, so that both together are 0.75 mm | One parameter, and a look at every seeded run |
| **C-2549** | How the pump's speed wire is settled (T-0556) (T-0556) | B-002 step 3 tries it: open, then on minus, then plus only if neither runs | Tie it to minus, as its sister's manual says, or to plus, as four others' do | None: one wire moves |
| **C-2550** | When both open and minus run the pump the same (T-0556) (T-0556) | Leave the wire open and taped | Tie it to minus, so that it cannot pick up noise | One lever connector, already in the order |
| **C-2551** | How plus is tried (T-0556) (T-0556) | Through a 10 kΩ resistor, a new part of a few cents | Directly, as the maker shows for other pumps, at the risk of a $75.20 pump | Leave the resistor out |
| **C-2552** | The two wires never used (T-0556) (T-0556) | Taped singly, never joined to the board | Read the speed output, to know that the pump turns | A spare input, a level shift and firmware |
| **C-2553** | Boxes or real shapes in the sweep (T-0554) | Both: the box is the room a seat keeps, so nothing held before is let go | Real shapes only, which would let a move into the room round a part | One line in `collide.py` |
| **C-2554** | Where the check runs (T-0554) | Inside the `collide` job | A job of its own, which builds cad's solids again | A few lines in `demo.yml` |
| **C-2555** | The job's time limit (T-0554) | 25 min, because a slow runner could now come near 20 | Leave it at 20 | One number in `demo.yml` |
| **C-2556** | A misfit an open task owns (T-0554) | Allowed up to a stated size, and red once the task is done | Red until it is fixed, which stops every other pull request | One table entry |
| **C-2557** | The lift's home lever, which rides on every level's ceiling (T-0554) | Goes through the moves pressed down; no clearance is reported for it | Leave the lever out of the sweep | One rule in `as_bought.py` |
| **C-2558** | The wrong places on the page (T-0554) | Moved now, though T-0559 was to do it | List them as known misfits until then | None |
| **C-2559** | What stops the plunger after 4 mm (T-0557) | The hub's top on the carriage's steel face: no part added | A 10 mm washer between cup and neck, stopping under the cage: works without the carriage, but adds a part and a second joint that can leak | Reprint the plunger (3.5 g), buy a washer |
| **C-2560** | Where the extra 1 mm of thread goes (T-0557) | A longer neck; the lip stays where it was | Leave the print and let the lip sit 1 mm higher, then move the twin, the posts and the lift's figures | Reprint the plunger, and re-run every check that uses the lip |
| **C-2561** | How the fitting may stand once screwed in (T-0557) | Any turn is safe | Tell the builder which way the button must point | None |
| **C-2562** | How often a long job stops to check the cart's place, now that the machine also looks by itself (a proposal; nothing changed yet) (T-0520) | Every 100 cards: 14 to 21 s sooner done per 100 filed; a stall can go unseen for up to 100 cards of a list that stays on one level | Keep 50: seen within 50, and slower. Or count from the last look: neither cost, but the service must then follow the firmware's own count | One constant |
| **C-2563** | When a test asks for a look that fails and the next travel does not look (T-0520) | The failure waits for the command's next look | Make that travel look at once: simpler to ask for, but it would look where the firmware never does | A few lines |
| **C-2564** | The end-to-end test whose claim the look ended (T-0520) | Split: one for the new course, one for a stall after the last look | Switch the look off in the old test: unchanged, but no longer the machine | One test |
| **C-2565** | How far the comb of lever connectors moves (T-0562) | 5 mm, until it touches the deck's left rib | 3 mm, as T-0555 proposed: the tube as drawn now would run 0.7 mm into the comb | One number and a reprint of the deck |
| **C-2566** | How the ribs let the tubes through (T-0562) | Open down to the plate, tubes laid in from above | A hole through a taller rib: stiffer, but the tube must be threaded and the hole prints over air | Two rows of `DECK_RIBS` |
| **C-2567** | The nut's room (T-0562) | A pocket in the deck, so a nut may stop anywhere | A washer or shims under the valve, or a prescribed turn in the guide | One constant and a reprint |
| **C-2568** | Start the order point job again, at main d5792308 (run 52798461354) (synthesizer) | Yes: every holder the last run waited for has merged (T-0536, T-0541, T-0552), and so have T-0555 (S-090 placed), T-0557 and T-0562, which is C-2254's condition | Wait for T-0565 (one more row) and the guide pin; the job costs CI minutes only | None: it changes nothing on main |
| **C-2569** | Whether to run print slice now, since eight printed pieces carry volume-scaled figures (synthesizer) | Not now: T-0561, T-0558 and T-0309 will change printed pieces again; run it once, with the commit that is declared as the order point | Run it now and take the figures over (13 min of CI and a cad change on this pull request) | The print plan's grams and minutes for eight pieces are marked ~ until then |
| **C-2570** | What to make of the twelve notes' open ends (synthesizer) | No new task: the reviewer made T-0555 to T-0569 and every open end has one; three one-line proposals from T-0514 go to the bom, mech and cad inboxes; notes into T-0414 and T-0569; mech and sim keep no ready task | A mech or sim task made for the sake of the queue | None |

<!-- calls:previous -->
The run before: C-2489 to C-2527, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` did not change** since last night's page.

Decisions and interfaces that changed since then (the six interface documents are Frozen since 2026-12-28; each
change below is a value or a sentence with a change-log line, no new name, shape or pin):

- **ADR-0006 (camera), Amendment 2, and ICD-06 section 1 (T-0508):** the photo station is focused 2.0 mm
  beyond a flat card, because the head holds a card bowed; two values and their sentences. ADR-0013 still
  gives the flat card's figure and is named as superseded.
- **ICD-02 (electrical), section 7 (T-0513):** what was assumed about the way out of column 2's bins is
  narrowed to what the drawing shows and a check holds; no name, shape or pin.
- **ADR-0016 Amendment 3, C7 item 8 (T-0509):** one sentence, a dry coat of thread locker instead of a
  drop, as the guide already did.
- **From yesterday, unchanged:** ADR-0002 Amendment 1 (the pump and the valve; ICD-02 follows in values);
  ICD-03 and ICD-05 (words and one time limit, T-0519; one column, T-0499); ADR-0018 Amendment 1's dated
  line; ADR-0027 Amendment 6.
- Still behind: ADR-0025 decision 4 says the screen's backlight "dims" where it goes fully off (T-0521);
  ADR-0006 and ADR-0013 say "matte black" where ICD-06 says plain black (ICD-06 wins); the app, ICD-04, the
  state machine and the manual give the calibration's old time (T-0523); ICD-02 section 6 quotes an old
  price for the joint contacts (T-0543); ICD-02 section 7 and the guide's step 4.9 show the regulator in a
  seat it does not fit (T-0552).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
