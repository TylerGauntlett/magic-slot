# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-23 about 13:30 UTC, R-20261223-1241-synthesizer (48 merges by the reviewer since yesterday's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Bench work you can do now, nothing to buy** (section 4). **Yesterday's advice on B-006 is replaced:** both
   of its Part A bases were redrawn (T-0311), so print the plain base and the board base **together, from the
   same build of the files, with no supports**. A plain base printed before 2026-12-22 does not fit a board
   base printed now; if you printed one, say so and it is reprinted or the test is adjusted. B-003 has two more
   small prints (nine files; the seven old ones are unchanged, T-0312). B-004 (measure real cards, about 10
   minutes) and B-005 (the shelf joint) are unchanged. No gate (G4, G5) and no lane report is waiting for you.
   You sent no input since the last update.
2. **The parts lists changed (section 3): twelve lines added, one dropped, one swapped; needed lines $1,340.71,
   was $1,306.95; everything on the page $1,498.97, was $1,454.51**, before shipping and tax. All of it is the
   screws, washers and nuts of the retriever's cart and lift as now drawn, a dearer lift nut ($9.95 for $6.95),
   and an M3 tap only if you have none. **The design has not reached the point you named** ("fully integration
   tested and plans finalized"): gate G2 is not met and most of the fourteen order-point lines are open
   (section 3). This page will say at the top when all fourteen are met.
3. **The retriever's cart and lift are settled to the parts that are bought, and drawn (ADR-0016 Amendment 3,
   C7 items 7 to 9 and C8; T-0286, T-0318, T-0336, T-0319, T-0338, T-0290, T-0322, T-0357).** The bought wheel
   plate is 3 mm thick on its own spacers with its wheels closer together than first read, so the printed
   bridge now grips it by a stem and one M5 screw through a hole the plate already has: **you drill nothing on it**
   (start with C-1498, C-1675). The lift's plate gets two M3 threads cut with a tap (S-082, a new line). The lift's nut is a plain brass one (Pololu 2688), because a
   spring-loaded nut does not fit; its arm is one print with the block that carries the reach. The collision
   check now lists no conflict at all. Still to draw: that arm on the block (T-0365). Two things rest on a
   seller's drawing of the plate and are read on the bench before the bridge is printed (B-002 step 45).
4. **A column is now added with one tool, a 1.5 mm hex key, and every column goes on the same way (your O-5;
   ADR-0027 Amendments 3 and 4; T-0310, T-0332, T-0172).** The demo had shown that the written order could not
   be done; the order is corrected, the joint frame became two prints so the fourth column does not open the
   finished third, and the user manual has the chapters for adding and taking off a column. With the power
   on, the motors hold the retriever for ten minutes only (T-0369 settles what happens after).
5. **Every printed piece but one now prints with no supports (T-0311, T-0312):** `lanes/qa/supports.md`. The
   two bases with a deck carry it as a flat plate on three screws. The one left is the mast's cap (one
   support, 15 mm). The limits behind the table are `[assumed]` until B-006 and B-003's new ladders.
6. **The catalog service is a program you could start (T-0341, T-0352, and eight more app merges).** It answers
   over HTTP, runs intake, calibration and column jobs, pauses with the card held when a cover is lifted, puts
   back a calibration the controller lost, and takes the camera's calibration from five or more cards. All of
   it is on the simulated machine; nothing has run on a Pi. **One behaviour to know (C-1658): a few seconds
   after you push the retrieved-cards tray back in, the machine moves by itself to look at it.** One limit
   accepted on purpose (C-1603): a single card left on, or quietly taken from, a tray that was put back is not
   noticed. Override either if you disagree.
7. **Smaller merges.** The eight cover sensors are complete: the two back ones have a printed clip (T-0308),
   and a cover is noticed at 15 mm of lift, not 14 (T-0283). The cart's wall-end switch is drawn and is set on
   the bench with calipers (T-0305, T-0330). The top rail's tower end is backed by one small screw (T-0328).
   The setup guide has its chapters 2 to 4, the assembly guide builds the top rail as drawn and places the
   sensor clips (T-0162, T-0296, T-0327). Three older decisions say at the top what ADR-0027 replaced (T-0173).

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
`main` by the `demo` workflow. Its last finished run built and published the page at commit 53c22e6 (run 51328680344, 2026-12-23 about 12:30 UTC), with every merge above but the last (T-0357, which changes no drawing); a run at the newest commit was still building when this was written. This run could not open the page (the session's network refuses the address).

**What changes on the page with these merges:** the cart and the lift are the bought plates at their real size
and place, with the redrawn bridge and the plain lift nut (T-0319, T-0338, T-0322); a column goes on in the
corrected order, with the joint frame in two pieces (T-0310, T-0332); the back sensors sit in their clips
(T-0308); the cart carries its wall-end switch (T-0305); the lift's home switch sits in the drawing's own seat
(T-0338). The page is under its 3 MB limit.

**Where the page is behind the design:**

- The lift nut's arm is still a plain block round the nut (T-0365).
- The printed prop that holds things while a column goes on is not shown (T-0334). The growing wall is shown
  from two columns to three; a four-column replay is proposed, not a task.
- The wall-end switch's lever is drawn at rest while the machine counts the wall, so it passes through the
  cap's leaf in the replay (demo, proposed). The home switch's lever is shown pressed only at home (T-0218).
- Small screws (the struts', the pad screw, the bridge's) are not drawn, on purpose (C-1587); the gantry plates
  are plain plates without their holes (cad, proposed).
- The wire channels in the bases (T-0309, after your B-006), the lens polariser's holder and the light strips'
  leads (cad, proposed) are not drawn. About half of the bought parts are still plain boxes of the right size.
- The guide pages are not beside the demo yet (T-0303), and their pictures are not drawn (demo, proposed).

**Collision check:** green with **no** listed conflict (T-0322). It now also proves every wheel, the mast's cap
and both top rollers are carried across every joint between rail pieces (T-0304). Two gaps are 1.75 mm where
the project's own rule is 2.0, accepted with reasons (C-1654, C-1632). Wires and tubes are not checked, but the
camera's cable is checked against its bin on every build.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked. No headline was
added or changed by these 48 merges.** The lift nut's kind changed (plain, not spring-loaded, C-1498); the lift's
drive, which is the headline, did not. No lane has finished its tasks, so none is at "report ready for final review".

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 40 of 50 | Proposed. **Merged, ten: the service runs as a program with jobs over HTTP; the cover pause; the camera's calibration; lost calibration put back; trays put back off their seat.** Next: answering a waiting job over HTTP (T-0359, in review), the catalog's read routes (T-0351), the install on the Pi (T-0354), then the client that drives the real controller (T-0353). Look first at C-1658, C-1603 | not yet |
| [bom](../lanes/bom/RECORD.md) | 18 of 21 | Proposed. **Merged, three: every fastener of the cart and lift, the plain nut.** Totals in section 3. Next: fewer sellers (T-0214), the cover wire and its tape (T-0284), thread locker (T-0350). Look first at C-1471 | not yet |
| [cad](../lanes/cad/RECORD.md) | 46 of 51 | Proposed. **Merged, ten: the cart bridge and lift side as built; the joint frame in two; the bases and frames without supports; the wall-end switch; the sensor clip.** Next: the nut's arm on its block (T-0365), rail snaps that can bend (T-0333). Look first at C-1654, C-1632 | not yet |
| [demo](../lanes/demo/RECORD.md) | 18 of 22 | Proposed. Nothing of its own merged; the page follows cad. Next: labels and the home switch's lever (T-0218), proof that no moving part is left out (T-0222), the guide beside the demo (T-0303), the prop (T-0334) | not yet |
| [docs](../lanes/docs/RECORD.md) | 14 of 18 | Proposed. **Merged, four: setup chapters 2 to 4, the top rail as drawn, the sensor clips, adding and removing a column.** Next: the bridge, mast and mount steps (T-0292, in review), lines other merges left (T-0301), the guides' own tests run automatically (T-0370). Look first at C-1524 (the rail is lowered as one set), C-1315 | not yet |
| [elec](../lanes/elec/RECORD.md) | 16 of 20 | Proposed. **Merged: its cable scripts are run by the automatic checks (T-0283).** Next: the post's wires and the camera cable's route in the wiring document (T-0289, in review), the station's lights (T-0240), reaching the Pi's plugs (T-0300), an added column's sensor wires (T-0362). Look first at C-1468 | not yet |
| [fw](../lanes/fw/RECORD.md) | 27 of 32 | Proposed. **Merged, four: the motion interface is marked ready to freeze; the guide release is pinned.** Next: the install run in the Pi's system image (T-0213), the board's firmware as a download (T-0356), the ten-minute motor hold (T-0369). Look first at C-1302 | not yet |
| [mech](../lanes/mech/RECORD.md) | 32 of 35 | Proposed. **Merged, eight: the cart bridge's grip, the lift plate, the plain nut and its arm, the top rail and wall-end switch in the interface document.** Next: the base check (T-0186, in review), the tower standing low (T-0247), a stall at speed (T-0358), the current read from its file (T-0372). Look first at C-1498, C-1675, C-1677 | not yet |
| [qa](../lanes/qa/RECORD.md) | 24 of 28 | Proposed. **Merged, three: the pick-rig page brought to the design; time for the collision check.** Next: thresholds for the new bench rows (T-0239), the bench marks held to their scripts (T-0321), a cold read of the setup guide (T-0355). Look first at C-1449 | not yet |
| [sim](../lanes/sim/RECORD.md) | 30 of 33 | Proposed. **Merged, three: one simulated machine, not two; every wheel proven across every rail joint.** Next: the last case the simulated machine answers differently from the firmware (T-0367), the scratch pockets (T-0196). Look first at C-1541 | not yet |
| [sys](../lanes/sys/RECORD.md) | 15 of 18 | Proposed. **Merged: three older decisions pointed at ADR-0027; the list of checks that must be green (T-0173).** Next: the architecture's cost and depth (T-0200), part numbers and the freeze plan's settled rows (T-0371). Look first at C-1668 | not yet |
| [vision](../lanes/vision/RECORD.md) | 17 of 21 | Proposed. **Merged: the vision interface is ready to freeze with nothing left on its list (T-0294).** Next: a camera job that fails when it should (T-0221), the station's offset and the calibration (T-0325). Look first at C-1457 | not yet |

**Gate G2 (the agents' own) is not met (C-1679).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: the whole-process run is green and the collision check lists no conflict; one
case is still tested only against the real firmware (T-0367), and the full set must be shown again at one
commit. On the second: two of the six documents are marked ready (motion ICD-03, vision ICD-06); the mechanical
one needs two tasks (T-0196, T-0247), the electrical one three (T-0289 in review, T-0240, T-0300), and the
service's two (ICD-04, ICD-05) are still gaining names as the HTTP routes are built.

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-22, about 11:30 UTC)** (`python3 lanes/bom/build_bom.py --changes 6ead9e82`; T-0285, T-0320, T-0337):

- **Added, twelve lines, all at Zoro, $44.31:** F-017 M2.5 × 10 countersunk screws ($4.99), F-018 M2.5 thin nuts
  ($2.99), F-019 M2.5 × 6 socket screws ($4.25), F-020 M5 × 20 socket screws ($3.79), F-021 M3 × 8 socket screws
  ($1.29), F-022 M3 washers ($1.39), F-023 M5 washers ($1.59), F-024 M4 × 10 button-head screws ($5.89), F-025 M4
  nuts ($1.15), F-026 M5 × 20 button-head screws ($3.59), F-027 M5 nuts ($2.69): one pack each, for the cart
  bridge, the lift plate, the reach motor's mount and the lift's stop. And **S-082, two M3 hand taps ($10.70),
  only if you do not own one** (it cuts two threads in the bought lift plate).
- **Dropped, one line:** F-013, the M3 × 14 countersunk screws ($2.85); the joint they were for is gone.
- **Swapped, one line:** S-021, the lift's nut: a plain brass nut from Pololu ($9.95) in place of the
  spring-loaded one from ZYLtech ($6.95). The seller count stays 31.
- **Wording only, no price:** eight lines now name more places they are used (F-003, F-004, F-006, F-007, F-008,
  F-009, F-011, S-071), and S-024, the wheel-and-plate kit, says exactly which screws and spacers the design
  rests on. The register has 102 rows, was 91.
- **Queued, and it may change lines:** thread locker for two joints (T-0350); the tape that holds the cover
  wire and the reed clip in the add-on's printed list (T-0284); a plug for an added column's sensor wires
  (T-0362). No Zoro page read states stock, so each Zoro line is checked in the cart.

**The design has not reached the point you named: gate G2 is not met and the order-point script finds 1 of the 14 lines met, 7 not met and 6 it leaves to a person or to the hand-started job.**

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,306.95 | **$1,340.71**, all in O-003 |
| Only if you do not own one | $5.86 | **$16.56** (the taps) |
| Optional lines | $141.70 | $141.70 |
| Everything on the page | $1,454.51 | **$1,498.97** for 99 lines, before shipping (about $290 `[assumed: $10 a paid parcel]`, 31 sellers, 2 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,251.92 for 77 lines | **$1,285.68 for 87 lines**; 3 decided lines unpriced, so not yet a total |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 50 lines, $958.91 | 50 lines, **$961.91**, 24 sellers |
| One more column, as a kit | $62.98; $95.94 alone | $62.96; $95.94 alone |

**How sure the prices are.** The new lines were read on 2026-12-22 and 23; no older price was re-read this run.
The oldest read (2026-12-04) passes 30 days on 2027-01-03, eleven days from now; from then every line older
than 30 days is re-read before ordering. The reed sensor's US price is listed under "Re-read before ordering".
Forty-eight prices ($556.76) rest on one session's read, because those sellers' pages refuse the automatic
reader. The wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974); its substitute is a plate
with wheels, and the row says what to buy with it. The grey spool's substitute was not re-read (C-1187; T-0214).

**Decided and still unpriced, three lines** (the page lists them under "Not priced yet"): the cord grommet (cad
makes its hole round first); PLA filament other than the grey (about 3 kg at the assumed fill, under 9 kg if
printed solid; yesterday's "under 5.6 kg" was wrong and a check now holds the figure to the drawing; $22.99 a
kilo read); one spool of PETG (no page showed a price to a reader). Tools the guides ask you to own, not
lines: a multimeter, feeler gauges (0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys
including 1.5 mm, calipers. The cart bridge no longer needs the 3.2 mm drill bit and countersink; the guide's
tool table still lists them until T-0292 merges.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. The "Script" column is what `python3 meta/order_point.py` printed on this run's tree. The
hand-started job has run once on `main` (T-0225: run 48686220295 at commit bb880b3) and not since. It reports;
it declares nothing.

| | Line | Script | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: two of six interface documents are marked ready; three conflict rows are open in the freeze plan (5, 8, 18), two of them settled and waiting to be closed (T-0371) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | met at commit bb880b3 in the recorded run (T-0225); run again at the commit that is declared |
| OP-3 | No part is a box | by hand | not met. Drawn since the last update: the cart bridge, the lift side, the wall-end switch, the sensor clip, the struts. Not drawn: the nut's arm (T-0365), the channels in the bases (T-0309), the polariser's holder and the strips' leads (cad, proposed) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model; the lift nut is a model now (T-0322) |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo (T-0197 takes the travel height) |
| OP-6 | The full collision check, bought parts included | not met | the list of accepted conflicts is empty on `main` (T-0322); the script judges it from the hand-started job's output at the declared commit |
| OP-7 | The demo shows everything you asked for | not met | every task named in your changes' table is merged; one lane report (sys) still carries a "not yet shown in the blueprint" note |
| OP-8 | One priced parts list, read within 30 days | not met | 3 lines unpriced: the grommet, the rest of the PLA and PETG by mass; the reed sensor's US price is marked to re-read |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder; the supports table covers every piece and all but one print bare (T-0311, T-0312) |
| OP-10 | Firmware and Pi software at draft in the release folder | not met | the install pins the guide pages (T-0299) and has not run in the Pi OS image (T-0213); the service is a program (T-0341) with no install script yet (T-0354); the board's firmware has no download address (T-0356) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: the top rail, the sensor clips, setup chapters 2 to 4, adding a column. Not written: the bridge, mast and mount steps (T-0292, in review), the lid sensors and the frame in two pieces (T-0345), the deck plates and first-power check (T-0301). No cold read by a second reader (T-0355) |
| OP-12 | The bench tests can start the day parts arrive | by hand | the pick-rig page now matches the design (T-0288, T-0344); the photo station's rows and several new rows have no thresholds yet (T-0239) |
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

**Do not print yet:** the block that carries the reach and the lift nut (P-028; T-0365 is still joining the
nut's arm to it) and the cart bridge (P-030; it is printed after B-002 step 45 reads the bought plate).

After you order: **B-001** (recognition; three prints, the frame from files made after 2026-12-22, T-0312) and
**B-002** (pick rig, both stages; its page changed in two merges, so a printed copy is stale: step 45 now reads
the bare wheel plate and drills nothing, and the pick head's mount is printed from files made after
2026-12-22). Neither page has a verdict. Stage 1 also needs five small printed parts (T-0060) and assumes a
soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board and a scale that reads to 5 kg.

Proposed and not yet written into a page (T-0239 takes most): the camera cable's bends; the lift nut's size
with calipers, before P-028 is printed; whether the cup lifts or holds on a bare tray floor; Stop now with a
move in flight; how far a tray sits off its last seat when put back (±0.5 mm is `[assumed]`, and the service
now relies on it); the friction that holds the block on the lift plate; the micro-switch's hinge.

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-1468 to C-1682 are the newest (the reviewer's 48 merges and this run's four); start with C-1498 (the lift's nut is plain, not spring-loaded), C-1675 to C-1677 (the nut's arm is one print with its block, and a stall at full current lets it slip a quarter millimetre), C-1524 (the top rail is lowered onto the wall as one set), C-1658 (the machine moves by itself after the retrieved tray is shut), C-1603 (one card left on a tray that was put back is not noticed), C-1654 and C-1632 (two gaps of 1.75 mm where the rule is 2), C-1587 (small screws are not drawn in the demo), C-1668 (every automatic check must be green unless listed as advisory).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-1683 to C-1687** | Where the tower base's wires run, how much room they keep, and what the check does with what it finds wrong (T-0186) | See [`CALLS.md`](calls/CALLS.md) | – | Little, but moving the deck's post (C-1686) reprints a base and its deck |
| **C-1688** | How a lid sensor's solder joints are insulated (T-0289) | Two turns of polyimide tape, so they lie flush in the 1.5 mm channel | Heat-shrink as before, with a deeper pocket cut in the strut: tougher, but it changes a printed part | One cut in `build_strut()` and one line in ICD-02 |
| **C-1689** | Where the wire runs in a base (T-0289) | x0 + 210, 6 mm inside the base | On the seam like the frame's channels: straight, but between two bases' side walls | One constant; nothing is drawn yet |
| **C-1690** | Slack in the strut's two wires (T-0289) | 30 mm each, counted in the cut length | None, relying on the 100 mm end allowance | One constant |
| **C-1691** | The post's channel, now for two wires (T-0289) | Left at the drawn 4.2 mm | Narrow it to 3.0 mm: one size everywhere, but every frame changes | One number in `CH_WIRES`, three reprints |
| **C-1692** | How the cart's work is split over chapters (T-0292) | Chapter 2 is the track motor and bridge on the bench; chapter 4 the mast, lift motor and rail. The rail moves from chapter 2 to 4, so the cart goes in after the electronics of chapter 3 | A new chapter, which renumbers every later one | Move the steps; numbers are free until the first build |
| **C-1693** | When the coupler goes on (T-0292) | Before the motor goes under the shelf | After, as C7 item 7 says, if its screw can be reached | Swap two steps |
| **C-1694** | The lip's left-hand M4 (T-0292) | Last, after the eccentric spacers are set, as T-0357 (#445, in review) corrects C7 item 8 | With the other one, as item 8 reads on `main` | Move one step |
| **C-1695** | Evidence tags in the new chapters (T-0292) | One line a chapter that names the steps it covers | A tag on every figure, and a higher limit in the release check | Split the lines; raise one number |
| **C-1696** | Parts table rows owned by T-0301 and T-0345 (T-0292) | Added now, so that the tests pass; their steps are left to those tasks | Leave the tests red | None |
| **C-1697** to **C-1704** | What the app's answers do: a doubt is written at once, a long answer is accepted after 2 s, a check waits while a tray is out (T-0359) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1705** | When each strut goes on (T-0345) | On the bench, before its frame is pressed onto the rail: the wires' groove is on the strut's underside, so it can only be taped and checked with a straight edge while the frame is upside down; and the set then stands on posts and struts instead of leaning forward | After the rail is lowered, as when a column is added: each strut is steered alone, but it has to be wired hanging over the machine and small screws can fall in | Move three steps |
| **C-1706 to C-1709** | How the lid sensors are held and tested while the rail is lowered (T-0345) | See [`CALLS.md`](calls/CALLS.md) | – | A step or two of the guide |
| **C-1710** | What presses the switch (T-0373) | The bought cart plate's own edge | A printed striker on the cart bridge, or the lever turned for a cam to ride over | Reprint the tower base; the cart is untouched |
| **C-1711** | What takes up the cart's run after the trip (T-0373) | A bending printed stem with a nib that shields the lever | A bent leaf on the cart (one more part), or slower homing, which does not close the budget | Reprint the tower base |
| **C-1712** | A hard stop at the home end (T-0373) | Added: a post in the same print, matching the one at the wall's far end | None: a switch that never trips ends with the lift motor on the tower's wall | Leave the post out of the drawing |
| **C-1713** | The gauge for setting it (T-0373) | A Magic card (0.305 mm) | A 0.30 mm feeler blade | None |
| **C-1714** | Where the switch reaches above the base (T-0373) | 6.65 mm up into the open tower | Hinge down, which puts the hinge in the rear wheel's way; laid flat, where a straight edge meets the hinge before the tip on a low switch | Reprint the tower base |
| **C-1715 to C-1719** | Which restart clears a Klipper fault, how long it waits, and where its reason shows (T-0349) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1720** | Where names come from (T-0351) | The recognition index already on the Pi (name, set, number) | Load Scryfall's whole card file (420 MB), which also has release dates and Oracle ids | A loader; the rows are overwritten |
| **C-1721** | What a search matches (T-0351) | Any part of the name, ignoring capitals, accents and curly quotes; alphabetical | Best match first, or whole words | A few lines |
| **C-1722** | Several copies of one printing, one of them a guess (T-0351) | The whole row says "one of N printings", so it never claims too much | Two rows for one printing | The query and the app's row |
| **C-1723** | Cards in a column still being checked (T-0351) | Counted as "not connected", as the retrieval estimate does | Counted as available | One word in the query |
| **C-1724** | A deck with every card back (T-0351) | Leaves the list, and opening it says it is no longer there | Listed with 0 cards | One query |
| **C-1725, C-1726** | Review's number, and how long an old calibration failure shows (T-0351) | See [`CALLS.md`](calls/CALLS.md) | – | One line |
| **C-1727** | A check stopped by a jam, a cover or a fault (T-0366) | Goes on by itself with the rest of the pocket; the cards already set down become a second doubted pocket | Ends, and the person asks again | A few lines |
| **C-1728** | How often one check may start over (T-0366) | Three times, then it gives up | Until no empty pocket is left | One number |
| **C-1729** | A doubted tray (T-0366) | Only "it is right" is offered: the person can see the cards | The machine checks the retrieved tray too | One condition, and a test with that tray |
| **C-1730** | No two empty pockets (T-0366) | `wall_full`, "the machine is full", with its own message | A new error code | One code in ICD-04, `openapi.yaml` and the app |
| **C-1731** | Cards of a doubted scratch pocket (T-0366) | Go to the storage pocket each came from | Back into the scratch pocket | One function |
| **C-1732, C-1733** | Cancelling a check, and its progress bar (T-0366) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1734** | How the shaft and the lift screw fit in one 25 mm coupler (T-0374) | Cut the lift motor's shaft to 15.5 mm by hand | A motor with its lead screw in one piece (no coupler, no cut), not priced | Another motor and nut, new places for both; before the order nothing is lost |
| **C-1735, C-1736** | Where the lift coupler stands, and its gauge: one Magic card (T-0374) | See [`CALLS.md`](calls/CALLS.md) | – | One figure |
| **C-1737** | What carries the lift's weight (T-0374) | The lift screw stands on the shaft's end | The coupler carries it, and gives like a spring | One step in the guide |
| **C-1738** | The flange's Phillips screws (T-0374) | Kept, with the driver held by its bare shank | Socket countersunk M2.5 × 10 with a 1.5 mm key | One line of the register |
| **C-1740** | Another Debian or a 32-bit system (T-0213) | The install refuses before changing anything | Warn and go on (it would fail at the Python packages) | Remove one check, and pin files for the other Python |
| **C-1739, C-1741, C-1742** | How the install is tested and its packages pinned (T-0213) | See [`CALLS.md`](calls/CALLS.md) | – | Little: build set-up only |
| **C-1743** | First release tag (T-0213) | At gate G3 | A tag now | One command, and `--branch` in the guide |
| **C-1744** | How a column's sensor wires join its base (T-0362) | A small plug at the post's foot, pushed together by hand | A long loose harness with no plug: no part to buy, but base and post are tied together while the bins go in | One pocket in the post, one line in the parts list |
| **C-1745** | More soldering at the bench (T-0362) | 12 more joints, about 76 in all | Fewer joints with crimped plugs, which need a crimping tool | Buy other leads; no printed part changes |
| **C-1746** | Which plug (T-0362) | Molex PicoBlade, thin enough for the 6 mm post, a few dollars a column | JST PH at about $1.50 a pair, with the post made thicker and the machine deeper | A new pocket and the post reprinted, three in the MVP |
| **C-1747** | Tower and cap (T-0362) | No plug; wires soldered at both ends at the bench | A plug there too, so every sensor is alike: two more parts and more soldering | Add the plugs; there is room in the corners |
| **C-1749** | `HOME`'s time limit (T-0353) | 60 s | One longer limit for every command, so a dead link would take longer to show | One number and one ICD row |
| **C-1750** | A command that finds Moonraker without Klipper (T-0353) | Counts as refused by the firmware: the service waits for Klipper, homes and goes on | `link_lost`: a person must answer after every restart of Klipper's process | One line in `moonraker.py` |
| **C-1751** | A stop that finds no Klipper (T-0353) | Sent again for up to 10 s, then `link_lost` | Report success, since nothing answers: wrong if only Moonraker had restarted, because Klipper then keeps moving | One loop |
| **C-1748, C-1752, C-1753** | How the client is tested, and the pocket table split off (T-0353) | See [`CALLS.md`](calls/CALLS.md) | – | Little: test set-up only |
| **C-1754** | A head caught at 50 mm/s only just holds (T-0358) | A washer under each of two screws | Lower the lift's travel speed to about 40 mm/s: slower on every level change | One constant in `cad` before printing; one in `machine.cfg` at any time |
| **C-1755** | The lift rests 11.7 N on a motor given 10 N by some makers (T-0358) | Accept it and watch the motor on the bench | A thrust bearing under the lift screw: there is 0.3 mm of room, so the base would change | A new motor, about $13, if it wears; a redrawn base for the bearing |
| **C-1756** | Whether to buy a motor with its lead screw in one piece (T-0358) | No: it takes no more along its shaft | Buy it, and save the cut and the coupler | Another motor and nut, new places for both |
| **C-1757** | What B-002 reads (T-0358) | The slow stall, with a lower limit | A stall at speed on a load cell | One step and a sensor to buy |
| **C-1758 to C-1760** | How the simulator is asked for a move no command asks for, and who corrects ICD-03's text (T-0367) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1761 to C-1764** | How the X home switch's nuts, wires and fillets are drawn, and how the sweep takes a contact on purpose (T-0379) | See [`CALLS.md`](calls/CALLS.md) | – | Reprint the tower base (before it is printed: nothing) |
| **C-1765 to C-1767** | A calibration file damaged by a power cut: every one kept, and only the Pi's log says so (T-0348) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1768 to C-1773** | The service's install: port 80, off until it can run the machine, five restarts at most (T-0354) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1774 to C-1780** | Bringing a list out: after a power cut ask again, a cancel tidies up first, delivered cards are not photographed (T-0360) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1781 to C-1783** | How the lift nut's arm and its washers are shown in the drawing (T-0365) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1784 to C-1787** | "Empty a column" waits until the column is off, finds out by touch which one went, and asks one question (T-0361) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines; text for the words |
| **C-1788 to C-1791** | The motors let go ten minutes into a column change; a stalled track motor is counted, not refused (T-0369) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1792 to C-1795** | Whoever changes a printed piece corrects the guide's parts table; calibrate again after a new suction cup or a restored catalog, cards left in (T-0370) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1796 to C-1798** | How the printed-part numbers and the interfaces' old count are written down (T-0371) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1799 to C-1805** | How the beam, reach belt, pick head and lift screw go together by hand; the belt has no tensioner, the head's third screw is left out (T-0375) | See [`CALLS.md`](calls/CALLS.md) | – | A step or two of the guide |
| **C-1806 to C-1811** | How an open page hears of changes: a look every half second, whole objects, the full picture on each connection (T-0376) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1812 to C-1816** | How the home switch at the left end is fitted and set: with a strip cut from a spare card, checked with paper (T-0380) | See [`CALLS.md`](calls/CALLS.md) | – | A few steps of the guide |
| **C-1817 to C-1818** | How strictly the order point reads what the service still lacks (T-0387) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1819** to **C-1823** | A tray pulled out under a held card: the card goes down as soon as the tray is in, with no button, even if the job was cancelled (T-0377) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1824** to **C-1829** | Where the switches' soldering, the 24 V run and the lever joins stand in the assembly guide, and how the reader tells the wires apart with a meter (T-0378) | See [`CALLS.md`](calls/CALLS.md) | – | Free until the first build; a script |
| **C-1830** to **C-1833** | An emptied reject tray: known cards count as checked out until fed in again, unread ones leave the catalog; if only some were taken it asks, and adding cards waits (T-0382) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1834** to **C-1840** | The cover sensors' wires in the assembly guide: made at the bench in a new chapter 1, so later chapters move up by one (T-0385) | See [`CALLS.md`](calls/CALLS.md) | – | Free until the first build; a script |
| **C-1841 to C-1844** | How lists of cards are tried in the simulation: the service's own job runner, and one known fault kept as a test that must fail until it is mended (T-0389) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-1845 to C-1846** | From 12 waiting review notes on, the synthesizer runs before any more reviews, so this page is kept short; reviews wait if it cannot run (T-0401) | See [`CALLS.md`](calls/CALLS.md) | – | One number |
| **C-1847** | Whether gate G2 can be ticked (24 December) (synthesizer) | No. Four of six interface documents are not marked ready, and the whole-process run holds one fault as a test that must fail (T-0402). Its first criterion is read as error names agreeing between the simulated machine and the firmware, which they now do; nine refusal texts that are not compared do not hold the gate | Tick it on the green run alone, or hold the gate for the nine texts too | Nothing: the gate is ticked in one commit when both criteria hold |
| **C-1848** | The touch-noise band of 0.030 to 0.050 mm passes only with three-sample touches, which the service does not send (T-0389) (synthesizer) | No task yet: T-0403 first makes a card filed twice visible, and the service gets three-sample touches only if bench test B-002 step 11 reads in that band | Send three samples on every touch now: safer, and about three times the touch time on 100 cards | One app task; nothing built depends on it |
| **C-1849** | Which follow-ups of the 34 notes become tasks now (synthesizer) | Two: the cable chains drawn with their ends (T-0406, cad), because the order buys them and nothing places them, and one sentence of the motion interface before its freeze (T-0405, fw). Stale lines go into T-0220 and T-0372. Photos in Review, the app shell and the rest stay proposals: app already has twelve ready tasks | A task for each proposal | Create the task later; the proposals stay in the inboxes |

<!-- calls:previous -->
The run before: C-1468 to C-1682, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).
## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed.** The architecture is still behind in
five places, all in T-0200: line 40 says the lids carry about 2 kg (decided: 0.45 kg); its line on the photo
station (line 175); its cost section (about $710; the parts list says $1,285.68 and rising); its depth, which
leaves out the screen's frame (271 mm front to back as drawn); and it says the motion interface has nine
commands (it has fourteen).

Decisions and interfaces that changed since the last update (all six interface documents are still Draft):

- **ADR-0016 Amendment 3, C7 items 7 to 9 and C8 (mech; C-1498, C-1675 to C-1678):** how the cart and lift are
  built on the bought plates, nothing drilled; the plain lift nut and its arm. The first thing to give if the
  lift stalls is at 60 N, against about 51 N of push; two sentences of the ADR still say 63 (T-0372).
- **ADR-0027 Amendment 3 (T-0310) and Amendment 4 (T-0332):** the order a column goes on, and the joint frame as
  two prints. Its sentence that the motors hold the retriever meanwhile is true for ten minutes (T-0369, C-1680).
- **ADR-0002, ADR-0003, ADR-0018** say at the top what ADR-0027 superseded (T-0173); no decision was rewritten.
  ADR-0013 and ADR-0019 had figures and a quote corrected (T-0283).
- **ICD-01 (mechanical):** the top rail, the lids and covers, the Z home lead-in (4.7 mm) and the wall-end
  switch as drawn. **ICD-02 (electrical):** a cover is noticed at 15 mm; a check holds its lengths to the scripts.
  **ICD-03 (motion): marked ready to freeze**; the move command refuses the photo station's two positions.
  **ICD-04 and ICD-05 (service and catalog):** the HTTP jobs, the cover pause, the tray looks, the kept
  calibration; new tables `service_job` and `service_tray_look`. **ICD-06 (vision): ready to freeze.**
- **`meta/PROTOCOL.md`** names the checks that must be green before a merge (T-0173).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
