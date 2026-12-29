# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-29 about 02:30 UTC, R-20261229-0122-synthesizer (13 merges by the reviewer since yesterday afternoon's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** No lane report is newly ready for a
   final read (bom's, `lanes/bom/RECORD.md`, can be read as it stands). The one bench test that design work
   before the order waits on is still **B-006 Part A** (section 4; nothing to buy, two prints, about 2 hours):
   the wire channels and plug pockets in the bases are drawn after it (T-0309). B-004, B-005 and B-003 can
   also be run with nothing bought. **If you print anything early, not plates W5 and W6 of the new print
   plan** (two bins are in each other's colour until T-0506 merges), **and no joint frame yet.**
2. **Put right since yesterday afternoon's page:**
   - **There is a print plan** (T-0473): `release/print/print-plan.md`, 39 plates in order, about 170 hours
     of printing by Bambu Studio's own count, made from the drawing and failed by a check when it falls
     behind. The print files are built by the same check.
   - **The pick head's posts are redrawn** (T-0482) so that a held card hangs inside the 1.2 mm that fits,
     even with the suction cup fully squeezed: 34 mm apart and 2.5 mm behind the cup's lip.
   - **The spare motor cable has a drawn place** (T-0456): one flat coil tied to three saddles behind the
     control board.
   - **The manual says how to open column 2 with its cards in it**, reach the control board and close it again
     (T-0462, chapters 19 to 21).
   - **Thread locker goes on the evening before and dries** (T-0477): no wet drop touches a printed part.
   - **After the 24 V plug was out, the motor check brings the firmware back by itself** (T-0480); guide and
     script say the same and a check holds them equal.
   - **A bench page for the first build exists** (T-0481): B-007, 23 readings taken at the guides' own steps;
     four of them stop the build if they miss. Nothing to do before the order.
   - **A stronger magnet would pass every cover check** (T-0459), so the magnets could come from a seller
     already in the order. Nothing is switched; whether to switch is a task (T-0514).
   - **The camera's pale cable stays as it comes and the prints round the card are plain black** (T-0474); the
     recognition check now fails when an answer the reader calls certain is wrong (T-0455).
   - **No position is typed in two places** between the drawing and the demo (T-0475), and the architecture
     no longer states a cost that falls behind: it points at the order page (T-0470; section 6).
3. **Found in these merges and not yet put right:**
   - **The print plan prints two bins in each other's colour, and by the slicer the parts list is one spool of
     black PLA short** (T-0506, in review; it will add one spool, $24.99, to the list).
   - **With column 2 open, nobody has worked out whether the top rail stays up** on tape alone (T-0509, new;
     answered before the joint frame of B-006 is printed).
   - With the new posts, a second card that came up by mistake is bent off less hard in 10 of 24 computed
     cases. Only B-002 (steps 5 to 8) can say whether doubles get worse; the older posts are printed with it.
   - The head bows a held card by up to 4.3 mm, and the camera's focus is set for a flat one (T-0508, new).
   - No step of the guides names B-007 yet, and the assembly guide's chapter 0 still says there is no print
     plan (T-0510, new); the guide still lays the spare cable loose (T-0503).
   - Still open from earlier pages: the track motor's shaft sees 24 N in a jam where its sheet allows 21
     (T-0486, running); the track's cable chain has 1.1 mm to spare at four columns (T-0393); three buttons
     the manual promises have no screen (T-0498) and "fetch newer card data" is not built (T-0500); at a touch
     error of 0.050 mm about one filled wall in 30 ends wrong in simulation (B-002 measures the real error);
     pulling its plug is still the only way to turn the Pi off.
4. **Two things you will notice when you use it** (unchanged): cards from a pocket the machine doubts are
   kept aside until it has checked (T-0431; C-2307, C-2308); a card that came along unasked and that you take
   off the tray goes out with no deck, and nothing tells you (T-0425; C-2302, C-2303).
5. **The parts lists did not change (section 3).** Everything on the page is still **$1,679.89** for 105 lines.
   **The design has not reached the point you named** ("fully integration tested and plans finalized"), and it
   is nearer: **11 of the 14 order-point lines are met** (yesterday: 8), 1 is not, and 2 are read by a person at the end. The one not met is the guide pages pinned for the Pi, which are published once more as the last change. Before the two hand-read lines can be read, the black spool and the two bins' colours (T-0506), the guides' open steps (T-0503, T-0510) and the wire channels after your B-006 Part A (T-0309) come first. This page will say at the top when all fourteen are met.
6. **Calls you may want to look at first (`human/calls/CALLS.md`; section 5 lists only the newest):** C-2389
   (which posts the head is drawn with), C-2360 (tape holds the rail while column 2 is open), C-2359 (the
   cards stay in the bins while it is open), C-2370 to C-2372 (the camera's cable and plain black prints),
   C-2356 (N48 stays), C-2365 (the print files are not committed; they come from the check's artifact, which
   needs a GitHub login), C-2376 and C-2378 (what "every position stated once" now asks), C-2363 (the
   architecture states no cost). **Still standing from earlier updates:** C-2344 (gate G2); C-2340 (the back
   cover for a dropped card); how often the machine checks the cart's place (C-2277, C-2278); 0.8 mm at the
   calibration's last reading (C-2293); photos are in the first machine (C-2272); the machine tidies by
   itself after a minute (C-2234 to C-2238); the pump does not stop by itself when the control board loses
   its USB link (C-2226); a power cut with the cart half out of the tower on the bottom level ends in an
   error and a move by hand (C-2102); every printed part black (C-2142) from Printed Solid at $24.99 a spool
   (C-2141); the control board cannot be reached by hand once the machine is closed (C-2081; the manual's
   chapters 19 to 21 are the way in); the pump's seat is drawn after the order (C-2205); thin margins where
   the tower meets the first column (0.03 to 0.12 mm, B-003 measures); "Stop now" is held for 1 second
   (C-2084); the three guides in a browser: https://tylergauntlett.github.io/magic-slot/guide/ (drafts,
   C-2098); one setting only you can change (C-212): require a pull request on `main`, and then if you like
   the checks `validate task board` and `release checks`.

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
    decklist (T-0438) and a machine kept over a reload (T-0439). **Merged 2026-12-28:** a plug to pull, a column added through the app's own job, a choice of fault rates (T-0440). Nothing is left of your list; taking a column off again is a task (T-0501). **Calls to look at first: C-1971**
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
`main` by the `demo` workflow. Its newest finished run built and published them at commit fe909191 (run 52418871604,
2026-12-29), every job green; the run for the newest commit was still going. One run in between (at 42bd9b45)
failed to render the README's pictures and the next was green (C-2395).
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the page with these merges:** the spare motor cable's coil and its saddles behind the control
board; the pick head's new posts; each part shows the lane that owns it and no part is placed by the page itself.

**Where the page is behind the design:**

- The drawn cables follow the ways kept clear for them (T-0444), but the feed from the board to the track's
  loop is placed by judgement (T-0309) and where the motors' connectors sit is assumed. The wires and tubes
  on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured, and its feet are 1 mm short of it (T-0413).
- The growing wall is shown from two columns to three; a fourth column is not drawn (proposed, not a task).
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug are not drawn (T-0309, after your
  B-006 Part A). Every bought part is drawn and names its parts-list line; some are still simple shapes.
- The guides' new chapters ask for pictures nobody has drawn yet (demo, proposed).
- The demo lane's own list of what the page does not show is stale (T-0504, new); the track's pinion and the
  reach belt are drawn twice, the page's plain shape over the real one (proposed).
- **In the playground:** a column cannot be taken off again (T-0501); Stop now over an open tray still
  asks for the lid (proposed); writing a card off, photos and the screen's dim time have no screen (T-0498). What is not real is listed in `demo/play/README.md`. The page needs Scryfall's picture host and
  Pyodide's CDN. The page is at 2.93 MB of the 3 MB the design allows itself.

**Collision check:** green with **no** listed conflict; it fails when any drawn part is left out of it
(T-0222). Its tightest pass is 0.2 mm, between the mast's chain and the end cap's top gusset, only with the
cart against its hard stop. Wires and tubes are not in that check; separate checks fail when a drawn part
stands in the cables' way over the cart or on the lift (T-0443). It also lowers the top rail onto the wall the
way the guide's first build does (T-0326), **and now moves the prop along the way the page plays (T-0334).**

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
decision changed. **bom's report can be read as it stands.**

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 80 of 84 | Proposed. Nothing merged. Next: T-0487, screens for the photo, "Write off" and the dim time (T-0498), T-0499, T-0500 | not yet |
| [bom](../lanes/bom/RECORD.md) | 24 of 27 | Proposed. Nothing merged. In review: the black spool and the two bins' colours (T-0506). Next: the price re-read (T-0502), whether the magnets move seller (T-0514, new) | not yet |
| [cad](../lanes/cad/RECORD.md) | 66 of 69 | Proposed. **Merged: the spare cable's coil; the print plan.** Next: one magnet grade for three scripts (T-0505) | not yet |
| [demo](../lanes/demo/RECORD.md) | 31 of 33 | Proposed. **Merged: no position typed twice.** Next: a column taken off in the playground (T-0501), the report's stale list (T-0504) | not yet |
| [docs](../lanes/docs/RECORD.md) | 38 of 41 | Proposed. **Merged: opening column 2; thread locker dry.** Next: the coil and the beam in the guide (T-0503), then B-007 named in the guides (T-0510, new) | not yet |
| [elec](../lanes/elec/RECORD.md) | 23 of 24 | Proposed. **Merged: a stronger magnet passes; N48 stays.** Next: one assumed sentence about reaching the board, shown from the drawing (T-0513, new) | not yet |
| [fw](../lanes/fw/RECORD.md) | 37 of 38 | Proposed. **Merged: the motor check after the 24 V plug.** Next: the track's switch read on a level change (T-0494) | not yet |
| [mech](../lanes/mech/RECORD.md) | 43 of 46 | Proposed. **Merged: the head's posts.** Running: the track motor's side load (T-0486). In review: T-0484. Next: the rail with column 2 open (T-0509, new). Look first at C-2389 | not yet |
| [qa](../lanes/qa/RECORD.md) | 34 of 36 | Proposed. **Merged: the first-build bench page, B-007.** In review: T-0485. Next: a touch at a pile's edge in B-002 (T-0488) | not yet |
| [sim](../lanes/sim/RECORD.md) | 42 of 45 | Proposed. Nothing merged. Next: T-0493, T-0496, B-007's commands run on the simulated machine (T-0507) | not yet |
| [sys](../lanes/sys/RECORD.md) | 23 of 25 | Proposed. **Merged: the stale note; the architecture's cost.** Next: the release folder's index (T-0511, new), then T-0512 | not yet |
| [vision](../lanes/vision/RECORD.md) | 25 of 26 | Proposed. **Merged: a wrong certain answer fails the check; the camera's cable.** Next: focus and reader on a bowed card (T-0508) | not yet |

**Gate G2 (the agents' own) was ticked on 2026-12-28 (C-2344; evidence in `human/GATES.md`):** the six interface
documents are frozen, so a new name, pin or field in one of them needs a decision record that names every lane
it touches; measured values and tuning stay free. Since the freeze three documents changed in a value or a
sentence, each with its change-log line (section 6). **The project is in phase F3**, which ends at the order
point (section 3).

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-28, about 17:00 UTC)**, from `python3 lanes/bom/build_bom.py --changes 58631b02`:

- **Added: none. Dropped: none. Swapped: none. Reworded: none.** The register did not change.

**Queued, and each may add or change a line before the order:**

- **One more spool of black PLA** ($24.99), which the slicer's count asks for (T-0506, in review).
- The magnets may move to a seller already in the order, saving about one parcel; a stronger grade passes the
  cover sums (T-0459). Whether they move is a task (T-0514, new).
- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- The track motor, if its side load at a jam needs a different motor or an added bearing (T-0486, running).
- The price re-read (T-0502) may change a price, or swap a part that is out of stock for its named substitute.
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

No longer queued: a matte black for the prints round the lens and a blackening for the camera's cable (T-0474
decided against both).

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,519.54 | $1,519.54, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,679.89 for 105 lines | **unchanged**, before shipping (about $240 `[assumed: $10 a paid parcel]`, 27 sellers, 3 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,467.33 for 92 lines | unchanged, none unpriced |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 58 lines, $1,085.02 | unchanged |
| One more column, as a kit | $77.01; $126.11 alone | unchanged |

**How sure the prices are.** No price was re-read in this run; the re-read is a task (T-0502). The oldest read
(2026-12-04) passes 30 days on 2027-01-03; from then every line older than 30 days is
re-read before ordering. On the order page's "Re-read before ordering" list: the plug lead's own page, the reed
sensor's US price, Mouser's price for the regulator, the idler bearing's flange and whether the T-nut seats in
V-slot. Many prices rest on one session's read, because those sellers' pages refuse the automatic reader. The
wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974).

**Decided and still unpriced: none.** Tools the guides ask you to own, not lines: a soldering iron, a
multimeter, feeler gauges (0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including
1.5 mm, calipers; the order page's tool list is generated from the guide.

**Has the design reached the point you named? No, and it is nearer.** The point (ADR-0023, C-147) is fourteen
lines that must all hold at one commit. The hand-started job that reads them ran again at the head of
`main`, commit a0dd7186 ([run 52424728628](https://github.com/TylerGauntlett/magic-slot/actions/runs/52424728628)): every automatic check
green at that one commit, **11 lines met, 1 not met, 2 left to a person** (yesterday 8, 4 and 2). The job now
ends red on purpose while any line is unmet. **Not met: OP-10**, closed by one publish at the end.
**Still the longest road:** the wire channels in the bases (after your B-006 Part A), the guides' open steps and
their cold read, and the list of what stays unproven (OP-14), written when the rest holds.

| | Line | Now |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met:** G2 ticked, the six interface documents frozen (C-2344) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met at commit a0dd7186 in this run**; run again at the commit that is declared |
| OP-3 | No part is a box | **met: all 199 drawn things are designed.** Still to draw: the channels and plug pockets in the bases (T-0309, after B-006 Part A). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met:** all 51 bought parts have a model and a parts-list line |
| OP-5 | Every position stated once | **met since this run:** all 47 parts and runs the drawing places take their place from it (T-0475). Nine parts the drawing's list holds no instance of are still typed in two places and held equal by a check (C-2378) |
| OP-6 | The full collision check, bought parts included | **met:** green on the drawn parts with 93 bought parts as obstacles, no interference, no accepted exception |
| OP-7 | The demo shows everything you asked for | **met since this run, by the script:** all 31 tasks from your changes are done and no report carries a "behind" note (T-0458). By hand one stale list in the demo's own report is still to be brought up to date (T-0504) |
| OP-8 | One priced parts list, read within 30 days | **met:** 108 rows, nothing unpriced, every bought part has its row. The oldest price read passes 30 days on 2027-01-03; the re-read is a task (T-0502) |
| OP-9 | Print files and a print plan | **met since this run** (T-0473). Read it with care until T-0506 merges: two bins in each other's colour and one black spool short, which the check does not see |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** both installs on the Pi OS image are green, but the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages, further with every guide change. Closed by publishing and pinning the pages once more, as the last change before the order point |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand, read when the other lines are met. Written since yesterday: the thread locker's steps (T-0477), "Open column 2" (T-0462). Not written or behind an open mark: the air tubes (T-0414, after the order), what T-0309 draws, the spare motor cable's saddles (T-0503), B-007 and the print plan in the guides (T-0510). The assembly guide and the manual have had no cold read |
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

**The print plan is new** (`release/print/print-plan.md`, T-0473): every plate in order, with filament and time
from the slicer. **Until T-0506 merges, do not print its plates W5 and W6**: the two bins there are in each
other's colour.

After you order: **B-001** (recognition; two small prints for the lens's film, a part row and a trial piece for
soldering a strip, and since T-0474 a look at the pale cable and the black prints in the picture, step 7f),
**B-002** (pick rig, both stages) and then **B-007, new: the first build** (`human/bench/B-007-first-build.md`,
T-0481), which you read while you follow the guides. None has a verdict; a copy of B-001 or B-002 printed
before 2026-12-29 is stale. **B-002:** step 10 sends you to step 38 (how far a held card hangs, and now how far
the cup closes) before the 500 cycles; it starts with the 2.5 mm posts and says which pair to try next after
doubles or drops (T-0482); step 23 is judged by the spread between any two closings; steps 56 and 57 are new;
it measures one motor wire, which decides whether the spare coil fits. It takes the board's firmware file from
the release page (T-0356). Stage 1 also needs five small printed parts (T-0060) and assumes a soldering iron,
a multimeter, a phone charger, a spare USB cable, a stiff board, a kitchen scale and a scale that reads to
5 kg. B-002's touch error also decides whether one touch is enough to read a pocket's floor (T-0492); one more
touch, at the edge of a pile of cards, is a task (T-0488).

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2346 to C-2395 are the newest (the reviewer's 13 merges and this run's three); start with C-2389 (which posts the pick head is drawn with), C-2360 and C-2359 (column 2 opened with its cards in it, the rail held by tape), C-2370 to C-2372 (the camera's pale cable and plain black prints), C-2356 (N48 stays the magnets' grade), C-2365 (the print files are not committed), C-2376 to C-2378 (what "every position stated once" asks), C-2363 (the architecture states no cost).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2396** | How tall a comb's connectors are taken (T-0484) | Every cell holds the taller type (18.8 mm), since the deck comb's connectors are not assigned yet | Each comb its own type (0.2 mm less where only 221-413s stand) | One line |
| **C-2397** | Which commit the baseline is compared with (T-0485) | The base GitHub merged the pull request into (the merge's first parent), as `demo.yml` does | The base commit named in the event, fetched on its own: one more fetch that can fail | A few lines of the workflow |
| **C-2398** | How long the job may take (T-0485) | 10 minutes | 5 minutes, enough on the numbers of an ordinary day | One number |
| **C-2399** | A base whose `release_checks.py` has no `BASELINE` line (T-0485) | Fails: the line was renamed or reshaped, and the guard would be off without anyone noticing. Moving the line then takes a change to the step in the same pull request | Pass, as before | One line |
| **C-2400** | The track motor's shaft is 17 % over its sheet's side load while a jammed cart is being pushed (T-0486) | Accept it: seconds at a time, a figure for running, and a motor costs about $9 | Run current 0.65 A: inside the sheet as rated (20.5 N), 3.3 times what service needs instead of 4.1; an outboard bearing or a pinion nearer the motor changes drawn parts | One line in the pin file, one in ICD-02; no part changes |
| **C-2401** | A sixth spool of black PLA (T-0506) (T-0506) | Buy six: the slicer's grams and a tenth for waste pass five | Five, with 321 g left for every failed print and purge line | One number; $24.99 |
| **C-2402** | The filament in the bench subset (T-0506) (T-0506) | S-086 and S-087 are marked for B-001 and B-002, which print from them: the subset is 60 lines, $1,259.95 (was 58, $1,085.02) | Leave them out and print the bench pieces from filament at hand | Two texts; the one order is the same either way |
| **C-2403** | The first card on a tray just put back reads off, and its source is out (T-0487) | Doubt that tray where one card and two would read alike; none where only one card fits | Take the reading as the tray's seat, no doubt: fewer prompts, and a double there passes unseen | One condition in `_settle_seat` |
| **C-2404** | An unread last card, or vacuum with no card, set down on a tray just put back, the feed tray out (T-0487) | Log a card and doubt the tray | Log nothing and doubt the tray: right if the cup held nothing, wrong if it held the last card | One line in `_set_down` |
| **C-2405** | A source tray pulled before the first touch, not only a later one (T-0487) | Treated the same: wait for the tray | Leave it as it was (`input_empty`, or a doubt), since the task names the second touch | Remove one call in `_pick` |
| **C-2406** | The look at a tray that was out, and the start-up crash (T-0487) | Corrected here: same rule, same file, a few lines each | A task each | None |
| **C-2407** | Whether step 11c stays although the proposed new search never touches a pile's edge (T-0488) | It stays, and says to skip it once the search has changed | Leave it out and only report the fault: the page would then not cover the job as it is today | Delete one step and two rows |
| **C-2408** | What fails the edge touch (T-0488) | A card left standing, tilted or lifted; sliding flat is only written down | Fail on a slide over 0.5 mm too: stricter, but a card cannot leave its pocket by sliding | One table cell in two files |
| **C-2409** | How many touches (T-0488) | 40, about 15 minutes `[assumed]` | 300, which would show a rate below 1 %: most of a day by hand for a fault with a cheap cure | Repeat the step |
| **C-2410** | The fault in the calibration job (T-0488) | Reported with a worked cure, as a P1 task for `sim` | Changed here: it is another lane's code, a Frozen document and two CI suites | None |
| **C-2411** | What makes a simulated card hang off its cup (T-0493) | Everything that is off at the pick and is no chance: a stall, a turned bridge, a pocket not calibrated, a rack joint | The stall and the bridge alone, as the study had it: no old test changes, but after a calibration around a turned bridge the card would hang off though the cup is centred | One line |
| **C-2412** | Three old test cases that no longer hold (T-0493) | Changed them to the truth, listed above | Keep them by leaving build errors out of the rule | The same line |
| **C-2413** | The chance part of the pick's error (T-0493) | Left out, as the task asks | Count it, as ADR-0003's budget does | One line, and a look at the seeded runs |
| **C-2414** | How a test that needs a jam gets one (T-0493) | It stalls the motor with a card on the cup | Look for seeds that happen to jam | One word per test |
| **C-2415** | How often the machine checks its cart on a level change (T-0494) | Every fifth with an empty cup: 13 s per 100 cards filed, a stall found within 12 cards | Every one: about 65 s per 100 cards, found within 7 cards; filing is over your 30 minutes already | One number |
| **C-2416** | On now, or only once the service uses it (T-0494) | On now: the cart is put right at once, and the lift no longer changes level with the cart stuck outside the tower. Until the app task, a cart that is stuck there may be reported as no answer from the machine | Off until the app task is done | One number (0 is off) |
| **C-2417** | With a card on the cup (T-0494) | It does not check: a failed search would leave a card on a head nobody can move | Check then too, twice as many chances | One condition |
| **C-2418** | Where the dim time is set (T-0498) | A screen of its own, **More › The machine's screen**: the app has no screen called Setup, and the one at `#setup` is titled Calibrate | On the Calibrate screen, or that one renamed Setup in the app and three guides | Small: move one card |
| **C-2419** | Whether Review ticks the best guess now that a photo is there (T-0498) | Still nothing by itself: the printings have no pictures to compare with | Ticked at once, a tap to change it | One line |
| **C-2420** | What wakes the dark screen (T-0498) | A touch, a new item that needs a person, a tray pulled out, a job's end; it goes dark again after the same time, even with the item still open | Bright as long as anything needs a person, which a doubted pocket can do for days | One line |
| **C-2421** | A written-off card cannot be brought back in the app (T-0498) | One question before, no undo | An undo for some seconds; ICD-04 has no route for it | Medium: a new route, so an ADR |
| **C-2422** | How far out a search starts (T-0516) | 4.25 mm: safe for any cup down to a 4.0 mm lip, 16 minutes a calibration | 3.75 mm: about a minute less, safe for the drawn cup (5.2) but not for a smaller one | One constant and two figures in ICD-03 |
| **C-2423** | What the job does when a wall's search trips nothing (T-0516) | Stops at once and names the pocket | Home and try again further out: it might finish, but the lift may have just pushed the head into a wall | One line |
| **C-2424** | How a tray's top is found (T-0516) | Its own floor's touch plus the drawn depth, when lower than the land beside it | Ask for trays to be pushed home more exactly, or accept misread trays | One line |
| **C-2425** | Whether the frozen ICD-03 needs an ADR for this (T-0516) | A change-log line: tuning values and the order of the service's own touches | An ADR naming five lanes that have nothing to change | Write the ADR |
| **C-2426** | Checking the two jobs against each other (T-0516) | 200 walls and the band kept at 0.06 mm | Keep 48 walls and widen the band, which would hide a real difference | One number |
| **C-2427** | How long one stream's Klipper may take before it is killed and its stream failed (T-0496) | 300 s; the longest stream takes about 20 s alone | No limit, as before: a hang uses up the job's 20 min and names nothing | One number (`STREAM_LIMIT_S`) |
| **C-2428** | `sim e2e`'s job limit (T-0496) | Left at 20 min | Lower it, so a hang ends sooner | One line |
| **C-2429** | A column that still holds cards (T-0501) | Refused in the playground, with how many and where the app moves them | Allow it, as a real machine does; its cards are then "not connected" | Keep the detached column's cards in `VM._standing`, and one condition in `_column_off` |
| **C-2430** | Where the words of the steps backward live (T-0501) | In `play.js`, the only page that shows them | In `demo/grow.json` beside the steps forward; the walk-through's page would carry them too | Move six lines |
| **C-2431** | How fine the steps are (T-0501) | The six of adding a column | The manual's sixteen, with the plug, the sensor and the screws | New steps and poses in `grow.json` |
| **C-2432** | When the page offers it (T-0501) | Only while the app waits for a person | Always, on a wall of three | One condition in `play.js` (`mayTake`) |
| **C-2433** | Which follow-ups of the twelve notes become tasks (synthesizer) (synthesizer) | Two: T-0525 (qa: the three bench lines from T-0486, T-0493 and T-0494, and what TH-F12 asks at four columns) and T-0526 (demo: the pictures job's screenshot timeout). The reviewer had made T-0515 to T-0524; the docs line from T-0484 is a note in T-0503; the rest stay proposals | A task for each inbox line, or none | Low |
| **C-2434** | Start the order point job again at main e36f1164 (synthesizer) (synthesizer) | Yes: T-0506, the holder of OP-9's two reservations, merged, and T-0516 (the calibration on the whole head) is in, so the lines that rest on the calibration can be read again (C-2254) | Wait for the guide pin or T-0504 | Low: one run of about 45 min |
| **C-2435** | The lock sweep's scheduled run 52442383313 ended cancelled before any job began (synthesizer) (synthesizer) | No task: re-running it was tried once and GitHub refuses a run without jobs; the next scheduled run clears the line, and the four runs before it are green | A sys task naming the run | Low |
| **C-2436** | Three red pictures runs on main in a day, never three in a row (synthesizer) (synthesizer) | A demo task now (T-0526): the same screenshot timeout each time, and the README's pictures fall behind main after each | Keep waiting for three in a row (C-2395) | Low |

<!-- calls:previous -->
The run before: C-2346 to C-2395, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/ARCHITECTURE.md` changed (T-0470):** its "Cost" section no longer states a price that falls behind; it
points at the order page (`human/orders/order-03-one-order.md`), and no longer calls the filament unpriced
(C-2363). **`docs/REQUIREMENTS.md` did not change.**

Decisions and interfaces that changed since the last update (the six interface documents are Frozen since
2026-12-28; each change below is a value or a sentence with a change-log line, no new name, shape or pin):

- **ADR-0023 (the order point), Amendment 2 (T-0475):** OP-5 reads "no position is typed twice". Nine parts
  that the drawing's list holds no instance of stay typed in two places and are held equal by a check
  (C-2376, C-2378). A dated note says OP-10 asks for the guide pin (T-0470).
- **ADR-0006, Amendment 1 (T-0482):** what the camera sees of a card the head holds, bowed by up to 4.3 mm.
- **ADR-0016, the "Square" row (T-0456):** the beam is set with a ruler behind and a 0.4 mm strip in front.
- **ADR-0027, a dated note (T-0470):** the track chain's loop as drawn.
- **ICD-01 (mechanical), section 4:** one sentence on the held card's hang (T-0482).
- **ICD-02 (electrical):** the air tube's derived length is 1,793 mm, was 1,785; bought as before (T-0456).
- **ICD-06 (vision), sections 1 and 1a:** plain black PLA will do for what faces the card, and the camera's
  cable stays pale (T-0474; a value loosened, `[assumed]` until B-001).
- Still behind: ADR-0016 Amendment 3 says "a drop of thread locker" where the guide now coats and dries
  (T-0509 takes it); ADR-0006 and ADR-0013 say "matte black" where ICD-06 says plain black (ICD-06 wins).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
