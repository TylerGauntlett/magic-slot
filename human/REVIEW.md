# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-14, R-20261214-1504-synth (eight merges by the reviewer since the last update, folded in here; none sent back for more than a merge).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Bench work you can do now, nothing to buy** (section 4): B-006 Part A (the joint between two bases), B-005
   (the shelf joint), B-004 (measure real cards, about 10 minutes) and B-003 (the tolerance coupon). **One print
   file changed: B-005's two shelf pieces gained a small 4.7 mm lead-in under the floor's left edge (T-0253).
   Nothing B-005 measures changes; a piece already printed is still a fair test.** B-006's two bases did not
   change. No gate (G4, G5) and no lane report is waiting for you. You sent no input since the last update.
2. **The parts lists: no line added, dropped or swapped; every total is the same** (section 3): $1,306.95 for
   all needed lines, $1,454.51 for everything on the page before shipping and tax, the machine itself $1,251.92
   for 77 priced lines with 3 decided lines still unpriced. One line's wording changed (the rail bars: hand
   cutting stands, C-1375). **Two derived figures moved (T-0266):** the bench subset, the lines the two bench
   tests use, is now **50 lines, $958.91, 24 sellers** (was 41, $759.31), because nine lines the bench pages
   already named were not marked; one more column as a kit is **$62.98** (was $53.71), because a fourth column
   needs a whole second pack of magnets and its joint frame is now counted. **Queued, and it will change lines:**
   the screws for the cart bridge, the mount and now the lift's stop (T-0285). **The design has not reached the
   point you named** ("fully integration tested and plans finalized"): gate G2 is not met and most of the
   fourteen order-point lines are open (section 3). This page will say at the top when all fourteen are met.
3. **The top rail is drawn in pieces and held on the joint frames (T-0252, merged; C-1339 to C-1344). This is
   your O-3 and part of O-5.** It is cut like the track rail, 543 mm for the starter and 216 mm for each added
   column; each piece snaps onto a rib on a joint frame, one snap straddling each seam; the end cap no longer
   carries a socket. The roller at the mast's top crosses the seam at x 432 in the drawing. Whether a seam's step
   stays under 0.2 mm is `[assumed]` until B-006. The assembly guide still describes the one-piece rail (T-0296).
4. **The lift's stop is drawn (T-0253, merged; C-1389 to C-1395).** A small printed tab in a recess of the
   tower's lid, held by two M3 × 8 screws in slots (it can be set 1.5 mm down, not up), and 45° lead-ins on every
   edge the home switch's lever rides over, walked in the drawing at two, three and four columns. The lead-in at
   the far edge is 4.7 mm as drawn; the mechanical interface document still says 3.1 (T-0297 corrects it).
5. **A card on the cup is no longer let go when the machine loses its column count (T-0281, merged; C-1383 to
   C-1388).** If a cover is opened and closed while a card is carried, the machine sets the card down on a
   scratch pocket, counts the wall again and carries on. This closes the call you may have looked at (C-1229).
   Left, read from the code and not reproduced: a cover opened and **left open** in mid-carry ends the job with
   the card safely held but the wrong message (T-0298).
6. **The app's interface document has no open decision left (T-0261, merged; C-1346 to C-1360).** Two you may
   want to override: a cover opened between jobs costs only a recount, no touching of pockets (C-1356); a cover
   opened during a job makes the machine touch every pocket that holds cards (C-1357). A pasted decklist brings
   any printing of each named card. Photos of cards are kept under a space guard.
7. **The guides: built into offline pages and released (T-0262, merged), and the setup guide and user manual
   corrected (T-0267, merged; C-1377 to C-1382).** Release `guide-20261213` exists; the install does not fetch it
   yet (T-0299). The setup guide now tells you to wait one full minute before unplugging the board after a flash.
   The manual has the 450 g limit for what may stand on top, steps for a loose card, and one entry per fault the
   app can show. Open in the manual, with owners: how long "Stop now" is held (T-0302), and where you reach the
   Pi's cables with the machine closed (T-0300). Also merged: one threshold in the firmware's move macro, and one
   firmware configuration for two, three and four columns (T-0263).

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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188; item 9).** Still to come: the sensor that tells the machine a cover is off (a reed switch, chosen in T-0178, **in the parts list since T-0232**; its seats are T-0270, ready now that the sensor's model runs (T-0275, merged): it sees a lid lifted 14 mm, not 10, item 3), the lids one column wide between joint frames (T-0251), and the lids one column wide. **The demo shows each cover lifting away and going back (T-0152, merged)** |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged) |
   | O-3 | The top rail must do something; the rails must visibly connect | **Drawn and in the demo (T-0147):** a roller on a cap at the mast's top rides the top rail; both rails sit in drop-in sockets. **The track rail is now drawn in per-column pieces (T-0187);** the frames the top rail's pieces sit on are drawn (T-0251, merged); **the top rail is drawn in pieces on those frames (T-0252, merged)** |
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. The reach's motor, ball rail, bearings and pulley are real shapes (T-0168). **Every drawn bought part now names its parts-list line (T-0134, merged): 21 of 55 bought parts are real shapes, the rest are still boxes of the right size.** **The lift's screw, coupler and nut and the track's pinion are real shapes now, and the micro-switch follows its datasheet (T-0151, merged): 26 of 56 bought parts are real shapes** |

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
   C-388 to C-392). The rack is drawn in every base (T-0167) and **the joint between bases is drawn (T-0187: pins, a snap latch, the contact seat, the rail in pieces)**; **the track motor rides the cart on the rack (T-0190, merged)**; **the 82 mm end cap with the rack's last stub is drawn (T-0191, merged)**; the rest of the redraw is T-0251 to T-0253 and T-0192, then the demo shows a column joining (T-0171). **A column added mid-collection and a middle column taken off and put back both run end to end in simulation (T-0229, merged).** **The machine detects the columns and uses them in simulation: firmware (T-0169), service (T-0170), the whole suite at two, three and four columns (T-0177); the count now survives every kind of controller restart (T-0235); what stands in the starter's bases is drawn (T-0183).**

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. The page is published from
`main` by the `demo` workflow. Its last run was green and published (run 49316675277 at commit 46b6d7e, 2026-12-14 about 15:30 UTC), with all eight merges. This run could not open the page (the session's network refuses the address).

**What changes on the page with these merges:** the top rail is in pieces on the frames' ribs and the cap has no
socket (T-0252); the lift's stop is on the page, labelled (it hides with the shell), with the lead-ins (T-0253).

**Where the page is behind the design:**

- **A column joining the wall is not shown** (your O-5): the add-on column is being drawn now (T-0192, #355),
  then the demo shows it (T-0171).
- **The camera's cable is not on the page as a part** (T-0274); the display's cable is.
- Four notes say the camera, lens and strips are "in the path of the retriever's head"; the full collision check
  finds no such contact. Some words still say a 50 mm cap (both T-0271, being done now, #356).
- The cart plate is drawn 6 mm thick; the seller's page says 3 (T-0286). The lift's nut overlaps the tower
  (T-0290). The bridge's and mount's screws are not drawn.
- The home switch and the tray switches sit where the earlier reading put them, and the wall-end leaf is the old
  2.0 mm one (T-0254, ready now).
- The four new base pieces have no label when clicked, and five wires name a parts-list line that is now bench
  only (T-0218). The cable loop under the cart is drawn as a straight run (demo, proposed).
- The cover sensors and their magnets (T-0270), the wall-end switch, the lens polariser's holder and the light
  strips' leads (cad, proposed) are not drawn. The head's cup, fitting, switch and spring are not on it (demo,
  proposed). About half of the bought parts are still plain boxes of the right size.
- The guide pages are not beside the demo yet (T-0303), and their pictures are not drawn (demo, proposed).

**Collision check:** green with **one** listed conflict, on `[assumed]` sizes: the lift's nut against the tower
(T-0290). Wires and tubes are not checked.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked. No headline decision
changed in these eight merges.** No lane has finished its tasks, so none is at "report ready for final review".
Merged since the last update: cad T-0252, T-0253; app T-0261, T-0281; demo T-0262; fw T-0263; bom T-0266; docs T-0267.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 28 of 33 | Proposed. **Merged: the interface document's last decisions (T-0261); a held card is never let go for a lost count (T-0281).** Being done: no wrong settle when a re-check stops (T-0291, #357). Next: the floor reference that can creep (T-0268), the station calibration in the service (T-0295), the manual's three questions (T-0302); then the cover loop built (T-0298). Look first at C-1356, C-1357, then C-1328 | not yet |
| [bom](../lanes/bom/RECORD.md) | 15 of 18 | Proposed. **Merged: every bought part the bench pages name is in the bench subset, held by a check (T-0266).** No order line or total changed. Next: the bridge's, mount's and stop's screws (T-0285), fewer sellers (T-0214), the cover-loop wire's lengths in the register's text (T-0284). Look first at C-1374, C-1375 | not yet |
| [cad](../lanes/cad/RECORD.md) | 32 of 37 | Proposed. **Merged: the top rail in pieces on the frames' ribs (T-0252); the lift's stop and the lead-ins (T-0253).** Being done: the assembly as a starter plus one add-on column (T-0192, #355; it updates the report's headline). Next: both switches seated as their datasheet reads (T-0254), the cover sensors' seats (T-0270), the camera cable as a part (T-0274), one travel height (T-0197). Look first at C-1339, C-1341, C-1296 | not yet |
| [demo](../lanes/demo/RECORD.md) | 16 of 21 | Proposed. **Merged: the guide pages built and released (T-0262).** Being done: false notes and stale words on the page (T-0271, #356). Next: labels and wire lines (T-0218), proof that no moving part is left out (T-0222), the guide beside the demo (T-0303); then a column joining (T-0171, after T-0192). Look first at C-1024, C-849 | not yet |
| [docs](../lanes/docs/RECORD.md) | 10 of 15 | Proposed. **Merged: the setup guide's and manual's review defects, the loose-card steps and the fault entries (T-0267).** Next: the top rail steps for the cut rail (T-0296), the setup guide's chapters 2 to 4 (T-0162), four lines other merges left (T-0301); then the bridge, mast and mount steps (T-0292, after T-0286). Look first at C-1315 (you cut metal by hand), C-1089, C-1092 | not yet |
| [elec](../lanes/elec/RECORD.md) | 15 of 19 | Proposed. Nothing merged. Next: its scripts run by the automatic checks (T-0283), the station's lights in the wiring document (T-0240), a wire count that does not reproduce (T-0289), how the Pi's cables are reached with the machine closed (T-0300). Look first at C-1280, C-1238 | not yet |
| [fw](../lanes/fw/RECORD.md) | 23 of 26 | Proposed. **Merged: one threshold in the move macro and one configuration for every wall size (T-0263).** Next: what review left in the calibration's write-up (T-0293), the guide release pinned in the install (T-0299), the Pi OS image run (T-0213). Look first at C-1302 | not yet |
| [mech](../lanes/mech/RECORD.md) | 24 of 30 | Proposed. Nothing merged. Next: the cart plate's thickness and the bridge's assembly order (T-0286), the hinge sweep and the shelf joint (T-0287), the lift nut's room (T-0290), the base check (T-0186), the tower standing low (T-0247); then the interface document brought to the drawn top rail and lead-in (T-0297). Look first at C-1262, C-1273 | not yet |
| [qa](../lanes/qa/RECORD.md) | 19 of 22 | Proposed. Nothing merged. Next: the pick-rig page brought to three merges (T-0288), a supports table for every printed piece and B-006's rows, now with the top rail's seam (T-0278), thresholds for the station's bench rows (T-0239) | not yet |
| [sim](../lanes/sim/RECORD.md) | 26 of 30 | Proposed. Nothing merged. Next: two move-command cases that still differ, and the simulator's travel rule on the firmware's threshold (T-0279), the scratch pockets by column (T-0196), T-0130. Look first at C-1193 | not yet |
| [sys](../lanes/sys/RECORD.md) | 14 of 18 | Proposed. Nothing merged. Next: three older decisions pointed at ADR-0027 (T-0173), the architecture's cost and depth (T-0200), two amendments and the freeze plan's rows (T-0220), the trigger checker (T-0250). Look first at C-946, C-514 | not yet |
| [vision](../lanes/vision/RECORD.md) | 15 of 19 | Proposed. Nothing merged. Next: a test for the station's grid (T-0282), the interface document's section 5 made true (T-0294), a camera job that fails when it should (T-0221), a scheduled index refresh (T-0238). Look first at C-1217 | not yet |

**Gate G2 (the agents' own) is not met (C-1398).** It needs a whole-process simulation passing and the six interface
documents frozen. The simulation's check is green on `main`; the collision check carries one listed conflict, not
none (the lift's nut, T-0290). All six interface documents are at Draft: the app's (ICD-04) has no open decision
now and waits on T-0291 and T-0295; the mechanical one (ICD-01) disagrees with the drawing in two places
(T-0297). Four conflict rows are open in the freeze plan (2, 5, 8, 18).

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-13)** (`python3 lanes/bom/build_bom.py --changes 4785d90a`):

- **Added: none. Dropped: none. Swapped: none.** The register has 91 rows, as before.
- **Changed, wording only: S-023** (the two 1.5 m rail bars). Its text now says hand cutting was looked at again
  and stands: OpenBuilds cuts to order, but its prices for these lengths could not be read (T-0266, C-1375;
  T-0214 tries once more in a browser). Quantity and price are the same.
- **The bench subset grew from 41 to 50 lines, $759.31 to $958.91, 20 to 24 sellers.** No new part: nine lines
  the two bench pages already use were not marked (S-041, S-042, S-051, S-055, S-058, S-059, S-075, S-077,
  F-010). A check now fails if a bench page names a bought part outside the subset. This matters only if you
  choose to order the bench parts ahead of the rest.
- **One more column as a kit: $53.71 to $62.98** at this order's prices ($95.94 alone, unchanged). A fourth
  column needs 10 more magnets than the pack of 50 leaves (46 used), so the kit carries a whole second pack
  ($10.99), and its printed joint frame is now counted (C-1374).
- **Queued, and it will change lines (T-0285):** the reach motor mount, the cart bridge and the lift's stop use
  2 × M2.5 × 10 and 2 × M2.5 × 6 countersunk, 2 × M2.5 × 6 and 4 × M3 × 10 socket head, 2 × M3 × 12 countersunk
  and four nuts, 2 × M5 × 20 with two M5 T-nuts, 2 × M3 × 16 with two M3 nuts, and **new this run 2 × M3 × 8 for
  the stop**; the one M5 into the mast's end and the earlier design's screws go. Pennies each, but lines. If
  the cart plate is 3 mm and not 6, a line may change with it (T-0286).
- Queued, changing no line or total: the cover-loop wire's lengths in the register's text (T-0284).

**The design has not reached the point you named: gate G2 is not met and the order-point script finds 1 of the 14 lines met, 7 not met and 6 it leaves to a person or to the hand-started job.**

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,306.95 | $1,306.95, all in O-003 |
| Only if you do not own one | $5.86 | $5.86 |
| Optional lines | $141.70 | $141.70 |
| Everything on the page | $1,454.51 | $1,454.51 before shipping (about $290 `[assumed: $10 a paid parcel]`, 31 sellers, 2 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,251.92 for 77 lines | $1,251.92 for 77 lines; 3 decided lines unpriced, so not yet a total |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 41 lines, $759.31 | **50 lines, $958.91, 24 sellers** |
| One more column, as a kit | $53.71 at this order's prices; $95.94 alone | **$62.98**; $95.94 alone |

**How sure the prices are.** No price was re-read for the order's totals this run; T-0266 verified on the maker's
page that the camera (S-002) ships with its 200 mm cable. Prices were read on the sellers' pages between
2026-12-04 and 2026-12-13. The oldest read passes 30 days on 2027-01-03; from then every line older than 30 days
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
| OP-3 | No part is a box | by hand | not met. Drawn since the last update: the top rail's pieces (T-0252) and the lift's stop (T-0253). Not drawn: the add-on column (T-0192, being done), the camera cable as a part (T-0274), the cover-sensor seats (T-0270), the wall-end switch, the lens polariser's holder and the strips' leads (cad, proposed) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model |
| OP-5 | Every position stated once | not met | 28 positions are stated by both the CAD and the demo; the travel height is stated twice, 0.015 mm apart (T-0197) |
| OP-6 | The full collision check, bought parts included | not met | green with one listed conflict: the lift's nut against the tower (T-0290); not met until that list is empty |
| OP-7 | The demo shows everything you asked for | not met | one of the twenty-four tasks named in your changes' table is open: the cover sensors' seats (T-0270, ready). The wall growing by columns (O-5) is not shown (T-0192, then T-0171) |
| OP-8 | One priced parts list, read within 30 days | not met | 3 lines unpriced: the grommet, the rest of the PLA and PETG by mass; the cover sensor's US price is marked to re-read; sixteen Zoro prices rest on a session's read |
| OP-9 | Print files and a print plan | not met | no print plan; the scan that says which pieces need supports has run on three pieces (T-0278 runs it on all) |
| OP-10 | Firmware and Pi software at draft in the release folder | not met | the guide pages now have a published archive (T-0262), not yet pinned by the install (T-0299); the install has three edge defects left and has not run in the Pi OS image (T-0213); the catalog service has no install script (app, proposed) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | the setup guide's and manual's review defects and the fault entries are written (T-0267, merged); not written: the top rail steps as drawn (T-0296), the bridge, mast and mount steps (T-0292), the stop's setting step and a first-power check (T-0301), the setup guide's chapters 2 to 4 (T-0162) |
| OP-12 | The bench tests can start the day parts arrive | by hand | met in the recorded run; since then every bought part the two bench pages name is in the bench subset and a check holds it (T-0266, merged); the cover sensor's pass mark still says 10 mm and the home ceiling 18 mm/s where the documents now say 14 and 12 (T-0288); the photo station's rows have no thresholds yet (T-0239) |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it (unchanged this run):**
  `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2), nothing bought: print one `bin_base_board` and
  one `bin_base` (the machine's columns 1 and 2; each 228 × 247 × 72 mm, stock 0.20 mm PLA, no brim; up to about
  1 kg for the pair if printed solid and 11 to 19 hours a base `[assumed]`, not sliced; both are kept if they pass). **The
  board base needs supports under its deck and the two notch tops, painted by hand as the page says
  (tree(manual), three named faces); the plain base needs none.** To reach the deck's underside in the slicer,
  use the section view or look in through the trough at the back. Join them and read, with
  calipers over two filament rods: the leaf's height, the gap
  between the bases (pass at 0.30 mm or less), the tooth spacing across the seam (±0.10 mm), the step across the
  seam (0.20 mm or less) and 20 latch cycles `[pass marks computed from assumed]`; about 2 hours. You need
  calipers with a depth rod, a 2 mm hex key, a sheet of paper, a book or block at least 15 mm thick and a strap
  or belt of at least 1.5 m. Parts B (with parts from the order, and the end cap's leaf) and C (on the first
  build) come later. Coming to this page, not there yet: the step at a top-rail seam (T-0278).
- **B-005 — the shelf joint:** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. **Both pieces' files changed this run (a 4.7 mm lead-in under the floor's left edge,
  35 mm³, T-0253); take the newest files. A piece already printed is still a fair test.** It says whether an
  upper bin stays level as it fills, before six bins are printed.
  The print files come from the `cad` workflow's `print-files` artifact.
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print about 1.3–2 h, then measure): `human/bench/B-003-tolerance-coupon.md`.
  Gives the real clearances for every printed fit.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

After you order: **B-001** (recognition; its stand is drawn, three prints; print it from the current files;
Part C measures recognition with the screen running) and **B-002** (pick rig, both stages; stage 2 sorts the ten
micro-switches, runs the home switch's lever along a strip about 1,200 times and tries each cover sensor with
its magnet). Neither page has a verdict. Stage 1 also needs five small printed parts (T-0060) and assumes a
soldering iron, a multimeter, a phone charger and a spare USB cable.

Proposed and not yet written into a page: timing recognition on the Pi through a station calibration taken on the bench (T-0239, from T-0237); a row in B-001 that the camera's flat cable takes its fold and its turn
through the slot without creasing (from T-0269); lifting each real cover 14 mm on the first build (from T-0234, T-0275);
the lift's stop at home read from a mark, and the install script run with the board plugged in (T-0161); a magnet
pair on a kitchen scale (T-0153); whether 5.2 mm keyboard keys are usable on the screen (T-0150); how far a held
card tilts on the cup (T-0160); three more shapes for B-003's coupon (T-0165).

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-1339 to C-1399 are the newest (the reviewer's eight merges and this run's four); start with C-1356 and C-1357 (what the machine does when a cover is opened without being asked: between jobs only a recount, during a job every pocket with cards is touched), C-1375 (you still cut the rails by hand), C-1374 (a fourth column carries a whole second pack of magnets), C-1341 (one snap straddles each top-rail seam) and C-1397 (a new mech task although mech has five ready). Before those: C-1315, C-1296, C-1302, C-1328.**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-1400** | How the manifest says "starter plus add-on" (T-0192) | A new field `unit` beside `module`, and a `wall.units` block; `module` (what comes off together for service, which the page's exploded view reads) is untouched | Replace `module`, or nest instances under units (schema 2) | One field and one block; the page and the sweep do not read it yet |
| **C-1401** | Whose the joint frame is (T-0192) | The frame at a column's right edge belongs to that column: the starter has the frames at x 216 and 432, the add-on brings its own, which then stands against the cap (ADR-0027 section 3 step 4) | The frame belongs to the joint, so an add-on brings the frame on its left | One line in `_unit()`; the kit's count stays 1 |
| **C-1402** | Whether an add-on column has a tray (T-0192) | No: two plain storage bins. The three trays are the input/output bin's, once, in the starter | A tray bin per column | A new bin variant and a base with switches and wiring in the add-on: against R15 |
| **C-1403** | How the starter alone is proven (T-0192) | In the three-column build: the cap's solids moved 216 mm left against the starter's, and the add-on moved right against itself. About 3 s more per build [measured: 75.6 s before, 78.7 s after, one local run each] | Build a second, two-column assembly | See the proposed cad task; the check here stays valid |
| **C-1404** | How far a unit may reach into the next (T-0192) | 12 mm to the right (the seam tongue), nothing to the left, the cap nothing either way | A per-part allowance | One constant in `unit_errors()` |
| **C-1405** | Where the seam-crossing test lives (T-0192) | In `cad/tests`, from cad's own envelopes; the sweep's count measured once and written here; the test inside the sweep proposed to `sim` | Edit `simulation/blueprint/test_collide.py` in this pull request (sim's file) or import `collide.py` from a cad test | None: the sim task adds it |
| **C-1406** | The MVP stays the drawn three columns (T-0192) | `P.BLOCKS_WIDE` is still 3: the blueprint shows starter plus one | Draw the starter alone as the default machine | A twin parameter, with sim, fw and the service |
| **C-1407** | The D2F lever's hinge height (no page gives it) (T-0254) | 1.25 mm over the case's lever face: the lowest from which a hinge 0.5 mm off still seats | mech's 0.7 to 1.0: consistent with the lever, but a hinge 0.5 mm lower breaks the tray seat there | One constant in `d2f.py` and `section_check.py`; the lever moves, no printed part does |
| **C-1408** | The hinge's place in (T-0254) | Derived (1.162) so a straight 12.8 mm lever reaches A at OP | A round 1.2, the lever then 0.04 mm off A | One line |
| **C-1409** | The tray lever at rest (T-0254) | Drawn at the page's free angle (A 8.0 over the datum, `FREE_TIP` [assumed]), never on the plug | Drawn at FP max. (A 10.0), 1.05 mm off the plug, the worst switch | Change `a_rest` in `seated_switch()` |
| **C-1410** | The tray seat's design values (T-0254) | T-0182's placement kept as `PRESS_AT` 8.3, `LUG_ROOM` 3.5, `BOSS_END` 0.03 | Re-derive them from the read lever (the nose, plug hole and boss would move: a reprint of the tray, plug and bin) | A reprint of the input/output bin, plug and trays |
| **C-1411** | The boss's end (T-0254) | Rounded to y 0.03 (was 0.028 from T-0182's lever) | Keep the derived 0.0278 | None: 2 µm |
| **C-1412** | The Z home cradle's floor (T-0254) | Left at b + 4.05, 1.15 mm under the read lugs at the lowest setting | Raise it with the case (mech's "may rise"): 0.3 mm under the case, the lugs into the floor | Re-raise the floor; a reprint of the root block |
| **C-1413** | The Z home switch on the page (T-0254) | Drawn by cad (`z_home_switch()`) and checked there; the page's placement left to demo, with a task proposed | Edit `demo/components.json` here (another lane's file; it also needs a new kind of `moved_by`) | The demo task |
| **C-1414** | How the floor's reference stops creeping (T-0268) | A new column `floor_top_z` (the land the floor was set against) compared in rule 2; `top_z` stays "as last touched" | Leave `top_z` unwritten while the floor is held, so `top_z` itself is the reference | One column and four lines in `floor_from`/`_keep`; the alternative loses the latest land, which partial jobs' level heights read |
| **C-1415** | `pocket.column_no` (T-0268) | `NOT NULL` in ICD-05; `wall.fill_columns` kept for catalogs from before T-0268 | Drop `fill_columns` too | Delete one function and its call; no data depends on it |
| **C-1416** | How the page's "conflicts in cad" are found (T-0271) | Copy the collision sweep's `ACCEPTED` table (read with `ast`, no import of the sweep) and drop cad_sync's coarse hull sweep | Keep a coarse sweep and filter it through a run of the full sweep inside `cad_sync.py` (minutes per run, a second statement of the same check) | One function in `demo/cad_sync.py`; the page reads the same list |
| **C-1417** | Where the twin's 50 mm end cap still appears (T-0271) | Kept, under names that say it is the twin's (`endcap_twin`, `frame.assumes` with `assumes_from`); the page's text takes the cap from cad | Drop the twin's figure from the page data entirely | A key in `geometry()`; no picture changes |
| **C-1418** | Rail entries in `components.json` (T-0271) | Describe the starter's 543 mm piece (the instance they point at) and name the add-on pieces in the text; the add-on pieces stay drawn from the manifest only | Add an inventory entry per add-on piece | One entry per add-on in `components.json`; BOM unaffected (same bar S-023) |
| **C-1419** | A stopped re-verify's cards (T-0291) | Settle none; doubt the hold and spare that hold a card (`reverify_stopped`), so they get their own re-verify | Resume the stopped job onto its own hold with its readings kept (proposed); or trust the card-by-card placement (wrong rows left unmarked, as before) | `_close_stopped_reverify` and one row in ICD-05 3.6 |
| **C-1420** | A new cause rather than an old one (T-0291) | `reverify_stopped` | Reuse `fault` (its meaning is a recovery touch that disagrees, which this is not) | One word in ICD-05's CHECK, ICD-04's list, the app's sentences |
| **C-1421** | When the stack's order and the ranks disagree (T-0291) | Settle nothing: a crossed pair and a swapped pair read the same | Let the stack win (T-0280: right for crossed partners, wrong for a swapped pair); let the ranks win (the reverse) | One condition in `Machine._decided` |
| **C-1422** | A card of the pocket not read (T-0291) | The stack's order is no evidence for a settle | Count places from the bottom as well (helps a card taken from the top, not from the middle) | One condition in `_decided` |
| **C-1423** | Rows shown after a swapped pair is not settled (T-0291) | Accepted: the placement still follows the stack, so each place shows the other card's best guess first; both printings are in the review queue | Place by the ranks when nothing settles (changes the crossed-partner case the other way) | The cost order in `_rematch` |
| **C-1424** | Missing cards in the floor match (T-0291) | Every missing card a reading could be takes part | Only those the readings took card by card (T-0280) | One query in `_rematch` |
| **C-1425** | The soak's planner stand-in (T-0291) | May re-verify onto any empty, trusted storage pocket after the scratch and reserve pockets | Only the five (then stopped jobs use them up and suspect pockets are left over) | `empties` in `test_pickplace.soak` |
| **C-1426** | G2 after six merges (R-20261222-0510-synth) (synthesizer) | Not ticked: all six ICDs are Draft, four freeze-plan rows are open (2, 5, 8, 18) and the sweep still carries one ACCEPTED line (T-0290) | Tick G2 on the green sim e2e alone | None: the gate is ticked the run its criteria hold |
| **C-1427** | Which of T-0291's three open proposals becomes a task (synthesizer) | One: resume a stopped re-verify onto its own hold (T-0306, app, after T-0298); the name_only row and the planner's empty pockets stay proposals so app holds at four | Create all three now | Low: each is a task file away |
| **C-1428** | Who raises the cad build's 25 min limit after a 24 min run (synthesizer) | qa, as T-0307 at priority 1 (cad already has four ready and qa owns checks that fail when they should) | A cad task, or the synthesizer editing the workflow itself | Low: one line in cad.yml |
| **C-1429** | The demo page's 3 MB budget with main at 2.96 MB (synthesizer) | T-0270's rework decides it (raised to priority 1); no separate demo or sys task and no ADR-0026 amendment by the synthesizer | Amend ADR-0026 decision 6 now to a larger budget | Low: T-0270's worker may still amend it |

<!-- calls:previous -->
The run before: C-1295 to C-1399, in [`human/calls/CALLS.md`](calls/CALLS.md).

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

- **ADR-0029 (new, at your direction, 2026-12-13):** the token budget: review is its own role, the synthesizer
  folds its notes in, bookkeeping is scripted. `CLAUDE.md` and `meta/PROTOCOL.md` follow it.
- **The app's interface ICD-04 (T-0261; C-1346 to C-1360, and T-0281):** decklist parsing (2e), how long photos
  are kept (2f), the calibration's names and how a stop reaches the app, `covers.closed`; the calibrate row.
  No open decision left. The cover loop is written as section 12 of the service's state machine and not built (T-0298).
- **The motion interface ICD-03, sections 1 and 4 (T-0263):** one threshold for a move; no command, refusal or
  limit changed. Left before it can be frozen: T-0293.
- **The mechanical interface ICD-01 now disagrees with the drawing in two places** (not edited; T-0297): the Z
  home line's far-edge lead-in (3.1 written, 4.7 drawn) and the top rail (one piece in two sockets written; cut
  per column on the frames' ribs drawn, as ADR-0027 decided).
- No lane report's headline changed. ADR-0016 Amendment 3 C7 says one M5 into the mast's end; the drawing has
  two into its slot (T-0286).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
