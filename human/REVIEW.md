# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-13, R-20261213-1623-synth (six merges, three of them after review corrected them on the branch; none sent back).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Bench work you can do now, nothing to buy** (section 4), unchanged this run: B-006 Part A (the joint between
   two bases), B-005 (the shelf joint), B-004 (measure real cards, about 10 minutes) and B-003 (the tolerance
   coupon). No print file of any of them changed this run. No gate (G4, G5) and no lane report is waiting for you.
2. **The parts lists did not change this run** (section 3): **no line added, dropped or swapped; every total is the
   same** ($1,306.95 for all needed lines; $1,454.51 for everything on the page before shipping and tax; the
   machine itself $1,251.92 for 77 priced lines, 3 decided lines still unpriced). The page's list of **tools you
   must own** grew, because the assembly guide now says what it really asks of you (item 4). **Queued, and it
   will change lines:** the cart bridge and reach motor mount as now drawn use a few more small screws (item 3;
   T-0285). **The design has not reached the point you named** ("fully integration tested and plans finalized"):
   gate G2 is not met and most of the fourteen order-point lines are open (section 3). This page will say at the
   top when all fourteen are met.
3. **The cart bridge and the reach motor's mount are drawn (T-0248, merged; C-1295 to C-1301).** The bridge is
   one print, 123 × 62 × 72 mm, that grips the bought cart plate, stands the mast in a foot and carries the lift
   motor on a shelf; the mount is a small plate with a flange screwed to the side of the beam's root. The old
   bracket under the mast is gone from the demo, and the six places where the lift's parts passed through it at
   the lowest pick are gone with it. Three things differ from the written decision and are yours to override:
   the mast is held by **two M5 screws into T-nuts in its front slot**, not one screw into its end (C-1296); the
   bridge's rib is notched over two motor screws (C-1295); the track motor's mount sits on a lug (C-1297).
   **One open question matters for the order:** the bought cart plate is 3 mm thick on the seller's page and
   drawn 6 mm; the bridge's grip is drawn for 6. mech settles it next (T-0286) and the bench page will have you
   measure the plate before drilling (T-0288). The lift's nut still overlaps the tower by about 1 mm on assumed
   sizes; that has its own task now (T-0290).
4. **The assembly guide now says you cut metal by hand (T-0257, merged; C-1309 to C-1315). This changes the docs
   report's headline decision 3** from "the builder never cuts metal" to hand cuts: the rails (543 and 216 mm),
   the mast (236 mm) and the lift screw (182 mm `[assumed]`), with a fine-tooth hacksaw and a mitre box, then a
   file. It also asks for a 3.2 mm drill bit and a countersink (two holes through the cart plate), tin snips, a
   2.5 mm hex key, a 0.15 mm feeler gauge (was 0.25) and a heat gun for the heat-shrink. The alternative is
   buying the pieces cut to length (bom prices that in T-0266). Review corrected two things before merging: the
   guide said the machine is 247 mm deep with the screen's frame "a little proud"; **as drawn it is 271 mm front
   to back** (the bins 247, the screen's frame 21 mm in front of them at the tower, the joint frames 3 mm
   behind). And its parts table now lists the bridge and mount as drawn.
5. **Wrongly settled cards: down from about 1.15 a run to about 0.03, not yet zero (T-0280, merged partly met;
   C-1327 to C-1335).** When the machine re-checks a doubted pocket it now matches all of that pocket's readings
   to its cards at once, and settles a card only when the evidence decides it. In the long simulated run with
   half of recognition's best guesses made wrong, no card was settled as the wrong printing in 20 runs; review
   ran 40 and found one. The cause is known: a re-check interrupted by a jam or a power cut still settles the
   one card it was carrying the old way. The service's documents said that could not happen; review corrected
   them before merging, and the fix is the next app task (T-0291, top priority after the task now in review).
   This is simulation with assumed error rates, not a measurement of the camera.
6. **The install script's three review defects are closed (T-0256, merged; C-1302 to C-1308).** One you might
   notice: running the install again over card data newer than the pinned release **keeps the newer data** and
   says so; `CARD_CATALOG_INDEX=pinned` forces the pin (C-1302). Review reproduced one edge left over: with a
   full disk the offline route can install a truncated index and report success; the next run repairs it (T-0213).
7. **Two interface documents now describe what is built.** The motion document's calibration section is the
   calibration the simulator runs and the real firmware replays (T-0260, merged after review corrected two
   sentences; C-1321 to C-1326). It states a limit plainly: with every joint between columns at the full 0.45 mm
   tolerance, calibration stops on about half of simulated three-column walls and three quarters of four-column
   ones `[computed from assumed]`; B-006's measured joints decide whether that is real. The vision document says
   where the card data and guide pages live on the Pi and how they arrive (T-0258, merged; C-1316 to C-1320).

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
   | O-3 | The top rail must do something; the rails must visibly connect | **Drawn and in the demo (T-0147):** a roller on a cap at the mast's top rides the top rail; both rails sit in drop-in sockets. **The track rail is now drawn in per-column pieces (T-0187);** the frames the top rail's pieces sit on are drawn (T-0251, merged); the top rail in pieces follows (T-0252, ready) |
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
`main` by the `demo` workflow. Its last run was green and published (run 49125859586 at commit fd154b0, 2026-12-13 about 15:33 UTC, after all six of this run's merges). This run could not open the page (the session's network refuses the address).

**What changes on the page with this run's merges:** the cart bridge and the reach motor's mount appear as the
parts they are, in place of the old bracket and a box (T-0248); still 150 instances. Nothing else drawn moved.

**Where the page is behind the design:**

- **The camera's cable is not on the page as a part** (T-0274); the display's cable is.
- The page lists four notes saying the camera, lens and strips are "in the path of the retriever's head"; the
  full collision check finds no such contact (T-0271). Some of the page's words still say a 50 mm cap (T-0271).
  The cap keeps a top-rail socket (T-0252).
- The top rail is still one piece (T-0252, being drawn now). The cart plate is drawn 6 mm thick; the seller's page says 3 (T-0286).
  The lift's nut overlaps the tower (T-0290). The bridge's and mount's screws are not drawn.
- The lift's stop tab is not drawn, nor the chamfers its switch lever rides over (T-0253); the home switch and the
  tray switches sit where the earlier reading put them, and the wall-end leaf is the old 2.0 mm one (T-0254).
- The four new base pieces have no label when clicked, and five wires name a parts-list line that is now bench
  only (T-0218). The cable loop under the cart is drawn as a straight run (demo, proposed).
- The cover sensors and their magnets (T-0270), the wall-end switch, the lens polariser's holder
  and the light strips' leads (cad, proposed) are not drawn.
- The head's cup, fitting, switch and spring are not on it (demo, proposed). About half of the bought parts are
  still plain boxes of the right size.

**Collision check:** green with **one** listed conflict, on `[assumed]` sizes: the lift's nut against the tower
(T-0290). No other contact in 5,685 moves. Wires and tubes are not checked.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No lane has finished
its tasks, so none is at "report ready for final review". **One headline decision changed this run: the docs report's decision 3, "the builder never cuts metal", is now
hand cuts with a hacksaw and mitre box (T-0257; section 0 item 4; C-1315).** The report was not ticked, so nothing
was unticked. Merged this run: cad T-0248; fw T-0256 and T-0260; docs T-0257; vision T-0258; app T-0280. The
"Tasks done" and "Next" cells below are as of the run before; `BOARD.md` has the live counts.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 25 of 29 | Proposed. **Merged this run, both with defects review found: an exact reading prefers an exact card (T-0241); the column count is read before every move beyond the starter (T-0242).** Next, first: wrong settles left in the long simulated run and the document that denies them (T-0280); the calibration job's count and the card let go when a cover is opened (T-0281). Then the floor reference that can creep (T-0268) and what the interface leaves open before its freeze (T-0261). Proposed, not yet a task: the service taking and storing the camera's station calibration. Look first at C-1229 (a card on the cup and no count: the service lets go), C-1227, C-1222, then C-1169, C-1166 | not yet |
| [bom](../lanes/bom/RECORD.md) | 14 of 18 | Proposed. Nothing merged; no line changed. Machine total $1,251.92 for 77 lines with 3 unpriced; 31 sellers. Next: the reach mount's and bridge's screws in place of the old set (T-0285, new), what four reviews left, now with the joint frames in the printed set (T-0266), fewer sellers (T-0214), the cover-loop wire's lengths in the register's text (T-0284) | not yet |
| [cad](../lanes/cad/RECORD.md) | 29 of 37 | Proposed. **Merged this run: the joint frames, with one-column lids and back covers between them (T-0251).** Ready now: the top rail in pieces (T-0252), the lift's stop tab (T-0253), the cart bridge and reach motor mount as mech decided them (T-0248), the cover sensors' seats and wire channels (T-0270), the camera cable as a drawn part (T-0274), one travel height (T-0197). Waiting: T-0254 (on T-0253), the add-on column (T-0192, on T-0252). Look first at C-1268 and C-1270 | not yet |
| [demo](../lanes/demo/RECORD.md) | 15 of 20 | Proposed. **Merged earlier: the covers coming off (T-0152).** Next: stale words, labels and wire lines (T-0218), proof that no moving part is left out (T-0222), the guide pages built and published (T-0262). Look first at C-1024 (one cover at a time), then C-849, C-710 | not yet |
| [docs](../lanes/docs/RECORD.md) | 8 of 12 | Proposed. **Merged earlier: the setup guide's and the user manual's first chapters (T-0207); old pocket numbers swept from the live documents and held out by a check (T-0227).** Next: what review left in the assembly guide, now with the cutting steps and tools (T-0257), what review left in the other two and the fault entries (T-0267), the setup guide's chapters 2 to 4 (T-0162). Look first at C-1089 (one microSD card for the board and the Pi), C-1092 (the hard stop is the 24 V plug), C-1094, then C-986, C-559 | not yet |
| [elec](../lanes/elec/RECORD.md) | 15 of 18 | Proposed. **Merged this run: the camera's own 200 mm cable reaches along the drawn route (165 to 182 mm, limit 190) and the cover loop's wire channels are sized (T-0272).** Next: the cable and reach scripts run by the automatic checks and what the 14 mm rests on (T-0283), the station's lights in the wiring document (T-0240), a wire count that does not reproduce (T-0289, new). Look first at C-1280, C-1238 | not yet |
| [fw](../lanes/fw/RECORD.md) | 20 of 24 | Proposed. **Merged this run: the home speed ceiling restated as 12 mm/s with mech's figures, the motor currents held to the wiring document by a check, and the wall count's time stated as 18 / 49 / 80 s (T-0249).** Next: the install's three review defects (T-0256), the calibration written up as it runs (T-0260, ready now), one threshold in the move macro (T-0263), the Pi OS image run (T-0213) | not yet |
| [mech](../lanes/mech/RECORD.md) | 24 of 28 | Proposed. **Merged this run: the reach motor mount and cart bridge in detail (T-0246); the home switch's ride and a thinner wall-end leaf (T-0255).** No headline changed. Next: what review left in the mount (T-0286, new) and in the ride, plus the shelf joint with the frames' slots (T-0287, new), the tower standing low and the 0.45 kg in mech's files (T-0247), the base check against the drawn bases (T-0186). Look first at C-1262, C-1273 | not yet |
| [qa](../lanes/qa/RECORD.md) | 19 of 22 | Proposed. **Merged this run: the pick-rig page names the parts-list lines that now exist (T-0277).** Next: that page brought to the 14 mm cover lift, the 12 mm/s home ceiling and a check of the cart plate before drilling (T-0288, new), a supports table for every printed piece and B-006's leaf steps (T-0278), thresholds for the station's bench rows (T-0239) | not yet |
| [sim](../lanes/sim/RECORD.md) | 26 of 29 | Proposed. **Merged this run: simulator and firmware give the same refusal, word for word, to two commands sent before the wall is counted (T-0264).** Next: two move-command cases that still differ (T-0279), the scratch pockets by column (T-0196), T-0130. Look first at C-1193 (the simulator's explanatory texts dropped to match the firmware), C-1194, then C-1139, C-1145 | not yet |
| [sys](../lanes/sys/RECORD.md) | 14 of 18 | Proposed. Merged earlier: every check's trigger audited and held by a new check (T-0199). Next: what review got past that check and which checks are required (T-0250); the architecture's cost figure (about $710) is behind the parts list's $893.76 (T-0200). Look first at C-946, C-514 | not yet |
| [vision](../lanes/vision/RECORD.md) | 14 of 18 | Proposed. **Merged this run: the recognition code finds the card in the station's picture from a stored calibration; 39 of 40 confident and none wrong against the full index, 0.41 s a card on the check's computer (T-0237).** Next: a test for the half of the method no test holds, and a check that fails when it should (T-0282, new); the index's delivery written into the interface (T-0258); a scheduled index refresh (T-0238); a camera job that fails when it should (T-0221). Look first at C-1217 (with no calibration the code falls back to the old way), C-1218, C-1216, then C-875, C-699 | not yet |

**Gate G2 (the agents' own) is not met (C-1338).** It needs a whole-process simulation passing and the six interface
documents frozen. The simulation's check is green on `main`; the collision check carries one listed conflict, not
none (the lift's nut, T-0290). All six interface documents are at Draft; three were edited
this run to match what is built (ICD-03 motion, ICD-05 catalog, ICD-06 vision; section 6), and each has one
follow-up before it can be frozen (T-0293, T-0291, T-0294). Four
conflict rows are open in the freeze plan (2, 5, 8, 18).

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last run (earlier on 2026-12-13)** (`python3 lanes/bom/build_bom.py --changes 1dea2804`):

- **Added: none. Dropped: none. Swapped: none. Changed: none.** The script prints "no change".
- The register has 91 rows and the order page 88 lines at 31 sellers, as before.
- **The page's "Tools the assembly guide asks for" list changed** (it is read from the guide; none is an order
  line): added a fine-tooth hacksaw and mitre box, a 3.2 mm drill bit and 90° countersink, a flat file, tin
  snips, and the M5 × 0.8 hand tap (already line S-075); the hex keys gain 2.5 mm; the feeler gauges are 0.15,
  0.9 and 1.0 mm (0.15 was 0.25); the soldering line gains a heat gun; the ruler gains a fine marker (T-0257).
- **Queued, and it will change lines:** the reach motor mount and cart bridge use 2 × M2.5 × 10 and 2 × M2.5 × 6
  countersunk, 2 × M2.5 × 6 and 4 × M3 × 10 socket head, 2 × M3 × 12 countersunk and four nuts, in place of the
  earlier design's four countersunk M2.5 and two M3 with nuts; **as drawn this run they add 2 × M5 × 20 with two
  M5 T-nuts and 2 × M3 × 16 with two M3 nuts, and the one M5 into the mast's end goes** (T-0285; pennies each,
  but lines). If the cart plate is 3 mm and not 6, a line may change with it (T-0286).
- Queued, changing no line or total: the cover-loop wire's lengths in the register's text (T-0284); the joint
  frames and first-column covers in the printed set (T-0266).

**The design has not reached the point you named: gate G2 is not met and the order-point script finds 1 of the 14 lines met, 7 not met and 6 it leaves to a person or to the hand-started job.**

| Total | Last run | Now |
| --- | --- | --- |
| All needed lines | $1,306.95 | $1,306.95, all in O-003 |
| Only if you do not own one | $5.86 | $5.86 |
| Optional lines | $141.70 | $141.70 |
| Everything on the page | $1,454.51 | $1,454.51 before shipping (about $290 `[assumed: $10 a paid parcel]`, 31 sellers, 2 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,251.92 for 77 lines | $1,251.92 for 77 lines; 3 decided lines unpriced, so not yet a total |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 41 lines, $759.31 | 41 lines, $759.31, 20 sellers; the cover sensors and three more lines the pick-rig page names are still outside it (T-0266) |
| One more column, as a kit | $53.71 at this order's prices; $95.94 alone | $53.71; $95.94 alone; magnet share understated and the joint frame not counted (T-0266) |

**How sure the prices are.** The grey spool's price and "In Stock" were read on U.S. Plastic's page on
2026-12-11 by the worker and again on 2026-12-13 by review, the same both times ($21.94; $20.84 each for five or
more). Its named substitute, a Creality matte grey at Zoro for $31.69, was not re-read by review. The grey spool
costs $9.75 less than the substitute but adds a parcel (about $10 `[assumed]`), so the landed cost is about level
(C-1187; bom weighs it when it cuts down sellers, T-0214). The reed sensor's US price is still the read of
2026-12-10 and is listed under "Re-read before ordering". Sixteen Zoro prices rest on a session's read. The
wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974). The automatic price reader has no entry
for the grey spool's page yet (T-0266).

**Announced and not yet in the lists:** a second pack of magnets if a fourth column is built ($10.99, T-0266);
a 0.15 mm feeler gauge among the tools you own (T-0266); the 82 mm end cap adds about 103 cm³ of filament, the
track motor's printed mount and the joint frames a little more (T-0191, T-0190, T-0251: three frames and the
first column's wider covers at three columns, T-0266); three `bin_plug` prints are not in the print count (cad,
proposed). The screws of section 0 item 4 (T-0285). **No longer camera cable:** the camera's own 200 mm cable reaches
(T-0272: 165 to 182 mm against a 190 mm limit `[calculated on assumed routing]`). Tools the
guides ask you to own, not lines: a multimeter, feeler gauges, a hacksaw, a mitre box, a file and snips (T-0257).

No price was re-read this run (nor the run before). Prices were read on the sellers' pages between 2026-12-04 and 2026-12-13. The oldest read passes 30 days on
2027-01-03; from then every line older than 30 days is re-read before ordering.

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
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | met at commit bb880b3 in the recorded run (T-0225); the hand-started job has not been run since. It is run again at the commit that is declared |
| OP-3 | No part is a box | by hand | not met. Not drawn: the camera cable as a part (T-0274), the top rail pieces (T-0252; the joint frames and one-column lids are drawn, T-0251), the stop tab (T-0253), the add-on column (T-0192), the cart bridge and reach motor mount (T-0248, ready now), the cover-sensor seats (T-0270), the wall-end switch, the lens polariser's holder and the strips' leads (cad, proposed) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model |
| OP-5 | Every position stated once | not met | 28 positions are stated by both the CAD and the demo; the travel height is stated twice, 0.015 mm apart (T-0197) |
| OP-6 | The full collision check, bought parts included | not met | the check is green with one listed conflict: the lift's nut against the tower (T-0290); not met until that list is empty |
| OP-7 | The demo shows everything you asked for | not met | two of the twenty-four tasks named in your changes' table are open: the top rail's pieces (T-0252, ready now; the joint frames, T-0251, merged this run) and the cover sensors' seats (T-0270, ready). The wall growing by columns (O-5) is not shown |
| OP-8 | One priced parts list, read within 30 days | not met | 3 lines unpriced: the grommet, the rest of the PLA and PETG by mass; the cover sensor's US price is marked to re-read; sixteen Zoro prices rest on a session's read |
| OP-9 | Print files and a print plan | not met | no print plan. New this run: a scan that says which pieces need supports, run on three pieces so far (T-0278 runs it on all) |
| OP-10 | Firmware and Pi software at draft in the release folder | not met | the firmware's install passes on a clean ARM Debian and its three review defects are closed (T-0256, merged); three edge defects left (T-0213); not yet run in the Pi OS image (T-0213); the guide pages have no published archive (T-0262); the catalog service has no install script (app, proposed) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | the assembly guide now states the cuts and tools (T-0257, merged); the bridge, mast and mount steps are not written (T-0292); the setup guide and the user manual have their first chapters, with review's defects and the fault entries to come (T-0267) and the setup guide's chapters 2 to 4 unwritten (T-0162) |
| OP-12 | The bench tests can start the day parts arrive | by hand | met in the recorded run; since then **the cover loop is in B-002 (T-0234)** and the grey spool is in the bench subset, but the reed sensors and three other lines the pick-rig page names are outside it (T-0266); the cover sensor's pass mark still says 10 and the home ceiling 18 (T-0288) mm where the wiring document now says 14 (T-0277); the photo station's rows have no thresholds yet (T-0239) |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it (corrected again this run, T-0276):**
  `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2), nothing bought: print one `bin_base_board` and
  one `bin_base` (the machine's columns 1 and 2; each 228 × 247 × 72 mm, stock 0.20 mm PLA, no brim; up to about
  1 kg for the pair if printed solid and 11 to 19 hours a base `[assumed]`, not sliced; both are kept if they pass). **The
  board base needs supports under its deck and the two notch tops, painted by hand as the page now says
  (tree(manual), three named faces); the plain base needs none.** To reach the deck's underside in the slicer,
  use the section view or look in through the trough at the back (section 0 item 1). Join them and read, with
  calipers over two filament rods: the leaf's height, the gap
  between the bases (pass at 0.30 mm or less), the tooth spacing across the seam (±0.10 mm), the step across the
  seam (0.20 mm or less) and 20 latch cycles `[pass marks computed from assumed]`; about 2 hours. You need
  calipers with a depth rod, a 2 mm hex key, a sheet of paper, a book or block at least 15 mm thick and a strap
  or belt of at least 1.5 m. Parts B (with parts from the order, and the end cap's leaf) and C (on the first
  build) come later.
- **B-005 — the shelf joint:** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. **The lower piece's file changed this run (one small slot in its top, T-0251); take the
  newest files. A piece already printed is still a fair test (section 0 item 1).** It says whether an upper bin stays level as it fills, before six bins are printed.
  The print files come from the `cad` workflow's `print-files` artifact.
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print about 1.3–2 h, then measure): `human/bench/B-003-tolerance-coupon.md`.
  Gives the real clearances for every printed fit.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

After you order: **B-001** (recognition; its stand is drawn, three prints, and changed with the camera's taller
bosses last run, so print it from the current files; Part C measures recognition with the screen running) and
**B-002** (pick rig, both stages). **B-002 stage 2 gained this run (T-0234): step 41 sorts the ten micro-switches
by where they trip, step 42 runs the lift's home switch lever along a strip about 1,200 times, steps 43 and 44 try each
cover sensor with its magnet over a stack of cards and close the loop, and a switch contact is pressed 1,000
times.** Neither page has a verdict. Stage 1 also needs five small printed parts (T-0060) and assumes a soldering
iron, a multimeter, a phone charger and a spare USB cable.

Proposed and not yet written into a page: timing recognition on the Pi through a station calibration taken on the bench (T-0239, from T-0237); a row in B-001 that the camera's flat cable takes its fold and its turn
through the slot without creasing (from T-0269); lifting each real cover 14 mm on the first build (from T-0234, T-0275);
the lift's stop at home read from a mark, and the install script run with the board plugged in (T-0161); a magnet
pair on a kitchen scale (T-0153); whether 5.2 mm keyboard keys are usable on the screen (T-0150); how far a held
card tilts on the cup (T-0160); three more shapes for B-003's coupon (T-0165).

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-1295 to C-1338 are the newest; start with C-1315 (you cut the rails, the mast and the lift screw by hand), C-1296 (the mast is held by two screws into its front slot), C-1302 (a re-run of the install keeps card data newer than the pin), C-1328 (a re-checked card is settled only when the evidence decides it), C-1335 (T-0280 merged with one known wrong settle in 40 runs) and C-1334 (review corrected three pull requests on their branches instead of sending them back).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-1295** | The bridge's rib over the front motor screws (T-0248) | Notched 7 mm so the screws can be driven | Drop the front pair of screws, or bore through the rib | Reprint the bridge |
| **C-1296** | How the mast is held in the bridge's foot (T-0248) | Two M5 × 20 into T-nuts in the mast's front slot | One M5 into the mast's end bore, as ADR-0016 C7 says (mech confirms or refuses in T-0286) | Reprint the bridge |
| **C-1297** | The track motor's mount on the bridge (T-0248) | On a lug, two M3 screws from above | Screws along the track | Reprint the bridge and the mount |
| **C-1298** | Reaching the pinion's set screw (T-0248) | A 3 mm notch in the mount | Leave it out of reach once assembled | Reprint the mount |
| **C-1299** | How the bridge is printed (T-0248) | Standing on its foot | Upside down | None |
| **C-1300** | Two small departures in the drawing (T-0248) | The wheel screws' heads are reported, not drawn; the plate's front edge is at y 132.5, not 133.45 | Draw the heads; move the edge | None |
| **C-1301** | The lift nut's overlap with the tower (T-0248) | Kept as the one listed conflict, with its own task (T-0290, written by the worker) | Hold the bridge until the nut fits | Delete one line when T-0290 merges |
| **C-1302** | Re-running the install over newer card data (T-0256) | Keep the newer data and say so; `CARD_CATALOG_INDEX=pinned` forces the pin | Always install the pinned release | One condition and a test |
| **C-1303** | What "newer" means (T-0256) | The card data's own date against the pinned release's date | Release tags, or file times | One function |
| **C-1304** | Moving the pin backward (T-0256) | Needs `=pinned` on the next run | A lowest and highest allowed release | Small |
| **C-1305** | Swapping the index in (T-0256) | Built beside the old one, a ready marker, two renames; a kill at any point is finished on the next run | One atomic exchange (needs a newer kernel call) | Two functions |
| **C-1306** | Files left in `incoming/` after an offline install (T-0256) | The installed copies are removed | Leave all, or delete all | One function |
| **C-1307** | A test hook inside the shipped script (T-0256) | `CARD_CATALOG_TEST_STOP_AT` stops it at four points for the tests | Kill it from outside on a timer | Remove the hook and one test |
| **C-1308** | Which hosts the install checks before starting (T-0256) | github.com and pypi.org | Also the Debian mirror | Trivial |
| **C-1309** | A printed piece missing from the guide's parts table (T-0257) | A warning while drafting, an error at release | Always an error | One line |
| **C-1310** | What the parts table lists (T-0257) | All 73 printed pieces | Only those of chapters already written | Rows |
| **C-1311** | The release finger, a placeholder (T-0257) | Left out of the table | A row marked "not in the first build" | One row |
| **C-1312** | The cuts (T-0257) | A list, with open lines where mech has not set a tolerance | Written as steps now | Steps when mech states tolerances |
| **C-1313** | A new tag, `[decided: ADR]` (T-0257) | Used in the guide for figures an ADR fixes | `[assumed]` (about six more against the release check's limit of 16) | Text only; T-0292 settles it |
| **C-1314** | Names for six new pieces (T-0257) | Plain words ("joint frame", "first lid") | The drawing's file names | Words |
| **C-1315** | **Who cuts the metal (T-0257; docs report decision 3, a headline)** | You do, by hand: rails, mast and lift screw, hacksaw and mitre box | Buy them cut to length (T-0266 prices it) | Guide text and the tool list |
| **C-1316** | ICD-06's row on re-running the install (T-0258) | Left open for T-0256 with today's behaviour stated | Write a rule first | One row (T-0294) |
| **C-1317** | ICD-06's status (T-0258) | Still "ready to freeze" | Withdraw it until T-0256 | One word in two places |
| **C-1318** | Where the guide pages' location is stated (T-0258) | ICD-06 | ICD-04 | Move one row |
| **C-1319** | Where an update is staged on the Pi (T-0258) | Under `~/card-catalog/` | Left to app | None |
| **C-1320** | The service with no card data installed (T-0258) | Starts, without recognition | Refuses to start | One branch |
| **C-1321** | Whose calibration ICD-03 describes (T-0260) | The service's job, command by command | The simulator's own | Rewrite three steps |
| **C-1322** | The second calibration model (T-0260) | Retired; the file stays as a runner of the real job | Keep two models | `git show 1dea2804` restores it |
| **C-1323** | How many simulated walls the figures rest on (T-0260) | 200 | The 48 that CI runs | One command |
| **C-1324** | The job measures levels before floors (T-0260) | Stated as it runs, with its cost (531 empty touches against 131) | Change the order now | One paragraph when app changes it |
| **C-1325** | Two comparison bands, 0.06 and 0.15 mm (T-0260) | As chosen | Other widths | Two constants |
| **C-1326** | ICD-03's status (T-0260) | Not marked ready to freeze | Mark it ready | One line |
| **C-1327** | What counts as a wrong settle (T-0280) | The settled printing is not the one the physical card was made as | Judged by place in the pocket | Two test helpers |
| **C-1328** | When a re-checked card may be settled (T-0280) | Only at the pocket's floor, and only when every other match is worse by a step of the stack's order or impossible | Best match wins | One function |
| **C-1329** | The stack's order as evidence (T-0280) | Counts, above recognition's rank score | Ignore positions | One constant |
| **C-1330** | A re-check that stops early (T-0280) | No floor match; the cards read stay placed one by one. As merged, the card in flight can still be settled wrongly (T-0291) | Match and settle what was read so far | One block and a sentence |
| **C-1331** | Readings that made a new card or took one from another doubted pocket (T-0280) | Kept out of the floor match | Taken in, unused new cards written off | A new correction reason |
| **C-1332** | The matching method's code (T-0280) | 40 lines of its own, standard library only | A large numeric library on the Pi for one call | Same call, swap the body |
| **C-1333** | A new correction reason, `rematch` (T-0280) | Added to ICD-05 | Reuse `reverify` | One row |
| **C-1334** | Three pull requests review found partly met (synthesizer) | Corrected on their branches and merged: one line and two table rows of the guide (T-0257), two sentences of ICD-03 (T-0260), three documents made to state T-0280's remaining defect | Close each as rework | T-0291, T-0292 and T-0293 carry what is left |
| **C-1335** | T-0280 merged with a known wrong settle, about 0.03 a run (synthesizer) | Merged: 1.15 before, and the documents now say so | Hold it until zero, with T-0281 waiting on the same files | T-0291, priority 1 |
| **C-1336** | A pull request that reached review mid-run (#338, T-0281) (synthesizer) | Left for the next synthesizer, which is started at once | Review it in this run, past the 90-minute mark | None |
| **C-1337** | Which follow-ups became tasks (synthesizer) | Five: T-0291 (app), T-0292 (docs), T-0293 (fw), T-0294 (vision), T-0295 (app: the station calibration); seven tasks amended; nothing new in mech (five ready) or cad | A task for each proposal | Proposals stay in the lanes' inboxes |
| **C-1338** | Gate G2 (synthesizer) | Not ticked: six documents at Draft, four conflict rows open, one listed conflict | — | — |
| **C-1339** | Which feature locates the joint frame in y (T-0252's amendment) (T-0252) | The tab (no play backward); the rib locates the rail on the frame; the tower socket gives the rail 0.5 mm each side | The rib locates the frame and the tab gets backward play: then the frame carries nothing until the guide force bends the starter's rail across the play (about 9 to 45 N per mm at x 432 and 216, against 2.7 to 3.7 N), so columns 0 and 1 would lose the frame's stiffness | One constant (`TAB_FIT` / `SOCKET_Y_PLAY`) and two checks |
| **C-1340** | Tower socket's play across (T-0252) | 0.5 mm each side, web 1.5 mm thick with its front face kept at y 217 | 0.3 mm (less shrink covered) or a 2 mm web moved forward (it would meet the tower lid's boss) | One constant; reprint `bin_tower_top` |
| **C-1341** | The snap at a seam (T-0252) | One pair of legs straddling the seam, hooking both ends | One snap per piece (no room under a 20 mm strut for two 8 mm snaps and two wedges) | Redraw `frame_rib()`; reprint the frames |
| **C-1342** | A leaf pushing each top rail piece toward the tower (T-0252) | None: the pieces are placed by hand with their frame, ends pushed together (ADR-0027 Amendment 1); nothing measures along the wall from the top rail | A leaf on the frame like the track rail's | A leaf on the rib; B-006 shows whether the ends open |
| **C-1343** | The frame's print orientation (T-0252) | On its left face, so the rib's 2 mm past the right face prints on top | On its right face (the rib would hang 2 mm off the plate) | None |
| **C-1344** | `lid_load_kg()`'s span (T-0252) | The longest gap between supports, 307 mm (tower socket to x 216), simply supported, as section_check.py takes it | 216 mm, as the task's context said (an add-on's) | Both are printed; the quoted figure does not move |
| **C-1345** | T-0253 (#341) met its criteria but conflicts with T-0252 in bin_shell.py and the CAD lock after T-0252 merged (reviewer) | Rework, merge-only: close #341, amend the task to merge main, keep both frame features, relock and re-walk | Reviewer rebuilds CAD to relock and merges (against the reviewer's no-rebuild rule) | None: the branch keeps the work; one short worker run |
| **C-1356** | Unasked opening between jobs (T-0261) | Costs only the count; no item and no touches (an emptied column is taken off this way) | Treat it like an opening during a job | Medium: every empty-column job would end in a 3-minute touch round |
| **C-1357** | Unasked opening during a job (T-0261) | Touch every storage pocket holding cards, whichever answer the person gives (T-0219's call kept). `cards_touched` sends the person to mark pockets by hand instead of doubting every pocket | `cards_touched` makes every occupied pocket suspect | Medium: doubting everything forces a re-verify of the whole collection (hours) |
| **C-1346** to **C-1360** | T-0261's other 13 calls on ICD-04: who parses a decklist, what a line asks for, its sections, an unreadable line, which photo is kept and its space guard, `photo_url`, calibration names and how a stop reaches the app, `covers.closed` null, `COVER` across a restart, `?` and null, closing the calibration kinds here | Full rows in [`calls/CALLS.md`](calls/CALLS.md) (shortened here by review: this page passed its 50 KB limit) | | |
| **C-1361** to **C-1368** | T-0262's 8 calls on the guide pages: its own workflow, first release from the task branch, a same-day re-publish, flat site layout, external links fail, picture spec checked, Picture field shown, footer names tag and commit | Full rows in [`calls/CALLS.md`](calls/CALLS.md) (shortened here by review: page size limit) | | |
| **C-1369** to **C-1371** | T-0263's 3 calls on `_GOTO`: one 1e-6 mm threshold, `PARK` the same, `_SIM_RESTART` restarts every written variable | Full rows in [`calls/CALLS.md`](calls/CALLS.md) (shortened here by review: page size limit) | | |
| **C-1372**, **C-1373**, **C-1376** | T-0266's calls on the bench subset: what counts as cited by a bench page, S-077 in the subset, the 0.15 mm feeler listed as owned | Full rows in [`calls/CALLS.md`](calls/CALLS.md) (shortened here by review: page size limit) | | |
| **C-1374** | The add-on kit's magnet share (T-0266) | The whole second pack ($10.99), because the column needs it | A tenth of a pack ($2.20), as before | `ADDON_BOUGHT`'s used count; one value |
| **C-1375** | Cut the rails by hand or have them cut to order (T-0266) | Keep hand cutting: OpenBuilds' cut-to-order price could not be read, and custom lengths cannot be returned | Five lengths cut to order, priced unread | Swap S-023 for five rows |
| **C-1377** | How long to wait in the board flash (T-0267) | One full minute, six times the maker's 10 s; the red light, if visible, as the extra check | 10 s as the maker says; or an `OPEN` with no wait | One step's words |
| **C-1378** | Where the fault entries go (T-0267) | One table of eight rows in chapter 8 under "The machine stopped itself" (the wireframe's own pointer), in plain words; the code names only in a chapter 11 table | Eight sub-sections; or code names in chapter 8 | Reformatting; no content changes |
| **C-1379** | What counts as "a fault name a person can see" (T-0267) | The nine `FaultCause` names, less `cancelled` (never shown); `cover_open` and `tray_open` prompts get short prose entries too; the controller's `E_` names get one sentence, since they never reach a screen | One row per `E_` name | A table of about 14 rows in chapter 11 |
| **C-1380** | Loose card in five steps (T-0267) | 8.8 to 8.12 in chapter 8, keeping it at the 12-step cap, with the jam's chapter check moved after 8.12 to cover both | A chapter of its own, renumbering 9 to 12 that T-0172 and the wireframes point at | Renumbering and the pointers |
| **C-1381** | The lid limit (T-0267) | Stated in chapter 1 as "about 450 g", pointing at ADR-0018 Amendment 2 in its source comment, with no `[derived from assumed]` tag in the text, so the `[assumed]` count stays at 16 | Tag it in the text and raise the baseline | One tag and the baseline |
| **C-1382** | Stop now's hold (T-0267) | "Press and hold" with an `OPEN` for the time | Keep "1 s" with its `[assumed]` tag (the count would go to 17) | Words |

<!-- calls:previous -->
The run before: C-1256 to C-1294, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed this run.** The architecture is still behind in
four places, all in T-0200: line 40 says the lids carry about 2 kg (decided: 0.45 kg); its line on the photo
station (line 175); its cost section (about $710; the parts list says $1,251.92 and rising); and its depth, which
leaves out the screen's frame (271 mm front to back as drawn).

Decisions, interfaces and reports that changed this run (all six interface documents are still Draft):

- **The docs lane report, decision 3 (T-0257; C-1315): you cut the rails, the mast and the lift screw by hand.**
  A headline. The assembly guide's "Space", parts table, tool list and cut list follow it.
- **The motion interface ICD-03, section 6 (b) and section 7 (T-0260; C-1321 to C-1326):** the calibration is now
  the one that runs; its limit at the joints' full tolerance is stated; "one bin again" measures the cup's radius
  from that bin alone (corrected on review). Left: T-0293.
- **The catalog interface ICD-05, sections 3.3 and 3.4 (T-0280; C-1327 to C-1333):** a ninth correction reason,
  `rematch`; a re-check's readings are matched as a whole at the pocket's floor. Left: T-0291.
- **The vision interface ICD-06, section 5 (T-0258; C-1316 to C-1320):** where the card data and guide pages live
  on the Pi, the pinned release and its checksums, the offline route. Left: T-0294.
- **`simulation/blueprint/collide.py`:** the one listed conflict's owner is now T-0290.
- No ADR changed. ADR-0016 Amendment 3 C7 says one M5 into the mast's end; the drawing has two into its slot (T-0286).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
