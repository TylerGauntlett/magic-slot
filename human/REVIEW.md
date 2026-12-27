# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-26 about 18:30 UTC, R-20261226-1734-synthesizer (12 merges by the reviewer since this morning's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing new needs your hands or a decision.** No gate (G4, G5) and no lane report is waiting for you. The
   bench work you can do with nothing bought is the same four pages (section 4): B-004, B-005, B-003 and B-006
   Part A. **This morning's caution on B-005 is lifted:** the bins' new floor edges are drawn (item 2), and
   the page says bins printed before today still count.
2. **The homing fault found yesterday is drawn out (T-0465), tested (T-0466), explained to the user (T-0467)
   and checked against the camera (T-0468).** The input/output bin has a 3.2 mm strip of floor across the
   photo station's opening, and both bins have shallower lead-ins at their seams, so the lift's home switch
   has something over it at every pocket column. The random power-cut test now stops the machine in mid-move
   half the time and finds home from every such place. On drawn stand-in pictures the strip costs no
   recognised card (real light waits for B-001). Two prints changed: the input/output bin and the plain bin.
   **One call to look at, as before: C-2102.** One place is left by decision: power cut with the cart half out
   of the lift tower on the bottom level. Finding home then fails with an error, and the app tells you what
   to do: look how high the arm stands, turn the lift's rod up to the stop and a quarter turn back, then slide
   the cart into the tower (C-2129 to C-2131). Whether a hand can do that comfortably is for the first build.
   The alternative is an automatic low-force move into the tower.
3. **The parts list grew by $141.55, almost all of it filament that was always needed and never counted
   (section 3).** Two lines added (five spools of black PLA, one of black PETG), one dropped (100 screws
   nothing uses). Everything on the page is now **$1,673.20** for 104 lines, 27 sellers, and no decided line
   is unpriced any more. **Two calls here are a matter of taste: C-2142** (every printed part black) **and
   C-2141** (Printed Solid at $24.99 a spool, not Bambu Lab's cheaper PLA). **The design has not reached the
   point you named** ("fully integration tested and plans finalized"): gate G2 is not met; four tasks stand
   before it. Read in full today at one commit, 7 of the 14 order-point lines are met and 5 are not; each of
   the five has a task (section 3). This page will say at the top when all fourteen order-point lines are met.
4. **The camera asks to be calibrated again when the photo station has moved more than 1.0 mm (T-0325;
   C-2145).** The service compares the station's measured place with the one stored at the last camera
   calibration. The alternative was 0.5 mm, which loses fewer cards after a real knock and asks more often
   for nothing.
5. **A check of a pocket that was stopped (a cover opened, a restart) goes on where it stopped** when you say
   nothing was moved, and starts over when you say cards were touched (T-0306; C-2108, C-2109).
6. **Still standing from earlier updates, each a call you can override (section 5 and `human/calls/CALLS.md`):**
   - Once the machine is closed you cannot reach the control board by hand, so the guide writes its firmware
     and proves the USB cable on the open bases (C-2081); the alternative is a hatch in a base.
   - The margins where the lift tower meets the first column are thin (0.03 to 0.12 mm on `[assumed]` print
     errors that the tolerance coupon B-003 measures); the bench mark for a hanging card is being brought to
     that budget (T-0471, in review).
   - "Stop now" is held for 1 second (C-2084). The lift stop is set by fingertip if you cannot hear the click (C-2082).
   - You can read the three guides in a browser: https://tylergauntlett.github.io/magic-slot/guide/ (drafts, C-2098).
   - One setting only you can change (C-212): require a pull request on `main`. If you turn it on you can
     also require the checks `validate task board` and `release checks`; never a check that runs only for
     some files (C-2071).
   - On the simulated clock, filing 100 cards onto both levels takes 30.4 minutes against your "about 30"
     (C-2055). Say so if it should be read more strictly, or more loosely.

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
`main` by the `demo` workflow. Its newest run built and published them at commit 606bfbf1 (run 51983278152,
2026-12-26 about 18:25 UTC); only the job that redraws the README's pictures ran out of time, and was started again.
**The three guides are beside them now: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address).

**What changed on the page with these merges:** the input/output bin shows the strip of floor across the
photo station's opening, and both bins their new seam edges (T-0465); the joint contacts, the pump's feet, the
polarising film and the gantry wheels on their axles are real shapes (T-0453).

**Where the page is behind the design:**

- **Nothing drawn holds the lens's polarising film** (T-0472, new): the film floats 1 mm over the lens.
- The drawn cables pass through four drawn pieces over the cart, and on the lift through the top guide rail
  (T-0444). The wires and tubes on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is as before, and its feet are 1 mm short of it (T-0413); the spare coil of motor cable has no drawn place (T-0456).
- The printed prop that holds things while a column goes on is not shown (T-0334). The growing wall is shown
  from two columns to three; a four-column replay is proposed, not a task.
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (showing each switch as it really stands is proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug are not drawn (T-0309, after your
  B-006). Every bought part is drawn and names its parts-list line; some are still simple shapes.
- The guide's new chapters ask for pictures nobody has drawn yet (demo, proposed). The README's own pictures can lag: the job that renders them sometimes runs out of time and is re-run.
- **In the playground:** a decklist cannot be pasted (T-0438); a reload starts
  over (T-0439); writing a card off, photos and the screen's dim time are not served. What is not real is listed
  in `demo/play/README.md`. The page needs Scryfall's picture host and Pyodide's CDN when you open it.

**Collision check:** green with **no** listed conflict. It now fails when any drawn part is left out of it
(T-0222), which found the three tray switches missing; they are in, with no interference. Its tightest pass is
0.2 mm, between the mast's chain and the end cap's top gusset, only with the cart against its hard stop. Wires
and tubes are not in that check; separate checks fail when a drawn part stands in the cables' way over the cart
or on the lift, at every height (T-0443). **New: the check also lowers the top rail onto the wall the way the
guide's first build does, and the way is clear (T-0326).**

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
changed in these merges. No lane has finished its tasks, so none is at "report ready for final review"; bom and
elec have one task left each.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 64 of 75 | Proposed. **Merged, two: a stopped pocket check goes on where it stopped; what the app says when finding home fails.** Next, both before gate G2: four routes (T-0454), the app's fault texts (T-0463). Look first at C-2108, C-2109, C-2129 to C-2131 | not yet |
| [bom](../lanes/bom/RECORD.md) | 23 of 24 | Proposed. **Merged: every decided line priced; the filament counted.** Next, its last task: thread locker (T-0350). Look first at C-2141 to C-2144 | not yet |
| [cad](../lanes/cad/RECORD.md) | 61 of 67 | Proposed. **Merged, three: the bridge and the seam edges drawn; every bought part drawn and named; faster tests.** Next: what holds the lens's film (T-0472, new), the print plan (T-0473, new), rail snaps that bend (T-0333). Look first at C-2123, C-2137, C-2140 | not yet |
| [demo](../lanes/demo/RECORD.md) | 23 of 29 | Proposed. Nothing merged. Next: the drawn cables on the free way (T-0444), a pasted decklist (T-0438), every position stated once (T-0475, new) | not yet |
| [docs](../lanes/docs/RECORD.md) | 31 of 37 | Proposed. Nothing merged. Next: both home switches (T-0419, T-0442), "Open column 2" in the manual (T-0462) | not yet |
| [elec](../lanes/elec/RECORD.md) | 22 of 23 | Proposed. Nothing merged. Next, its last task: a stronger magnet in the cover sums (T-0459) | not yet |
| [fw](../lanes/fw/RECORD.md) | 32 of 36 | Proposed. **Merged: the power-cut test stops in mid-move and knows the places with nothing over the switch.** In review: T-0329. Next, before gate G2: two sentences of the motion interface (T-0405). Look first at C-2126, C-2127 | not yet |
| [mech](../lanes/mech/RECORD.md) | 40 of 42 | Proposed. Nothing merged. Next: T-0393 (before gate G2), T-0372 | not yet |
| [qa](../lanes/qa/RECORD.md) | 29 of 33 | Proposed. **Merged: the bench page's pass marks are held to the scripts that compute them.** In review: T-0471. In progress: T-0331. Next: a cold read of the setup guide (T-0355). Look first at C-2118 | not yet |
| [sim](../lanes/sim/RECORD.md) | 35 of 42 | Proposed. **Merged: the first build's way of putting the top rail on is in the collision check.** Next: the twin's camera reading nothing when the picture is too far off (T-0335), a stalled track at random (T-0420) | not yet |
| [sys](../lanes/sys/RECORD.md) | 21 of 23 | Proposed. Nothing merged. Next: one stale note (T-0458), the architecture's parts figures (T-0470) | not yet |
| [vision](../lanes/vision/RECORD.md) | 23 of 25 | Proposed. **Merged, three: the card's outline sits on the card; a moved station ends the camera's calibration; the bridge costs no card on stand-ins.** Next: T-0455, the camera's pale cable over the photo bay (T-0474, new). Look first at C-2145, C-2146, C-2114 | not yet |

**Gate G2 (the agents' own) is not met (C-2150).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: no test is held back and the collision check lists no conflict and leaves no
part out; what is left is to show every check green at one commit, which is run at the commit that freezes the
documents. On the second: the vision document (ICD-06) and the electrical one (ICD-02) are ready; the motion
one (ICD-03) waits for one row (T-0405); the mechanical one (ICD-01) for T-0393 only, now that the homing
fault's remedy is drawn; the service's API (ICD-04) has four routes to build (T-0454) and one text to correct
(T-0463); the catalog's (ICD-05) is not yet marked by the app lane. **Four tasks and one mark stand before G2.**

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-26, about 07:00 UTC)**, from `python3 lanes/bom/build_bom.py --changes 841d3d8`
(T-0469; links and read dates on the order page, the reasoning in `lanes/bom/findings/T-0469.md`):

- **Added, two lines, both at Printed Solid (a seller the order already had):**
  - **S-086**, black PLA, 1 kg spools: 5 at $24.99 = $124.95. Every printed part but the two below. The old
    guess was 3 kg; counted layer by layer from the drawn parts it is about 4.2 kg on `[assumed]` print
    settings (C-2143). The first storage bin you print tells: over about 320 g means a sixth spool.
  - **S-087**, black PETG, one 1 kg spool: $24.99, for the parts that sit by the motors.
- **Dropped, one line: F-002**, 100 M5 × 12 screws, $8.39. Nothing drawn uses them (C-2144); bench test B-002
  uses F-020 in their place.
- **No longer a line: the cord grommet.** A printed bung closes the slot (T-0412).
- **Swapped: none.** Still 27 sellers. Colour and seller of the filament are calls C-2142 and C-2141.

**Queued, and each may add or change a line before the order:**

- Thread locker for the joints that take a drop, and the lift screw's row, which still says 182 mm where the
  design cuts it to 175 (T-0350).
- The pump's seat (T-0413), if it needs something bought. What holds the lens's film (T-0472) is printed.
- The magnets may move to a seller already in the order if a stronger grade passes the cover sums (T-0459).
- The print plan (T-0473) fixes the number of spools; a blackening for the camera's cable, if vision asks for one (T-0474).

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,377.99 | **$1,519.54**, all in O-003 |
| Only if you do not own one | $16.56 | $16.56 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,531.65 for 103 lines | **$1,673.20 for 104 lines**, before shipping (about $250 `[assumed: $10 a paid parcel]`, 27 sellers, 2 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,322.96 for 91 lines, 3 unpriced | **$1,464.51 for 92 lines**, none unpriced |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 58 lines, $1,089.62 | 58 lines, **$1,085.02** |
| One more column, as a kit | $65.90; $99.12 alone | **$77.01; $126.11 alone**, with its filament |

**How sure the prices are.** The new lines were read by their task on 2026-12-26. The oldest read
(2026-12-04) passes 30 days on 2027-01-03, eight days from now; from then every line older than 30 days is
re-read before ordering. On the order page's "Re-read before ordering" list: the plug lead's own page, the reed
sensor's US price, Mouser's price for the regulator, the idler bearing's flange and whether the T-nut seats in
V-slot. Many prices rest on one session's read, because those sellers' pages refuse the automatic reader. The
wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974).

**Decided and still unpriced: none.** Tools the guides ask you to own, not lines: a soldering iron, a
multimeter, feeler gauges (0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including
1.5 mm, calipers; the order page's tool list is generated from the guide.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. `python3 meta/order_point.py` on this run's tree: **1 met, 5 not met, 8 it leaves to a person
or to the hand-started job** (last update: 1, 6, 7; the parts-list line left "not met" because nothing is
unpriced). **The hand-started job that reads the rest ran today on `main` at commit 606bfbf1
([run 51983566354](https://github.com/TylerGauntlett/magic-slot/actions/runs/51983566354); C-2151): 7 lines met, 5 not met, 2 left to a person. Every automatic check was
green at that one commit.** It reports; it declares nothing. **Not met: OP-1, OP-3, OP-5, OP-7, OP-9; each has
a task.** **Moved toward the point since the last update:** the homing fault is drawn out, every
bought part is drawn and named, and every line has a price. **Still the longest road:** gate G2 (four tasks),
then the print plan, the last undrawn pieces and the guides' open chapters.

| | Line | Script | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: the whole-process run holds no test back; three of six interface documents are marked ready; four tasks stand before the freeze (section 2) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | **met at commit 606bfbf1 in today's run**; run again at the commit that is declared |
| OP-3 | No part is a box | by hand | not met. The job: 2 of 198 drawn things are not designed, the lens's film (nothing holds it) and a leftover release finger (both T-0472, new). Also not drawn: the pump's seat (T-0413), the spare motor cable's place (T-0456), the channels and plug pockets in the bases (T-0309). Drawn since the last update: the bridge and the bin edges |
| OP-4 | Every bought part drawn as the part it is | by hand | **met as far as cad's own check goes (T-0453):** every bought part in the drawing names its parts-list line, held by a test. **The job reads it met: all 51 bought parts have a model and a parts-list line** |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo; **now a task (T-0475, new)** |
| OP-6 | The full collision check, bought parts included | by hand | **met in today's run:** green on the drawn parts with 95 bought parts as obstacles, no interference, no accepted exception |
| OP-7 | The demo shows everything you asked for | not met | the script reads one note in the sys report that names a task since finished (T-0458 settles it); the playground's remaining follow-ups are tasks (section 0, item 9) |
| OP-8 | One priced parts list, read within 30 days | by hand | **nothing is unpriced (T-0469) and cad owes it nothing (T-0453).** **The job reads it met: 107 rows, every bought part has its row.** The oldest price read passes 30 days on 2027-01-03 |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder; **now a task (T-0473)** |
| OP-10 | Firmware and Pi software at draft in the release folder | by hand | **met in today's run** (the pin check and both installs on the Pi OS image green). The board's firmware still has no download address (T-0356) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: the board's firmware, the Pi's first start and the USB check on the open bases. Not written or behind an open mark: both home switches (T-0419, T-0442), the air tubes (T-0414), the wires' way through the bases (T-0309), the spare motor cable (T-0456), an added column on the table (T-0363), the manual's Review and exports (T-0449) and "Open column 2" (T-0462). No cold read by a second reader (T-0355) |
| OP-12 | The bench tests can start the day parts arrive | by hand | **met in today's run:** both pages name only parts on the list and every reading has a pass mark. Left for the day itself: their six scripts have run only against stand-ins, not on a Pi; the lift rig needs two seats from cad and a config file from fw |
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
  counts: do not print it again; the page gives its slightly stricter pass lines (T-0239). **The bins' floor
  edges changed today (T-0465); pieces printed before still count for this test, and the page says so.** For
  bins you mean to keep in the machine, print from files made after 2026-12-26.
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
The cart bridge (P-030) is printed after B-002 step 45 reads the bought plate. **The input/output bin, the plain bin,** the first column's lid, the tower's lid and the lift stop changed on
2026-12-26 (T-0465, T-0460): print them only from files made after that. The tower's base carries the X home switch's stem and the cord's slot; no bench
page prints it.

After you order: **B-001** (recognition; three prints, the frame from files made after 2026-12-22) and **B-002**
(pick rig, both stages). Neither page has a verdict. **Both were brought up to the design on 2026-12-25
(T-0239): a copy printed before that is stale.** B-002 now has steps 49 to 55: among them the mast's cable
loop, the track motor's heat under the floor, how long a restart takes, and "Stop now" with a card held (by
hand on the rig; the app's button waits for the first build). Its step 49 stands before the root block is
printed. On the lift rig the cables are laid in front of the chain. Stage 1 also needs five small printed parts
(T-0060) and assumes a soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board, a
kitchen scale and a scale that reads to 5 kg. B-002's page now gives the cover loop's wire as 10.95 m, and uses F-020 where it named F-002 (step 36 (j)); its pass marks are held to the scripts that compute them (T-0321). Proposed and not yet written: a bench page for the first build (qa); six things from these merges are noted for it.

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2108 to C-2152 are the newest (the reviewer's 12 merges and this run's four); start with C-2129 and C-2130 (what you do when finding home fails with the cart half out of the tower), C-2145 (the camera is calibrated again when the station moved 1.0 mm), C-2141 to C-2143 (filament: the seller, black throughout, five spools), C-2144 (100 screws dropped), C-2108 and C-2109 (a stopped pocket check goes on), C-2137 (the lens's film drawn with nothing holding it) and C-2150 (gate G2 not ticked).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2153** | Who publishes the release (T-0329) | This run started the `guide pages` publish on `main` | Leave it to a `demo` task and pin afterwards | None; a release is never replaced, a newer one is one dispatch |
| **C-2154** | When the pin is refreshed (T-0329) | Once now, then at the order point; a warning in between | Pin again after every guide edit, or fail the pull request | One word in `guide-pages.yml` (`--warn`) |
| **C-2155** | Which order-point line fails (T-0329) | OP-10 (what the Pi installs) | OP-11 (the guides cover every part) | One line in `order_point.py` |
| **C-2156** | A change of only the pages' look (T-0329) | Counts as behind | Compare the words only | A few lines in `guide_pin.py` |
| **C-2157** | How hard the top rail's snap is pulled (T-0331) | 1.5 kg of water on one rail end, twice what it carries in the machine | Only its working load: less risk to the frame, but no margin shown | One number on the page |
| **C-2158** | Which frame is tested (T-0331) | The machine's own first frame, before it is wired | A spare frame printed for the test: 26 cm³ more plastic | Print one more |
| **C-2159** | When the joint frames are printed (T-0331) | Only after one bought plug has been measured and its pocket drawn | Print early and cut the pocket by hand | None: it is an order of work |
| **C-2160** | How the cart's last millimetres are measured (T-0331) | With hex keys and paper as spacers, during assembly while the cart still lifts out | On the finished machine, where a bad reading means taking the wall apart | One step moves on the page |
| **C-2161** | Redraw the bases now, before B-006 has run (T-0333) | Yes: no print is reported, and a base printed earlier still serves the bench test | Only the socket now, the bases after B-006 | One base print (11 to 18 h `[assumed]`) if one was already made for the machine |
| **C-2162** | How the tower socket holds the rail (T-0333) | Two thin strips that print as 28 mm bridges | No snap: let the pad screw, set higher, hold the rail down | Reprint `bin_tower_top` |
| **C-2163** | A saddle's snap that breaks during the build (T-0333) | Take the piece out and go on: seven others hold the long rail | Reprint the base | None: one sentence in the guide |
| **C-2164** | One mark or two for how far a held card may hang (T-0471) | Two: 1.2 mm on any machine, up to 1.5 where the calibration shows the tower stands level enough | One mark of 1.2, which fails cards that most machines would carry | One row, one step and one line of `held_card_hang.py` |
| **C-2165** | How strict the mark is in the worst case (T-0471) | 1.2 mm: holds with the whole ±0.5 mm of lift, and with 0.1 mm of reading error | 1.3 (mech's 1.0 plus the card), which has no room for a reading error | One constant; check 7 names the pages to follow |
| **C-2166** | What tells the builder that the tower stands level enough (T-0471) | The offsets the machine stores at its first calibration, all under 0.9 mm | Measuring the tower's top against the first column with a straightedge: 0.54 mm is hard to judge by hand | A sentence in the Record row |
| **C-2167** | When the hang is measured (T-0471) | Straight after the head is mounted, before the 500 cycles | Where step 38 stood, after them, with the cycles run again if the posts change | One line in step 10 |
| **C-2168** | How the lens's film is turned and fixed (T-0472) | A printed ring with two sprung arms, turned by hand to any angle | A clamp screw (one more bought part), or a ring that drops into 10 degree teeth | Reprint two thimble-sized pieces |
| **C-2169** | What holds the cap down (T-0472) | Its own weight on the lens holder; the square keeps it from turning | Clipping it to the camera board or its screws, which loads the board | Reprint the cap |
| **C-2170** | The arm-release finger, an upgrade nobody designed (T-0472) | Taken out of the manifest | Keep it listed as an idea, which leaves OP-3 unmet | A few lines in `assembly.py` |
| **C-2171** | Where the prop's place while in use is stated (T-0334) | In `demo/grow.json`, held to cad's piece by a test | A place in cad's manifest, which would then count it as part of the wall | One number and one test |
| **C-2172** | How long the step takes (T-0334) | 2 s longer on the page (7 moves instead of 5) | The same time, with every move faster | One set of times in `grow.json` |
| **C-2173** | Where the twin gets the two limits (T-0335) | One constant in `params.py`, held to ICD-06's text by a test | Read ICD-06's text whenever the twin starts, which puts the whole document into the installer, the browser playground and about ten workflows' filters | One line, plus those lists |
| **C-2174** | How sharp the limit is (T-0335) | Read up to it, nothing past it | A chance of reading that falls with the distance, from T-0325's sweep: closer to the stand-ins, but it needs random draws and rests on drawn pictures | A few lines in `card_in_view` |
| **C-2175** | A card picked from a tray left 2 mm out (T-0335) | Its 2 mm count along the card, toward the front | Judge the cup alone | One term in `card_in_view` |
| **C-2176** | The service starts while an install is running (T-0343) | It waits at most 5 s for each folder, then starts with the index that is there | Wait until the install ends (minutes, on a slow connection), then start with the new one | One number, `LOCK_WAIT_S` |
| **C-2177** | An index installed while the service was starting (T-0343) | Used from the next start; the log says the folder was locked | The service looks again by itself and loads it | A few lines in `serve.py`; T-0324's call stands |
| **C-2178** | Two installs at the same time (T-0343) | At the index the second says so and waits for the first, however long; Ctrl-C is safe. Klipper's part of it has run by then | A time limit (first tried: 60 s; one more assumed number under `release/`, which `release checks` refuses), or a lock over the whole script | A few lines in `install.sh` |
| **C-2179** | How long the install holds the lock (T-0343) | From step 6 to its end, downloads included | Only round the renames, with the half-made folder under a name of its own | A new name in ICD-06 and both programs |
| **C-2180** | Which kind of thread locker (T-0350) | One that dries on the screw (Vibra-Tite VC-3, $6.69), because all five screws touch printed plastic and one is loosened after a jam | Ordinary blue or purple Loctite, one wet drop; its maker warns it cracks plastics | One row, $13 more for a 10 ml bottle, and the guide's wording |
| **C-2181** | Zoro calls it "High" strength where the task asked for medium or weaker (T-0350) | Went by "removable, hand tool, reused five times" and the maker's "moderate" | Loctite 222MS, sold as low strength | As above |
| **C-2182** | Whether a bottle Tyler has at home will do (T-0350) | The row says ordinary liquid thread locker is not the same thing | Count any bottle as owned and save $6.69 | One sentence in the row |
| **C-2183** | The guide's wording (T-0350) | Only the ID was put in; the steps' text is proposed to `docs` | Rewrite the four steps here, which the task rules out | None: nothing is built from the guide yet |
| **C-2184** | How the firmware is brought back after the 24 V plug was out (T-0355) | The reader types `sudo systemctl restart klipper` | `sudo reboot`, already in the guide but five minutes each time; or wait for the script to do it | Three places in chapter 4 |
| **C-2185** | The tower's lid during the check of the switches and motors (T-0355) | On for every slide, off only with the mast in the tower: on and off twice | Lower the lift first so the lever is clear, which puts the beam near the bins | Four "Way round" lines |
| **C-2186** | The assembly guide's gaps (T-0355) | Listed for `docs`, not edited: the file is not in this task's outputs | Correct them here | Two sentences |
| **C-2187** | Where the photo station stands in the guide (T-0476) | Before the upper level, as chapter 20, its cable and wires at the head of chapter 18 | Keep chapter 21 and have the builder take the upper bin off again | Renumber two chapters by script, before the first build |
| **C-2188** | How the cable and wires are joined (T-0476) | The camera bin rests on the base's front wall with its back on a stack of books, a hand reaches in from the right | A printed prop for it, or a longer cable | A few sentences; a small print |
| **C-2189** | How the lens's film is set (T-0476) | By eye at a window, against a spare strip of the same film, before the cap goes on | With the lights on and the camera's picture, in the setup guide | One step moves |
| **C-2190** | The camera's screws (T-0476) | M2 × 10 socket heads already in the parts list (F-008) | Buy M2 self-tapping screws | One register row, four screws |
| **C-2191** | The diffuser (T-0476) | Two strips of baking paper | A thin white print (P-002), to be drawn | Swap two loose strips |
| **C-2192** | The strips' leads (T-0476) | The clips, as ADR-0019 has it, with an `OPEN` on their room | Solder the leads to the strips' pads: no clip, four more joints | One step |
| **C-2193** | The release's name (T-0356) | `firmware-` and a date, like the index and the guide pages, written in `versions.env` | Klipper's version in the name, which would not change when only our build options do | A new release and three lines |
| **C-2194** | When it is published (T-0356) | From the pull request's branch, before the merge, so `main` never names a release that is not there | After the merge, with `main` red until someone does it | One line of the README |
| **C-2195** | A pin with no release behind it (T-0356) | A warning on a pull request, a failure on `main` and at the order point | A warning everywhere | One word in `fw-board.yml` |
| **C-2196** | Where the reader downloads it (T-0356) | Inside step 9.2, which now both downloads and copies | A step of its own, which renumbers chapter 9 | One step and its numbers |
| **C-2197** | A running machine when the install replaces the index (T-0356) | Restarted at once, with a line just before it: it homes and counts its columns | Tell the person to restart it, and keep the old index until then | A few lines of `install.sh` |
| **C-2198** | Where the making-up chapters stand in the manual (T-0363) | After the four chapters on adding and taking off, as 16 to 18, with a pointer from chapter 12 | Before chapter 12, in the order the work is done | Renumber by script |
| **C-2199** | How much is written out (T-0363) | Every step again, for one column | Send the reader to the assembly guide's chapters 1, 22 and 23, which build three columns at once and screw the strut on | Delete three chapters |
| **C-2200** | The lid's sensor of a column that can come off (T-0363) | No glue, in both guides: the lid holds it down | Glue it like the others, and break the glue when the column comes off | One sentence in each guide |
| **C-2201** | How magnets are kept the right way round (T-0363) | All from one stack, a dot on each top face; dot out in the rail, dot in in the covers | ADR-0018's way: each second magnet jumps onto the first through tape | One step |
| **C-2202** | Lids and back covers between columns (T-0363) | Each belongs to its own column | Match every column's magnets, so covers can be swapped | One more check against the standing wall |
| **C-2203** | Follow-ups of the 13 notes (R-20261227-0530-synthesizer) (synthesizer) | Three tasks: T-0480 (fw: the motor check says what the setup guide says), T-0481 (qa: the bench page for the first build, B-007), T-0482 (mech: the peel posts chosen for the hang as well as for doubles); T-0473 now depends on T-0478; the rest kept as proposals in the inboxes | Also make the vision task on a bowed card and the docs follow-ups now: vision's follows T-0482's result and docs holds five ready | None; a proposal becomes a task in any run |
| **C-2204** | Gate G2 after these merges (R-20261227-0530-synthesizer) (synthesizer) | Not ticked: T-0393, T-0405, T-0454 and T-0463 are still open, and app has not marked ICD-05 ready | Freeze ICD-02 and ICD-06 now: PHASES asks for all six at one commit | None; it is read again every run |
| **C-2205** | What stands before the order point by hand under OP-3 (R-20261227-0530-synthesizer) (synthesizer) | T-0413 (the pump's seat) no longer counted before the order point: it needs B-002's reading of the bought pump, so it can only follow the order and belongs to OP-14's unproven list; T-0309 and T-0456 still counted | Keep T-0413 before the order point, which the order point could then never reach, or draw the seat on the maker's two rubber bands now | None; one row of the review page |
| **C-2206** | Reading the order point after ten merges (R-20261227-0530-synthesizer) (synthesizer) | Started the hand-started order point job on main at 2ee5a1cd: the first run with OP-10's guide pin step, and OP-3 without the film and the finger; it reports and declares nothing | Wait for the commit that freezes the documents | About an hour of CI |

<!-- calls:previous -->
The run before: C-2108 to C-2152, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed since the last update.** The architecture's
parts figure is behind the register (it says $1,310.84 over 89 rows and calls the filament unpriced; the
register prints $1,464.51 over 92 with nothing unpriced): T-0470 corrects it and it will be listed here then.

Decisions and interfaces that changed since the last update (all six interface documents are still Draft):

- **ADR-0020 Amendment 1 (mech), how the lift finds home:** its items 1 and 2 are drawn now (T-0465); item 1
  gives the bar's true place in the picture (T-0468); item 3 carries the measured distance Klipper drives
  before it gives up, and the two steps before you slide the cart (T-0466, T-0467). **ADR-0012:** F-002 retired.
- **ICD-01 (mechanical):** section 5 follows the drawn bridge and seam edges; the words "as drawn" against "as
  decided" are gone. Before "ready": T-0393 only.
- **ICD-03 (motion):** "Verification" and the change log only (T-0466); one outdated sentence corrected (C-2125).
- **ICD-04 (service):** the `home_failed` row's wording (T-0467); `CameraCalibration.changed` gains two values (T-0325).
- **ICD-05 (catalog):** two new service tables for a stopped pocket check, no existing table changed (T-0306);
  section 3.12 on the station's offset (T-0325).
- **ICD-06 (vision), still marked ready:** section 1a says where the station's offset is stored and has a row
  for the bridge; section 1 the evenness of the light with it (T-0325, T-0468).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
