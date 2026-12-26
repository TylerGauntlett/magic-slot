# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-26 about 07:00 UTC, R-20261226-0603-synthesizer (12 merges by the reviewer since yesterday evening's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing new needs your hands or a decision.** No gate (G4, G5) and no lane report is waiting for you. The
   bench work you can do with nothing bought is the same four pages (section 4): B-004, B-005, B-003 and B-006
   Part A. **One caution before you print B-005:** the plain storage bin gets slightly different floor edges
   in the next cad task (T-0465, item 2). That task says whether a bin printed before still counts; to print
   only once, wait for it.
2. **A real fault was found in the machine as drawn, and its remedy is decided but not yet drawn (T-0464).**
   When the machine finds home, the lift first rises until a switch on it meets whatever is above. On the
   bottom level, over the first pocket column, the switch stood under the photo station's open floor, so the
   lift would have driven its beam into the bin above. The earlier random power-cut test missed it because its
   model had a ceiling everywhere. **Decided (ADR-0020 Amendment 1): a 3.2 mm strip of floor across that
   opening and shallower lead-ins at the bin seams** (C-2101, C-2103). Two prints change, the input/output bin
   and the plain storage bin; T-0465 (cad, top of the queue) draws them, and nothing is ordered before it.
   **One call to look at: C-2102.** One place is left by decision: if power is cut with the cart stopped half
   out of the lift tower on the bottom level, finding home fails after a gentle push (9 to 29 N on the first
   bin) and you slide the cart in by hand. The alternative is an automatic low-force move into the tower.
3. **Once the machine is closed you cannot reach the control board by hand (T-0300; C-2081).** The Pi's card,
   its pins and its power plug are in reach from the lift tower with its lid off. The control board, its card
   slot and both ends of the USB cable are not, without a tool, and no status light can be seen. So the
   assembly guide now writes the board's firmware, starts the Pi once and proves the USB cable while the bases
   are still open (two new chapters, 9 and 10), and tapes both USB plugs. A loose cable later means opening
   column 2 with one hex key. The alternative is a hatch in a base. **The assembly guide's chapters 9 to 24
   are now 11 to 26.**
4. **You can read the three guides in a browser: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303).
   They are drafts and follow `main` (C-2098); the demo and the playground link to them.
5. **The parts lists grew by two lines and $30.24 (section 3):** a plug lead for each column's sensor wires
   and a roll of polyimide tape are new; lever connectors and switch wire are bought in larger numbers.
   Nothing was dropped or swapped; still 27 sellers; everything on the page is **$1,531.65** for 103 lines.
   **The design has not reached the point you named** ("fully integration tested and plans finalized"): gate
   G2 is not met and most of the fourteen order-point lines are open. This page will say at the top when all
   fourteen are met.
6. **Also in these merges, each a call you can override (section 5):**
   - **The margins where the lift tower meets the first column are thin (T-0247, T-0460):** 0.03 mm of
     overtravel on the home lever and 0.07 mm under a held card if the tower stands lowest, 0.12 mm if it stands
     highest, all on `[assumed]` print errors that the tolerance coupon (B-003) measures. Three prints changed
     for it (the first column's lid, the tower's lid, the lift stop). The bench mark for a hanging card is
     looser than this budget; T-0471 makes them agree.
   - **"Stop now" is held for 1 second (C-2084).** A fault that keeps coming back is answered with Stop now,
     then "carry on", and only then by switching the machine off and on (C-2085).
   - **The lift stop is set by fingertip** if you cannot hear the switch click (C-2082).
   - **Tape and plug leads (C-2076 to C-2080):** the tape is bought, not assumed owned; four plug leads, one
     spare; the plug lead's price was read on a sister part's page; the switch wire's page gives no strand
     count, so it is counted on arrival ($13.05 at risk).
   - **One setting only you can change, as before (C-212):** require a pull request on `main`. If you turn it
     on you can also require the checks `validate task board` and `release checks`; do not require a check
     that runs only for some files, or GitHub will hold every merge (C-2071).
   - Yesterday's item stands: on the simulated clock, filing 100 cards onto both levels takes 30.4 minutes
     against your "about 30" (C-2055). Say so if it should be read more strictly, or more loosely.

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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188).** **The sensor that tells the machine a cover is off is drawn: eight reed switches (chosen in T-0178, in the parts list since T-0232), their magnets and the wire's channels (T-0270, merged); it sees a lid lifted 15 mm (T-0283).** The two back sensors' printed clip is drawn (T-0308, merged). The lids are one column wide between joint frames (T-0251). **The demo shows each cover lifting away and going back (T-0152, merged)** |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged) |
   | O-3 | The top rail must do something; the rails must visibly connect | **Drawn and in the demo (T-0147):** a roller on a cap at the mast's top rides the top rail; both rails sit in drop-in sockets. **The track rail is now drawn in per-column pieces (T-0187);** the frames the top rail's pieces sit on are drawn (T-0251, merged); **the top rail is drawn in pieces on those frames (T-0252, merged)**; the assembly guide builds it as drawn (T-0296, merged) |
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. The reach's motor, ball rail, bearings and pulley are real shapes (T-0168). **Every drawn bought part now names its parts-list line (T-0134, merged): 21 of 55 bought parts are real shapes, the rest are still boxes of the right size.** **The lift's screw, coupler and nut and the track's pinion are real shapes now, and the micro-switch follows its datasheet (T-0151, merged): 26 of 56 bought parts are real shapes**. **The camera's flat cable is a drawn part (T-0274, merged)**. **The lift's nut, the wheel plates, the cart bridge and the lift side are drawn as bought and as built (T-0322, T-0319, T-0338, merged)** |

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
   C-388 to C-392). The rack is drawn in every base (T-0167) and **the joint between bases is drawn (T-0187: pins, a snap latch, the contact seat, the rail in pieces)**; **the track motor rides the cart on the rack (T-0190, merged)**; **the 82 mm end cap with the rack's last stub is drawn (T-0191, merged)**; **the whole assembly is drawn as a starter, an add-on column and the cap, held by a check (T-0251 to T-0253 and T-0192, merged)**; **the demo opens with a column joining and the machine counting it (T-0171, merged)**; **the order a column goes on is corrected and the joint frame is two prints, so every column goes on alike with one hex key (T-0310, T-0332, merged)**; **the user manual has the chapters (T-0172, merged)**. **A column added mid-collection and a middle column taken off and put back both run end to end in simulation (T-0229, merged).** **The machine detects the columns and uses them in simulation: firmware (T-0169), service (T-0170), the whole suite at two, three and four columns (T-0177); the count now survives every kind of controller restart (T-0235); what stands in the starter's bases is drawn (T-0183).**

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
    correction that survives a repeated misreading (T-0446). Still to come: a pasted decklist (T-0438), a session
    kept over a reload (T-0439), a power cut and an added column (T-0440). **Calls to look at first: C-1971**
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
watching it: https://tylergauntlett.github.io/magic-slot/play/ (section 0, items 2 and 9).** Both are published from
`main` by the `demo` workflow. Its last finished run built and published them at commit 3e56d27d (run 51899757551,
2026-12-26 about 05:00 UTC, green); runs for the two merges after it were under way when this was written.
**The three guides are beside them now: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address).

**What changed on the page with these merges:** the guides are linked from the walk-through and the
playground; the lids at the lift tower's seam and the lift stop follow their new shapes (T-0460).

**Where the page is behind the design:**

- **The bridge across the photo station's opening and the new bin edges are decided, not drawn (T-0465)**: the
  page still shows the bins with the fault of section 0, item 2.
- The drawn cables pass through four drawn pieces over the cart, and on the lift through the top guide rail
  (T-0444). The wires and tubes on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is as before (T-0413); the spare coil of motor cable has no drawn place (T-0456).
- The printed prop that holds things while a column goes on is not shown (T-0334). The growing wall is shown
  from two columns to three; a four-column replay is proposed, not a task.
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (showing each switch as it really stands is proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug (T-0309, after your B-006), the lens
  joint contacts, pump feet and polarising film (T-0453) are not drawn. About half of the bought parts
  are still plain boxes of the right size.
- The guide's new chapters ask for pictures nobody has drawn yet (demo, proposed). The README's own pictures can lag: the job that renders them sometimes runs out of time and is re-run.
- **In the playground:** a decklist cannot be pasted (T-0438); a reload starts
  over (T-0439); writing a card off, photos and the screen's dim time are not served. What is not real is listed
  in `demo/play/README.md`. The page needs Scryfall's picture host and Pyodide's CDN when you open it.

**Collision check:** green with **no** listed conflict. It now fails when any drawn part is left out of it
(T-0222), which found the three tray switches missing; they are in, with no interference. Its tightest pass is
0.2 mm, between the mast's chain and the end cap's top gusset, only with the cart against its hard stop. Wires
and tubes are not in that check; separate checks fail when a drawn part stands in the cables' way over the cart
or on the lift, at every height (T-0443).

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
changed in these merges; the lift's homing decision (ADR-0020, mech) gained an amendment (section 6). No lane
has finished its tasks, so none is at "report ready for final review"; elec has one task left.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 62 of 75 | Proposed. **Merged: Stop now and repeated faults settled in the interface.** Next: what to say when finding home fails (T-0467), the app's fault texts with the 24 V plug first (T-0463), four routes (T-0454). Look first at C-2084 to C-2086 | not yet |
| [bom](../lanes/bom/RECORD.md) | 22 of 24 | Proposed. **Merged: the wire, tape and plug leads in the register.** Next: the three unpriced lines (T-0469, new), thread locker (T-0350). Look first at C-2076 to C-2080 | not yet |
| [cad](../lanes/cad/RECORD.md) | 58 of 65 | Proposed. **Merged: deeper lead-ins at the tower's seam.** Next: the bridge and the bin seams (T-0465, first), the last small bought parts named or drawn (T-0453). Look first at C-2087 to C-2089 | not yet |
| [demo](../lanes/demo/RECORD.md) | 23 of 28 | Proposed. **Merged: the guides published beside the demo.** Next: the drawn cables on the free way (T-0444), a pasted decklist (T-0438). Look first at C-2098 to C-2100 | not yet |
| [docs](../lanes/docs/RECORD.md) | 31 of 37 | Proposed. **Merged: firmware and the Pi's first start on the open bases (new chapters 9 and 10).** Next: both home switches (T-0419, T-0442), "Open column 2" in the manual (T-0462). Look first at C-2094 to C-2097 | not yet |
| [elec](../lanes/elec/RECORD.md) | 22 of 23 | Proposed. **Merged, two: the station's lights and the air tube as routed; what you can reach with the machine closed. The electrical interface is marked ready.** Next, its last task: a stronger magnet in the cover sums (T-0459). Look first at C-2081 to C-2083 | not yet |
| [fw](../lanes/fw/RECORD.md) | 31 of 36 | Proposed. Nothing merged. Next: the power-cut test gets the places with nothing over the switch (T-0466), two sentences of the motion interface (T-0405) | not yet |
| [mech](../lanes/mech/RECORD.md) | 40 of 42 | Proposed. **Merged, two: the tower standing low budgeted; the homing fault found and decided (ADR-0020 Amendment 1).** Next: T-0372, T-0393. Look first at C-2101, C-2102, C-2066 to C-2069 | not yet |
| [qa](../lanes/qa/RECORD.md) | 28 of 33 | Proposed. **Merged: the order point's parts line read as amended.** In review: T-0321. Next: the hanging-card mark (T-0471, new), a cold read of the setup guide (T-0355) | not yet |
| [sim](../lanes/sim/RECORD.md) | 34 of 41 | Proposed. Nothing merged. Next: a stalled track at random (T-0420), a tray pulled under a held card (T-0397) | not yet |
| [sys](../lanes/sys/RECORD.md) | 21 of 23 | Proposed. **Merged, two: a failed scheduled run now reaches the next session; the checker of what starts each check reads more.** Next: one stale note (T-0458), the architecture's parts figures (T-0470, new). Look first at C-2071, C-2090 to C-2093 | not yet |
| [vision](../lanes/vision/RECORD.md) | 20 of 24 | Proposed. Nothing merged. In review: T-0315. Next: the card still found with the bridge in the picture (T-0468), the station's offset and the calibration (T-0325) | not yet |

**Gate G2 (the agents' own) is not met (C-2105).** It needs a whole-process simulation passing and the six interface
documents frozen. On the first: no test is held back and the collision check lists no conflict and leaves no
part out; what is left is to show every check green at one commit, which is run at the commit that freezes the
documents. On the second: the vision document (ICD-06) and the electrical one (ICD-02) are ready; the motion
one (ICD-03) is ready but waits for one row (T-0405) and for the homing fault's remedy to be drawn (T-0465;
C-2107); the mechanical one needs T-0393 and T-0465; the service's API (ICD-04) has four routes to build
(T-0454) and one text to correct (T-0463); the catalog's (ICD-05) is not yet marked by the app lane.

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-25, about 19:30 UTC)**, from `python3 lanes/bom/build_bom.py --changes c00ab82b`
(T-0284; links and read dates on the order page, the difference line by line in `lanes/bom/findings/T-0284.md`):

- **Added, two lines:**
  - **S-084**, a plug lead for the cover loop at each joint frame's foot: Molex 2181130204, 4 at $3.18 =
    $12.72, DigiKey. Three are used, the fourth is a spare and the first added column's (C-2078). Its price was
    read on a sister part's US page (C-2079).
  - **S-085**, polyimide tape, 12.7 mm × 33 m, SparkFun PRT-25578: $9.99. The guide uses it in over 20 steps (C-2076).
- **Larger quantity, two lines:** S-058, lever connectors, 40 (was 30; 29 always used, 39 at most). S-068,
  switch wire, nine 3 m pieces (was seven; 23.7 m in eleven pairs). Its page gives no strand count: count 26 or
  more on arrival (C-2080).
- **Dropped: none. Swapped: none.** Still 27 sellers.
- **Words only, no price:** the beam's two screws and washers are counted in F-003 and F-022; S-059 names the
  board's jumper as printed (`SW_USB`); S-061 gives the fuse holder's lead length; S-076, S-077 and S-080 say
  what they are used for now (cable ties 49 of the pack of 100; cover loop wire 10.75 m at three columns).

**Queued, and each may add or change a line before the order:**

- The three decided lines with no price (T-0469, new; below). The same task checks whether the M5 × 12 screws
  (F-002) are still used and re-reads the plug lead's own page.
- Thread locker for the joints that take a drop, and the lift screw's row, which still says 182 mm where the
  design cuts it to 175 (T-0350).
- The pump's seat (T-0413), if it needs something bought.
- The magnets may move to a seller already in the order if a stronger grade passes the cover sums (T-0459).
- The homing fault's remedy (T-0465) changes two prints and adds no bought part.

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,347.75 | **$1,377.99**, all in O-003 |
| Only if you do not own one | $16.56 | $16.56 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,501.41 for 101 lines | **$1,531.65 for 103 lines**, before shipping (about $250 `[assumed: $10 a paid parcel]`, 27 sellers, 2 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,292.72 for 89 lines | **$1,322.96 for 91 lines**; 3 decided lines unpriced, so not yet a total |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 58 lines, $1,082.09 | 58 lines, **$1,089.62** |
| One more column, as a kit | $62.96; $95.94 alone (not recomputed last time) | **$65.90; $99.12 alone**, with its plug lead |

**How sure the prices are.** The new and changed lines were read by their task on 2026-12-25. The oldest read
(2026-12-04) passes 30 days on 2027-01-03, eight days from now; from then every line older than 30 days is
re-read before ordering. On the order page's "Re-read before ordering" list: the plug lead's own page, the reed
sensor's US price, Mouser's price for the regulator, the idler bearing's flange and whether the T-nut seats in
V-slot. Many prices rest on one session's read, because those sellers' pages refuse the automatic reader. The
wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974).

**Decided and still unpriced, three lines** (the page lists them under "Not priced yet"): the cord grommet; PLA
filament other than the grey (about 3 kg at the assumed fill, under 9 kg if printed solid; $22.99 a kilo read);
one spool of PETG. Tools the guides ask you to own, not lines: a soldering iron, a multimeter, feeler gauges
(0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including 1.5 mm, calipers; the order
page's tool list is generated from the guide.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. `python3 meta/order_point.py` on this run's tree: **1 met, 6 not met, 7 it leaves to a person
or to the hand-started job** (the same counts as the last update). The hand-started job has run once on `main`
(T-0225: run 48686220295 at commit bb880b3) and not since. It reports; it declares nothing. **New against the
point since the last update: the homing fault (section 0, item 2), which must be drawn out (T-0465) before the
interfaces freeze.**

| | Line | Script | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: the whole-process run holds no test back; three of six interface documents are marked ready; the mechanical one waits for the homing fault's remedy to be drawn (section 2) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | met at commit bb880b3 in the recorded run (T-0225); run again at the commit that is declared |
| OP-3 | No part is a box | by hand | not met. Not drawn: the bridge across the photo station's opening and the new bin edges (T-0465), the pump's seat (T-0413), the spare motor cable's place (T-0456), the channels and plug pockets in the bases (T-0309), the joint contacts, pump feet and polarising film (T-0453) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the recorded run counted 14 of 35 bought part kinds with no model; eight rows still need their parts-list line named or a drawing (T-0453) |
| OP-5 | Every position stated once | not met | 29 positions are stated by both the CAD and the demo; the travel height is now worked out in one place (T-0197) |
| OP-6 | The full collision check, bought parts included | not met | **nothing is left against it in the check itself (T-0222):** no accepted conflict, no part left out, and its report carries the four counts this line reads. The script judges it from the hand-started job's output at the declared commit |
| OP-7 | The demo shows everything you asked for | not met | the script reads one note in the sys report that names a task since finished (T-0458 settles it); the playground's remaining follow-ups are tasks (section 0, item 9) |
| OP-8 | One priced parts list, read within 30 days | not met | the script reads it as amended now (T-0452). Left: 3 lines unpriced (T-0469), and eight rows and 18 bought parts that cad must name or draw (T-0453) |
| OP-9 | Print files and a print plan | not met | no print plan and no print set in the release folder |
| OP-10 | Firmware and Pi software at draft in the release folder | by hand | rests on the install checks being green at the declared commit. The check by hand before a first homing is built (T-0448). The board's firmware has no download address (T-0356) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand | written since the last update: the board's firmware, the Pi's first start and the USB check on the open bases. Not written or behind an open mark: both home switches (T-0419, T-0442), the air tubes (T-0414), the wires' way through the bases (T-0309), the spare motor cable (T-0456), an added column on the table (T-0363), the manual's Review and exports (T-0449) and "Open column 2" (T-0462). No cold read by a second reader (T-0355) |
| OP-12 | The bench tests can start the day parts arrive | by hand | **both pages are up to date with the design and every reading has a pass mark (T-0239).** Left: their six scripts have run only against stand-ins, not on a Pi; the lift rig needs two seats from cad and a config file from fw (until then its steps say what to clamp) |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Both bases from one build of the files, no
  supports.** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2), nothing bought: one
  `bin_base_board` and one `bin_base` (the machine's columns 1 and 2; stock 0.20 mm PLA, no brim; up to about
  1 kg for the pair if printed solid and 11 to 19 hours a base `[assumed]`, not sliced; both are kept if they
  pass). The board base changed on 2026-12-24 (T-0412: two floor holes moved for the tray's screws); the page says a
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
  minutes of your time. A lower piece printed before 2026-12-22 has no slot for the cover's hook and still
  counts: do not print it again; the page gives its slightly stricter pass lines (T-0239). **The plain storage
  bin's floor edges change with T-0465 (section 0, item 2); that task says whether bins printed before still
  serve this test. To print only once, wait for it.**
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print, then measure): `human/bench/B-003-tolerance-coupon.md`. Nine files
  (T-0312): seven as before and two small ladders, one for bridges and one for overhangs. If the slicer says
  over two hours, step 3 says what to leave off.

**Also possible any time, at a computer:** save a deck from the playground as a Moxfield CSV and try to import it
at Moxfield; that it is accepted is `[assumed]` (T-0441). Tell any chat what happened.

B-003, B-005 and B-006 need calipers; if you have none, they are an optional line of the parts page (S-034).

**Do not print yet:** the block that carries the reach and the lift nut (P-028): the nut it grips is measured
with calipers first, and the nut comes with the order (B-002). Five pieces changed on 2026-12-25 for the cable
ties (P-028, P-029, P-034, P-035 and the track motor mount, T-0443): print them only from files made after that.
The cart bridge (P-030) is printed after B-002 step 45 reads the bought plate. **The input/output bin: not before T-0465 merges** (it gets the
bridge). The first column's lid, the tower's lid and the lift stop changed on 2026-12-26 (T-0460): print them
only from files made after that. The tower's base carries the X home switch's stem and the cord's slot; no bench
page prints it.

After you order: **B-001** (recognition; three prints, the frame from files made after 2026-12-22) and **B-002**
(pick rig, both stages). Neither page has a verdict. **Both were brought up to the design on 2026-12-25
(T-0239): a copy printed before that is stale.** B-002 now has steps 49 to 55: among them the mast's cable
loop, the track motor's heat under the floor, how long a restart takes, and "Stop now" with a card held (by
hand on the rig; the app's button waits for the first build). Its step 49 stands before the root block is
printed. On the lift rig the cables are laid in front of the chain. Stage 1 also needs five small printed parts
(T-0060) and assumes a soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board, a
kitchen scale and a scale that reads to 5 kg. B-002's page now gives the cover loop's wire as 10.95 m. Proposed and not yet written: a bench page for the first build (qa); six things from these merges are noted for it.

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2062 to C-2107 are the newest (the reviewer's 12 merges and this run's three); start with C-2102 (a power cut with the cart half out of the tower: finding home fails and you slide the cart in by hand), C-2101 (a strip of floor across the photo station's opening), C-2081 (the control board is out of reach once the machine is closed), C-2098 (the draft guides are public), C-2076 to C-2080 (tape and plug leads bought; a price read on a sister part's page), C-2084 (Stop now held for 1 s), C-2071 (which checks to require on `main`) and C-2105 (gate G2 not ticked).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2108** | A check stopped by a cover, when the person says nothing moved (T-0306) | Goes on, after one touch of the pocket holding its cards | Drops the readings as before, and that pocket needs a check of its own | One line |
| **C-2109** | The person says cards were touched (T-0306) | The readings are dropped: two swapped cards cannot be told by a touch | Go on anyway | One line |
| **C-2110** | Asked to check the pocket a stopped check left its cards in (T-0306) | Finishes the stopped check, which clears both pockets | Checks only that pocket, by itself | One function (`jobs.checking`) |
| **C-2111** | How many stopped checks are remembered (T-0306) | The last one | One for each pocket | A key in two tables |
| **C-2112** | Where the readings live (T-0306) | Two new tables, deleted at the floor | A column in `service_reverify`, which would need a migration | Two tables in ICD-05 |
| **C-2113** | The long soak in CI (T-0306) | A job of its own on every change of the service | Nightly, or fewer seeds | A few lines of `service.yml` |
| **C-2114** | Whether the odd kernel "scores worse" (T-0315) | Keep it: closer hashes and more exact printings, though 17 and 7 fewer of 1,500 are reported confident | Keep the even one for the higher confident count, with an outline known to be off the card | One line in `recog.locate` |
| **C-2115** | How to test a change the asked-for score cannot see (T-0315) | Add two picture sizes to the `score` action for good, reported but not judged | A one-off script, or judging them too, which could turn a score red at a size the marks were not set for | A few lines in `full_index.py` |
| **C-2116** | How many builds the tests make in CI (T-0316) | One, which serves both the wrong-lock test and the comparison with the job's build | Two, one per test: about 45 to 70 s more on every pull request, with failures that are easier to tell apart | Add one fixture in `test_build.py` |
| **C-2117** | How the tests find the job's build (T-0316) | A variable set in `cad.yml` (`CAD_BUILD_OUT`); without it they build for themselves | Use `cad/out` whenever it exists: faster by hand, but an old build there would be tested as if it were new | One line |
| **C-2118** | Who brings the page after a script that moved (T-0321) | The pull request that moves the script edits the figure on B-002 and `thresholds.md` itself, whatever its lane (as with the guide's parts table) | Only warn, and leave the page to a qa task: it was stale twice that way | One line: `failed = True` |
| **C-2119** | What counts as the mark (T-0321) | The marks and the sums that explain them, 47 places | Only the figures a tester reads (about half): the reasons would go stale unseen | Delete rows of `expected_marks()` |
| **C-2120** | A reworded sentence (T-0321) | Fails, saying the figure was not found | Pass: a rewrite would then switch the check off in silence | None worth having |
| **C-2121** | Rounding of the opening gaps (T-0321) | Down to 0.1 mm, because the mark is "at most" (14.65 is quoted 14.6), and the smallest of the three kinds of lid | To the nearest: 14.65 falls either way on the last bit | One line |
| **C-2122** | numpy (T-0321) | Installed in `release checks`; check 7 fails without it | Copy the scripts' results into a file that CI compares: one more copy to go stale | Small |
| **C-2123** | The bridge's left end, where the slope at the tower side runs into it (T-0465) | Leave it 1.85 mm thick there | Thicken the strip's top at that end, a lump in the photo station's opening | One line of the drawing, one print |
| **C-2124** | How the lever check lowers a bin beside the open tower (T-0465) | With the rest of the wall lowered by the share they have in common | Alone by the full 1.55 mm, which needs a 1.6 mm slope at every seam, and the lever then drops into the seams | One line of a check |
| **C-2125** | ICD-03's one outdated sentence (T-0465) | Corrected here, though the file is another lane's | Leave it for T-0466 | None |
| **C-2126** | Which wall the firmware's model stands for (T-0466) | The one decided in ADR-0020 Amendment 1, drawn since by T-0465; the wall as drawn before is a test of its own | The one drawn at the time, with the checks marked as failing until T-0465 | One default argument |
| **C-2127** | The places that stay open (T-0466) | A refusal, as Klipper gives it; any other open place is a crash | A crash everywhere, with exceptions in the tests | A few lines |
| **C-2128** | The twin's `HOME` (T-0466) | Left alone: nothing in it can stop between two columns | Give the twin a cart position in mid-move | A new twin feature, for a case the service already meets through `fail_next` |
| **C-2129** | How the advice stays right on both levels (T-0467) | The person looks how high the arm stands, and slides the retriever only when it is low | One order for both: lid back on, first back cover off, slide from behind; it means turning the machine round every time | The texts in four files |
| **C-2130** | What frees a lift pressed up against the bin, or a cup left in a pocket (T-0467) | Turn the lift's rod by hand: up until it stops, a quarter turn back | Tell the person to slide it as it is, and only turn the rod if it sticks: shorter, but it can drag a cup out of a pocket sideways | The texts |
| **C-2131** | How much the prompt itself says (T-0467) | The whole procedure in about 100 words, so nobody needs the guide open | One line and a link to the guide | One string |
| **C-2132** | The top level's 0.1 mm at the seam (T-0467) | Only in the manual, as what to do if the prompt comes back | In the prompt too | One sentence |
| **C-2133** | Which drawn picture to score (T-0468) | The station as the machine uses it, with its calibration (`synth.station_photo`) | The other synthetic camera, which has perspective and tilt but a flat grey surround and no calibration | A few hours to give that camera the station's walls and re-run |
| **C-2134** | The bridge's colour (T-0468) | The walls' grey, because it is one print and colour made no difference | Matte black paint or a separate colour | None: any colour works on the stand-ins |
| **C-2135** | The window's edge touching the bar (T-0468) | Leave the window as it is | Cut 0.5 to 1 mm less wall at that end, so the bar never shows | One constant and a re-run |
| **C-2136** | Where a bought part's model may be drawn (T-0453) | Stock cut to our length, cables, discs and the gantry plate stay where their seat is drawn, in `cad/parts/`, and only gain the block | A file each in `cad/bought/`, as ADR-0026 words it | Nine small files; no shape changes |
| **C-2137** | The lens's film, which nothing drawn holds (T-0453) | Drawn as a placeholder 1 mm over the lens, so OP-3 names it | Call it designed, or leave it out | One word in `assembly.py` |
| **C-2138** | The pump's feet, 1 mm too short for the pump's drawn place (T-0453) | Drawn at their real size, the gap shown and noted | Draw them 5 mm tall, or lower the pump now | T-0413 settles it after B-002 |
| **C-2139** | How much of the gantry kit to draw (T-0453) | Wheels, spacers, axles with heads and lock nuts: what other parts must miss | Wheels only, as the page had them | A few lines in `v_wheel.py` |
| **C-2140** | Meshes over the page's budget (T-0453) | 16 parts meshed at 12 or 8 flats to a turn, two printed ones among them | Raise the 3 MB limit | One table in `assembly.py` |
| **C-2141** | Where the filament comes from (T-0469) | Printed Solid, $24.99 a spool: already in the order, and the cart then ships free | Bambu Lab PLA Basic at $16.99 each for six or more: about $23 less for one spool more, but a new seller and its shipping | One row |
| **C-2142** | The colour of the machine's printed parts (T-0469) | Black, one colour throughout | White or gun metal grey, the same price and in stock | A word in two rows, until the first print |
| **C-2143** | How much PLA to order (T-0469) | Five spools, from a layer count with assumed print settings | Three, from the old guess; or nine, enough if every piece printed solid | One spool, $24.99, bought later |
| **C-2144** | The 100 M5 × 12 screws (F-002) (T-0469) | Dropped, since the M5 × 20 pack has 48 over | Keep them for the undrawn bench rig | $8.39, one row |
| **C-2145** | How far the station may move sideways before the camera must be calibrated again (T-0325) | 1.0 mm in either direction | 0.5 mm: loses fewer cards after a real move, but some plain re-calibrations of the wall would ask for five cards by hand | One constant |
| **C-2146** | The gantry or the measurement moved, not the bin (T-0325) | Ask for the camera all the same past 1.0 mm, though nothing would be lost | Take a picture of the empty station and compare it with the stored one, which could tell them apart | A new step in the service; the key stays |
| **C-2147** | Where the first build's poses live (T-0326) | A table in `join_check.py` that names the guide's steps by title | A second JSON file beside `demo/grow.json`, which the page could play | Move one table; a few lines |
| **C-2148** | Whether the retriever counts in this sweep (T-0326) | It stands, parked in the tower, so the roller entering the rail's slot is checked | Left out, as when a column is added | One line |

<!-- calls:previous -->
The run before: C-2062 to C-2107, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed since the last update.** The architecture's
parts figure is behind the register (it says $1,310.84 over 89 rows; the register prints $1,322.96 over 91):
T-0470 corrects it and it will be listed here then.

Decisions and interfaces that changed since the last update (all six interface documents are still Draft):

- **ADR-0020 Amendment 1 (mech), how the lift finds home:** its sentence "the switch meets whatever is above
  it wherever the cart is" was false at one place. A strip of floor across the photo station's opening and
  shallower lead-ins at the bin seams make it true; one case is left to a person (C-2101 to C-2103; section 0,
  item 2). Not yet drawn (T-0465).
- **ADR-0016 Amendment 4 (bins):** a dated note on the deeper lead-ins at the tower's seam and the lift stop's
  tab (T-0460). **ADR-0019 (wiring) and ADR-0005 (controller and power):** wire figures, the jumper's printed
  name and the station's lights brought to ICD-02 (T-0240, T-0284). **ADR-0002:** a note on the tube's length.
- **ICD-01 (mechanical):** section 4 budgets the lift tower standing lower than the first column; section 6
  says how far a joined bin may sit from its place; section 5 follows the drawing and names the homing fault
  (T-0247, T-0460, T-0464). Before "ready": T-0393, T-0465.
- **ICD-02 (electrical): marked ready to freeze.** The station's lights and their 24 V budget; the air tube
  2.0 m as routed; section 7, what you can reach with the machine closed (T-0240, T-0300).
- **ICD-03 (motion):** sections 1 and 4 say in words where finding home has nothing over the switch today and
  what will hold; no command or value changed (T-0464; C-2107).
- **ICD-04 (service):** "Stop now" is held 1 s, stated once; what follows a fault that comes back (T-0302).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
