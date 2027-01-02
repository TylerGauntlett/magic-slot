# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2027-01-01, evening (UTC), R-20270101-1654-synthesizer (12 merges by the reviewer since the last page, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** No lane report is newly ready for a
   final read (bom's, `lanes/bom/RECORD.md`, can be read as it stands). **Bench work with nothing to buy
   (section 4): B-006 Part A, B-004, B-005 and B-003.** None of them holds the design. **The pick head's
   three pieces may be printed now**, from files made after 2027-01-01 10:20 UTC (item 3). **Base 2
   (`bin_base_board`) changed today:** for the machine, print it from files made after 2027-01-01 08:13 UTC.
2. **One thing to tell us if it applies: the air valve's seller (AHE) does not ship to California and
   takes no returns** (T-0534). If that is where you are, say so in any chat and another seller is found.
3. **Put right since the last page (2027-01-01, morning UTC):**
   - **The pick head has a way that passes on paper.** The clip on its mount plate now slopes down to the
     air tube's bow, and the same print takes either the 4 mm tube or a short piece of soft silicone tube
     on a small barb fitting (T-0600). By calculation the silicone link pushes 72 g at the trip and 117 g
     at full travel, where B-002 allows 80 and 150; the 4 mm tube still misses (115 g and 259 g)
     `[derived from assumed stiffness]`. The guide builds the 4 mm tube until your scale has weighed both
     in B-002 step 18 (C-2712); the guide and B-002 describe this head (T-0605, T-0606). One small line
     joined the order for it (item 5).
   - **Every printed piece has the slicer's own weight and time** in the print plan: 53 pieces on 40
     plates, none estimated (T-0572). Six black, one grey and one PETG spool still cover it.
   - **The pump is drawn from its maker's own drawing** (T-0566): it is round from end to end, so its feet
     in base 2 moved and stand on two pads. **The five air tubes that stand still are checked against
     every drawn part** and against their tightest bend; two faults that found were redrawn (T-0564).
   - **B-002's hand rig has its handle** (T-0568), which stops the plunger where the machine does.
     **B-006 measures the plug's pocket as it is drawn** and looks at the first joint frame before the
     other two are printed (T-0574).
   - **A long job checks its cart every 100 cards, not 50,** and a list's time left counts those checks
     (T-0569). **The tower's screen asks nobody on the internet for anything** (T-0575); without the fix
     its browser called Google up to six ways at every start.
   - **Bookkeeping:** the order point's line on the collision check now says what it rests on: 41 bought
     parts are drawn from a size nobody has measured yet (T-0567); the calibration's minutes are held
     alike in four pages (T-0576).
4. **Found in these merges and not yet put right:**
   - **The silicone link is untested:** that the barb holds and seals in it, and that it does not flatten
     under vacuum, are `[assumed]` until B-002 step 18. If it passes there, it becomes the machine's way.
   - **12 of the page's 17 fixed wires are drawn through something, six through a printed piece**
     (T-0610). It is about the drawing unless a printed piece turns out to have no opening for a wire.
   - The air tubes are not yet checked against the parts that move (T-0609).
   - **From earlier pages, unchanged:** the rack's printed tooth is over its limits on paper at a hard jam
     and stays (C-2679); if it fails at B-006 step 4.12, the pinion on the order (S-044) and four base
     pieces are made again; a coupon that could try it before you order is a task (T-0599). Elec's main
     parts are $273.20 against its own mark of about $240 (C-2645): say so if that is not fine. The pick
     rig's configuration file and cycle script are not written (T-0596); its lip inserts are in review
     (T-0579), its bracket and column have a task (T-0580), its shuttle none. A leftover lock file could
     stop an install on a real Pi after a power cut (T-0601). Vision's report still quotes prices
     (T-0593). Both build guides rest on this repository being public; if you make it private, tell a
     chat first. The pump's speed wire is left to B-002 step 3; the tubes beyond the tee and the pump's
     seat follow B-002 (T-0414, T-0413); the first monthly card data is due on 2027-01-05; the track
     chain has 1.1 mm to spare at four columns; pulling its plug is still the only way to turn the Pi off.
5. **The parts lists: one line added, none dropped or swapped, no other quantity or price changed
   (section 3).** Added: **S-092, a pack of ten barb fittings (SMC M-5AU-4), $6.70**, an alternate that
   B-002 chooses or leaves. Everything on the page is now **$1,787.48** for 110 lines at 32 sellers (was
   $1,780.78 for 109); needed lines $1,627.13 (was $1,620.43).
   **The design has not reached the point you named** ("fully integration tested and plans finalized"),
   and it is close: the pick head's fitting, the slicer's figures and the script's line, which the last
   page listed, are merged today. What is left: one
   cold read of the three guides (T-0570, written and in review), the guide pages pinned for the Pi
   (T-0571), then one full reading of all fourteen lines and the list of what stays unproven. This page
   will say at the top when all fourteen lines are met.
6. **Calls you may want to look at first (`human/calls/CALLS.md`):** **C-2712 (the head is built with the
   4 mm tube first although only the silicone link passes on paper)**; C-2714 (the barb fitting on the
   order before the bench needs it); C-2706 to C-2708 (the pump's feet moved before the pump is
   measured); C-2709 and C-2710 (what makes the collision line "not met"); C-2728 to C-2730 (the tower's
   browser shut off from the internet); C-2735 (gate G3).
   **From the last pages:** C-2679 (the rack's tooth kept although it is over its limits on paper);
   C-2645 (elec's $240 mark is passed); C-2626 (the bench pages reach a builder through the repository);
   C-2616 (a bought part only the page places must be drawn before you order).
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
`main` by the `demo` workflow. Its newest green run built and published them at commit bb13b776 (run 53157763371,
2027-01-01); the runs for the two newest commits were still going when this page was written. The README's
pictures have rendered in every run since T-0526 merged.
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the pages with these merges:** the pick head's mount plate has its sloped clip; the pump is
round and sits on two pads in base 2; the tube from the tee to the track's loop goes round the board deck's
corner and the sensor's tube bends in curves. In the guides: assembly step 4.5 (how the round pump lies) and
step 16.3 with chapter 16's introduction (the tube's mark at 53 mm, the silicone link's four steps).

**Where the page is behind the design:**

- The drawn cables follow the ways kept clear for them (T-0444), but the feed from the board to the track's
  loop is placed by judgement and where the motors' connectors sit is assumed. The wires and tubes
  on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured (T-0413). The pump's and the valve's
  wires start where the board has no socket (T-0604); 12 of 17 fixed wires are drawn through something
  (T-0610). The fixed air tubes are checked where they stand; the head is drawn with the 4 mm tube, and the
  silicone link and its barb are not drawn as parts.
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
moved in these merges. **bom's report can be read as it stands.** **Elec's report says of itself that its
parts cost more ($273.20) than the mark it set for your second look (about $240); see section 0, item 4.**

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 93 of 94 | Proposed. **Merged: the cart checked every 100 cards; the tower's browser shut off from the internet.** In review: T-0583 | not yet |
| [bom](../lanes/bom/RECORD.md) | 30 of 30 | Proposed. One line joined its list (S-092). Nothing queued | not yet |
| [cad](../lanes/cad/RECORD.md) | 84 of 89 | Proposed. **Merged: the head's sloped clip and silicone link, the pump's drawing, the rig's handle, the slicer's figures.** In review: T-0579. Next: T-0580, T-0598, T-0599 | not yet |
| [demo](../lanes/demo/RECORD.md) | 41 of 45 | Proposed. **Merged: the fixed tubes checked.** Next: T-0590, T-0604, T-0609; then T-0610 | not yet |
| [docs](../lanes/docs/RECORD.md) | 46 of 47 | Proposed. **Merged: the head's step in the assembly guide.** Next: what the cold read finds | not yet |
| [elec](../lanes/elec/RECORD.md) | 29 of 30 | Proposed. Nothing merged. Next: T-0602 | not yet |
| [fw](../lanes/fw/RECORD.md) | 40 of 44 | Proposed. Nothing merged. Next: T-0596, T-0601, T-0603. Waiting: T-0571 | not yet |
| [mech](../lanes/mech/RECORD.md) | 49 of 50 | Proposed. Nothing merged. Next: T-0607 | not yet |
| [qa](../lanes/qa/RECORD.md) | 46 of 50 | Proposed. **Merged: B-002 for the new head, B-006 for the drawn pocket, the calibration's minutes.** In review: the cold read (T-0570). Next: T-0578, T-0595, T-0597 | not yet |
| [sim](../lanes/sim/RECORD.md) | 50 of 52 | Proposed. Nothing merged. Next: T-0608, T-0611 | not yet |
| [sys](../lanes/sys/RECORD.md) | 28 of 30 | Proposed. **Merged: the collision line of the order point.** In review: T-0582. Next: T-0584 | not yet |
| [vision](../lanes/vision/RECORD.md) | 28 of 29 | Proposed. Nothing merged. Next: T-0593 | not yet |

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

**Changes since the last update (2027-01-01, morning UTC)**, from `python3 lanes/bom/build_bom.py --changes c9e132cf`:

- **Added: S-092**, barb fitting M5 for soft tube, SMC M-5AU-4, a pack of ten (the least sold; one is
  used), 10 × $0.67 = **$6.70** at SMC Pneumatics, a seller already on the list `[verified]` in
  `lanes/cad/findings/T-0594.md`, 2026-12-31. It is an alternate: B-002 step 18 decides whether the pick
  head uses it (T-0600, C-2714).
- **Dropped: none. Swapped: none. No other quantity and no price changed.**

**Queued, and each may add or change a line before the order:**

- **The pinion S-044 is unchanged:** the rack's tooth stays (C-2679). It is bought for a tooth that is over
  its limits on paper at a hard jam; B-006 step 4.12 tries it.
- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

The magnets stay at Apex (T-0514): moving them would have saved about $1.49 and cost margin at the tower's lid.

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines (the four alternates among them) | $1,620.43 | **$1,627.13**, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,780.78 for 109 lines | **$1,787.48 for 110 lines**, before shipping (about $290 `[assumed: $10 a paid parcel]`, 32 sellers, 3 of them free) and tax |

The machine's own lines ($1,560.72 for 93) and the bench subset are summed on the order page; neither moved.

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

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that
must all hold at one commit. The newest full reading is still the one at commit d5792308
([run 52798461354](https://github.com/TylerGauntlett/magic-slot/actions/runs/52798461354)): **11 lines met, one
not met, two by hand, and every automatic check green at that one commit.** It is read again when the last
change before the order has merged (T-0571), not before. Gate G3 is not ticked (C-2735).
**Closed since the last page:** the pick head's fitting (T-0600) with its guide step (T-0605) and bench
step (T-0606), the slicer's figures (T-0572), the script's line on what the collision check rests on
(T-0567), the fixed tubes (T-0564) and the pump's drawing (T-0566).
**The road now:** one cold read of the three guides (T-0570, in review) and whatever it finds; the guide
pages pinned last (T-0571); one reading of all fourteen lines; and the list of what stays unproven
(OP-14). Prices hold until 2027-01-25.

| | Line | Now (the reading at d5792308, with what changed since and what it does not see) |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met** |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met:** all green at d5792308 |
| OP-3 | No part is a box | **met by the script** (all 201 drawn things designed). Since then the script also asks that a bought part with no drawn seat is listed with what holds it (T-0537; twelve parts, met by the worker's reading). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met by the script:** every bought part has a model. **Closed by hand too: the cup's fitting and the tee are the round type that is bought (T-0563), and the script reads both lists that place parts (T-0537)** |
| OP-5 | Every position stated once | **met** |
| OP-6 | The full collision check, bought parts included | **met:** green, with the bought parts at their real shapes (T-0554), no listed exception. The fixed tubes are checked where they stand (T-0564), not yet against the moves (T-0609); 41 bought parts rest on a size nobody has measured yet, and the line says so from the next reading on (T-0567) |
| OP-7 | The demo shows everything you asked for | **met:** all 34 tasks from your requests done, every bought part lifelike |
| OP-8 | One priced parts list, read within 30 days | **met:** every machine line drawn or exempt, nothing unpriced; oldest price 2026-12-26, good until 2027-01-25. The resistor's row came in since (T-0565) |
| OP-9 | Print files and a print plan | **met.** Every piece's grams and minutes are the slicer's own since T-0572 (53 pieces, 40 plates) |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** both installs are green; the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages. Closed by publishing and pinning them as the last change (T-0571) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand: the cold read is written and in review (T-0570). Behind an open mark by decision: the air tubes and the pump's wiring (T-0414, after the order) |
| OP-12 | The bench tests can start the day parts arrive | **met:** both pages name only parts on the list. B-002's scripts and typed commands run in an automatic check on a simulated board (T-0546); its rig's configuration file and cycle script are not written yet (T-0596); of its rig's printed pieces the test pocket and the handle are drawn (T-0528, T-0568); the lip inserts are in review (T-0579), the bracket and column have a task (T-0580), the shuttle none yet |
| OP-13 | Every bench result you have sent is used | met: none sent yet (seven pages, all requested) |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand; written in full when the other thirteen are met. It will carry the pump's seat and its speed wire, the rack's tooth with the pinion, the pick head's push with its barb fitting, and the 41 unmeasured bought parts |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Do this one first if you do one: the
  base joint is drawn on values only it can confirm.** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2),
  nothing bought: one `bin_base_board` and one `bin_base` (the machine's columns 1 and 2; stock 0.20 mm PLA, no
  brim, no supports; the page gives filament and time, sliced on 2027-01-01: 8 h 13 and 279 g, 8 h 00 and 275 g). **Both bases changed on 2026-12-26 (T-0333, the rail snaps): a pair printed before still serves
  Part A but does not go into the machine.** If you print now, take both files from the same run of the `cad`
  workflow's `print-files` artifact, dated 2026-12-27 or later (the print plan, `release/print/print-plan.md`,
  lists them under its bench plates). Then join them and read, with calipers over two
  filament rods: the leaf's height, the gap between the bases (pass at 0.30 mm or less), the tooth spacing
  across the seam (±0.10 mm), the step across the seam (0.20 mm or less) and 20 latch cycles `[pass marks
  computed from assumed]`; about 2 hours. You need calipers with a depth rod, a 2 mm hex key, a sheet of paper,
  a book or block at least 15 mm thick and a strap or belt of at least 1.5 m. **Parts B and C are written now
  (T-0331) and need parts from the order:** the back sensor's clip in a rail offcut, the joined plug, the
  two-piece joint frame under 1.5 kg, one plug apart stopping the machine. Print no joint frame before Part B's step 3.12. **Part C has two newer steps: 4.11 (T-0509: with column 2 open and no tape, does the top rail stay up) and 4.12 (T-0515: the cart driven against its hard stop on purpose, then a look at the rack's teeth).** **All five bases changed again on 2026-12-30 (T-0309, the wire channels) and the four with teeth on 2026-12-31 (T-0561, rounded roots): a pair printed from older files serves Part A but not the machine. `bin_base_board` changed once more on 2027-01-01 08:13 UTC (T-0566, the pump's feet). Step 3.12 now measures the plug and its folded lead on a paper drawing of the pocket, and a new step 4.13 looks at the first joint frame before the other two are printed (T-0574). Step 4.12 is the step that tries the rack's tooth, which is over its limits on paper (T-0592); its typed commands are checked (T-0546), though four steps still say "console" where the machine has none (T-0595).**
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
step 45 reads the bought plate. The photo station's bin changed on 2026-12-27 (T-0478): print it only from files made after 2026-12-27 18:00 UTC, and it is drawn on values B-001 decides, so it is better left until B-001. **The pick head's three pieces may be printed: from files made after 2027-01-01 10:20 UTC (T-0600), for the machine and for B-002's rig alike; B-002 refuses an older head by its clip's upright front edge (T-0606). Base 2 (`bin_base_board`): from files made after 2027-01-01 08:13 UTC (T-0566). The four bases with teeth: from files made after 2026-12-31 13:00 UTC (T-0561); the tooth stays as drawn (T-0592). The board deck: after 2026-12-31 (T-0558). The end cap's base, the joint frame, the Pi's deck and the tower's base: only from files made after 2026-12-30 22:00 UTC (T-0309, T-0541, T-0552, T-0562).** Anything else for the machine: only from files made on 2026-12-27 or later (five bases and tower pieces changed on 2026-12-26 with
T-0333; bins, lids and the lift stop on 2026-12-26 with T-0465 and T-0460).

**The print plan** (`release/print/print-plan.md`, T-0473) has every plate in order, with filament and time
from the slicer, for every piece since T-0572. Its two bins are in their right colours since T-0506 (the input/output bin grey, the camera
bin black), so plates W5 and W6 are no longer held back; the camera bin itself is still better left until B-001.

After you order: **B-001** (recognition; two small prints for the lens's film, a part row and a trial piece for
soldering a strip, and since T-0474 a look at the pale cable and the black prints in the picture, step 7f),
**B-002** (pick rig, both stages) and then **B-007, new: the first build** (`human/bench/B-007-first-build.md`,
T-0481), which you read while you follow the guides. None has a verdict; a copy of B-001, B-002 or B-006 printed
before 2027-01-01 17:00 UTC is stale (B-002: the printing rule, setup H with the handle and the tube's mark at 53 mm, step 18 before the picks with the silicone link on its barb, T-0568, T-0606; the coil of tube is 2.1 m, T-0587. B-006: steps 3.12 and 4.13, T-0574). **B-002's first step reads the pump's and the valve's labels and the pump's five wires before power; step 3 tries the pump's speed wire three ways (T-0556); step 36 measures the power jack before the tower's base is printed (T-0552); step 45 measures the bought wheel plate's holes, which are drawn from a seller's picture (T-0539).** B-007's typed commands have been run on the real control software (T-0507). B-002's rig needs printed pieces of which the test pocket and the handle are drawn (T-0528, T-0568; T-0579, T-0580 follow). **New in B-002: step 3 names the resistor and the connector for each wire (T-0565); step 11b touches a slope in the rig's own test pocket after a look at the outer peel post (T-0527); step 58 picks a card off its pile's middle (T-0525). New in B-007: readings 1.9 (the strip that squares the beam) and 3.7 (the tower's screen), and step 4.3 counts real stalls over the first 3,000 moves (T-0525, T-0529). B-001 steps 13 to 18 run the machine's own screen program (T-0529).** **B-002:** step 10 sends you to step 38 (how far a held card hangs, and now how far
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

**C-2703 to C-2737 are the newest (the reviewer's 12 merges and this run's three); start with C-2712 (the head built with the 4 mm tube first although only the silicone link passes on paper), C-2714 (the barb fitting on the order now), C-2706 to C-2708 (the pump's feet moved before the pump is measured) and C-2709 (a bought part known not to fit holds the order point).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2738** | Whether missing steps fail OP-11, when every part is on the order (T-0570) (T-0570) | They fail it: ADR-0023 says the guides "cover every part" | Pass it, because nothing is missing from the order, and write the steps after ordering | None: the order point could be declared sooner, with the same gaps open |
| **C-2739** | Who writes the screen's, the magnets' and the panes' steps (T-0570) (T-0570) | Proposed as tasks for docs and cad | Write them here; then this session could not be their cold reader, and they are far more than a sentence each | None |
| **C-2740** | How household things are listed (T-0570) (T-0570) | One row in "Tools you must own": knife, pliers, oil, tweezers, cardboard, cloths, a clock | A row for each, or rows on the parts list | One table row |
| **C-2741** | Whether the check of parts lists against steps (T-0615) waits behind the order point, as T-0570 proposed (reviewer) | It comes before the second cold read: two tasks rewrite those lists first, and a fault found after the read would undo it | Let it hold nothing, as proposed | None: take T-0615 out of two depends_on lists |
| **C-2742** | Where the lip insert sits (T-0579) | A slot through the whole height of the rear wall, filled by a piece of wall | A window under the lead-in with a plug (T-0528's proposal): the slope stays one piece, but a bridge and a level seam lie in the card's way | Two pockets and six inserts again, about 100 g |
| **C-2743** | What holds an insert (T-0579) | A strip of tape across the back | A snap or a sliding groove: no tape, but a fit nobody has measured and a notch in the slope | Six small prints, and the pockets if the slot changes |
| **C-2744** | How many inserts (T-0579) | Two of each, so the card is also laid down past the lip, as in the machine | One of each, in the pocket that is picked from | None: print fewer |
| **C-2745** | Who acts on newer card data (T-0582) | The synthesizer makes one `fw` task; workers and reviewers only copy the line | Whoever sees the line first moves the pin, a few days sooner, at the risk of two sessions doing it | One paragraph in `meta/PROTOCOL.md` |
| **C-2746** | The open-loop line, which has no chapter to name (T-0583) | It ends at "a wire or a contact may be broken." | Point to chapter 8, which only repeats the same three checks | One sentence in `app.js` and ICD-04, one row in `NAMED` |
| **C-2747** | How closely a message points (T-0583) | The chapter's number and what it is about in plain words | Quote the section's title too: quicker to find in the long chapter 8, but two more lines on the machine's small screen | The same sentences in three files |
| **C-2748** | `sensor_failed` says "which plugs at the Pi can be reached" (T-0583) | The Pi's plugs only, which is all chapter 8 covers | "Which plugs can be reached", as before | One sentence in three files |
| **C-2749** | Whether the new text on a broken cover loop holds the order point (T-0617) (reviewer) | Yes: it is written before the second cold read and the pin | After the pin: one task fewer before the order point, but the guides would have to be pinned again | Two `depends_on` lines |
| **C-2750** | Where the pile lies for the 100 deciding picks (T-0578) | Pushed under the lip, the worst the machine can meet | In the middle, or wherever it falls: closer to the average card, but most picks may never touch the lip | None: a few words on the page, 100 picks again |
| **C-2751** | Which reading meets TH-P9 (T-0578) | Only one past the machine's lip, or past the lip the bins are then changed to | Any combination, as before: a wall the machine does not have could pass | One row in `thresholds.md` and two on the page |
| **C-2752** | Keep the picks without a lip (T-0578) | Yes, they come first and choose the posts | Start with the machine's lip and save 100 picks; a failure would then not say whether head or lip is to blame | None: change the order on the page |
| **C-2753** | What changes first when only the lip fails (T-0578) | The posts (printed already), then the bins' lip, the head last | The head first: new parts and stage 1 again | None before the bench |
| **C-2754** | Where the check for left-over conflict markers lives (T-0584) | In `board.py validate`, which every session already runs | A script and workflow step of its own, seen only in CI unless someone remembers it | Move one function; minutes |
| **C-2755** | A document that has to show a marker line (T-0584) | Indent it; no list of exempt files | An allow list by file | A few lines in `meta/board.py` |
| **C-2756 to C-2760** | the window panes: printed in clear PETG, which spool, glued with the gel already bought, on plate W28 (T-0612) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2761 to C-2764** | the screen's steps: a chapter of its own before the bins; the power lead's unknown length left open; a half turn for a cable that comes out the wrong way; the spare cable under tape (T-0613) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2765 to C-2770** | the lift rig of B-002: the head on the machine's own root block, the cup over the rear row, no top bush, the motor's uncut shaft lower, a printed deck, black PLA (T-0580) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2771 to C-2773** | guide pages: another guide's chapter numbers become links too; a guide's own stay plain; the step's title beside a number is optional (T-0590) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2774** | Vision's report has its own cost limit, about $50 for camera and lights, and it is passed (T-0593) | Kept at $50 and said to be passed, for you to see when you read the report | Raise it over today's total (about $65), which would hide that it was passed | One number in the report and one in the script |
| **C-2775** | What counts as "camera and lights" (T-0593) | What the machine carries: camera, strip and polarising film | The three rows the limit was written on, which are still just under it ($49.80) but leave out the film and count a bench-only clip | The ids in one table row |
| **C-2776** | How far past the click the cart stops, in step 4.3 (T-0595) | Not asked for there any more; step 4.9 measures the room | Have the firmware print it | One line in `machine.cfg` and one on the page |
| **C-2777** | The remainder in step 4.3 (T-0595) | The person takes 438, 654 or 870 mm off the travel | Have the firmware print it beside the travel | One line in `machine.cfg` |
| **C-2778** | Step 4.4 while its script is missing (T-0595) | The page says to skip it | A shell loop over `GOTO_POCKET`, as B-007 step 3.4 has | One block on the page |
| **C-2779** | Gate G3 at this run (12 merges; the cold read T-0570 found OP-11 not met) (synthesizer) | Not ticked, and no order-point reading started: OP-10 and OP-11 are not met by what is merged; the chain is T-0614 and T-0618 (in review), T-0615, T-0617, T-0597, T-0601, T-0616, T-0571, and the next reading is at T-0571's merge commit | Start a reading now: 35 minutes of CI for a known answer | None; one workflow run |
| **C-2780** | T-0597 (qa: a new step of B-007) and T-0601 (fw: install.sh past a git lock) each edit SETUP.md and were outside the guide pin's chain (synthesizer) | Both into the depends_on of T-0616 and T-0571 and raised to priority 2: merged after the pin, either would put GUIDE_TAG behind and OP-10 not met again. Both lanes are free before the chain reaches them | Have both wait until after the order point, which leaves the first build without the lens reading and the install without the lock's cure until then | Two entries in two depends_on lists; the order point waits for two more small tasks |
| **C-2781** | Ready work per lane at this run (synthesizer) | One new task, T-0621 (sys: the prices out of mech's and sys's reports, held by no_prices.py; with it the protocol's line on board.py validate). qa's proposed pane line for B-007 went into T-0597, so B-007 is edited once. app, bom, mech and vision get no invented task; cad's proposed screen-cable leg stays in its inbox | A task for every inbox line, to bring each lane to two ready | One task file |

<!-- calls:previous -->
The run before: C-2703 to C-2737, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` did not change** since the last page.

Decisions and interfaces that changed since then (the six interface documents are Frozen since 2026-12-28; each
change below is a value or a sentence with a change-log line, no new name, shape or pin):

- **ADR-0023 (the order point), Amendment 1 (T-0567):** a dated note: OP-6's line also reads whether the
  bought parts were swept at their real shapes, and what that rests on.
- **ICD-02 (electrical) section 4 (T-0600):** the air tube's computed lengths at the head moved by 2 to
  3 mm; both cut lengths stay.
- **ICD-03 section 4 and ICD-04 (T-0569):** a change-log line each: the service's own `HOME` comes every
  100 cards, and how long a stall can go unseen in a list. A tuning value and words.
- **From the last page, unchanged:** ICD-02 sections 4 and 8, ICD-01 (2.1 m of tube, 2,150 mm);
  ADR-0019 decisions 3 and 5; ICD-04, ICD-05 section 3.12, ICD-06 sections 1 and 1a.
- Still behind: ADR-0025 decision 4 says the screen's backlight "dims" where it goes fully off (T-0521);
  ADR-0006 and ADR-0013 say "matte black" where ICD-06 says plain black (ICD-06 wins); ADR-0002 Amendment
  1's 0.15 s to grip leaves the valve out (0.17 s with it); ICD-03 section 6's row for a touch on a
  slope still names the B-003 coupon.

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
