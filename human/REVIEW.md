# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-30, evening (UTC), R-20261230-1704-synthesizer (12 merges by the reviewer during the day, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** No lane report is newly ready for a
   final read (bom's, `lanes/bom/RECORD.md`, can be read as it stands). **Bench work with nothing to buy
   (section 4): B-006 Part A, B-004, B-005 and B-003.** None of them holds the design any more: the wire
   channels in the bases are now drawn on assumed sizes without waiting for B-006 Part A (C-2571; say so if
   you would rather they waited), and its result corrects them like any other bench result.
2. **One thing to tell us if it applies: the air valve's seller (AHE) does not ship to California and
   takes no returns** (T-0534). If that is where you are, say so in any chat and another seller is found.
3. **Put right since this morning's page:**
   - **Every bought part on the page is drawn as it is** (T-0536, T-0555): the six air parts (cup, fitting,
     tee, vacuum sensor, pump, valve) and the valve's two fittings were the last. All 55 are real shapes.
   - **The lights regulator fits its seat** (T-0552): it lies in the first base one way only, and a check
     with its real shape shows the three wrong ways are stopped. **The valve is held** by two screws driven
     up through the second base's deck (T-0541; one new line on the list, $3.29), and **its two tubes can
     be laid as drawn** (T-0562: the deck's ribs are open where they pass).
   - **The automatic collision check takes every bought part at its real shape** (T-0554). Its first run
     found five small switches and a spring drawn inside prints on the page; they stand right now.
   - **The pick head fits the cup and fitting that are bought** (T-0557). Drawing them showed that **the
     plunger had no hard stop**; it now stops on the carriage after 4.0 mm.
   - The simulated machine checks its cart on a level change as the firmware does, and a held card hangs
     by the whole error of its pick (T-0520, T-0518). The magnets stay at their seller (T-0514).
4. **Found in these merges and not yet put right:**
   - **The pump has five wires, not two, and a right way round** (T-0556). Plus and minus are settled; what
     its speed wire wants is published nowhere we could read, so the bench page B-002 tries three ways in
     its step 3. The third needs a 10 kΩ resistor: T-0565 puts it on the list (in review, cents).
   - **The printed rack's teeth:** a steady push and a single blow are within their limits; about a
     thousand blows against a stiff jam, as in one homing that never finds its switch, are not, by
     calculation on assumed values (T-0515). Accepted until the bench tries it (B-006's new step 4.12);
     T-0561 rounds the teeth's roots before the bases are printed.
   - The bench rig for B-002 has nothing that stops the plunger until its handle is drawn (T-0568).
   - The cup's fitting and the tee are drawn as the oval type, the order buys the round one (T-0563); the
     tubes beyond the tee are drawn with corners (T-0414, after B-002); the pump's own drawing is found
     and not yet read (T-0566).
   - Still open from earlier pages: the wire labels on thin cables (T-0551); cards refused at the camera's
     calibration (T-0548); the camera's settings over a restart (T-0547); the bench pages outside the
     release folder (T-0550); the bench rig's printed pieces (T-0528); the screen back to Home (T-0530);
     the browser's 510 MB on a 2 GB Pi (T-0544; the order buys 4 GB); the pinned card data, first index on
     2027-01-05 (T-0538); the calibration's time in the app and the manual (T-0523, in review); the track
     chain's 1.1 mm to spare at four columns; the README's pictures failed once more on a slow screenshot
     (T-0526, being worked on); pulling its plug is still the only way to turn the Pi off.
5. **The parts lists changed by one line (section 3): two flat head screws for the valve were added (F-029,
   $3.29).** Nothing dropped or swapped. Everything on the page is now **$1,778.71** for 108 lines at 32
   sellers (was $1,775.42 for 107).
   **The design has not reached the point you named** ("fully integration tested and plans finalized"),
   **and it is close.** This evening's full reading at commit d5792308 had **every automatic check green and
   11 of the fourteen order-point lines met**; the one line the script reads unmet is the guide pages
   pinned for the Pi, published last on purpose, and two are read by hand. What still stands between here
   and the order: the resistor's row (T-0565), the wire channels in the bases (T-0309, **which no longer
   waits for your B-006 Part A**, C-2571) and the rack's rounded roots (T-0561), the round fitting and tee
   on the page (T-0563), the guides' last edits, one cold read of the three guides (T-0570), the pin
   (T-0571) and the list of what stays unproven. This page will say at the top when all fourteen are met.
6. **Calls you may want to look at first (`human/calls/CALLS.md`; section 5 lists only the newest):** the
   rack's teeth accepted until the bench (T-0515's calls); the pump's speed wire left to the bench
   (T-0556's); the valve on two screws without a washer (T-0541's); the plunger's stop on the carriage
   (T-0557's); **C-2571 (this run: the wire channels in the bases no longer wait for your B-006 Part A)**; C-2568 to
   C-2572 (the order point read again, the slicer not yet run again, gate G3 and what holds it). **From this morning:** C-2514 to C-2518 (how seven parts are drawn);
   the focus 2.0 mm beyond a flat card (ADR-0006 Amendment 2); C-2519 to C-2521 (a stop during the start).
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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188).** **The sensor that tells the machine a cover is off is drawn: eight reed switches (chosen in T-0178, in the parts list since T-0232), their magnets and the wire's channels (T-0270, merged); it sees a lid lifted 15 mm (T-0283).** The two back sensors' printed clip is drawn (T-0308, merged). The lids are one column wide between joint frames (T-0251). **The demo shows each cover lifting away and going back (T-0152, merged)**. The snaps that hold the rails are redrawn so they bend without breaking (T-0333, merged 2026-12-26) |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged) |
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
`main` by the `demo` workflow. Its newest green run built and published them at commit 6ecb3e61 (run 52788102210,
2026-12-30); one run earlier in the day (660bb989) published the pages and failed only to render the README's
pictures, on a slow screenshot, and so did the run for the newest commit, d5792308, whose pages are
published (T-0526, being worked on).
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the pages with these merges:** the cup, its fitting, the tee, the vacuum sensor, the pump and the valve with its two
fittings are real shapes; the valve stands on its screws; the regulator lies the way it is fitted; the pump's tube and the valve's tubes follow bends their makers allow; the cup switch, the plunger's spring and the tray switches stand where the drawing has them.

**Where the page is behind the design:**

- The drawn cables follow the ways kept clear for them (T-0444), but the feed from the board to the track's
  loop is placed by judgement (T-0309) and where the motors' connectors sit is assumed. The wires and tubes
  on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured (T-0413). The cup's fitting and the tee are
  the oval type where the order buys the round one (T-0563); the regulator's wires are drawn to the wrong
  ends (T-0560); the tubes beyond the tee turn in corners, and no check sees a tube through a print (T-0564).
- The growing wall is shown from two columns to three; a fourth column is not drawn (proposed, not a task).
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates' six edge slots are not drawn.
- The wire channels in the bases and the pocket for each column's plug are not drawn (T-0309, ready now).
 
- The guides' new chapters ask for pictures nobody has drawn yet (demo, proposed).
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
moved in these merges; the demo's first headline (every part lifelike) is now fully shown. **bom's report can be read as it stands.**

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 87 of 92 | Proposed. Nothing merged. In review: the calibration's times (T-0523). Next: T-0530, T-0532, T-0547, `HOME` every 100 cards (T-0569) | not yet |
| [bom](../lanes/bom/RECORD.md) | 29 of 30 | Proposed. **Merged: the magnets stay at their seller.** In review: the pump's resistor (T-0565) | not yet |
| [cad](../lanes/cad/RECORD.md) | 73 of 80 | Proposed. **Merged: the valve's screws, the regulator's seat, the pick head for the bought cup, the deck opened for the tubes.** Next: T-0528, T-0558, the rack's roots (T-0561), T-0566, the rig's handle (T-0568) | not yet |
| [demo](../lanes/demo/RECORD.md) | 37 of 41 | Proposed. **Merged: the six air parts and the valve's fittings as they are.** Being worked on: the pictures' timeout (T-0526). Next: T-0560, T-0563, T-0564 | not yet |
| [docs](../lanes/docs/RECORD.md) | 40 of 44 | Proposed. Nothing of its own merged; four guide steps corrected in reviews. Next: T-0542, T-0551 | not yet |
| [elec](../lanes/elec/RECORD.md) | 25 of 26 | Proposed. **Merged: the pump's five wires.** Next: prices out of its interface document (T-0543) | not yet |
| [fw](../lanes/fw/RECORD.md) | 38 of 40 | Proposed. Nothing merged. Next: T-0538, T-0553 | not yet |
| [mech](../lanes/mech/RECORD.md) | 48 of 48 | Proposed. **Merged: the rack's teeth at a jam.** Nothing queued | not yet |
| [qa](../lanes/qa/RECORD.md) | 37 of 42 | Proposed. Nothing of its own merged; B-002 and B-006 grew. In review: T-0525. Next: T-0527, T-0529, T-0531, T-0550 | not yet |
| [sim](../lanes/sim/RECORD.md) | 49 of 50 | Proposed. **Merged: the hang of a held card, the look at the track, the collision check at real shapes.** Waiting: T-0546 | not yet |
| [sys](../lanes/sys/RECORD.md) | 25 of 27 | Proposed. Nothing merged. Next: T-0537, T-0567 | not yet |
| [vision](../lanes/vision/RECORD.md) | 26 of 28 | Proposed. Nothing merged. Next: T-0544, T-0548 | not yet |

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

**Changes since the last update (2026-12-30, morning)**, from `python3 lanes/bom/build_bom.py --changes 587f507c`:

- **Added: F-029**, two flat head machine screws #6-32 × 1/4 in for the valve, one pack, $3.29 at Zoro (a
  seller already in the order; T-0541).
- **Dropped: none. Swapped: none.**
- Text only: S-076, the cable ties, no longer counts ties for the valve. Same pack, same price.

**Queued, and each may add or change a line before the order:**

- A 10 kΩ resistor for the pump's speed wire (T-0565, in review; cents). The bench test that says whether
  it is needed comes after the order, so it goes on before.
- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

The magnets stay at Apex (T-0514): moving them would have saved about $1.49 and cost margin at the tower's lid.

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,615.07 | **$1,618.36**, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,775.42 for 107 lines | **$1,778.71 for 108 lines**, before shipping (about $290 `[assumed: $10 a paid parcel]`, 32 sellers, 3 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,556.86 for 92 lines | **$1,560.15 for 93 lines** `[derived: build_bom.py, on the order page]` |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 62 lines, $1,336.88 | unchanged |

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

**Has the design reached the point you named? No, and it is close.** The point (ADR-0023, C-147) is fourteen
lines that must all hold at one commit. The newest reading is this evening's at commit d5792308
([run 52798461354](https://github.com/TylerGauntlett/magic-slot/actions/runs/52798461354)): **11 lines met, one
not met, two by hand, and every automatic check green at that one commit.** The job ends red on purpose
while any line is unmet. Gate G3 is not ticked (C-2572).
**The road now:** the pump's resistor on the list (T-0565, in review); the wire channels and plug pockets in
the bases (T-0309, no longer waiting for B-006 Part A) and the rack's rounded roots (T-0561); the cup's fitting
and the tee drawn as the type that is bought (T-0563); the guides' last edits (T-0523, T-0549 to T-0551); one
cold read of the three guides (T-0570); the guide pages pinned last (T-0571); the slicer's figures for the
changed prints (T-0572); and the list of what stays unproven (OP-14), written when the rest holds. Prices
hold until 2027-01-25.

| | Line | Now (the reading at d5792308, with what it does not see) |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met** |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met:** all green at d5792308 |
| OP-3 | No part is a box | **met by the script** (all 201 drawn things designed). Still to draw: the channels and plug pockets in the bases (T-0309). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met by the script:** every bought part has a model. The cup's fitting and the tee are the oval type where the order buys the round one (T-0563); the script reads one of the two lists that place parts (T-0537) |
| OP-5 | Every position stated once | **met** |
| OP-6 | The full collision check, bought parts included | **met:** green, with the bought parts at their real shapes (T-0554), no listed exception. Tubes are not in it; 42 bought parts rest on a size nobody has read yet (T-0567 makes the line say so) |
| OP-7 | The demo shows everything you asked for | **met:** all 34 tasks from your requests done, every bought part lifelike |
| OP-8 | One priced parts list, read within 30 days | **met:** every machine line drawn or exempt, nothing unpriced; oldest price 2026-12-26, good until 2027-01-25. One row is still to come (T-0565) |
| OP-9 | Print files and a print plan | **met.** Grams and minutes of eight changed pieces are scaled by volume until the slicer runs again (T-0572) |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** both installs are green; the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages. Closed by publishing and pinning them as the last change (T-0571) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand: no cold read yet (T-0570, after the guides' last edits). Behind an open mark by decision: the air tubes and the pump's wiring (T-0414, after the order) |
| OP-12 | The bench tests can start the day parts arrive | **met:** both pages name only parts on the list. Left for the day itself: B-002's six scripts have run only against stand-ins (T-0546); its rig's printed pieces are not all drawn (T-0528, T-0568) |
| OP-13 | Every bench result you have sent is used | met: none sent yet (seven pages, all requested) |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand; written in full when the other thirteen are met. It will carry the pump's seat and its speed wire |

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
  two-piece joint frame under 1.5 kg, one plug apart stopping the machine. Print no joint frame before Part B's step 3.12. **Part C has two newer steps: 4.11 (T-0509: with column 2 open and no tape, does the top rail stay up) and 4.12 (T-0515: the cart driven against its hard stop on purpose, then a look at the rack's teeth).** Bases printed before today serve Part A but not the machine.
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
step 45 reads the bought plate. The photo station's bin changed on 2026-12-27 (T-0478): print it only from files made after 2026-12-27 18:00 UTC, and it is drawn on values B-001 decides, so it is better left until B-001. **Changed today, so print these for the machine only from files made after 2026-12-30 16:00 UTC: both bases and both decks of columns 1 and 2, the tower's base, and the pick head's three pieces (T-0541, T-0552, T-0557, T-0562); the bases' rack changes once more with T-0561.** Anything else for the machine: only from files made on 2026-12-27 or later (five bases and tower pieces changed on 2026-12-26 with
T-0333; bins, lids and the lift stop on 2026-12-26 with T-0465 and T-0460).

**The print plan** (`release/print/print-plan.md`, T-0473) has every plate in order, with filament and time
from the slicer. Its two bins are in their right colours since T-0506 (the input/output bin grey, the camera
bin black), so plates W5 and W6 are no longer held back; the camera bin itself is still better left until B-001.

After you order: **B-001** (recognition; two small prints for the lens's film, a part row and a trial piece for
soldering a strip, and since T-0474 a look at the pale cable and the black prints in the picture, step 7f),
**B-002** (pick rig, both stages) and then **B-007, new: the first build** (`human/bench/B-007-first-build.md`,
T-0481), which you read while you follow the guides. None has a verdict; a copy of B-001 or B-002 printed
before 2026-12-30 is stale. **B-002's first step reads the pump's and the valve's labels and the pump's five wires before power; step 3 tries the pump's speed wire three ways (T-0556); step 36 measures the power jack before the tower's base is printed (T-0552); step 45 measures the bought wheel plate's holes, which are drawn from a seller's picture (T-0539).** B-007's typed commands have been run on the real control software (T-0507). Its rig needs printed pieces not drawn yet (T-0528). **B-002:** step 10 sends you to step 38 (how far a held card hangs, and now how far
the cup closes) before the 500 cycles; it starts with the 2.5 mm posts and says which pair to try next after
doubles or drops (T-0482); step 23 is judged by the spread between any two closings; steps 56 and 57 are new;
it measures one motor wire, which decides whether the spare coil fits. It takes the board's firmware file from
the release page (T-0356). Stage 1 also needs five small printed parts (T-0060) and assumes a soldering iron,
a multimeter, a phone charger, a spare USB cable, a stiff board, a kitchen scale and a scale that reads to
5 kg. B-002's touch error also decides whether one touch is enough to read a pocket's floor (T-0492). Step 11c is gone (T-0522). Its held-cart row will also say how often the machine
must check its cart (T-0525). **Nobody has run the calibration on a real machine, and the first one to do so
should use software from 2026-12-29 or later.**

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2531 to C-2572 are the newest (the reviewer's 12 merges and this run's five); start with C-2571 (the bases' wire channels no longer wait for your B-006 Part A), the calls of T-0515 (the rack's teeth accepted until the bench), of T-0556 (the pump's speed wire) and of T-0557 (the plunger's stop), and C-2572 (what holds the order point).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2573** | How long the app says a calibration takes (T-0523) | Up to 30 minutes, whatever the wall's width | "Up to 25", which half of the roughly printed four-column walls pass; or a time for the columns you have (about 10 at two) | One sentence in the app, the wireframes, its test, ICD-04 and the manual |
| **C-2574** | How a real cart's stall is read (T-0525) | Counted as it happens in the first 3,000 moves (B-007 step 4.3) | Hold the cart on purpose on the first build: an answer in an hour, but each stall loads the motor's shaft past its sheet (T-0486) and may turn the bridge 0.8 mm, which means squaring it and calibrating again | One step on B-007 |
| **C-2575** | Step 58's distances (T-0525) | The rig's spacers 1.0, 1.5 and 2.5 mm, either side of 1.25 | A 1.25 mm spacer of its own | One small print, one line |
| **C-2576** | TH-F12 at four columns (T-0525) | 26 minutes: the same mark plus what the column adds | No mark for four columns, or a figure per column | Two table rows and a sentence |
| **C-2577** | The new reading's number (T-0525) | 1.9, standing between 1.3 and 1.4 | Renumber 1.4 to 1.8 and every guide line that names them | Five lines in `ASSEMBLY.md` and B-007's tables |
| **C-2578** | How the shot is made safe (T-0526) | Stop the page's loop and take the still frame | Try a timed-out shot again, or a longer limit (T-0303's other remedy): both keep the 16 to 18 s and the luck | One function in `demo/preview.py` |
| **C-2579** | A page that draws during a shot (T-0526) | Fails the job, naming the picture | Take the picture anyway and warn | One line |
| **C-2580** | How to see that the post passes (T-0527) | Five bulk cards cut to 44 mm, held against the wall | By eye, or a feeler gauge: the eye cannot tell 1 mm there, and the gauge is one more tool | One sentence |
| **C-2581** | What to do when the wall is too wide (T-0527) | Use the two short walls, which have the same slope | File the wall, take the outer post out, or print P-005 again | One sentence |
| **C-2582** | Which pocket is taped down (T-0527) | One of the two P-005 already printed, so the shuttle must let it go | Print a third, about the same again in filament and time | One number in the parts table |
| **C-2583** | What the post stands on at the plug's pocket (T-0309) | A 3 mm sole with a notch for the wires | Open at the bottom, as first written: easier to lay the wires, but almost nothing under the post's left half | One number and three small reprints |
| **C-2584** | What keeps the plug away from the moving mast (T-0309) | Three printed bars you hook the wires behind | One bar, quicker to load but the wires can bulge; or a small printed door, one more loose part | A few numbers and three small reprints |
| **C-2585** | How the wires stay down in the floor's groove (T-0309) | Tape where it is open | Printed clips over the groove: neater, but small and easily broken, and the cart passes just above | A redraw and reprint of the three bases |
| **C-2586** | On what system B-001 measures the browser (T-0529) | The same card with its desktop switched off, and the machine's own screen program | A second microSD card with Lite: nearer to the machine, but one more card to write, and parts A and B want a desktop to look at pictures | A paragraph in step 13 |
| **C-2587** | What the browser shows there (T-0529) | The real app on a simulated machine | The sketch, as before (lighter than the real page) | One line of the script |
| **C-2588** | TH-R6's memory marks, now that the page and a service are in the reading (T-0529) | Left as they are, said to be stricter than meant | Lower them by the service's share | One row; T-0544 decides |
| **C-2589** | When the touch that wakes the dark screen is first tried (T-0529) | On the bench in B-001, and again in the first build | Only in the first build, as asked | Delete one line; a miss would then show weeks later |
| **C-2590** | Whether a failed screen stops the build (T-0529) | No: the phone shows the same app | Stop until it is right | One word in reading 3.7 |
| **C-2591** | The five starts (T-0529) | With the 24 V left out, so nothing moves | As in daily use, with the machine finding home five times | One sentence |
| **C-2592** | Dark sooner than 2 minutes (T-0530) | Home as it goes dark; the search text itself lives until the 2 minutes are over | Keep the page until 2 minutes, dark or not | One condition in `darkens()` |
| **C-2593** | What keeps its page (T-0530) | A question at the machine, a column being changed, a tray that is out | Always Home, with the bar at the top naming the question | One function, `stays()` |
| **C-2594** | A half-typed search or correction (T-0530) | Dropped | Kept, or longer than 2 minutes | A line in `stays()` or `forgetSearch()` |
| **C-2595** | What the next person still finds (T-0530) | The pull list with its deck name, and the ticks in Review | Cleared as well | One line each in `forgetSearch()` |
| **C-2596** | Which quotes to hold (T-0531) | Also TH-C1, TH-F12, B-007 step 3.2 and ICD-03's own joint sentences: same sources, and T-0522 had to correct most of them too | Only TH-H5, TH-J2c and TH-J2d as the title says | Delete the rows |
| **C-2597** | The stale figure in B-006, a file outside this task's outputs (T-0531) | Corrected here (one figure in a record row; no pass mark moved), since the check cannot be green with it | Leave the row out of the check and make a task | None |
| **C-2598** | Where the "0.15, starts to stop" comes from (T-0531) | The smallest joint in `JOINT_STOPS` that stops more walls than no joint error | Add 0.12 to the twin's table, which costs CI time in `sim twin` | Two entries in the table |
| **C-2599** | How wide the test pocket is outside (T-0528) | As narrow as prints, so two fit at the machine's pitch | Up to 80 mm, sturdier, with the shuttle at a wider pitch | One constant; two prints again |
| **C-2600** | The machine's separator lip (T-0528) | Left out, as B-002 step 5 asks | Draw it in: the bench then tries the machine's wall first, but never a wall without a lip | One line; two prints again |
| **C-2601** | A seat for the lip inserts (T-0528) | None: P-006's shape decides it, and that is its own task | Guess a slot now | None until the pockets are printed |
| **C-2602** | Filament (T-0528) | Black, as the bins | Grey or whatever is on the printer | One list entry |
| **C-2603** | Which card an unread one is (T-0532) | The pocket's one card that no reading took, when it lay at that very place; Review says that it is taken by its place | Always a new card for a person to name, and the old one missing: never wrong, but about three more cards a run to sort out by hand | One call in `reverify_one` |
| **C-2604** | Two unread cards in one pocket, each where one is missing (T-0532) | Nothing is given back, as the task says (0.40 cards a run) | Give both back: the places say as much as for one | A few lines in `_give_back` |
| **C-2605** | How Review knows such a card (T-0532) | By the two rows the check writes | A move reason of its own, which adds a word to a frozen list | One reason and an ADR |
| **C-2606** | A settle that rests on an `exact` card's first claim (T-0532) | Not made; the card stays in Review | Keep it: one more settle in 40 runs, and it was wrong | One line in `_decided` |
| **C-2607** | Which bag of resistors (T-0565) | SparkFun's with thick leads, $1.50 | Adafruit's, $0.75, whose leads are thinner than the connector takes | One register row, any time before the order |
| **C-2608** | A fourth 221-413 (T-0565) | Buy one more, $0.57, so that a spare is left after B-002 step 3 | Stay at three, with no spare in states B and C | One number |
| **C-2609** | How the resistor is counted (T-0565) | An alternate, as the barbed tees are: needed, but outside the machine total until B-002 step 3 asks for it | A machine line, $1.50 more in the machine's total | One word in the register |
| **C-2610** | How the sensor wires cross the two bases that hold the electronics (T-0573) | Taped along the front of the low wall, round its posts | Longer wires along the front wall: easier to reach, but new cut lengths and a fuller lane | One table and two lengths |
| **C-2611** | When the cover sensors' wires are joined to the board (T-0573) | With the home switch, while the bases are open | After the sensors are fitted, when the bins already stand over the board | Text of two steps |
| **C-2612** | Where the taping step stands (T-0573) | Last in chapter 2, after the thread locker, so no step gets a new number | Before the thread locker, a more natural order, with ten references to change | A renumbering by script |
| **C-2613** | How room was made for the pocket's step (T-0573) | The five lids go on in one step | A new chapter for the covers | A renumbering by script |
| **C-2614** | Whether the slicer run before the order point (T-0572) waits for the pick rig's bench prints still to be drawn or changed (T-0579, T-0580, T-0568; from T-0528's review) (synthesizer) | No. They are bench prints for B-002, used after the order arrives and not part of the wall; T-0572 keeps T-0309, T-0558 and T-0561 only. A rig piece drawn or changed after T-0572 keeps a volume-scaled figure (~) in the print plan until the next print slice run, and its task says so | Wait for them: every figure in the print plan would be the slicer's at the order point, and the one order would wait on three more cad tasks, one lane wide | Add the ids to T-0572's depends_on |
| **C-2615** | Gate G3 after the twelve merges to 70c73f8d, and the order of the work that still holds the order point (synthesizer) | Not ticked, and no new order point reading started (the last, run 52798461354 at d5792308, stands: 11 of 14; C-2568 said not before T-0571 merges). Closed since: T-0565 (the resistor's row), T-0309 (channels and plug pockets drawn), T-0573, T-0523. Still holding: T-0561 and T-0558 then T-0572 (cad); T-0563 (demo); T-0537 (in review) and T-0567 (sys); the guide edits T-0581 (in progress), T-0542, T-0549, T-0550, T-0551; then T-0570, T-0571 and OP-14's list. The holders that stood at P3 are raised to P2 so each lane takes them first: T-0542, T-0549, T-0550, T-0551, T-0558, T-0561, T-0563, T-0572 | Leave the priorities: the lanes would reach the holders in id order, behind bench-rig and tidy-up tasks | Set the priorities back to 3 |

<!-- calls:previous -->
The run before: C-2531 to C-2572, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` did not change** since this morning's page.

Decisions and interfaces that changed since then (the six interface documents are Frozen since 2026-12-28; each
change below is a value or a sentence with a change-log line, no new name, shape or pin):

- **ICD-02 (electrical), section 8 (T-0556):** "The pump's five wires": where each goes. No pin, output or
  label moved; the speed wire's state is `[assumed]` until B-002 step 3.
- **ICD-02 section 7:** the valve's screws (T-0541), which way the regulator lies (T-0552), and the deck's
  comb of connectors, which stood at the wrong end in the text (T-0562).
- **ADR-0019 (wiring):** one dated remark on the regulator's depth (T-0552).
- **From this morning, unchanged:** ADR-0006 Amendment 2 with ICD-06 section 1 (the focus); ADR-0016
  Amendment 3 C7 item 8; ADR-0002 Amendment 1 (the pump and the valve).
- Still behind: ADR-0025 decision 4 says the screen's backlight "dims" where it goes fully off (T-0521);
  ADR-0006 and ADR-0013 say "matte black" where ICD-06 says plain black (ICD-06 wins); the app, ICD-04, the
  state machine and the manual give the calibration's old time (T-0523, in review); ICD-02 section 6 quotes
  an old price for the joint contacts (T-0543); ADR-0002 Amendment 1's 0.15 s to grip leaves the valve out
  (0.17 s with it); "up to 36 of a list" in ICD-03 section 4 is too low (T-0569).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
