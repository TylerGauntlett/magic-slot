# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-28 about 06:00 UTC, R-20261228-0458-synthesizer (12 merges by the reviewer since yesterday evening's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing new needs a decision, and no gate (G4, G5) is ready for you.** The one bench test that design
   work before the order waits on is still **B-006 Part A** (section 4; nothing to buy, two prints, about
   2 hours): the wire channels and plug pockets in the bases are drawn after it (T-0309). B-004, B-005 and
   B-003 can also be run with nothing bought. The parts-list lane's report, `lanes/bom/RECORD.md`, can be
   read as it stands; no other lane report is ready for a final read.
2. **Put right since yesterday evening's page:**
   - **Calibrating the wall now judges its last reading of a pocket** and stops at one that is still more
     than 0.8 mm off, naming it and where it is (T-0483). The worst pocket it still accepts is 0.81 mm off,
     a hair over the 0.75 mm the placing allows; bench test B-003 tells whether 0.8 is the right mark (C-2293).
   - **A stalled track motor is asked about once.** The machine now checks where the cart really is after
     every stuck card you have cleared, before a job's first card and after every 50 cards (T-0420, T-0489).
     Before, a jam at a front tray could come back ten times and more in simulation.
   - **Both home switches are in the assembly guide** (T-0419, T-0442): which of the ten switches to pick,
     where each is fitted and how it is set, with a 1.5 mm hex key and a 1.6 mm drill bit as gauges.
   - **The app says what to look at for every kind of fault**, in the wireframes' words; a silent controller
     asks for the 24 V plug first. The machine's Home always shows Stop now (T-0463).
   - **Every route the app's interface names is built** (T-0454): a card's photo, writing a card off, the
     screen's dim time. No screen uses them yet (proposed, not a task).
3. **Found in these merges and not yet put right:**
   - **In simulation one wall in 300 ends with the catalog listing a card as missing that never existed**
     (T-0420), with or without a stall, at a touch error (0.030 mm) smaller than the one already known to
     cause trouble (0.050 mm). Nobody knows why yet. A task finds the cause (T-0492, new, first in its lane).
   - Still open from earlier pages: the track motor's shaft sees 24 N in a jam where its sheet allows 21
     (T-0486); the track's cable chain has 1.1 mm to spare at four columns (T-0393); the pick head may let a
     flat card hang 2 to 3 mm where 1.2 mm fits (T-0482; B-002 step 38 measures it).
4. **Two things you will notice when you use it:**
   - **Filing takes a little longer.** The check every 50 cards costs 25 to 32 seconds per 100 cards, so
     100 cards take about 30.9 minutes on the simulated clock against your "about 30" (was 30.4). The
     alternative is no such check: a quiet stall then misplaces cards until something jams (C-2277).
   - **The playground takes a pasted decklist and remembers your machine** (T-0438, T-0439). Paste
     Moxfield's export or plain lines; lines that name no card are listed with the reason. Close the tab and
     the next visit goes on with the same machine; "Start over" gives a new one (C-2284 to C-2286).
5. **The parts lists: no line added, dropped or swapped (section 3).** Everything on the page is still
   **$1,679.89** for 105 lines; two rows of small screws and nuts are reworded. **The design has not reached
   the point you named** ("fully integration tested and plans finalized"), but it is one step nearer:
   **gate G2 now waits on a single task** (T-0491: the app lane marks its two interface documents ready;
   the other four are). Yesterday it waited on four. Of the 14 order-point lines, 7 are met and 5 are not
   (the reading of 2026-12-27; nothing that holds one of the five has merged since). This page will say at
   the top when all fourteen are met.
6. **Calls you may want to look at first (section 5 and `human/calls/CALLS.md`):** C-2277 and C-2278 (how
   often the machine checks the cart's place), C-2293 (0.8 mm at the calibration's last reading), C-2272
   (photos are in the first machine), C-2276 (a card written off and fed in again is a new card), C-2266
   (if none of the ten switches clicks high enough: buy another pack, about $30), C-2284 and C-2285 (the
   playground starts your kept machine without asking), C-2300 (what G2 still waits on). **Still standing
   from earlier updates:** the machine tidies by itself after a minute (C-2234 to C-2238); the pump does not
   stop by itself when the control board loses its USB link (C-2226); a power cut with the cart half out of
   the tower on the bottom level ends in an error and a move by hand (C-2102); every printed part black
   (C-2142) from Printed Solid at $24.99 a spool (C-2141); the control board cannot be reached by hand once
   the machine is closed (C-2081; the alternative is a hatch); the pump's seat is drawn after the order
   (C-2205); thin margins where the tower meets the first column (0.03 to 0.12 mm, B-003 measures); "Stop
   now" is held for 1 second (C-2084); the three guides in a browser:
   https://tylergauntlett.github.io/magic-slot/guide/ (drafts, C-2098); one setting only you can change
   (C-212): require a pull request on `main`, and then if you like the checks `validate task board` and
   `release checks`.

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
    decklist (T-0438) and a machine kept over a reload (T-0439). Still to come: a power cut and an added column (T-0440). **Calls to look at first: C-1971**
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
`main` by the `demo` workflow. Its newest finished run built and published them at commit 0a3decf8 (run 52221733905,
2026-12-28 about 04:40 UTC), every job green, the README's pictures included; the run for the newest commit was still going.
Two runs before it published the pages but failed to redraw the README's pictures (re-drawn by the green run).
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address).

**What changed on the page with these merges:** the playground has "Paste a decklist" and keeps your machine
between visits; its app has the new fault texts, "Calibrate one bin" under Setup and Stop now on the machine's
Home; the guide pages have both home switches' steps.

**Where the page is behind the design:**


- The drawn cables pass through four drawn pieces over the cart, and on the lift through the top guide rail
  (T-0444). The wires and tubes on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured, and its feet are 1 mm short of it (T-0413); the spare coil of motor cable has no drawn place (T-0456).
- The growing wall is shown from two columns to three; a four-column replay is proposed, not a task.
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug are not drawn (T-0309, after your
  B-006 Part A). Every bought part is drawn and names its parts-list line; some are still simple shapes.
- The guides' new chapters ask for pictures nobody has drawn yet (demo, proposed).
- **In the playground:** a column cannot be added to its machine yet and its power cannot be cut (T-0440); Stop
  now over an open tray still asks for the lid (proposed); writing a card off, photos and the screen's dim time
  are served but have no screen (proposed). What is
  not real is listed in `demo/play/README.md`. The page needs Scryfall's picture host and Pyodide's CDN.

**Collision check:** green with **no** listed conflict; it fails when any drawn part is left out of it
(T-0222). Its tightest pass is 0.2 mm, between the mast's chain and the end cap's top gusset, only with the
cart against its hard stop. Wires and tubes are not in that check; separate checks fail when a drawn part
stands in the cables' way over the cart or on the lift (T-0443). It also lowers the top rail onto the wall the
way the guide's first build does (T-0326), **and now moves the prop along the way the page plays (T-0334).**

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
decision changed. **bom has no open task left: its report can be read as it stands.** elec has one task left.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 74 of 80 | Proposed. **Merged, five: the last four routes; every fault's "what to look at"; the calibration's last reading judged; the cart's place checked after a jam and every 50 cards; recovery reads a tray's switch first.** In progress: T-0425. Next, before gate G2: T-0491. Look first at C-2272 to C-2276, C-2293, C-2296 | not yet |
| [bom](../lanes/bom/RECORD.md) | 24 of 24 | Proposed. Nothing queued in the lane | not yet |
| [cad](../lanes/cad/RECORD.md) | 64 of 68 | Proposed. Nothing merged. Next: the print plan (T-0473), the spare motor cable's place (T-0456) | not yet |
| [demo](../lanes/demo/RECORD.md) | 26 of 30 | Proposed. **Merged, two: a pasted decklist; a machine kept over a reload.** Next: its own copy of Pyodide for the checks (T-0490), a power cut and an added column (T-0440), every position stated once (T-0475) | not yet |
| [docs](../lanes/docs/RECORD.md) | 35 of 39 | Proposed. **Merged, two: the lift's and the reach's home switch in the assembly guide.** Next: the manual's Review, exports and the tidy-up (T-0449), "Open column 2" (T-0462), thread locker (T-0477). Look first at C-2264 to C-2267, C-2281 | not yet |
| [elec](../lanes/elec/RECORD.md) | 22 of 23 | Proposed. Nothing merged. Next, its last task: a stronger magnet in the cover sums (T-0459) | not yet |
| [fw](../lanes/fw/RECORD.md) | 36 of 38 | Proposed. **Merged: the motion interface says the wall is calibrated with cards stored.** Next: the motor check's words (T-0480), the track's switch read on a level change (T-0494, new) | not yet |
| [mech](../lanes/mech/RECORD.md) | 42 of 45 | Proposed. Nothing merged. Next: the head's posts (T-0482), the track motor's side load (T-0486), T-0484 | not yet |
| [qa](../lanes/qa/RECORD.md) | 33 of 36 | Proposed. Nothing merged. Next: a bench page for the first build (T-0481), T-0485, a touch at a pile's edge in B-002 (T-0488) | not yet |
| [sim](../lanes/sim/RECORD.md) | 41 of 44 | Proposed. **Merged, two: cancelled lists; a track motor stalled at random.** Next: the missing card that never existed (T-0492, new), a held card hangs where it was picked (T-0493, new) | not yet |
| [sys](../lanes/sys/RECORD.md) | 21 of 23 | Proposed. Nothing merged. Next: one stale note (T-0458), the architecture's parts figures (T-0470) | not yet |
| [vision](../lanes/vision/RECORD.md) | 23 of 25 | Proposed. Nothing merged. Next: T-0455, the camera's pale cable (T-0474) | not yet |

**Gate G2 (the agents' own) is not met (C-2299), and one task stands before it.** It needs a whole-process
simulation passing and the six interface documents frozen. On the first: no test is held back and the collision
check lists no conflict; what is left is every check green at one commit, run at the commit that freezes the
documents. On the second: **four documents are ready** (mechanical ICD-01, electrical ICD-02, motion ICD-03,
vision ICD-06). The service's API (ICD-04) has all its routes and its texts since these merges, and the catalog's
(ICD-05) has its new tables; the app lane marks both in T-0491, which is first in its queue after the task now
running (C-2300). **Of yesterday's four tasks before G2, all four are merged.** The run after T-0491 freezes the
six documents and ticks G2 if the checks are green at that commit.

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-27, about 19:00 UTC)**, from `python3 lanes/bom/build_bom.py --changes 51e71523`
(links and read dates on the order page):

- **Added: none. Dropped: none. Swapped: none.**
- **Reworded, same part, quantity and price:** F-008 (the pack of 50 M2 × 10 screws also holds the reach's home
  switch, two of the pack; 17 used) and F-009 (the pack of 50 M2 nuts likewise, two; 13 used) (T-0442).

**Queued, and each may add or change a line before the order:**

- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- The track motor, if its side load at a jam needs a different motor or an added bearing (T-0486).
- The magnets may move to a seller already in the order if a stronger grade passes the cover sums (T-0459).
- The print plan (T-0473) fixes the number of spools; a blackening for the camera's cable or a matte black for
  the prints round the lens, if vision asks for one (T-0474).
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,519.54 | $1,519.54, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,679.89 for 105 lines | **unchanged**, before shipping (about $240 `[assumed: $10 a paid parcel]`, 27 sellers, 3 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,467.33 for 92 lines | unchanged, none unpriced |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 58 lines, $1,085.02 | unchanged |
| One more column, as a kit | $77.01; $126.11 alone | unchanged |

**How sure the prices are.** No price was re-read in this run. The oldest read
(2026-12-04) passes 30 days on 2027-01-03, six days from now; from then every line older than 30 days is
re-read before ordering. On the order page's "Re-read before ordering" list: the plug lead's own page, the reed
sensor's US price, Mouser's price for the regulator, the idler bearing's flange and whether the T-nut seats in
V-slot. Many prices rest on one session's read, because those sellers' pages refuse the automatic reader. The
wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974).

**Decided and still unpriced: none.** Tools the guides ask you to own, not lines: a soldering iron, a
multimeter, feeler gauges (0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including
1.5 mm, calipers; the order page's tool list is generated from the guide.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. `python3 meta/order_point.py` on this run's tree: **1 met, 5 not met, 8 it leaves to a person
or to the hand-started job** (unchanged). The hand-started job that reads the rest last ran on 2026-12-27 at commit
2ee5a1cd ([run 52063082292](https://github.com/TylerGauntlett/magic-slot/actions/runs/52063082292)): 7 met, 5 not
met, 2 left to a person. It was not started again (C-2254): nothing that holds one of the five unmet lines has
merged, so the table below is that reading with this run's notes. **Not met: OP-1, OP-5, OP-7, OP-9, OP-10; four
have a task, and OP-10 is closed by one publish at the end.**
**Moved toward the point since the last update:** all four tasks that stood before gate G2 yesterday are merged, and
one is left (T-0491); both home switches are in the assembly guide; every route of the app's interface is built.
**Still the longest road:** the print plan (T-0473), the wire channels in the bases (after your B-006 Part A), the
guides' open chapters, and the cause of the card that never existed (T-0492).

| | Line | Script | Now |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: the whole-process run holds no test back; four of six interface documents are marked ready; **one task stands before the freeze (T-0491)** (section 2) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | **met at commit 2ee5a1cd in the run of 2026-12-27**; run again at the commit that is declared |
| OP-3 | No part is a box | by hand | **Met in the run of 2026-12-27: all 199 drawn things were designed** (the lens's film has its holder, the leftover finger is gone; T-0472). **The photo station's last pieces are drawn (T-0478).** Still to draw: the spare motor cable's place (T-0456), the channels and plug pockets in the bases (T-0309, after B-006 Part A). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | by hand | **met in the run of 2026-12-27:** all 51 bought parts have a model and a parts-list line |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo (T-0475) |
| OP-6 | The full collision check, bought parts included | by hand | **met in the run of 2026-12-27:** green on the drawn parts with 95 bought parts as obstacles, no interference, no accepted exception |
| OP-7 | The demo shows everything you asked for | not met | the script reads one note in the sys report that names a task since finished (T-0458 settles it); **the app starts "Add a column" now (T-0479)**; the playground's follow-ups are tasks (section 0, item 9) |
| OP-8 | One priced parts list, read within 30 days | by hand | **met in the run of 2026-12-27:** 108 rows, nothing unpriced, every bought part has its row. The oldest price read passes 30 days on 2027-01-03 |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder (T-0473, which can start now) |
| OP-10 | Firmware and Pi software at draft in the release folder | by hand | **not met:** both installs on the Pi OS image are green and the board's firmware has its download address (T-0356), but the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages, because guide tasks merged since (two more on 2026-12-28, T-0419 and T-0442). Closed by publishing and pinning the pages once more, as the last change before the order point |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: the photo station, an added column on the table; the setup guide read cold (T-0355). **Both home switches are written now (T-0419, T-0442).** Not written or behind an open mark: the air tubes (T-0414, after the order), the thread locker's steps (T-0477), what T-0309 draws, the spare motor cable (T-0456), the manual's Review and exports (T-0449) and "Open column 2" (T-0462). The assembly guide and the manual have had no cold read |
| OP-12 | The bench tests can start the day parts arrive | by hand | **met in the run of 2026-12-27:** both pages name only parts on the list and every reading has a pass mark. Left for the day itself: their six scripts have run only against stand-ins, not on a Pi; the lift rig needs two seats from cad and a config file from fw |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met. It will carry the pump's seat (C-2205) |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Do this one first if you do one: the wire
  channels in the bases wait for it (T-0309).** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2),
  nothing bought: one `bin_base_board` and one `bin_base` (the machine's columns 1 and 2; stock 0.20 mm PLA, no
  brim, no supports; the page gives filament and time, corrected on 2026-12-26 for the new snaps; `[assumed]`,
  not sliced). **Both bases changed on 2026-12-26 (T-0333, the rail snaps): a pair printed before still serves
  Part A but does not go into the machine.** If you print now, take both files from the same run of the `cad`
  workflow's `print-files` artifact, dated 2026-12-27 or later. Then join them and read, with calipers over two
  filament rods: the leaf's height, the gap between the bases (pass at 0.30 mm or less), the tooth spacing
  across the seam (±0.10 mm), the step across the seam (0.20 mm or less) and 20 latch cycles `[pass marks
  computed from assumed]`; about 2 hours. You need calipers with a depth rod, a 2 mm hex key, a sheet of paper,
  a book or block at least 15 mm thick and a strap or belt of at least 1.5 m. **Parts B and C are written now
  (T-0331) and need parts from the order:** the back sensor's clip in a rail offcut, the joined plug, the
  two-piece joint frame under 1.5 kg, one plug apart stopping the machine. Print no joint frame before Part B's step 3.12.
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

After you order: **B-001** (recognition; it gained two small prints for the lens's film, T-0472) and **B-002**
(pick rig, both stages). Neither page has a verdict; a copy printed before 2026-12-27 is stale. **B-002 changed
in order: step 10 sends you to step 38 (how far a held card hangs) before the 500 cycles (T-0471).** It takes
the board's firmware file from the release page now (T-0356). Stage 1 also needs five small printed parts
(T-0060) and assumes a soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board, a
kitchen scale and a scale that reads to 5 kg. **B-002 step 23 (a tray's height at each closing) gets a new pass mark with T-0481; if you run it before, write the readings down and leave the verdict.** B-001 gained a part row and a trial piece for soldering a strip (T-0478). A bench page for the first build is a task (T-0481). B-002 gets one more touch, at the edge of a pile of cards (T-0488), and for the held cart a count of the motor's lost steps and how far the bridge turned (T-0481).

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2256 to C-2301 are the newest (the reviewer's 12 merges and this run's three); start with C-2277 and C-2278 (how often the machine checks the cart's place: 25 to 32 s more per 100 cards), C-2293 (0.8 mm at the calibration's last reading), C-2272 and C-2276 (photos; a written-off card fed in again is a new card), C-2264 to C-2267 (the lift's home switch picked from ten), C-2284 to C-2288 (the playground's kept machine), C-2289 (Stop now fixed at the bottom of the machine's Home), C-2299 and C-2300 (G2 not ticked; what it waits on).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2302** | Whether the person is told that a card nobody asked for was among those they took (T-0425) | No: it is listed under "No deck" on the Decks screen, and nothing asks or interrupts | A message on Home naming the card, so it can be put back in the feed tray before the deck is sleeved | A new message in ICD-04 and the app; about half a day. The rule that finds the card is there |
| **C-2303** | An extra card that a later list without a deck name wanted (T-0425) | It goes out to no deck | The deck of the job that brought it, as before | One condition in `jobs.deck_of` |
| **C-2304** | What loads the page from the CDN (T-0490) | Its own daily workflow, on the published page | A job of `demo` on `main` or in its Monday schedule, on the page just built | Move one job; a slow CDN would then turn `demo` red on `main` |
| **C-2305** | How often (T-0490) | Every day | Once a week, with the pruning of pictures | One cron line |
| **C-2306** | Where the copy comes from (T-0490) | The CDN's own files, five tries each | The whole release from Pyodide's GitHub page, or a copy kept as a release of this repository | One function; the first run after a new version, or after GitHub drops an unused copy, still needs the CDN once |
| **C-2307** | How the wrong order is prevented (T-0431) | The screen asks the person to keep the cards until the doubted pockets are checked | Intake matches a card against what a doubted pocket lists: nobody has to wait, but a second copy of a common card would be taken for the listed one, and a pocket then called right would be silently a card short | `_known` and its tests; the words can stay |
| **C-2308** | How firm the advice is (T-0431) | Advice only: an intake is not refused while a pocket is in doubt | Refuse intake until the check: no false *missing*, but a doubted pocket may stand for weeks and would stop all filing | One refusal in `jobs.py` and a code in ICD-04 |
| **C-2309** | Where it is said (T-0431) | On the doubted tray, on a loose card while a pocket is in doubt, and on every doubted wall pocket that lists cards, because the tray's item closes while the cards are still in hand | On the tray only, as the task asks: fewer words on the wall pocket's card | A few lines in `app.js` |
| **C-2310** | How a column can be added when the picture is three wide (T-0440) | A third choice of machine, a two-column starter; at three columns the page says no more can go on | Draw a fourth column by copying the third, which cad's manifest and the collision checks do not have | A wider manifest from cad, then `DRAWN_COLUMNS` |
| **C-2311** | Pulling the plug (T-0440) | One button cuts the power and gives it back | Two buttons, with the machine dark in between | A flag in `turn()` and a second button |
| **C-2312** | Who may take the end cap off (T-0440) | Anybody, whenever the retriever is in the tower, as on the real machine; the page tells them to start in the app | Only while the app's job waits for it | One condition in `VM._column` |
| **C-2313** | Which rates are offered (T-0440) | Both sets the repository states; none stays the default | Only the bench's limits, since the twin's own are made up | One entry in `rate_sets()` |
| **C-2314** | The re-verify the app starts picks its two pockets in `jobs.holds`, a file the task did not list (T-0447) | Changed there too: scratch before storage, and of each the pocket's own level first | Leave it: only the tests' re-verify would gain, and the real one would still cross the tower with every top-level card | One sort key |
| **C-2315** | A doubted scratch pocket and the one-card retrieval (T-0447) | It stops the job only if cards of the pocket being dug lie in it; otherwise the dig uses the other pocket and leaves it to its own check | Stop at any doubt of a scratch pocket, as before for the first one | A few lines in `_waiting` |
| **C-2316** | Cards an earlier job left in the other scratch pocket (T-0447) | A one-card retrieval puts those back too, as it always did for the first pocket | Put back only this pocket's cards; the tidy-up brings the rest home after 60 s | One condition in `_waiting` |
| **C-2317** | A held card set down for a count or a calibration (T-0447) | Waits on the level it came from, as the task says | The level it is going to: one trip through the tower fewer when a card changes level from top to bottom, in a rare case | Two arguments |
| **C-2318** | Whether a job says what it calibrates (T-0491) | It does, in three fields read from the request the service already keeps | Leave the app to work it out | After the freeze, an ADR; the code is a few lines |
| **C-2319** | `Job.column` for "Empty a column" too (T-0491) | Yes: the same field, already known, and a second screen can name the column | Only for calibrations | Low: leave it out again |
| **C-2320** | The job kind `resolve`, never built (T-0491) | Taken out | Freeze it as a promise | An ADR and one word in a `CHECK`, if such a job is ever wanted |
| **C-2321** | Switching a pocket off by hand (`pocket.enabled`) (T-0491) | Taken out: nothing obeyed it. A pocket nobody trusts can be marked disturbed | Keep the column for a later "do not use this pocket" | An ADR, a column and the planner's rule |
| **C-2322** | The service's own tables (T-0491) | Outside the freeze: the owner may change them with a line in the document | Freeze them with the rest, an ADR for each new working column | None: one sentence in section 5 |
| **C-2323** | Empty Scryfall columns (`set_name`, `lang`, `layout`, `released_at`) (T-0491) | Kept | Take them out until something fills them | Low now, an ADR after the freeze |
| **C-2324** | How the bundle outside the chains is drawn (T-0444) | As the 4 mm tube on its own run, `w-way-cart` and `w-way-lift`; the two loops end at the chains' mouths | One 10 mm bundle through everything, as before: it is wider than the 7.5 mm between the track rail and the track motor | Join the points again in one file; no part changes |
| **C-2325** | How far a drawn cable may stand from its way (T-0444) | 2.0 mm, the half tube the script keeps clear | 1 mm, which needs extra points at the corners of the lift motor's cable | One number in the test |
| **C-2326** | Which part the motor cables name (T-0444) | S-064, the bought 2 m cables ICD-02 counts | The motors' own 1 m leads (`w-track-motor` named S-047) | One field in each of three entries |
| **C-2327** | How settled the new runs are shown (T-0444) | Concept: cad draws no cable | Designed, since the way is held to cad's parts | One word in each entry |
| **C-2328** | When the machine cannot tell whether one card or two came, and both looks show the same name (T-0492) | It counts one, and checks both pockets; a second copy, if there was one, is found then | Count two, as before: a card that never existed can end up listed as lost | One condition in one line |
| **C-2329** | Whether to mend the wrong floors seen at 0.050 mm now (T-0492) | No: only written down, since nothing goes wrong at 0.030 mm and B-002 has not measured the real scatter | Three touches for every floor now: safer, and a longer calibration for every pocket | One app task; nothing depends on it |
| **C-2330** | Changing the service from the sim lane (T-0492) | Done here, as the task allows for a change of a few lines | Hand it to `app` as a task of its own | None |
| **C-2331** | How much of the manual follows the app now (T-0449) | All of chapters 2 to 10: Home, Decks, doubted pockets and missing cards too, and the wrong button names | Only the three marks the task names, leaving wrong names beside right ones | None; text only |
| **C-2332** | What a reader is told about "Tick the best guess of the others" (T-0449) | Use it only if a wrong printing does not matter to you | Recommend it as the quick way through a long list | One sentence |
| **C-2333** | When to answer "The pocket is right" (T-0449) | Only after looking into the pocket; "Check it" is called the safe answer | Offer both as equals; the check takes minutes, the other answer none | One table row |
| **C-2334** | What the test holds (T-0449) | Screen names, and buttons in **Do** lines | Every bold word: stricter, but many are put together by the app as it runs | One pattern in the test |
| **C-2335** | How to shorten the job (T-0495) | Cut the repeated work, one job | Split the tests over two jobs or processes | One job in `demo.yml` and its name in `meta/PROTOCOL.md`; sessions in the browser would then share a processor |
| **C-2336** | The job's limit (T-0495) | Left at 35 min | Lower it to about 20, so a hung run stops sooner | One number |
| **C-2337** | A reading that fits both a corrected card in its own place and a sure card of that printing elsewhere in the pocket (T-0451) | The corrected card, when as many cards were read as the pocket held | The other card, as T-0446 had it; right only when someone took the corrected card out and put another in unseen | One constant in `_rematch` |
| **C-2338** | Which cards the soak's person answers for (T-0451) | Every stored card that was misread or not read surely, the right best guesses too, once, after filing | Only the misread ones, or answers in the middle of jobs (`test_corrections.py` has those) | One line in `person_names_cards` |
| **C-2339** | The rates of the new table (T-0451) | One sure reading in ten wrong, 50 and 100 % answered, the camera repeating itself always or 8 times in 10 | Others; none is measured | Arguments of `soak` |
| **C-2340** | Which cover to take off for a dropped card (replaces C-1702) (T-0497) | The back cover of the column it fell near: both levels and the trough are in reach | The lid: no turning of the machine, but only the top level is in view | One line in the service, one sentence each in ICD-04 and the manual |
| **C-2341** | What the prompt says for a bottom-level card (T-0497) | It starts with turning the machine to reach behind it, and says the magnets hold the cover | Name the cover only, and leave the turning to the manual | One line in `app.js` |
| **C-2342** | Which follow-ups of these 12 notes become tasks (R-20261228-1511-synthesizer) (synthesizer) | Four, where a lane had fewer than two ready: T-0498 (app: screens for the photo, Write off and the dim time), T-0499 (app: an unread card keeps its place in a pocket check), T-0500 (app: newer card data from the app, or say it comes with an install), T-0501 (demo: take a column off in the playground). Two criteria added to T-0462 (docs). Kept as proposals: the two cures for a touch noise above 0.030 mm (after B-002), a task for the pictures job (its newest run is green), the cad build job's time | Make every proposal a task now, or none until a lane is empty | Four task files; a proposal kept costs nothing and stays in the lane's inbox |
| **C-2343** | Whether the freeze of the catalog's interface waits for the one column T-0451 wants to change (R-20261228-1511-synthesizer) (synthesizer) | No: the column is in a service_ table, which ICD-05 section 5 leaves outside the freeze, so T-0499 changes it with one line in the document | Hold the freeze until T-0499 merges | None: the change needs no ADR either way |

<!-- calls:previous -->
The run before: C-2256 to C-2301, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed since the last update.** The architecture's
parts figure is behind the register (it says $1,310.84 over 89 rows and calls the filament unpriced; the
register prints $1,467.33 over 92 with nothing unpriced): T-0470 corrects it and it will be listed here then.

Decisions and interfaces that changed since the last update (all six interface documents are still Draft):

- **ICD-03 (motion), still marked ready:** section 6 (b) says the wall is calibrated with cards stored, up to a
  full pocket (T-0405), and that a pocket's third reading more than 0.8 mm off stops the job (T-0483); section 4
  says when the service sends `HOME` (T-0489); section 2 has a row for a value already read. No command, limit
  or status value changed.
- **ICD-04 (service API), not yet marked:** every path has a route (T-0454); 2b names the tray's bay for a
  loose card and 2c has the app's words for a silent controller, a sensor that cannot be read, a cancelled
  move and a shutdown (T-0463); 2d has the calibration's new stop; 2.1 and 2b count the `HOME`s in the time
  told. **ICD-05 (catalog), not yet marked:** tables `service_photo` and `service_settings`, a `photo` column
  in two tables (3.14, 3.15); recovery's reading of a tray's switch (3.5, 3.6; T-0398).
- **ICD-02 (electrical), still marked ready:** one sentence in section 8, the guides call the lift's motor
  socket `ZM` as printed on the board (T-0419).
- **ICD-01, ICD-06:** unchanged, still marked ready.
- **No ADR changed.** ADR-0016 Amendment 4 D6 still says to tighten the reach switch's screws with the key in
  the gap, where the guide now takes the key out first (mech's inbox).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
