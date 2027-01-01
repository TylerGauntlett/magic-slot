# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2027-01-01, morning (UTC), R-20270101-0640-synthesizer (13 merges by the reviewer since the last page, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** No lane report is newly ready for a
   final read (bom's, `lanes/bom/RECORD.md`, can be read as it stands). **Bench work with nothing to buy
   (section 4): B-006 Part A, B-004, B-005 and B-003.** None of them holds the design. **The bases are no
   longer held back:** the rack's tooth stays as drawn (item 4), so a base from files made after
   2026-12-31 13:00 UTC is the machine's. **Leave the pick head's pieces** until its fitting is settled.
2. **One thing to tell us if it applies: the air valve's seller (AHE) does not ship to California and
   takes no returns** (T-0534). If that is where you are, say so in any chat and another seller is found.
3. **Put right since the last page (2026-12-31, afternoon UTC):**
   - **The air tube at the pick head ends in a printed clip** instead of a cable tie, which halves its push
     on the plunger (T-0586). **The tube is cut 2.1 m**, not 2.0, and the cup switch's pair 2,150 mm; the
     same nine pieces of wire cover it, by a new cutting table (T-0587). Nothing more to buy.
   - **The assembly guide describes the board deck and the pick head as they are drawn now** (T-0588):
     the tee in its seat, the tube pressed into the clip, the loop on the beam. No step was renumbered.
   - **One rule for thin wire:** every 28 AWG end goes into its connector folded in three, every 26 AWG
     end in half; the Pi's six jumper ends follow (T-0591).
   - **"Calibrate the camera" now finds the camera's scale and sharpest focus itself** and keeps both over
     a restart (T-0547); it takes about 40 s longer. **Cards with a black text box no longer spoil it:**
     they are left out, three whole cards of five are enough, and the setup guide says which cards to
     avoid (T-0548).
   - **B-002's typed commands and scripts run against the real control software** on a simulated board
     in an automatic check; seven faults in the page's commands were corrected (T-0546). **B-002 now
     weighs the pick head's push** with the tube, without it and with a soft link (T-0589).
   - **The page draws the lights' wires to the regulator's right ends** (T-0560).
   - **Bookkeeping:** the red install check inside the last order-point reading is explained, a leftover
     lock file in the test (T-0553); the CAD check has 50 minutes instead of 35 (T-0577).
4. **Found in these merges and not yet put right:**
   - **By calculation the pick head still pushes too hard with its air tube on:** 106 g at the trip where
     B-002 allows 80, and 229 g at full travel against 150 `[derived from assumed stiffness]`; without the
     tube it passes (76 and 98). A piece of soft silicone tube does not fit beside the bought fitting
     (T-0594). A short barb fitting with a soft link would pass on paper; it is being drawn or ruled out
     now (T-0600, in review). If it is drawn, one small line joins the order (section 3) and the head's
     mount plate changes once more. B-002 step 18 measures the real push either way.
   - **The rack's printed tooth is over its limits on paper at a hard jam, and stays** (C-2679, T-0592):
     just over for a steady push and for one blow, far over for a thousand blows, with the root's corner
     counted `[derived from assumed]`. No tooth looked at, a coarser one included, cures the third figure,
     so B-006 step 4.12 tries the real one. **What that puts at risk: if the tooth fails at the bench, the
     pinion on the order (S-044) and four base pieces are made again.** A jam is a fault, not normal work.
     A small coupon that could try a tooth before you order is a task (T-0599).
   - **Elec's report passes its own cost mark:** its main parts add up to $273.20 on the list, over the
     "about $240" the report names for a second look by you (C-2645). Say so if that is not fine.
   - The pick rig cannot yet be started as B-002 says: its configuration file and cycle script are not
     written (T-0596). **Do not print the rig's head yet** (section 4).
   - That a real lens has settled half a second after it is sent is assumed; the first build reads it
     (T-0597). The simulated machine's camera has no lens yet (T-0608, new).
   - The same leftover lock file could stop an install on a real Pi after a power cut (T-0601).
   - Vision's report still quotes prices (T-0593). Both build guides rest on this repository being public;
     if you make it private, tell a chat first.
   - From earlier pages: B-006's page and the plug's pocket (T-0574); the tower's browser asks
     `www.google.com` twice at its start (T-0575); B-002's rig: the handle (T-0568), the lip inserts
     (T-0579), the bracket and column (T-0580), the shuttle without a task; the pump's speed wire is left
     to B-002 step 3; the tubes beyond the tee (T-0414, after B-002); the pump's own drawing (T-0566, in
     review); the first monthly card data on 2027-01-05; the track chain's 1.1 mm to spare at four
     columns; pulling its plug is still the only way to turn the Pi off.
5. **The parts lists did not change in any line, quantity or price (section 3).** One description changed:
   the 24 AWG wire's row (S-068) says 23.9 m in eleven pairs instead of 23.7. Everything on the page is
   still **$1,780.78** for 109 lines at 32 sellers; needed lines $1,620.43.
   **The design has not reached the point you named** ("fully integration tested and plans finalized").
   Seven of the tasks that stood in the way on the last page are merged. What is left: the pick head's
   fitting (T-0600, in review) with its guide step and bench step (T-0605, T-0606), the slicer's figures
   (T-0572), one line of the script (T-0567, in review), one cold read of the three guides (T-0570), the
   guide pages pinned for the Pi (T-0571), and the list of what stays unproven. This page will say at the
   top when all fourteen lines are met.
6. **Calls you may want to look at first (`human/calls/CALLS.md`):** **C-2679 (the rack's tooth kept
   although it is over its limits on paper)**; **C-2658 (the tube's clip goes in although the head still
   misses B-002's mark by calculation)**; C-2668 and C-2700 (the simulated camera's lens); C-2671 (a new
   check's mark loosened after its first result); C-2672 (the Pi's jumper wires in three); C-2676 (2.1 m
   of tube); C-2697 (which head has to meet the mark: the one with its tube); C-2699 (gate G3).
   **From the last page:** C-2645 (elec's $240 mark is passed); C-2632 (the tee and tube went in with a
   stiff bow); C-2626 (the bench pages reach a builder through the repository); C-2616 (a bought part
   only the page places must be drawn before you order).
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
`main` by the `demo` workflow. Its newest green run built and published them at commit 663ed3ec (run 53096541012,
2027-01-01); the runs for the two newest commits were still going when this page was written. The README's
pictures have rendered in every run since T-0526 merged.
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the pages with these merges:** the air tube ends in a clip on the pick head's mount plate; the
lights' 24 V wires run from the board to the regulator's left end and the 5 V wires from its right end. In the
guides: assembly steps 4.2, 14.8 and 16.3 to 16.7 (the tee, the tube, the cup switch's pair), step 6.2 (thin wire
folded in three), and setup step 7.5 (which cards to calibrate the camera with).

**Where the page is behind the design:**

- The drawn cables follow the ways kept clear for them (T-0444), but the feed from the board to the track's
  loop is placed by judgement and where the motors' connectors sit is assumed. The wires and tubes
  on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured (T-0413). The pump's and the valve's
  wires start where the board has no socket (T-0604); the tubes beyond the tee turn in corners, and no check
  sees a tube through a print yet (T-0564, in review). The head is drawn with the tube in its clip; a barb
  fitting and soft link may follow (T-0600).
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
| [app](../lanes/app/RECORD.md) | 91 of 94 | Proposed. **Merged: the camera's scale and focus found at calibration.** Next: T-0569, T-0575, T-0583 | not yet |
| [bom](../lanes/bom/RECORD.md) | 30 of 30 | Proposed. Nothing merged, nothing queued | not yet |
| [cad](../lanes/cad/RECORD.md) | 80 of 89 | Proposed. **Merged: the tube's clip at the head; no silicone link fits.** In review: the barb fitting (T-0600), the pump's drawing (T-0566). Then the slicer's figures (T-0572) | not yet |
| [demo](../lanes/demo/RECORD.md) | 40 of 43 | Proposed. **Merged: the lights' wires at the regulator.** In review: T-0564. Next: T-0590, T-0604 | not yet |
| [docs](../lanes/docs/RECORD.md) | 45 of 46 | Proposed. **Merged: the deck and the head in the assembly guide.** Coming with T-0600: the tube's mark (T-0605) | not yet |
| [elec](../lanes/elec/RECORD.md) | 29 of 30 | Proposed. **Merged: the tube's 2.1 m, the Pi's jumper wires in three.** Next: T-0602 | not yet |
| [fw](../lanes/fw/RECORD.md) | 40 of 44 | Proposed. **Merged: the install test's lock file.** Next: T-0596, T-0601, T-0603. Waiting: T-0571 | not yet |
| [mech](../lanes/mech/RECORD.md) | 49 of 49 | Proposed. **Merged: the rack's tooth with its corner counted; it stays.** Next: T-0607 (new) | not yet |
| [qa](../lanes/qa/RECORD.md) | 43 of 50 | Proposed. **Merged: B-002 weighs the head's push.** Next: T-0574, T-0576, T-0578, T-0595, T-0597. Waiting: T-0606, the cold read (T-0570) | not yet |
| [sim](../lanes/sim/RECORD.md) | 50 of 50 | Proposed. **Merged: B-002's commands on the simulated board.** Next: T-0608 (new) | not yet |
| [sys](../lanes/sys/RECORD.md) | 27 of 30 | Proposed. **Merged: room for the CAD check.** In review: T-0567. Next: T-0582, T-0584 | not yet |
| [vision](../lanes/vision/RECORD.md) | 28 of 29 | Proposed. **Merged: dark cards at the camera's calibration.** Next: T-0593 | not yet |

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

**Changes since the last update (2026-12-31, afternoon UTC)**, from `python3 lanes/bom/build_bom.py --changes f0f9778c`:

- **Added: none. Dropped: none. Swapped: none. No quantity and no price changed.**
- **One description changed: S-068**, the 24 AWG wire: 23.9 m are needed in eleven pairs instead of 23.7,
  because the cup switch's pair is cut 2,150 mm (T-0587). The same nine 3 m pieces cover it, by a new
  cutting table in the guide.

**Queued, and each may add or change a line before the order:**

- **A barb fitting for the air tube at the pick head (T-0600, in review):** if it is drawn, one pack of ten
  SMC M-5AU-4 joins the list, about $7 (`[verified]` in `lanes/cad/findings/T-0594.md`, 2026-12-31).
- **The pinion S-044 is unchanged:** the rack's tooth stays (C-2679). It is bought for a tooth that is over
  its limits on paper at a hard jam; B-006 step 4.12 tries it.
- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

The magnets stay at Apex (T-0514): moving them would have saved about $1.49 and cost margin at the tower's lid.

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,620.43 | **$1,620.43**, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,780.78 for 109 lines | **$1,780.78 for 109 lines**, before shipping (about $290 `[assumed: $10 a paid parcel]`, 32 sellers, 3 of them free) and tax |

The machine's own lines and the bench subset are summed on the order page; neither moved.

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
change before the order has merged (T-0571), not before. Gate G3 is not ticked (C-2699).
**Closed since the last page:** the tube's clip at the head (T-0586), the tube's length (T-0587), its guide
steps (T-0588), the Pi's jumper wires (T-0591), the rack's tooth counted again and kept (T-0592), the
silicone link ruled out (T-0594), and the red install check inside the last reading explained (T-0553).
**The road now:** the pick head's fitting (T-0600, in review; it may change one printed piece and add one
order line), with its guide step (T-0605) and bench step (T-0606); then the slicer's figures (T-0572); the
script's line on what the collision check rests on (T-0567, in review); one cold read of the three guides
(T-0570); the guide pages pinned last (T-0571); and the list of what stays unproven (OP-14). Prices hold
until 2027-01-25.

| | Line | Now (the reading at d5792308, with what changed since and what it does not see) |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met** |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met:** all green at d5792308 |
| OP-3 | No part is a box | **met by the script** (all 201 drawn things designed). Since then the script also asks that a bought part with no drawn seat is listed with what holds it (T-0537; twelve parts, met by the worker's reading). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met by the script:** every bought part has a model. **Closed by hand too: the cup's fitting and the tee are the round type that is bought (T-0563), and the script reads both lists that place parts (T-0537)** |
| OP-5 | Every position stated once | **met** |
| OP-6 | The full collision check, bought parts included | **met:** green, with the bought parts at their real shapes (T-0554), no listed exception. Tubes are not in it yet (T-0564, in review); 42 bought parts rest on a size nobody has read yet (T-0567, in review, makes the line say so) |
| OP-7 | The demo shows everything you asked for | **met:** all 34 tasks from your requests done, every bought part lifelike |
| OP-8 | One priced parts list, read within 30 days | **met:** every machine line drawn or exempt, nothing unpriced; oldest price 2026-12-26, good until 2027-01-25. The resistor's row came in since (T-0565) |
| OP-9 | Print files and a print plan | **met.** Grams and minutes of the changed pieces (the pick head's mount among them now) are scaled by volume until the slicer runs again (T-0572, after T-0600) |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** both installs are green; the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages. Closed by publishing and pinning them as the last change (T-0571) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand: no cold read yet (T-0570, after the guide's last edit: T-0605, which comes with T-0600). Behind an open mark by decision: the air tubes and the pump's wiring (T-0414, after the order) |
| OP-12 | The bench tests can start the day parts arrive | **met:** both pages name only parts on the list. B-002's scripts and typed commands run in an automatic check on a simulated board (T-0546); its rig's configuration file and cycle script are not written yet (T-0596); of its rig's printed pieces the test pocket is drawn (T-0528); the handle, the lip inserts, the bracket and column have tasks (T-0568, T-0579, T-0580), the shuttle none yet |
| OP-13 | Every bench result you have sent is used | met: none sent yet (seven pages, all requested) |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand; written in full when the other thirteen are met. It will carry the pump's seat and its speed wire, the rack's tooth with the pinion, and the pick head's push |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Do this one first if you do one: the
  base joint is drawn on values only it can confirm.** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2),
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
  two-piece joint frame under 1.5 kg, one plug apart stopping the machine. Print no joint frame before Part B's step 3.12. **Part C has two newer steps: 4.11 (T-0509: with column 2 open and no tape, does the top rail stay up) and 4.12 (T-0515: the cart driven against its hard stop on purpose, then a look at the rack's teeth).** **All five bases changed again on 2026-12-30 (T-0309, the wire channels) and the four with teeth on 2026-12-31 (T-0561, rounded roots): a pair printed from older files serves Part A but not the machine; the page's step 3.12 and Part C are being brought in line with the drawn pocket (T-0574). Step 4.12 is the step that tries the rack's tooth, which is over its limits on paper (T-0592); its typed commands are checked (T-0546), though four steps still say "console" where the machine has none (T-0595).**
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
step 45 reads the bought plate. The photo station's bin changed on 2026-12-27 (T-0478): print it only from files made after 2026-12-27 18:00 UTC, and it is drawn on values B-001 decides, so it is better left until B-001. **Better left for now: the pick head's three pieces, for the machine and for B-002's rig alike (its mount plate changed on 2026-12-31 with T-0586 and may change once more with T-0600; this page gives the date to print from when T-0600 and T-0606 have merged). The four bases with teeth: from files made after 2026-12-31 13:00 UTC (T-0561); the tooth stays as drawn (T-0592). The board deck: after 2026-12-31 (T-0558). The end cap's base, the joint frame, the Pi's deck and the tower's base: only from files made after 2026-12-30 22:00 UTC (T-0309, T-0541, T-0552, T-0562).** Anything else for the machine: only from files made on 2026-12-27 or later (five bases and tower pieces changed on 2026-12-26 with
T-0333; bins, lids and the lift stop on 2026-12-26 with T-0465 and T-0460).

**The print plan** (`release/print/print-plan.md`, T-0473) has every plate in order, with filament and time
from the slicer. Its two bins are in their right colours since T-0506 (the input/output bin grey, the camera
bin black), so plates W5 and W6 are no longer held back; the camera bin itself is still better left until B-001.

After you order: **B-001** (recognition; two small prints for the lens's film, a part row and a trial piece for
soldering a strip, and since T-0474 a look at the pale cable and the black prints in the picture, step 7f),
**B-002** (pick rig, both stages) and then **B-007, new: the first build** (`human/bench/B-007-first-build.md`,
T-0481), which you read while you follow the guides. None has a verdict; a copy of B-001, B-002 or B-006 printed
before 2027-01-01 06:00 UTC is stale (B-002: step 18 weighs the head's push three ways, T-0589; the coil of tube is 2.1 m, T-0587; step 36 (c) pulls three ends, T-0591; seven typed commands corrected, T-0546. B-006: step 4.12, T-0592). **B-002's first step reads the pump's and the valve's labels and the pump's five wires before power; step 3 tries the pump's speed wire three ways (T-0556); step 36 measures the power jack before the tower's base is printed (T-0552); step 45 measures the bought wheel plate's holes, which are drawn from a seller's picture (T-0539).** B-007's typed commands have been run on the real control software (T-0507). B-002's rig needs printed pieces of which only the test pocket is drawn yet (T-0528; T-0568, T-0579, T-0580). **New in B-002: step 3 names the resistor and the connector for each wire (T-0565); step 11b touches a slope in the rig's own test pocket after a look at the outer peel post (T-0527); step 58 picks a card off its pile's middle (T-0525). New in B-007: readings 1.9 (the strip that squares the beam) and 3.7 (the tower's screen), and step 4.3 counts real stalls over the first 3,000 moves (T-0525, T-0529). B-001 steps 13 to 18 run the machine's own screen program (T-0529).** **B-002:** step 10 sends you to step 38 (how far a held card hangs, and now how far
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

**C-2658 to C-2702 are the newest (the reviewer's 13 merges and this run's four); start with C-2679 (the rack's tooth kept although it is over its limits on paper), C-2658 (the tube's clip, which still misses B-002's mark by calculation), C-2671 (a new check's mark loosened after its first result) and C-2700 (a lens for the simulated camera after all).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2703** | The tube drawn through the board deck's corner (T-0564) | Redrawn round it here, with no exception listed | List it as known, owned by T-0414, which waits for the bench | One run in `demo/components.json` |
| **C-2704** | Where the check lives (T-0564) | Beside the collision sweep, in the `collide` job, which has cad's solids | In `demo/build.py --check` as the task's outputs say; its job would have to install build123d and build cad again | One file moves |
| **C-2705** | A corner drawn as one point (T-0564) | Fails however long its sides are, because the tube would lie more than 0.5 mm from where it is drawn | Pass it when a 10 mm bend fits between its sides | One number, `OFF_LINE` |
| **C-2706 to C-2708** | Moving the pump's feet before the pump is measured, how a round pump sits between them, and which catalogue gives its length (T-0566) | See [`CALLS.md`](calls/CALLS.md) | – | One redraw of the base |
| **C-2709** | A bought part that does not fit, with an open task to fix it (T-0567) | OP-6 is not met until it is fixed, as for every other known exception | Met, with the misfit named, which would let the order go out on a part known not to fit | One line in `as_bought_problems()` |
| **C-2710** | Bought parts with a size nobody has read (T-0567) | Named by number in OP-6's line, never a reason for not met | Not met until all are read, which cannot happen before the order | One line in `op6()` |
| **C-2711** | A sweep that set no bought part at its real shape (T-0567) | Not met, like a sweep with no bought obstacle | Leave it to the other fields | One line |
| **C-2712** | Which way the air takes at the head (T-0600) | The barb and link as a second way the same print takes; the guide builds the 4 mm tube until B-002 has weighed both | The link first, since only it passes by calculation: but its hold and its flattening under vacuum are untested | No reprint; one guide step, one row's use, two drawn parts |
| **C-2713** | Whether the 4 mm tube may get stiffer for that (T-0600) | Yes, by 9 g at the trip: it missed the mark before as well | A second mount plate for the link, each clip at its own best: one more piece to slice, print and keep apart | One variant of the plate, about 30 min of printing |
| **C-2714** | The barb on the one order before the bench needs it (T-0600) | Yes, $6.70 | Order it after a fail, in a parcel of its own | None, take the row out before the order |
| **C-2715** | What holds the handle to the head (T-0568) | The plate's four carriage holes, M2 × 10 and nuts that slide in from the sides | Longer screws through the cage's three holes: the handle comes off without opening the head, but needs screws nobody has ordered and a wider foot | One part file, one print |
| **C-2716** | The handle's shape (T-0568) | A plain bar as wide as the carriage, 110 mm tall, upright edges rounded 3 mm | A pistol grip or a knob: nicer over 100 picks, but supports and a way round it must go on | One part file, one print |
| **C-2717** | Its plate (T-0568) | With the two test pockets (B7), so the rig's own pieces can be printed while the head still waits | With the head on B4 | One list entry |
| **C-2718** | When the head may be printed (T-0568) | B-002 says to wait for T-0600 and T-0606 | Allow today's head for a first try: it would be printed twice | One sentence |
| **C-2719** | How a list's estimated time allows for the machine's own looks at the track (T-0569) | Each look counted where it will fall, as the firmware counts: right to the second on the twin | A flat share a card: simpler, and wrong for lists from one level | A few lines |
| **C-2720** | When something interrupts a job and the service no longer knows the firmware's count (T-0569) | It starts again from none: the time left can then be one look (about 1 s) out | Read the count from the firmware: exact, one more value to read for 1 s | A few lines |
| **C-2721** | What to do if a thin bar on the first frame does not print (T-0574) | Print that frame once more with a brim (about 40 min) before changing the drawing | Redraw the bars thicker at once, which leaves less room for the wires behind them | None; one line in step 4.13 |
| **C-2722** | When the plug is tried in the real pocket (T-0574) | On the first frame, with the spare lead, before the other two frames are printed | Print all three together and find out while building | None; the step can be skipped |
| **C-2723** | `SETUP.md`, a copy the task did not name (T-0576) | Held as well: the same sentence as the manual's, so a new search would have left the two guides apart | Only the three pages named | Delete one entry |
| **C-2724** | Whether to correct the three figures in bom's report and the "not sliced" line of B-006 here (T-0572) | Left to their lanes, named above: they are outside this task's files and nothing that is bought or printed depends on them (the reviewer then corrected both pages before the merge) | Edit both pages in this pull request | A few words in two files |
| **C-2725 to C-2727** | Where the guide gives the silicone link's four steps, which tube it builds without a B-002 result (the 4 mm tube), and how the link is checked (T-0605) | See [`CALLS.md`](calls/CALLS.md) | – | A few sentences of the guide |
| **C-2728 to C-2730** | How the tower's browser is kept from asking Google for anything, what turns CI red, and a later wish to show something from the internet there (shut out for now) (T-0575) | See [`CALLS.md`](calls/CALLS.md) | – | One line of `screen.py` |
| **C-2731 to C-2734** | When B-002 weighs the head (before the picks), what decides for the silicone link, what happens if it misses too, and how a level clip is refused (by eye) (T-0606) | See [`CALLS.md`](calls/CALLS.md) | – | One or two sentences of B-002 |
| **C-2735** | Gate G3 at this run (12 merges; T-0572, T-0567, T-0600, T-0605 and T-0606 closed) (synthesizer) | Not ticked, and no order-point reading started: the cold read T-0570 is in review (#878) and T-0571 pins the guide pages after it; the next reading is at T-0571's merge commit | Start a reading now: OP-10 and OP-11 would be not met again, 35 minutes of CI for a known answer | None; one workflow run |
| **C-2736** | Two stale figures in lane reports: fw's 25 minutes for a first calibration, bom's needed total after S-092 (synthesizer) | Corrected in this run (16 minutes from ICD-03 section 6 (b); $1,627.13 from build_bom.py, whose needed counts the alternates), with a status note each | A task each in fw and bom for one figure | One figure each |
| **C-2737** | Two guide sentences waiting in docs' inbox (step 24.11's fold, the link's half millimetre) while the cold read T-0570 is in review (synthesizer) | No docs task now: they go in with whatever the cold read finds, so the guides are edited and pinned once more, not twice | A docs task at once, which would put the guide behind the cold read that has just been made | One small task later |

<!-- calls:previous -->
The run before: C-2658 to C-2702, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` did not change** since the last page.

Decisions and interfaces that changed since then (the six interface documents are Frozen since 2026-12-28; each
change below is a value or a sentence with a change-log line, no new name, shape or pin):

- **ICD-02 (electrical) sections 4 and 8, ICD-01 (T-0587):** the air tube is cut 2.1 m and the cup
  switch's pair 2,150 mm; dated notes in ADR-0002, ADR-0016 and ADR-0027 say the same. Section 8 and
  **ADR-0019 decision 5** also name that pair among the leads with no label at the switch (T-0588).
- **ADR-0019 (wiring), decision 3 (T-0591):** the Pi's six jumper ends fold in three like the rest of
  the 28 AWG wire.
- **ICD-04, ICD-05 section 3.12, ICD-06 sections 1 and 1a (T-0547, T-0548):** a sentence each on the
  camera's scale and focus found at calibration, and on cards left out of it.
- **From the last page, unchanged:** ADR-0023 Amendment 3; ADR-0019 decisions 3 and 5 (the thin wire in
  three, four leads without a label); ICD-02 sections 4, 6, 7 and 8; ADR-0025 decision 3 (the 2 GB sum).
- Still behind: ADR-0025 decision 4 says the screen's backlight "dims" where it goes fully off (T-0521);
  ADR-0006 and ADR-0013 say "matte black" where ICD-06 says plain black (ICD-06 wins); ADR-0002 Amendment
  1's 0.15 s to grip leaves the valve out (0.17 s with it); "up to 36 of a list" in ICD-03 section 4 is
  too low (T-0569); ICD-03 section 6's row for a touch on a slope still names the B-003 coupon.

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
