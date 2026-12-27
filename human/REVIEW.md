# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-27 about 06:15 UTC, R-20261227-0530-synthesizer (13 merges by the reviewer since yesterday evening's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing new needs a decision. One bench test now matters more than the others: B-006 Part A** (section 4;
   nothing to buy, two prints, about 2 hours of your time). It is the only result that design work *before* the
   order waits on: the wire channels and plug pockets in the bases are drawn after it (T-0309). The other three
   pages you can run with nothing bought are unchanged: B-004, B-005, B-003. No gate (G4, G5) is ready for you.
   **The parts-list lane (bom) has finished every task it had**; its report, `lanes/bom/RECORD.md`, can be read as
   it stands (it moves once more when prices are re-read before the order). No other lane report is ready.
2. **Three things were found and are not yet put right:**
   - **The app as built cannot start "Add a column" or "Empty a column"** (found while writing the manual). The
     service can do both; the app has no way to ask. Being built now (T-0479).
   - **By an estimate, the pick head as drawn may let a flat card's long edges hang 2 to 3 mm, where 1.2 mm fits**
     (T-0471). It is geometry on paper, not a measurement; bench test B-002 step 38 measures it, and the page now
     sends you there before the 500 cycles. A task chooses the two small posts on the head for this as well
     as for separating cards (T-0482, new).
   - **The photo station's drawing has no room yet for the light strips' clips, two connectors and the camera's
     screws** (found while writing its guide chapter). Drawn in T-0478, which is in review; it changes one bin.
3. **Merged since yesterday evening, in short:** the lens's polarising film has a printed holder you turn by
   hand (T-0472); the snaps that hold the rails bend within what PLA allows, which changed five prints (T-0333);
   the assembly guide builds the photo station (T-0476) and the user manual makes up an added column on the
   table (T-0363); the setup guide had its cold read and about twenty gaps were closed (T-0355); the control
   board's firmware file has a download address that does not expire (T-0356); a software install and a
   starting service can no longer delete each other's files (T-0343); the simulated camera reads nothing when a
   card is too far off centre (T-0335); the demo shows the printed prop when a bin goes on (T-0334); bench page
   B-006 has its Parts B and C (T-0331).
4. **The parts list grew by one line, $6.69 (section 3):** a thread locker for five screws, of a kind that
   dries on the screw before it goes in, because ordinary liquid thread locker attacks printed parts (C-2180).
   Everything on the page is now **$1,679.89** for 105 lines, 27 sellers. **The design has not reached the point
   you named** ("fully integration tested and plans finalized"): gate G2 is not met; four tasks stand before it.
   Read in full today at one commit, 7 of the 14 order-point lines are met and 5 are not (section 3): "no part is a box" is newly met, and the line on the release folder is newly not met, because the guide pages pinned for the Pi are older than today's guides. That one is closed by publishing them once more at the end. This page will say at the top when all fourteen order-point lines are met.
5. **Calls from these merges that are a matter of taste or judgment (section 5):** C-2200 (the lid sensor of a
   column that can come off gets no glue), C-2201 (magnets kept the right way round by a dot, all from one
   stack), C-2180 (the kind of thread locker), C-2164 (two marks for how far a held card may hang), C-2161 (the
   bases redrawn now, before B-006 has run), C-2187 (the photo station moved to chapter 20 of the guide) and
   **C-2205: the pump's seat is no longer counted among the things that must be done before you order.** It can
   only be drawn after the bought pump is measured (B-002), so it is listed with what stays unproven at the
   order. The alternative is to draw a seat now on the maker's two rubber bands.
6. **Still standing from earlier updates, each a call you can override (section 5 and `human/calls/CALLS.md`):**
   - Power cut with the cart half out of the lift tower on the bottom level: finding home fails with an error
     and the app tells you what to do by hand (C-2102, C-2129 to C-2131). The alternative is an automatic
     low-force move into the tower. Whether a hand does it comfortably is for the first build; a bench page
     for the first build is now a task (T-0481).
   - Every printed part black (C-2142), filament from Printed Solid at $24.99 a spool (C-2141).
   - The camera asks to be calibrated again when the photo station moved more than 1.0 mm (C-2145).
   - Once the machine is closed you cannot reach the control board by hand, so the guide writes its firmware
     and proves the USB cable on the open bases (C-2081); the alternative is a hatch in a base.
   - The margins where the lift tower meets the first column are thin (0.03 to 0.12 mm on `[assumed]` print
     errors that the tolerance coupon B-003 measures).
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
   C-388 to C-392). The rack is drawn in every base (T-0167) and **the joint between bases is drawn (T-0187: pins, a snap latch, the contact seat, the rail in pieces)**; **the track motor rides the cart on the rack (T-0190, merged)**; **the 82 mm end cap with the rack's last stub is drawn (T-0191, merged)**; **the whole assembly is drawn as a starter, an add-on column and the cap, held by a check (T-0251 to T-0253 and T-0192, merged)**; **the demo opens with a column joining and the machine counting it (T-0171, merged)**; **the order a column goes on is corrected and the joint frame is two prints, so every column goes on alike with one hex key (T-0310, T-0332, merged)**; **the user manual has the chapters (T-0172, merged), and since 2026-12-27 three more on making up an added column on the table (T-0363)**. **Found on the way: the app as built has no button that starts "Add a column" or "Empty a column"; being built now (T-0479).** **A column added mid-collection and a middle column taken off and put back both run end to end in simulation (T-0229, merged).** **The machine detects the columns and uses them in simulation: firmware (T-0169), service (T-0170), the whole suite at two, three and four columns (T-0177); the count now survives every kind of controller restart (T-0235); what stands in the starter's bases is drawn (T-0183).**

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
    kept over a reload (T-0439), a power cut and an added column (T-0440, after T-0479). **Calls to look at first: C-1971**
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
`main` by the `demo` workflow. Its newest finished run built and published them at commit 905b894a (run 52057080010,
2026-12-27 about 06:00 UTC), every job green, the README's pictures included; the run for the newest commit was still going.
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address).

**What changed on the page with these merges:** the lens's film sits in its printed cap and ring (T-0472); the
step "Two bins in" shows the printed prop stood on the bottom bin and slid out at the back (T-0334); the five
bases and tower pieces show their new snaps (T-0333).

**Where the page is behind the design:**

- The photo station has no drawn place for the strips' clips, the lights' two connectors and the camera's screws (T-0478, in review).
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
  be added (T-0440, after T-0479); writing a card off, photos and the screen's dim time are not served. What is
  not real is listed in `demo/play/README.md`. The page needs Scryfall's picture host and Pyodide's CDN.

**Collision check:** green with **no** listed conflict; it fails when any drawn part is left out of it
(T-0222). Its tightest pass is 0.2 mm, between the mast's chain and the end cap's top gusset, only with the
cart against its hard stop. Wires and tubes are not in that check; separate checks fail when a drawn part
stands in the cables' way over the cart or on the lift (T-0443). It also lowers the top rail onto the wall the
way the guide's first build does (T-0326), **and now moves the prop along the way the page plays (T-0334).**

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
changed in these merges. **bom has no open task left: its report can be read as it stands.** No other lane has
finished its tasks; elec has one left.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 64 of 76 | Proposed. Nothing merged. In progress: starting "Add a column" and "Empty a column" from the app (T-0479). In review: T-0364. Next, both before gate G2: four routes (T-0454), the app's fault texts (T-0463) | not yet |
| [bom](../lanes/bom/RECORD.md) | 24 of 24 | Proposed. **Merged, its last task: thread locker, and the lift screw's row says 175 mm.** Nothing queued in the lane. Look first at C-2180, C-2141 to C-2144 | not yet |
| [cad](../lanes/cad/RECORD.md) | 63 of 68 | Proposed. **Merged, two: rail snaps that bend; a holder for the lens's film.** In review: the photo station's clips and screws (T-0478). Next: the print plan (T-0473), the spare motor cable's place (T-0456). Look first at C-2161 to C-2163, C-2168 to C-2170 | not yet |
| [demo](../lanes/demo/RECORD.md) | 24 of 29 | Proposed. **Merged: the prop on the page.** Next: the drawn cables on the free way (T-0444), a pasted decklist (T-0438), every position stated once (T-0475) | not yet |
| [docs](../lanes/docs/RECORD.md) | 33 of 39 | Proposed. **Merged, two: the photo station in the assembly guide; an added column made up on the table in the manual.** Next: both home switches (T-0419, T-0442), thread locker brushed on and dry (T-0477), "Open column 2" (T-0462). Look first at C-2187 to C-2192, C-2198 to C-2202 | not yet |
| [elec](../lanes/elec/RECORD.md) | 22 of 23 | Proposed. Nothing merged. Next, its last task: a stronger magnet in the cover sums (T-0459) | not yet |
| [fw](../lanes/fw/RECORD.md) | 35 of 37 | Proposed. **Merged, three: the guide pages pinned for the Pi; one lock for install and service; the board's firmware as a release file.** Next: T-0405 (before gate G2), the motor check's words (T-0480, new). Look first at C-2176 to C-2179, C-2193 to C-2197 | not yet |
| [mech](../lanes/mech/RECORD.md) | 40 of 43 | Proposed. Nothing merged. Next: T-0393 (before gate G2), the head's posts (T-0482, new), T-0372 | not yet |
| [qa](../lanes/qa/RECORD.md) | 32 of 34 | Proposed. **Merged, three: B-006 Parts B and C; the hanging card's mark; the setup guide's cold read.** Next: a bench page for the first build (T-0481, new), T-0394. Look first at C-2164 to C-2167, C-2184 to C-2186 | not yet |
| [sim](../lanes/sim/RECORD.md) | 36 of 42 | Proposed. **Merged: the simulated camera reads nothing when the card is too far off centre.** In review: T-0368. Next: a stalled track at random (T-0420), a lost USB cable (T-0381) | not yet |
| [sys](../lanes/sys/RECORD.md) | 21 of 23 | Proposed. Nothing merged. Next: one stale note (T-0458), the architecture's parts figures (T-0470) | not yet |
| [vision](../lanes/vision/RECORD.md) | 23 of 25 | Proposed. Nothing merged. Next: T-0455, the camera's pale cable and the black that is not matte (T-0474) | not yet |

**Gate G2 (the agents' own) is not met (C-2204).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: no test is held back and the collision check lists no conflict and leaves no
part out; what is left is to show every check green at one commit, which is run at the commit that freezes the
documents. On the second: the vision document (ICD-06) and the electrical one (ICD-02) are ready; the motion
one (ICD-03) waits for one row (T-0405); the mechanical one (ICD-01) for T-0393; the service's API (ICD-04) has
four routes to build (T-0454) and one text to correct (T-0463); the catalog's (ICD-05) is not yet marked by the
app lane. **Four tasks and one mark stand before G2, the same as yesterday; none of the four was picked up in
these thirteen merges.**

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-26, about 18:30 UTC)**, from `python3 lanes/bom/build_bom.py --changes 057c274a`
(T-0350; links and read dates on the order page, the reasoning in `lanes/bom/findings/T-0350.md`):

- **Added, one line: S-088**, Vibra-Tite VC-3 thread locker, one 5 ml tube, $6.69 at Zoro (a seller the order
  already had), under "only if you do not own one". For five screws of the cart bridge and the lift carriage.
  It is brushed on and left to dry before the screw goes in; the guide's steps still say "one drop" until
  T-0477 rewrites them. That it suits PLA, and how much the dry film drags, are `[assumed]` until the first build.
- **Dropped: none. Swapped: none.**
- **Reworded, same part and price:** S-020, the lift's screw is cut to 175 mm (it said 182); S-026, the lift
  motor's shaft is cut, so the motor cannot be returned afterwards: try it first.

**Queued, and each may add or change a line before the order:**

- The camera's screws, from a pack the order already has (T-0478).
- The magnets may move to a seller already in the order if a stronger grade passes the cover sums (T-0459).
- The print plan (T-0473) fixes the number of spools; a blackening for the camera's cable or a matte black for
  the prints round the lens, if vision asks for one (T-0474).
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,519.54 | $1,519.54, all in O-003 |
| Only if you do not own one | $16.56 | **$23.25** |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,673.20 for 104 lines | **$1,679.89 for 105 lines**, before shipping (about $240 `[assumed: $10 a paid parcel]`, 27 sellers, 3 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,464.51 for 92 lines | **$1,471.20 for 93 lines**, none unpriced |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 58 lines, $1,085.02 | unchanged |
| One more column, as a kit | $77.01; $126.11 alone | unchanged |

**How sure the prices are.** The new line was read by its task on 2026-12-26. The oldest read
(2026-12-04) passes 30 days on 2027-01-03, seven days from now; from then every line older than 30 days is
re-read before ordering. On the order page's "Re-read before ordering" list: the plug lead's own page, the reed
sensor's US price, Mouser's price for the regulator, the idler bearing's flange and whether the T-nut seats in
V-slot. Many prices rest on one session's read, because those sellers' pages refuse the automatic reader. The
wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974).

**Decided and still unpriced: none.** Tools the guides ask you to own, not lines: a soldering iron, a
multimeter, feeler gauges (0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including
1.5 mm, calipers; the order page's tool list is generated from the guide (baking paper is new on it, T-0476).

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. `python3 meta/order_point.py` on this run's tree: **1 met, 5 not met, 8 it leaves to a person
or to the hand-started job** (the same as the last update). **The hand-started job that reads the rest ran today on `main` at commit 2ee5a1cd ([run 52063082292](https://github.com/TylerGauntlett/magic-slot/actions/runs/52063082292); C-2206): 7 lines met, 5 not met, 2 left to a person. Every automatic check was green at that one commit.** Against yesterday's run: OP-3 went from not met to met, OP-10 from met to not met. **Not met: OP-1, OP-5, OP-7, OP-9, OP-10; four have a task, and OP-10 is closed by one publish at the end.** It reports; it declares nothing.
**Moved toward the point since the last update:** nothing drawn is a placeholder any more; the photo station
and an added column are in the guides; the setup guide has been read cold; the board's firmware has a lasting
address. **Still the longest road:** gate G2 (four tasks, none started), then the print plan, the photo
station's last pieces, the wire channels in the bases (after your B-006 Part A) and the guides' open chapters.

| | Line | Script | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: the whole-process run holds no test back; three of six interface documents are marked ready; four tasks stand before the freeze (section 2) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | **met at commit 2ee5a1cd in today's run**; run again at the commit that is declared |
| OP-3 | No part is a box | by hand | **The job reads it met for the first time: all 199 drawn things are designed** (the lens's film has its holder, the leftover finger is gone; T-0472). Still to draw: the photo station's clips, connectors and camera screws (T-0478, in review), the spare motor cable's place (T-0456), the channels and plug pockets in the bases (T-0309, after B-006 Part A). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | by hand | **met in today's run:** all 51 bought parts have a model and a parts-list line |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo (T-0475) |
| OP-6 | The full collision check, bought parts included | by hand | **met in today's run:** green on the drawn parts with 95 bought parts as obstacles, no interference, no accepted exception |
| OP-7 | The demo shows everything you asked for | not met | the script reads one note in the sys report that names a task since finished (T-0458 settles it); the app cannot yet start "Add a column" (T-0479); the playground's follow-ups are tasks (section 0, item 9) |
| OP-8 | One priced parts list, read within 30 days | by hand | **met in today's run:** 108 rows, nothing unpriced, every bought part has its row. The oldest price read passes 30 days on 2027-01-03 |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder (T-0473, after T-0478) |
| OP-10 | Firmware and Pi software at draft in the release folder | by hand | **not met in today's run, newly:** both installs on the Pi OS image are green and the board's firmware has its download address (T-0356), but the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages, because three guide tasks merged since. Closed by publishing and pinning the pages once more, as the last change before the order point |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: the photo station, an added column on the table; the setup guide read cold (T-0355). Not written or behind an open mark: both home switches (T-0419, T-0442), the air tubes (T-0414, after the order), the thread locker's steps (T-0477), what T-0478 and T-0309 draw, the spare motor cable (T-0456), the manual's Review and exports (T-0449) and "Open column 2" (T-0462). The assembly guide and the manual have had no cold read |
| OP-12 | The bench tests can start the day parts arrive | by hand | **met in today's run:** both pages name only parts on the list and every reading has a pass mark. Left for the day itself: their six scripts have run only against stand-ins, not on a Pi; the lift rig needs two seats from cad and a config file from fw |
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
step 45 reads the bought plate. The photo station's bin changes with T-0478 (in review). Anything else for the
machine: only from files made on 2026-12-27 or later (five bases and tower pieces changed on 2026-12-26 with
T-0333; bins, lids and the lift stop on 2026-12-26 with T-0465 and T-0460).

After you order: **B-001** (recognition; it gained two small prints for the lens's film, T-0472) and **B-002**
(pick rig, both stages). Neither page has a verdict; a copy printed before 2026-12-27 is stale. **B-002 changed
in order: step 10 sends you to step 38 (how far a held card hangs) before the 500 cycles (T-0471).** It takes
the board's firmware file from the release page now (T-0356). Stage 1 also needs five small printed parts
(T-0060) and assumes a soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board, a
kitchen scale and a scale that reads to 5 kg. **A bench page for the first build is now a task (T-0481).**

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2153 to C-2206 are the newest (the reviewer's 13 merges and this run's four); start with C-2205 (the pump's seat follows the order), C-2200 and C-2201 (no glue under one lid sensor; magnets kept the right way by a dot), C-2180 (the kind of thread locker), C-2164 (two marks for a hanging card), C-2161 (the bases redrawn before B-006 has run), C-2187 (the photo station is chapter 20) and C-2204 (gate G2 not ticked).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2207** | How a jam on a tray that was put back is checked (T-0364) | Touch the source and try to pick a card from the tray, a few moves more after a rare event | Only widen the tolerance, which believes a wrong button and misses a second card | One method, `_check_tray` |
| **C-2208** | The person answers with the tray still out (T-0364) | Refuse, with the words "Shut the … tray", and keep the question open | Take the answer and check when the tray comes in | One condition in `attention.py`, one in `jam_cleared` |
| **C-2209** | What the loose-card prompt says about a tray (T-0364) | The card "is most likely lying on top there", whenever it was on its way to one, though it may have fallen earlier | Name the tray only when the cut came during its touch, which needs one more journal write per card | One sentence in `app.js`; the field stays |
| **C-2210** | What a tray's height is measured from (T-0368) | Its first seating after the wall is built, as B-002 step 23 does; later seatings lie within the range of that one | Each seating against the one before, which would let the errors add up | A few lines in `as_built.py` |
| **C-2211** | Where the ±0.5 mm lives (T-0368) | A constant beside `ASSUMED`, so no existing simulated wall changes; a test asks for it | Inside `ASSUMED`: more honest walls everywhere, but the pinned tests would have to be checked again | One field and a run of the suites |
| **C-2212** | Is the unjudged third reading intended (T-0368) | No, a defect: stop at about 0.8 mm. At the assumed errors no sound wall of 200 stops for nothing | Accept it as it is (a damaged pocket is found only by jams), or stop at 0.5 mm (about 1 sound wall in 25 stops for nothing) | One number, and one ICD-03 sentence, once built |
| **C-2213** | How the strips get their leads (T-0478) | Two wires soldered to each strip, four more joints at the bench | A pocket for a clip of guessed size, cut into the bay's walls | Redraw two pockets and print the camera bin again; the clips are in the order for B-001 |
| **C-2214** | The leads' wire (T-0478) | The black 24 AWG already bought, the plus wire marked with tape | Red and black thin wire, one more row to buy | One register row, four wires |
| **C-2215** | Where the lights' connectors stand (T-0478) | In two of the three cells that were drawn for lever connectors | A new holder under the camera bin | A small print |
| **C-2216** | The camera's screws (T-0478) | M2 × 10 machine screws that cut their own thread, hole 1.7 mm | Self-tapping M2 screws, or nuts in the posts | One constant, one register row |
| **C-2217** | The clips in the order (T-0478) | Kept, three at $1.29, for B-001 only | Drop them and solder on the bench too | One register row |
| **C-2218** | Where the two buttons stand (T-0479) | A screen of their own, More › Columns, which also shows the wall's state | On the Calibrate screen, or a rebuilt "Export and setup" | Move one card in `app.js`; the manual's screen names by script |
| **C-2219** | Which columns "Empty a column" offers (T-0479) | Every checked column from 3 on, with a line advising the last one | Only the last, as the manual tells a person to take | One filter |
| **C-2220** | After "I will put it back" (T-0479) | The prompt leaves the banner on that device and stays under Needs attention with "It is not coming back" | Keep the banner until the column is back | One condition |
| **C-2221** | The second question before cards are listed as missing (T-0479) | "Yes, list them as missing" in red, and "Go back" | The same button pressed twice | Two labels |
| **C-2222** | Way out of a parked "Add a column" (T-0479) | "Do not add a column", which cancels the job (ICD-04 gives no word for it) | Only Home's "Stop after this card" | One label |
| **C-2223** | "Calibrate the wall" on Home (T-0479) | Starts at once, under a line saying to put covers on and empty the trays | Lead to the Calibrate screen first | One link |
| **C-2224** | The reach motor's four screws (T-0372) | Stay M2.5 × 6: they cannot bottom, and hold 12.9 times the belt's pull; driven gently | M2.5 × 8: 6.7 turns, but at the worst only 0.01 mm short of the bottom (front) or 0.14 past it (back); the one 8 mm socket pack whose price could be read costs $45.99 against $4.25 | Two bought lines; nothing printed changes |
| **C-2225** | The root block's friction (T-0372) | No stall test; a one-minute tilt test proposed | Stall the finished lift on purpose and look for a shift | One bench row |
| **C-2226** | Should the pump stop by itself when the control board loses its USB link (T-0381) | No: it runs until a person answers the fault | A 3 s limit on the board, which drops the card at once but also when the Pi is slow | One config section in `machine.cfg` and a bench check |
| **C-2227** | Restart after a Stop now that caught Klipper starting (T-0381) | The service remembers that it has not read `ready`, and sends `restart` first | `restart` first after every Stop now: no memory, but one more restart each time | One argument and one ICD row |
| **C-2228** | What the twin's plain `LOST_COMMS` shutdown means (T-0381) | The board's power failed for a moment, so the card drops, as before | The cable alone, which changes many older tests | Rename in the tests that use it |
| **C-2229** | How a long list is shown (T-0383) | 50 printings, then a "Show more" button | Load more by itself while scrolling | A few lines in the app |
| **C-2230** | How many rows in one answer (T-0383) | 50 unless asked, 100 at most | 20, or everything | Two numbers |
| **C-2231** | What Review says of a card it could not name (T-0383) | A plain sentence of our own for each of recognition's reasons | Recognition's own words, as they are | One table |
| **C-2232** | The pile of cards out with no deck (T-0383) | Opens like a deck, called "No deck" | A separate screen for loose cards | One route and one screen |
| **C-2233** | A new card that sorts before what is already on the screen (T-0383) | Seen at the next search, not slipped in above | The list rebuilt under the person's finger | The app asks again after each filed card |
| **C-2234** | When cards left in a scratch pocket go home (T-0384) | By themselves, after the machine has been idle for a minute, also after a restart or power cut | At the start of the next job, or only when a person asks: nothing would move unasked, but the next job would begin with someone else's work | A few lines (`Jobs._start_tidy`) |
| **C-2235** | Where they go (T-0384) | Back to the pocket each came from | The shortest pocket, as a retrieval does; the same list asked for again would then not dig those few cards twice | One line in `jobs.strays` |
| **C-2236** | After a person cancels it (T-0384) | It stays quiet until another job has ended, the service restarts, or another scratch pocket needs it | It tries again after another minute | One line |
| **C-2237** | A job asked for while it runs (T-0384) | Refused as busy, like any other; the person can stop the tidy-up first | The tidy-up gives way by itself | Its own small task (proposed) |
| **C-2238** | A doubted pocket or a missing column elsewhere on the wall (T-0384) | Does not hold it up | Wait until nothing at all needs attention, which may be weeks | One condition |
| **C-2239** | Which numbers after the host name are the machine's own (T-0388) | Any number without a leading zero | Ask the name service which name it gave, and accept only that | One function in `api.py`, and a new dependency on avahi's interface |
| **C-2240** | A host name that already ends in a number (T-0388) | The next numbers count too (`cards-2` also answers as `cards-3`) | Only `cards-2-2` | One line in `api.py` |
| **C-2241** | Where the strip's check lives (T-0393) | Its own script on the drawn solids, `home_strip.py`, as `home_raise.py` is | Rows in `section_check.py`, which cannot see a changed solid | Move about 60 lines |
| **C-2242** | How much room the strip must keep (T-0393) | 10 mm and 0.5 each side `[assumed design value]`; red under 11 mm | Exactly 10 mm, or 1.0 each side (all there is today) | One constant |
| **C-2243** | ICD-01 marked ready to freeze now (T-0393) | Yes; T-0482 may still change section 4 before the freeze | Wait for T-0482 | One word in two files |
| **C-2244** | Room kept beside the track chain's bend at home (T-0393) | 1.0 mm, what cad draws | Keep 5 mm and move the stop post's foot | One constant, or a changed print |
| **C-2245** | What lets a new assumed value into the release folder (T-0394) | The tag itself says what settles it: a bench page, a task or the first build | A list of allowed values in the script, which every guide task would have to edit in another lane's file | One function (`judge_assumed`) |
| **C-2246** | Whether "the first build" is enough of an answer (T-0394) | Yes, for what only the whole machine shows | Only a numbered bench page or task; T-0481's B-007 could then stand for the first build | One word in the script, and the tags that use it |
| **C-2247** | The 16 tags older than the rule (T-0394) | Left as they are, known by their exact words, and listed as "not said" | Reword all 16 now, which edits four files of other lanes | Each goes when its line is next edited |
| **C-2248** | A tag that names a task already done (T-0394) | Passes, and stays in the list | Fail it, which would turn the pull request that finishes such a task red | One condition |
| **C-2249** | Where the twin keeps a card in an open bay (T-0397) | With the other lost cards, its event naming the tray | A pile of its own per bay, which the cup and the tray could meet | One list in `twin.py` and the tests that empty it |
| **C-2250** | What a tray pushed in over the card does in the twin (T-0397) | It seats as if the card were not there; tests set the height or the failed latch themselves | Draw one of the three endings at random | One line in `push_tray`; which one is common is for the bench |
| **C-2251** | How long the simulated person leaves a tray out under a held card (T-0397) | Just past the idle timeout (601 s), every time | A few seconds, and one long wait in one scenario | `Person.takes_s` |
| **C-2252** | Whether gate G2's freeze of the motion interface (ICD-03) waits on T-0483, which changes a sentence of its section 6 (b) (R-20261227-1757-synthesizer) (synthesizer) | It waits, as it does on T-0405: the sentence describes a known defect (a calibration that leaves its last reading unjudged), and freezing it first means changing a frozen document. T-0454, T-0463 and T-0483 are raised to priority 2 so the app lane takes what stands before G2 first | Freeze without it and change the sentence under the freeze's rules | One more app task before G2; undone by dropping T-0483 from the list in the digest |
| **C-2253** | Gate G2 after twelve merges (R-20261227-1757-synthesizer) (synthesizer) | Not ticked: ICD-01 is marked ready now, so four of six documents are; T-0405 is in review, T-0454, T-0463 and T-0483 are not started, and ICD-05 has no mark from app | None: the criteria are not met | Nothing |
| **C-2254** | Whether to start the hand-started order point job again (R-20261227-1757-synthesizer) (synthesizer) | Not started: none of the five lines it read as not met had its holder merged (G2, T-0475, T-0458, T-0473, the guide pin), so its answer would be the same 7, 5 and 2; the page carries this morning's run | Run it at today's head for a fresh reading | About an hour of CI saved; the next run after one of the holders merges starts it |
| **C-2255** | Which proposals of twelve review notes become tasks (R-20261227-1757-synthesizer) (synthesizer) | One: T-0486 (mech), the track motor's radial load at a jam against its sheet, because the motor is bought with the one order and mech held two ready tasks. The rest stay proposals: app has seven ready tasks, and the docs follow-ups are criteria of T-0449 already | Make the app proposals tasks now (two cards in a storage pocket's mouth, a second page in Review, the pump's line after a failed reset) | A task file each, any later run |

<!-- calls:previous -->
The run before: C-2153 to C-2206, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed since the last update.** The architecture's
parts figure is behind the register (it says $1,310.84 over 89 rows and calls the filament unpriced; the
register prints $1,471.20 over 93 with nothing unpriced): T-0470 corrects it and it will be listed here then.
**R10 (the wall grows by a column) cannot be used from the app as built until T-0479 merges**; the requirement
itself did not change.

Decisions and interfaces that changed since the last update (all six interface documents are still Draft):

- **ADR-0016 Amendment 2 (cad), two dated notes:** the rail snaps' roots and the tower socket's two strips
  (T-0333). **ADR-0012:** P-036, the lens film's cap and ring; the release finger is gone (T-0472).
- **ICD-01 (mechanical):** unchanged; section 4 still names the hanging card's old mark in two places (T-0393).
- **ICD-02 (electrical), still marked ready:** guide step numbers only (T-0476).
- **ICD-06 (vision), still marked ready:** section 5 names the pinned guide release (T-0329), has one lock that
  install and service take before they touch the card data (T-0343), and says the install restarts the
  service after it replaced the index (T-0356). Section 1's row "Card position" is now read by a test (T-0335).
- **`lanes/qa/thresholds.md`:** TH-P16 has two marks (T-0471); TH-J2m to TH-J2r are new (T-0331).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
