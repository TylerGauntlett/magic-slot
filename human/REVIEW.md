# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-29 about 13:00 UTC, R-20261229-1125-synthesizer (12 merges by the reviewer since last night's update, folded in here).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Nothing needs a decision, and no gate of yours (G4, G5) is ready.** No lane report is newly ready for a
   final read (bom's, `lanes/bom/RECORD.md`, can be read as it stands). The one bench test that design work
   before the order waits on is still **B-006 Part A** (section 4; nothing to buy, two prints, about 2 hours):
   the wire channels and plug pockets in the bases are drawn after it (T-0309). B-004, B-005 and B-003 can
   also be run with nothing bought. **If you print anything early: no joint frame yet** (T-0509). The print
   plan's two bins are in their right colours now, so its plates W5 and W6 are no longer held back.
2. **Put right since last night's page:**
   - **A fault in the wall's calibration was found and cured before any hardware met it** (T-0488, T-0516).
     Beside a pocket's wall, other parts of the pick head reached the wall before the suction cup's lip did;
     the simulated machine knew only the lip, so every check was green. The simulated touch now brings down
     the whole drawn head, and the job searches each wall from its top inward: no wall stops the job and the
     head's body never meets one. Two smaller faults nobody had seen went with it. A first calibration now
     takes about 16 minutes at three columns (was 14).
   - **The parts list holds the black filament the print plan needs** (T-0506): six spools, was five, counted
     from the slicer's grams; and the print plan prints the input/output bin grey and the camera bin black.
   - **The machine checks its cart's place more often** (T-0494): on every fifth change of level with an empty
     cup it finds the track's home switch again before the lift moves, so a stalled track motor is found
     within a few cards and put right. Filing 100 cards takes about 13 seconds longer.
   - **A tray pulled out in the middle of a cycle is no longer touched** (T-0487): the job waits for the tray
     and an intake does not end on the bay's floor. Three worse faults on the same paths are corrected.
   - **The three buttons the manual promised have their screens** (T-0498): the machine's photo of a card
     beside its printings in Review, "Write off" for a card that is out or missing, and the screen's dim time
     under **More › The machine's screen**.
   - **A column can be taken off again in the playground** (T-0501) and put back, in the same session or
     after a reload, so your "grows by a column" works both ways there.
   - **The track motor's shaft at a jam has an answer** (T-0486): the side load is about 17 % over the
     motor's sheet while a jammed cart is being pushed, and that is accepted (C-2400) because it lasts
     seconds; held afterwards it is inside the sheet. No part changed. It rests on assumed figures.
   - Checks: the end-to-end run takes 6 to 7 minutes instead of nearly 20 (T-0496); the release check no
     longer passes when it cannot read what it compares with (T-0485).
3. **Found in these merges and not yet put right:**
   - **Nothing opens the app on the tower's screen when the Pi starts, and a dark page leaves the backlight
     on** (T-0521, begun; its run ended early and the next one picks it up).
   - **The app does not yet hear the new check of the cart** (T-0519, in review): until it merges, a cart
     that never reaches its switch is reported with the wrong message.
   - The drawn pick head has been checked against the walls by the simulation's simplified shapes; the same
     check on the drawn solids is in review (T-0517). The bench page B-002 still carries a step (11c) the
     new calibration made pointless; it is taken out again (T-0522, in review). Skip it if you read the page.
   - The app, the manual and one interface document still say a calibration takes 14 minutes (T-0523). **At
     four columns it passes the 20 minutes the first-build page allows** (T-0525, new, says what that mark
     asks of a fourth column).
   - The printed rack's teeth have not been checked for the moment the track motor slips (T-0515).
   - The walk-through's page is 18 KB under the 3 MB the design allows itself (T-0524); the README's
     pictures failed to render three times in a day on a slow screenshot (T-0526, new).
   - Still open from earlier pages: with column 2 open, whether the top rail stays up on tape alone (T-0509);
     with the new posts a second card is bent off less hard in 10 of 24 computed cases (B-002 decides); the
     camera's focus on a card the head bows by up to 4.3 mm (T-0508); no guide step names B-007 yet and the
     guide lays the spare cable loose (T-0510, T-0503); the track's cable chain has 1.1 mm to spare at four
     columns (T-0393); "fetch newer card data" is not built (T-0500); at a touch error of 0.050 mm about one
     filled wall in 30 ends wrong in simulation (B-002 measures the real error); pulling its plug is still
     the only way to turn the Pi off.
4. **Two things you will notice when you use it** (unchanged): cards from a pocket the machine doubts are
   kept aside until it has checked (T-0431; C-2307, C-2308); a card that came along unasked and that you take
   off the tray goes out with no deck, and nothing tells you (T-0425; C-2302, C-2303).
5. **The parts lists changed in one line (section 3): a sixth spool of black PLA, +$24.99.** Everything on the
   page is now **$1,704.88** for 105 lines (was $1,679.89). **The design has not reached the point you named**
   ("fully integration tested and plans finalized"). The fourteen order-point lines were read again at the newest
   commit, the first with the corrected calibration: every automatic check is green there, **10 lines are met, 2
   are not, 2 are read by a person at the end.** One of the two unmet lines (OP-7) was a false alarm from a
   sentence in a status report and is put right, so the count stands where it stood last night (11, 1 and 2).
   The line truly not met is the guide pages pinned for the Pi, which are published once more as the last
   change. Before the two hand-read lines can be read: the guides' open steps (T-0503, T-0510, T-0521, T-0523)
   and the wire channels after your B-006 Part A (T-0309). This page will say at the top when all fourteen are met.
6. **Calls you may want to look at first (`human/calls/CALLS.md`; section 5 lists only the newest):** C-2400
   (the track motor's shaft over its sheet at a jam, accepted), C-2415 to C-2417 (how often the machine checks
   its cart, and never with a card held), C-2422 and C-2423 (how the calibration searches a wall, and that it
   stops at once when a search finds nothing), C-2401 (a sixth black spool), C-2421 (a written-off card cannot
   be brought back in the app), C-2429 (the playground refuses to take off a column that holds cards).
   **From last night:** C-2389 (which posts the head is drawn with), C-2360 and C-2359 (column 2 opened with
   its cards in it, the rail held by tape), C-2370 to C-2372 (the camera's cable and plain black prints),
   C-2356 (N48 stays), C-2365 (the print files come from the check's artifact, which needs a GitHub login).
   **Still standing from earlier updates:** C-2344 (gate G2); C-2340 (the back
   cover for a dropped card); 0.8 mm at the
   calibration's last reading (C-2293); photos are in the first machine (C-2272); the machine tidies by
   itself after a minute (C-2234 to C-2238); the pump does not stop by itself when the control board loses
   its USB link (C-2226); a power cut with the cart half out of the tower on the bottom level ends in an
   error and a move by hand (C-2102); every printed part black (C-2142) from Printed Solid at $24.99 a spool
   (C-2141); the control board cannot be reached by hand once the machine is closed (C-2081; the manual's
   chapters 19 to 21 are the way in); the pump's seat is drawn after the order (C-2205); thin margins where
   the tower meets the first column (0.03 to 0.12 mm, B-003 measures); "Stop now" is held for 1 second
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
    decklist (T-0438) and a machine kept over a reload (T-0439). **Merged 2026-12-28:** a plug to pull, a column added through the app's own job, a choice of fault rates (T-0440). Nothing is left of your list. **Merged 2026-12-29:** a column taken off again and put back (T-0501), which was proposed beyond your list. **Calls to look at first: C-1971**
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
`main` by the `demo` workflow. Its newest finished run built and published them at commit 9678afac (run 52504518018,
2026-12-29), every job green; the run for the newest commit was still going. Two runs before it (at f6196cd2 and
74aa089a) failed only to render the README's pictures, on a slow screenshot; that is a task now (T-0526, C-2436).
**The three guides are beside them: https://tylergauntlett.github.io/magic-slot/guide/** (T-0303). This run
could not open the pages (the session's network refuses the address). A daily check opens the published
playground from the outside, as a visitor does (T-0490).

**What changed on the pages with these merges:** in the playground a column can be emptied, taken off and put back, and the
tower's screen there names each job and calibration in the app's own words; Review shows the machine's photo of a card, a
card can be written off and the dim time set (T-0498, T-0501). The walk-through's picture did not change.

**Where the page is behind the design:**

- The drawn cables follow the ways kept clear for them (T-0444), but the feed from the board to the track's
  loop is placed by judgement (T-0309) and where the motors' connectors sit is assumed. The wires and tubes
  on the retriever are not in the collision check.
- The belt is one closed ribbon; it is not shown cut at the clamp (C-1901).
- The pump's seat is a guess until the bought pump is measured, and its feet are 1 mm short of it (T-0413).
- The growing wall is shown from two columns to three; a fourth column is not drawn (proposed, not a task).
- The wall-end switch's lever is drawn at rest while the machine counts the wall, and the lift's home lever is
  held at one angle in every frame (proposed for the simulation).
- Small screws are not drawn, on purpose (C-1587); the gantry plates are plain plates without their holes.
- The wire channels in the bases and the pocket for each column's plug are not drawn (T-0309, after your
  B-006 Part A). Every bought part is drawn and names its parts-list line; some are still simple shapes.
- The guides' new chapters ask for pictures nobody has drawn yet (demo, proposed).
- The demo lane's own list of what the page does not show is stale (T-0504); the track's pinion and the
  reach belt are drawn twice, the page's plain shape over the real one (proposed).
- **In the playground:** a column that still holds cards cannot be taken off, which a real machine allows (C-2429);
  Stop now over an open tray still asks for the lid (proposed); the firmware's new check of the cart on a level change is
  not in the simulated machine yet (T-0520). What is not real is listed in `demo/play/README.md`. The page needs Scryfall's picture host and
  Pyodide's CDN. The walk-through's page is at 2.98 MB of the 3 MB the design allows itself (T-0524 makes room).

**Collision check:** green with **no** listed conflict; it fails when any drawn part is left out of it
(T-0222). Its tightest pass is 0.2 mm, between the mast's chain and the end cap's top gusset, only with the
cart against its hard stop. Wires and tubes are not in that check; separate checks fail when a drawn part
stands in the cables' way over the cart or on the lift (T-0443). It also lowers the top rail onto the wall the
way the guide's first build does (T-0326), **and now moves the prop along the way the page plays (T-0334).**

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No headline
decision changed. **bom's report can be read as it stands.**

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 82 of 87 | Proposed. **Merged: a pulled tray is not touched; screens for the photo, "Write off" and the dim time.** In review: the app hears the new check of the cart (T-0519). Begun: the app on the tower's screen at start-up (T-0521). Next: T-0499, T-0500, then the calibration's new times (T-0523) | not yet |
| [bom](../lanes/bom/RECORD.md) | 25 of 27 | Proposed. **Merged: six black spools, counted from the slicer.** Next: the price re-read (T-0502), whether the magnets move seller (T-0514) | not yet |
| [cad](../lanes/cad/RECORD.md) | 66 of 70 | Proposed. Nothing merged. In review: the drawn head's clearance wherever the calibration comes down (T-0517). Next: one magnet grade for three scripts (T-0505) | not yet |
| [demo](../lanes/demo/RECORD.md) | 32 of 34 | Proposed. **Merged: a column taken off in the playground.** Next: the report's stale list (T-0504), room in the page (T-0524), the pictures' timeout (T-0526, new) | not yet |
| [docs](../lanes/docs/RECORD.md) | 38 of 41 | Proposed. Nothing merged. Next: the coil and the beam in the guide (T-0503), then B-007 named in the guides (T-0510) | not yet |
| [elec](../lanes/elec/RECORD.md) | 23 of 24 | Proposed. Nothing merged. Next: one assumed sentence about reaching the board, shown from the drawing (T-0513) | not yet |
| [fw](../lanes/fw/RECORD.md) | 38 of 38 | Proposed. **Merged: the cart's place checked on every fifth level change.** No task open; the guide pages are pinned once more as the last change before the order point. Look first at C-2415 | not yet |
| [mech](../lanes/mech/RECORD.md) | 45 of 47 | Proposed. **Merged: the track motor's side load at a jam (accepted, C-2400); the connectors' real height in the bases.** Next: the rail with column 2 open (T-0509), the rack's teeth at a slip (T-0515) | not yet |
| [qa](../lanes/qa/RECORD.md) | 36 of 38 | Proposed. **Merged: the release check's baseline; the touch at a pile's edge, which found the calibration's fault.** In review: that step out of B-002 again (T-0522). Next: three lines for the bench pages (T-0525, new) | not yet |
| [sim](../lanes/sim/RECORD.md) | 45 of 48 | Proposed. **Merged: the calibration on the whole head; a held card hangs where it was picked; the end-to-end run in a third of the time.** Next: T-0507, T-0518, then T-0520. Look first at C-2422, C-2423 | not yet |
| [sys](../lanes/sys/RECORD.md) | 23 of 25 | Proposed. Nothing merged. Next: the release folder's index (T-0511), then T-0512 | not yet |
| [vision](../lanes/vision/RECORD.md) | 25 of 26 | Proposed. Nothing merged. Next: focus and reader on a bowed card (T-0508) | not yet |

**Gate G2 (the agents' own) was ticked on 2026-12-28 (C-2344; evidence in `human/GATES.md`):** the six interface
documents are frozen, so a new name, pin or field in one of them needs a decision record that names every lane
it touches; measured values and tuning stay free. Since the freeze five documents changed in a value or a
sentence, each with its change-log line (section 6). **The project is in phase F3**, which ends at the order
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

**Changes since the last update (2026-12-29, about 02:30 UTC)**, from `python3 lanes/bom/build_bom.py --changes 284584eb`:

- **Added: none. Dropped: none. Swapped: none.**
- **Quantity changed: S-086, black PLA, 1 kg spools: 5 to 6** (+$24.99). The number is now counted from the
  slicer's grams plus a tenth for waste, and a check fails when a filament row is a spool short (T-0506, C-2401).
- **Reworded: S-081** (the grey spool is for the input/output bin and B-001's two card rests) **and S-086**
  (its count is no longer an estimate).

**Queued, and each may add or change a line before the order:**

- The magnets may move to a seller already in the order, saving about one parcel; a stronger grade passes the
  cover sums (T-0459). Whether they move is a task (T-0514).
- A second pack of ten micro-switches (about $30 `[assumed]`), only if none of the first ten clicks high enough for
  the lift's home (C-2266); it is not on the list.
- The price re-read (T-0502) may change a price, or swap a part that is out of stock for its named substitute.
- After the order, not before it: the pump's seat (T-0413), if it needs something bought (C-2205).

No longer queued: the sixth black spool (it is on the list now); a different track motor or an added bearing
(T-0486 accepted the load as it is, C-2400).

| Total | Last update | Now |
| --- | --- | --- |
| All needed lines | $1,519.54 | **$1,544.53**, all in O-003 |
| Only if you do not own one | $23.25 | $23.25 |
| Optional lines | $137.10 | $137.10 |
| Everything on the page | $1,679.89 for 105 lines | **$1,704.88 for 105 lines**, before shipping (about $240 `[assumed: $10 a paid parcel]`, 27 sellers, 3 of them free) and tax |
| **The machine itself** (every priced line used in the finished machine) | $1,467.33 for 92 lines | $1,492.32 for 92 lines `[derived: build_bom.py, on the order page]` |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 58 lines, $1,085.02 | **60 lines, $1,259.95**: all the black and PETG filament now counts in it, because rows are marked whole (C-2402). The bench alone prints about 260 g of black: if you ever order the subset by itself, one black spool is enough |
| One more column, as a kit | $77.01; $126.11 alone | unchanged |

**How sure the prices are.** No price was re-read in this run; the re-read is a task (T-0502). The oldest read
(2026-12-04) passes 30 days on 2027-01-03; from then every line older than 30 days is
re-read before ordering. On the order page's "Re-read before ordering" list: the plug lead's own page, the reed
sensor's US price, Mouser's price for the regulator, the idler bearing's flange and whether the T-nut seats in
V-slot. Many prices rest on one session's read, because those sellers' pages refuse the automatic reader. The
wheel-and-plate kit S-024 still reads "Unavailable" and is kept (C-974).

**Decided and still unpriced: none.** Tools the guides ask you to own, not lines: a soldering iron, a
multimeter, feeler gauges (0.15, 0.9 and 1.0 mm), a hacksaw, a mitre box, a file, snips, hex keys including
1.5 mm, calipers; the order page's tool list is generated from the guide.

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen
lines that must all hold at one commit. The hand-started job that reads them ran again at the head of
`main`, commit e36f1164 ([run 52510887327](https://github.com/TylerGauntlett/magic-slot/actions/runs/52510887327)): every automatic check
green at that one commit, the first that holds the corrected calibration, **10 lines met, 2 not met, 2 left to a
person** (last night 11, 1 and 2). **Not met: OP-10**, closed by one publish at the end, **and OP-7, which was a
false reading:** a status note in one lane's report quoted the very words the job looks for. The note is
reworded (C-2437) and the line reads as it did last night; the job is not started a third time for it. The job
ends red on purpose while any line is unmet.
**Still the longest road:** the wire channels in the bases (after your B-006 Part A), the guides' open steps and
their cold read, and the list of what stays unproven (OP-14), written when the rest holds.

| | Line | Now |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | **met:** G2 ticked, the six interface documents frozen (C-2344) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | **met at commit e36f1164 in this run**, the first with the calibration that brings down the whole head; run again at the commit that is declared |
| OP-3 | No part is a box | **met: all 199 drawn things are designed.** Still to draw: the channels and plug pockets in the bases (T-0309, after B-006 Part A). The pump's seat follows the order (C-2205) |
| OP-4 | Every bought part drawn as the part it is | **met:** all 51 bought parts have a model and a parts-list line |
| OP-5 | Every position stated once | **met:** all 47 parts and runs the drawing places take their place from it (T-0475). Nine parts the drawing's list holds no instance of are still typed in two places and held equal by a check (C-2378) |
| OP-6 | The full collision check, bought parts included | **met:** green on the drawn parts with 93 bought parts as obstacles, no interference, no accepted exception |
| OP-7 | The demo shows everything you asked for | **read `not met` in this run, wrongly:** all tasks from your changes are done; the job tripped on a status note in the sys lane's report that quoted its own search words. Reworded (C-2437); met by the script again at its next run. By hand one stale list in the demo's own report is still to be brought up to date (T-0504) |
| OP-8 | One priced parts list, read within 30 days | **met:** 108 rows, nothing unpriced, every bought part has its row. The oldest price read passes 30 days on 2027-01-03; the re-read is a task (T-0502) |
| OP-9 | Print files and a print plan | **met**, and the two reservations of last night are gone: the two bins are in their right colours and the list holds six black spools (T-0506) |
| OP-10 | Firmware and Pi software at draft in the release folder | **not met:** both installs on the Pi OS image are green, but the guide pages pinned for the Pi (`guide-20261226`) differ from today's guides in all four pages, further with every guide change. Closed by publishing and pinning the pages once more, as the last change before the order point |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | by hand, read when the other lines are met. Written since last night: three steps and a chapter of the manual for the new screens (T-0498). Not written or behind an open mark: the air tubes (T-0414, after the order), what T-0309 draws, the spare motor cable's saddles (T-0503), B-007 and the print plan in the guides (T-0510), the app on the tower's screen at start-up (T-0521), the calibration's new time (T-0523). The assembly guide and the manual have had no cold read |
| OP-12 | The bench tests can start the day parts arrive | **met:** both pages name only parts on the list. Left for the day itself: their six scripts have run only against stand-ins, not on a Pi; the lift rig needs two seats from cad and a config file from fw |
| OP-13 | Every bench result you have sent is used | met: none sent yet (seven pages, all requested) |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand; partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met. It will carry the pump's seat (C-2205) |

## 4. Bench work you can do any time (nothing to buy)

- **B-006 — the joint between two bases, and the rack across it. Do this one first if you do one: the wire
  channels in the bases wait for it (T-0309).** `human/bench/B-006-base-joint.md`. Part A (chapters 1 and 2),
  nothing bought: one `bin_base_board` and one `bin_base` (the machine's columns 1 and 2; stock 0.20 mm PLA, no
  brim, no supports; the page gives filament and time, corrected on 2026-12-26 for the new snaps; `[assumed]`,
  not sliced). **Both bases changed on 2026-12-26 (T-0333, the rail snaps): a pair printed before still serves
  Part A but does not go into the machine.** If you print now, take both files from the same run of the `cad`
  workflow's `print-files` artifact, dated 2026-12-27 or later (the print plan, `release/print/print-plan.md`,
  lists them under its bench plates). Then join them and read, with calipers over two
  filament rods: the leaf's height, the gap between the bases (pass at 0.30 mm or less), the tooth spacing
  across the seam (±0.10 mm), the step across the seam (0.20 mm or less) and 20 latch cycles `[pass marks
  computed from assumed]`; about 2 hours. You need calipers with a depth rod, a 2 mm hex key, a sheet of paper,
  a book or block at least 15 mm thick and a strap or belt of at least 1.5 m. **Parts B and C are written now
  (T-0331) and need parts from the order:** the back sensor's clip in a rail offcut, the joined plug, the
  two-piece joint frame under 1.5 kg, one plug apart stopping the machine. Print no joint frame before Part B's step 3.12, and not before T-0509 has said whether the rail stays up with a column open.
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

**The print plan** (`release/print/print-plan.md`, T-0473) has every plate in order, with filament and time
from the slicer. Its two bins are in their right colours since T-0506 (the input/output bin grey, the camera
bin black), so plates W5 and W6 are no longer held back; the camera bin itself is still better left until B-001.

After you order: **B-001** (recognition; two small prints for the lens's film, a part row and a trial piece for
soldering a strip, and since T-0474 a look at the pale cable and the black prints in the picture, step 7f),
**B-002** (pick rig, both stages) and then **B-007, new: the first build** (`human/bench/B-007-first-build.md`,
T-0481), which you read while you follow the guides. None has a verdict; a copy of B-001 or B-002 printed
before 2026-12-29 is stale, and B-002 changes once more with T-0522. **B-002:** step 10 sends you to step 38 (how far a held card hangs, and now how far
the cup closes) before the 500 cycles; it starts with the 2.5 mm posts and says which pair to try next after
doubles or drops (T-0482); step 23 is judged by the spread between any two closings; steps 56 and 57 are new;
it measures one motor wire, which decides whether the spare coil fits. It takes the board's firmware file from
the release page (T-0356). Stage 1 also needs five small printed parts (T-0060) and assumes a soldering iron,
a multimeter, a phone charger, a spare USB cable, a stiff board, a kitchen scale and a scale that reads to
5 kg. B-002's touch error also decides whether one touch is enough to read a pocket's floor (T-0492). **Its step 11c
(40 touches at the edge of a pile, added last night) has nothing left to test since the calibration changed:
skip it; it is taken out again (T-0522, in review).** Its held-cart row will also say how often the machine
must check its cart (T-0525). **Nobody has run the calibration on a real machine, and the first one to do so
should use software from 2026-12-29 or later.**

## 5. Calls you can override

Agents decided these instead of asking. To override one, write your choice beside it or tell a chat
"override C-n: …"; the synthesizer turns it into rework. Only the two newest batches are on this page; every call
is in [`human/calls/CALLS.md`](calls/CALLS.md).

**C-2396 to C-2437 are the newest (the reviewer's 12 merges and this run's five); start with C-2400 (the track motor's shaft over its sheet at a jam, accepted), C-2415 to C-2417 (how often the machine checks its cart), C-2422 and C-2423 (how the calibration searches a wall), C-2401 and C-2402 (a sixth black spool, and the filament in the bench subset), C-2421 (no undo for a written-off card), C-2429 (the playground refuses a column that holds cards).**

<!-- calls:new -->
### New since the last synthesizer run

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-2438** | Where the check stands (T-0517) | In cad's tests, so once in each `cad / build` | In `verify()`, which every process that draws the head runs: about 17 s each time, in a job already at 20 to 26 of its 35 minutes | One line |
| **C-2439** | A file of its own (T-0517) | `cad/parts/_head_scan.py`, beside the head | Inside `pick_head.py`, as the task names it: then the Klipper checks, which import the head, would also depend on the calibration job | Move two functions and add two paths to a workflow |
| **C-2440** | How much room is enough (T-0517) | 1.0 mm | Anything above zero, which would let a part land almost with the lip | One constant |
| **C-2441** | P-005's fault found on the way (T-0517) | Reported for `qa`; the limit is a constant whoever draws it can use | Draw P-005 here: another part, and its own task | None |
| **C-2442** | How long the machine waits before it says the controller does not answer (T-0519) | 60 s for every move between pockets, so a pulled cable during one is reported up to 30 s later | 60 s only for the moves that can look at the track, 30 s for the rest, which needs the service to count as the firmware does | A few lines |
| **C-2443** | A stall found while the wall is being calibrated (T-0519) | Calibrate again at once, twice at most, and the job waits (9 to 20 minutes more) | Finish the job's card first on a calibration known to be off | A few lines |
| **C-2444** | A track switch that stays pressed after a look (T-0519) | The calibration counts as lost, as when the switch is never found | Only stop, and let the next `HOME` count it, as after a `HOME` that ends so | One line |
| **C-2445** | What shows the browser on a system without a desktop (T-0521) | `cage`, a program made to show one program | Raspberry Pi OS with desktop, or its `labwc` | One line of the unit and one package |
| **C-2446** | How the page switches the light (T-0521) | A pipe between the browser and `screen.py` | A small server inside the Pi, or a route in ICD-04 (frozen) | About 40 lines of `screen.py`, one call in `app.js` |
| **C-2447** | Dark means (T-0521) | Light fully off | Dimmed to a glow, so the screen can be found in the dark | One number in `screen.py` |
| **C-2448** | Brightness when lit (T-0521) | Always the panel's maximum | Keep what a person set by hand | A few lines; a setting in the app needs ICD-04 |
| **C-2449** | Who gets the browser (T-0521) | Every install, also without a screen (about 450 MB with the rest) | Ask, or only when a panel is found | A condition in `install.sh`; a panel added later would need the install again |
| **C-2450** | Which screen counts (T-0521) | Only a panel on the `DISPLAY` socket | An HDMI monitor too | One pattern in `screen.py` |
| **C-2451** | Before the motors are checked (T-0521) | A third start page, "Not set up yet", not in the wireframes' first drawing | "Starting up" for hours | One block of `screen.html` |
| **C-2452** | Whom the browser runs as (T-0521) | The Pi's normal user, as the service does | A user of its own, walled off from the catalog's file | Small: a user in `install.sh`, two lines of the unit |
| **C-2453** | What becomes of `pile_edge_points.py` (T-0522) | Deleted; the last version is at commit 74aa089a (`git show 74aa089a:lanes/qa/pile_edge_points.py`) | Keep it and rebuild it on the twin's own head: `test_calibration.py` already checks the same thing in CI | One `git checkout` |
| **C-2454** | Whether TH-H5's limits loosen now that the simulation holds 0.5 mm to sd 0.080 (T-0522) | No: 0.050 pass, the band to 0.070 only on a re-run at the measured values, fail above | Pass outright to 0.070: only 0.04 mm would be left there, on inputs nobody has measured | One row in each of two files |
| **C-2455** | TH-F12's 20 minutes with four columns at about 22 (T-0522) | The mark stays and says it is for up to three columns, the first build | Raise it to 25 for every wall, which would hide a slow three-column run | One row |
| **C-2456** | Whether to correct B-006's joint figures here (T-0522) | Yes: they come from the same job and Tyler can run B-006 Part A now | Leave them for a task of their own | None |
| **C-2457** | Whether a card may be settled in a check where another card could not be read (T-0499) | Yes, when the unread card lay exactly where the one missing from the readings was; about one card a run fewer to review | Never, as before: safer only if someone took a card out and a stray that cannot be read came to lie at the very same place | One line in `_rematch` (`whole`) |
| **C-2458** | What happens to the row of a card that came back unread (T-0499) | It goes `missing` and a person names the new card on the reject tray, as before | Take the unread card for the one left over at its place (proposed above) | A task of its own |
| **C-2459** | How a `none` is stored (T-0499) | Step `new` with no printing | A step name of its own, `none`, which changes the table's `CHECK` too | One migration step |
| **C-2460** | The pump set is no longer sold (T-0502) | The same maker's v4 pump and valve, one line at $30.00, with 24 V marked `[assumed]` and "ask the seller" on the order page | ADR-0002's 5 to 6 V pair, already on the page as a comparison, with a second supply rail; or an unread generic 24 V pump | Edit one row; a pump of another voltage changes elec's wiring |
| **C-2461** | Wide camera out of stock at SparkFun (T-0502) | PiShop.us, $6.55 cheaper but one more parcel (about $10) | Wait for SparkFun or Adafruit to restock | Edit one row |
| **C-2462** | Joint contacts out of stock everywhere in the US (T-0502) | Keep the Adafruit row, marked out of stock, with three other sellers named | The Pi Hut in the UK, which has exactly four, priced in pounds | Edit one row; nothing is ordered before the order point |
| **C-2463** | Gantry kit "Unavailable" on the fifth read (T-0502) | Keep the row and propose a sourcing task | Swap to the substitute, which is out of stock as well and needs loose screws and spacers | Edit one row |
| **C-2464** | Ten switches lost their price break (T-0502) | Stay at Mouser, $38.20 | Newark, $30.70 for ten, plus about $10 for one more parcel | Edit one row |
| **C-2465 to C-2467** | how the guide squares the beam (a strip of card and paper) and ties the spare coil (T-0503) | See [`CALLS.md`](calls/CALLS.md) | – | A few lines |
| **C-2468** | Whether the 13 parts still drawn as boxes count as a headline decision not shown yet (T-0504) | Yes: you asked for every part as lifelike as possible, and the decision says "every bought part" | Call it detail, since each has its stated size and its place | One paragraph in the demo report; two proposed tasks dropped |
| **C-2469** | The order point's script still prints "met" for the blueprint line (T-0504) | Leave it, and say here that by hand it is not met; T-0512 is the task that changes the script | Word the report's section so the script turns the line red today | One sentence |
| **C-2470** | How strict the check on an owner cell is (T-0504) | The cell must hold exactly one lane name and nothing else, and a document may have one row | Count only names in code marks, so a note beside the owner passes | One line in `demo/build.py` |

<!-- calls:previous -->
The run before: C-2396 to C-2437, in [`human/calls/CALLS.md`](calls/CALLS.md).

<!-- calls:end -->

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

**`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` did not change** since last night's page.

Decisions and interfaces that changed since the last update (the six interface documents are Frozen since
2026-12-28; each change below is a value or a sentence with a change-log line, no new name, shape or pin):

- **ADR-0027 (the growing wall), Amendment 6 (T-0494):** on every fifth change of level with an empty cup the
  firmware homes the track alone, in the tower, before the lift moves; a stall it finds is counted and put
  right. It names every lane, as a frozen document needs. **ICD-03 (firmware), sections 3 (b) and 4** say the
  same: no command, error text, status name or limit changed.
- **ICD-03, section 6 (b) (T-0516):** the calibration searches each pocket wall from its top inward, with new
  start points and figures; a pile of stored cards stops the job from 33.2 mm, was 33.6 (100 cards are
  30.5 mm). A change-log line and no decision record: start points, the order of touches and that limit are
  tuning (ADR-0021 decision 5; C-2425).
- **ICD-05 (the catalog and the service), section 3.8 (T-0487):** sentences on a tray that is out when the
  machine would touch it; no name, table or value.
- **From last night, unchanged:** ADR-0023 Amendment 2 (OP-5), ADR-0006 Amendment 1 (a card bowed by up to
  4.3 mm), ADR-0016's "Square" row, ICD-01 section 4, ICD-02 (the air tube, 1,793 mm), ICD-06 sections 1 and
  1a (plain black, the pale cable).
- Still behind: ADR-0016 Amendment 3 says "a drop of thread locker" where the guide now coats and dries
  (T-0509 takes it); ADR-0006 and ADR-0013 say "matte black" where ICD-06 says plain black (ICD-06 wins);
  the app, ICD-04, the state machine and the manual give the calibration's old time (T-0523).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
