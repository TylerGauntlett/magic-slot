# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-22, R-20261222-0510-synth (five merges by the reviewer since 2026-12-14 and one task sent back, folded in here; no run happened between 2026-12-14 and 2026-12-22).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Bench work you can do now, nothing to buy** (section 4): B-006 Part A (the joint between two bases), B-005
   (the shelf joint), B-004 (measure real cards, about 10 minutes) and B-003 (the tolerance coupon). **No print
   file for any of them changed since 2026-12-14**; a piece already printed is still a fair test. No gate (G4, G5)
   and no lane report is waiting for you. You sent no input since the last update.
2. **The parts lists: no line added, dropped or swapped, and every total is the same** (section 3): $1,306.95
   for all needed lines, $1,454.51 for everything on the page before shipping and tax, the machine itself
   $1,251.92 for 77 priced lines with 3 decided lines still unpriced. Queued, and it will change lines: the
   screws for the cart bridge, the mount and the lift's stop (T-0285). **The design has not reached the point
   you named** ("fully integration tested and plans finalized"): gate G2 is not met and most of the fourteen
   order-point lines are open (section 3). This page will say at the top when all fourteen are met.
3. **The wall is now drawn as the units you described (T-0192, merged; C-1400 to C-1406). This is your O-5.**
   The drawn machine is a 2 × 2 starter, one 1 × 2 add-on column and the end cap, and every drawn part says
   which unit it belongs to. An automatic check now fails if the starter with the cap is not a whole wall by
   itself, if a second add-on would not fit onto the first, or if an add-on column is anything other than the
   add-on kit. An add-on column has two plain storage bins and no tray (C-1402). No part moved and no print
   file changed. Next: the demo shows a column being pushed on (T-0171, ready now) and the user guide gets
   "Adding a column" (T-0172, ready now). Not drawn yet: the small switch on the cart that meets the end cap
   (T-0305).
4. **Both kinds of micro-switch seat are drawn as the maker's datasheet reads (T-0254, merged; C-1407 to
   C-1413).** The lift's home switch sits 1.75 mm higher with its hinge at the rear; the trays press their
   switches with M2 × 8 screws (the parts list already has them). The datasheet gives no height for the lever's
   hinge, so it is drawn at 1.25 mm `[assumed]` so that a switch 0.5 mm off still works (C-1407); bench test
   B-002 sorts the real switches. The end cap's spring leaf is now 1.8 mm thick; it is in B-006 Part B, which
   needs bought parts, so nothing you could print today changed.
5. **The catalog can no longer be quietly wrong after an interrupted re-check (T-0291, merged; C-1419 to
   C-1425).** If the machine is stopped while re-checking a pocket, it now records no card as confirmed and
   marks the pockets it was using as doubted, to be re-checked. In simulation one run in 40 at the worst guess
   rates still confirms one card wrongly `[simulated]`; T-0306 closes that by letting the re-check carry on
   where it stopped. Also merged: a pocket's measured floor can no longer drift a little each job without the
   machine noticing (T-0268; C-1414).
6. **The demo page's notes are true again (T-0271, merged; C-1416 to C-1418).** The four notes that said the
   camera, lens and lights were "in the path of the retriever's head" are gone; the page now lists exactly the
   conflicts the full collision check lists (one: the lift's nut, T-0290).
7. **The cover sensors are drawn but not merged (T-0270, sent back).** The drawing was accepted in review. It
   was sent back because it makes the demo page 22.9 kB larger than the 3 MB limit set for it (the page is at
   2.96 MB today). The next worker decides between smaller shapes and a larger limit (C-1429). This is the last
   open task under your O-1. One housekeeping item: the automatic CAD build took 24 of its 25 allowed minutes
   once; T-0307 gives it room so a slow run is not read as a failure.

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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188; item 9).** Still to come: the sensor that tells the machine a cover is off (a reed switch, chosen in T-0178, **in the parts list since T-0232**; its seats are drawn on a branch and sent back for the page's size limit (T-0270, item 7); the sensor sees a lid lifted 14 mm, not 10), the lids one column wide between joint frames (T-0251), and the lids one column wide. **The demo shows each cover lifting away and going back (T-0152, merged)** |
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
   C-388 to C-392). The rack is drawn in every base (T-0167) and **the joint between bases is drawn (T-0187: pins, a snap latch, the contact seat, the rail in pieces)**; **the track motor rides the cart on the rack (T-0190, merged)**; **the 82 mm end cap with the rack's last stub is drawn (T-0191, merged)**; **the whole assembly is drawn as a starter, an add-on column and the cap, held by a check (T-0251 to T-0253 and T-0192, merged)**; next the demo shows a column joining (T-0171, ready). **A column added mid-collection and a middle column taken off and put back both run end to end in simulation (T-0229, merged).** **The machine detects the columns and uses them in simulation: firmware (T-0169), service (T-0170), the whole suite at two, three and four columns (T-0177); the count now survives every kind of controller restart (T-0235); what stands in the starter's bases is drawn (T-0183).**

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. The page is published from
`main` by the `demo` workflow. Its last run was green and published (run 50978471270 at commit 45d05fc, 2026-12-22 about 05:35 UTC), with all five merges. This run could not open the page (the session's network refuses the address).

**What changes on the page with these merges:** every part belongs to the starter, the add-on column or the
cap (T-0192); both switch seats and the cap's leaf are as the datasheet reads (T-0254); the conflict notes are
the collision check's own and the words about the wall's length, the cap and the rails come from the drawing
(T-0271).

**Where the page is behind the design:**

- **A column joining the wall is not shown** (your O-5): it is drawn as units now (T-0192, merged) and the demo
  task is ready (T-0171).
- **The camera's cable is not on the page as a part** (T-0274); the display's cable is.
- The cart plate is drawn 6 mm thick; the seller's page says 3 (T-0286). The lift's nut overlaps the tower
  (T-0290). The bridge's and mount's screws are not drawn.
- The lift's home switch on the page is still placed by the demo's own table, not by the drawing's seat, and
  is shown pressed only at home (T-0218).
- The four new base pieces have no label when clicked, and five wires name a parts-list line that is now bench
  only (T-0218). The cable loop under the cart is drawn as a straight run (demo, proposed).
- **The page is at 2.96 MB of its 3 MB limit**, so each new drawn part risks the limit until T-0270 decides it.
- The cover sensors and their magnets (T-0270, sent back), the cart's wall-end switch (T-0305), the lens polariser's holder and the light
  strips' leads (cad, proposed) are not drawn. The head's cup, fitting, switch and spring are not on it (demo,
  proposed). About half of the bought parts are still plain boxes of the right size.
- The guide pages are not beside the demo yet (T-0303), and their pictures are not drawn (demo, proposed).

**Collision check:** green with **one** listed conflict, on `[assumed]` sizes: the lift's nut against the tower
(T-0290). Wires and tubes are not checked.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked. One headline was
added: cad's "The wall as units" (T-0192), which is how the drawing meets your O-5.** No lane has finished its
tasks, so none is at "report ready for final review".
Merged since the last update: cad T-0192, T-0254; app T-0268, T-0291; demo T-0271. Sent back: cad T-0270.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 30 of 34 | Proposed. **Merged: an interrupted re-check confirms nothing (T-0291); a pocket's floor cannot creep unnoticed (T-0268).** Next: the station calibration in the service (T-0295), the cover loop built (T-0298), the manual's three questions (T-0302); then a re-check that resumes (T-0306). Look first at C-1419, C-1421, then C-1356, C-1357 | not yet |
| [bom](../lanes/bom/RECORD.md) | 15 of 18 | Proposed. Nothing merged; no order line or total changed. Next: the bridge's, mount's and stop's screws (T-0285), fewer sellers (T-0214), the cover-loop wire's lengths in the register's text (T-0284). Look first at C-1374, C-1375 | not yet |
| [cad](../lanes/cad/RECORD.md) | 34 of 38 | Proposed. **Merged: the assembly as a starter, an add-on column and the cap, held by a check (T-0192; a new headline); both switch seats as the datasheet reads (T-0254).** Sent back: the cover sensors' seats, for the page's size limit (T-0270). Next: T-0270, the camera cable as a part (T-0274), the cart's wall-end switch (T-0305), one travel height (T-0197). Look first at C-1402, C-1406, C-1407 | not yet |
| [demo](../lanes/demo/RECORD.md) | 17 of 21 | Proposed. **Merged: the page's conflict notes are the collision check's own; stale words gone (T-0271).** Next: a column joining (T-0171), labels, wire lines and the home switch from the drawing (T-0218), proof that no moving part is left out (T-0222), the guide beside the demo (T-0303). Look first at C-1416, C-1024 | not yet |
| [docs](../lanes/docs/RECORD.md) | 10 of 15 | Proposed. Nothing merged. Next: the top rail steps for the cut rail (T-0296), the setup guide's chapters 2 to 4 (T-0162), four lines other merges left (T-0301), "Adding a column" in the user guide (T-0172, ready now); then the bridge, mast and mount steps (T-0292, after T-0286). Look first at C-1315 (you cut metal by hand), C-1089, C-1092 | not yet |
| [elec](../lanes/elec/RECORD.md) | 15 of 19 | Proposed. Nothing merged. Next: its scripts run by the automatic checks (T-0283), the station's lights in the wiring document (T-0240), a wire count that does not reproduce (T-0289), how the Pi's cables are reached with the machine closed (T-0300). Look first at C-1280, C-1238 | not yet |
| [fw](../lanes/fw/RECORD.md) | 23 of 26 | Proposed. **Merged: one threshold in the move macro and one configuration for every wall size (T-0263).** Next: what review left in the calibration's write-up (T-0293), the guide release pinned in the install (T-0299), the Pi OS image run (T-0213). Look first at C-1302 | not yet |
| [mech](../lanes/mech/RECORD.md) | 24 of 30 | Proposed. Nothing merged. Next: the cart plate's thickness and the bridge's assembly order (T-0286), the hinge sweep and the shelf joint (T-0287), the lift nut's room (T-0290), the base check (T-0186), the tower standing low (T-0247); then the interface document brought to the drawn top rail and lead-in, and the switch decision's text to the drawn seats (T-0297). Look first at C-1262, C-1273 | not yet |
| [qa](../lanes/qa/RECORD.md) | 19 of 23 | Proposed. Nothing merged. Next: room for the CAD build's time limit (T-0307), the pick-rig page brought to three merges (T-0288), a supports table for every printed piece and B-006's rows, now with the cap's thinner leaf (T-0278), thresholds for the station's bench rows (T-0239) | not yet |
| [sim](../lanes/sim/RECORD.md) | 26 of 31 | Proposed. Nothing merged. Next: two move-command cases that still differ (T-0279), a test that the cart and top roller cross every rail joint (T-0304), the scratch pockets by column (T-0196), T-0130. Look first at C-1193 | not yet |
| [sys](../lanes/sys/RECORD.md) | 14 of 18 | Proposed. Nothing merged. Next: three older decisions pointed at ADR-0027 (T-0173), the architecture's cost and depth (T-0200), two amendments and the freeze plan's rows (T-0220), the trigger checker (T-0250). Look first at C-946, C-514 | not yet |
| [vision](../lanes/vision/RECORD.md) | 15 of 19 | Proposed. Nothing merged. Next: a test for the station's grid (T-0282), the interface document's section 5 made true (T-0294), a camera job that fails when it should (T-0221), a scheduled index refresh (T-0238). Look first at C-1217 | not yet |

**Gate G2 (the agents' own) is not met (C-1426).** It needs a whole-process simulation passing and the six interface
documents frozen. The collision check carries one listed conflict, not none (the lift's nut, T-0290). All six
interface documents are at Draft: the app's (ICD-04) has no open decision and waits on T-0295; the catalog's
(ICD-05) lost two of its open tasks today and waits on T-0295 and T-0298; the mechanical one (ICD-01) disagrees
with the drawing in two places (T-0297). Four conflict rows are open in the freeze plan (2, 5, 8, 18).

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-14)** (`python3 lanes/bom/build_bom.py --changes e0886dab`):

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
| OP-3 | No part is a box | by hand | not met. Drawn since the last update: the wall as a starter, an add-on column and the cap (T-0192). Not drawn on `main`: the cover-sensor seats (T-0270, sent back), the camera cable as a part (T-0274), the cart's wall-end switch (T-0305), the lens polariser's holder and the strips' leads (cad, proposed) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model |
| OP-5 | Every position stated once | not met | 28 positions are stated by both the CAD and the demo; the travel height is stated twice, 0.015 mm apart (T-0197) |
| OP-6 | The full collision check, bought parts included | not met | green with one listed conflict: the lift's nut against the tower (T-0290); not met until that list is empty |
| OP-7 | The demo shows everything you asked for | not met | one of the twenty-four tasks named in your changes' table is open: the cover sensors' seats (T-0270, sent back for the page's size limit). The wall growing by columns (O-5) is drawn (T-0192) and not yet shown as a column joining (T-0171, ready) |
| OP-8 | One priced parts list, read within 30 days | not met | 3 lines unpriced: the grommet, the rest of the PLA and PETG by mass; the cover sensor's US price is marked to re-read; sixteen Zoro prices rest on a session's read |
| OP-9 | Print files and a print plan | not met | no print plan; the scan that says which pieces need supports has run on three pieces (T-0278 runs it on all) |
| OP-10 | Firmware and Pi software at draft in the release folder | not met | the guide pages now have a published archive (T-0262), not yet pinned by the install (T-0299); the install has three edge defects left and has not run in the Pi OS image (T-0213); the catalog service has no install script (app, proposed) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | the setup guide's and manual's review defects and the fault entries are written (T-0267, merged); not written: the top rail steps as drawn (T-0296), the bridge, mast and mount steps (T-0292), the stop's setting step and a first-power check (T-0301), the setup guide's chapters 2 to 4 (T-0162) |
| OP-12 | The bench tests can start the day parts arrive | by hand | met in the recorded run; since then every bought part the two bench pages name is in the bench subset and a check holds it (T-0266, merged); the cover sensor's pass mark still says 10 mm and the home ceiling 18 mm/s where the documents now say 14 and 12 (T-0288); the photo station's rows have no thresholds yet (T-0239) |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it (Part A unchanged this run):**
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
  or belt of at least 1.5 m. Parts B (with parts from the order, and the end cap's leaf, **now 1.8 mm thick, T-0254; the page's text follows in T-0278**) and C (on the first
  build) come later. Coming to this page, not there yet: the step at a top-rail seam (T-0278).
- **B-005 — the shelf joint:** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. The files did not change since 2026-12-14 (the 4.7 mm lead-in of T-0253 is the newest change; a piece
  printed before it is still a fair test). It says whether an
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

**C-1400 to C-1429 are the newest (the reviewer's five merges and this run's four); start with C-1402 (an add-on column has no tray), C-1406 (the drawn machine stays three columns), C-1407 (the switch lever's hinge height, which no datasheet gives), C-1419 and C-1421 (an interrupted re-check confirms nothing and doubts the pockets it used), C-1429 (the demo page's size limit).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-1430** | Where the frame's channels run (T-0270) | On the seam, between the two hook tabs (0.7 mm from each tab's root); down the post's inner face | At x0 + 210 and behind the cover as `cable_runs.py` assumed (through the left tab's root; a sight line through the back) | Move two boxes in `frame_channels()`; the test follows |
| **C-1431** | The well room in `verify()` (T-0270) | Carve the tower reed's corner boss out of it, the sweep being the exact check | Narrow the room to the held card's real x span | One box; the sweep in CI holds either way |
| **C-1432** | How the wires stay in the strut's channel (T-0270) | An open 3.0 × 1.5 mm groove in the strut's underside; the wires taped in it (Kapton) where it crosses the open bins | A narrowed mouth the wires snap into, or a groove on the strut's top (wires on show) | Change one box into a profile; no other piece changes |
| **C-1433** | Which bins get the lid reed's seat (T-0270) | Every bin (one print for both levels); under a bin above, the seat and channel are empty and covered | A separate top-level bin print | A second bin variant and its lock row |
| **C-1434** | Back reed's seat in this task (T-0270) | Place the reed (drawn) and the back cover's sensing boss and seat; the printed holder is a child task | Draw the holder now as a new piece (part file, lock, register row) | None: the holder is additive |
| **C-1435** | Base channels in this task (T-0270) | Left for a child task after B-006, so Tyler's base prints stay fair | Draw them now (B-006's `bin_base` and `bin_base_board` would change) | None: additive |
| **C-1436** | End lid wire route (T-0270) | A groove 1.5 mm into the outer wall's inner face at y 4.5, every end segment's whole height (no tongue runs there) | A loose run in the corner | One box in `end_reed_cuts()` |
| **C-1437** | The page's 3 MB budget (rework) (T-0270) | Keep 3 MB; write the page's triangle indices in 16 bits (same triangles, 0.56 MB free) | Coarser seats and channels, or a larger limit in ADR-0026 | One function in `demo/build.py` and one line in the template |
| **C-1438** | How a sensing magnet is told from a holding one (rework) (T-0270) | A manifest field `closes` naming its reed | A separate part name for the same bought magnet | One field; the page and one test read it |
| **C-1439** | Where the act goes (T-0171) | First: the page now opens on the starter, grows, then files cards, some into the new column | Last, after the retrieval; the column holding filed cards would have to vanish first | One call moved in `run_session()` and the page's tests |
| **C-1440** | What the page shows where the ADR's order and the drawing disagree (T-0171) | The order that is clear in CAD, with the disagreement reported | The ADR's order, passing plastic through plastic | The poses in `demo/grow.json` |
| **C-1441** | Which growth is shown (T-0171) | Two columns to three, the wall cad draws | Three to four, with a copied column cad has not drawn in place | Waits for a four-column manifest |
| **C-1442** | How much of the new column's check is shown (T-0171) | One bare-floor touch in each of the twelve pockets | The service's full calibration as well (`STATE_MACHINE.md` section 11), several minutes of small touches | Add `cal_touch` frames |
| **C-1443** | Where the cap waits (T-0171) | Standing in front of its final place | Hidden while it is off | Two poses |
| **C-1444** | Where the camera's cable turns forward (T-0274) | Beside the camera at its socket's height, over the floor | Curled back under the board and folded on the floor: better hidden, but the contacts reach the Pi the wrong way round | One constant and the leg list; reprint bin00 |
| **C-1445** | Room for the cable's edge (T-0274) | Set the light rail's foot back 3.3 mm, floor to Z 26 | Move the camera, or a narrower fold too close to the socket | One cut in bin00 |
| **C-1446** | The floor's guide rib (T-0274) | Removed: the cable no longer lies on the floor | Keep it as a marker | One box in bin00 |
| **C-1447** | The two sharp folds (T-0274) | Allowed twice, pressed once, [assumed] until the bench tries them | Buy a ready-folded cable, or move the Pi to make room for a 4 mm roll | A register row, or the Pi's seat in base 1 |
| **C-1448** | The cable's spare 51 mm (T-0274) | A loose loop in base 1, not drawn | A shorter 150 mm cable | One register row |
| **C-1449** | What prints without support (T-0278) | A bridge up to 60 mm and a 6 mm one-sided overhang, B-006's own assumptions | Cautious limits (10 and 2 mm), which would put supports in 8 more pieces | Two numbers in the script, then `--write` |
| **C-1450** | Where the check runs (T-0278) | A step in `cad` / `build`, reading the files it just built (about 30 s) | Its own workflow, which would rebuild every part | Move two lines |
| **C-1451** | The seam saddle's leaf (T-0278) | Left bare, though it hangs 10 mm | Supported, which would fuse the spring to its recess | One line in `BARE` |
| **C-1452** | `bin_shell_io`'s tray openings, 65 mm bridges (T-0278) | Supports, since they pass the 60 mm limit | Raise the limit to 65 mm | One number |
| **C-1453** | Gauge for the leaf's twenty pushes (T-0278) | Keep the 4 mm key, 0.2 mm past the machine's own bend | A 4.2 mm stack of shims | One step in B-006 |
| **C-1454** | `GOTO_POCKET` at the photo station's two positions (T-0279) | The twin goes there, as the firmware does today | Keep the twin's refusal and list the streams as known differences until fw changes the macro | One branch in `goto_pocket` and two tests |
| **C-1455** | What the camera sees after `GOTO_POCKET 7` (T-0279) | Nothing: a picture needs `GOTO_STATION` | Let it read the card, since the cup is over the lens | One line in `visible_printing` |
| **C-1456** | Where the clock artefact is fixed (T-0279) | In the replay's macro, before the first reading | Allow 0.252 s more in `replay.py`'s tolerance, which would hide a real difference of that size | One macro |
| **C-1457** | A calibrated place that can be past the grid's span (T-0282) | More cards (five) and their mean, which leaves about 2 in 100; the difference picture finds the card in those | Widen the grid (more hash searches for every card, 0.24 s of the 0.41 s already), or drop the grid and rely on the difference | `CALIBRATION_CARDS`, `STATION_GRID` or `candidates`: one line each and an ICD-06 row |
| **C-1458** | Keep both halves although the difference alone did as well here (T-0282) | Keep the grid: it finds a card the difference cannot see, and needs nothing of the background | Difference only: 2 outlines to hash a card in place of 27 | One line in `StationCalibration.candidates`; the time is only worth it if the Pi is over TH-R4 |
| **C-1459** | One odd card among the calibration pictures (T-0282) | Refuse the calibration and ask again | Drop that card and carry on, or go back to the median | A few lines in `calibrate` |
| **C-1460** | CI's limits (T-0282) | 1.0 s mean (a Pi at three times the runner's time meets TH-R4's 3 s `[assumed]`), 0 wrong, 90 % named, place within 3.0 mm | Tighter, near today's 0.41 s: red on a slow runner | Constants in `full_index.py` and `--limit` in the workflow |
| **C-1461** | Tesseract cannot be installed in CI (T-0282) | Time the card without OCR and warn | Skip the step, or fail | A line in the workflow |
| **C-1462** | The cad build's time limit (T-0307) | 35 min, 11 over the slowest run seen | 25, relying on the faster tests; or 60 | One number in `cad.yml`. A hung run costs 10 min more before it stops |
| **C-1463** | How to make the tests faster (T-0307) | Same tests on two workers (one more pinned tool, `pytest-xdist` 3.9.0) | A second job, which adds a check name and another install; or dropping the repeated builds, which is cad's file | Delete the flags on one line |
| **C-1464** | What a run cancelled at the limit looks like (T-0307) | Still `cancelled` (blocks the merge), with a message saying no step had failed | An automatic re-run, which could hide a real hang | Delete one step |
| **C-1465** | Which of B-006's redraws goes first (T-0311 against Tyler's print) (synthesizer) | T-0311 to priority 1, and the review page tells Tyler to leave the board base until it merges | Hold T-0311 on B-006 as T-0309 is held, keeping the hand-painted supports in his first print | One priority number; if he has printed, T-0311 keeps the joint faces |
| **C-1466** | Whether the back reeds' holder counts under O-1 (OP-7 counts the ids) (synthesizer) | T-0308 named in the O-1 row: a reed with nothing holding it is not a drawn sensor; T-0310 stays out of the table, the page already shows a column joining | Leave the row at T-0270, which is done | Delete one id from the row |
| **C-1467** | G2 at this run (synthesizer) | Not ticked: six ICDs at Draft, four conflict rows open, one ACCEPTED line in the sweep | None: the criteria are not met | Nothing to reverse |

<!-- calls:previous -->
The run before: C-1400 to C-1429, in [`human/calls/CALLS.md`](calls/CALLS.md).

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

- **The cad report has a new headline, "The wall as units" (T-0192; C-1400 to C-1406):** the drawing is a 2 × 2
  starter, 1 × 2 add-on columns and the end cap, held by a check against R15. You had not ticked the report.
- **The catalog's interface ICD-05 (T-0291; C-1419 to C-1425): sections 1, 2, 3.4, 3.6, 3.9.** A new table
  `service_reverify` (a re-check not yet finished), a new reason a pocket is doubted (`reverify_stopped`), and a
  stricter rule for when a re-check may confirm a card: every card of the pocket read, the stack's order
  decisive, and the ranks not against it. **And sections 3.2 and 3.11 (T-0268; C-1414, C-1415):** a kept floor
  is held against the surface it was first set against; `pocket.column_no` is always set.
- **The app's interface ICD-04:** the list of reasons a pocket is doubted has nine entries (one added by T-0291).
- **ADR-0016 Amendment 4 now disagrees with the drawing** (not edited; T-0297): it says M2 × 6 tray screws and a
  0.25 mm feeler where the drawing, the parts list and the guide say M2 × 8 and 0.15 mm.
- The mechanical interface ICD-01 still disagrees with the drawing in two places (T-0297); ADR-0016 Amendment 3
  C7 says one M5 into the mast's end where the drawing has two into its slot (T-0286).
- **The demo page's size limit (ADR-0026 decision 6, 3 MB) is not changed**; T-0270 may propose changing it (C-1429).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
