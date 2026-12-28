# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-27 about 19:00 UTC, R-20261227-1757-synthesizer (12 merges by the reviewer since this morning's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing new needs a decision, and no gate (G4, G5) is ready for you.** The one bench test that design
   work before the order waits on is still **B-006 Part A** (section 4; nothing to buy, two prints, about
   2 hours): the wire channels and plug pockets in the bases are drawn after it (T-0309). B-004, B-005 and
   B-003 can also be run with nothing bought. The parts-list lane's report, `lanes/bom/RECORD.md`, can be
   read as it stands; no other lane report is ready for a final read.
2. **Two things from this morning's page are put right:**
   - **The app can start "Add a column" and "Empty a column"** (More › Columns, T-0479). Each asks once more
     before the machine moves. Tried through the buttons on the simulated machine.
   - **The photo station can be built as drawn** (T-0478). The light strips' wires are soldered to the strips
     at the bench instead of clipped, so the machine has about 80 soldered joints where the electrical
     report said 76; its rule (solder only where a connector does not fit) stands. The strip clips already
     on the parts page are now for bench test B-001 only. B-001 tells whether a strip bears the iron.
3. **Found in these merges and not yet put right:**
   - **The track motor's shaft is pushed sideways with 24 N when the cart jams, and the motor's own sheet
     allows 21 N** (T-0372; normal running needs 5.8 N). Nothing checked it. A task settles whether that is
     acceptable in a jam or the pinion must move (T-0486, new). The motor is on the parts page.
   - **The cable chain along the track has 1.1 mm of straight run left when four columns are joined and the
     cart is at its hard stop; an earlier sum said 31 mm** (T-0393). It still reaches and nothing drawn
     changed, but a chain cut one link short would not.
   - **Calibrating the wall does not judge its last reading of a pocket**, so a damaged pocket can pass
     (T-0368). The fix is a task (T-0483) and now stands before gate G2 (C-2252).
   - Still open from this morning: by an estimate the pick head may let a flat card hang 2 to 3 mm where
     1.2 mm fits (T-0482; B-002 step 38 measures it).
4. **One change you will notice when you use it: the machine now moves by itself.** When a card was left
   in a scratch pocket (a cancelled job, a restart), the machine waits a minute with nothing to do and then
   puts it back where it came from, covers on and trays in, nobody asking (T-0384; C-2234 to C-2238). You can
   cancel it. The alternative is to leave such cards until the next job. The manual does not say so yet
   (T-0449). Also merged: a jam on the retrieved or reject tray is checked by a touch and a trial pick once
   the tray is back (T-0364); long lists in the app come 50 at a time with "Show more", and Review says in
   a sentence why a card was not recognised (T-0383); the machine answers under `card-catalog-2.local` when
   your network renames it (T-0388); a pulled USB cable, a tray pulled out under a held card and a tray
   seated at a slightly different height each time are all played in simulation (T-0381, T-0397, T-0368).
5. **The parts lists: no line added, dropped or swapped (section 3).** Everything on the page is still
   **$1,679.89** for 105 lines. **The design has not reached the point you named** ("fully integration
   tested and plans finalized"): gate G2 is not met. Four of the six interface documents are ready (three
   this morning); one of the tasks before G2 is in review and three are waiting, now first in their queue.
   Of the 14 order-point lines, 7 are met and 5 are not (this morning's reading; nothing that holds one of
   the five has merged since). This page will say at the top when all fourteen are met.
6. **Calls you may want to look at first (section 5 and `human/calls/CALLS.md`):** C-2234 to C-2238 (the
   machine tidies by itself), C-2226 (the pump does not stop by itself when the control board loses its USB
   link; it runs until a person or a restart stops it), C-2213 (the strips' wires soldered), C-2219 ("Empty a
   column" offers every column from 3 on, not only the last), C-2230 (50 rows a page), C-2252 (one more task
   before G2). **Still standing from earlier updates:** a power cut with the cart half out of the tower on
   the bottom level ends in an error and a move by hand (C-2102); every printed part black (C-2142) from
   Printed Solid at $24.99 a spool (C-2141); the control board cannot be reached by hand once the machine
   is closed (C-2081; the alternative is a hatch); the pump's seat is drawn after the order (C-2205); thin
   margins where the tower meets the first column (0.03 to 0.12 mm, B-003 measures); "Stop now" is held for
   1 second (C-2084); the three guides in a browser: https://tylergauntlett.github.io/magic-slot/guide/
   (drafts, C-2098); one setting only you can change (C-212): require a pull request on `main`, and then if
   you like the checks `validate task board` and `release checks`; filing 100 cards takes 30.4 minutes on the
   simulated clock against your "about 30" (C-2055).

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
watching it: https://tylergauntlett.github.io/magic-slot/play/ (section 0, item 9).** Both are published from
`main` by the `demo` workflow. Its newest finished run built and published them at commit 5242e268 (run 52141908120,
2026-12-27 about 17:40 UTC), every job green, the README's pictures included; the run for the newest commit (a change to the simulation's tests only) was still going.
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address).

**What changed on the page with these merges:** the photo station shows the strips' soldered leads, the two
connectors on end beside the regulator and the camera on its four screws (T-0478); the playground's app has More ›
Columns, "Show more" in Search and the reasons in Review, and its tower screen has the words for the tidy-up.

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
- **In the playground:** a decklist cannot be pasted (T-0438); a reload starts over (T-0439); a column cannot
  be added to its machine yet (T-0440); Stop now over an open tray still asks for the lid (proposed); writing a card off, photos and the screen's dim time are not served. What is
  not real is listed in `demo/play/README.md`. The page needs Scryfall's picture host and Pyodide's CDN.

**Collision check:** green with **no** listed conflict; it fails when any drawn part is left out of it
(T-0222). Its tightest pass is 0.2 mm, between the mast's chain and the end cap's top gusset, only with the
cart against its hard stop. Wires and tubes are not in that check; separate checks fail when a drawn part
stands in the cables' way over the cart or on the lift (T-0443). It also lowers the top rail onto the wall the
way the guide's first build does (T-0326), **and now moves the prop along the way the page plays (T-0334).**

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
decision changed; one headline *figure* did: the electrical report's count of soldered joints is about 80, was
76 (item 2 above). **bom has no open task left: its report can be read as it stands.** elec has one task left.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 69 of 77 | Proposed. **Merged, five: columns from the app; a jam on a tray checked; pages and reasons in Review; the tidy-up; the renamed host.** In review: T-0398. Next, all before gate G2: T-0454, T-0463, T-0483. Look first at C-2234 to C-2238, C-2218 to C-2223 | not yet |
| [bom](../lanes/bom/RECORD.md) | 24 of 24 | Proposed. Nothing queued in the lane | not yet |
| [cad](../lanes/cad/RECORD.md) | 64 of 68 | Proposed. **Merged: the photo station's wires, connectors and camera screws.** Next: the print plan (T-0473), the spare motor cable's place (T-0456). Look first at C-2213 to C-2217 | not yet |
| [demo](../lanes/demo/RECORD.md) | 24 of 29 | Proposed. Nothing merged. Next: the playground's power cut and added column (T-0440), a pasted decklist (T-0438), every position stated once (T-0475) | not yet |
| [docs](../lanes/docs/RECORD.md) | 33 of 39 | Proposed. Nothing merged. Next: both home switches (T-0419, T-0442), the manual's Review, exports and the tidy-up (T-0449), thread locker (T-0477) | not yet |
| [elec](../lanes/elec/RECORD.md) | 22 of 23 | Proposed. Nothing merged; decision 3 counts about 80 joints. Next, its last task: a stronger magnet in the cover sums (T-0459) | not yet |
| [fw](../lanes/fw/RECORD.md) | 35 of 37 | Proposed. Nothing merged. In review: T-0405 (before gate G2). Next: the motor check's words (T-0480) | not yet |
| [mech](../lanes/mech/RECORD.md) | 42 of 45 | Proposed. **Merged, two: the motors' screws and the lift's current held by a check; the home switch's setting strip, and the mechanical interface marked ready.** Next: the head's posts (T-0482), the track motor's side load (T-0486, new), T-0484. Look first at C-2241 to C-2244, C-2224, C-2225 | not yet |
| [qa](../lanes/qa/RECORD.md) | 33 of 35 | Proposed. **Merged: every assumed figure in the release says what will settle it.** Next: a bench page for the first build (T-0481), T-0485 | not yet |
| [sim](../lanes/sim/RECORD.md) | 39 of 41 | Proposed. **Merged, three: a tray seated differently each time; a lost USB cable; a tray pulled out under a held card.** In progress: T-0404. Next: a stalled track at random (T-0420) | not yet |
| [sys](../lanes/sys/RECORD.md) | 21 of 23 | Proposed. Nothing merged. Next: one stale note (T-0458), the architecture's parts figures (T-0470) | not yet |
| [vision](../lanes/vision/RECORD.md) | 23 of 25 | Proposed. Nothing merged. Next: T-0455, the camera's pale cable (T-0474) | not yet |

**Gate G2 (the agents' own) is not met (C-2253).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: no test is held back and the collision check lists no conflict; what is left is
every check green at one commit, run at the commit that freezes the documents. On the second: **four documents
are ready now** (vision ICD-06, electrical ICD-02, motion ICD-03, and since today mechanical ICD-01). The motion
one is not frozen before T-0405 (in review) and T-0483 (C-2252); the service's API (ICD-04) has four routes to
build (T-0454) and one text to correct (T-0463); the catalog's (ICD-05) is not yet marked by the app lane.
**One of this morning's four tasks is done, one is in review, and one was added.**

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-27, about 06:15 UTC)**, from `python3 lanes/bom/build_bom.py --changes d290d6d0`
(links and read dates on the order page):

- **Added: none. Dropped: none. Swapped: none.**
- **Moved, same part and price: S-030**, three solderless strip connectors ($3.87), from "in the machine" to
  "bench only": the machine's light strips have soldered leads now (T-0478); the clips serve B-001.
- **Reworded, same part and price:** F-008 (the M2 × 10 screws also hold the camera, four of the pack),
  S-060 (the lever connectors join the strips' leads, not clips), S-068 (the black 24 AWG wire also makes
  the strips' leads, 1.4 m; still count its strands on arrival).

**Queued, and each may add or change a line before the order:**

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
| **The machine itself** (every priced line used in the finished machine) | $1,471.20 for 93 lines | **$1,467.33 for 92 lines** (S-030 is bench only), none unpriced |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 58 lines, $1,085.02 | see the order page (B-001 gained a part row, T-0478) |
| One more column, as a kit | $77.01; $126.11 alone | unchanged |

**How sure the prices are.** No price was re-read in this run. The oldest read
(2026-12-04) passes 30 days on 2027-01-03, a week from now; from then every line older than 30 days is
re-read before ordering. On the order page's "Re-read before ordering" list: the plug lead's own page, the reed
sensor's US price, Mouser's price for the regulator, the idler bearing's flange and whether the T-nut seats in
V-slot. Many prices rest on one session's read, because those sellers' pages refuse the automatic reader. The
wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974).

**Decided and still unpriced: none.** Tools the guides ask you to own, not lines: a soldering iron, a
multimeter, feeler gauges (0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including
1.5 mm, calipers; the order page's tool list is generated from the guide.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. `python3 meta/order_point.py` on this run's tree: **1 met, 5 not met, 8 it leaves to a person
or to the hand-started job** (unchanged). The hand-started job that reads the rest last ran this morning at commit
2ee5a1cd ([run 52063082292](https://github.com/TylerGauntlett/magic-slot/actions/runs/52063082292)): 7 met, 5 not
met, 2 left to a person. It was not started again (C-2254): nothing that holds one of the five unmet lines has
merged, so the table below is that reading with this run's notes. **Not met: OP-1, OP-5, OP-7, OP-9, OP-10; four
have a task, and OP-10 is closed by one publish at the end.**
**Moved toward the point since the last update:** the photo station is drawn to the last screw, so the print plan
can start (T-0473); the mechanical interface is ready; the app can grow the wall. **Still the longest road:** gate
G2 (one task in review, three waiting), then the print plan, the wire channels in the bases (after your B-006
Part A) and the guides' open chapters.

| | Line | Script | Now |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: the whole-process run holds no test back; four of six interface documents are marked ready; four tasks stand before the freeze, one of them in review (section 2) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | **met at commit 2ee5a1cd in this morning's run**; run again at the commit that is declared |
| OP-3 | No part is a box | by hand | **Met in this morning's run: all 199 drawn things were designed** (the lens's film has its holder, the leftover finger is gone; T-0472). **The photo station's last pieces are drawn (T-0478).** Still to draw: the spare motor cable's place (T-0456), the channels and plug pockets in the bases (T-0309, after B-006 Part A). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | by hand | **met in this morning's run:** all 51 bought parts have a model and a parts-list line |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo (T-0475) |
| OP-6 | The full collision check, bought parts included | by hand | **met in this morning's run:** green on the drawn parts with 95 bought parts as obstacles, no interference, no accepted exception |
| OP-7 | The demo shows everything you asked for | not met | the script reads one note in the sys report that names a task since finished (T-0458 settles it); **the app starts "Add a column" now (T-0479)**; the playground's follow-ups are tasks (section 0, item 9) |
| OP-8 | One priced parts list, read within 30 days | by hand | **met in this morning's run:** 108 rows, nothing unpriced, every bought part has its row. The oldest price read passes 30 days on 2027-01-03 |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder (T-0473, which can start now) |
| OP-10 | Firmware and Pi software at draft in the release folder | by hand | **not met:** both installs on the Pi OS image are green and the board's firmware has its download address (T-0356), but the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages, because guide tasks merged since (two more tags today, T-0394). Closed by publishing and pinning the pages once more, as the last change before the order point |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: the photo station, an added column on the table; the setup guide read cold (T-0355). Not written or behind an open mark: both home switches (T-0419, T-0442), the air tubes (T-0414, after the order), the thread locker's steps (T-0477), what T-0309 draws, the spare motor cable (T-0456), the manual's Review and exports (T-0449) and "Open column 2" (T-0462). The assembly guide and the manual have had no cold read |
| OP-12 | The bench tests can start the day parts arrive | by hand | **met in this morning's run:** both pages name only parts on the list and every reading has a pass mark. Left for the day itself: their six scripts have run only against stand-ins, not on a Pi; the lift rig needs two seats from cad and a config file from fw |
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
step 45 reads the bought plate. The photo station's bin changed today (T-0478): print it only from files made after 2026-12-27 18:00 UTC, and it is drawn on values B-001 decides, so it is better left until B-001. Anything else for the machine: only from files made on 2026-12-27 or later (five bases and tower pieces changed on 2026-12-26 with
T-0333; bins, lids and the lift stop on 2026-12-26 with T-0465 and T-0460).

After you order: **B-001** (recognition; it gained two small prints for the lens's film, T-0472) and **B-002**
(pick rig, both stages). Neither page has a verdict; a copy printed before 2026-12-27 is stale. **B-002 changed
in order: step 10 sends you to step 38 (how far a held card hangs) before the 500 cycles (T-0471).** It takes
the board's firmware file from the release page now (T-0356). Stage 1 also needs five small printed parts
(T-0060) and assumes a soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board, a
kitchen scale and a scale that reads to 5 kg. **B-002 step 23 (a tray's height at each closing) gets a new pass mark with T-0481; if you run it before, write the readings down and leave the verdict.** B-001 gained a part row and a trial piece for soldering a strip (T-0478). A bench page for the first build is a task (T-0481).

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2207 to C-2255 are the newest (the reviewer's 12 merges and this run's four); start with C-2234 to C-2238 (the machine tidies by itself after a minute), C-2226 (the pump does not stop by itself when the board loses its USB link), C-2213 (the light strips' wires soldered), C-2219 (which columns "Empty a column" offers), C-2230 (50 rows a page), C-2241 to C-2244 (the track chain's thin room), C-2252 (one more task before gate G2) and C-2253 (G2 not ticked).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2256** | A retrieved or reject tray that a card was taken from, out after a power cut, with the card found nowhere (T-0398) | Doubt that tray: the card may have fallen back on it, while the catalog says it is missing | Do not doubt it, and trust the person's search for the loose card | One condition in `_not_found`; without it a card that fell back is an error nobody is told of |
| **C-2257** | An unread card set down on the reject tray, with the feed tray then out (T-0398) | Logged, and the reject tray doubted: only the feed pile could say whether one card or two came | Log it with no doubt | One condition in `_recover_steps`; a double there would then pass unseen |
| **C-2258** | A tray pulled and pushed back between two reads of its switch (T-0398) | Counts as out in recovery, as at the destination: not touched, and a loose card is asked for | Touch it, though its seat may be a card's thickness off | One condition; the first gives a prompt that may be needless |
| **C-2259** | Whether the motion document allows calibrating with cards in the pockets (T-0405) | Yes, up to a full pocket, as the service and the manual already do | Ask the person to empty the wall first: safer if a card can be nudged, and hopeless with 3,000 cards | A sentence in three documents and a check in the service |
| **C-2260** | Whether ICD-03 stays marked ready to freeze (T-0405) | It stays: words, one row for a value already read, no command or limit changed | Withdraw it until someone else has read the new text | One line |
| **C-2261** | How the suite cancels (T-0404) | `Jobs.cancel`, the function `POST /jobs/{id}/cancel` calls, pressed with the card in the air | Over HTTP: closer, but it needs the web packages and threads this workflow does without | `harness.cancel_at`, one function |
| **C-2262** | The minute of quiet before the service tidies up (T-0404) | Skipped: it is the service's own clock, not the twin's, and its length is `software/service/test_tidy_job.py`'s | Wait it out on a fake clock | `World.left_alone`, one method |
| **C-2263** | A person asked what they took off a tray that is not the list's (T-0404) | Empties it and feeds the cards in again | Puts back what they took: truer for a slip of the hand, but only possible when a card was taken and not added | One branch in `Person.attend` |
| **C-2264** | When the lift's switch is picked (T-0419) | In chapter 0, before any wire is on, by measuring all ten with calipers | Take any switch and exchange it if it cannot be set: no measuring, but a new switch then means new wires through both chains | One step's text |
| **C-2265** | Where it is fitted (T-0419) | At the end of chapter 12, on the bare root block, its coil of wire riding along until chapter 16 | In chapter 16, where its wires are laid: no coil in the way, but under the beam's edge, and that chapter is full | Two steps move |
| **C-2266** | What the builder does if none of the ten clicks high enough (T-0419) | Buy another pack (about $30) | Fit the highest anyway: the beam may then touch a lid at home | One sentence |
| **C-2267** | A builder who cannot hear or feel the click (T-0419) | Only the fingertip on the case; the way through the setup guide is out | A meter on the switch's plug at the board, which would keep a base open until then | One sentence |
| **C-2268** | A list with lines that name no card in the binder (T-0438) | Take the others, list those | Refuse the whole list, as the app does | A few lines in `VM.decklist` |
| **C-2269** | A line whose set and number the binder has not, but whose name it has (T-0438) | The binder's own printing of that name, without a remark (the box's note says so beforehand) | List it as not found | A few lines in `VM.decklist` |
| **C-2270** | Sideboard, commander and companion (T-0438) | Go to the hand with the deck; maybeboard and tokens do not (the reader's rule, ICD-04 2e) | The main deck only | A filter in `VM.decklist` |
| **C-2271** | More cards in hand than a tray takes (T-0438) | Set down what fits, keep the rest | Refuse, as before | Two lines in `play.js` |
| **C-2272** | Photos in the MVP (T-0454) | Built as ICD-04 2f has them | Drop the route and `photo_url` for the MVP; Review then shows only what the card may be, not the card | Small: `Station.photo` returns None and nothing is kept |
| **C-2273** | Where a photo's file is named (T-0454) | A table of its own, `service_photo`; `ident_log.image_ref` stays empty | Fill `image_ref`: that log is never changed, and a check of a sure card adds no row to it | Small: fill it as well when a reading is logged |
| **C-2274** | When a check's photos count (T-0454) | At its floor, when it is known which card each was; a check that stops and is not gone on with changes none | At once, card by card, and wrong for two cards that are swapped at the floor | Small, one condition in `Machine._log` |
| **C-2275** | A photo that cannot be written, or a card that is full (T-0454) | The card is filed without one, and the log says so | Stop and ask a person | Small |
| **C-2276** | A card written off and later fed in again (T-0454) | A new card, with a new number | Bring the old one back to life | Medium: the search for a missing card would have to look at written-off ones |
| **C-2277** | How often a job checks that the cart is where it thinks (T-0420) | At the start and after every 50 cards: 25 s more per 100 cards filed | Every 25: a quiet stall found twice as soon, 59 s more, further past your 30 minutes | One constant |
| **C-2278** | Where the check is worth most (T-0420) | After every stuck card a person has cleared, about 9 s while they stand there | Only when a cover came off, as today | One line |
| **C-2279** | How the simulated person clears a stuck card in the tests (T-0420) | By taking a cover off, also at a front tray, so the suite stays green on today's service | By drawing the tray out, which fails today; the study does it and counts | One word per test, once the service homes |
| **C-2280** | How chapter 14 makes room for the switch (T-0442) | Its three belt preparing steps move to the end of chapter 13, where the plate is still loose in the hand | A chapter of its own: every chapter after it gets a new number | Three steps move back |
| **C-2281** | How the setting is proved after tightening (T-0442) | With the 1.6 mm drill bit from chapter 12 beside the 1.5 mm key, a check to 0.1 mm | Only "pressed on the stop, let go 5 mm forward": easier to pass, but a switch set too close is not noticed and its lever is pushed too far | One step's text |
| **C-2282** | How the builder notices the click (T-0442) | With the meter on the switch's wires | By ear, as D6 has it: no meter, but the fingers are busy and the click is faint | Two steps' text |
| **C-2283** | How the reach lies while the switch is set (T-0442) | On its back on a cloth, the beam standing up, a finger pressing the head onto the key | Upright on the table, with the key held in from below | One sentence |
| **C-2284** | What a returning visitor meets (T-0439) | Their machine starts at once, no question | The question "Which machine?" with "Go on with yours" first | One line in `play.js` (`onFound`) |
| **C-2285** | A link with `?start=800` opened by somebody who has a machine kept (T-0439) | It replaces theirs without asking, once it has started | Ask first, or keep one machine for each `?start=` | A question in `onFound`; several machines need a key in the store |
| **C-2286** | "Start over" (T-0439) | Asks once to confirm, then a new empty machine | No question, or back to "Which machine?" | One line in `play.js` |
| **C-2287** | Cards in the visitor's hand (T-0439) | Not kept; the binder has no end of them | Keep them too | A third value in the store |
| **C-2288** | Storage that fails in mid-session (T-0439) | Keeping stops and the page says so; the last whole state stays and a reload goes back to it | Delete it, or keep trying | A few lines in `worker.mjs` (`stopKeeping`) |
| **C-2289** | Where Stop now sits on the machine's Home (T-0463) | A red button fixed at the bottom edge, always in sight | At the end of the page, where it scrolls away; quieter to look at | One line in `app.js` |
| **C-2290** | A sensor that could not be read (T-0463) | Answer once, and only if it comes back look for a loose plug, in the user guide | The whole way to the Pi's plugs on the screen; too long for the 5-inch screen, and a hand in the machine for what may be a single bad read | One text, held in three places by a test |
| **C-2291** | A `cancelled` fault (T-0463) | Shown, saying that nothing is wrong, with the button | The app answers it by itself, so the machine moves with nobody pressing anything | A few lines in `app.js` |
| **C-2292** | The camera's button with cards on the retrieved tray (T-0463) | Grey until the tray is emptied, also after a calibration that failed | Allow it: the new cards land on the old ones | One condition in `app.js` |
| **C-2293** | How far off a pocket's last reading may be before calibration stops (T-0483) | 0.8 mm: no sound wall of 200 stops at the assumed errors, and the worst pocket accepted is 0.81 mm, a hair over the ±0.75 mm placing budget | 0.7 mm: worst 0.69, inside the budget, but two to three times as many sound walls stop when prints or touches are worse than assumed | One number, one ICD-03 sentence, three pinned counts |
| **C-2294** | Whether the stop also tells the person the pocket's place and what to do (T-0483) | Yes, in the message itself, in the app's words | The pocket's number alone, as the other stops do | One sentence |
| **C-2295** | Whether ICD-03 stays marked ready to freeze (T-0483) | It stays: the rule is the service's, no command, limit or status value changed | Withdraw it until someone else has read it | One line |
| **C-2296** | What the 50 cards are counted from (T-0489) | From the last `HOME` of any kind, across jobs: one after a jam or a cover counts too, so fewer are sent for nothing | From the start of each job, whatever homed in between | A few lines |
| **C-2297** | Whether the time told before a list includes these checks (T-0489) | Yes, so "about 7 minutes" stays true | Leave it out: about 8 s short on every list | A few lines |
| **C-2298** | A feed tray that reads empty (T-0489) | No check before the last look at it; it stays owed for the next card | Always check: about 16 s at the end of a filing of exactly 50 or 100 cards | One condition |
| **C-2299** | Whether gate G2 is met after these 12 merges (synthesizer) | Not ticked: four of six interface documents are marked ready; ICD-04 and ICD-05 are not yet marked by app (T-0491, new, priority 2). Everything else the notes named before the freeze is merged (T-0405, T-0454, T-0463, T-0483, T-0489) | Freeze all six now, since no open decision is known in either document | One task; the freeze is one commit after it |
| **C-2300** | What G2's freeze still waits on (synthesizer) | Only app's mark on ICD-04 and ICD-05 (T-0491), which also decides the one field proposed for ICD-04. It does not wait on T-0487, T-0431, T-0447, T-0451 (T-0491 says which of them touches a frozen row) or T-0494 (a reading of the track's switch on a level change: a frozen document can take it by the README's rule) | Wait for every open app and fw task that may add a sentence to an interface document | A change after the freeze needs its change-log line and its consumers named |
| **C-2301** | Which follow-ups of these notes become tasks (synthesizer) | Four: T-0491 (app, the two marks), T-0492 (sim, the wall that ends with a missing card that never existed; sim had no ready task and app holds five), T-0493 (sim, a held card hangs where it was picked), T-0494 (fw, the track's switch on a level change). One criterion added to T-0449 (docs). Kept as proposals: the app's screens for the photo, Write off and the dim time; the other calibration stops' wording; moving an unreadable Klipper variables file | Make every proposal a task, or give the missing card to app as the finding proposed | Four task files; T-0492 hands app a written-out scenario if the fault is the service's |

<!-- calls:previous -->
The run before: C-2207 to C-2255, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed since the last update.** The architecture's
parts figure is behind the register (it says $1,310.84 over 89 rows and calls the filament unpriced; the
register prints $1,467.33 over 92 with nothing unpriced): T-0470 corrects it and it will be listed here then.
**R10 (the wall grows by a column) can be used from the app since T-0479**; the requirement did not change.

Decisions and interfaces that changed since the last update (all six interface documents are still Draft):

- **ICD-01 (mechanical): marked ready to freeze** (T-0393). The X home row says what the switch is set with;
  section 4 names the hanging card's two marks.
- **ICD-03 (motion), still marked ready:** section 3 (c) has one more row, a stop that came while Klipper was
  starting (T-0381). Section 6 (b) changes twice more before the freeze (T-0405, T-0483).
- **ICD-04 (service API):** a request for cards or for Review without `limit` gets 50 rows, not all (T-0383);
  a job kind `tidy` (T-0384); `409 tray_open` and `loose_card`'s tray (T-0364); the host names it answers
  under (T-0388). **ICD-05 (catalog):** `ident_log.reason`, two `read_reason` columns, `service_job.kind` `tidy`.
- **ICD-02, ICD-06:** unchanged, still marked ready.
- **Dated corrections, no decision changed:** ADR-0003, ADR-0016, ADR-0027 section 4 (T-0372). Elec's report:
  about 80 soldered joints and soldered strips where it said 76 and clips (T-0478).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
