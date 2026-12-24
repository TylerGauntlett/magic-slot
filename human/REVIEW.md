# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-24 about 15:30 UTC, R-20261224-1449-synthesizer (12 merges by the reviewer since this morning's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing new needs your hands or a decision.** No gate (G4, G5) and no lane report is waiting for you. You
   sent no input since the last update. The bench work you can do with nothing bought is the same four pages
   (section 4): B-004, B-005, B-003 and B-006 Part A. **One caution on B-006 Part A: if you have not printed the
   two bases yet, wait for T-0412** (in review today). It changes how the control board's tray is held in the
   board base and widens the slot for the Pi's cord, so that base's file is about to change. The joint the test
   measures is not touched; a pair already printed is still a fair test.
2. **The parts lists did not change (section 3): needed lines $1,340.71, everything on the page $1,498.97**,
   before shipping and tax; no line was added, dropped or swapped by these 12 merges. The tool list on the
   order page grew by a second Torx screwdriver (for the M2.5 screws). Several open tasks will add or change
   small lines before the order, and **one line is known to be wrong: the cable chain (S-039) has closed
   links, so a cable with its plug on cannot be laid in, and it does not fit the smaller of the two loops
   (T-0423 replaces it).** **The design has not reached the point you named** ("fully integration tested and
   plans finalized"): gate G2 is not met and most of the fourteen order-point lines are open (section 3). This
   page will say at the top when all fourteen are met.
3. **Calls in these merges you may want to know about, each one you can override (section 5):**
   - **After a jam that stalled the cart's motor, the machine measures all its pockets again by itself, 9 to 20
     minutes, without asking (C-1881 to C-1883).** A running job waits and then goes on. It asks you after two
     tries of its own.
   - **A card nobody asked for, left on the retrieved tray, is taken back to storage by the next retrieval
     before it brings anything out (C-1894, C-1895).** Nothing moves by itself after a power cut.
   - **The reach belt is tightened by sliding the beam on two screws and judged by ear, with a phone's tuner on
     the plucked belt (C-1854, C-1855, C-1898).** A luggage scale is the fallback.
   - **The mast's cables loop in a second, smaller cable chain beside the reach motor (C-1890), and all four
     chain ends are held by cable ties (C-1891)**, because no seller's page gives the end pieces' holes.
   - **Every soldered switch lug is wrapped in two turns of polyimide tape (C-1872); the tray switches' wires
     are joined in the lift tower by lever connectors (C-1873).** Four packs of connectors, not three (C-1875).
   - **To turn the machine off, the manual says to pull both plugs (C-1880).** A shutdown from the app is
     proposed, not yet a task.
4. **Both faults the whole-process run found this morning are mended (T-0402, T-0403).** A height read one
   card too high can no longer put a card in the catalog twice: the camera and a second touch decide whether
   there was one card or two before anything is written. The extra card on the retrieved tray is item 3. The
   whole-process run now passes with no known fault held as a test that must fail.
5. **Writing the guide and drawing the last parts found six more places where the machine could not be built
   as drawn, all tasks now, none bought yet:** the lift's home switch cannot be screwed on or set (its screw
   heads stand 2 mm from the beam's edge; T-0418); the reach's home switch has no drawn seat (T-0417); the
   board tray's screws are longer than the tray and floor together and the Pi cord's slot is smaller than its
   plug (T-0412, in review); the pump's maker hangs it in rubber bands where we drew four feet (T-0413, after
   the pick-rig bench test); the tray switches' wires have no way out of the input/output bin (T-0415); and
   the cable chain above. Mended in these merges: the reach belt's tension, its clamp and the beam's screws
   (T-0391, T-0392, T-0408), the two cable chains' drawing (T-0406), four wiring questions (T-0400).
6. **The service is one part short of running on a Pi.** The camera adapter is written (T-0396) and the
   pocket table is one file the service and the simulation both read (T-0386). Left: the tray switches and
   vacuum sensor (T-0395), after a repair to the wall's width in the real client (T-0407, in review). Nothing
   has run on a Pi or with a real camera.
7. **The assembly guide has 23 chapters (0 to 22).** New: chapter 4 puts the electronics into the two bases;
   the control board gets its first power on the open bases, with nothing else connected (C-1876); chapter 21
   sets the lift stop. Open marks stand where a part cannot be built yet (item 5), at the air tubes and at
   the cable chains. The belt's steps are wrong until T-0409. Nobody has read it cold yet.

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

10. **Your request of 2026-12-24: a playground, to use the machine before building it.** Recorded and built by
    human-assist R-20261224-1913 (ADR-0030). Your words:

    > "Further improve the demo to offer as-close-as-possible experience to using thre final product. This could be an
    > alternative, interactive mode (possibly selectable via a toggle in the top right?). if the complexity for such a
    > runmode is too high, it could also be it's own playground sub app. When in this mode, you'd be able to use the
    > system as you would in real life. This includes allowing you to select a subset of cards, add them to the feed
    > input, start the storage/sorting, then use a fully working 1:1 interactive app (the same that a user would use in
    > the final product from a remote source) to see the cards entered and return back specific selected cards. The goal
    > is to have a fully virtualized env (beyond the existing integration demo env) provide a e2e experience of having
    > and using such a machine with total flexibility offered by actually using such a system"

    **What there is now:** https://tylergauntlett.github.io/magic-slot/play/ once this merges and `main` is published,
    behind a Walk-through / Playground switch at the top right of the demo. The machine in it is the repository's
    service on the twin, running in your browser; the app in the phone is new (`software/app/web`, from the wireframes)
    and is the one the Pi now serves at its own address. First steps and what is not real: `demo/play/README.md`.

    **Calls you can override** (all in ADR-0030): its own page, not a mode of the replay; the app polls once a second in
    the playground and reads `/events` on the Pi; cards are stand-ins with the real names of the three decklists in the
    repository, set `PLAY`; a new machine starts empty and uncalibrated, so the first job is "Calibrate the camera", as
    it will be on yours. **Checked in CI, not from the session:** the page's download of Pyodide from its CDN. The session could not reach
    it and ran the page against a local copy of the same release; the `demo` workflow's browser test then ran a whole
    session against the CDN on pull request #539 and passed (run 51658755705).

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. **To use the machine instead of
watching it: https://tylergauntlett.github.io/magic-slot/play/ (section 0, item 10).** The page is published from
`main` by the `demo` workflow. Its last finished run built and published the page at commit 13369cc (run 51591188842, 2026-12-24 about 13:06 UTC). **That is before the cable chains (T-0406) and the belt's clamp (T-0408) merged**; four runs after it were cancelled by the next merge, as they are, and the run at the newest commit (51608098359) was building when this was written. When it finishes the page shows both. This run could not open the page (the session's network refuses the address).

**What changes on the page with these merges:** both cable chains, link by link, rolling as the cart and the
lift move, with the two new printed pieces that hold them (the loop arm and the mast loop's foot); the reach
beam on two screws with its ribbed belt clamp; the pick head's screws at the lengths that are bought.

**Where the page is behind the design:**

- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The lift's and the reach's home switches are drawn where they cannot be fitted or have no seat (T-0418, T-0417).
- The board tray's fixing, the pump's seat and the tray wires' way out are as before (T-0412, T-0413, T-0415).
- The printed prop that holds things while a column goes on is not shown (T-0334). The growing wall is shown
  from two columns to three; a four-column replay is proposed, not a task.
- The wall-end switch's lever is drawn at rest while the machine counts the wall (demo, proposed). The home
  switch's lever is shown pressed only at home (T-0218).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug (T-0309, after your B-006), the lens
  polariser's holder and the light strips' leads (cad, proposed) are not drawn. About half of the bought parts
  are still plain boxes of the right size.
- The guide pages are not beside the demo yet (T-0303); the guide's new steps ask for pictures nobody has drawn yet (demo, proposed).

**Collision check:** green with **no** listed conflict, the two cable chains now included over the whole
travel at two, three and four columns. Its tightest pass is 0.2 mm, between the mast's chain and the end
cap's top gusset, only with the cart against its hard stop, and it rests on a chain outline taken from
another seller's page. Wires and tubes are not checked; how the free-standing chain behaves is not shown.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
changed in these 12 merges. No lane has finished its tasks, so none is at "report ready for final review".

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 55 of 65 | Proposed. **Merged, four: the pocket table from one file, a new calibration after a stalled track motor, one card or two, the extra card on the tray.** Next: the real client's wall width (T-0407, in review), the Pi's inputs (T-0395). Look first at C-1881, C-1894, C-1886 | not yet |
| [bom](../lanes/bom/RECORD.md) | 18 of 23 | Proposed. Nothing merged; the lists are unchanged. Next: the idlers' shim (T-0410, in review), cable chains that open (T-0423), the cover wire and connectors (T-0284), thread locker (T-0350) | not yet |
| [cad](../lanes/cad/RECORD.md) | 51 of 59 | Proposed. **Merged, three: the pick head's and beam's screws, both cable chains, the belt's clamp and the sliding beam.** Next: the board tray (T-0412, in review), the tray wires' way out (T-0415), the lift's home switch (T-0418). Look first at C-1890, C-1891, C-1898 | not yet |
| [demo](../lanes/demo/RECORD.md) | 18 of 22 | Proposed. Nothing of its own merged; the page follows cad. Next: labels and the home switch's lever (T-0218), proof that no moving part is left out (T-0222), the guide beside the demo (T-0303), the prop (T-0334) | not yet |
| [docs](../lanes/docs/RECORD.md) | 23 of 29 | Proposed. **Merged, two: mounting the electronics; first power, the lift stop and what four merges left.** Next: the wiring answers (T-0416, in review), an added column made up on the table (T-0363), the belt's steps (T-0409). Look first at C-1876, C-1880, C-1869 | not yet |
| [elec](../lanes/elec/RECORD.md) | 19 of 22 | Proposed. **Merged: the wiring questions the guide found.** Next: the cable loops as drawn (T-0422), the station's lights (T-0240), reaching the Pi's plugs (T-0300). Look first at C-1872, C-1873 | not yet |
| [fw](../lanes/fw/RECORD.md) | 30 of 34 | Proposed. Nothing merged. Next: a guide release that matches today's guides (T-0329), the board's firmware as a download (T-0356), one lock for install and service (T-0343), a sentence of the motion interface (T-0405) | not yet |
| [mech](../lanes/mech/RECORD.md) | 37 of 41 | Proposed. **Merged: the reach belt's tension, clamp and shim.** Next: the reach's home switch (T-0417), the tower standing low (T-0247), the lift's current read from its file (T-0372). Look first at C-1854 to C-1856 | not yet |
| [qa](../lanes/qa/RECORD.md) | 25 of 31 | Proposed. Nothing merged. Next: bench rows that pull the belt's clamp (T-0411), thresholds for the new bench rows (T-0239), a cold read of the setup guide (T-0355) | not yet |
| [sim](../lanes/sim/RECORD.md) | 32 of 41 | Proposed. Nothing merged. Next: interruptions with two cards on the cup (T-0421), the scratch pockets (T-0196), a stalled track at random (T-0420) | not yet |
| [sys](../lanes/sys/RECORD.md) | 17 of 20 | Proposed. Nothing merged. Next: the architecture's cost and depth (T-0200), stale lines in three decisions (T-0220). Look first at C-1902 | not yet |
| [vision](../lanes/vision/RECORD.md) | 18 of 22 | Proposed. **Merged: the camera adapter for the Pi.** Next: a camera job that fails when it should (T-0221), the station's offset and the calibration (T-0325). Look first at C-1863, C-1864 | not yet |

**Gate G2 (the agents' own) is not met (C-1902).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: the whole-process run is green at two, three and four columns with no known
fault left in it (T-0402), and the collision check lists no conflict; the full set must still be shown at one
commit. On the second: two of the six documents are marked ready (motion ICD-03, vision ICD-06); the mechanical
one needs four tasks (T-0196, T-0247, T-0417, T-0418), the electrical one four (T-0240, T-0300, T-0417,
T-0422), and the service's two (ICD-04, ICD-05) are not yet marked by the app lane.

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-24, about 08:30 UTC): no line added, dropped or swapped, no price moved.**
`python3 lanes/bom/build_bom.py --changes dde778f8` answers "no change"; the register has 102 rows. Two things on
the order page did change, neither a price: the PETG spool's line now also names the two new printed pieces for
the cable chains (154 cm3 in all, was 132; still one spool), and the tool list asks for two Torx screwdrivers
(one for the M2.5 screws of the Pi and the vacuum sensor) and scissors for cable ties.

**One line is known to be wrong: the cable chain, S-039.** Its links are closed, so a motor cable with its plug
on does not go in, and it does not fit the mast's smaller loop. T-0423 puts chains that open in the list, one
for each loop, with what holds them.

**Queued, and each may add or change a line before the order:**

- A 2-pin plug lead for each column's sensor wires (Molex 2181130204, one a column, three in the first build;
  its US price is not read yet) and the cover loop's wire lengths and tape (T-0284).
- Thread locker for the joints that take a drop, and the lift screw's row, which still says 182 mm where the
  design cuts it to 175 (T-0350). The M3 washers' count rises by two (T-0284).
- A 3 × 5 × 0.5 mm shim under each of the reach's idlers, 100 for $9.49 as read (T-0410, in review). The pick
  head's and the beam's screws need no new pack: they use lengths already bought (T-0392, T-0408).
- Eight pieces of switch wire and four packs of lever connectors instead of three, about $4.63 (T-0284).
- The beam's two M3 × 10, washers and nuts in the register (T-0350).
- Whatever holds the board tray and the pump, if it is bought and not printed (T-0412, T-0413).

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
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: two of six interface documents are marked ready; the mechanical and the electrical one wait on four tasks each (section 2) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | met at commit bb880b3 in the recorded run (T-0225); run again at the commit that is declared. Today's end-to-end run is green with no fault held back (T-0402 merged) |
| OP-3 | No part is a box | by hand | not met. Drawn since the last update: both cable chains and their ends, the belt's clamp and the sliding beam. Not drawn or not buildable as drawn: the lift's and the reach's home switches (T-0418, T-0417), the board tray's fixing (T-0412), the pump's seat (T-0413), the tray wires' way out (T-0415), the channels and plug pockets in the bases (T-0309), the polariser's holder and the strips' leads (cad, proposed) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model; the cable chains are drawn now (T-0406), from another seller's outline until T-0423 names the part |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo (T-0197 takes the travel height) |
| OP-6 | The full collision check, bought parts included | not met | the list of accepted conflicts is empty on `main`; the script judges it from the hand-started job's output at the declared commit |
| OP-7 | The demo shows everything you asked for | not met | every task named in your changes' table is merged; one lane report (sys) still carries a "not yet shown in the blueprint" note |
| OP-8 | One priced parts list, read within 30 days | not met | 3 lines unpriced; the reed sensor's US price is marked to re-read; the plug lead and the idlers' shim are not on the list yet (T-0284, T-0410); the cable chain's line is wrong (T-0423) |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder |
| OP-10 | Firmware and Pi software at draft in the release folder | not met | the firmware install now runs on the Pi's own system image (T-0213) and the service has its install (T-0354), switched off until one part exists: the tray switches and vacuum sensor (T-0395, after T-0407). The pocket table and the camera adapter are written (T-0386, T-0396). The script reads this itself (T-0387). The board's firmware has no download address (T-0356) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: mounting the electronics, first power at the board, the lift stop. Not written or behind an open mark: the belt's steps as now drawn (T-0409), the wiring answers (T-0416, in review), laying the cable chains (T-0424), the air tubes (T-0414), setting the lift's home switch (T-0419), the wires' way through the bases (T-0309), an added column on the table (T-0363). No cold read by a second reader (T-0355) |
| OP-12 | The bench tests can start the day parts arrive | by hand | the pick-rig page is behind the design in four rows (the stall limit is 5.8 kg, not 6.1; the X home switch; the lift nut's size; the mast's cable loop), has no rows yet for the belt's clamp (T-0411), and the photo station's rows have no thresholds yet (all T-0239) |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Both bases from one build of the files, no
  supports. If you have not printed them yet, wait for T-0412 (in review): it changes the board base's tray
  fixing and cord slot, not the joint.** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2), nothing bought: one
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

**Do not print yet:** the block that carries the reach and the lift nut (P-028). The nut it grips is measured
with calipers first, and the nut comes with the order (B-002; T-0239 writes the step); the block also changes
once more so that the lift's home switch can be screwed on (T-0418). The pick head and its mount changed in
today's merges (T-0392, T-0408): print both from one build of the files made after 2026-12-24. The cart bridge (P-030) is printed after B-002 step 45 reads the bought plate. The
tower's base now carries the X home switch's stem; no bench page prints it, and how far the stem bends is
first seen when it is printed for the build.

After you order: **B-001** (recognition; three prints, the frame from files made after 2026-12-22, T-0312) and
**B-002** (pick rig, both stages; its page changed in two merges, so a printed copy is stale: step 45 now reads
the bare wheel plate and drills nothing, and the pick head's mount is printed from files made after
2026-12-22). Neither page has a verdict. Stage 1 also needs five small printed parts (T-0060) and assumes a
soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board and a scale that reads to 5 kg.

**B-002's page is behind the design in four places until T-0239 and T-0411 merge (the fourth: it does not yet
run the mast's cable loop or pull the belt's clamp):** step 39 (c) says the lift may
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

**C-1850 to C-1903 are the newest (the reviewer's 12 merges and this run's two); start with C-1881 to C-1883 (after a stalled cart motor the machine measures its pockets again by itself), C-1894 and C-1895 (an extra card on the retrieved tray goes back to storage at the next retrieval), C-1854, C-1855 and C-1898 (the belt is tightened by sliding the beam and judged with a phone's tuner), C-1890 and C-1891 (a second cable chain for the mast; chain ends held by cable ties), C-1872 and C-1873 (taped lugs; tray wires joined in the lift tower), C-1876 (the board's first power on the open bases), C-1880 (off means both plugs), C-1863 (a failed camera stops the machine with the card held), C-1886 (the camera has a say in one card or two).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-1904** | What the client's wall is before a count (T-0407) | The two-column starter, as the firmware has it | An error on any read, which needs the machine's start-up and the new catalog rebuilt to do without pockets | Small: one property, but `Machine` and `open_catalog` must change with it |
| **C-1905** | Columns three and four of a new machine at its first count (T-0407) | Set up with the machine: `ready`, like the first two and as three columns were before | `uncalibrated`, so the service calibrates them by itself at once, but not the first two | One line in `wall.reconcile` |
| **C-1906** | A calibration asked for a pocket not on the wall (T-0407) | The job stops and names it | Skip it and measure the rest | One line |
| **C-1907** | Where the shims come from (T-0410) | KB-3D, $5.89 and one more parcel (about $16 landed) | VXB's kit at $49.98, no new parcel | One row |
| **C-1908** | Bought or printed (T-0410) | Bought | Three printed rings 0.5 mm thick, free and without a new seller, but thin and never tried under a bearing | One row out, one print in |
| **C-1909** | A page that contradicts itself on size (T-0410) | Trust the title, the body and the reference; the row says to check the size in the cart | Leave the row out until the seller answers | One row |
| **C-1910** | What holds the board tray (T-0412) | Two screws into the floor, which changes the board base | Posts up to the deck, leaving the base alone; the right-hand one would stand where the board's USB socket may be | Reprint the tray and the board base, or drill two holes |
| **C-1911** | How the cord's slot closes (T-0412) | A new small printed bung, pushed in from outside | A bought rubber grommet, or an open slot with a baffle behind it | One small print; the slot stays |
| **C-1912** | The plug's size is unknown (T-0412) | A slot with 1.3 mm to spare a side | Wait for a measurement | Reprint the tower base and the bung |
| **C-1913** | Pi and sensor screws too long (T-0412) | Bosses 1 mm higher, same screws | Buy M2.5 × 5 screws | Reprint one deck |
| **C-1914** | How the six lever connectors are held in the lift tower (T-0416) | Polyimide tape against the front wall, at most 15 mm deep | A printed clip in the segment: firmer, but a new piece or a redraw | One step's text, one drawn feature |
| **C-1915** | When the trays' lower wires are laid (T-0416) | In chapter 6, with the home switch's, their ends taped outside the lift tower base until step 14.4 | After the board's first power, at the end of chapter 8: fewer loose ends meanwhile, but a second wiring round | Four steps moved |
| **C-1916** | Where the power terminal's meter check stands (T-0416) | In step 5.12's "Way round", before the wires go in; the chapter is at its 12 steps | A step of its own, by splitting the chapter: clearer, but every later chapter gets a new number | A renumbering by script |
| **C-1917** | How the tray switches are watched (T-0395) | Looked at 100 times a second | Wait for the library's edge events, a little less work for the Pi | One class; the port stays |
| **C-1918** | A tray pulled and put back under a held card (T-0395) | The card waits until the tray is seen in again, about half a second, and the app may flash the prompt | Set it down at once on a pile that may have changed | A few lines |
| **C-1919** | A sensor that fails before a grip (T-0395) | Stop, and grip nothing | Grip and find out afterwards | One line |
| **C-1920** | The service after an install (T-0395) | On at once, and with the Pi from then on | Installed and switched off until a person starts it | One line in the install |
| **C-1921** | Tuning before the pick head goes on (T-0409) | The belt is tuned with only the plate on the carriage, so a wrong tooth costs four small screws | After the head, as the old order had it | Two steps change places |
| **C-1922** | How 3 kg hangs from a belt end (T-0409) | An eye folded in the belt, teeth into teeth, held by a small clamp; 3 litres of water | A weight clipped straight to the belt | One sentence |
| **C-1923** | Where the column's nuts go in (T-0409) | Inside the beam's step, because the chapter is at its limit of 12 steps | A step of its own, with the lift nut's step moved to chapter 13 | Renumber chapter 13 |
| **C-1924** | How the scale pulls the beam (T-0409) | A strip of wood clamped across the beam's front end, hooked above the bearings | The scale hooked to a clamp at the beam's corner, which would turn the beam | One sentence |
| **C-1925** | Where the assumed tag stands (T-0409) | At the head of chapter 9, naming the belt's figures | In chapter 12, red until T-0394 | One line, once T-0394 merges |
| **C-1926** | What pulls the belt (T-0411) | Bottles of water in a bag, weighed on the kitchen scale | A luggage scale, as the task says: one more thing to own, and hard to hold still while listening | One step's text |
| **C-1927** | Which note wins if the two disagree (T-0411) | The heard one, because it is made by the wanted pull itself | The computed one | One sentence |
| **C-1928** | The plate that is pulled (T-0411) | A second print of `pick_head_mount`, never built in | Test the machine's own plate, saving one small print | One line |
| **C-1929** | How long 3 kg hangs (T-0411) | 10 minutes an end | Overnight, which would show creep but blocks the bench for two nights | One number |
| **C-1930** | How far the belt may move (T-0411) | 0.3 mm, what the eye sees against a fine line | 0, as C9 says ("neither may move"), which nobody can read | One number |
| **C-1931** | When (T-0411) | Stage 1, on the table, before the lift rig | Stage 2, on the rig, which does not use the belt | Moving three steps |
| **C-1932** | How the wires are threaded (T-0415) | A 300 mm piece of the builder's own printer filament as a pull rod, along ramps drawn for it | A lid or slot over the hollow to lay the wires in by hand: easier, but one more part or a weaker shelf under the lid | Reprint one bin |
| **C-1933** | How big the openings are (T-0415) | The webs open over the whole depth of the hollow, 8 mm high, and 10 × 8 mm at the end | 8 × 6 mm holes as asked: enough for the wires, but hard to find blind with a rod | Reprint one bin |
| **C-1934** | Which side the screws' heads are on (T-0418) | Toward the tower, nuts in channels by the beam | A separate printed carrier with the switch on it, held by one bigger screw: easier to turn, one more piece to print and fit | Redraw the cradle, print P-028 again |
| **C-1935** | What the feelers touch (T-0418) | The top of the switch's ear, raised to the band's top | The beam's screw heads, with a 2.5 mm stack: no print to trust, but two more feelers and a deeper reach | Lower the ear 1.7 mm, change one sentence |
| **C-1936** | Room between the screw's end and the beam (T-0418) | 0.11 mm at the longest screw allowed, the ear 2.5 mm thick | A thicker ear: more room there, less thread in the nut | One constant (`ZH_EAR`) |
| **C-1937** | The air tube 1.77 mm from a nut, under the 2.0 mm this project keeps between things that pass each other (T-0418) | Accepted: both ride the lift, and the tube only rolls along the beam | Move the switch 0.3 mm out, and the lift stop with it | One constant in mech's check, two prints |
| **C-1938** | What a person does with a doubted retrieved tray that is not what the screen says (T-0421) | Takes everything off, says it is right, and feeds the cards in once no pocket is in doubt | Take off only the card that is not on the list: less work, but the tray's look (T-0342) then asks what was taken | `Person.look_at_the_retrieved_tray`, a few lines |
| **C-1939** | Whether a card short in `missing` counts as silent (T-0421) | No, if it is still listed in a pocket that is in doubt | Yes, as for one card: then every pair that falls would be a fault, though the service has said which pocket to check | `nothing_silent`, one condition |
| **C-1940** | How the rare misreading is tested (T-0421) | Two touches planted 0.08 mm off, everything else exact, so the test does not hang on a seed | Seed 3 and seed 9 as found: real noise, but the next added touch in the service moves them | One test each |
| **C-1941** | The sweep (T-0421) | A script in the repo, run by hand | In CI: about 6 min for 540 cases, for a fault that shows once in thousands | A step in `sim-e2e.yml` |
| **C-1942** | How the lever is pressed (T-0417) | From the side, by a ramp that ends in a flat: nothing bends and the head may run on | Straight on, with a seat that bends, as the X home switch has | Two prints: root block and head plate |
| **C-1943** | Where the switch is fixed (T-0417) | On the root block, which stays put when the belt is tightened | On the beam: easier to reach, but the zero moves up to 1.1 mm each time | The same two prints |
| **C-1944** | A hard stop, which nobody asked for (T-0417) | A nose 1.5 mm behind the zero | None: a dead switch then runs the carriage 4.4 mm off its rail | Leave the nose out of the drawing |
| **C-1945** | How it is set (T-0417) | With the switch screws' own 1.5 mm hex key as the gauge, on the bench | A feeler gauge: more exact, one more tool in the hand | One step's text and one constant |
| **C-1946** | What to do about the full 7 × 7 mm chain (T-0422) | Keep all ten wires in it, with 5 % play instead of the maker's 10 %; one ground wire leaves only if the motor's wires measure over 1.45 mm | A chain 10 mm or more wide inside, for easier threading | One chain and three prints redrawn before the order; after it, reprint them |
| **C-1947** | How the lengths are swept over the cart (T-0422) | The way is drawn corner by corner, so it takes a third of the routing spread | The full spread, 50 to 100 mm more on each lift wire, coiled at the board | Change one line and cut longer |
| **C-1948** | Which side of the loop arm the cables take (T-0422) | The cap side, through the 4.7 mm slot beside the track motor | The tower side, 10 mm wide, but the chain's mouth faces the other way and the leg is in between | Lay them again; ICD-02's table and `WAY` |
| **C-1949** | Whether gate G2 can be ticked (synthesizer, 2026-12-24 late) (synthesizer) | No. Criterion 1 is back on 15 expected failures until T-0430 merges (T-0421 found that one touch decides where a card is); criterion 2: ICD-06 ready, ICD-03 marked ready but lacks the `_CC.grip` row until T-0405, ICD-01 waits on T-0196 and T-0247, ICD-02 on T-0240, T-0300 and T-0443, ICD-04 and ICD-05 not marked | Tick it on the green suite, counting strict expected failures as passing | None: the gate is ticked when the criteria hold |
| **C-1950** | Whether ICD-02's freeze waits for T-0443, which will change its 'What holds it' column (review note T-0422) (synthesizer) | It waits: T-0443 joins ICD-02's list for G2, so the document is frozen once, with the cables held | Freeze without it and amend the frozen document when T-0443 merges | One amendment to a frozen ICD if reversed; G2 waits on other tasks anyway |
| **C-1951** | Whether to create tasks this run (12 notes, the lanes' proposals) (synthesizer) | None created: the reviewer and the human-assist session made T-0426 to T-0444 and every lane holds two or more ready. Two amended instead: T-0424 (docs, now P2) also corrects chapter 0's cut lengths W11 to W13 and W23, and T-0284 (bom) counts nine pieces of S-068 | A separate docs task for the cut lengths: sooner, but a third task editing the guide's chapter 0 while T-0427 runs | One task file |

<!-- calls:previous -->
The run before: C-1850 to C-1903, in [`human/calls/CALLS.md`](calls/CALLS.md).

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

- **ADR-0016 Amendment 3, new C9 and corrected C2 (mech, cad; C-1854 to C-1862, C-1898 to C-1900):** the reach
  belt's tension, the ribbed clamp, a bought shim under each idler; the beam on two M3 screws with washers,
  sliding 1.1 mm to tighten the belt, not three fixed screws. **Amendment 4 D4 (the lift's home switch) is
  about to change (T-0418).** Its corridor table is behind the cable chains as drawn (T-0422).
- **ADR-0008 (app, vision):** `identify` raises when a picture fails; it said never.
- **ICD-01 (mechanical):** the pocket table lives in one data file beside the document
  (`ICD-01-wall.json`), which the service and the simulation both read; no figure changed.
- **ICD-02 (electrical):** sections 6 to 8 name the control board's plus terminals, taped lugs, the cut 5 V
  wire, the tray wires' join in the lift tower, shorter BL and BR. Section 4 still describes the old cable
  loops (T-0422).
- **ICD-03 (motion), still marked ready:** text only. **ICD-04 and ICD-05 (service and catalog):** a lost
  wall calibration (`Wall.calibration_lost`, `wall_uncalibrated`, table `service_track_cal`), the estimate's
  extra moves, `chosen` and `extra` in a job's detail. **ICD-06 (vision), still ready:** state text only.

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
