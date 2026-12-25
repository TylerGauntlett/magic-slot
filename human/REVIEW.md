# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-25 about 08:30 UTC, R-20261225-0748-synthesizer (13 merges by the reviewer since last night's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing new needs your hands or a decision.** No gate (G4, G5) and no lane report is waiting for you. The
   bench work you can do with nothing bought is the same four pages (section 4): B-004, B-005, B-003 and B-006
   Part A. None of them changed.
2. **The playground now has real cards with their real pictures, and can start filled (item 9):
   https://tylergauntlett.github.io/magic-slot/play/** It asks which machine to switch on: a new one, one
   holding 800 cards, or one holding 2,000 (T-0437). The cards are real printings of the three decklists,
   with set and collector number; your browser loads each picture from Scryfall and the simulated camera
   reads those pixels (T-0436). In the app, Review can be confirmed, any card corrected to any printing, and
   the collection or a deck saved as a Moxfield CSV or a plain list (T-0441). Still to come: pasting a
   decklist (T-0438), keeping a session over a reload (T-0439), a power cut and an added column (T-0440).
   **Two calls to look at first: C-1971,** Wizards' card pictures appear on the published page, under their
   Fan Content notice and with a Scryfall credit, and none is stored in the repository (one line of the
   workflow takes them off again); **and C-1985,** Review ticks nothing by itself, unlike the wireframe.
   Known: a correction is undone if the camera misreads the same card again (T-0446, in review); a filled
   machine starts with nothing in Review, because its cards were read from drawn pictures while the page was
   built. This run could not open the page (the session's network refuses the address); the automatic
   browser test runs a whole session on it.
3. **The parts lists changed by two lines (section 3): the cable chain was swapped and a second, smaller
   chain added, +$19.27.** S-039 is now a chain whose links open (igus E2.10.10.018.0, $38.00; it was a
   closed chain from VXB at $49.93), and S-083 is new, the mast loop's 7 × 7 mm chain (igus E04.07.015.0,
   $31.20). Nothing was dropped. Needed lines are now **$1,365.87** (was $1,346.60), everything on the page
   **$1,524.13** for 101 lines (was $1,504.86 for 100), before shipping and tax; igus is the 33rd seller.
   The line that was known to be wrong is mended, and both chains are drawn as bought (T-0445).
   **The design has not reached the point you named** ("fully integration tested and plans finalized"): gate
   G2 is not met and most of the fourteen order-point lines are open. This page will say at the top when all
   fourteen are met.
4. **The one-touch fault found yesterday is mended (T-0430).** Where a touch decides where a card is, it is
   believed only near a height it could find; otherwise the pocket is touched twice more, and if that does
   not settle it the pocket is marked in doubt. The whole-process run has no test held as "must fail" any
   more. What is left of gate G2 is the six interface documents (section 2).
5. **Found in these merges, each now a task:**
   - **A new machine's first homing runs at the end of the software install (setup guide step 3.6), before
     anyone has checked which way a motor turns or that a home switch reads.** The step warns the reader.
     T-0448 (new, next in its lane) adds a check by hand before anything homes.
   - A machine whose wall was never calibrated now refuses every job that moves cards and says what to do
     (T-0426, merged; C-1956).
   - Three of the five stretches of cable over the cart, and the wires on the lift, are still held by
     nothing (T-0443, being worked on). The pump's seat waits for the pick-rig bench test (T-0413).
   - The user manual names a screen the app does not have (T-0449, new).
6. **Other calls in these merges you may want to know about, each one you can override (section 5):**
   - **The architecture's cost now reads "about $1,311 at the prices read so far"** where it said about $710,
     and a shelf should be planned **271 mm** deep at the tower, the screen's frame included (C-1998 to
     C-2000; section 6).
   - **The mast's cable chain stays 7 × 7 mm, full at 5 % play where its maker asks for 10 %** (C-1990): the
     next size bends too wide for the room.
   - **The air under the deck over the track chain is 0.6 mm; the check's limit was lowered from 1.0 to
     0.5 mm to pass** (C-1992). The alternative raises both decks by 0.4 mm.
   - **The three trays each belong to one opening, told by a letter on the magnet** that stays in sight on
     the lip (C-1963 to C-1966); their switch wires are pulled through with a piece of filament.
   - **The Moxfield file says Near Mint and English on every row** (C-1987), and "the whole collection" is
     the cards in the machine plus the cards out in decks (C-1988). That Moxfield accepts the file is
     `[assumed]`; one import tried by you would settle it, whenever you like.
   - **The scratch pockets are one on each level** (pockets 2 and 8; C-1993), which brings a first deck pull
     to just under the 10 hours aimed at, on assumed speeds.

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
    that starts filled with 800 or 2,000 cards (T-0437), and Review, corrections and exports in the app (T-0441).

    **Calls you can override** (all in ADR-0030): its own page, not a mode of the replay; the app polls once a second in
    the playground and reads `/events` on the Pi; real card pictures on the published page, loaded from Scryfall by
    your browser (C-1971); a new machine starts empty with its wall already calibrated (C-1958), so its first job is "Calibrate the
    camera". **Checked in CI, not from the session:** the page's download of Pyodide from its CDN. The session could not reach
    it and ran the page against a local copy of the same release; the `demo` workflow's browser test then ran a whole
    session against the CDN on pull request #539 and passed (run 51658755705).

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. **To use the machine instead of
watching it: https://tylergauntlett.github.io/magic-slot/play/ (section 0, items 2 and 9).** Both are published from
`main` by the `demo` workflow. Its last finished run built and published them at commit da47b71b (run 51741618677,
2026-12-25 about 07:30 UTC, green). That includes everything below but the choice of a filled machine (T-0437, merged at
fc2f4f56), whose run was under way when this was written and may take 35 minutes. This run could not open the pages (the session's network refuses the address).

**What changed on the page with these merges:** in the playground, real cards and pictures, the choice of a new or
a filled machine, and Review, corrections and exports in the app; in the walk-through, both cable chains at the
size bought, the mast loop's taller foot, and the scratch pockets one on each level.

**Where the page is behind the design:**

- The drawn cables pass through four drawn pieces over the cart (T-0444), and nothing yet holds three of the
  five stretches there (T-0443).
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is as before (T-0413).
- The printed prop that holds things while a column goes on is not shown (T-0334). The growing wall is shown
  from two columns to three; a four-column replay is proposed, not a task.
- The wall-end switch's lever is drawn at rest while the machine counts the wall (demo, proposed). The home
  switch's lever is shown pressed only at home (T-0218).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug (T-0309, after your B-006), the lens
  polariser's holder and the light strips' leads (cad, proposed) are not drawn. About half of the bought parts
  are still plain boxes of the right size.
- The guide pages are not beside the demo yet (T-0303); the guide's new steps ask for pictures nobody has drawn yet (demo, proposed).
- **In the playground:** no real card has yet been seen to land in Review by a test (the finding reckons about
  three in four of a real deck would, for their reprints); a decklist cannot be pasted (T-0438); a reload starts
  over (T-0439); writing a card off, photos and the screen's dim time are not served. What is not real is listed
  in `demo/play/README.md`. The page needs Scryfall's picture host and Pyodide's CDN when you open it.

**Collision check:** green with **no** listed conflict, both cable chains included at their bought sizes over the
whole travel at two, three and four columns. Its tightest pass is 0.2 mm, between the mast's chain and the end
cap's top gusset, only with the cart against its hard stop. Wires and tubes are not in that check; a separate
check fails when a drawn part stands in the cables' way over the cart.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** One headline was
amended, following your own request: the playground's cards are real printings with their pictures (demo,
decision 6; ADR-0030 Amendment 1). No lane has finished its tasks, so none is at "report ready for final review".

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 60 of 71 | Proposed. **Merged, three: no card job on a wall never calibrated; a deciding touch is repeated when it lies between two answers; Review, corrections and exports.** Next: keep a correction when the camera misreads again (T-0446, in review). Look first at C-1985, C-1956, C-1967 | not yet |
| [bom](../lanes/bom/RECORD.md) | 20 of 23 | Proposed. **Merged: cable chains that open, one for each loop.** Next: the cover wire, connectors and nine pieces of switch wire (T-0284), thread locker (T-0350), fewer sellers (T-0214). Look first at C-1952 to C-1955 | not yet |
| [cad](../lanes/cad/RECORD.md) | 56 of 61 | Proposed. **Merged, two: both chains drawn as bought with the mast loop's taller foot; the travel lip stated once.** Next: hold the cables between and after the chains (T-0443, running). Look first at C-1990, C-1992 | not yet |
| [demo](../lanes/demo/RECORD.md) | 20 of 28 | Proposed. **Merged, two: real cards and pictures in the playground; a machine that starts filled.** Next: a pasted decklist (T-0438), a session kept over a reload (T-0439). Look first at C-1971, ADR-0030 Amendment 1 | not yet |
| [docs](../lanes/docs/RECORD.md) | 28 of 33 | Proposed. **Merged, three: the board tray and the Pi's cord; the trays and their switches (a new chapter 15); installing the service and opening the app.** Next: the chains and the cut lengths (T-0424, in review), both home switches (T-0419, T-0442), the manual's Review and exports (T-0449). Look first at C-1963 to C-1966, C-1981 to C-1984 | not yet |
| [elec](../lanes/elec/RECORD.md) | 20 of 22 | Proposed. Nothing merged. Next: the station's lights (T-0240), reaching the Pi's plugs (T-0300) | not yet |
| [fw](../lanes/fw/RECORD.md) | 30 of 34 | Proposed. Nothing merged. Next: **motors and switches checked by hand before the first homing (T-0448, new)**, a guide release that matches today's guides (T-0329), the board's firmware as a download (T-0356), two sentences of the motion interface (T-0405) | not yet |
| [mech](../lanes/mech/RECORD.md) | 38 of 41 | Proposed. Nothing merged. Next: the tower standing low (T-0247), the lift's current read from its file (T-0372), the X home switch's setting strip (T-0393) | not yet |
| [qa](../lanes/qa/RECORD.md) | 26 of 31 | Proposed. Nothing merged. Next: thresholds for the new bench rows (T-0239), a cold read of the setup guide (T-0355) | not yet |
| [sim](../lanes/sim/RECORD.md) | 34 of 41 | Proposed. **Merged: the scratch pockets one on each level.** Next: a stalled track at random (T-0420), a tray pulled under a held card (T-0397). Look first at C-1993 | not yet |
| [sys](../lanes/sys/RECORD.md) | 18 of 20 | Proposed. **Merged: the architecture's cost and depth (section 6).** Next: stale lines in three decisions (T-0220). Look first at C-1998 to C-2000, C-2005 | not yet |
| [vision](../lanes/vision/RECORD.md) | 18 of 22 | Proposed. Nothing merged. Next: a camera job that fails when it should (T-0221), the station's offset and the calibration (T-0325) | not yet |

**Gate G2 (the agents' own) is not met (C-2005).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: no test is held back any more (T-0430) and the collision check lists no conflict;
what is left is to show every check green at one commit, which is run at the commit that freezes the documents.
On the second: the vision document (ICD-06) is ready; the motion one (ICD-03) is marked ready but lacks one row
until T-0405; the mechanical one needs two tasks (T-0247, T-0393; the scratch pockets are off its list), the
electrical one three (T-0240, T-0300, and T-0443, C-1950); the service's two (ICD-04, ICD-05) are not yet marked
by the app lane, and T-0446 still changes one of them.

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-25, about 00:30 UTC)**, from `python3 lanes/bom/build_bom.py --changes 224ea296`:

- **Added, one line: S-083**, the mast loop's cable chain, igus E04.07.015.0: 7 × 7 mm inside, crossbars that
  split open, bend radius 15 mm, 1 m (60 links, 13 used) for **$31.20**
  `[verified: https://www.igus.com/product/series-E04, 2026-12-24]`.
- **Swapped, one line: S-039**, the track loop's cable chain. Now igus E2.10.10.018.0, 10 × 10 mm inside, links
  that open, 1 m (50 links, 30 used) for **$38.00** `[verified: https://www.igus.com/product/series-E2-10, 2026-12-24]`;
  it was a closed chain from VXB at $49.93. The seller's page says "generally ships within 2-3 weeks" for both
  chains, and does not say what it charges for shipping or a small order.
- **Dropped: none.** VXB stays in the order for three other lines; igus is new, so one more parcel.
- **Reworded, same part and price, three lines:** F-008 and F-009 (M2 × 10 screws and M2 nuts; now also the mast
  loop's foot, two each) and S-076 (cable ties; now also the four ends of the two chains and the wires at their
  connectors).
- The order page's tool list changed in one word: the Torx screwdriver for the board tray's screws needs a bare
  shaft of 65 mm (was 50). Nothing bought changes.

**Queued, and each may add or change a line before the order:**

- A 2-pin plug lead for each column's sensor wires (Molex 2181130204, one a column, three in the first build;
  its US price is not read yet), the cover loop's wire lengths and tape, **nine** 3 m pieces of switch wire
  (the register has seven) and four packs of lever connectors instead of three (all T-0284).
- Thread locker for the joints that take a drop, the beam's two screws, washers and nuts in the register's
  texts, and the lift screw's row, which still says 182 mm where the design cuts it to 175 (T-0350, T-0284).
- Whatever holds the cables over the cart (T-0443) and the pump (T-0413), if it is bought and not printed.

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,346.60 | **$1,365.87**, all in O-003 |
| Only if you do not own one | $16.56 | $16.56 |
| Optional lines | $141.70 | $141.70 |
| Everything on the page | $1,504.86 for 100 lines | **$1,524.13 for 101 lines**, before shipping (about $310 `[assumed: $10 a paid parcel]`, 33 sellers, 2 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,291.57 for 88 lines | $1,310.84 for 89 lines; 3 decided lines unpriced, so not yet a total |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 54 lines, $987.19, 25 sellers | unchanged |
| One more column, as a kit | $62.96; $95.94 alone | unchanged; the plug lead is not in it yet |

**How sure the prices are.** Two prices were read since the last update (S-039 and S-083, 2026-12-24, by their
task); none was re-read. The oldest read (2026-12-04) passes 30 days on 2027-01-03, nine days from now; from then
every line older than 30 days is re-read before ordering. The reed sensor's US price is listed under "Re-read
before ordering". Forty-eight prices ($556.76) rest on one session's read, because those sellers' pages refuse
the automatic reader. The wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974). The grey
spool's substitute was not re-read (C-1187; T-0214).

**Decided and still unpriced, three lines** (the page lists them under "Not priced yet"): the cord grommet; PLA
filament other than the grey (about 3 kg at the assumed fill, under 9 kg if printed solid; $22.99 a kilo read);
one spool of PETG. Tools the guides ask you to own, not lines: a soldering iron, a multimeter, feeler gauges
(0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including 1.5 mm, calipers; the order
page's tool list is generated from the guide.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. `python3 meta/order_point.py` on this run's tree: **1 met, 6 not met, 7 it leaves to a person
or to the hand-started job** (the same counts as the last update). The hand-started job has run once on `main`
(T-0225: run 48686220295 at commit bb880b3) and not since. It reports; it declares nothing.

| | Line | Script | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: the whole-process run no longer holds any test back (T-0430); one of six interface documents is ready as it stands (section 2) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | met at commit bb880b3 in the recorded run (T-0225); run again at the commit that is declared |
| OP-3 | No part is a box | by hand | not met. Drawn since the last update: both cable chains as bought, the mast loop's foot to fit. Not drawn: what holds the cables over the cart (T-0443), the pump's seat (T-0413), the channels and plug pockets in the bases (T-0309), the polariser's holder and the strips' leads (cad, proposed) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model; the cable chains now carry the sizes read on the seller's pages |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo; the travel height is now worked out in one place (T-0197) |
| OP-6 | The full collision check, bought parts included | not met | the list of accepted conflicts is empty on `main`; the script judges it from the hand-started job's output at the declared commit |
| OP-7 | The demo shows everything you asked for | not met | one lane report (sys) still carries a "not yet shown in the blueprint" note; the playground's remaining follow-ups are tasks (section 0, item 2) |
| OP-8 | One priced parts list, read within 30 days | not met | 3 lines unpriced; the reed sensor's US price is marked to re-read; the plug lead is not on the list yet (T-0284). The cable chain's line is right now |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder |
| OP-10 | Firmware and Pi software at draft in the release folder | by hand | rests on the three install checks being green at the declared commit. The board's firmware has no download address (T-0356); a first homing with no check before it (T-0448) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: the board tray and cord, the trays and their switches, installing the service and opening the app. Not written or behind an open mark: both home switches (T-0419, T-0442), the chains and chapter 0's cut lengths (T-0424, in review), the air tubes (T-0414), the wires' way through the bases (T-0309), an added column on the table (T-0363), the manual's Review and exports (T-0449), the setup guide's first filing (proposed). No cold read by a second reader (T-0355) |
| OP-12 | The bench tests can start the day parts arrive | by hand | the pick-rig page is behind in the rows T-0239 holds: the stall limit (5.8 kg, not 6.1), the X home switch, the lift nut's size, the mast's cable loop, the driver's name, what counts as "held", the control board's thickness, the Pi supply's plug, and a tray switch its step 31 still moves though it is now fixed; the photo station's rows have no thresholds yet |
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
  minutes of your time. The files did not change; a piece already printed is still a fair test.
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print, then measure): `human/bench/B-003-tolerance-coupon.md`. Nine files
  (T-0312): seven as before and two small ladders, one for bridges and one for overhangs. If the slicer says
  over two hours, step 3 says what to leave off.

**Also possible any time, at a computer:** save a deck from the playground as a Moxfield CSV and try to import it
at Moxfield; that it is accepted is `[assumed]` (T-0441). Tell any chat what happened.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

**Do not print yet:** the block that carries the reach and the lift nut (P-028). The nut it grips is measured
with calipers first, and the nut comes with the order (B-002); the block changed twice on 2026-12-24 (both home
switches, T-0417 and T-0418). The mast loop's foot (P-035) was redrawn for the chain the order buys (T-0445): print
it only from files made after 2026-12-25. The cart bridge (P-030) is printed after B-002 step 45 reads the bought plate.
The input/output bin: only from files made after 2026-12-24 (T-0415 opened it for the tray wires). The tower's
base carries the X home switch's stem and the cord's slot; no bench page prints it.

After you order: **B-001** (recognition; three prints, the frame from files made after 2026-12-22, T-0312) and
**B-002** (pick rig, both stages). Neither page has a verdict. **A copy of B-002 printed before 2026-12-24 is
stale:** stage 1 has three new steps on a table with no motor (46 weighs the reach belt, 47 hears its note
under a known weight, 48 hangs 3 kg from each end of the printed clamp for ten minutes). Its prints: the pick
head and its mount (the mount twice) from one build of the files made after 2026-12-24 late (T-0417 changed the
mount), and one bay of the input/output bin from the same build. Stage 1 also needs five small printed parts
(T-0060) and assumes a soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board, a
kitchen scale and a scale that reads to 5 kg.

**B-002's page is still behind the design in the rows T-0239 holds:** step 39 (c) says the lift may push
6.1 kg, and the figure is 5.8 with two more readings after it (T-0358); step 45 does not yet set the X home
switch; the lift nut's caliper check is not a step yet; it does not run the mast's cable loop; it names a
driver the machine does not use; and it does not yet ask for the control board's thickness or the Pi supply's
plug and cord, which the bases were drawn on `[assumed]` (T-0412); and its step 31 still moves a tray switch
that is now fixed in its seat (T-0428). None of it matters before parts arrive.

Proposed and not yet written into a page (T-0239 takes most): the camera cable's bends; whether the cup lifts
or reads vacuum on a bare tray floor (T-0382); how long the pump may hold a card while a tray is out (T-0377);
Stop now with a card on the head; how far a tray sits off its last seat when put back (±0.5 mm is `[assumed]`,
and the service relies on it); **touch noise (TH-H2), which now sets how often a deciding touch is
repeated (T-0430)**; whether a tray switch stays back in its seat without glue; holding the cart by hand until the track motor skips (T-0369); the raised ring
on the lift motor's face (T-0374); whether the lift stays where your hand leaves it, which decides whether one
person can set its home switch (step 19); the reach's home switch clicking before its stop, and the spread of
its zero over 20 homings.

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-1952 to C-2006 are the newest (the reviewer's 13 merges and this run's two); start with C-1971 (Wizards' card pictures on the published playground), C-1985 (Review ticks nothing by itself), C-1956 (a machine never calibrated refuses card jobs), C-1967 and C-1968 (when a deciding touch is repeated, and when the pocket is doubted), C-1990 (the mast's cable chain stays full at half the play its maker asks for), C-1992 (a clearance limit lowered from 1.0 to 0.5 mm), C-1998 to C-2000 (the machine's cost and depth as the architecture now states them), C-1987 and C-1988 (what the export files say), C-1993 (a scratch pocket on each level), C-2006 (a new task guards the first homing).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2007** | When the track chain goes in (T-0424) | After the lift is on the mast, filled on top of the rail and pushed under the decks from the lift tower's end | Before the deck closes, as the task says: easy to lay, but then eight wires must be pulled through it lengthwise round its bend | Two chapters' steps reordered |
| **C-2008** | Where the steps stand (T-0424) | Two chapters of their own, so nine chapters change number | Spread over chapters 13 and 16: no renumbering, but over the limit of 12 steps | A renumbering by script |
| **C-2009** | When the lift's and the track motor's cables are plugged in (T-0424) | On the bench in chapter 7, coiled on the loop arm | In the wall, where the lift motor's socket is hard to reach | Two steps moved |
| **C-2010** | The coil of spare motor cable (T-0424) | On the board deck's right end | In the empty third base, where the cart's chain runs behind it | One sentence |
| **C-2011** | A reading fits both a corrected card that belongs in the checked pocket and a lost card of the printing read (T-0446) | The corrected card: it is expected there, and the camera has made this mistake on it before | The lost card, which would undo the person's correction | One cost in `_rematch` and one line in `_pick_found` |
| **C-2012** | A card of the misread printing comes in while the corrected card is out (T-0446) | It is taken for the corrected card | A new card, which would undo the correction each time a corrected card comes back from a deck | One line in `_known` |
| **C-2013** | A sure reading of a printing that was only a candidate, while the confirmed card is out (T-0446) | A new card | The confirmed card, so a newly bought other printing would be filed as the old one | One line, `_said_before` |
| **C-2014** | A card made by mistake during a check (T-0446) | Removed from the catalog for good | Listed as missing, for a person to write off | One line in `_reseat` |
| **C-2015** | Where the regulator is bought (T-0214) | Jameco, $20.50, read today, one line there and shipping 4 January | Mouser, already in the order, $20.10, but the only readable copy of its page is two months old | One row; saves a parcel |
| **C-2016** | Idler bearings with rubber seals (T-0214) | West3D F623-2RS, 8 for $6.32 | VXB's F623ZZ as drawn, $39.99 for 10 | One row, $34 more |
| **C-2017** | T-nuts not sold as V-slot nuts (T-0214) | KB-3D's roll-in nut, 25 for $4.25 | Rat Rig's, made for V-slot, $5.24 and its own parcel | One row, about $11 |
| **C-2018** | Another grey for the photo station (T-0214) | Creality matte grey at Zoro, $31.69, no parcel | PolyTerra Fossil Gray at U.S. Plastic, $21.94 plus a parcel | One row; B-001 A9 checks either |
| **C-2019** | Which seller for the screen (T-0214) | Adafruit, $58.00, 30 in stock | SparkFun, $53.95, whose page says both "In stock" and "Backorder" | One row, $4 less |
| **C-2020** | Stop at 27 sellers (T-0214) | Only moves that change no number other lanes checked | N52 magnets, or dropping optional comparison parts | A row each, and a re-run of the cover checks |
| **C-2021 to C-2024** | how the page draws the lever, the wires and the light strips (T-0218) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2025** | Where the lift's cables rise (T-0443) | In front of the mast chain, between it and the bins (8 mm deep) | Behind the mount as written, lying low, then through a hole in the reach motor mount: the plate carries the motor, and the tube would be threaded | Two prints (P-028, P-029) and one table |
| **C-2026** | What holds the cables (T-0443) | Ordinary small cable ties round slots and tabs of the prints | Printed snap clips: no tie to cut when a wire is changed, but five shapes nobody has tested | The same five prints |
| **C-2027** | How the slot by the track motor got wider (T-0443) | A narrower post (14 mm, not 17) and the arm printed on its other side | The motor's cables outside the arm on the tower side, where the chain's mouth faces away | One print |
| **C-2028** | What keeps a machine nobody has checked from homing (T-0448) | The service is installed and waits: its unit does not start without the file the check writes | The firmware refuses `HOME` until told, which also stops a `HOME` typed by hand but touches the twin, the replay and every test | One saved variable and a refusal in `machine.cfg` |
| **C-2029** | Where the check stands in the guide (T-0448) | Chapter 4, after the firmware's version check, with no step renumbered | Before the service's install, which moves step 3.6 and all that names it | Steps moved |
| **C-2030** | The small move works with covers off (T-0448) | Yes, 5 mm at 5 mm/s and low current: the reader has to see the axis | Covers closed as for every other move, and look through the windows | One line in the macro |
| **C-2031** | A motor that turns the wrong way (T-0448) | The script turns it round in a small file of its own, and the reader looks again | The reader edits a line of `machine.cfg`, which the next install would overwrite | Delete the file, edit the line |
| **C-2032** | The check is by a person's word (T-0448) | The reader types what was seen; nothing measures it | An encoder or a second switch on each axis | Parts and wiring |
| **C-2033** | A part of the check done again (T-0448) | Stops the service and counts the machine as unchecked until all is confirmed again | Keep the old confirmation | A few lines |
| **C-2034** | Which bought parts need not be drawn before the order (T-0220) | Screws, consumables and wire, by the reason already written for each in the blueprint's list; magnets, film, feet and contacts must be drawn | Draw every screw; or exempt anything small | One table in ADR-0023 and one filter in the script |
| **C-2035** | A part drawn by the blueprint but not by cad counts for OP-8 (T-0220) | Yes; whether its place is designed is OP-3's question | Only cad's manifest counts | One condition; the cup, pump, Pi and board would then have to be placed by cad first |
| **C-2036** | OP-10's image (T-0220) | The image's files in a container, as CI runs it; a real Pi's first boot is a bench step after the order | Boot the image under `systemd-nspawn`, as first proposed | One workflow step |
| **C-2037** | ICD-04's rows 2 and 7 (T-0220) | Closed: the names are settled, only routes are missing | Open until every path has a route | One note in the freeze plan |
| **C-2038 to C-2040** | what turns the station camera's scoring job red (T-0221) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2041 to C-2043** | how the collision sweep counts and names parts that touch (T-0222) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2044** | How a replaced picture is recognised (T-0238) | The number at the end of Scryfall's address, checked on 200 kept faces a run | Keep every face's address in a third release file, as ICD-06's plan implied | One more asset and a comparison in `split`; the index format does not change |
| **C-2045** | When it runs (T-0238) | The 5th of the month, 04:23 UTC | Weekly, or after each set's release | One cron line |
| **C-2046** | What a surprise does (T-0238) | Stops red: over 10,000 faces to hash, over 1 % gone, over 2 % not fetched, over 1 % of the check changed | Carry on and let the photo gate judge | Constants at the top of `index_refresh.py`. Every picture carries a date after 2026-07-13, so Scryfall seems to have re-dated them all at once then; if it does so again, a person starts `rebuild-full` |
| **C-2047** | A picture that cannot be fetched (T-0238) | Its face is left out until next month | Keep the old hash | A few lines in `build` |
| **C-2048** | Publishing (T-0238) | The schedule publishes by itself past both gates; a hand start publishes only when asked | A person confirms each release | One condition in the `release` job. A bad release reaches no machine by itself: the install takes its pin |
| **C-2049** | Full rebuilds (T-0238) | Also need the audit gate to be published | Photo gate only, as before | One condition |
| **C-2050** | No release to measure (T-0238) | The measuring job goes red | Fall back to the old artifact, now without a checksum | Restore from git; the artifact expires 2027-03-04 |
| **C-2051** | The floor's heat mark over the track motor (T-0239) | A rise of 15 °C over the room, so 50 °C in the hottest room allowed for | `elec`'s 45 °C on the thermometer, which a cool bench would pass while a hot room failed | One row |
| **C-2052** | How long a restart may take (T-0239) | 30 s, though the service waits 120: Tyler stands there meanwhile | The service's own 120 s as the mark | One row |
| **C-2053** | When the lift motor's shaft and the screw are cut (T-0239) | After the rig, so that the motor can still go back to its seller | Before it, so that the rig tests the cut shaft in the coupler | One sentence; one cut |
| **C-2054** | Stop now with a card held (T-0239) | The same call by hand on the rig, the app's button on the first build | Block the row until a whole machine stands | One step |
| **C-2055** | Filing 30.4 min against Tyler's 30 (T-0239) | Say it is missed by half a minute and leave his number | Round it to 30 and call it met | One sentence |
| **C-2056** | The mast loop and the track motor on the bench (T-0239) | Four more machine lines marked for the bench subset, $78 if it is ever ordered alone | Leave both tests to the first build | `used_in` of four rows |
| **C-2057 to C-2059** | where the guide's new cable steps stand, and how the ties and the home switches wait until then (T-0450) | See [`CALLS.md`](calls/CALLS.md) | – | Steps moved |
| **C-2060** | Whether gate G2 can be ticked (2026-12-25 evening) (synthesizer) | No. Criterion 1: sim e2e holds no expected failure and the collision sweep now proves it leaves no part out (T-0222), but every check green at one commit is shown only by the order point workflow at the freezing commit. Criterion 2: ICD-06 and ICD-03 are marked ready (ICD-03 not before T-0405); ICD-01 waits on T-0247 (in review) and T-0393; ICD-02 on T-0240 (in review) and T-0300; ICD-04 on T-0454; ICD-05 is not marked ready by app | Freeze the documents that are ready now and the rest later; the protocol freezes all six in one commit | None: the gate is ticked when the criteria hold |
| **C-2061** | Which follow-ups of the 12 notes become tasks (synthesizer) | Three. T-0457 (sys, P2): a red scheduled run must reach the next session, since the index now publishes by itself each month and nobody reads scheduled runs. T-0458 (sys): the one note the order point's script reads against OP-7 names a task that is done. T-0459 (elec): the cover sums for an N52 magnet, which could drop one parcel. sys and elec were the lanes about to drain. Everything else stays a proposal: 25 s off a filing run (sim), a bench page for the first build (qa), the home switches' state in the twin's frames (sim), a tie's head in cad's checks (cad), Mouser's price for S-057 (bom) | Also a sim task for the 25 s by which filing onto both levels misses 30 minutes; sim holds five ready tasks and the figure rests on assumed speeds B-002 measures | A task file each |

<!-- calls:previous -->
The run before: C-1952 to C-2006, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/ARCHITECTURE.md` changed (T-0200, merged 2026-12-25); `docs/REQUIREMENTS.md` did not.** Nothing was
decided anew: the page was brought in line with what is already decided. What you would notice:

- **Cost:** the section restates the parts register and calls nothing a floor. The machine's parts are **about
  $1,311 at the prices read so far** (C-1998), where the page said about $710. It holds spares and a cord you
  may own, and three lines have no price yet; a dated copy that says the register's script is right when
  they differ (C-1999).
- **Depth:** **271 mm** front to back at the tower, the screen's frame included (C-2000); the rest of the
  wall is 254 mm deep.
- The lids carry 0.45 kg (it said about 2 kg); the photo station's place; the motion interface has fourteen
  commands (it said nine).
- It does not mention the playground or the web app yet (ADR-0030 stands beside it).

Decisions and interfaces that changed since the last update (all six interface documents are still Draft):

- **ADR-0030 Amendment 1 (demo):** replaces decision 6: the playground's cards are real printings, their
  pictures loaded from Scryfall by the visitor's browser, with Wizards' Fan Content notice (C-1971 to C-1980).
- **ADR-0016 (mech, cad):** the cable loop's note and table row carry the bought chains' sizes (T-0445).
  **ADR-0014:** dated notes on decisions 4 and 8, no change of rule. `meta/PHASES.md`: its order paragraph
  corrected (T-0200).
- **ICD-01 (mechanical):** section 3, the scratch pockets are 2 and 8, one a level (T-0196); section 5, one
  number for the travel lip (T-0197). **ICD-02 (electrical):** section 4, both chains as read on the seller's
  pages, `W11` cut to 1,900 mm (T-0423, T-0445).
- **ICD-04 (service):** a new route, `GET /printings?q=`, so the app can correct a card to any printing
  (C-1986); text for `wall_uncalibrated`. **ICD-05 (catalog):** text for corrections, for a wall never
  calibrated and for the repeated touch (section 3.6). **ICD-03, ICD-06:** unchanged.

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
