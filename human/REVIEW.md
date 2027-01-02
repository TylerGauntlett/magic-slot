# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2027-01-02, night (UTC), R-20270102-0304-synthesizer (12 merges by the reviewer since the last page, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** No lane report is newly ready for a
   final read (bom's, `lanes/bom/RECORD.md`, can be read as it stands). **Bench work with nothing to buy
   (section 4): B-006 Part A, B-004, B-005 and B-003.** None of them holds the design. The pick head's
   three pieces and base 2 may be printed from files made after 2027-01-01 10:20 UTC. **If you printed
   B-002's test pockets before 2027-01-01 18:30 UTC, print both again:** they now have a slot for a lip insert.
2. **One thing to tell us if it applies: the air valve's seller (AHE) does not ship to California and
   takes no returns** (T-0534). If that is where you are, say so in any chat and another seller is found.
3. **The order point moved further off, for a good reason.** A reader who had not built the guides read
   all three as a first builder would (T-0570) and found the assembly guide **had no step for the
   machine's screen, for 40 of the 46 magnets, or for the five window panes**, and that seven household
   tools and five parts counts were wrong (those are corrected). So the line "the guides cover every
   part" is not met, and five tasks came before the second read. Two are merged:
   - **The window panes are settled: printed in clear PETG and glued in** (T-0612). That adds one spool
     to the order (item 5) and one plate to the print plan.
   - **The assembly guide builds the screen in** (T-0613): a new chapter 18 sets the lift's home switch,
     puts the screen in its frame and on the tower, and plugs it in at the Pi before any bin stands.
     **The guide's chapters from 19 up moved up by one.**
   **Also put right since the last page:** the app's stop messages name the user manual's chapter
   (T-0583); on the guide pages a step of another guide is a link (T-0590); B-002 always tries the
   machine's own 0.5 mm lip for 100 picks, and only that reading passes (T-0578); B-002's rig has its
   lip inserts, bracket and column drawn (T-0579, T-0580); B-006 gives the two lines that send a
   command and no longer says "console" (T-0595); vision's report quotes no prices (T-0593).
4. **Found in these merges and not yet put right:**
   - **How long the screen's own power lead is, is published nowhere we could read, and it must reach
     about 390 mm** (T-0618, in review). It may add a small lead to the order.
   - The magnets' and the panes' steps are written and in review (T-0614); a check of every chapter's
     parts list (T-0615) and how to find a broken cover wire (T-0617) follow, then the second read (T-0616).
   - **Vision's camera and lights cost more than the mark its report set for your second look** (about
     $60 against about $50, since the polarising film became a part; C-2774). Elec's is passed too
     ($273.20 against about $240, C-2645). Say so if either is not fine.
   - That the glue holds a PETG pane to PLA is `[assumed]` until the first pane. If B-002 settles on
     another lip than 0.5 mm, every storage bin is redrawn before one is printed for the wall.
   - B-002's shuttle, the rig's last print, is not drawn (T-0619); B-006 step 4.4's script is not
     written and the page says to skip it (T-0620); the rig's configuration file is being written (T-0596).
   - **From earlier pages, unchanged:** the silicone link on the pick head is untested until B-002 step
     18; the rack's printed tooth is over its limits on paper at a hard jam and stays (C-2679; if it
     fails at B-006 step 4.12, the pinion S-044 and four base pieces are made again; a coupon that
     could try it first is T-0599); 12 of the page's 17 fixed wires are drawn through something
     (T-0610) and the air tubes are not yet checked against the parts that move (T-0609); a leftover
     lock file could stop an install after a power cut (T-0601). Both build guides rest on this
     repository being public; if you make it private, tell a chat first. The pump's speed wire is left
     to B-002 step 3; the tubes beyond the tee and the pump's seat follow B-002 (T-0414, T-0413); the
     first monthly card data is due on 2027-01-05; the track chain has 1.1 mm to spare at four
     columns; pulling its plug is still the only way to turn the Pi off.
5. **The parts lists: one line added, none dropped or swapped, no other quantity or price changed
   (section 3).** Added: **S-093, one 1 kg spool of clear PETG for the five window panes, $24.99** at
   Printed Solid. Everything on the page is now **$1,812.47** for 111 lines at 32 sellers (was
   $1,787.48 for 110); needed lines $1,652.12 (was $1,627.13).
   **The design has not reached the point you named** ("fully integration tested and plans finalized").
   What is left, in order: the two tasks in review (T-0614, T-0618); T-0615 and T-0617; two small
   edits of the setup guide (T-0597, T-0601); the second cold read (T-0616); the guide pages pinned for
   the Pi (T-0571); then one full reading of all fourteen lines and the list of what stays unproven.
   This page will say at the top when all fourteen lines are met.
6. **Calls you may want to look at first (`human/calls/CALLS.md`):** **C-2756 to C-2760 (the panes:
   clear PETG, printed, glued)**; C-2738 (missing steps fail the cold read although no part is missing
   from the order); C-2761 to C-2764 (the screen's chapter); C-2750 to C-2753 (which picks decide
   B-002); C-2765 to C-2770 (B-002's lift rig); C-2774 (vision's cost mark); C-2779 and C-2780 (gate G3;
   two more tasks before the pin).
   **From the last pages:** C-2712 (the head is built with the 4 mm tube first although only the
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
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged). **It goes back to Home after two minutes without a touch (T-0530, merged 2026-12-30).** **The assembly guide builds it in (chapter 18, T-0613, merged 2027-01-01)** |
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
`main` by the `demo` workflow. Its newest green run built and published them at commit d6d306e7 (run 53233491796,
2027-01-02); the run for the newest commit was queued when this page was written.
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the pages with these merges:** nothing on the 3D page (the panes were always drawn
clear). In the guides: the assembly guide's new chapter 18 for the screen, its chapters from 19 up
renumbered, and a step of another guide is now a link to it.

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
moved in these merges. **bom's report can be read as it stands.** **Two reports say of themselves that
they passed the cost mark they set for your second look: elec's ($273.20 against about $240) and now
vision's (about $60 against about $50, C-2774); see section 0, item 4.**

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 94 of 94 | Proposed. **Merged: the stop messages name the manual's chapter.** Nothing queued | not yet |
| [bom](../lanes/bom/RECORD.md) | 30 of 30 | Proposed. One line joined its list (S-093). Nothing queued | not yet |
| [cad](../lanes/cad/RECORD.md) | 87 of 91 | Proposed. **Merged: the clear panes; the rig's lip inserts, bracket and column.** Next: T-0598, T-0599, T-0619 | not yet |
| [demo](../lanes/demo/RECORD.md) | 42 of 45 | Proposed. **Merged: links between the guide pages.** Next: T-0604, T-0609; then T-0610 | not yet |
| [docs](../lanes/docs/RECORD.md) | 47 of 51 | Proposed. **Merged: the screen's chapter.** In review: T-0614. Next: T-0615, T-0617 | not yet |
| [elec](../lanes/elec/RECORD.md) | 29 of 31 | Proposed. Nothing merged. In review: T-0618. Next: T-0602 | not yet |
| [fw](../lanes/fw/RECORD.md) | 40 of 45 | Proposed. Nothing merged. In progress: T-0596. Next: T-0601, T-0603, T-0620. Last: T-0571 | not yet |
| [mech](../lanes/mech/RECORD.md) | 49 of 50 | Proposed. Nothing merged. Next: T-0607 | not yet |
| [qa](../lanes/qa/RECORD.md) | 49 of 51 | Proposed. **Merged: the cold read; B-002's lip; B-006's commands.** Next: T-0597; then the second read (T-0616) | not yet |
| [sim](../lanes/sim/RECORD.md) | 50 of 52 | Proposed. Nothing merged. Next: T-0608, T-0611 | not yet |
| [sys](../lanes/sys/RECORD.md) | 30 of 31 | Proposed. **Merged: the card data's line; a check for left-over merge marks.** Next: T-0621 | not yet |
| [vision](../lanes/vision/RECORD.md) | 29 of 29 | Proposed. **Merged: the prices out of its report; its cost mark is passed.** Nothing queued | not yet |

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

**Changes since the last update (2027-01-01, evening UTC)**, from `python3 lanes/bom/build_bom.py --changes 500d2572`:

- **Added: S-093**, PETG filament, clear, 1.75 mm, one 1 kg spool (Jessie Premium PETG Clear), **$24.99**
  at Printed Solid, a seller already on the list; price and page are on the order page. It prints the
  five window panes (T-0612, C-2756 to C-2760).
- **Dropped: none. Swapped: none. No other quantity and no price changed.** Two descriptions name the
  panes now: the glue S-073 (it also glues them in) and the black filament S-086.
- The bench subset (what B-001 and B-002 need) is 71 lines, $1,365.37: six fastener rows that were
  already on the list now also serve B-002's lift rig (T-0580).

**Queued, and each may add or change a line before the order:**

- **A power lead for the screen**, if the one it comes with does not reach about 390 mm (T-0618, in review).
- **The pinion S-044 is unchanged:** the rack's tooth stays (C-2679). It is bought for a tooth that is over
  its limits on paper at a hard jam; B-006 step 4.12 tries it.
- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

The magnets stay at Apex (T-0514): moving them would have saved about $1.49 and cost margin at the tower's lid.

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines (the four alternates among them) | $1,627.13 | **$1,652.12**, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,787.48 for 110 lines | **$1,812.47 for 111 lines**, before shipping (about $290 `[assumed: $10 a paid parcel]`, 32 sellers, 3 of them free) and tax |

The machine's own lines are $1,585.71 for 94 (was $1,560.72 for 93); the bench subset is summed on the order page.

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
change before the order has merged (T-0571), not before. Gate G3 is not ticked (C-2779).
**Since the last page the road got longer:** the cold read of the three guides (T-0570) found steps
missing, so "the guides cover every part" (OP-11) is not met. Closed of what it found: the panes'
material (T-0612) and the screen's chapter (T-0613).
**The road now:** the magnets' and panes' steps and the screen's power lead (T-0614, T-0618, both in
review); each chapter's parts list checked (T-0615) and the cover loop's break (T-0617); two small
edits of the setup guide (T-0597, T-0601); the second cold read (T-0616); the guide pages pinned last
(T-0571); one reading of all fourteen lines; and the list of what stays unproven (OP-14). Prices hold
until 2027-01-25: there is room for this, not weeks of it; past that date the prices are read again first.

| | Line | Now (the reading at d5792308, with what changed since and what it does not see) |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met** |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met:** all green at d5792308 |
| OP-3 | No part is a box | **met by the script** (all 201 drawn things designed). Since then the script also asks that a bought part with no drawn seat is listed with what holds it (T-0537; twelve parts, met by the worker's reading). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met by the script:** every bought part has a model. **Closed by hand too: the cup's fitting and the tee are the round type that is bought (T-0563), and the script reads both lists that place parts (T-0537)** |
| OP-5 | Every position stated once | **met** |
| OP-6 | The full collision check, bought parts included | **met:** green, with the bought parts at their real shapes (T-0554), no listed exception. The fixed tubes are checked where they stand (T-0564), not yet against the moves (T-0609); 41 bought parts rest on a size nobody has measured yet, and the line says so from the next reading on (T-0567) |
| OP-7 | The demo shows everything you asked for | **met:** all 34 tasks from your requests done, every bought part lifelike |
| OP-8 | One priced parts list, read within 30 days | **met:** every machine line drawn or exempt, nothing unpriced; oldest price 2026-12-26, good until 2027-01-25. The resistor's and the clear spool's rows came in since (T-0565, T-0612) |
| OP-9 | Print files and a print plan | **met.** Every piece's grams and minutes are the slicer's own (T-0572; the panes' plate and the rig's since) |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** both installs are green; the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages. Closed by publishing and pinning them as the last change (T-0571) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | **not met:** the cold read (T-0570) found no step for the screen, for 40 of 46 magnets or for the five panes. The screen's steps are merged (T-0613); the rest is T-0614 to T-0618, then a second read (T-0616). Behind an open mark by decision: the air tubes and the pump's wiring (T-0414, after the order) |
| OP-12 | The bench tests can start the day parts arrive | **met:** both pages name only parts on the list. B-002's scripts and typed commands run in an automatic check on a simulated board (T-0546); its rig's configuration file and cycle script are being written (T-0596); of its rig's printed pieces all are drawn but the shuttle (T-0619) |
| OP-13 | Every bench result you have sent is used | met: none sent yet (seven pages, all requested) |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand; written in full when the other thirteen are met. It will carry the pump's seat and its speed wire, the rack's tooth with the pinion, the pick head's push with its barb fitting, the 41 unmeasured bought parts, the bins' lip and the panes' glue |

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
- **B-003 — A1 tolerance coupon** (print, then measure): `human/bench/B-003-tolerance-coupon.md`. Nine files
  (T-0312). If the slicer says over two hours, step 3 says what to leave off.

**Also possible any time, at a computer:** save a deck from the playground as a Moxfield CSV and try to import it
at Moxfield; that it is accepted is `[assumed]` (T-0441). Tell any chat what happened.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

**Do not print yet:** the block that carries the reach and the lift nut (P-028): the nut it grips is measured
with calipers first (B-002 step 49), and the nut comes with the order; it is then printed before B-002's second stage, whose rig uses it (T-0580). The rig's deck waits for its shuttle to be drawn (T-0619). The cart bridge (P-030) is printed after B-002
step 45 reads the bought plate. The photo station's bin changed on 2026-12-27 (T-0478): print it only from files made after 2026-12-27 18:00 UTC, and it is drawn on values B-001 decides, so it is better left until B-001. **The pick head's three pieces may be printed: from files made after 2027-01-01 10:20 UTC (T-0600), for the machine and for B-002's rig alike; B-002 refuses an older head by its clip's upright front edge (T-0606). Base 2 (`bin_base_board`): from files made after 2027-01-01 08:13 UTC (T-0566). The four bases with teeth: from files made after 2026-12-31 13:00 UTC (T-0561); the tooth stays as drawn (T-0592). The board deck: after 2026-12-31 (T-0558). The end cap's base, the joint frame, the Pi's deck and the tower's base: only from files made after 2026-12-30 22:00 UTC (T-0309, T-0541, T-0552, T-0562).** Anything else for the machine: only from files made on 2026-12-27 or later (five bases and tower pieces changed on 2026-12-26 with
T-0333; bins, lids and the lift stop on 2026-12-26 with T-0465 and T-0460).

**The print plan** (`release/print/print-plan.md`, T-0473) has every plate in order, with filament and time
from the slicer, for every piece since T-0572. Its two bins are in their right colours since T-0506 (the input/output bin grey, the camera
bin black), so plates W5 and W6 are no longer held back; the camera bin itself is still better left until B-001.

After you order: **B-001** (recognition; two small prints for the lens's film, a part row and a trial piece for
soldering a strip, and since T-0474 a look at the pale cable and the black prints in the picture, step 7f),
**B-002** (pick rig, both stages) and then **B-007, new: the first build** (`human/bench/B-007-first-build.md`,
T-0481), which you read while you follow the guides. None has a verdict; a copy of B-001, B-002, B-006 or B-007 printed
before 2027-01-02 02:00 UTC is stale (all: the assembly guide's step numbers from chapter 18 up, T-0613; B-002: step 8b, 100 picks past the machine's own lip, which alone decides, T-0578; the lip inserts and a slotted test pocket, T-0579; stage 2's rig with its table of prints and nine steps, T-0580; B-006: the two command lines, T-0595; and from before: B-002: the printing rule, setup H with the handle and the tube's mark at 53 mm, step 18 before the picks with the silicone link on its barb, T-0568, T-0606; the coil of tube is 2.1 m, T-0587. B-006: steps 3.12 and 4.13, T-0574). **B-002's first step reads the pump's and the valve's labels and the pump's five wires before power; step 3 tries the pump's speed wire three ways (T-0556); step 36 measures the power jack before the tower's base is printed (T-0552); step 45 measures the bought wheel plate's holes, which are drawn from a seller's picture (T-0539).** B-007's typed commands have been run on the real control software (T-0507). B-002's rig needs printed pieces, all drawn but the shuttle (T-0619). **New in B-002: step 3 names the resistor and the connector for each wire (T-0565); step 11b touches a slope in the rig's own test pocket after a look at the outer peel post (T-0527); step 58 picks a card off its pile's middle (T-0525). New in B-007: readings 1.9 (the strip that squares the beam) and 3.7 (the tower's screen), and step 4.3 counts real stalls over the first 3,000 moves (T-0525, T-0529). B-001 steps 13 to 18 run the machine's own screen program (T-0529).** **B-002:** step 10 sends you to step 38 (how far a held card hangs, and now how far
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

**C-2738 to C-2781 are the newest (the reviewer's 12 merges and this run's three); start with C-2756 to C-2760 (the panes: clear PETG, printed, glued), C-2738 (missing steps fail the cold read), C-2761 to C-2764 (the screen's chapter), C-2750 to C-2753 (which picks decide B-002) and C-2780 (two more tasks before the guide pin).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2782** | Where the magnets and panes are glued (T-0614) (T-0614) | A bench chapter of its own before the bins, later chapters one higher, the second renumbering in two days | Spread over chapters with room: no renumbering, but the top segments' magnets go in over the open lift tower and the panes into standing bins | Renumber by script again, before the first build |
| **C-2783** | One rule for which way round (T-0614) | The same for the whole machine, so every cover fits any place of its kind | Match each cover to its own place, as the manual does for an added column | Reprint the covers |
| **C-2784** | How the builder tests a glued magnet (T-0614) | With a finished keeper, held a finger's width away | Trust the dots alone | One sentence a step |
| **C-2785** | The manual's full chapter 18 (T-0614) | Two small steps on the sensor's clip joined into one | A chapter of its own for the pane, or a limit over 12 steps | One step |
| **C-2786** | A lead whose length nobody gives (T-0618) | Put a $1.95 strip of jumper wires on the list now | Wait until the screen is on the bench and order then | One line less, if the lead proves long enough |
| **C-2787** | What lengthens it (T-0618) | Two single jumper wires, red and black, taped at the joint | A three-pin servo extension in one plug: fewer plugs to place, but its fit is not shown and its colours mislead | One register row, two guide steps |
| **C-2788** | Two loose sockets on the Pi's pins, with the 5 V pin between them bare (T-0618) | Accepted, with a warning and a check in step 18.11 | A three-pin housing for the two sockets, one more part | A part of about $1 and half a step |
| **C-2789** | Chapter 18 was full (T-0618) | Flat cable and lead go into the screen in one step | Renumber the chapter or split it | Renumber by script, before the first build |
| **C-2790 to C-2794** | How the pick rig's cycle script works: the person slides the shuttle, a flagged double is only written down, when a card counts as let go, the cover loop stays in, where the script lives (T-0596) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2795** | The mark for the lens position (T-0597) | ±0.10 dioptres, as the task proposed, although B-001's figure is coarser: a miss costs about 10 minutes for a second calibration, and harm starts at about 0.16 | A wider mark (0.3) that a sound machine never misses, and that lets a harmful one pass; or always two calibrations | One number in B-007 and TH-F19 |
| **C-2796** | Room light found: where the cover goes (T-0597) | Dark paper outside first, and left there; a dark pane from `cad` afterwards | Tape from inside, as the task says: the camera's bin is in column 1, and how column 1 is opened is not written yet | One sentence in step 3.8 |
| **C-2797** | Room light's mark (T-0597) | Record only, 3 levels of 255 expected | A pass mark that stops the build, on a figure nobody has derived | A row in `thresholds.md` |
| **C-2798** | One new step, not two (T-0597) | Lens and room light in step 3.8, number out of order as 1.9 and 3.7 are | A step each, two lines in the guide | Renumbering and the guide's line |
| **C-2799 to C-2800** | How the cad tests share one build of the machine: the job's build step keeps its solids in a file, and each test reads its own copy (T-0598) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2801 to C-2804** | How W08's cut length is worked out: 800 mm with the whole routing factor, its way from the blueprint, one roll a colour, W06 counted without the pump's leads (T-0602) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2805** | A tooth that holds the steady push but breaks at the worst blow's force (T-0599) | Ask for the coarser tooth before the order all the same | Keep the tooth, because the worst blow needs a jam as stiff as the motor's own shaft | None before the order: one row on B-003 |
| **C-2806** | How many teeth are tried (T-0599) | Two copies, the worse one counts | One copy: half the filament and time, but one lucky print decides | Print one instead of two |
| **C-2807** | How long the weights hang (T-0599) | 10 minutes and 1 minute | Hours, for a tooth that creeps: a jam's full push ends after 33 s | One line in steps 31 and 32 |
| **C-2808 to C-2811** | How the install treats a leftover git lock: every lock in the folder goes, any running git counts as at work, it waits 120 s, and it looks at every run (T-0601) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2812 to C-2814** | How each chapter's parts list is compared with its steps: names matched by words, a difference fails at once, and wire, tape, glue and labels stay without a number (T-0615) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2815 to C-2818** | How the manual finds a break in the cover loop: every cover pressed first with the power on, then plugs out with the builder's own multimeter; the mend of a broken post is not written yet (T-0617) | See [`CALLS.md`](calls/CALLS.md) | – | A paragraph or some steps |
| **C-2819** | The other 16 workflows that call apt (T-0603) | Left alone: none of them ever hung there | The same limit and second try in each | A few lines per file |
| **C-2820** | How the hang is cured (T-0603) | A limit and a second try, as the task asks | Keep the Arm packages in GitHub's cache, so that nearly no run downloads them | One step more; the limits stay useful for a cache miss |
| **C-2821** | The valve's way past the coil of motor cable (T-0604) | Over it and over the sensor's tube, 3.4 mm under the bin | Round the coil's right end, roughly 100 mm longer | Three points in `demo/components.json` |
| **C-2822** | The pump's other three wires (T-0604) | Told in the part's text, not drawn | Draw three short insulated ends at the pump, in places nobody knows | Add runs once B-002 step 3 has an answer |
| **C-2823** | The valve's spare wire (T-0604) | Told as not settled, not drawn | Draw a second coil at a guessed place | One more run |
| **C-2824** | Gate G3 at this run (synthesizer, R-20270102-1346) (synthesizer) | Not ticked, and no `order point` reading started: OP-10 and OP-11 are not met until the second cold read (T-0616, in review #915) and the guide pin (T-0571) merge; the reading is started at T-0571's merge commit | Start a reading now to see the other twelve lines | None: a reading is one workflow run |
| **C-2825** | Two proposals that would edit a guide before the pin: a B-007 reading that tries the cover loop's search (T-0617), and a truer message after a power cut inside `git checkout` (T-0601) (synthesizer) | Kept as proposals in qa's and fw's inboxes, no task: each needs a guide line (`**First build:**`, a row of "If setup stops") and would put one more task before T-0616 and T-0571; both wait for a built machine anyway | Make both tasks now and add them to the pin's chain | One task each, later; the guide is pinned again after it |
| **C-2826** | New tasks at this run (synthesizer) | One: T-0626 (bom: three stale notes of the register). None invented for docs or vision, whose open ends wait for a bench result or the first build | Fill every lane to two ready tasks | None |

<!-- calls:previous -->
The run before: C-2738 to C-2781, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` did not change** since the last page.

Decisions and interfaces that changed since then (the six interface documents are Frozen since 2026-12-28; each
change below is a value or a sentence with a change-log line, no new name, shape or pin):

- **ICD-04 (the service's API; T-0583):** the quoted stop prompts name the user manual's chapters;
  sentences and a change-log line, no path, field, value or code.
- **ICD-02 (electrical) section 7 (T-0613):** assembly step numbers only, with a change-log line.
- **ADR-0012 section 7 (the printed parts' numbers; T-0580):** P-008 and P-010 are marked drawn; the
  rig's nut sits in the machine's own root block and there is no top bush.
- **From the last page, unchanged:** ADR-0023 Amendment 1 (OP-6's line); ICD-02 section 4 (the tube's
  lengths at the head); ICD-03 section 4 and ICD-04 (`HOME` every 100 cards).
- Still behind: ADR-0025 decision 4 says the screen's backlight "dims" where it goes fully off (T-0521);
  ADR-0006 and ADR-0013 say "matte black" where ICD-06 says plain black (ICD-06 wins); ADR-0002 Amendment
  1's 0.15 s to grip leaves the valve out (0.17 s with it); ICD-03 section 6's row for a touch on a
  slope still names the B-003 coupon.

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
