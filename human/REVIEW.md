# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2027-01-02, afternoon (UTC), R-20270102-1346-synthesizer (12 merges by the reviewer since the last page, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** No lane report is newly ready for a
   final read (bom's, `lanes/bom/RECORD.md`, can be read as it stands). **Bench work with nothing to buy
   (section 4): B-003, B-006 Part A, B-004 and B-005.** **One of them can now move the order: B-003 steps
   26 to 34 (new, T-0599) hang a weight from one printed rack tooth.** They need two small prints, a
   16-litre bucket, a scale and cord. If the tooth fails there, the rack gets a coarser tooth and a
   different pinion (S-044) before anything is bought; so do them before you order, if you do any.
   The pick head's three pieces and base 2 may be printed from files made after 2027-01-01 10:20 UTC.
   **If you printed B-002's test pockets before 2027-01-01 18:30 UTC, print both again** (a slot for a lip insert).
2. **One thing to tell us if it applies: the air valve's seller (AHE) does not ship to California and
   takes no returns** (T-0534). If that is where you are, say so in any chat and another seller is found.
3. **The order point is two tasks away.** Everything the first cold read of the guides found missing
   (T-0570) is written and merged:
   - **The forty cover magnets and the five panes have their steps** (T-0614): a new assembly chapter
     19, with one rule for which way round a magnet goes. **The guide's chapters from 19 up moved up
     by one again**, the second time in two days.
   - **The screen's power lead is settled without knowing its length** (T-0618): two 300 mm jumper
     wires lengthen it, no solder. That adds one $1.95 line to the order (item 5).
   - Every chapter's parts list is held to the sum of its steps by a check (T-0615; no number was wrong).
   - **The user manual says how to find a break in the cover loop** (T-0617), with a multimeter, two
     needles and two loose magnets; the app's message sends you there.
   - The setup guide's two small edits are in (T-0597: the first build reads where the camera's lens
     settled; T-0601: an install gets past a lock file a power cut left).
   **What is left:** the second cold read is written and in review (T-0616); then the guide pages are
   pinned for the Pi (T-0571); then one full reading of all fourteen lines and the list of what stays unproven.
   **Also put right since the last page:** B-002's second stage has its software, run in an automatic
   check on a simulated board (T-0596); the 24 V pair to the lights has a cut length (T-0602); on the
   3D page the pump's and the valve's wires start at the sockets they plug into (T-0604).
4. **Found in these merges and not yet put right:**
   - **With the screen's jumper wires on, one 5 V pin of the Pi's header is bare between two single
     sockets** (C-2788). The guide says so at the step; a three-pin housing is the named way back.
   - B-002's lift rig is slower than its own mark at the speeds the firmware is set to (9.3 s a
     cycle against 8 s; T-0622 settles which moves).
   - The valve has about 470 mm of spare wire and no document says where it lies (T-0625).
   - Nobody has tried the cover loop's search on a machine; it and four more places in the manual
     carry an open mark until the first build (parting columns 1 and 2, parting column 1 from the
     tower, a post of columns 1 and 2, a dead input on the control board).
   - That the glue holds a PETG pane to PLA is `[assumed]` until the first pane. If B-002 settles on
     another lip than 0.5 mm, every storage bin is redrawn before one is printed for the wall.
   - B-002's shuttle, the rig's last print, is being drawn (T-0619); B-006 step 4.4's script is not
     written and the page says to skip it (T-0620).
   - **Vision's camera and lights cost more than the mark its report set for your second look** (about
     $60 against about $50; C-2774). Elec's is passed too ($273.20 against about $240, C-2645). Say so
     if either is not fine.
   - **From earlier pages, unchanged:** the silicone link on the pick head is untested until B-002 step
     18; the rack's printed tooth is over its limits on paper at a hard jam and stays (C-2679; if it
     fails at B-006 step 4.12, the pinion S-044 and four base pieces are made again; B-003 steps 26
     to 34 try one tooth first); fixed wires on the page still pass through drawn pieces
     (T-0610) and the air tubes are being checked against the parts that move (T-0609). Both build
     guides rest on this repository being public; if you make it private, tell a chat first. The
     pump's speed wire is left to B-002 step 3; the tubes beyond the tee and the pump's seat follow
     B-002 (T-0414, T-0413); the first monthly card data is due on 2027-01-05; the track chain has
     1.1 mm to spare at four columns; pulling its plug is still the only way to turn the Pi off.
5. **The parts lists: one line added, none dropped or swapped, no other quantity or price changed
   (section 3).** Added: **S-094, a strip of ten 300 mm jumper wires for the screen's power lead,
   $1.95** at Adafruit, a seller already on the list. Everything on the page is now **$1,814.42** for
   112 lines at 32 sellers (was $1,812.47 for 111); needed lines $1,654.07 (was $1,652.12).
   **The design has not reached the point you named** ("fully integration tested and plans finalized").
   What is left, in order: the second cold read (T-0616, in review); the guide pages pinned for the Pi
   (T-0571); then one full reading of all fourteen lines and the list of what stays unproven.
   This page will say at the top when all fourteen lines are met.
6. **Calls you may want to look at first (`human/calls/CALLS.md`):** **C-2788 (the bare 5 V pin at the
   screen's jumpers)**; C-2782 (the assembly guide numbered anew a second time); C-2805 to C-2807 (the
   rack tooth's bench test); C-2796 (dark paper outside the camera bin's pane, not tape inside);
   C-2824 and C-2825 (gate G3; two proposals kept out of the guides until they are pinned).
   **From the last page:** C-2756 to C-2760 (the panes: clear PETG, printed, glued); C-2738 (missing
   steps fail the cold read); C-2761 to C-2764 (the screen's chapter); C-2750 to C-2753 (which picks
   decide B-002); C-2765 to C-2770 (B-002's lift rig); C-2774 (vision's cost mark).
   **From earlier pages:** C-2712 (the head is built with the 4 mm tube first although only the
   silicone link passes on paper); C-2714 (the barb fitting on the order); C-2706 to C-2708 (the pump's
   feet); C-2728 to C-2730 (the tower's browser shut off from the internet); C-2679 (the rack's tooth
   kept); C-2626 (the bench pages reach a builder through the repository).
   **Still standing:** ADR-0002 Amendment 1 (the pump and the valve); C-2471 (card data only with a
   release); C-2400 (the track motor's shaft over its sheet at a jam, accepted); C-2415 to C-2417 (how
   often the machine checks its cart); C-2421 (a written-off card cannot be brought back in the app);
   C-2344 (gate G2); C-2340 (the back cover for a dropped card); 0.8 mm at the
   calibration's last reading (C-2293); photos are in the first machine (C-2272); the machine tidies by
   itself after a minute (C-2234 to C-2238); the pump does not stop by itself when the control board loses
   its USB link (C-2226); a power cut with the cart half out of the tower on the bottom level ends in an
   error and a move by hand (C-2102); every printed part black (C-2142); the control
   board cannot be reached by hand once the machine is closed (C-2081); the pump's seat is drawn after
   the order (C-2205); thin margins where the tower meets the first column (0.03 to 0.12 mm, B-003
   measures); C-2356 (N48 stays); C-2365 (the print files come from the check's artifact, which needs a
   GitHub login); the three guides in a browser: https://tylergauntlett.github.io/magic-slot/guide/
   (drafts, C-2098); one setting only you can change (C-212): require a pull request on `main`.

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
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged). **It goes back to Home after two minutes without a touch (T-0530, merged 2026-12-30).** **The assembly guide builds it in (chapter 18, T-0613, merged 2027-01-01), and two jumper wires lengthen its power lead (T-0618, merged 2027-01-02)** |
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
`main` by the `demo` workflow. Its newest green run built and published them at commit 8fc20d2f (run 53299356974,
2027-01-02 12:46 UTC); the run for the newest commit (T-0604's wires) was still running (53305725788) when this page was written.
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the pages with these merges:** on the 3D page the pump's wire starts at the board's
E0 terminal and the valve's in its FAN0 socket (T-0604); the old valve run passed through the coil of
motor cable. In the guides: assembly chapter 19 for the magnets and the panes, its chapters from 20 up
renumbered, step 18.4 for the screen's jumper wires, and a new part in the manual's chapter 8.

**Where the page is behind the design:**

- The drawn cables follow the ways kept clear for them (T-0444), but the feed from the board to the track's
  loop is placed by judgement and where the motors' connectors sit is assumed. The wires and tubes
  on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured (T-0413). The pump's other three
  wires are told, not drawn, and the valve's spare wire has no place yet (T-0625); other fixed wires
  still pass through drawn pieces (T-0610). The fixed air tubes are checked where they stand; the head is drawn with the 4 mm tube, and the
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
moved in these merges. **bom's report can be read as it stands.** **Two reports say of themselves that
they passed the cost mark they set for your second look: elec's ($273.20 against about $240) and
vision's (about $60 against about $50, C-2774); see section 0, item 4.**

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 94 of 95 | Proposed. Nothing merged. Next: T-0623 | not yet |
| [bom](../lanes/bom/RECORD.md) | 30 of 31 | Proposed. One line joined its list (S-094). Next: T-0626 | not yet |
| [cad](../lanes/cad/RECORD.md) | 89 of 91 | Proposed. **Merged: the rack tooth's coupons; one build for all its tests.** In progress: T-0619 | not yet |
| [demo](../lanes/demo/RECORD.md) | 43 of 45 | Proposed. **Merged: the pump's and the valve's wires at their sockets.** In progress: T-0609; then T-0610 | not yet |
| [docs](../lanes/docs/RECORD.md) | 50 of 51 | Proposed. **Merged: the magnets' and panes' chapter; the parts-list check; the cover loop's break.** Nothing queued | not yet |
| [elec](../lanes/elec/RECORD.md) | 31 of 32 | Proposed. **Merged: the screen's power lead; the lights' cut length.** Next: T-0625 | not yet |
| [fw](../lanes/fw/RECORD.md) | 43 of 45 | Proposed. **Merged: the rig's configuration and cycle script; the install past a lock file; a steadier firmware build check.** Next: T-0620. Last: T-0571 | not yet |
| [mech](../lanes/mech/RECORD.md) | 49 of 50 | Proposed. Nothing merged. In review: T-0607 | not yet |
| [qa](../lanes/qa/RECORD.md) | 50 of 53 | Proposed. **Merged: the first build reads the lens.** In review: the second read (T-0616). Next: T-0622, T-0624 | not yet |
| [sim](../lanes/sim/RECORD.md) | 50 of 52 | Proposed. Nothing merged. In progress: T-0608; then T-0611 | not yet |
| [sys](../lanes/sys/RECORD.md) | 30 of 31 | Proposed. Nothing merged. Next: T-0621 | not yet |
| [vision](../lanes/vision/RECORD.md) | 29 of 29 | Proposed. Nothing merged. Nothing queued | not yet |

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

**Changes since the last update (2027-01-02, night UTC)**, from `python3 lanes/bom/build_bom.py --changes 64849083`:

- **Added: S-094**, female/male jumper wires, a strip of ten, 300 mm, **$1.95** at Adafruit, a seller
  already on the list; price and page are on the order page. Two of them lengthen the screen's
  power lead to the Pi (T-0618); it also joins the bench subset (B-001 step 18).
- **Dropped: none. Swapped: none. No other quantity and no price changed.**
- The bench subset (what B-001 and B-002 need) is 72 lines, $1,367.32.
- Three notes in the list are stale and change no quantity: the two 18 AWG rolls say "about 3 m" of
  runs where it is less, and the cable ties' note names slots the tee no longer has (T-0626).

**Queued, and each may add or change a line before the order:**

- **The pinion S-044:** the rack's tooth stays (C-2679), over its limits on paper at a hard jam.
  **B-003 steps 26 to 34 can try one tooth before the order** (section 4); a fail there changes the
  tooth and the pinion before anything is bought. B-006 step 4.12 tries it on the machine's own base.
- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

The magnets stay at Apex (T-0514): moving them would have saved about $1.49 and cost margin at the tower's lid.

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines (the four alternates among them) | $1,652.12 | **$1,654.07**, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,812.47 for 111 lines | **$1,814.42 for 112 lines**, before shipping (about $290 `[assumed: $10 a paid parcel]`, 32 sellers, 3 of them free) and tax |

The machine's own lines are $1,587.66 for 95 (was $1,585.71 for 94); the bench subset is summed on the order page.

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
change before the order has merged (T-0571), not before. Gate G3 is not ticked (C-2824).
**Since the last page the road got shorter:** everything the first cold read found missing is
written and merged (section 0, item 3).
**The road now:** the second cold read (T-0616, in review); the guide pages pinned last (T-0571); one
reading of all fourteen lines; and the list of what stays unproven (OP-14). If the second read finds
a gap, its cure comes before the pin. Prices hold until 2027-01-25; past that date they are read again first.

| | Line | Now (the reading at d5792308, with what changed since and what it does not see) |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met** |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met:** all green at d5792308 |
| OP-3 | No part is a box | **met by the script** (all 201 drawn things designed). Since then the script also asks that a bought part with no drawn seat is listed with what holds it (T-0537; twelve parts, met by the worker's reading). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met by the script:** every bought part has a model. **Closed by hand too: the cup's fitting and the tee are the round type that is bought (T-0563), and the script reads both lists that place parts (T-0537)** |
| OP-5 | Every position stated once | **met** |
| OP-6 | The full collision check, bought parts included | **met:** green, with the bought parts at their real shapes (T-0554), no listed exception. The fixed tubes are checked where they stand (T-0564), not yet against the moves (T-0609); 41 bought parts rest on a size nobody has measured yet, and the line says so from the next reading on (T-0567) |
| OP-7 | The demo shows everything you asked for | **met:** all 34 tasks from your requests done, every bought part lifelike |
| OP-8 | One priced parts list, read within 30 days | **met:** every machine line drawn or exempt, nothing unpriced; oldest price 2026-12-26, good until 2027-01-25. The resistor's, the clear spool's and the jumper wires' rows came in since (T-0565, T-0612, T-0618) |
| OP-9 | Print files and a print plan | **met.** Every piece's grams and minutes are the slicer's own (T-0572; the panes' plate and the rig's since) |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** both installs are green; the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages. Closed by publishing and pinning them as the last change (T-0571) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | **not met yet:** the first cold read (T-0570) found no step for the screen, for 40 of 46 magnets or for the five panes. All three are written and merged (T-0613, T-0614, T-0618), with a check of the parts lists (T-0615); the second read is in review (T-0616). Behind an open mark by decision: the air tubes and the pump's wiring (T-0414, after the order), and five places in the manual that wait for a built machine (T-0617) |
| OP-12 | The bench tests can start the day parts arrive | **met:** both pages name only parts on the list. B-002's scripts and typed commands run in an automatic check on a simulated board (T-0546); so do its rig's configuration file and cycle script (T-0596); of its rig's printed pieces all are drawn but the shuttle (T-0619, in progress) |
| OP-13 | Every bench result you have sent is used | met: none sent yet (seven pages, all requested) |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand; written in full when the other thirteen are met. It will carry the pump's seat and its speed wire, the rack's tooth with the pinion, the pick head's push with its barb fitting, the 41 unmeasured bought parts, the bins' lip, the panes' glue and the bare 5 V pin at the screen's jumpers |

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
  two-piece joint frame under 1.5 kg, one plug apart stopping the machine. Print no joint frame before Part B's step 3.12. **Part C has two newer steps: 4.11 (T-0509: with column 2 open and no tape, does the top rail stay up) and 4.12 (T-0515: the cart driven against its hard stop on purpose, then a look at the rack's teeth).** **All five bases changed again on 2026-12-30 (T-0309, the wire channels) and the four with teeth on 2026-12-31 (T-0561, rounded roots): a pair printed from older files serves Part A but not the machine. `bin_base_board` changed once more on 2027-01-01 08:13 UTC (T-0566, the pump's feet). Step 3.12 now measures the plug and its folded lead on a paper drawing of the pocket, and a new step 4.13 looks at the first joint frame before the other two are printed (T-0574). Step 4.12 is the step that tries the rack's tooth, which is over its limits on paper (T-0592); its typed commands are checked (T-0546). Since 2027-01-02 the page gives the two lines that send the machine a command and read its answer, and says a mistyped command is answered `ok` (T-0595); step 4.4 is skipped until its script is written (T-0620). Part A did not change.**
- **B-005 — the shelf joint:** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. A lower piece printed before 2026-12-22 has no slot for the cover's hook and still
  counts (T-0239); pieces printed before the floor edges changed (T-0465) count too. For bins you mean to keep
  in the machine, print from files made after 2026-12-26.
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print, then measure): `human/bench/B-003-tolerance-coupon.md`. Eleven
  files (T-0312, T-0599). If the slicer says over two hours, step 3 says what to leave off. **New: steps
  26 to 34 hang a weight from the tip of one printed rack tooth** (two small prints, `rack_teeth` twice
  and `tooth_hook`; a 16-litre bucket, a scale and cord). **Do these before the parts order:** the page
  says which result asks for a coarser tooth, and that changes one bought part (the pinion S-044).
  A pass says nothing about a thousand blows; B-006 step 4.12 still tries that.

**Also possible any time, at a computer:** save a deck from the playground as a Moxfield CSV and try to import it
at Moxfield; that it is accepted is `[assumed]` (T-0441). Tell any chat what happened.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

**Do not print yet:** the block that carries the reach and the lift nut (P-028): the nut it grips is measured
with calipers first (B-002 step 49), and the nut comes with the order; it is then printed before B-002's second stage, whose rig uses it (T-0580). The rig's deck waits for its shuttle to be drawn (T-0619, in progress). The cart bridge (P-030) is printed after B-002
step 45 reads the bought plate. The photo station's bin changed on 2026-12-27 (T-0478): print it only from files made after 2026-12-27 18:00 UTC, and it is drawn on values B-001 decides, so it is better left until B-001. **The pick head's three pieces may be printed: from files made after 2027-01-01 10:20 UTC (T-0600), for the machine and for B-002's rig alike; B-002 refuses an older head by its clip's upright front edge (T-0606). Base 2 (`bin_base_board`): from files made after 2027-01-01 08:13 UTC (T-0566). The four bases with teeth: from files made after 2026-12-31 13:00 UTC (T-0561); the tooth stays as drawn (T-0592). The board deck: after 2026-12-31 (T-0558). The end cap's base, the joint frame, the Pi's deck and the tower's base: only from files made after 2026-12-30 22:00 UTC (T-0309, T-0541, T-0552, T-0562).** Anything else for the machine: only from files made on 2026-12-27 or later (five bases and tower pieces changed on 2026-12-26 with
T-0333; bins, lids and the lift stop on 2026-12-26 with T-0465 and T-0460).

**The print plan** (`release/print/print-plan.md`, T-0473) has every plate in order, with filament and time
from the slicer, for every piece since T-0572. Its two bins are in their right colours since T-0506 (the input/output bin grey, the camera
bin black), so plates W5 and W6 are no longer held back; the camera bin itself is still better left until B-001.

After you order: **B-001** (recognition; two small prints for the lens's film, a part row and a trial piece for
soldering a strip, and since T-0474 a look at the pale cable and the black prints in the picture, step 7f),
**B-002** (pick rig, both stages) and then **B-007, new: the first build** (`human/bench/B-007-first-build.md`,
T-0481), which you read while you follow the guides. None has a verdict; a copy of B-001, B-002, B-006 or B-007 printed
before 2027-01-02 07:15 UTC is stale (B-002, B-006 and B-007: the assembly guide's step numbers from chapter 19 up, T-0614, and from 18 up before that, T-0613; B-001: step 18 (f) records the screen's lead, T-0618; B-007: step 3.8 reads the lens position and the room light, T-0597; B-002: stage 2's configuration file and cycle script, T-0596; B-002: step 8b, 100 picks past the machine's own lip, which alone decides, T-0578; the lip inserts and a slotted test pocket, T-0579; stage 2's rig with its table of prints and nine steps, T-0580; B-006: the two command lines, T-0595; and from before: B-002: the printing rule, setup H with the handle and the tube's mark at 53 mm, step 18 before the picks with the silicone link on its barb, T-0568, T-0606; the coil of tube is 2.1 m, T-0587. B-006: steps 3.12 and 4.13, T-0574). **B-002's first step reads the pump's and the valve's labels and the pump's five wires before power; step 3 tries the pump's speed wire three ways (T-0556); step 36 measures the power jack before the tower's base is printed (T-0552); step 45 measures the bought wheel plate's holes, which are drawn from a seller's picture (T-0539).** B-007's typed commands have been run on the real control software (T-0507). B-002's rig needs printed pieces, all drawn but the shuttle (T-0619, in progress). **New in B-002: step 3 names the resistor and the connector for each wire (T-0565); step 11b touches a slope in the rig's own test pocket after a look at the outer peel post (T-0527); step 58 picks a card off its pile's middle (T-0525). New in B-007: readings 1.9 (the strip that squares the beam) and 3.7 (the tower's screen), and step 4.3 counts real stalls over the first 3,000 moves (T-0525, T-0529). B-001 steps 13 to 18 run the machine's own screen program (T-0529).** **B-002:** step 10 sends you to step 38 (how far a held card hangs, and now how far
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

**C-2782 to C-2826 are the newest (the reviewer's 12 merges and this run's three); start with C-2788 (the bare 5 V pin at the screen's jumpers), C-2782 (the assembly guide numbered anew), C-2805 to C-2807 (the rack tooth's bench test), C-2796 (dark paper outside the camera bin's pane) and C-2825 (two proposals kept out of the guides until they are pinned).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2827** | The tube's rows in block 10 (T-0607) | Removed, with a pointer to `cable_runs.py` | Move the cad loading out of `cable_runs.py` so that the length can be imported | A change in elec's file and a row here |
| **C-2828** | Rows over a limit only in a fault or a bench state (T-0607) | A word of their own, `KNOWN` | Leave them `ok`, or call them `OVER`, which would lengthen T-0592's list of accepted rows | One keyword a row |
| **C-2829** | Whether two missing household things fail OP-11 (T-0616) (T-0616) | Yes: the procedure's pass is "no gap", and it names tools and consumables | Call them trivial and pass the read at e8a77ebe | None; the synthesizer can weigh it when it reads the line |
| **C-2830** | How the meter's tips stay on the wires in steps 13.8 and 14.10 (T-0616) (T-0616) | Tape, which the builder has | Clips for the meter as one more tool to own or buy | One line in the tools list and two steps |
| **C-2831** | Whether this session passes its own corrections (T-0616) (T-0616) | No: it is now an author of the text | Re-read the changed lines here and call OP-11 met | None |
| **C-2832** | The playground's camera (T-0608) | Left without a lens, so its first step stays short | The sweep there too, and a wait about five times as long before the first card | A small task: `LensCamera` for `TwinCamera` in `hardware.py`, its settings with it, and the filled machines built again |
| **C-2833** | How the blur is drawn (T-0608) | Even over the card, sharpest where the bent-card model says a sweep stops | The bent card itself, as `test_focus.py` draws it: truer, slower, and already tested there | `LensCamera.capture` |
| **C-2834** | How a tube counts in the order point's OP-6 (T-0609) | Apart from the bought parts that stand, with a count of its own | Count the tubes as bought parts, which would raise that number by five | One line in `bought_obstacles()` |
| **C-2835** | Column 2's bins on their way out (`bins_out.py`) (T-0609) | The fixed tubes stand there too | Leave them out and keep that row `[assumed]` | One filter in `standing()` |
| **C-2836** | Where a wire ends (T-0610) | At the face of what it goes into, with no list of exceptions | Drawn into the plug or pin, with a limit for each | Points in `demo/components.json` and a row in `KNOWN` for each |
| **C-2837** | The order in the notch beside the tower (T-0610) | The 24 V pair, the home switch's pair and the Pi's cord on the floor, the tray pairs over them | The tray pairs on the floor, as drawn before | A few points for each run |
| **C-2838** | The strips' leads under the camera bin (T-0610) | Behind the camera's flat cable | In front of it, under the cable's fold | Three points in each run |
| **C-2839** | How the shuttle is led (T-0619) | A key under it in a slot of the deck, whose ends are the stops | Lips round the deck's edges: no slot, but they print only with supports, and there is no room for one at the back | The deck and the shuttle again, 176 g |
| **C-2840** | The pockets' distance on the rig (T-0619) | 75 mm, with a fence between them | The machine's 72 mm, with nothing between them that holds pocket A | One constant; three prints |
| **C-2841** | Where the tray's seat, pull, droop and switch are tried (steps 23 to 25, 31) (T-0619) | On a table: no motor takes part | On the lift, as the page had it: the whole tray does not go there | Text only |
| **C-2842** | What steps 32 and 51 pick from (T-0619) | A drawn piece of the bin and a tray of its own with short runners, 104 g with the tunnels | Cut the runners off one of the machine's trays: 37 g less, but one tray to print again for the machine | None: the cut can still be made |
| **C-2843** | The flat plate of steps 21 and 58 (T-0619) | The shuttle's own floor with paper on it | A plate laid in: one more thing to find | Text only |
| **C-2844** | The sweep's own one-line OP-6 sentence, which would have said "nothing in this sweep stands against it" beside an owned misfit (T-0611) | It names the misfit and its task and says not met, as it does for an accepted exception | Leave the sentence alone, since the task asks only for the test and the comment | Two lines in `collide.op6()` |
| **C-2845** | How sys's report states what is lost if the suction cup fails on the bench (T-0621) | The twelve parts by register id, no sum; the sum today ($250.98, was $151.68) is in this finding | Keep a sum in the report, which goes stale with every price read | One sentence |
| **C-2846** | Which parts count as lost with the vacuum head (T-0621) | Those the machine or the bench rig needs for it | Also the comparison and alternate parts (S-006, S-008 to S-010, S-092), bought to be tried once whatever the result | One sentence |

<!-- calls:previous -->
The run before: C-2782 to C-2826, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` did not change** since the last page.

Decisions and interfaces that changed since then (the six interface documents are Frozen since 2026-12-28; each
change below is a value or a sentence with a change-log line, no new name, shape or pin):

- **ICD-02 (electrical; T-0618, T-0602):** `W19`, the screen's power lead with its jumper wires, the
  three cases and the voltage lost; a cut length for `W08` in sections 7 and 8. Values and change-log
  lines; no pin, name or way.
- **ICD-04 (the service's API; T-0617):** one quoted sentence (the cover loop's message names the
  manual's chapter 8) and a change-log line; no path, field, value or code.
- **From the last page, unchanged:** ICD-04's stop prompts (T-0583); ICD-02 section 7's step numbers
  (T-0613); ADR-0012 section 7 (P-008 and P-010 drawn, T-0580).
- Still behind: ADR-0025 decision 4 says the screen's backlight "dims" where it goes fully off (T-0521);
  ADR-0006 and ADR-0013 say "matte black" where ICD-06 says plain black (ICD-06 wins); ADR-0002 Amendment
  1's 0.15 s to grip leaves the valve out (0.17 s with it); ICD-03 section 6's row for a touch on a
  slope still names the B-003 coupon.

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
