# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-22 about 11:30 UTC, R-20261222-1112-synthesizer (seven merges by the reviewer since this morning's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Bench work you can do now, nothing to buy** (section 4): B-004 (measure real cards, about 10 minutes) and
   B-005 (the shelf joint) are unchanged and can be done today. **Two prints are about to change, so the order
   matters:** B-006 Part A's board base (`bin_base_board`, 11 to 19 hours `[assumed]` with hand-painted supports)
   is being redrawn to print with no supports (T-0311, moved to the front of the CAD queue, C-1465): print the
   plain `bin_base` now if you like, and the board base after T-0311 merges; this page will say so. B-003's
   coupon is unchanged and still a fair print; a second small coupon for overhangs is being added to it
   (T-0312). If you have already printed either, say so and the redraw keeps the faces your print tests. No
   gate (G4, G5) and no lane report is waiting for you. You sent no input since the last update.
2. **The parts lists: no line added, dropped or swapped, and every total is the same** (section 3): $1,306.95
   for all needed lines, $1,454.51 for everything on the page before shipping and tax, the machine itself
   $1,251.92 for 77 priced lines with 3 decided lines still unpriced. Queued, and it will change lines: the
   screws for the cart bridge, the mount and the lift's stop (T-0285). **The design has not reached the point
   you named** ("fully integration tested and plans finalized"): gate G2 is not met and most of the fourteen
   order-point lines are open (section 3). This page will say at the top when all fourteen are met.
3. **The demo now opens with the wall growing (T-0171, merged; C-1439 to C-1443). This is your O-5, shown.**
   The 2 × 2 starter counts itself, a person pushes one 1 × 2 column on in six steps, the end cap goes back
   one column further out, and the machine runs to it, counts three columns and touches the twelve new
   pockets; a panel gives the count and the room before and after (1,700 cards, then 2,900 `[derived from
   assumed: 100 cards a pocket]`). An automatic check moves the real drawn parts through every step, so the
   page cannot show a part passing through another. One thing it found: the order of steps written in the
   decision (ADR-0027 section 3) cannot be done with the parts as drawn, so the page shows an order that can
   (C-1440); T-0310 settles which changes, the text or the parts. Left under O-5: "Adding a column" in the user
   guide (T-0172).
4. **The cover sensors are drawn and merged (T-0270; C-1430 to C-1438). This is the last piece of your O-1,
   but for one holder.** All eight reed sensors and their magnets sit where the electrical check proves they
   work, and the wire's channels are drawn in the lintels, the joint frame and the end pieces. Every bin, lid,
   back cover, frame and end piece changed shape a little; the B-005 and B-006 prints did not. Not drawn yet:
   the small printed holder for the two back sensors (T-0308), and the channels in the bases, which wait for
   your B-006 result so your base prints stay a fair test (T-0309, C-1435). The demo page's size limit was kept
   at 3 MB: the page was made smaller instead and weighs 2.44 MB (C-1437).
5. **The camera's flat cable is a drawn part, end to end (T-0274, merged; C-1444 to C-1448).** The route
   written earlier could not be built, so there is a new one (ADR-0013 Amendment 3): the cable turns forward
   beside the camera, over the bay's floor, with two pressed folds. Whether the real cable takes a 4 mm bend
   and the folds, and which way its contacts face, are `[assumed]` until bench test B-001; if the contacts
   face the other way a curled route works with no new part.
6. **There is now a table of every printed piece and whether it needs supports (T-0278, merged; C-1449 to
   C-1453):** `lanes/qa/supports.md`, kept true by the automatic build. Most pieces print bare. It found four
   pieces worth redrawing so they need none (the two bases with a deck, the joint wall's notch, the screen
   frame: T-0311) and two drawing slips in pieces the bench tests print first (the photo stand's frame and the
   pick head's mount: T-0312). Its three limits (a 60 mm bridge, a 6 mm one-sided overhang, the angle) are
   `[assumed]`; B-006 and B-003's new coupon measure them.
7. **Smaller merges.** The simulated machine and the real motion firmware now answer the move command the
   same way in the two cases that differed (T-0279); the firmware still goes to the photo station's two
   positions when asked for them as pockets, which T-0313 refuses. Calibrating the photo station now takes
   five or more cards, not three, and refuses a set with an odd one out (T-0282; C-1457, C-1459). The automatic
   CAD build has 35 minutes, not 25, and says why when it is cancelled (T-0307).

8. **Your four changes of 2026-12-05.** Your words, recorded by the human-assist session R-20261205-0135 after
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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188; item 9).** **The sensor that tells the machine a cover is off is drawn: eight reed switches (chosen in T-0178, in the parts list since T-0232), their magnets and the wire's channels (T-0270, merged); it sees a lid lifted 14 mm, not 10.** Still to come: the printed holder for the two back sensors (T-0308). The lids are one column wide between joint frames (T-0251). **The demo shows each cover lifting away and going back (T-0152, merged)** |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged) |
   | O-3 | The top rail must do something; the rails must visibly connect | **Drawn and in the demo (T-0147):** a roller on a cap at the mast's top rides the top rail; both rails sit in drop-in sockets. **The track rail is now drawn in per-column pieces (T-0187);** the frames the top rail's pieces sit on are drawn (T-0251, merged); **the top rail is drawn in pieces on those frames (T-0252, merged)** |
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. The reach's motor, ball rail, bearings and pulley are real shapes (T-0168). **Every drawn bought part now names its parts-list line (T-0134, merged): 21 of 55 bought parts are real shapes, the rest are still boxes of the right size.** **The lift's screw, coupler and nut and the track's pinion are real shapes now, and the micro-switch follows its datasheet (T-0151, merged): 26 of 56 bought parts are real shapes**. **The camera's flat cable is a drawn part (T-0274, merged)** |

   I read "no rendering software, no physics engine" (ADR-0017) as still standing, and "considering" and
   "potentially" as decided, since you answered "All 3" (C-140). Say so if either is wrong.
9. **Your change of 2026-12-05, later (O-5): the wall grows one 1 × 2 column at a time.** Recorded by human-assist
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
   C-388 to C-392). The rack is drawn in every base (T-0167) and **the joint between bases is drawn (T-0187: pins, a snap latch, the contact seat, the rail in pieces)**; **the track motor rides the cart on the rack (T-0190, merged)**; **the 82 mm end cap with the rack's last stub is drawn (T-0191, merged)**; **the whole assembly is drawn as a starter, an add-on column and the cap, held by a check (T-0251 to T-0253 and T-0192, merged)**; **the demo opens with a column joining and the machine counting it (T-0171, merged)**; the user guide's chapter is next (T-0172). **A column added mid-collection and a middle column taken off and put back both run end to end in simulation (T-0229, merged).** **The machine detects the columns and uses them in simulation: firmware (T-0169), service (T-0170), the whole suite at two, three and four columns (T-0177); the count now survives every kind of controller restart (T-0235); what stands in the starter's bases is drawn (T-0183).**

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. The page is published from
`main` by the `demo` workflow. Its last run built and published the page with all seven merges (run 51042684061 at commit b296e24, 2026-12-22 about 11:30 UTC). This run could not open the page (the session's network refuses the address).

**What changes on the page with these merges:** it opens with the starter alone and a column being added
(T-0171); the eight cover sensors, their magnets and the wire channels are on it (T-0270); the camera's cable
is a part on its new route (T-0274). The page weighs 2.44 MB of its 3 MB limit.

**Where the page is behind the design:**

- The growing wall is shown from two columns to three, the wall that is drawn (C-1441); a four-column replay
  and a README picture of the column going on are proposed, not tasks.
- The two back cover sensors are shown in place with nothing holding them (T-0308).
- The cart plate is drawn 6 mm thick; the seller's page says 3 (T-0286). The lift's nut overlaps the tower
  (T-0290). The bridge's and mount's screws are not drawn.
- The lift's home switch on the page is still placed by the demo's own table, not by the drawing's seat, and
  is shown pressed only at home (T-0218).
- The four new base pieces have no label when clicked, and five wires name a parts-list line that is now bench
  only (T-0218). The cable loop under the cart is drawn as a straight run (demo, proposed).
- The cart's wall-end switch (T-0305), the wire channels in the bases (T-0309), the lens polariser's holder and
  the light strips' leads (cad, proposed) are not drawn. The head's cup, fitting, switch and spring are not on
  it (demo, proposed). About half of the bought parts are still plain boxes of the right size.
- The guide pages are not beside the demo yet (T-0303), and their pictures are not drawn (demo, proposed).

**Collision check:** green with **one** listed conflict, on `[assumed]` sizes: the lift's nut against the tower
(T-0290). The steps of adding a column are checked the same way (T-0171). Wires and tubes are not checked, but the camera's cable is checked against its bin on every build (T-0274).

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked. One headline was
added: demo's decision 5, "The replay opens with the wall growing" (T-0171), which is how the blueprint shows
your O-5.** No lane has finished its tasks, so none is at "report ready for final review".
Merged since the last update: cad T-0270, T-0274; demo T-0171; qa T-0278, T-0307; sim T-0279; vision T-0282.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 30 of 34 | Proposed. Nothing merged. Next: the station calibration in the service, now five or more cards (T-0295), the cover loop built (T-0298), the manual's three questions (T-0302); then a re-check that resumes (T-0306). Look first at C-1419, C-1421 | not yet |
| [bom](../lanes/bom/RECORD.md) | 15 of 18 | Proposed. Nothing merged; no order line or total changed. Next: the bridge's, mount's and stop's screws (T-0285), fewer sellers (T-0214), the cover-loop wire's lengths in the register's text (T-0284). Look first at C-1374, C-1375 | not yet |
| [cad](../lanes/cad/RECORD.md) | 36 of 44 | Proposed. **Merged: the cover sensors, their magnets and the wire channels (T-0270); the camera's cable as a part on a new route (T-0274).** Next: the deck bases and screen frame without supports (T-0311, first), two print-file slips and an overhang coupon (T-0312), the cart's wall-end switch (T-0305), the back sensors' holder (T-0308), the order a column goes on (T-0310). Look first at C-1437, C-1432, C-1447 | not yet |
| [demo](../lanes/demo/RECORD.md) | 18 of 21 | Proposed. **Merged: the replay opens with the wall growing (T-0171; a new headline, decision 5).** Next: labels, wire lines and the home switch from the drawing (T-0218), proof that no moving part is left out (T-0222), the guide beside the demo (T-0303). Look first at C-1439, C-1440 | not yet |
| [docs](../lanes/docs/RECORD.md) | 10 of 15 | Proposed. Nothing merged. Next: the top rail steps for the cut rail (T-0296), the setup guide's chapters 2 to 4 (T-0162), lines other merges left, now with the print settings (T-0301), "Adding a column" following the demo's steps (T-0172); then the bridge, mast and mount steps (T-0292, after T-0286). Look first at C-1315 (you cut metal by hand), C-1089 | not yet |
| [elec](../lanes/elec/RECORD.md) | 15 of 19 | Proposed. Nothing merged. Next: its scripts run by the automatic checks (T-0283), the station's lights in the wiring document (T-0240), the post's wire count and the camera cable's new route in the wiring document (T-0289), how the Pi's cables are reached with the machine closed (T-0300). Look first at C-1280, C-1238 | not yet |
| [fw](../lanes/fw/RECORD.md) | 23 of 27 | Proposed. Nothing merged. Next: what review left in the calibration's write-up (T-0293), the guide release pinned in the install (T-0299), the station's two positions refused as pockets (T-0313), the Pi OS image run (T-0213). Look first at C-1302, C-1454 | not yet |
| [mech](../lanes/mech/RECORD.md) | 24 of 30 | Proposed. Nothing merged. Next: the cart plate's thickness and the bridge's assembly order (T-0286), the hinge sweep and the shelf joint (T-0287), the lift nut's room (T-0290), the base check (T-0186), the tower standing low (T-0247); then the interface document brought to the drawing (T-0297). Look first at C-1262, C-1273 | not yet |
| [qa](../lanes/qa/RECORD.md) | 21 of 24 | Proposed. **Merged: the supports table for every printed piece (T-0278); room and a clear message for the CAD build (T-0307).** Next: room for the collision check's time limit, which cancelled one run today (T-0317), the pick-rig page brought to three merges (T-0288), thresholds for the station's bench rows and the camera cable's row (T-0239). Look first at C-1449, C-1451 | not yet |
| [sim](../lanes/sim/RECORD.md) | 27 of 31 | Proposed. **Merged: the simulated machine and the firmware answer the move command alike (T-0279).** Next: a test that the cart and top roller cross every rail joint (T-0304), the station's stored offset in the simulated machine (T-0314), the scratch pockets by column (T-0196), T-0130. Look first at C-1454 | not yet |
| [sys](../lanes/sys/RECORD.md) | 14 of 18 | Proposed. Nothing merged. Next: three older decisions pointed at ADR-0027 (T-0173), the architecture's cost and depth (T-0200), two amendments and the freeze plan's rows (T-0220), the trigger checker (T-0250). Look first at C-946, C-514 | not yet |
| [vision](../lanes/vision/RECORD.md) | 16 of 20 | Proposed. **Merged: tests for both halves of finding the card at the station; a calibration from five or more cards (T-0282).** Next: the interface document's section 5 made true (T-0294), a camera job that fails when it should (T-0221), a scheduled index refresh (T-0238), a 2 px shift left in one path (T-0315). Look first at C-1457, C-1459 | not yet |

**Gate G2 (the agents' own) is not met (C-1467).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: the two move-command cases that differed are closed (T-0279); the collision check
still carries one listed conflict, not none (the lift's nut, T-0290). On the second: all six interface documents
are at Draft. The vision one (ICD-06) is marked ready and lost an open task (T-0282); the motion one (ICD-03) gained
one (T-0313); the electrical one (ICD-02) still gives the camera cable's old route and the old place of the
wire's post (T-0289); the mechanical one (ICD-01) disagrees with the drawing in two places (T-0297). Four conflict
rows are open in the freeze plan (2, 5, 8, 18).

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-22, about 05:40 UTC)** (`python3 lanes/bom/build_bom.py --changes 2880555b`):

- **Added: none. Dropped: none. Swapped: none. No wording changed.** The register has 91 rows, as before, and
  every total below is the same.
- **Queued, and it will change lines (T-0285):** the reach motor mount, the cart bridge and the lift's stop use
  2 × M2.5 × 10 and 2 × M2.5 × 6 countersunk, 2 × M2.5 × 6 and 4 × M3 × 10 socket head, 2 × M3 × 12 countersunk
  and four nuts, 2 × M5 × 20 with two M5 T-nuts, 2 × M3 × 16 with two M3 nuts, and 2 × M3 × 8 for the stop; the
  one M5 into the mast's end and the earlier design's screws go. Pennies each, but lines. If the cart plate is
  3 mm and not 6, a line may change with it (T-0286).
- Queued, changing no line or total: the cover-loop wire's lengths in the register's text (T-0284); the add-on
  kit's note about a tray goes, since an add-on column has none (T-0285). The tray screws the drawing now uses
  (M2 × 8) are the ones already on the list (F-010).
- New this run, changing no line yet: the cover wire is held in its open groove with Kapton tape where it crosses the open bins (C-1432); the tape is not a line of the register yet (T-0284, amended, decides whether it becomes one). The camera cable is the camera's own 200 mm cable on its new route; no line changes.

**The design has not reached the point you named: gate G2 is not met and the order-point script finds 1 of the 14 lines met, 7 not met and 6 it leaves to a person or to the hand-started job.**

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,306.95 | $1,306.95, all in O-003 |
| Only if you do not own one | $5.86 | $5.86 |
| Optional lines | $141.70 | $141.70 |
| Everything on the page | $1,454.51 | $1,454.51 before shipping (about $290 `[assumed: $10 a paid parcel]`, 31 sellers, 2 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,251.92 for 77 lines | $1,251.92 for 77 lines; 3 decided lines unpriced, so not yet a total |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 50 lines, $958.91 | 50 lines, $958.91, 24 sellers |
| One more column, as a kit | $62.98; $95.94 alone | $62.98; $95.94 alone |

**How sure the prices are.** No price was re-read this run.
Prices were read on the sellers' pages between
2026-12-04 and 2026-12-13. The oldest read passes 30 days on 2027-01-03, twelve days from now; from then every line older than 30 days
is re-read before ordering. The reed sensor's US price is the read of 2026-12-10 and is listed under "Re-read
before ordering". Sixteen Zoro prices rest on a session's read. The wheel-and-plate kit S-024 still reads
"Unavailable" and is kept (C-974). The grey spool's substitute was not re-read (C-1187; T-0214).

**Announced and not yet in the lists:** the screws above (T-0285); the 82 mm end cap, the track motor's printed
mount and the joint frames add a little filament to the unpriced PLA line; three `bin_plug` prints are not in
the print count (cad, proposed). Tools the guides ask you to own, not lines: a multimeter, feeler gauges (0.15,
0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, a 3.2 mm drill bit and a countersink (T-0257).

**Decided and still unpriced, three lines** (the page lists them under "Not priced yet"): the cord grommet (cad
makes its hole round first); PLA filament other than the grey (under 5.6 kg; a slicer run gives the real figure;
$22.99 a kilo read); one spool of PETG (no page showed a price to a reader).

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. The "Script" column is what `python3 meta/order_point.py` printed on this run's tree
(1 met, 7 not met, 6 it leaves to a person or to the hand-started job). The hand-started job has run once on
`main` (T-0225: run 48686220295 at commit bb880b3): 3 met (OP-2, OP-12, OP-13), 10 not met, 1 by hand (OP-14).
It has not been run since. It reports; it declares nothing.

| | Line | Script | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: the whole-process test through the real motion firmware is green on `main`; all six interface documents are at Draft; four conflict rows open in the freeze plan (2, 5, 8, 18); the collision check carries one listed conflict |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | met at commit bb880b3 in the recorded run (T-0225); not run since. It is run again at the commit that is declared |
| OP-3 | No part is a box | by hand | not met. Drawn since the last update: the cover sensors, their magnets and channels (T-0270), the camera cable as a part (T-0274). Not drawn on `main`: the back sensors' holder (T-0308), the channels in the bases (T-0309), the cart's wall-end switch (T-0305), the lens polariser's holder and the strips' leads (cad, proposed) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo; the travel height is stated twice, 0.015 mm apart (T-0197) |
| OP-6 | The full collision check, bought parts included | not met | green with one listed conflict: the lift's nut against the tower (T-0290); not met until that list is empty |
| OP-7 | The demo shows everything you asked for | not met | one of the twenty-five tasks named in your changes' table is open: the back sensors' holder (T-0308, added to the O-1 row this run, C-1466). The wall growing by columns (O-5) is shown (T-0171, merged). One lane report (sys) still carries a "not yet shown in the blueprint" note |
| OP-8 | One priced parts list, read within 30 days | not met | 3 lines unpriced: the grommet, the rest of the PLA and PETG by mass; the cover sensor's US price is marked to re-read; sixteen Zoro prices rest on a session's read |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder; the table of which pieces need supports now covers every piece (T-0278, merged), with redraws queued (T-0311, T-0312) |
| OP-10 | Firmware and Pi software at draft in the release folder | not met | the guide pages now have a published archive (T-0262), not yet pinned by the install (T-0299); the install has three edge defects left and has not run in the Pi OS image (T-0213); the catalog service has no install script (app, proposed) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | the setup guide's and manual's review defects and the fault entries are written (T-0267, merged); not written: the top rail steps as drawn (T-0296), the bridge, mast and mount steps (T-0292), the stop's setting step and a first-power check (T-0301), the setup guide's chapters 2 to 4 (T-0162) |
| OP-12 | The bench tests can start the day parts arrive | by hand | met in the recorded run; since then every bought part the two bench pages name is in the bench subset and a check holds it (T-0266, merged); the cover sensor's pass mark still says 10 mm and the home ceiling 18 mm/s where the documents now say 14 and 12 (T-0288); the photo station's rows have no thresholds yet (T-0239); two pieces those tests print first have drawing slips (T-0312) |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Print the plain base now; leave the board base
  until T-0311 merges.** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2), nothing bought: one
  `bin_base_board` and one `bin_base` (the machine's columns 1 and 2; each 228 × 247 × 72 mm, stock 0.20 mm PLA,
  no brim; up to about 1 kg for the pair if printed solid and 11 to 19 hours a base `[assumed]`, not sliced; both
  are kept if they pass). The plain base needs no supports and its file is not about to change. **The board base
  as drawn today needs supports under its deck and the two notch tops, painted by hand; T-0311 (first in the CAD
  queue) redraws it to print bare, so a board base printed today would be the old shape.** Neither file changed
  in this run's merges. Then join them and read, with calipers over two filament rods: the leaf's height, the gap
  between the bases (pass at 0.30 mm or less), the tooth spacing across the seam (±0.10 mm), the step across the
  seam (0.20 mm or less) and 20 latch cycles `[pass marks computed from assumed]`; about 2 hours. You need
  calipers with a depth rod, a 2 mm hex key, a sheet of paper, a book or block at least 15 mm
  thick and a strap or belt of at least 1.5 m. Part B (with parts from the order) now describes the end cap's
  1.8 mm leaf, and Part C (on the first build) reads the step at a top-rail seam (T-0278, merged).
- **B-005 — the shelf joint:** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. The files did not change since 2026-12-14, though the bins they are cut from gained sensor seats (T-0270); a piece
  already printed is still a fair test. It says whether an
  upper bin stays level as it fills, before six bins are printed.
  The print files come from the `cad` workflow's `print-files` artifact.
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print about 1.3–2 h, then measure): `human/bench/B-003-tolerance-coupon.md`.
  Gives the real clearances for every printed fit. The coupon is unchanged; T-0312 adds a second small one that
  measures how steep an overhang and how long a bridge your printer manages bare, which the supports table rests on.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

After you order: **B-001** (recognition; its stand is drawn, three prints; print it from the current files;
Part C measures recognition with the screen running; its frame has a drawing slip to fix first, T-0312) and **B-002** (pick rig, both stages; stage 2 sorts the ten
micro-switches, runs the home switch's lever along a strip about 1,200 times and tries each cover sensor with
its magnet). Neither page has a verdict. Stage 1 also needs five small printed parts (T-0060) and assumes a
soldering iron, a multimeter, a phone charger and a spare USB cable.

Proposed and not yet written into a page: timing recognition on the Pi through a station calibration taken on the bench (T-0239, from T-0237); a row in B-001 that the camera's flat cable takes its 4 mm bend and two pressed folds and that its contacts face as drawn (T-0239, from T-0274); lifting each real cover 14 mm on the first build (from T-0234, T-0275);
the lift's stop at home read from a mark, and the install script run with the board plugged in (T-0161); a magnet
pair on a kitchen scale (T-0153); whether 5.2 mm keyboard keys are usable on the screen (T-0150); how far a held
card tilts on the cup (T-0160); three more shapes for B-003's coupon (T-0165).

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-1430 to C-1467 are the newest (the reviewer's seven merges and this run's three); start with C-1439 and C-1440 (the demo opens with the wall growing, in the order the drawing allows and not the decision's), C-1432 (the cover wire lies in an open groove, taped where it crosses the open bins), C-1437 (the page's 3 MB limit kept), C-1447 (the camera cable folded sharply twice), C-1457 and C-1459 (five calibration cards, and a refusal if one is odd), C-1465 (the board base redrawn before you print it).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-1468** | How far a cover must lift before the machine is said to notice (T-0283) | 15 mm: the old 14 plus the magnets it left out, resting on an assumed actuator magnet, with the other reading printed beside it | 19 mm, which covers both readings but asks less of the bench test; or keep 14 and require each cover's two holding magnets glued the same way up | One constant in `cover_sensor.py` and two figures in ICD-02; the bench measurement replaces it either way |
| **C-1469** | Where the document check runs (T-0283) | Its own workflow, about a minute | A step of `cad`, so an edit of ICD-02 rebuilds every part | Move three lines between workflow files |
| **C-1470** | The camera cable's stale 182 mm (T-0283) | Left to T-0289, which rewrites that text, and listed by name so it cannot be forgotten | Correct three figures here and leave section 5's route wrong around them | None |
| **C-1471** | M2.5 nuts for the flange (T-0285) | Thin nuts, 1.6 mm, $2.99 for 50 | C7's full ISO 4032 nut, 2 mm, $10.58 for two | One small line; the slot takes either |
| **C-1472** | The lift's stop screws (T-0285) | F-006's thread-forming M3 × 8, already bought | F-021's M3 × 8 machine screws, cutting their own way into the PLA pilot | None: both are in the order |
| **C-1473** | The track motor's screws (T-0285) | Add the drawn M3 × 8 as a row ($1.29), though it is outside C7 | Leave M3 × 10 and wait for the motor's hole depth | Drop one line |
| **C-1474** | F-013 (T-0285) | Change the row in place, since C6's screw was never ordered | Drop F-013 and give M3 × 12 a new ID | A text edit |
| **C-1475** | The 0.9 mm wall of the front nut slot (T-0286) | Keep it, with a light tightening torque | Move the screw line 0.1 mm back (1.0 mm wall) | Reprint the root block and the mount |
| **C-1476** | How the bridge is screwed to the bought plate (T-0286) | M3 socket heads standing on it: two plain drilled holes | Keep flush countersunk heads (1.14 mm of plate left under them) | Two screws; the holes can still be countersunk |
| **C-1477** | Height of the bought plate (T-0286) | As its kit's 6 mm spacers put it, z −9.5 | Add 1.5 mm of shims to keep its underside at −8 as drawn | Reprint the bridge |
| **C-1478** | Lift motor's front screws under the rib (T-0286) | Leave the inner one out, three screws with washers | A wider rib with an access hole through it, four screws | Reprint the bridge |
| **C-1479** | Mast in the foot (T-0286) | Cad's two M5 into the front slot, with washers | C6's one M5 into the end bore (needs a floor there is no room for) | Reprint the bridge |
| **C-1480** | The pinion's set screw (T-0286) | File the motor's flat 6 mm longer | Accept it on the round, or move the pinion down (no room over the floor) | None |
| **C-1481** | Which reeds are tested at which magnet place (T-0288) | Reeds 1 to 5 as lids and 6 to 8 as back covers, each at its own place only | Every reed at both places (about twice the readings) | One table in step 43; the reeds are still there to re-test |
| **C-1482** | What an opening gap over its mark means (T-0288) | The row is missed and the gaps go to `elec`, but the page says it is not a build fault and to carry on | Make the row record only | One sentence |
| **C-1483** | TH-H6's mark (T-0288) | Restated as the set trip gap less 0.43 mm, so it matches the machine's own budget | Only add 0.07 to the old 0.4 (0.47), which still forgets that the rig's gap is 1.0 and the machine's 0.9 | One figure in two files |
| **C-1484** | Step 29b (b)'s speed (T-0288) | Kept at 20 mm/s, past the 12 mm/s ceiling on purpose, record only | 12 mm/s, where the overrun differs from 10 mm/s by 0.02 mm, too little for clay and calipers | One number |
| **C-1485** | Where the cart plate is read (T-0288) | A new step 45 in B-002 stage 2, on the second gantry kit, though the rig does not use that plate | A step in the assembly guide only, met after the bridge is printed | Move the step |
| **C-1486** | Clear plate asked for round each drilled hole (T-0288) | 2 mm outside the screw's 5.5 mm head, 4.8 mm from the centre (on review: T-0286 dropped the countersink) | Less, since the bridge's tongue backs the plate | One figure |
| **C-1487** | How a deck prints without supports (T-0311) | A separate flat plate on three screws in each starter base | One piece with painted supports (up to 120 to 150 cm³ of space to fill), or a thin break-away wall under the deck | Redraw two functions in `bin_shell.py`; two fewer parts, six fewer screws |
| **C-1488** | Ribs on the decks (T-0311) | 6 mm tall, along the rear edge and back from the screws | No ribs: the board's deck would use half of its 1 mm under its own load | One constant, `DECK_RIB_H` |
| **C-1489** | The joint's rear pin (T-0311) | Moved 6 mm forward and 5 mm up, so the notch can slope at 45° | Keep it and support the notch in every starter base | One constant, `PIN_YZ`; free until the bases are printed |
| **C-1490** | Screen frame's top (T-0311) | A slope behind the panel, the frame looks the same | Leave the pocket open at the top, or print the frame on its back, which needs a 1 mm step moved to the tower | One function, `gusset()` |
| **C-1491** | The collision sweep's time limit (T-0317) | 15 min, 6 over what the slowest runner needed | 10 to 12, tighter and likelier to be hit as the machine's drawing grows; or 20 like the page build | One number in `demo.yml`. A hung run costs 7 min more before it stops |
| **C-1492** | Two test workers for a small gain (T-0317) | Yes, 18 to 26 s on every pull request, with the tool `cad / build` already uses (`pytest-xdist` 3.9.0) | Leave the tests in series: one tool fewer, one build of the manifest fewer | Delete the flags on one line |
| **C-1493** | What a sweep cancelled at the limit looks like (T-0317) | Still `cancelled` (blocks the merge), with a message saying no step had failed | An automatic re-run, which could hide a real hang | Delete one step |
| **C-1494** | How the hinge sweep is held (T-0287) | Three pinned figures (0.64, 2.66, 1.15 to 1.28) that must be changed by hand with the documents that quote them | Read the figures out of ADR-0016 and the RECORD | One helper |
| **C-1495** | How the slotted shelf is judged (T-0287) | A bound (both ends carry nothing) plus a joint-face model | A finite-element model of the lintel: closer, but the clip and the printed layers would still be guesses, and B-005 measures them | A new script; the bound stays valid |
| **C-1496** | Which lid the load figure is for (T-0287) | The narrower (195.6 mm), one figure for every lid | A figure per lid (0.55 kg on the first column's) | One sentence in the guide |
| **C-1497** | Old tags in finding T-0255 (T-0287) | Corrected in place, with a note at its top | Leave the merged finding as it was | None |
| **C-1498** | Which kind of lift nut (T-0290) | A plain nut held on one flank by the carriage's weight | Keep the spring-loaded nut and lower the lift motor or shorten the coupler | A $7 nut, plus a redrawn bridge shelf or a shorter coupler |
| **C-1499** | Whose plain nut (T-0290) | Pololu 2688, $9.95: a US seller already in the parts list, stock shown, threaded flange so no nuts to capture | A cheaper unbranded one (about $1 to $4) from a European or marketplace seller | One register row; plain 3.5 mm holes would need another fastening |
| **C-1500** | How the nut is held (T-0290) | Four screws up from under the arm | Screws from above into captive nuts, after drilling out the flange's threads | Reprint the arm |
| **C-1501** | Drag on the lift carriage (T-0290) | 1.0 N `[assumed]`, with the figure that breaks it printed | Wait for the bench | Weight on the lift plate if TH-H7 fails |
| **C-1502** | Where the text and the code disagreed (Restore, step 5's tries) (T-0293) | Correct the ICD to what runs, and propose the code changes to their owners | Keep the ICD's intent and mark the code wrong, leaving the test red or loose | A few sentences and one test row each, when the code changes |
| **C-1503** | Whether a part run keeps the wall's *r* (T-0293) | Yes, proposed to `app`, with a limit that notices a changed cup | Leave it as it is: it holds the bar | None now; the ICD states today's behaviour |
| **C-1504** | Where `--compare` runs in CI (T-0293) | Inside `sim twin`, from `test_icd.py` | A step of its own in the `service` workflow | Move one test |
| **C-1505** | How the `HOME` case meets Klipper (T-0293) | Run Klipper's own `homing.py` on a simulated switch, since batch mode has no switches and skips this very check | A batch-mode stream, which would pass whatever the switch did | Delete one check |
| **C-1506** | Mark ICD-03 ready to freeze (T-0293) | Not yet: T-0313 is open | Mark ready with it as a follow-up | One status line |
| **C-1507** | How the overhang test joins B-003 (T-0312) | Two small prints on the same plate; the rack mesh pieces come off if the slicer says over two hours | A bench request of its own | Move three steps to a new page |
| **C-1508** | What counts as a rung that passes (T-0312) | No loose strand and at most 0.5 mm of droop | Looks alone, or a tighter 0.2 mm | One number in B-003 |
| **C-1509** | How wide the test bars are (T-0312) | 3 mm, like the bases' walls over the cable ports | A wide ceiling as well, which may bridge differently and which this does not measure | One more bar and a reprint of 5 cm³ |
| **C-1510** | The mast cap's hanging prong (T-0312) | Left as drawn, with a support and a true comment | Redraw it now, which changes a part mech sized | The proposed task |
| **C-1511** | How the installed release is known (T-0294) | Worked out from `bulk_file` | Add a `release` field to the manifest; firmer, but the published release lacks it, so the rule is needed anyway | One field in the publish job and one line here |
| **C-1512** | How the app's update swaps the index in (T-0294) | With the install's own `.index.*` names and order, so either program finishes what the other left | A swap of the service's own, which the install could not repair | One function in the service, not written yet |
| **C-1513** | The pinned tag's value in the ICD (T-0294) | Left to `versions.env`; the ICD holds only names, format and hash version | State the value and test it, so every new index needs an ICD edit after the freeze | One line and one assertion |
| **C-1514** | Where the test runs for firmware changes (T-0294) | Two firmware files and `vision-index.yml` added to `vision-real`'s path filter, about 12 min of CI on rare edits; `sim-pi-parity` gains `vision-index.yml` too, as `check_trigger_paths.py` requires; both workflows are outside this task's outputs | A one-minute workflow of its own | One small workflow file |
| **C-1515** | Still ready to freeze with the service half unbuilt (T-0294) | Yes: a freeze covers names and shapes, and none is open | Withdraw "ready" until app builds it, which would hold G2 | One word in the Status line and the README row |
| **C-1516** | Which cards the calibration uses (T-0295) | Five different cards from the feed tray, each photographed once and set on the retrieved tray | One card, put back and picked up five times (it would hang in the same place each time `[assumed]`, so five pictures would count as one) | The loop in `Machine.calibrate_camera` |
| **C-1517** | What becomes of those cards (T-0295) | Not catalogued; the person takes them from the retrieved tray and may feed them again | File them in the same job, reading their pictures with the new calibration | A second pass in the same job; ICD-04's paragraph |
| **C-1518** | Asking for a retake (T-0295) | Refuse adding cards and show why; never retake by itself, no attention item, retrievals go on | An attention item, which would block every job until answered | One item kind in ICD-04 |
| **C-1519** | A card already held when the calibration goes (T-0295) | After the person answers the fault, to the reject tray unread | Hold it until a new calibration, which needs the cup empty | One branch in `Machine._deliver` |
| **C-1520** | Where it is stored (T-0295) | A file beside the database, named by a row with its checksum | Inside the database (every backup grows by the picture, but a copied database keeps its calibration) | `station.keep` and `_calibration`; retake once |
| **C-1521** | Any change of a setting ends it (T-0295) | Exact comparison, as ICD-06 says, so a full wall calibration that changes level 1's height by any amount asks for the camera again | A tolerance, for example 0.1 mm of height | One line in `Station.status` |
| **C-1522** | A machine built without a camera (`station=None`) (T-0295) | Allowed, the twin's stand-in answers; for tests and simulation | Refuse to run without one, and give every test a calibration | The default in `Machine.__init__` and the tests' `setup` |
| **C-1523** | `service` workflow (T-0295) | Installs numpy, OpenCV, Pillow and a font so the real `recog` runs in it | A stand-in for `recog`, which would not hold the two to each other | One workflow file |
| **C-1524** | Top rail in a first build (T-0296) | Both pieces and three frames joined on a table edge, lowered as one, the cap standing | Cap last, third piece tilted on | Guide text only |
| **C-1525** | Where frames and rail are joined (T-0296) | On a table edge, rail right way up | Upside down on the table | Two steps' wording |
| **C-1526** | Placing the frames (T-0296) | By steel ruler; the slots give the final place | A printed spacer | One small piece |
| **C-1527** | The rail's play at the tower (T-0297) | Stated as open; cad draws a pad set to touch (T-0328) | Call it covered | One sentence, one check row |
| **C-1528** | How the check reads the drawing (T-0297) | Runs `bin_shell.py`'s own functions | Typed copies | One helper |
| **C-1529** | ICD-01's 4.7 is read by the check (T-0297) | Yes | Leave it unchecked | Four lines |
| **C-1530** | The 800 mm rail's rows (T-0297) | Kept as the record | Remove them | One edit |
| **C-1531** to **C-1678** | Calls of 20-odd tasks from T-0298 on, each named with its call | See `CALLS.md` | | |
| **C-1679** | Gate G2 after 48 merges (synthesizer) (synthesizer) | Not ticked: ICD-03 and ICD-06 are marked ready, ICD-01, -02, -04 and -05 are not; the twin still lacks E_REACH_LIMIT and the one-commit run is not repeated | Tick it on the green end-to-end run alone | None: it is ticked the run the criteria hold |
| **C-1680** | The motors let go after ten minutes where ADR-0027 says they hold (synthesizer) (synthesizer) | A task for fw (T-0369) that picks the cheapest remedy and amends the ADR's sentence | A draft ADR now | None |
| **C-1681** | What Tyler is told about printing for B-006 and B-003 (synthesizer) (synthesizer) | Print both B-006 bases now from one build after T-0311; B-003 has nine files; do not print P-028 or P-030 | Leave the bench lines until the lift side is drawn | None: one paragraph of the review page |
| **C-1682** | Two tasks numbered T-0365 (synthesizer) (synthesizer) | New tasks start at T-0367; #452's second T-0365 takes T-0366 at review | Renumber the merged cad task | One file name |

<!-- calls:previous -->
The run before: C-1430 to C-1467, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed.** The architecture is still behind in
four places, all in T-0200: line 40 says the lids carry about 2 kg (decided: 0.45 kg); its line on the photo
station (line 175); its cost section (about $710; the parts list says $1,251.92 and rising); and its depth, which
leaves out the screen's frame (271 mm front to back as drawn).

Decisions, interfaces and reports that changed since the last update (all six interface documents are still Draft):

- **The demo report has a new headline, decision 5, "The replay opens with the wall growing" (T-0171; C-1439 to
  C-1443).** You had not ticked the report. With it ADR-0027 (the wall grows by columns) is shown in the blueprint.
- **ADR-0027 section 3 disagrees with the drawing** (not edited; T-0310): its order of steps 2 and 4 for adding a
  column cannot be done with the parts as drawn. The demo shows an order that can.
- **ADR-0013 Amendment 3 (T-0274; C-1444 to C-1448):** the camera cable's new route; Amendment 2's cable row is
  marked superseded. The electrical interface ICD-02 sections 5 and 7 still give the old route, and its section
  6 puts the wire's post 6 mm from where it is drawn (T-0289).
- **ADR-0026 decision 6 gained one sentence** (T-0270; C-1437): the page's triangle indices are 16 bits. Its 3 MB
  limit is unchanged.
- **The vision interface ICD-06 (T-0282; C-1457 to C-1461): section 1a** gives two figures for finding the card
  and what each assumes, and a calibration is five or more cards (C-1218, three and their median, is replaced).
  Section 1 had one phrase edited by cad for the cable (T-0274); nothing optical changed.
- **The motion interface ICD-03** is not edited yet; T-0313 will change what the move command refuses.
- ADR-0016 Amendment 4 still disagrees with the drawing (M2 × 6 and a 0.25 mm feeler where the drawing, the parts
  list and the guide say M2 × 8 and 0.15 mm; T-0297), as does ICD-01 in two places (T-0297); ADR-0016 Amendment 3
  C7 says one M5 into the mast's end where the drawing has two into its slot (T-0286).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
