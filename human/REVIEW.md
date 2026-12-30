# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-29 about 22:00 UTC, R-20261229-2135-synthesizer (12 merges by the reviewer since midday, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** No lane report is newly ready for a
   final read (bom's, `lanes/bom/RECORD.md`, can be read as it stands). The one bench test that design work
   before the order waits on is still **B-006 Part A** (section 4; nothing to buy, two prints, about 2 hours):
   the wire channels and plug pockets in the bases are drawn after it (T-0309). B-004, B-005 and B-003 can
   also be run with nothing bought. **If you print anything early: no joint frame yet** (T-0509).
2. **One thing to tell us if it applies: the new air valve's seller (AHE) does not ship to California and
   takes no returns** (T-0534). If that is where you are, say so in any chat and another seller is found.
3. **Put right since midday's page:**
   - **The pump and the valve are different parts now** (T-0534). The set the design chose is no longer
     sold, and the maker of its successor states no voltage anywhere. The order names a Kamoer pump and a
     Clippard valve whose 24 V ratings are published; together **$96.55 more**. The pump is brushless and its
     wires have a right way round: the bench page's first step reads both labels before anything gets power.
   - **Every line of the order can be bought again** (T-0502, T-0533): 70 of the lines were read again today;
     the lift's wheel kits come from VXB (the same plate, in stock) and the joint contacts from a UK shop,
     because no US seller has four. Fourteen lines moved seller or price (section 3).
   - **The app opens on the tower's screen when the Pi starts, and the backlight goes off with a dark page**
     (T-0521). On the real panel nothing of it has been seen yet; the first build's page will check it (T-0529).
   - **The app hears the machine's new check of its cart** (T-0519): a cart that never finds its switch gets
     the right message, and three faults nobody had named on the same paths are corrected.
   - **A card the camera could not read no longer shifts the cards under it** when the machine checks a
     pocket (T-0499). **The drawn pick head is checked against the walls as drawn solids** (T-0517), wherever
     the calibration may come down. **The guide coils the spare motor cable** on three saddles and squares the
     beam front and back (T-0503). **Newer card data comes with a newer release of the software**, and the app
     and both guides say so; a button for it waits until after the first build (T-0500, C-2471).
   - The bench page B-002 no longer carries step 11c (T-0522). The cover magnets' grade is written in one
     place (T-0505); a bin's lid needs 8.6 N to lift and the cap 11.4 N, inside their marks.
4. **Found in these merges and not yet put right:**
   - **Thirteen of the 55 bought parts are still plain boxes in the demo** (seven boards and power parts, six
     air parts), against your "as lifelike as possible" (O-4). The last page said all were drawn; that was
     wrong. T-0535 and T-0536 draw them, after T-0524 has made room in the page.
   - **Nothing holds the new valve yet:** its two screws have no holes in the deck (T-0541, before the
     order; it may add a line of screws). The bought wheel plate has two holes the drawing leaves out (T-0539).
   - The bench rig for B-002 needs printed pieces that are not drawn yet (T-0528 starts with the test pocket).
   - The screen does not return to Home after two minutes, as the sketches say (T-0530). The browser on the
     screen takes about 510 MB, more than assumed; whether a 2 GB Pi would still do is worked again (T-0544;
     the order buys the 4 GB board either way).
   - Nothing moves the pinned card data when the monthly index is published, first on 2027-01-05 (T-0538).
   - Still open from earlier pages: the calibration's time in the app and the manual (T-0523; about 16
     minutes at three columns); the printed rack's teeth at a slip (T-0515); the top rail with column 2 open
     (T-0509); the camera's focus on a bowed card (T-0508); the track chain's 1.1 mm to spare at four columns;
     the README's pictures failed once more on a slow screenshot (T-0526); pulling its plug is still the only
     way to turn the Pi off.
5. **The parts lists changed (section 3): two lines added, one swapped, fourteen moved seller or price.**
   Everything on the page is now **$1,784.72** for 107 lines at 32 sellers (was $1,704.88 for 105).
   **The design has not reached the point you named** ("fully integration tested and plans finalized"). At
   the last full reading every automatic check was green and 10 of the fourteen order-point lines were met;
   the reading was started again tonight. What still stands between here and the order: the thirteen boxes
   and the valve's screws above, the wire channels after your B-006 Part A (T-0309), the guides' last open
   steps and their cold read, the guide pages pinned for the Pi (published last), and prices read again
   before 2027-01-09 (T-0540). This page will say at the top when all fourteen are met.
6. **Calls you may want to look at first (`human/calls/CALLS.md`; section 5 lists only the newest):** the
   pump and the valve (ADR-0002 Amendment 1, T-0534's calls up to C-2485); C-2471 (card data only with a
   release); the backlight goes fully off where the decision said "dims" (T-0521's calls); a card may settle
   beside an unread one that lies exactly where a missing card was (T-0499's calls). **From midday:** C-2400
   (the track motor's shaft over its sheet at a jam, accepted), C-2415 to C-2417 (how often the machine checks
   its cart), C-2422 and C-2423 (how the calibration searches a wall), C-2421 (a written-off card cannot be
   brought back in the app), C-2429 (the playground refuses to take off a column that holds cards).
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
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. The reach's motor, ball rail, bearings and pulley are real shapes (T-0168). **Every drawn bought part now names its parts-list line (T-0134, merged): 21 of 55 bought parts are real shapes, the rest are still boxes of the right size.** **The lift's screw, coupler and nut and the track's pinion are real shapes now, and the micro-switch follows its datasheet (T-0151, merged): 26 of 56 bought parts are real shapes**. **The camera's flat cable is a drawn part (T-0274, merged)**. **The lift's nut, the wheel plates, the cart bridge and the lift side are drawn as bought and as built (T-0322, T-0319, T-0338, merged)**. **Counted again on 2026-12-29 (T-0504): 13 of the 55 bought parts are still boxes of the right size; T-0535 and T-0536 draw them** |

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
`main` by the `demo` workflow. Its newest finished run built and published them at commit 6c9bc383 (run 52610624305,
2026-12-29), every job green; the run for the newest commit was still going. One run today (at 4ad0ef71) failed only
to render the README's pictures, on a slow screenshot (T-0526).
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the pages with these merges:** the walk-through shows the new pump and valve at their places (as boxes) and the
spare cable's saddles on the board deck; the app in the playground says where newer card data comes from.

**Where the page is behind the design:**

- The drawn cables follow the ways kept clear for them (T-0444), but the feed from the board to the track's
  loop is placed by judgement (T-0309) and where the motors' connectors sit is assumed. The wires and tubes
  on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured (T-0413); the valve has no screw holes yet (T-0541).
- The growing wall is shown from two columns to three; a fourth column is not drawn (proposed, not a task).
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug are not drawn (T-0309, after your
  B-006 Part A). **Thirteen of the 55 bought parts are boxes of the right size (T-0535, T-0536).**
- The guides' new chapters ask for pictures nobody has drawn yet (demo, proposed).
- The demo lane's own list of what the page does not show is current again (T-0504); the track's pinion and the
  reach belt are drawn twice, the page's plain shape over the real one (proposed).
- **In the playground:** a column that still holds cards cannot be taken off, which a real machine allows (C-2429);
  Stop now over an open tray still asks for the lid (proposed); the firmware's new check of the cart on a level change is
  not in the simulated machine yet (T-0520). What is not real is listed in `demo/play/README.md`. The page needs Scryfall's picture host and
  Pyodide's CDN. The walk-through's page is at 2.98 MB of the 3 MB the design allows itself (T-0524 makes room).

**Collision check:** green with **no** listed conflict; it fails when any drawn part is left out of it
(T-0222). Its tightest pass is 0.2 mm, between the mast's chain and the end cap's top gusset, only with the
cart against its hard stop. Wires and tubes are not in that check; separate checks fail when a drawn part
stands in the cables' way over the cart or on the lift (T-0443). It also lowers the top rail onto the wall the
way the guide's first build does (T-0326), **and now moves the prop along the way the page plays (T-0334).**

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** Two headlines
moved: the pump and the valve (ADR-0002 Amendment 1; mech and elec) and the machine's total (bom).
**bom's report can be read as it stands.**

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 86 of 89 | Proposed. **Merged: the app on the tower's screen; the cart's check heard; an unread card keeps its place; card data comes with a release.** Next: the calibration's times (T-0523), back to Home (T-0530), an unread card's own row (T-0532) | not yet |
| [bom](../lanes/bom/RECORD.md) | 27 of 29 | Proposed. **Merged: 70 lines read again; every line has a source.** Next: the rows due in January (T-0540), whether the magnets move seller (T-0514) | not yet |
| [cad](../lanes/cad/RECORD.md) | 68 of 73 | Proposed. **Merged: the drawn head's clearance; one magnet grade.** Next: the valve's screws (T-0541), the bought wheel plate (T-0539), the rig's test pocket (T-0528) | not yet |
| [demo](../lanes/demo/RECORD.md) | 33 of 37 | Proposed. **Merged: its own list brought up to date, which found the 13 boxes.** Next: room in the page (T-0524), then the boxes (T-0535, T-0536); the pictures' timeout (T-0526) | not yet |
| [docs](../lanes/docs/RECORD.md) | 39 of 42 | Proposed. **Merged: the spare cable's coil, the beam squared.** Next: B-007 named in the guides (T-0510), then the chapter numbers the app names (T-0542, new) | not yet |
| [elec](../lanes/elec/RECORD.md) | 23 of 25 | Proposed. Nothing of its own merged; its part table follows the new pump and valve. Next: T-0513, and prices out of its interface document (T-0543, new) | not yet |
| [fw](../lanes/fw/RECORD.md) | 38 of 39 | Proposed. Nothing merged. Next: a warning when the pinned card data falls behind (T-0538) | not yet |
| [mech](../lanes/mech/RECORD.md) | 46 of 48 | Proposed. **Merged: a pump and a valve with published 24 V ratings.** Next: the rail with column 2 open (T-0509), the rack's teeth at a slip (T-0515) | not yet |
| [qa](../lanes/qa/RECORD.md) | 37 of 41 | Proposed. **Merged: step 11c out of B-002.** Next: T-0525, T-0527, the screen in the first build's page (T-0529), T-0531 | not yet |
| [sim](../lanes/sim/RECORD.md) | 45 of 48 | Proposed. Nothing merged. Running: the first-build page's commands on the simulated machine (T-0507). Next: T-0518, T-0520 | not yet |
| [sys](../lanes/sys/RECORD.md) | 23 of 26 | Proposed. Nothing merged. Next: the release folder's index (T-0511), T-0512, then T-0537 | not yet |
| [vision](../lanes/vision/RECORD.md) | 25 of 27 | Proposed. Nothing merged. Next: focus and reader on a bowed card (T-0508), the memory sum beside the browser (T-0544, new) | not yet |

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

**Changes since the last update (2026-12-29, about 13:00 UTC)**, from `python3 lanes/bom/build_bom.py --changes 0e119d7a`:

- **Added: S-089**, the air valve (Clippard EV-3-24, 24 V), 1 × $41.18 at AHE; **S-090**, its three push-in
  fittings, 3 × $3.39 at Zoro (T-0534).
- **Swapped: S-007** is the pump alone, Kamoer KVP04-1.1-24 at iColorPro, $75.20; it was the harnessed pump
  and valve set from Opulo at $40.00, which is no longer sold (T-0534, ADR-0002 Amendment 1).
- **Dropped: none.**
- **Another seller, a price in brackets where it moved** (T-0502, T-0533): S-024 the lift's wheel kits, VXB
  ($31.99 to $24.99, in stock); S-051 the joint contacts, SB Components in the UK ($7.95 to $13.00); S-003
  PiShop.us ($45.05 to $38.50); S-011 the air tube, white, Pneumatic Depot ($28.59 to $11.55); S-033 eBay
  ($0.77 to $2.99); S-064 another Newegg shop ($27.70 to $29.66); S-020 ServoCity; S-072 Mouser; five small
  screw lines to Monster Bolts (F-004, F-007 to F-010, together $25.67 to $16.66; F-010 is a pack of 10, not 100).
- **Price or count only:** S-015 $2.96 to $3.82 (a price break gone); S-073 the glue is another make, two
  packs at $4.59 (was one at $4.49).

**Queued, and each may add or change a line before the order:**

- The valve's two screws (T-0541, before the order).
- The magnets may move to a seller already in the order, saving about one parcel (T-0514).
- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- The four rows no reader could open, and those due in January (T-0540).
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,544.53 | **$1,624.37**, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,704.88 for 105 lines | **$1,784.72 for 107 lines**, before shipping (about $290 `[assumed: $10 a paid parcel]`, 32 sellers, 3 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,492.32 for 92 lines | $1,566.16 for 92 lines `[derived: build_bom.py, on the order page]` |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 60 lines, $1,259.95 | 62 lines, $1,336.88 |
| One more column, as a kit | $77.01; $126.11 alone | $82.64; $131.16 alone |

**How sure the prices are.** More than 70 of the lines were read again on 2026-12-29 (the order page gives each line's page and
date). Four rows could not be opened by any reader and keep older dates (S-069, F-014 to F-016); the oldest passes 30
days on **2027-01-09**, and T-0540 reads them or moves them before then. The order page's "Re-read before
ordering" list says for each line what to look at: among them Adafruit first for S-051 (back in stock there it
saves the UK parcel and about $20), whether AHE ships to you, and that SB Components shows no stock count.
The pump's ports, plug and starting current are `[assumed]` until B-002.

**Decided and still unpriced: none.** Tools the guides ask you to own, not lines: a soldering iron, a
multimeter, feeler gauges (0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including
1.5 mm, calipers; the order page's tool list is generated from the guide.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen
lines that must all hold at one commit. The last finished reading was at midday ([run 52510887327](https://github.com/TylerGauntlett/magic-slot/actions/runs/52510887327)): every
automatic check green at one commit, 10 lines met. It was started again tonight at commit eb9c9292
([run 52618612050](https://github.com/TylerGauntlett/magic-slot/actions/runs/52618612050)); the table below is the midday reading corrected by hand for what
today's merges showed. The job ends red on purpose while any line is unmet.
**The road now:** the thirteen boxes (T-0524, T-0535, T-0536), the valve's screws (T-0541), the wire channels
(after your B-006 Part A), the guides' open steps and their cold read, the guide pages pinned last, and the
list of what stays unproven (OP-14), written when the rest holds.

| | Line | Now |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met:** G2 ticked, the six interface documents frozen (C-2344) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met at commit e36f1164 in this run**, the first with the calibration that brings down the whole head; run again at the commit that is declared |
| OP-3 | No part is a box | **met for printed parts:** all drawn things in cad's list are designed. Still to draw: the channels and plug pockets in the bases (T-0309, after B-006 Part A) and the valve's screw holes (T-0541). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met by the script, not by hand:** every bought part has a model and a parts-list line, but 13 of the 55 are boxes of the right size, and the script reads only one of the two lists that place parts (T-0537) |
| OP-5 | Every position stated once | **met:** all 47 parts and runs the drawing places take their place from it (T-0475). Nine parts the drawing's list holds no instance of are still typed in two places and held equal by a check (C-2378) |
| OP-6 | The full collision check, bought parts included | **met:** green on the drawn parts with 93 bought parts as obstacles, no interference, no accepted exception |
| OP-7 | The demo shows everything you asked for | **not met by hand:** all tasks from your changes are done, but O-4 asks for every bought part lifelike and 13 are boxes (T-0524, then T-0535 and T-0536; T-0512 for the script) |
| OP-8 | One priced parts list, read within 30 days | **met until 2027-01-09:** 110 rows, nothing unpriced, every bought part has its row; T-0540 reads the rows due in January |
| OP-9 | Print files and a print plan | **met**, and the two reservations of last night are gone: the two bins are in their right colours and the list holds six black spools (T-0506) |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** both installs on the Pi OS image are green, but the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages. Closed by publishing and pinning them once more, as the last change; the card data's pin is looked at with it (T-0538) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand, read when the other lines are met. Written today: the spare cable's coil (T-0503), the app on the tower's screen (T-0521), where card data comes from (T-0500). Not written or behind an open mark: the air tubes (T-0414, after the order), what T-0309 draws, B-007 and the print plan in the guides (T-0510), the calibration's new time (T-0523), the new valve's mounting (T-0541). No cold read yet |
| OP-12 | The bench tests can start the day parts arrive | **met:** both pages name only parts on the list. Left for the day itself: their six scripts have run only against stand-ins, not on a Pi; the lift rig needs two seats from cad and a config file from fw |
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
  two-piece joint frame under 1.5 kg, one plug apart stopping the machine. Print no joint frame before Part B's step 3.12, and not before T-0509 has said whether the rail stays up with a column open.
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
before 2026-12-30 is stale. **B-002's first step now reads the pump's and the valve's labels before power (the pump has a right way round).** Its rig needs printed pieces not drawn yet (T-0528). **B-002:** step 10 sends you to step 38 (how far a held card hangs, and now how far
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

**C-2438 to C-2488 are the newest (the reviewer's 12 merges and this run's three); start with the calls of T-0534 (the pump and the valve, up to C-2485), C-2471 (card data only with a release), C-2442 (60 s before the machine says the controller does not answer), and C-2487 (what holds the order point).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2489** | The run that takes 11 minutes, not ten (T-0507) | Keep the 110 round trips and correct the words | 97 round trips, which take ten minutes | One number on B-007 and one in TH-F14 |
| **C-2490** | How the machine gets its normal acceleration back (T-0507) | One more line to paste, before the service starts | Restart Klipper, or let the service set the limit at every start | One line on the page |
| **C-2491** | Where the check runs (T-0507) | In `service moonraker`, 7.5 min longer | A workflow of its own, with a second install | Move one file and one line |
| **C-2492** | Where the focus goes (T-0508) | 2.0 mm beyond a flat card, the middle of every height a held card's face may have | 2.5 to 3 mm, where most computed cards lie; a fully bowed card's edges would then be softer | One number |
| **C-2493** | Fix the outline's size here (T-0508) | Two defaults of the camera adapter changed in this pull request, though it is `app`'s file | Propose both to `app` and leave the known loss in until then | One number each |
| **C-2494** | No bowed step in B-001 (T-0508) | Row A4's range of focus stands for it | A card over two sticks on the stand: about ten minutes more for Tyler, and a bend nobody has measured | One step on the page |
| **C-2495** | When CI calls the bow too costly (T-0508) | Red at more than 3 names lost in 100 `[assumed]`; lost printings only reported | A mark on certain printings too, which move by several in 100 between runs of different cards | One constant in `real_eval.py` |
| **C-2496** | Step 19.8's tape, now that the lids are seen to hold the rail (T-0509) | Keep it as a steadying strip until the bench has tried the rail without it | Drop the step now: shorter, but resting on a drawing alone | One step and one sentence |
| **C-2497** | Where B-006 tries it (T-0509) | Part C, step 4.11, on the built wall: the task said Part B, but no frame may be printed before Part B's last step, and the lids and bins that hold the rail are only there in the wall | A rig of one frame and a lid in Part B: earlier, but it leaves out the socket and column 1's lid | Move one step |
| **C-2498** | How much room a bin needs past a post's plate (T-0509) | 2.0 mm by the script, 4.0 mm on the bench (measured before the bin moves) | The full 6.0 drawn | One constant and one row |
| **C-2499** | What the guides call a step of B-007 (T-0510) | "Reading 1.1 of B-007": the pages turn "step 1.1" into a link to the guide's own step 1.1 | "B-007 step 1.1", with the checker and the page builder taught to leave it alone | Two patterns and about 25 lines |
| **C-2500** | Which steps name B-007 (T-0510) | Every place where it is read | Only the nine that T-0481 listed | Delete ten lines |
| **C-2501** | Reading 1.1, taken while the screw goes in (T-0510) | The line stays at the step's end; the guide's start says to look for it first, and the line says to turn the screw back if it already sits | A line before **Do** in those three steps | Three lines |
| **C-2502** | Figures from the print plan in chapter 0 (T-0510) | None: it points at the plan | Copy plates, hours and grams, held by a test | One paragraph and a test |
| **C-2503** | Whether the manifest shows the main figures (cost, rows, plates) (T-0511) | No: it links the page that gives each, so you click once for the price | A generated block with the figures, rebuilt by every pull request that changes a price or a part | A small script; the check's rule on figures then excepts that block |
| **C-2504** | Where the check stands (T-0511) | A script of its own in `lanes/sys/`, run as a step of `release checks` | An eighth check inside `release_checks.py`, which is qa's and long already | Move one file |
| **C-2505** | How to make the room (T-0524) | Pack every mesh tighter and leave every shape as cad cuts it | Coarsen the largest printed pieces (`COARSE_TOL`), which makes their rounds look faceted | One line a part in `cad/assembly.py`; both can be done together |
| **C-2506** | Whether to draw the parts coarsened by T-0453 finely again, now that there is room (T-0524) | Left as they are; the 60 kB a bought part's file may take still holds some of them | Smooth rounds on the printed ones (`beam_root`, `bin_base_board`, `track_cart`) | Delete names from `COARSE_TOL` |
| **C-2507** | When the build warns (T-0524) | Below 300,000 bytes, five bought parts at their full size | Warn later, or fail | `PAGE_WARN_BYTES` in `demo/build.py` |
| **C-2508** | Where the holes are drawn (T-0539) | 10.0 mm and 5.1 mm, the pattern's own step and size | The picture's 9.98 and 9.91 | One constant, `MID_HOLE_X` |
| **C-2509** | The six small slots along two edges (T-0539) | Still left out: nothing drawn meets them, and the blueprint's page has about 18 kB left | Draw them, so the plate looks as bought | A few lines, once T-0524 has made room |
| **C-2510** | The wheel's size while VXB gives none (T-0539) | Keep the other maker's 23.9 × 10.23 mm, now `[assumed]` | Ask VXB, or draw from the pictures | Two constants after B-002 step 45 |
| **C-2511** | Where the cable labels come from (T-0540) | The maker's own shop, $24.99 plus an unstated shipping cost: CI can read it | The maker's eBay listing, $34.29 with shipping free, which no reader opens live | Edit one row; the eBay listing is kept as the substitute |
| **C-2512** | The thread locker's old date (T-0540) | Keep Zoro and the read of 2026-12-26 | Move to JD Industrial Supply, $6.49 and readable, for one more parcel, about $10 `[assumed]` | Edit one row; that shop is now its substitute |
| **C-2513** | The pump (T-0540) | Stay at iColorPro, $75.20 | Buy the same part in India through a forwarding service, untested and not returnable | Edit one row |
| **C-2514** | Which way the regulator lies on the page (T-0535) | Printed face to the back: the only way it nearly fits today's seat | Face to the front, which would show it standing in two stops | One rotation in `demo/components.json`; cad's new seat decides it |
| **C-2515** | What to do about a part that is larger than the box its seat keeps (T-0535) | Draw it at its real size, leave the box as cad has it, and say so here and in the report | Enlarge the box now, which would report a misfit until cad moves the seat | One line in `demo/components.json` |
| **C-2516** | Which way the 24 V adapter lies on the table (T-0535) | Its cord's end toward the jack, so the lead can be drawn whole | Leave it, with a lead that ends in the air | One rotation and two runs in `demo/components.json` |
| **C-2517** | How the control board's connectors get their heights (T-0535) | `[assumed]` usual ones, since they meet no other part | Measure the maker's STEP model in a CI job | One job and a few numbers in `skr_mini_e3.py` |
| **C-2518** | Colours (T-0535) | The Pi's supply white, the control board black, the Pi green, all `[assumed]` | Black supply | One line a model |
| **C-2519** | A stop during the machine's first moves (homing, counting) (T-0545) | As any stop: up to 10 s for the move to end, then the program leaves | Cut the first moves short at once | A check inside `Machine`'s start-up; a few lines, and the state machine's document |
| **C-2520** | A second Ctrl-C while the program is stopping (T-0545) | Ignored; it leaves within the limits above | The second one ends it at once | One line in `stop()` |
| **C-2521** | A program asked to stop before it was whole (T-0545) | Exit status 0, so systemd does not start it again | A status of its own | One line, and the unit |
| **C-2522** | Read every wording, or make the reports use one (T-0512) | The script reads them all; no lane rewrites anything | One fixed phrase that `board.py validate` enforces, which would still need these patterns to spot the others | Move the patterns to `board.py`; reports unchanged |
| **C-2523** | Whether an out-of-date sentence outside the demo report may hold the order point (T-0512) | Yes: a report Tyler reads should not say a drawn part is not drawn | Read only the demo report's section, and let the docs and mech sentences pass | One condition in `not_shown_notes` |
| **C-2524** | Dated status notes above a report's first section (T-0512) | Never read, even if still true | Read them, and forbid the words there as since 2026-12-29 (C-2437) | One condition in `not_shown_notes` |

<!-- calls:previous -->
The run before: C-2438 to C-2488, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` did not change** since midday's page.

Decisions and interfaces that changed since then (the six interface documents are Frozen since 2026-12-28; each
change below is a value or a sentence with a change-log line, no new name, shape or pin):

- **ADR-0002 (pick and air), Amendment 1 (T-0534):** the pump is Kamoer's KVP04-1.1-24 and the valve
  Clippard's EV-3-24, both with a published 24 V rating. **ICD-02 (electrical)** follows in values and wiring
  notes: no pin or output changed. The 0.15 s to grip leaves the valve and its fittings out until T-0541.
- **ICD-03 (firmware), sections 2, 3 (b), 3 (c), 4, and ICD-05 section 3.11 (T-0519):** words and one time
  limit (the service waits 60 s for the four travel commands); no command, error text or status name.
- **ICD-05 (the catalog and the service), sections 2, 3.4, 3.9 (T-0499):** one column of the service's own
  table may be empty; outside the freeze (C-2343).
- **ADR-0018 Amendment 1:** a dated line with the covers' drawn weights and forces (T-0505).
- **ADR-0025 decision 4** says the screen's backlight "dims"; as built it goes fully off (a call in T-0521's
  finding; the decision's text is unchanged).
- **From midday, unchanged:** ADR-0027 Amendment 6 (the cart's check on every fifth level change), ICD-03
  section 6 (b) (how the calibration searches), ICD-05 section 3.8.
- Still behind: ADR-0016 Amendment 3 says "a drop of thread locker" where the guide coats and dries
  (T-0509); ADR-0006 and ADR-0013 say "matte black" where ICD-06 says plain black (ICD-06 wins); the app,
  ICD-04, the state machine and the manual give the calibration's old time (T-0523); ICD-02 section 6
  quotes an old price for the joint contacts (T-0543).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
