# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-24 about 08:30 UTC, R-20261224-0734-synthesizer (34 merges by the reviewer since yesterday's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing new needs your hands or a decision.** No gate (G4, G5) and no lane report is waiting for you. The
   bench work you can do with nothing bought is the same four pages as yesterday (section 4): B-006 Part A
   (both bases from one build, no supports), B-005, B-004 and B-003. None of their prints changed. You sent no
   input since the last update.
2. **The parts lists did not change (section 3): needed lines $1,340.71, everything on the page $1,498.97**,
   before shipping and tax; no line was added, dropped or swapped by these 34 merges. Five open tasks may
   still add or change small lines before the order (a plug lead for each column's sensor wires, thread
   locker, a longer M2 screw, something to tension the reach belt, perhaps insulated lugs). **The design has
   not reached the point you named** ("fully integration tested and plans finalized"): gate G2 is not met and
   most of the fourteen order-point lines are open (section 3). This page will say at the top when all
   fourteen are met.
3. **Three things in these merges you may want to know about, each a call you can override (section 5):**
   - **The build asks you to hacksaw the lift motor's shaft, and to cut the lift screw to 175 mm (C-1734).**
     Drawn at real size, the shaft and the screw ran 14 mm into each other inside the coupler. A sawn motor
     cannot be returned. The way back is a motor with its lead screw in one piece, which costs nothing only
     before the order (C-1756).
   - **About 76 solder joints at the bench, not 64 (C-1744 to C-1747; the electrical report's headline 3).**
     Each column's two sensor wires now join their base through a small plug at the foot of the post, pushed
     together by hand, because the base goes on first and the post last. The rule did not change: you solder
     only on the bench, only on parts' own leads, never on the machine.
   - **A 100-card deck from a full wall is about 3 hours `[derived from assumed]`, and after a power cut you
     ask for the rest again; it does not resume by itself (C-1774).** You said an overnight first pull is fine.
4. **The machine could not find its left end as designed; now it can (T-0186, T-0373, T-0379, T-0380).** A
   check of everything in the tower's base found that nothing pressed the X home switch and nothing held it.
   It now stands on a printed stem that bends, pressed by the bought cart plate's edge, with a stop post
   behind it, and it is drawn, in the demo, and in the guide (set with a strip cut from a spare card).
5. **The lift is drawn as it will be built (T-0374, T-0358, T-0365).** The block that carries the reach and
   the lift nut's arm is one print (P-028), with the coupler one card above the motor's raised ring. A lift
   that runs into a stop at full speed breaks nothing, by a hair, with a washer under two screws. The motor's
   shaft rests 11.7 N where two makers allow 10; accepted and read on the bench (C-1755).
6. **The catalog service now talks to the real controller software (T-0353) and has a one-command install
   (T-0354).** The automatic checks run it against the pinned Klipper and Moonraker with a simulated board:
   homing, counting the wall, an emergency stop in mid-move. The install leaves it **switched off** until
   three parts exist that only matter on a Pi: the pocket table from a file (T-0386, being written), the tray
   switches and vacuum sensor (T-0395) and the camera (T-0396, being written). Nothing has run on a Pi.
   Over HTTP it now also answers a waiting job, checks a pocket it doubts, brings out a list or a pasted
   decklist with an estimate first, empties a column, searches the catalog, and tells an open page what
   changed. Behaviours to know: a card held over a tray you pulled out goes down by itself as soon as the
   tray is back (C-1819); when you empty the reject tray, cards it had read count as taken out and keep their
   identity if fed in again (C-1830). **Two faults the whole-process run found, both now tasks:** an extra
   card can stay on the retrieved tray when a job ends first (T-0402), and a height read one card too high
   can put one card in the catalog twice without telling anyone (T-0403, first in the queue).
7. **The assembly guide grew from 13 chapters to 22 (seven docs merges).** It now builds the cart, the mast,
   the lift, the beam with its belt and pick head, all the switch wiring, the 24 V run, and the cover sensors
   with their plugs. Writing it step by step found four faults in parts, all tasks: the reach belt has nothing
   to tension it (T-0391, in review), the pick head's third screw is too short to reach its nut (T-0392, in
   review), no drawing lays the two cable chains (T-0406, new), and four wiring details are unanswered
   (T-0400). Still unwritten: mounting the electronics (T-0399, being written). Nobody has read it cold yet.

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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188; item 9).** **The sensor that tells the machine a cover is off is drawn: eight reed switches (chosen in T-0178, in the parts list since T-0232), their magnets and the wire's channels (T-0270, merged); it sees a lid lifted 15 mm (T-0283).** The two back sensors' printed clip is drawn (T-0308, merged). The lids are one column wide between joint frames (T-0251). **The demo shows each cover lifting away and going back (T-0152, merged)** |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged) |
   | O-3 | The top rail must do something; the rails must visibly connect | **Drawn and in the demo (T-0147):** a roller on a cap at the mast's top rides the top rail; both rails sit in drop-in sockets. **The track rail is now drawn in per-column pieces (T-0187);** the frames the top rail's pieces sit on are drawn (T-0251, merged); **the top rail is drawn in pieces on those frames (T-0252, merged)**; the assembly guide builds it as drawn (T-0296, merged) |
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. The reach's motor, ball rail, bearings and pulley are real shapes (T-0168). **Every drawn bought part now names its parts-list line (T-0134, merged): 21 of 55 bought parts are real shapes, the rest are still boxes of the right size.** **The lift's screw, coupler and nut and the track's pinion are real shapes now, and the micro-switch follows its datasheet (T-0151, merged): 26 of 56 bought parts are real shapes**. **The camera's flat cable is a drawn part (T-0274, merged)**. **The lift's nut, the wheel plates, the cart bridge and the lift side are drawn as bought and as built (T-0322, T-0319, T-0338, merged)** |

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
   C-388 to C-392). The rack is drawn in every base (T-0167) and **the joint between bases is drawn (T-0187: pins, a snap latch, the contact seat, the rail in pieces)**; **the track motor rides the cart on the rack (T-0190, merged)**; **the 82 mm end cap with the rack's last stub is drawn (T-0191, merged)**; **the whole assembly is drawn as a starter, an add-on column and the cap, held by a check (T-0251 to T-0253 and T-0192, merged)**; **the demo opens with a column joining and the machine counting it (T-0171, merged)**; **the order a column goes on is corrected and the joint frame is two prints, so every column goes on alike with one hex key (T-0310, T-0332, merged)**; **the user manual has the chapters (T-0172, merged)**. **A column added mid-collection and a middle column taken off and put back both run end to end in simulation (T-0229, merged).** **The machine detects the columns and uses them in simulation: firmware (T-0169), service (T-0170), the whole suite at two, three and four columns (T-0177); the count now survives every kind of controller restart (T-0235); what stands in the starter's bases is drawn (T-0183).**

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. The page is published from
`main` by the `demo` workflow. Its last finished run built and published the page at commit 753e031 (run 51528272751, 2026-12-24 about 07:07 UTC), with every drawing change above; the two merges after it change no drawing, and a run at the newest commit was building when this was written. This run could not open the page (the session's network refuses the address).

**What changes on the page with these merges:** the X home switch stands on its stem at the left end of the
track, with the stop post behind it (T-0379); the lift nut's arm is part of the block that carries the reach,
with the coupler, the shortened screw and the two washers (T-0365). The page is under its 3 MB limit.

**Where the page is behind the design:**

- The two cable chains, which carry every wire and the air tube from the cart and the mast, are not drawn (T-0406, new).
- The reach belt has no tensioner and the pick head's third screw is drawn too short (T-0391, T-0392, both in review).
- The printed prop that holds things while a column goes on is not shown (T-0334). The growing wall is shown
  from two columns to three; a four-column replay is proposed, not a task.
- The wall-end switch's lever is drawn at rest while the machine counts the wall (demo, proposed). The home
  switch's lever is shown pressed only at home (T-0218).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug (T-0309, after your B-006), the lens
  polariser's holder and the light strips' leads (cad, proposed) are not drawn. About half of the bought parts
  are still plain boxes of the right size.
- The guide pages are not beside the demo yet (T-0303); the guide's new steps ask for pictures nobody has drawn yet (demo, proposed).

**Collision check:** green with **no** listed conflict. Its tightest pass is now the cart's rear wheels by the
home switch's nib: it reports 0.20 mm because it sweeps the stem unbent; with the stem bent as the plate bends
it, 0.68 mm or more (T-0379). Wires, tubes and the cable chains are not checked.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** One headline's
figure changed: the electrical report's decision 3 counts about 76 solder joints, was 64 (item 3 above); its
rule stands. No lane has finished its tasks, so none is at "report ready for final review".

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 51 of 63 | Proposed. **Merged, eleven: the client for the real controller, the install, answers to waiting jobs, the pocket check, lists and decklists, emptying a column, the catalog's read routes, live updates, the reject tray.** Next: a card filed twice (T-0403), the Pi's parts (T-0386 being written, T-0395), the extra card on the tray (T-0402). Look first at C-1774, C-1819, C-1830, C-1768 | not yet |
| [bom](../lanes/bom/RECORD.md) | 18 of 21 | Proposed. Nothing merged; the lists are unchanged. Next: the cover wire, its tape and the plug lead (T-0284), thread locker and the 175 mm screw's row (T-0350), fewer sellers (T-0214) | not yet |
| [cad](../lanes/cad/RECORD.md) | 48 of 53 | Proposed. **Merged, two: the lift nut's arm on its block; the X home switch's stem and stop post.** Next: the pick head's third screw (T-0392, in review), the cable chains (T-0406), rail snaps that can bend (T-0333). Look first at C-1761 | not yet |
| [demo](../lanes/demo/RECORD.md) | 18 of 22 | Proposed. Nothing of its own merged; the page follows cad. Next: labels and the home switch's lever (T-0218), proof that no moving part is left out (T-0222), the guide beside the demo (T-0303), the prop (T-0334) | not yet |
| [docs](../lanes/docs/RECORD.md) | 21 of 24 | Proposed. **Merged, seven: the assembly guide from the cart to the pick head, all switch and sensor wiring, the X home switch; the guides' own tests run automatically.** Next: mounting the electronics (T-0399, being written), lines other merges left (T-0301), an added column made up on the table (T-0363). Look first at C-1799 (no belt tensioner, a screw left out), C-1812 | not yet |
| [elec](../lanes/elec/RECORD.md) | 18 of 21 | Proposed. **Merged, two: the cover loop's wires on the drawn frame; a plug at each post's foot.** Decision 3's count is now about 76 joints. Next: the wiring questions the guide found (T-0400), the station's lights (T-0240), reaching the Pi's plugs (T-0300). Look first at C-1744, C-1745, C-1688 | not yet |
| [fw](../lanes/fw/RECORD.md) | 30 of 33 | Proposed. **Merged, three: the install proven on the Pi's own system image; a calibration file damaged by a power cut is set aside; a stalled track motor is counted.** Next: the board's firmware as a download (T-0356), one lock for install and service (T-0343), a sentence of the motion interface (T-0405). Look first at C-1788 (the motors let go after ten minutes) | not yet |
| [mech](../lanes/mech/RECORD.md) | 36 of 40 | Proposed. **Merged, four: the base check, the X home switch, the coupler's height and the cut shaft, a lift stall at speed.** Next: the reach belt's tension (T-0391, in review), the tower standing low (T-0247), the lift's current read from its file (T-0372). Look first at C-1734, C-1755, C-1756, C-1710 | not yet |
| [qa](../lanes/qa/RECORD.md) | 25 of 30 | Proposed. **Merged: the order point can no longer pass with the service switched off (T-0387).** Next: thresholds for the new bench rows (T-0239), a cold read of the setup guide (T-0355). Look first at C-1817 | not yet |
| [sim](../lanes/sim/RECORD.md) | 32 of 39 | Proposed. **Merged, two: the simulated machine refuses every move the firmware refuses; lists of cards run through the service's own planner, which found two faults.** Next: the scratch pockets (T-0196), a tray pulled out under a held card (T-0397). Look first at C-1841 | not yet |
| [sys](../lanes/sys/RECORD.md) | 17 of 20 | Proposed. **Merged, two: part numbers brought up to the drawing; this page is rewritten before the review queue can fill it (T-0401).** Next: the architecture's cost and depth (T-0200), stale lines in three decisions (T-0220). Look first at C-1845, C-1847 | not yet |
| [vision](../lanes/vision/RECORD.md) | 17 of 22 | Proposed. Nothing merged. Being written: the camera adapter for the Pi (T-0396). Next: a camera job that fails when it should (T-0221), the station's offset and the calibration (T-0325) | not yet |

**Gate G2 (the agents' own) is not met (C-1847).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: the whole-process run is green at two, three and four columns, the collision
check lists no conflict, and the simulated machine now refuses every move the firmware refuses (T-0367); but
the run carries one known fault as a test that must fail (T-0402), and the full set must be shown at one
commit. On the second: two of the six documents are marked ready (motion ICD-03, vision ICD-06); the mechanical
one needs two tasks (T-0196, T-0247), the electrical one three (T-0240, T-0300, T-0400), and the service's two
(ICD-04, ICD-05) gained names with almost every app merge and are not yet marked.

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-23, about 13:30 UTC): none.** `python3 lanes/bom/build_bom.py --changes 2e422265`
answers "no change": no line added, dropped or swapped, no price moved. The register has 102 rows.

**Queued, and each may add or change a line before the order:**

- A 2-pin plug lead for each column's sensor wires (Molex 2181130204, one a column, three in the first build;
  its US price is not read yet) and the cover loop's wire lengths and tape (T-0284).
- Thread locker for the joints that take a drop, and the lift screw's row, which still says 182 mm where the
  design cuts it to 175 (T-0350). The M3 washers' count rises by two (T-0284).
- A longer M2 screw for the pick head and lower heads for three beam screws (T-0392, in review); whatever
  tensions the reach belt and spaces its idlers (T-0391, in review).
- Possibly insulated lugs or sleeves for the switches' bare terminals (T-0400), and screws or brackets for the
  cable chains' ends (T-0406).

**The design has not reached the point you named: gate G2 is not met and the order-point script finds 1 of the 14 lines met, 7 not met and 6 it leaves to a person or to the hand-started job.**

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,340.71 | $1,340.71, all in O-003 |
| Only if you do not own one | $16.56 | $16.56 |
| Optional lines | $141.70 | $141.70 |
| Everything on the page | $1,498.97 | $1,498.97 for 99 lines, before shipping (about $290 `[assumed: $10 a paid parcel]`, 31 sellers, 2 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,285.68 for 87 lines | $1,285.68 for 87 lines; 3 decided lines unpriced, so not yet a total |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 50 lines, $961.91 | 50 lines, $961.91, 24 sellers |
| One more column, as a kit | $62.96; $95.94 alone | unchanged; the plug lead is not in it yet |

**How sure the prices are.** No price was read or re-read this run. The oldest read (2026-12-04) passes 30 days
on 2027-01-03, ten days from now; from then every line older than 30 days is re-read before ordering. The reed
sensor's US price is listed under "Re-read before ordering". Forty-eight prices ($556.76) rest on one session's
read, because those sellers' pages refuse the automatic reader. The wheel-and-plate kit S-024 still reads
"Unavailable" and is kept (C-974). The grey spool's substitute was not re-read (C-1187; T-0214).

**Decided and still unpriced, three lines** (the page lists them under "Not priced yet"): the cord grommet; PLA
filament other than the grey (about 3 kg at the assumed fill, under 9 kg if printed solid; $22.99 a kilo read);
one spool of PETG. Tools the guides ask you to own, not lines: a soldering iron, a multimeter, feeler gauges
(0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including 1.5 mm, calipers; the order
page's tool list is generated from the guide.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. The "Script" column is what `python3 meta/order_point.py` printed on this run's tree. The
hand-started job has run once on `main` (T-0225: run 48686220295 at commit bb880b3) and not since. It reports;
it declares nothing.

| | Line | Script | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: two of six interface documents are marked ready. No conflict row is open in the freeze plan any more (T-0371) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | met at commit bb880b3 in the recorded run (T-0225); run again at the commit that is declared. Today's end-to-end run is green with one fault held as a test that must fail (T-0402) |
| OP-3 | No part is a box | by hand | not met. Drawn since the last update: the lift nut's arm, the X home switch's stem and stop post. Not drawn: the cable chains and their ends (T-0406), the channels and plug pockets in the bases (T-0309), a belt tensioner (T-0391), the polariser's holder and the strips' leads (cad, proposed) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model; the cable chain is one of them |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo (T-0197 takes the travel height) |
| OP-6 | The full collision check, bought parts included | not met | the list of accepted conflicts is empty on `main`; the script judges it from the hand-started job's output at the declared commit |
| OP-7 | The demo shows everything you asked for | not met | every task named in your changes' table is merged; one lane report (sys) still carries a "not yet shown in the blueprint" note |
| OP-8 | One priced parts list, read within 30 days | not met | 3 lines unpriced; the reed sensor's US price is marked to re-read; the plug lead is not on the list yet (T-0284) |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder |
| OP-10 | Firmware and Pi software at draft in the release folder | not met | the firmware install now runs on the Pi's own system image (T-0213) and the service has its install (T-0354), switched off until three parts exist: the pocket table (T-0386, being written), the Pi's inputs (T-0395), the camera (T-0396, being written). The script now reads this itself (T-0387). The board's firmware has no download address (T-0356) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: the cart, mast, lift, beam, belt and pick head, the switch wiring, the 24 V run, the X home switch, the cover sensors and their plugs. Not written: mounting the electronics (T-0399, being written), laying the cable chains (after T-0406), the wires' way through the bases (T-0309), the deck plates and first-power check (T-0301), an added column on the table (T-0363). No cold read by a second reader (T-0355) |
| OP-12 | The bench tests can start the day parts arrive | by hand | the pick-rig page is behind the design in three rows (the stall limit is 5.8 kg, not 6.1; the X home switch; the lift nut's size) and the photo station's rows have no thresholds yet (all T-0239) |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Print both bases now, from one build of the
  files, no supports.** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2), nothing bought: one
  `bin_base_board` and one `bin_base` (the machine's columns 1 and 2; stock 0.20 mm PLA, no brim; up to about
  1 kg for the pair if printed solid and 11 to 19 hours a base `[assumed]`, not sliced; both are kept if they
  pass). **Both changed on 2026-12-22 (T-0311):** the board base's deck is now a separate flat plate, so neither
  base needs supports, and an older plain base does not fit a new board base. Take both files from the same
  run of the `cad` workflow's `print-files` artifact, dated after that merge. Then join them and read, with
  calipers over two filament rods: the leaf's height, the gap between the bases (pass at 0.30 mm or less), the
  tooth spacing across the seam (±0.10 mm), the step across the seam (0.20 mm or less) and 20 latch cycles
  `[pass marks computed from assumed]`; about 2 hours. You need calipers with a depth rod, a 2 mm hex key, a
  sheet of paper, a book or block at least 15 mm thick and a strap or belt of at least 1.5 m. Part B (with
  parts from the order) prints the end cap's base, which changed by one corner of its leaf (T-0305). More
  steps are being added to Parts B and C (the sensor clip, the rail's snap; T-0331); Part A will not change.
- **B-005 — the shelf joint:** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. The files did not change; a piece already printed is still a fair test.
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print, then measure): `human/bench/B-003-tolerance-coupon.md`. **Nine files
  now (T-0312):** the seven you may already have printed are unchanged, and two small ladders are new, one for
  bridges and one for overhangs, which the supports table rests on. If the slicer says over two hours, step 3
  says what to leave off.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

**Do not print yet:** the block that carries the reach and the lift nut (P-028). It is drawn in full now
(T-0365), but the nut it grips is measured with calipers first, and the nut comes with the order (B-002;
T-0239 writes the step). The cart bridge (P-030) is printed after B-002 step 45 reads the bought plate. The
tower's base now carries the X home switch's stem; no bench page prints it, and how far the stem bends is
first seen when it is printed for the build.

After you order: **B-001** (recognition; three prints, the frame from files made after 2026-12-22, T-0312) and
**B-002** (pick rig, both stages; its page changed in two merges, so a printed copy is stale: step 45 now reads
the bare wheel plate and drills nothing, and the pick head's mount is printed from files made after
2026-12-22). Neither page has a verdict. Stage 1 also needs five small printed parts (T-0060) and assumes a
soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board and a scale that reads to 5 kg.

**B-002's page is behind the design in three places until T-0239 merges:** step 39 (c) says the lift may
push 6.1 kg, and the figure is 5.8 with two more readings after it (T-0358); step 45 does not yet set the X
home switch; and the lift nut's caliper check is not a step yet. None of it matters before parts arrive.

Proposed and not yet written into a page (T-0239 takes most): the camera cable's bends; whether the cup lifts
or reads vacuum on a bare tray floor (if it does, an emptied reject tray is asked about every time, T-0382);
how long the pump may hold a card while a tray is out (T-0377); Stop now with a card on the head; how far a
tray sits off its last seat when put back (±0.5 mm is `[assumed]`, and the service relies on it); touch noise
(TH-H2: between 0.030 and 0.050 mm the service must send three-sample touches, which it does not yet, C-1848);
holding the cart by hand until the track motor skips, to see that the stall is counted (T-0369); the raised
ring on the lift motor's face (2 mm `[assumed]`; over 2.2 the coupler's gap is lost, T-0374).

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-1683 to C-1849 are the newest (the reviewer's 34 merges and this run's three); start with C-1734 (you saw the lift motor's shaft and the lift screw short by hand), C-1755 and C-1756 (the shaft carries a little more than two makers allow; whether to buy a motor with its screw in one piece), C-1744 and C-1745 (a plug at each post's foot, and twelve more solder joints at the bench), C-1774 (a list interrupted by a power cut is asked for again), C-1819 (a card held over a tray that is out goes down by itself when the tray is back), C-1830 (what an emptied reject tray does to the catalog), C-1788 (the motors let go ten minutes into a column change), C-1768 (the service answers on port 80 and is installed switched off), C-1799 (the reach belt has no tensioner yet and one screw is left out of the guide), C-1845 (reviews wait once twelve notes are waiting for this page's rewrite).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-1850** | Where the table lives (T-0386) | Beside ICD-01, as JSON that the document names | In `simulation/twin/` (no workflow to change, but the real machine would read the simulation's folder) or in `software/service/` | Move one file; two paths, the install's list and the workflows' lists |
| **C-1851** | One set of classes or two (T-0386) | The service has its own small ones, 40 lines, held equal to the twin's by a test | The twin imports the service's, or a third shared module | Delete one set and import the other |
| **C-1852** | What else the service takes from the twin (T-0386) | Listed, with a task proposed | Move the two error classes now, by editing `twin.py` and every file that imports them | The proposed task |
| **C-1853** | What the file leaves out (T-0386) | Card size and thickness, bin sizes, travel and envelopes: the file is the pocket table only | Every number of ICD-01 in the file | Add keys; the test then asks for the same value in the document |
| **C-1854** | How the belt is tightened (T-0391) | The beam slides on three slotted holes, filed by hand | A screw tensioner at the clamp: finer, but a new print, a screw and little room | Two prints; the slots do no harm |
| **C-1855** | How the builder tells (T-0391) | A phone's tuner on the plucked strand | A luggage scale at 2.5 kg, kept as the fallback | One step in the guide |
| **C-1856** | The most tension allowed (T-0391) | 16 N, from another maker's motor of the same size | 10 N, from a stricter maker, which would let the belt go slack at a stall | One figure and the note |
| **C-1857** | The spacer (T-0391) | A bought shim, 100 for $9.49 when three are needed | Three printed rings 0.5 mm thick | One row |
| **C-1858** | Slack allowed while the motor stalls (T-0391) | 0.2 mm | None: 14 N at least, which leaves 2 N of range | One figure |
| **C-1859** | How the cage's third screw reaches its nut (T-0392) | A counterbore in the cage, for the M2 × 10 already bought | An M2 × 14 or × 16 under the lip, a new pack for one screw | One constant and a print of the cage |
| **C-1860** | The cage's two M3 (T-0392) | M3 × 10 in counterbores, because M3 × 16 hit the front bearing | Cut the M3 × 16 short by hand | One constant and a print of the cage |
| **C-1861** | The beam's screws (T-0392) | M2.5 × 10 countersunk, already bought for the motor mount | An M3 countersunk screw, as ADR-0016 says M3: a new pack | One pack, three constants, a print of the root block and a larger hole in the beam |
| **C-1862** | How many of the three are countersunk (T-0392) | All three, so the tube may cross any of them and there is one screw to pick | Only the one under the tube | Free until the beam is drilled |
| **C-1863** | What a failed camera does to the card in hand (T-0396) | The machine stops and holds the card, as ICD-06 says | Outcome "none", as the task's words say: the card goes to the reject tray and the machine carries on | One `except` in `station.py`, and ICD-06's rule 2 |
| **C-1864** | White balance (T-0396) | Fixed at the strips' 4000 K | Automatic, as `rpicam-still` has it on the bench | Two lines, and a new camera calibration |
| **C-1865** | The camera between two pictures (T-0396) | Kept running | Started for each picture: cooler, about half a second slower a card `[assumed]` | A few lines |
| **C-1866** | A Pi whose camera or library is missing (T-0396) | The service starts, and the first picture says why | Refuse to start | A check in `hardware.build` |
| **C-1867** | Pi or deck first (T-0399) | The bare deck is screwed in, and the Pi goes on in the base | Fit the Pi on the bench, where it is easier, and hope the screwdriver passes it | Swap two steps |
| **C-1868** | Decks before the chain has steps (T-0399) | Decks go in now, with an `OPEN` where the chain belongs | Leave the whole chapter open until the chain is drawn | Move steps, or lift out six screws |
| **C-1869** | The board tray's screws (T-0399) | Not driven; the tray lies loose with an `OPEN` | Let the builder cut two screws to 4.5 mm | One step |
| **C-1870** | The regulator's wires (T-0399) | Left off; it lifts out again | Screw unlabelled wires on now | One step |
| **C-1871** | Step limit (T-0399) | Tubes and `W06` to `W08` left for a later chapter | Renumber chapters 5 to 21 a fourth time today | A script, free until the first build |
| **C-1872** | How the switches' soldered lugs are insulated (T-0400) | Two turns of polyimide tape on every used lug, the same at all eight | Heat-shrink where it fits, tape at the lift's and the trays' switches: tougher, but two methods and hot air on the switch | One step's text |
| **C-1873** | Where the trays' wires are joined (T-0400) | In the lift tower, by lever connectors, before its top segment goes on: six connectors more, reachable later from above | One long pair joined at the Pi with the bin held beside the machine: no extra parts, but the bases must be opened to change a switch | Re-cut six wires |
| **C-1874** | How much spare BL and BR carry (T-0400) | About 80 mm each | None, by soldering BR's side of the lead straight to the contact: a joint fewer, but no room for error | Re-cut two wires a column |
| **C-1875** | Lever connectors to buy (T-0400) | Four packs of ten | Three: one spare at 29 used, too few if the pump's leads are short | One order row, about $4.63 |
| **C-1876** | When the board first gets power (T-0301) | On the open bases, end of chapter 8, with no motor, pump, valve or light connected | After everything is connected, before the covers: tests more, but the board is then under a bin and no meter reaches it | Move four steps |
| **C-1877** | Lift stop's screws (T-0301) | F-006 thread-forming, as the parts list says | The plain M3 × 8 the task names | One word in two steps |
| **C-1878** | Supports in the guide (T-0301) | The seven pieces copied into a table | A link to `lanes/qa/supports.md`, which the guide's build refuses: it lies outside `release/` | The table must be changed by hand when the scan's result changes |
| **C-1879** | The lift stop's steps although the switch cannot be set yet (T-0301) | Written, behind an `OPEN` | Leave the chapter out until cad is done | None |
| **C-1880** | Turning the machine off and on (T-0301) | Pull both plugs | Only the 24 V plug, which leaves the Pi running and does not clear the damaged file | One sentence |
| **C-1881** | After a jam that stalled the cart's motor (T-0390) | The machine measures all its pockets again by itself, 9 to 20 minutes, without asking | Stop and ask a person to start it: nothing moves unasked, but a job left alone stands still | One constant (`CAL_TRIES` 0) |
| **C-1882** | A job that was running (T-0390) | It waits for the measuring and then goes on | End it, so the person sees at once that something happened | A few lines in `jobs.py` |
| **C-1883** | When the machine stops trying (T-0390) | After two of its own since a person last started a job, or when a person cancels one | Keep trying: a cart with something in its way would measure for hours | One constant |
| **C-1884** | A card held when the stall is found (T-0390) | Set down in a scratch pocket, taken on afterwards | Straight to where it was going: one move fewer, up to 0.8 mm off in the front row | Delete one method |
| **C-1885** | How far the station's height may move before the camera must be calibrated again (T-0390) | 0.15 mm | Any change, as before: five cards by hand after every measuring of the wall | One constant |
| **C-1886** | Whether the camera has a say in "one card or two" (T-0403) | Yes. One card by height but two different cards by the camera leaves both pockets in doubt, and two cards that may be the same printing must read at least 0.205 mm higher, not 0.155 | Height alone, as the task was written: simpler, but 7 silently wrong pockets in 25,440 filings at 0.050 mm instead of 0 | One method, `_one_or_two`, and one constant, `COPY_MM` |
| **C-1887** | When the new touch is made (T-0403) | Before the catalog is written, so no wrong row is ever logged and a refused command is recovered like any other | After the move is logged, with a correction: a card that does not exist would stay in the logs | `_set_down` and `_log` |
| **C-1888** | The height from before the filing, across a power cut (T-0403) | Kept in memory only; after a restart the first pocket stays in doubt and is re-verified | A new column in `service_inflight`: the row comes out right, at the price of an ICD-05 change | One column and a migration |
| **C-1889** | A card the camera cannot read the second time, when there was only one (T-0403) | Its known row goes with it to the reject tray, and the first pocket stays in doubt | A new unidentified card beside the known one, as before | One line in `_log` |
| **C-1890** | Where the mast's cables loop (T-0406) | A second, smaller chain standing beside the reach motor, on a foot over the track motor | No chain behind the lift screw: a loose bundle in 10 mm, next to a turning screw | Redraw the foot and the reach motor mount's tongue; no other print |
| **C-1891** | How the chains' ends are held (T-0406) | Two cable ties each, because no seller gives the end pieces' holes | Screws into the end pieces, once a chain is in hand | Four holes in four prints |
| **C-1892** | What pulls the track chain (T-0406) | A separate arm (P-034) screwed onto the track motor mount, printed flat without supports | One piece with the mount, which would need supports | Redraw both |
| **C-1893** | Track chain's fixed end (T-0406) | 10 mm further in, tied up under the board's deck | ICD-02's x 425 with a new hole through base 2's wall | A slot in one base and four in the deck |
| **C-1894** | What happens to an extra card left on the retrieved tray (T-0402) | The next retrieval takes it back to storage by itself, before anything else | Name it to the person and let them take it out | `retrieval.begin` and `_start`: leave `extra` empty and add a message; an hour |
| **C-1895** | When it is taken back (T-0402) | Only when a person asks for the next retrieval: nothing moves by itself after a power cut (as decided in T-0360) | At the next start, or before any job | A job of the service's own, as the column check has |
| **C-1896** | An extra card under cards that belong there (T-0402) | Those step aside to scratch and come back, however many, if scratch has room for them; else the card stays and the job says so | Leave it as soon as more than a few lie on it, to save time | One number in `retrieval.next_move` |
| **C-1897** | An extra card the new list wants (T-0402) | It stays and counts as already on the tray | Take it back and bring another copy | None worth making |
| **C-1898** | How the beam is held (T-0408) | Two M3 × 10 on washers into nuts, both on the left column | Three screws, the third from below into a thread in the beam: one more tapped hole, and hard to reach | A print of the root block and a hole in the beam |
| **C-1899** | The beam's holes (T-0408) | Round, 4.5 mm, one drill | Slots 3.4 × 4.5 filed by hand: they guide the beam a little better but do not set it square either | A new beam from the bar's rest and two holes |
| **C-1900** | Room under the tip idler (T-0408) | 0.4 mm, two print layers | 0.6 mm, which leaves 0.6 mm of plate under the nut | One constant and a print of the plate |
| **C-1901** | The belt in the 3D page (T-0408) | A closed ribbon, as before | Cut at the clamp, which would be wrong as soon as the head moves | One function |
| **C-1902** | Gate G2 after the merges of 2026-12-24 (synthesizer) (synthesizer) | Not ticked: the end-to-end run has no expected failure left (T-0402), but only ICD-03 and ICD-06 are marked ready; ICD-01 waits on T-0196, T-0247, T-0417, T-0418, ICD-02 on T-0240, T-0300, T-0417, T-0422, and ICD-04 and ICD-05 are not marked by the app lane | Freeze the six documents now and amend them as those tasks merge | A tick and one freeze commit, once the lists are empty |
| **C-1903** | New tasks this run (synthesizer) (synthesizer) | None: the reviewer made T-0407 to T-0425 and every lane holds three or more ready or in review. Kept as proposals: shutting the Pi down from the app, a HOME every so many moves (after T-0420 names the number), stored camera settings, and the service_inflight column for a height across a power cut (C-1888 stands; it can be added before the app lane marks ICD-05 ready) | A task for each proposal now, which would put fourteen in the app lane's queue | One task file each, any later run |

<!-- calls:previous -->
The run before: C-1683 to C-1849, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).
## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed.** The architecture is still behind in
five places, all in T-0200: line 40 says the lids carry about 2 kg (decided: 0.45 kg); its line on the photo
station (line 175); its cost section (about $710; the parts list says $1,285.68); its depth, which leaves out
the screen's frame (271 mm front to back as drawn); and it says the motion interface has nine commands (it
has fourteen).

Decisions and interfaces that changed since the last update (all six interface documents are still Draft):

- **ADR-0016 Amendment 3, C7 items 1, 7 and 8, and C8 (mech, cad; C-1734 to C-1738, C-1754 to C-1757):** the
  coupler one card above the motor's ring, the shaft and the lift screw cut by hand, a washer under each of
  the root block's two M3 screws. With the washers the lift plate (63 N) is again the first thing to give.
  C8's "way back", a motor with its screw in one piece, no longer answers the shaft's load.
- **ADR-0027 Amendment 5 (fw; C-1788 to C-1791):** the motors let go ten minutes into a column change and the
  machine homes afterwards; nothing is lost by it. A stalled track motor is counted, not refused.
- **ADR-0019 decision 6 and ADR-0005 Amendment 2 (elec):** dated corrections for the plug at each post's foot
  and the wire lengths; no decision changed. **ADR-0012 section 7** has rows for P-027 to P-033 (T-0371).
- **ICD-01 (mechanical):** the X home switch's striker and the left hard stop. **ICD-02 (electrical):** the
  cover loop on the drawn two-piece frame, two wires in a post, the plug, taped joints. **ICD-03 (motion),
  still marked ready:** `HOME` may take 60 s, one new status value (`track_slips`), what happens when only
  the USB cable is out; no command or error name. **ICD-04 and ICD-05 (service and catalog):** answers to
  attention items, the pocket check, `retrieve` and its estimate, `GET /events`, the kinds `take_column_off`,
  `tray_open` and `reject_tray_not_empty`, printings with real names; one new column, `service_job.detail`.
  **ICD-06 (vision), still ready:** wording on how the install ends.
- **`meta/PROTOCOL.md`:** from twelve waiting review notes the synthesizer runs before more reviews (T-0401);
  whoever changes a printed piece corrects the assembly guide's parts table in the same pull request (T-0370);
  `service moonraker` and `service install` are among the checks that must be green.

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
