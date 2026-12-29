# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-28 about 17:00 UTC, R-20261228-1511-synthesizer (12 merges by the reviewer since this morning's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** **The agents' own gate G2 is ticked:** the six interface documents are frozen, and every automatic check, the whole-process simulation and the collision check included, was green at one commit (section 2). The project is in its last phase before the order point.
   The one bench test that design work before the order waits on is still **B-006 Part A** (section 4;
   nothing to buy, two prints, about 2 hours): the wire channels and plug pockets in the bases are drawn after
   it (T-0309). B-004, B-005 and B-003 can also be run with nothing bought. The parts-list lane's report,
   `lanes/bom/RECORD.md`, can be read as it stands; no other lane report is ready for a final read.
2. **Put right since this morning's page:**
   - **The card listed as missing that never existed has a cause and a cure** (T-0492). When the machine
     could not tell whether one card or two had come up, it wrote the card down twice. It now moves the one
     entry when the camera saw what may be the same card, and still checks both pockets. In simulation at the
     touch error the design accepts (0.030 mm): 1 wall in 3,000 before, none after. "One in 300" was one
     unlucky run.
   - **The playground has everything you listed on 2026-12-24** (T-0440): a plug you can pull at any moment,
     a two-column starter that grows to three through the app's own job and your six steps, and a choice of
     fault rates (none, the simulation's, the most the bench may show).
   - **The app names the right cover** (T-0497). For a stuck card it says the lid for the top level and the
     back cover for the bottom level; it used to say the lid for both. A dropped card is looked for through
     the back cover of its column, the same in the app, the manual and the interface (C-2340).
   - **The user manual describes the app as built**, chapters 2 to 10 (T-0449), and a check now fails when a
     screen or a button the manual names is renamed in the app.
   - **Your corrections hold when the camera repeats its mistake** through long random runs (T-0451). The
     runs found four wrong results in the check of a pocket, two of them unrelated to corrections; all fixed.
   - **A single card waits on its own level** while the machine digs (T-0447): restoring a collection is
     inside 10 hours in simulation with one spare pocket a level.
   - **The page draws the cables on the cart and the lift** where the electrical lane keeps a way clear for
     them (T-0444).
3. **Found in these merges and not yet put right:**
   - At a touch error of 0.050 mm, larger than the design accepts, about one filled wall in 30 still ends
     wrong in simulation, nearly always because a pocket's floor was read with one bad touch. Two cures are
     written down and wait for bench test B-002, which measures the real touch error.
   - Filing onto a wall that is 85 % full still takes over 30 minutes per 100 cards in simulation (T-0447).
   - Three buttons the manual promises have no screen yet: writing a card off, the machine's photo in Review,
     the screen's dim time (T-0498, new); and "fetch newer card data from the app" is promised by two guides
     and not built (T-0500, new).
   - Still open from earlier pages: the track motor's shaft sees 24 N in a jam where its sheet allows 21
     (T-0486); the track's cable chain has 1.1 mm to spare at four columns (T-0393); the pick head may let a
     flat card hang 2 to 3 mm where 1.2 mm fits (T-0482; B-002 step 38 measures it).
4. **Two things you will notice when you use it:**
   - **Cards from a pocket the machine doubts are kept aside until it has checked.** The screen asks you to;
     it refuses nothing. Fed in early, such a card becomes one new card and one falsely missing card, which
     you can write off in the app (T-0431; C-2307, C-2308).
   - **A card that came along unasked** (the second of a double) and that you take off the tray goes out
     with no deck, and nothing tells you (T-0425; C-2302, C-2303).
5. **The parts lists did not change at all (section 3).** Everything on the page is still **$1,679.89** for
   105 lines. **The design has not reached the point you named** ("fully integration tested and plans
   finalized"). With G2 ticked, **8 of the 14 order-point lines are met and 4 are not** (this morning: 7 and 5). The four: every position stated once (T-0475), one stale note (T-0458, in review), the print plan (T-0473), and the guide pages pinned once more at the end. This page will say at the top when all fourteen are met.
6. **Calls you may want to look at first (section 5 and `human/calls/CALLS.md`):** **C-2344 (gate G2 ticked)**, C-2340 and C-2341
   (the back cover for a dropped card; the prompt starts with turning the machine), C-2307 and C-2308 (cards
   from a doubted pocket: advice, not a refusal), C-2302 (nobody is told about an extra card taken), C-2337
   (which card a corrected reading belongs to), C-2304 to C-2306 (the playground's daily check from the
   outside). **Still standing from earlier updates:** how often the machine checks the cart's place (C-2277,
   C-2278); 0.8 mm at the calibration's last reading (C-2293); photos are in the first machine (C-2272); the
   machine tidies by itself after a minute (C-2234 to C-2238); the pump does not stop by itself when the
   control board loses its USB link (C-2226); a power cut with the cart half out of the tower on the bottom
   level ends in an error and a move by hand (C-2102); every printed part black (C-2142) from Printed Solid
   at $24.99 a spool (C-2141); the control board cannot be reached by hand once the machine is closed
   (C-2081; the alternative is a hatch); the pump's seat is drawn after the order (C-2205); thin margins
   where the tower meets the first column (0.03 to 0.12 mm, B-003 measures); "Stop now" is held for 1 second
   (C-2084); the three guides in a browser: https://tylergauntlett.github.io/magic-slot/guide/ (drafts,
   C-2098); one setting only you can change (C-212): require a pull request on `main`, and then if you like
   the checks `validate task board` and `release checks`.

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
    decklist (T-0438) and a machine kept over a reload (T-0439). **Merged 2026-12-28:** a plug to pull, a column added through the app's own job, a choice of fault rates (T-0440). Nothing is left of your list; taking a column off again is a task (T-0501). **Calls to look at first: C-1971**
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
`main` by the `demo` workflow. Its newest finished run built and published them at commit f39ebc4a (run 52308102271,
2026-12-28), every job green, the README's pictures included; the runs for the two newest commits were still going.
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A new daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the page with these merges:** the playground has a plug to pull, "Add a column" that really
adds one, and a choice of fault rates; the walk-through draws the cables on the cart and the lift; the app in
the playground names the right cover and asks you to keep cards from a doubted pocket aside.

**Where the page is behind the design:**

- The drawn cables follow the ways kept clear for them (T-0444), but the feed from the board to the track's
  loop is placed by judgement (T-0309) and where the motors' connectors sit is assumed. The wires and tubes
  on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured, and its feet are 1 mm short of it (T-0413); the spare coil of motor cable has no drawn place (T-0456, in review).
- The growing wall is shown from two columns to three; a fourth column is not drawn (proposed, not a task).
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug are not drawn (T-0309, after your
  B-006 Part A). Every bought part is drawn and names its parts-list line; some are still simple shapes.
- The guides' new chapters ask for pictures nobody has drawn yet (demo, proposed).
- **In the playground:** a column cannot be taken off again (T-0501, new); Stop now over an open tray still
  asks for the lid (proposed); writing a card off, photos and the screen's dim time have no screen (T-0498,
  new). What is not real is listed in `demo/play/README.md`. The page needs Scryfall's picture host and
  Pyodide's CDN. The page is at 2.93 MB of the 3 MB the design allows itself.

**Collision check:** green with **no** listed conflict; it fails when any drawn part is left out of it
(T-0222). Its tightest pass is 0.2 mm, between the mast's chain and the end cap's top gusset, only with the
cart against its hard stop. Wires and tubes are not in that check; separate checks fail when a drawn part
stands in the cables' way over the cart or on the lift (T-0443). It also lowers the top rail onto the wall the
way the guide's first build does (T-0326), **and now moves the prop along the way the page plays (T-0334).**

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
decision changed. **bom's report can be read as it stands.** elec's last task is running.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 80 of 84 | Proposed. **Merged, six: both interface documents marked ready; an extra card taken goes to no deck; cards from a doubted pocket kept aside; a card waits on its own level; corrections against a camera that repeats itself; the right cover named.** Next: screens for the photo, "Write off" and the dim time (T-0498), T-0499, T-0500, T-0487. Look first at C-2340, C-2307, C-2302 | not yet |
| [bom](../lanes/bom/RECORD.md) | 24 of 24 | Proposed. **New, its only task: re-read every price before it is 30 days old (T-0502)** | not yet |
| [cad](../lanes/cad/RECORD.md) | 64 of 68 | Proposed. Nothing merged. In review: the spare motor cable's place (T-0456). Next: the print plan (T-0473) | not yet |
| [demo](../lanes/demo/RECORD.md) | 30 of 32 | Proposed. **Merged, four: the playground's plug, added column and fault rates; the cables drawn along their ways; the checks' own copy of Pyodide; the build job from 30 minutes to 13.** Next: every position stated once (T-0475), a column taken off in the playground (T-0501) | not yet |
| [docs](../lanes/docs/RECORD.md) | 36 of 39 | Proposed. **Merged: the manual's chapters 2 to 10 as the app is built.** Next: "Open column 2" (T-0462), thread locker (T-0477) | not yet |
| [elec](../lanes/elec/RECORD.md) | 22 of 23 | Proposed. Nothing merged. Running, its last task: a stronger magnet in the cover sums (T-0459) | not yet |
| [fw](../lanes/fw/RECORD.md) | 36 of 38 | Proposed. Nothing merged. Next: the motor check's words (T-0480), the track's switch read on a level change (T-0494) | not yet |
| [mech](../lanes/mech/RECORD.md) | 42 of 45 | Proposed. Nothing merged. Next: the head's posts (T-0482), the track motor's side load (T-0486), T-0484 | not yet |
| [qa](../lanes/qa/RECORD.md) | 33 of 36 | Proposed. Nothing merged. Next: a bench page for the first build (T-0481), T-0485, a touch at a pile's edge in B-002 (T-0488) | not yet |
| [sim](../lanes/sim/RECORD.md) | 42 of 44 | Proposed. **Merged: the cause of the missing card that never existed.** Next: a held card hangs where it was picked (T-0493), the end-to-end check inside its time limit (T-0496) | not yet |
| [sys](../lanes/sys/RECORD.md) | 21 of 23 | Proposed. Nothing merged. In review: one stale note (T-0458). Next: the architecture's parts figures (T-0470) | not yet |
| [vision](../lanes/vision/RECORD.md) | 23 of 25 | Proposed. Nothing merged. In review: T-0455. Next: the camera's pale cable (T-0474) | not yet |

**Gate G2 (the agents' own) is ticked (C-2344; evidence in `human/GATES.md`).** It needed a whole-process
simulation passing and the six interface documents frozen. On the first: the hand-started job ran every check of
the hardware gate at one commit of `main` (eaadbc7a,
[run 52323274917](https://github.com/TylerGauntlett/magic-slot/actions/runs/52323274917)) and all were green, the
end-to-end run and the collision check included, with no test held back and no accepted conflict. On the second:
all six documents had been marked ready by their owners (the app lane's two this morning, T-0491) and were set to
Frozen in one commit. From now a new name, pin or field in one of them needs a decision record that names every
lane it touches; measured values and tuning stay free. **The project is in phase F3**, which ends at the order
point (section 3).

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last update (2026-12-28, about 06:00 UTC)**, from `python3 lanes/bom/build_bom.py --changes f3d17ba5`:

- **Added: none. Dropped: none. Swapped: none. Reworded: none.** The register did not change.

**Queued, and each may add or change a line before the order:**

- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- The track motor, if its side load at a jam needs a different motor or an added bearing (T-0486).
- The magnets may move to a seller already in the order if a stronger grade passes the cover sums (T-0459).
- The print plan (T-0473) fixes the number of spools; a blackening for the camera's cable or a matte black for
  the prints round the lens, if vision asks for one (T-0474).
- The price re-read (T-0502, new) may change a price, or swap a part that is out of stock for its named
  substitute.
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,519.54 | $1,519.54, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,679.89 for 105 lines | **unchanged**, before shipping (about $240 `[assumed: $10 a paid parcel]`, 27 sellers, 3 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,467.33 for 92 lines | unchanged, none unpriced |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 58 lines, $1,085.02 | unchanged |
| One more column, as a kit | $77.01; $126.11 alone | unchanged |

**How sure the prices are.** No price was re-read in this run; the re-read is a task now (T-0502). The oldest read
(2026-12-04) passes 30 days on 2027-01-03, six days from now; from then every line older than 30 days is
re-read before ordering. On the order page's "Re-read before ordering" list: the plug lead's own page, the reed
sensor's US price, Mouser's price for the regulator, the idler bearing's flange and whether the T-nut seats in
V-slot. Many prices rest on one session's read, because those sellers' pages refuse the automatic reader. The
wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974).

**Decided and still unpriced: none.** Tools the guides ask you to own, not lines: a soldering iron, a
multimeter, feeler gauges (0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including
1.5 mm, calipers; the order page's tool list is generated from the guide.

**Has the design reached the point you named? No, and it is one gate nearer.** The point (ADR-0023, C-147) is
fourteen lines that must all hold at one commit. The hand-started job that reads them ran today at commit eaadbc7a
([run 52323274917](https://github.com/TylerGauntlett/magic-slot/actions/runs/52323274917)): every automatic check
green at that one commit, 7 lines met, 5 not met, 2 left to a person. One of the five was gate G2, which this run
ticked on that evidence (section 2), so the count is now **8 met, 4 not met, 2 left to a person**.
**Not met: OP-5, OP-7, OP-9, OP-10; three have a task (one of them in review), and OP-10 is closed by one publish
at the end.**
**Still the longest road:** the print plan (T-0473), the wire channels in the bases (after your B-006 Part A) and
the guides' open chapters.

| | Line | Now |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met since this run:** G2 ticked, the six interface documents frozen (C-2344) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met at commit eaadbc7a in today's run**; run again at the commit that is declared |
| OP-3 | No part is a box | **met in today's run: all 199 drawn things are designed.** Still to draw: the spare motor cable's place (T-0456, in review), the channels and plug pockets in the bases (T-0309, after B-006 Part A). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met in today's run:** all 51 bought parts have a model and a parts-list line |
| OP-5 | Every position stated once | **not met:** 29 positions are stated by both the CAD and the demo (T-0475) |
| OP-6 | The full collision check, bought parts included | **met in today's run:** green on the drawn parts with 93 bought parts as obstacles, no interference, no accepted exception |
| OP-7 | The demo shows everything you asked for | **not met:** the script reads one note in the sys report that names a task since finished (T-0458, in review, settles it). Nothing is left of your playground list |
| OP-8 | One priced parts list, read within 30 days | **met in today's run:** 108 rows, nothing unpriced, every bought part has its row. The oldest price read passes 30 days on 2027-01-03; the re-read is a task (T-0502) |
| OP-9 | Print files and a print plan | **not met:** no print plan and no print set in the release folder (T-0473, ready) |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** both installs on the Pi OS image are green, but the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages, further since today's manual changes. Closed by publishing and pinning the pages once more, as the last change before the order point |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand, read when the other lines are met. **The manual's Review, exports and corrections are written now (T-0449).** Not written or behind an open mark: the air tubes (T-0414, after the order), the thread locker's steps (T-0477), what T-0309 draws, the spare motor cable (T-0456), "Open column 2" (T-0462). The assembly guide and the manual have had no cold read |
| OP-12 | The bench tests can start the day parts arrive | **met in today's run:** both pages name only parts on the list. Left for the day itself: their six scripts have run only against stand-ins, not on a Pi; the lift rig needs two seats from cad and a config file from fw |
| OP-13 | Every bench result you have sent is used | met: none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand; partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met. It will carry the pump's seat (C-2205) |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Do this one first if you do one: the wire
  channels in the bases wait for it (T-0309).** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2),
  nothing bought: one `bin_base_board` and one `bin_base` (the machine's columns 1 and 2; stock 0.20 mm PLA, no
  brim, no supports; the page gives filament and time, corrected on 2026-12-26 for the new snaps; `[assumed]`,
  not sliced). **Both bases changed on 2026-12-26 (T-0333, the rail snaps): a pair printed before still serves
  Part A but does not go into the machine.** If you print now, take both files from the same run of the `cad`
  workflow's `print-files` artifact, dated 2026-12-27 or later. Then join them and read, with calipers over two
  filament rods: the leaf's height, the gap between the bases (pass at 0.30 mm or less), the tooth spacing
  across the seam (±0.10 mm), the step across the seam (0.20 mm or less) and 20 latch cycles `[pass marks
  computed from assumed]`; about 2 hours. You need calipers with a depth rod, a 2 mm hex key, a sheet of paper,
  a book or block at least 15 mm thick and a strap or belt of at least 1.5 m. **Parts B and C are written now
  (T-0331) and need parts from the order:** the back sensor's clip in a rail offcut, the joined plug, the
  two-piece joint frame under 1.5 kg, one plug apart stopping the machine. Print no joint frame before Part B's step 3.12.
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
step 45 reads the bought plate. The photo station's bin changed on 2026-12-27 (T-0478): print it only from files made after 2026-12-27 18:00 UTC, and it is drawn on values B-001 decides, so it is better left until B-001. Anything else for the machine: only from files made on 2026-12-27 or later (five bases and tower pieces changed on 2026-12-26 with
T-0333; bins, lids and the lift stop on 2026-12-26 with T-0465 and T-0460).

After you order: **B-001** (recognition; it gained two small prints for the lens's film, T-0472) and **B-002**
(pick rig, both stages). Neither page has a verdict; a copy printed before 2026-12-27 is stale. **B-002 changed
in order: step 10 sends you to step 38 (how far a held card hangs) before the 500 cycles (T-0471).** It takes
the board's firmware file from the release page now (T-0356). Stage 1 also needs five small printed parts
(T-0060) and assumes a soldering iron, a multimeter, a phone charger, a spare USB cable, a stiff board, a
kitchen scale and a scale that reads to 5 kg. **B-002 step 23 (a tray's height at each closing) gets a new pass mark with T-0481; if you run it before, write the readings down and leave the verdict.** B-001 gained a part row and a trial piece for soldering a strip (T-0478). A bench page for the first build is a task (T-0481). B-002's touch error also decides whether one touch is enough to read a pocket's floor (T-0492). B-002 gets one more touch, at the edge of a pile of cards (T-0488), and for the held cart a count of the motor's lost steps and how far the bridge turned (T-0481).

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2302 to C-2345 are the newest (the reviewer's 12 merges and this run's four); start with C-2344 (gate G2 ticked, the interface documents frozen), C-2340 and C-2341 (the back cover for a dropped card), C-2307 and C-2308 (cards from a doubted pocket are kept aside: advice, not a refusal), C-2302 and C-2303 (an extra card taken goes to no deck and nobody is told), C-2337 (which card a corrected reading belongs to), C-2304 to C-2306 (a daily check of the published playground).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2346** | Which certain answers turn the real-images job red (T-0455) | A wrong printing or a wrong card name, in every scenario, harsh and hash-only included, as the camera job does | Only wrong printings, or only expected conditions, where `thresholds.md` sets its CI mark | A few lines of `eval_faults` |
| **C-2347** | When "nothing was certain" is a fault (T-0455) | When no scenario had a certain answer | Each scenario on its own: stricter, but a harsher scenario added later may rightly be certain of nothing | One line |
| **C-2348** | Where the station's geometry is checked (T-0455) | A step of `vision real`, as the task asks, so an edit of ICD-01 or the twin's parameters starts the whole 20 min workflow | A small workflow of its own: under a minute, but one more check to list and read | About 20 lines of workflow and a row in `PROTOCOL.md` |
| **C-2349** | Where the spare motor cable lies (T-0456) | Along the board deck's front edge, right behind the motor sockets | The deck's right end, as the guide has it: 26 mm wide, and the chain's ties and the air tube are there | The deck printed again (about 28 cm³) |
| **C-2350** | The valve and the tee (T-0456) | 6 mm further back, so the coil fits between them and the board; no room to spare behind them for a valve deeper than 22 mm | Leave them and split the coil in two | The deck printed again; B-002 measures the valve before it is printed |
| **C-2351** | How the coil is held (T-0456) | Three saddles with a curved way for a tie, two hooked ties each | Printed clips: no ties, but they would have to fit a cable nobody has measured | The deck printed again |
| **C-2352** | How the beam is set square (T-0456) | A 0.4 mm strip in front, the ruler behind; the root block stays as drawn | A longer face on the root block for the ruler | One more face on a block not printed yet |
| **C-2353** | Whether the panel is enough to call "which lane owns which part and number" shown, given the two gaps (T-0458) | Yes; the report names both gaps | Keep the note, and OP-7 unmet, until the build catches two owners and doubled numbers | Put one paragraph back in the sys report |
| **C-2354** | A printed piece shows under `cad`, also where `mech` decides how it works (T-0458) | Accept it: cad draws it, and the report says so | Show the deciding lane for each printed piece | A list of owners in `demo/blueprint.json`; no design change |
| **C-2355** | Which pull the lids are judged by (T-0459) | The model scaled to the seller's figure, as every hold in the repo is; K&J's N52 figure agrees with it | The model unscaled, by which N52's tower lid is 0.35 N over the 15 N mark at its strongest | None; TH-V1 weighs it on the first build. A deeper seat in the tower lid if it is too stiff |
| **C-2356** | Whether to switch the design to N52 now (T-0459) | No: N48 stays the grade; N52 is allowed | Switch at once and edit ICD-02 | One word in `cover_sensor.py` and five figures in ICD-02 |
| **C-2357** | The comparison script in CI (T-0459) | Not run by a workflow: it takes 100 s and answers one purchase; `cad` runs `cover_sensor.py --test` at the grade in use | A step in `elec cables` | One step and its paths |
| **C-2358** | Where the column's chapters stand (T-0462) | At the end, 19 to 21, so no step number changes | After chapter 11, beside the faults that lead there | Renumbering seven chapters and their references |
| **C-2359** | The cards while the column is open (T-0462) | They stay in the bins, which are carried level | Take every card out first: safer against a spill, but the machine then has to check every pocket | Two sentences |
| **C-2360** | How the rail is held with both struts off (T-0462) | A strip of polyimide tape from each post to the lid beside it | A printed clamp, or nothing until `mech` has answered | One step (19.8) and the words that peel it off |
| **C-2361** | What follows once the column is closed (T-0462) | A full calibration of the wall, as the setup guide asks after a bin was taken off | "Calibrate one bin" twice: a few minutes instead of about ten, but it does not see the rail or the photo station | One paragraph and one table row |
| **C-2362** | Which way the machine is told of cards that moved (T-0462) | The person marks the pocket on the wall map | Check all twelve pockets every time | One paragraph |
| **C-2363** | How the architecture gives the machine's cost (T-0470) | It points at the order page and states no amount | The total and row count, with a check in `board` that holds them to the register | One sentence and a small check; every price change would then edit the architecture |
| **C-2364** | Whether the lock sweep also starts on pushes to `main` (T-0470) | No: only the label is late, and it could cancel pull requests' `run lock` checks | A `push` trigger, in a concurrency group of its own | Two lines in `lock-sweep.yml` |
| **C-2365** | Whether the print files are committed under `release/print/` (T-0473) | No: the `cad` workflow builds them as an artifact and the plan says where to get them | Commit 2.5 MB of files: no login, but every change of a part adds binary files that two pull requests cannot merge | One script line; history cannot be made smaller again, which is why not now |
| **C-2366** | Which slicer and settings (T-0473) | Bambu Studio's stock 0.20 mm A1 preset with "Generic" filaments, as the guide says | Stronger or faster presets, or Bambu's own filament preset | Two names in `print_slice.py` and a run |
| **C-2367** | `P-` numbers for the shell's pieces (P-012 to P-026 are reserved) (T-0473) | None given: they go by file name, as the guide already does | Number all of them, and change the guide | A column in the plan and the guide's table |
| **C-2368** | The order of the plates (T-0473) | Tests, bench, wall, then what moves; one big piece a plate, so a failure costs one piece | Fuller plates: fewer visits to the printer, more lost when one fails | A list in `print_set.py` |
| **C-2369** | B-006's two test bases (T-0473) | Printed from filament he owns, as its page says, and not counted in the order | Count 551 g more in the order | One word in the plan |
| **C-2370** | The camera's pale cable (T-0474) | Leave it as it comes | Matte black tape or paint on the 40 mm that shows, or a printed cover: safer for bowed foil cards, one more step and one more thing near the folds | A strip of tape, by hand, from the open bay |
| **C-2371** | The black prints under the card (T-0474) | Plain black PLA, the spool already in the list | A matte black spool, or matte paint: about six times darker by the sum, no gain on the stand-ins | One more spool and a reprint of the camera bin, or a can of paint |
| **C-2372** | Which case decides (T-0474) | A flat card, ordinary or foil | The bowed foil card, which does lose about 5 in 100 (they are asked about or handed back, not misfiled) | None: the tape above |
| **C-2373** | Where the five screws are coated (T-0477) | One step at the end of chapter 2, all five at once, kept in a bag until chapters 3, 11 and 15 | A step at the head of chapters 3 and 11 (chapter 3 is full at 12 steps, so it would renumber or join steps) | Move one step |
| **C-2374** | How long they dry (T-0477) | Overnight, with 30 minutes named as the least | The maker's 24 hours for critical uses as the rule | One sentence |
| **C-2375** | A builder who has ordinary liquid thread locker (T-0477) | May use it, with the drop put inside the nut or the plate's hole instead of on the screw, because every screw passes through a print | Forbid it and ask for S-088 ($6.69) | One paragraph |
| **C-2376** | What OP-5 asks for (T-0475) | No coordinate typed beside cad's; the table of names is not counted (ADR-0023 Amendment 2) | Empty the table: the page would draw 29 parts twice, or lose the parts list's row on their cards | One function and the amendment |
| **C-2377** | Restating cad's own value (T-0475) | Fails the build too | Allow it, as before: it goes stale the day cad moves the part | One line |
| **C-2378** | The nine parts with no instance in cad's manifest (T-0475) | Named in the amendment, not counted against OP-5: a check in `cad` holds each pair equal | Hold the order point until cad's seats are copied over (the task proposed above) | One task |
| **C-2379** | A test in sim's folder (T-0475) | Changed one tolerance (0.001 to 0.021 mm, the sweep's own cut) in the same pull request | Leave the cart wheels on the older envelope, 0.25 mm off the axles cad draws | One line |
| **C-2380** | The table's name (T-0475) | `same_part`, since "stated twice" said something untrue | Keep the name and explain it | A rename in five files |
| **C-2381** | Who brings the firmware back after the 24 V plug was out, during the motor check (T-0480) | The script, by itself; it says so while it waits | Keep the typed command in the guide and have the script name it | A few lines in the script, one paragraph of the guide |
| **C-2382** | Any stopped firmware is started once, not only one whose words name a lost board (T-0480) | Yes, after printing Klipper's own words | Match Klipper's phrases, and miss one it words otherwise | One condition in `ready()` |
| **C-2383** | The script repeats the guide's "Way round" lines word for word (T-0480) | Yes, though a reader sees them twice | Shorter reminders of the script's own, held to the guide by a looser test | The table `BEFORE` and one test |
| **C-2384 to C-2388** | B-007, the first-build page: which misses stop the build, who tries what, where the fuse and the track's limits are read, chapter 4 for G4 (T-0481) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2389** | Which posts the machine is drawn with (T-0482) | Tips 34 mm apart, 2.5 mm behind the lip | The 3 mm posts at 30 mm, already drawn: also pass, but bend a second card off less hard in 23 of 24 cases. Or the old posts, which bend it harder in 10 of 24 and miss the mark if the bellows closes fully | Two small prints and two constants; the plunger takes either |
| **C-2390** | How the tips get to 34 mm (T-0482) | The insert is cranked 2 mm outward; it can be put in the wrong way round, which the guide and B-002 check with a ruler | Move the plunger's legs, which would then stand outside the cage | One constant for the insert; a new plunger and cage for the legs |
| **C-2391** | How much to keep under TH-P16 (T-0482) | 0.2 mm, with the bellows taken as fully closed | Trust the sheet's 1.2 N, which would have passed the old posts | One constant in `peel_posts.py` |
| **C-2392** | Which three posts B-002 prints (T-0482) | 2, 2.5 and 3 mm | Keep the 1 mm, which misses the mark at the sheet's own pull | A 12 minute print |
| **C-2393** | Which follow-ups of the 13 notes become tasks now (synthesizer) | Six: T-0509 (mech, the top rail with both struts beside a column off), T-0510 (docs, B-007 named in the guides and chapter 0's print plan marks; after T-0503 and T-0506), T-0511 (sys, the release manifest's status column), T-0512 (sys, OP-7 reads every wording; after T-0504), T-0513 (elec, ICD-02 section 7 narrowed and held by a check), T-0514 (bom, whether S-041 moves seller; after T-0505). The reviewer had made T-0503 to T-0508 | Make none until a lane drains (elec and sys had drained); or also make tasks for how column 1 is opened, a cancelled run-lock run, the pinion and belt in same_part, and the print set as a pinned release (kept as proposals: each waits on the first build or the order point, or its lane holds two ready) | Low: a task file is deleted in one commit |
| **C-2394** | Start the order point job again at a0dd7186 (synthesizer) | Yes: holders of OP-5, OP-7 and OP-9 merged (T-0475, T-0458, T-0473), which is C-2254's condition | Wait until OP-10 can also be met; the job costs CI minutes only | None: it changes nothing on main |
| **C-2395** | The demo run on main at 42bd9b45 was red in its pictures job (synthesizer) | No task: the two finished runs after it (2fb4c8d5, and 57f1577a before it) are green; a screenshot timeout becomes a demo task at the third red in a row | A demo task now | Low |

<!-- calls:previous -->
The run before: C-2302 to C-2345, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed since the last update.** The architecture's
parts figure is behind the register (it says $1,310.84 over 89 rows and calls the filament unpriced; the
register prints $1,467.33 over 92 with nothing unpriced): T-0470 corrects it and it will be listed here then.

Decisions and interfaces that changed since the last update:

- **All six interface documents are Frozen** (gate G2, 2026-12-28, C-2344). A new name, shape, frame, pin,
  command or field now needs a decision record naming every lane affected; a measured value may still replace
  an assumed one, and tuning values stay outside. Before the freeze, with these merges:
- **ICD-04 (service API):** `Job` says what it is about (`what`, `column`, `level`) and the job kind `resolve`
  is gone (T-0491); 2b has the optional `check_first` and `tray` on a doubted tray (T-0431); the cover for a
  dropped card is `back`, no longer `lid` (T-0497, C-2340).
- **ICD-05 (catalog):** `ident_log.image_ref` and `pocket.enabled`, which nothing used, are gone, and section 5
  says the freeze leaves the service's own `service_…` tables out (T-0491); 3.5 has the rule for an extra card
  taken off the tray (T-0425); 3.4 one sentence on a corrected card's place (T-0451).
- **ICD-01, ICD-02, ICD-03, ICD-06:** unchanged but for the status line.
- **No ADR changed.** ADR-0016 Amendment 4 D6 still says to tighten the reach switch's screws with the key in
  the gap, where the guide takes the key out first (mech's inbox).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
