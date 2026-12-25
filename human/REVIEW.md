# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-25 about 00:30 UTC, R-20261224-2343-synthesizer (12 merges by the reviewer and two human-assist sessions since the afternoon's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing new needs your hands or a decision.** No gate (G4, G5) and no lane report is waiting for you. The
   bench work you can do with nothing bought is the same four pages (section 4): B-004, B-005, B-003 and B-006
   Part A. The caution on B-006 Part A is lifted: the board base's change has merged (T-0412; two floor holes
   moved), and a pair printed earlier is still a fair test of the joint.
2. **The playground you asked for today is published (item 11): https://tylergauntlett.github.io/magic-slot/play/**
   It is the repository's own service running the simulated machine in your browser, with the app in a phone
   beside it. Its cards are stand-ins with real names for now; real cards and their pictures are being worked
   on first (T-0436), then a machine that starts filled (T-0437), pasting a decklist (T-0438), keeping a session
   over a reload (T-0439), and a power cut and an added column (T-0440). This run could not open the page (the
   session's network refuses the address); the automatic browser test runs a whole session on it and is green.
3. **The parts lists changed by one line (section 3): a pack of 50 shim rings, 3 × 5 × 0.5 mm, $5.89 from KB-3D
   (F-028), added; nothing dropped or swapped.** They go under the reach's two idler bearings, where an M3
   washer would rub on the bearing's shield. Needed lines are now **$1,346.60** (was $1,340.71), everything on
   the page **$1,504.86** for 100 lines (was $1,498.97 for 99), before shipping and tax; KB-3D is the 32nd
   seller. One line is still known to be wrong, the cable chain (S-039; its replacement is in review, T-0423).
   **The design has not reached the point you named** ("fully integration tested and plans finalized"): gate G2
   is not met and most of the fourteen order-point lines are open. This page will say at the top when all
   fourteen are met.
4. **A fault was found in the whole-process run, and it is being mended now (T-0430).** Interrupting a job
   with two cards on the cup showed that the service decides where a card is by a single touch. Two touches a
   little off in opposite ways could leave the catalog wrong with no pocket marked as in doubt. How often
   that would happen depends on the real touch noise, which the pick-rig bench test measures. Until the repair
   merges, 15 tests are held as "must fail", so G2's first criterion is not met again.
5. **Five of the six places where the machine could not be built as drawn are mended:** the lift's home
   switch can be screwed on and set with a 1.5 mm hex key through the tower's open top (T-0418); the reach's
   home switch has a seat on the block that carries the reach, pressed from the side by a ramp on the pick
   head's plate (T-0417); the board tray is held by two screws from above and the Pi cord's plug passes its
   slot, closed by a small new printed bung (T-0412); the tray switches' wires have a way out of the
   input/output bin (T-0415); the cable lengths follow the two cable loops as drawn (T-0422). Left: the pump's
   seat (T-0413, after the pick-rig bench test) and the cable chain's line. **Newly found: three of the five
   stretches of cable over the cart, and the wires on the lift, are held by nothing (T-0443).**
6. **Calls in these merges you may want to know about, each one you can override (section 5):**
   - **The reach's home switch has a hard stop nobody asked for (C-1944)**, 1.5 mm behind the zero, so a dead
     switch cannot run the carriage off its rail; it is set with the switch screws' own hex key as the gauge
     (C-1945).
   - **The tray wires are threaded with a 300 mm piece of your own printer filament as a pull rod (C-1932).**
   - **The cable chain on the cart is full: the tube and ten wires at 5 % play, where its maker asks for 10 %
     (C-1946).** A wider chain is the alternative, before the order.
   - **Once installed, the service starts at once and with the Pi from then on (C-1920).** A sensor that fails
     before a grip stops the machine and grips nothing (C-1919).
   - **The belt's clamp is tested on the bench with 3 kg of water in a bag for ten minutes an end (C-1926,
     C-1929)**, and on the machine for ten seconds (C-1922).
   - **One clearance is under the project's 2 mm: a nut 1.77 mm from the air tube (C-1937)**, accepted because
     both ride the lift.
7. **The service can start on a Pi, on paper.** The last missing part, reading the tray switches and the
   vacuum sensor, is written (T-0395), and the real client lays its wall out at whatever width the machine
   counts (T-0407). All of it ran on stand-ins; nothing has run on a real Pi. Still open: a wall that was never
   calibrated takes card jobs (T-0426, in review), and the setup guide has no step that runs the install (T-0429).
8. **The assembly guide: one thing to know if you read ahead.** Chapter 0's cutting tables still give the old
   lengths for three wire pairs that ride the lift (`W11` to `W13`); cut from today's guide they would be 250
   to 400 mm too short. T-0424 corrects them. The belt's steps (chapters 9, 10, 12) and the wiring answers are
   now as designed (T-0409, T-0416). The guide has 23 chapters and 83 printed pieces. Nobody has read it cold yet.

9. **Your four changes of 2026-12-05.** Your words, recorded by the human-assist session R-20261205-0135 after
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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188).** **The sensor that tells the machine a cover is off is drawn: eight reed switches (chosen in T-0178, in the parts list since T-0232), their magnets and the wire's channels (T-0270, merged); it sees a lid lifted 15 mm (T-0283).** The two back sensors' printed clip is drawn (T-0308, merged). The lids are one column wide between joint frames (T-0251). **The demo shows each cover lifting away and going back (T-0152, merged)** |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged) |
   | O-3 | The top rail must do something; the rails must visibly connect | **Drawn and in the demo (T-0147):** a roller on a cap at the mast's top rides the top rail; both rails sit in drop-in sockets. **The track rail is now drawn in per-column pieces (T-0187);** the frames the top rail's pieces sit on are drawn (T-0251, merged); **the top rail is drawn in pieces on those frames (T-0252, merged)**; the assembly guide builds it as drawn (T-0296, merged) |
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. The reach's motor, ball rail, bearings and pulley are real shapes (T-0168). **Every drawn bought part now names its parts-list line (T-0134, merged): 21 of 55 bought parts are real shapes, the rest are still boxes of the right size.** **The lift's screw, coupler and nut and the track's pinion are real shapes now, and the micro-switch follows its datasheet (T-0151, merged): 26 of 56 bought parts are real shapes**. **The camera's flat cable is a drawn part (T-0274, merged)**. **The lift's nut, the wheel plates, the cart bridge and the lift side are drawn as bought and as built (T-0322, T-0319, T-0338, merged)** |

   I read "no rendering software, no physics engine" (ADR-0017) as still standing, and "considering" and
   "potentially" as decided, since you answered "All 3" (C-140). Say so if either is wrong.
10. **Your change of 2026-12-05, later (O-5): the wall grows one 1 × 2 column at a time.** Recorded by human-assist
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

11. **Your request of 2026-12-24: a playground, to use the machine before building it.** Recorded and built by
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

    **Calls you can override** (all in ADR-0030): its own page, not a mode of the replay; the app polls once a second in
    the playground and reads `/events` on the Pi; cards are stand-ins with the real names of the three decklists in the
    repository, set `PLAY`; a new machine starts empty and uncalibrated, so the first job is "Calibrate the camera", as
    it will be on yours. **Checked in CI, not from the session:** the page's download of Pyodide from its CDN. The session could not reach
    it and ran the page against a local copy of the same release; the `demo` workflow's browser test then ran a whole
    session against the CDN on pull request #539 and passed (run 51658755705).

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. **To use the machine instead of
watching it: https://tylergauntlett.github.io/magic-slot/play/ (section 0, items 2 and 11).** Both are published from
`main` by the `demo` workflow. Its last finished run built and published them at commit 888c2b1a (run 51683248201,
2026-12-24 about 23:05 UTC, green). That includes everything below but the cable lengths of T-0422, which change no
drawn part; the runs at the two newer commits were under way when this was written. Publish runs are no longer
cancelled by the next merge (#544). This run could not open the pages (the session's network refuses the address).

**What changed on the page with these merges:** the playground; the reach's home switch on its block with the ramp
that presses it; the lift's home switch turned so its screws can be reached; the board tray's two screws and the
cord's bung; the input/output bin's opened lintel with three pairs of tray wires in place of one line.

**Where the page is behind the design:**

- The drawn cables pass through four drawn pieces over the cart (T-0444), and nothing yet holds three of the
  five stretches there (T-0443).
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is as before (T-0413).
- The printed prop that holds things while a column goes on is not shown (T-0334). The growing wall is shown
  from two columns to three; a four-column replay is proposed, not a task.
- The wall-end switch's lever is drawn at rest while the machine counts the wall (demo, proposed). The home
  switch's lever is shown pressed only at home (T-0218).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug (T-0309, after your B-006), the lens
  polariser's holder and the light strips' leads (cad, proposed) are not drawn. About half of the bought parts
  are still plain boxes of the right size.
- The guide pages are not beside the demo yet (T-0303); the guide's new steps ask for pictures nobody has drawn yet (demo, proposed).
- **In the playground:** cards are stand-ins (T-0436); the machine starts empty and uncalibrated (T-0437); four
  things the app's screens ask for are not served yet: confirming a review, correcting a card, the two exports
  (T-0441). What is not real is listed in `demo/play/README.md`.

**Collision check:** green with **no** listed conflict, both cable chains included over the whole travel at two,
three and four columns. Its tightest pass is 0.2 mm, between the mast's chain and the end cap's top gusset, only
with the cart against its hard stop, and it rests on a chain outline taken from another seller's page. Wires
and tubes are not in that check; since T-0422 a separate check fails when a drawn part stands in the cables' way
over the cart.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** One headline was
added, from your own request: the playground (demo, decision 6; with it the app exists as a web page the Pi
serves, in app's report). No lane has finished its tasks, so none is at "report ready for final review".

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 57 of 69 | Proposed. **Merged, two: the Pi's own inputs; the real client's wall at any width. The app's pages exist (ADR-0030).** Next: one touch must not decide alone (T-0430, running), no card job on a wall never calibrated (T-0426, in review), what the app's screens cannot get (T-0441). Look first at C-1920, C-1918, C-1905 | not yet |
| [bom](../lanes/bom/RECORD.md) | 19 of 23 | Proposed. **Merged: the idlers' shim (F-028).** Next: cable chains that open (T-0423, in review), the cover wire, connectors and nine pieces of switch wire (T-0284), thread locker (T-0350). Look first at C-1907, C-1908 | not yet |
| [cad](../lanes/cad/RECORD.md) | 54 of 60 | Proposed. **Merged, three: the board tray and the cord's slot, the tray wires' way out, the lift's home switch.** Next: hold the cables between and after the chains (T-0443). Look first at C-1910, C-1932, C-1934, C-1937 | not yet |
| [demo](../lanes/demo/RECORD.md) | 18 of 28 | Proposed. **The playground (ADR-0030, built by a chat session with you).** Next: real cards (T-0436, running), a filled machine (T-0437), the cables' free way (T-0444). Look first at ADR-0030's "Decision" | not yet |
| [docs](../lanes/docs/RECORD.md) | 25 of 33 | Proposed. **Merged, two: the reach belt's steps; the wiring answers.** Next: the board tray and cord (T-0427, running), the trays and their switches (T-0428), installing the service (T-0429), both home switches (T-0419, T-0442), the chains and the cut lengths (T-0424). Look first at C-1921, C-1915 | not yet |
| [elec](../lanes/elec/RECORD.md) | 20 of 22 | Proposed. **Merged: the cable loops as drawn, with the lengths read from the drawing.** Next: the station's lights (T-0240), reaching the Pi's plugs (T-0300). Look first at C-1946, C-1948 | not yet |
| [fw](../lanes/fw/RECORD.md) | 30 of 34 | Proposed. Nothing merged. Next: a guide release that matches today's guides (T-0329), the board's firmware as a download (T-0356), one lock for install and service (T-0343), two sentences of the motion interface (T-0405) | not yet |
| [mech](../lanes/mech/RECORD.md) | 38 of 41 | Proposed. **Merged: the reach's home switch.** Next: the tower standing low (T-0247), the lift's current read from its file (T-0372), the X home switch's setting strip (T-0393). Look first at C-1942 to C-1945 | not yet |
| [qa](../lanes/qa/RECORD.md) | 26 of 31 | Proposed. **Merged: bench steps that weigh the belt and pull its clamp.** Next: thresholds for the new bench rows (T-0239), a cold read of the setup guide (T-0355). Look first at C-1926, C-1930 | not yet |
| [sim](../lanes/sim/RECORD.md) | 33 of 41 | Proposed. **Merged: interruptions with two cards on the cup, which found the one-touch fault.** Next: the scratch pockets (T-0196), a stalled track at random (T-0420), a tray pulled under a held card (T-0397). Look first at C-1938 | not yet |
| [sys](../lanes/sys/RECORD.md) | 17 of 20 | Proposed. Nothing merged. Next: the architecture's cost and depth (T-0200), stale lines in three decisions (T-0220). Look first at C-1949, C-1950 | not yet |
| [vision](../lanes/vision/RECORD.md) | 18 of 22 | Proposed. Nothing merged. Next: a camera job that fails when it should (T-0221), the station's offset and the calibration (T-0325) | not yet |

**Gate G2 (the agents' own) is not met (C-1949).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: the whole-process run holds 15 tests as "must fail" until the one-touch fault is
mended (T-0430); the collision check lists no conflict. On the second: the vision document (ICD-06) is ready; the
motion one (ICD-03) is marked ready but lacks one row until T-0405; the mechanical one needs two tasks (T-0196,
T-0247; both home switches are off its list), the electrical one three (T-0240, T-0300, and T-0443, which will
change how it says the cables are held: I let the freeze wait for it, C-1950); the service's two (ICD-04,
ICD-05) are not yet marked by the app lane.

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-24, about 15:30 UTC)**, from `python3 lanes/bom/build_bom.py --changes 3cb288ae`:

- **Added, one line: F-028**, shim rings 3 × 5 × 0.5 mm (DIN 988, stainless), one pack of 50 for **$5.89** at
  KB-3D `[verified: https://kb-3d.com/store/inserts-fasteners-adhesives/3009-3x5x05mm-shim-ring-washer-pack-of-50-din988-1635423113345.html, 2026-12-24]`, three used. A seller new to the order, so one
  more parcel (C-1907; the alternative was a $49.98 kit from a seller already in it). The seller's page
  contradicts itself once on the size: check it in the cart (C-1909).
- **Dropped: none. Swapped: none. No price moved.**
- **Reworded, same part and price, four lines:** F-003 (M3 × 10; now also the pick head's cage, 9 of 50 used),
  F-008 and F-009 (M2 × 10 and M2 nuts; now also the X home switch, 9 of 50 used), S-070 (the reach belt: 470 mm,
  235 teeth, as drawn). F-004's count fell from 6 to 4 used; the board tray's screws are counted from T-0412.
- **The bench subset grew by four lines already on the list** (the belt, cable ties, the M2 screws and nuts),
  because the pick-rig test now weighs the belt and pulls its clamp (T-0411).
- The order page's tool list changed in words: a strong bag and 3 litres of water in bottles, a phone with a
  tuner app (or a luggage scale), one clamp for the belt's pull test; the beam has thirteen holes, with a
  4.5 mm bit in place of the 3.4 mm.

**One line is known to be wrong: the cable chain, S-039.** Its links are closed, so a motor cable with its plug
on does not go in, and it does not fit the mast's smaller loop. T-0423 (in review) puts chains that open in the
list, one for each loop, with what holds them. The chain on the cart is full at its drawn size (C-1946).

**Queued, and each may add or change a line before the order:**

- A 2-pin plug lead for each column's sensor wires (Molex 2181130204, one a column, three in the first build;
  its US price is not read yet), the cover loop's wire lengths and tape, **nine** 3 m pieces of switch wire
  (the register has seven) and four packs of lever connectors instead of three (all T-0284).
- Thread locker for the joints that take a drop, the beam's two screws, washers and nuts in the register's
  texts, and the lift screw's row, which still says 182 mm where the design cuts it to 175 (T-0350, T-0284).
- Whatever holds the cables over the cart (T-0443) and the pump (T-0413), if it is bought and not printed.

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,340.71 | **$1,346.60**, all in O-003 |
| Only if you do not own one | $16.56 | $16.56 |
| Optional lines | $141.70 | $141.70 |
| Everything on the page | $1,498.97 for 99 lines | **$1,504.86 for 100 lines**, before shipping (about $300 `[assumed: $10 a paid parcel]`, 32 sellers, 2 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,285.68 for 87 lines | $1,291.57 for 88 lines; 3 decided lines unpriced, so not yet a total |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 50 lines, $961.91, 24 sellers | 54 lines, $987.19, 25 sellers |
| One more column, as a kit | $62.96; $95.94 alone | unchanged; the plug lead is not in it yet |

**How sure the prices are.** One price was read since the last update (F-028, 2026-12-24, by its task); none was re-read. The
oldest read (2026-12-04) passes 30 days on 2027-01-03, nine days from now; from then every line older than 30
days is re-read before ordering. The reed sensor's US price is listed under "Re-read before ordering".
Forty-eight prices ($556.76) rest on one session's read, because those sellers' pages refuse the automatic
reader. The wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974). The grey spool's
substitute was not re-read (C-1187; T-0214).

**Decided and still unpriced, three lines** (the page lists them under "Not priced yet"): the cord grommet; PLA
filament other than the grey (about 3 kg at the assumed fill, under 9 kg if printed solid; $22.99 a kilo read);
one spool of PETG. Tools the guides ask you to own, not lines: a soldering iron, a multimeter, feeler gauges
(0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including 1.5 mm, calipers; the order
page's tool list is generated from the guide.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. `python3 meta/order_point.py` on this run's tree: **1 met, 6 not met, 7 it leaves to a person
or to the hand-started job** (last update: 1, 7 and 6; OP-10 moved). The hand-started job has run once on `main`
(T-0225: run 48686220295 at commit bb880b3) and not since. It reports; it declares nothing.

| | Line | Script | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: one of six interface documents is ready as it stands; the whole-process run holds 15 tests back until T-0430 (section 2) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | met at commit bb880b3 in the recorded run (T-0225); run again at the commit that is declared, after T-0430 |
| OP-3 | No part is a box | by hand | not met. Drawn since the last update: both home switches' seats, the board tray's fixing, the cord's bung, the tray wires' way out. Not drawn: what holds the cables over the cart (T-0443), the pump's seat (T-0413), the channels and plug pockets in the bases (T-0309), the polariser's holder and the strips' leads (cad, proposed) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model; the cable chains are drawn from another seller's outline until T-0423 names the part |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo (T-0197 takes the travel height) |
| OP-6 | The full collision check, bought parts included | not met | the list of accepted conflicts is empty on `main`; the script judges it from the hand-started job's output at the declared commit |
| OP-7 | The demo shows everything you asked for | not met | one lane report (sys) still carries a "not yet shown in the blueprint" note; the playground's follow-ups are tasks (section 0, item 2) |
| OP-8 | One priced parts list, read within 30 days | not met | 3 lines unpriced; the reed sensor's US price is marked to re-read; the plug lead is not on the list yet (T-0284); the cable chain's line is wrong (T-0423). The idlers' shim is on it now |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder |
| OP-10 | Firmware and Pi software at draft in the release folder | by hand | the service now has every part it needs to start on a Pi (T-0395), so the script no longer fails this line itself; it rests on the three install checks being green at the declared commit. The board's firmware has no download address (T-0356) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: the belt's steps, the wiring answers. Not written or behind an open mark: the board tray and cord (T-0427, running), the trays and their switches (T-0428), both home switches (T-0419, T-0442), the chains and chapter 0's cut lengths (T-0424), the air tubes (T-0414), installing the service (T-0429), the wires' way through the bases (T-0309), an added column on the table (T-0363). No cold read by a second reader (T-0355) |
| OP-12 | The bench tests can start the day parts arrive | by hand | the pick-rig page has its belt and clamp steps (T-0411). It is behind in the rows T-0239 holds: the stall limit (5.8 kg, not 6.1), the X home switch, the lift nut's size, the mast's cable loop, the driver's name, what counts as "held", the control board's thickness and the Pi supply's plug; the photo station's rows have no thresholds yet |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Both bases from one build of the files, no
  supports.** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2), nothing bought: one
  `bin_base_board` and one `bin_base` (the machine's columns 1 and 2; stock 0.20 mm PLA, no brim; up to about
  1 kg for the pair if printed solid and 11 to 19 hours a base `[assumed]`, not sliced; both are kept if they
  pass). The board base changed today (T-0412: two floor holes moved for the tray's screws); the page says a
  pair printed before still serves the test. If you print now, take both files from the same run of the
  `cad` workflow's `print-files` artifact, dated after 2026-12-24. Then join them and read, with
  calipers over two filament rods: the leaf's height, the gap between the bases (pass at 0.30 mm or less), the
  tooth spacing across the seam (±0.10 mm), the step across the seam (0.20 mm or less) and 20 latch cycles
  `[pass marks computed from assumed]`; about 2 hours. You need calipers with a depth rod, a 2 mm hex key, a
  sheet of paper, a book or block at least 15 mm thick and a strap or belt of at least 1.5 m. Part B (with
  parts from the order) prints the end cap's base. More steps are being added to Parts B and C (the sensor
  clip, the rail's snap; T-0331); Part A will not change.
- **B-005 — the shelf joint:** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. The files did not change; a piece already printed is still a fair test.
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print, then measure): `human/bench/B-003-tolerance-coupon.md`. Nine files
  (T-0312): seven as before and two small ladders, one for bridges and one for overhangs. If the slicer says
  over two hours, step 3 says what to leave off.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

**Do not print yet:** the block that carries the reach and the lift nut (P-028). The nut it grips is measured
with calipers first, and the nut comes with the order (B-002); the block changed twice today (both home
switches, T-0417 and T-0418). The cart bridge (P-030) is printed after B-002 step 45 reads the bought plate.
The input/output bin: only from files made after 2026-12-24 (T-0415 opened it for the tray wires). The tower's
base carries the X home switch's stem and the cord's slot; no bench page prints it.

After you order: **B-001** (recognition; three prints, the frame from files made after 2026-12-22, T-0312) and
**B-002** (pick rig, both stages). Neither page has a verdict. **B-002 changed again, so a printed copy is
stale:** stage 1 has three new steps on a table with no motor (46 weighs the reach belt, 47 hears its note
under a known weight, 48 hangs 3 kg from each end of the printed clamp for ten minutes). Its prints: the pick
head and its mount (the mount twice) from one build of the files made after 2026-12-24 late (T-0417 changed the
mount), and one bay of the input/output bin from the same build. Stage 1 also needs five small printed parts
(T-0060) and assumes a soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board, a
kitchen scale and a scale that reads to 5 kg.

**B-002's page is still behind the design in the rows T-0239 holds:** step 39 (c) says the lift may push
6.1 kg, and the figure is 5.8 with two more readings after it (T-0358); step 45 does not yet set the X home
switch; the lift nut's caliper check is not a step yet; it does not run the mast's cable loop; it names a
driver the machine does not use; and it does not yet ask for the control board's thickness or the Pi supply's
plug and cord, which the bases were drawn on `[assumed]` (T-0412). None of it matters before parts arrive.

Proposed and not yet written into a page (T-0239 takes most): the camera cable's bends; whether the cup lifts
or reads vacuum on a bare tray floor (T-0382); how long the pump may hold a card while a tray is out (T-0377);
Stop now with a card on the head; how far a tray sits off its last seat when put back (±0.5 mm is `[assumed]`,
and the service relies on it); **touch noise (TH-H2), which now also decides how often the one-touch fault of
section 0 item 4 would bite**; holding the cart by hand until the track motor skips (T-0369); the raised ring
on the lift motor's face (T-0374); whether the lift stays where your hand leaves it, which decides whether one
person can set its home switch (step 19); the reach's home switch clicking before its stop, and the spread of
its zero over 20 homings.

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-1904 to C-1951 are the newest (the reviewer's 12 merges and this run's three); start with C-1944 (a hard stop on the reach nobody asked for), C-1946 (the cart's cable chain is full, at half the play its maker asks for), C-1920 (the service starts by itself once installed), C-1932 (tray wires pulled through with a piece of filament), C-1937 (one clearance under 2 mm, accepted), C-1907 and C-1908 (the shims are bought from a new seller, not printed), C-1910 (the board tray's screws go into the floor), C-1938 (what you do with a doubted retrieved tray), C-1950 (the electrical interface is frozen only once the cables are held). The playground's calls are in ADR-0030.**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-1952 to C-1955** | The mast's cable chain: which one, how much of it, and from where (T-0423) | See [`CALLS.md`](calls/CALLS.md) | – | One order line |
| **C-1956** | What a new machine does before its first calibration (T-0426) | Refuse, and say what to do | Start the calibration by itself, as after a stalled motor; but the trays must be empty and only a person knows that | Small: one condition in `Jobs.start_own` |
| **C-1957** | What counts as calibrated (T-0426) | Every pocket of the columns in use has an offset, however it came: one whole run, bin by bin, or taken back from the firmware after the catalog was lost | A mark that only a whole run sets, which needs a new column in ICD-05 and 9 to 20 minutes of calibration after a lost catalog | Small: one column and one condition |
| **C-1958** | What the simulated machine starts as (T-0426) | Calibrated, so the demo files cards at once | A new machine, so that the demo shows the first calibration too | Two lines |
| **C-1959 to C-1962** | How the Raspberry Pi's tray and cord go in (T-0427) | See [`CALLS.md`](calls/CALLS.md) | – | A guide step each |
| **C-1963 to C-1966** | How the three trays and their switches go in (T-0428) | See [`CALLS.md`](calls/CALLS.md) | – | A guide step each |
| **C-1967** | How near one touch must be to be believed when it decides where a card is (T-0430) | A quarter card, 0.075 mm: about 1 decision in 13 takes two more touches | 0.10 mm: 1 in 55 is repeated, and 0.050 mm of noise is silently wrong twice as often | `CLEAR_MM`, one number |
| **C-1968** | When three touches still do not settle it (T-0430) | Within 0.12 mm of a height by their mean, else the pocket waits for a re-verify | 0.15 mm: hardly ever a needless re-verify, but wrong 3.5 times as often at 0.050 mm | `SETTLED_MM`, one number |
| **C-1969** | How the touch is repeated (T-0430) | Two more plain touches where the head stands, and the mean of all three | `TOUCH SAMPLES=3`, which the firmware refuses when the touches spread over 0.15 mm, so a noisy pocket would end in a fault | `_probe_between`, a few lines |
| **C-1970** | A source nobody can read, with the card not at the destination either (T-0430) | The card is listed missing and a person is asked to look for it, as for any unexplained height, though it may lie in the doubted pocket | Believe the nearer height and keep the card in the catalog there, in doubt | `_recover_steps`, one branch |
| **C-1971** | Real card pictures on the published page (T-0436) | Yes: loaded by the visitor's browser from Scryfall, with Wizards' Fan Content notice and a Scryfall credit on the page | Keep drawn pictures and make only the data real | One line: `PLAY_CARDS: stand-in` in `demo.yml` puts the drawn cards back; nothing of Scryfall's is in the repository to remove |
| **C-1972** | Where the playground's index comes from (T-0436) | The rows of the already published index (`index-20261204`), copied; the demo build asks Scryfall nothing | Download the bulk file and hash every printing's picture again in each demo build (the task's literal wording) | A step in `cards.py` calling `full_index.py`; about 6,000 pictures fetched per build |
| **C-1973** | Which release (T-0436) | Pinned by sha256 | The newest `index-*` release at build time | Three constants; a moving release makes two builds of one commit differ |
| **C-1974** | Basic lands (T-0436) | Only their printings in the decks' own sets (`clb`, `scd`): 2,970 printings in all | Every printing: 6,015, half of them lands | `MAX_PRINTINGS_OF_A_NAME` in `cards.py`; the page grows by 0.3 MB |
| **C-1975** | What the binder shows first (T-0436) | One printing a name (the decks' own); the rest when a name or "set number" is typed | All 2,970 rows | A few lines of `play.js` |
| **C-1976** | A picture's address (T-0436) | Composed from the card's id by Scryfall's file-host pattern (the index keeps no addresses), with the card API's redirect as second try | Store each printing's `image_uris` in the index or in `cards.json` | Needs the bulk file in the demo build, or a new index release that keeps the addresses |
| **C-1977** | When Scryfall cannot be reached in CI (T-0436) | The two tests that load its pictures skip; everything else, on stand-ins, still decides the check | Fail the `demo` check | `PLAY_SCRYFALL_REQUIRED=1` in `demo.yml` |
| **C-1978** | When the published index cannot be fetched in CI (T-0436) | The `demo` check fails (`PLAY_REAL_REQUIRED=1`) | Publish the page with stand-ins, which says so | Remove two lines of `demo.yml` |
| **C-1979** | The stand-ins (T-0436) | Eight names get a second printing with the same art, so the fallback and the tests have reprints | Leave the stand-ins without reprints and test Review only on real cards | Set `REPRINTS = 0`; one test goes |
| **C-1980** | Files outside the task's `outputs` (T-0436) | Edited `demo/play/playground.py`, `play.css`, `README.md`, `demo/build.py` (its one print line), `test_play_in_browser.py`, ADR-0030 and two `env` lines of `.github/workflows/demo.yml`; did not edit `human/REVIEW.md` (the guidelines allow the pictures, and these calls reach it by `bookkeep.py`) | Propose the workflow lines instead of making them | Revert the two lines; T-0303 also edits `demo.yml` and must merge `main` first |
| **C-1981 to C-1984** | How the software is installed and the app first opened, in the guide (T-0429) | See [`CALLS.md`](calls/CALLS.md) | – | A guide step each |
| **C-1985** | What Review ticks by itself (T-0441) | Nothing: you tap the printing you know, or press "Tick the best guess of the others", then confirm | The best guess ticked from the start, as the wireframe draws it; without the machine's photo beside it, that confirms guesses unseen | One line in `app.js`; look again when photos are kept |
| **C-1986** | How the app finds a printing that is not a candidate (T-0441) | A new route, `GET /printings?q=`, which searches the machine's card data by name, set and number | Offer only the candidates, so a card the camera could not read could never be named | One route and one screen |
| **C-1987** | Condition and language in the Moxfield CSV (T-0441) | Near Mint and English on every row, and the app says so | Leave the columns out, though the rules we found call them required | Two words in `export.py` |
| **C-1988** | What "the whole collection" holds (T-0441) | Cards in the machine and cards out in decks | Only what is in the machine | One condition in `export.py` |
| **C-1989** | Where a card of unsure printing goes in the files (T-0441) | In a row of its own, by name alone | Under the best guess, which would state a guess as a fact | One query |
| **C-1990** | Which mast chain (T-0445) | Keep the 7 × 7 mm one, though its bundle has 5 % play where the maker asks for 10 | Another maker's wider chain, or the Z home switch's ground wire taken out for 10 % | Leaving a wire out costs nothing; another chain means its register row and P-029 and P-035 redrawn |
| **C-1991** | How to give the higher track chain its air (T-0445) | Move its lane 0.6 mm and its two mouths 1 mm; no print but the loop arm changes | Lower the row's limits, or cut back the stop post's foot in the tower base | Three constants |
| **C-1992** | How much air under the deck (T-0445) | 0.6 mm, the row lowered to 0.5 | Raise the decks 0.4 mm, and with them everything that stands on them | One constant and both decks' neighbours |
| **C-1993** | Which scratch pocket the twin's reference controller digs onto (T-0196) | The one on the card's own level | The first in the list, as the service's one-card job does: every dig from the top level would cross the lift tower | One line in `controller.py` |
| **C-1994** | The service's first-in-the-list choice, now slower from the top level (T-0196) | Left as it is and proposed to `app` (the task puts it out of scope); lists of cards are not affected | Change `pickplace.py` here | Four small edits |
| **C-1995** | The old layout, both scratch pockets on top (T-0196) | Kept as a comparison row in `TIMES.md` and the deck planner | Delete it | Two constants |
| **C-1996** | Where the travel lip is worked out (T-0197) | In the reach envelope, from the twin's three numbers, rounded to ICD-01's 0.1 mm | A new constant in the twin's `params.py`, which another open pull request is editing | One line in each reader |
| **C-1997** | The Pi's screen socket in the screen frame (T-0197) | Read from elec's `pi_reach.py`, which reads the Pi's holes from cad | A typed position with a check, as the camera's cable has | One line |
| **C-1998** | What to call the machine's cost (T-0200) | "about $1,311 at the prices read so far", stated as neither a floor nor a final total, since it holds spares and a cord you may own | "A floor that is still rising", as an amendment to the task worded it | One sentence |
| **C-1999** | How the architecture keeps its cost current (T-0200) | A dated copy of three sums that says the parts register's script is right when they differ | No figure at all, only a pointer to the script | Delete one table |
| **C-2000** | Which depth to plan a shelf for (T-0200) | 271 mm, the screen's frame included, though only the tower is that deep | 254 mm, with the screen overhanging the shelf's edge | One sentence; the guide says 271 too |
| **C-2001 to C-2004** | the playground's filled machines: their sizes, when the page asks, how the build reads its cards (T-0437) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines each in demo/play |
| **C-2005** | Whether gate G2 can be ticked (2026-12-25 morning) (synthesizer) | No. Criterion 1: sim e2e has no expected failure left since T-0430, but one commit with every check green is not yet shown by the order point workflow. Criterion 2: ICD-06 ready; ICD-03 lacks a row until T-0405; ICD-01 waits on T-0247 and T-0393; ICD-02 on T-0240, T-0300 and T-0443; ICD-04 and ICD-05 are not marked ready and T-0446 changes ICD-05 3.4 | Start the order point workflow now to show criterion 1 at today's commit; it would have to be run again at the commit that freezes the six documents | None: the gate is ticked when the criteria hold |
| **C-2006** | Which follow-ups of the 13 notes become tasks (synthesizer) | Two. T-0448 (fw, P2): check each motor's direction and each home switch by hand before a new machine's first HOME, though fw already holds four ready, because it guards the machine on its first move. T-0449 (docs): the manual's parts on Review, corrections and exports. Everything else stays a proposal in its lane's inbox: app, demo, qa and sim hold five or more | Create the app and demo proposals too (the screen opening the app at the Pi's start, a real card seen to land in Review, the cards on top of a clicked pocket) | A task file each |

<!-- calls:previous -->
The run before: C-1904 to C-1951, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed.** The architecture is still behind in
five places, all in T-0200: line 40 says the lids carry about 2 kg (decided: 0.45 kg); its line on the photo
station (line 175); its cost section (about $710; the parts list says $1,291.57); its depth, which leaves out
the screen's frame (271 mm front to back as drawn); and it says the motion interface has nine commands (it
has fourteen). It does not mention the playground or the web app yet (ADR-0030 stands beside it).

Decisions and interfaces that changed since the last update (all six interface documents are still Draft):

- **ADR-0030, new (your request of 2026-12-24; demo, app, sim):** the playground and the app's web pages
  (section 0, item 11).
- **ADR-0016 Amendment 4 (mech, cad):** D4, the lift's home switch as it can now be fitted and set (C-1934 to
  C-1937); new D6, the reach's home switch on the root block with its ramp and hard stop (C-1942 to C-1945).
  Its corridor table follows the two cable loops as drawn (T-0422).
- **ADR-0019 (elec):** the cable loops' radii as drawn, a dated note. **ADR-0008 (app):** a dated note on what
  the Pi's input adapter does differently from the plan; "held" is a pressure under the air's, measured with
  the pump off before every grip.
- **ICD-01 (mechanical):** sections 4 and 5, both home switches. **ICD-02 (electrical):** section 2 (the reach's
  home switch), section 4 (the two cable loops, with `W11` to `W13` 250 to 400 mm longer), sections 3, 5, 7
  and 8 (the board tray, the cord's slot and bung, the tray wires' way through the opened lintel).
- **ICD-04 (service):** the service serves the app's pages beside its API. **ICD-05 (catalog):** text for a new
  catalog's first count. **ICD-06 (vision), still ready:** one sentence of state text. **ICD-03 (motion):**
  unchanged, and short of one row the service now reads (T-0405).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
