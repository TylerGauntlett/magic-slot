# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-05, R-20261205-0156-synth.
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Bench work you can do now, nothing to buy** (section 4). New this run: **B-005, the shelf joint** — one
   overnight print, 200 cards lent for a week, calipers, five readings. Still open: B-004 (measure real cards, about
   10 minutes) and B-003 (the tolerance coupon). No gate (G4, G5) and no lane report is waiting for you.
2. **Your four changes of 2026-12-05 are now work in the queue.** Your words, recorded by the human-assist session
   R-20261205-0135 after you looked at the demo:

   > "I'm considering things like magnetic covers around the body so the external walls can be quickly removed to get to
   > the bins. Also potentially an lcd attached to the machine that lets you see the catalog, similar to a 3d printer
   > screen. Also connection points between the rails doesn't seem to connect (the top rail visually doesn't do
   > anything). The demo should be as life like representation as possible compared to the real thing"
   >
   > Asked which of the three to take up: "All 3. All components should be a visually similar and functional to real
   > life as possible. This is a integration env that shows the real dimensions of the pieces and the functionality"

   | | What you asked | What happens next |
   | --- | --- | --- |
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | `mech` decides which covers come off and that none of them carries load (T-0070, moved up; it also settles how a jammed card is reached). `cad` then draws the magnet seats (T-0124) |
   | O-2 | A screen on the machine showing the catalog | A requirements change, reversing the earlier "no screen". `sys` decides which kind of screen, where it sits and what it shows, with two priced candidates (T-0125); app, electronics, parts list, CAD and demo follow |
   | O-3 | The top rail must do something; the rails must visibly connect | `mech` designs the piece at the top of the mast that runs in the top rail, and how both rails are fixed at their ends (T-0126). `cad` puts the real retriever in the assembly, in place of the eleven striped boxes (T-0112, moved up) |
   | O-4 | Every part as lifelike and functional as possible, at real size (overrides C-110) | `demo` chooses how bought parts get their real outlines, does the rails and motors first, and lists the rest (T-0127, top of the queue) |

   I read "no rendering software, no physics engine" (ADR-0017) as still standing, and "considering" and
   "potentially" as decided, since you answered "All 3" (C-140, section 5). Say so if either is wrong.
3. **Nothing to order yet.** The parts lists did not change this run (section 3). The design has not reached the
   point you named ("fully integration tested and plans finalized"). This page will say so at the top when it has.
4. **The demo now draws the real CAD** (section 1), and a new check proves the retriever can make every move in it
   without touching anything drawn.
5. **Calibration is designed** (C-136 to C-138): the machine finds every pocket by itself, by touch, in about 25
   minutes with the pockets empty. Nothing for you to do.

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. Last published from
`main` on 2026-12-05 at about 02:20 UTC, after this run's merges (build, collision check and deploy all green).

**New since you looked (T-0080):** nothing on the page is drawn by hand any more. Every printed piece is the CAD's
own shape, placed where the CAD's assembly file puts it: the 51 shell pieces and both rails, 818 × 247 × 273 mm,
with the front lintel, open bin sides, back panels, panes and trays. Delete a part from the CAD and it disappears
from the page. A part that is not designed yet is a **see-through box with amber stripes and "not designed yet"
written on it**.

**What is still not real, and you noticed:** the whole retriever (cart, mast, beam, head) is eleven striped boxes,
because its drawn parts are not yet in the assembly file (T-0112). The bought parts (motors, wheels, pulleys, the
board, the pump) are plain boxes and cylinders (T-0127 changes that, O-4). Nothing rides in the top rail (T-0126,
O-3). There is no screen on the machine and no magnetic cover (T-0125, T-0070). The ribs between the front pockets
and the head pulling back before it travels are not shown (T-0121, running; T-0123).

**New check (T-0081):** on every pull request, the retriever's outline is swept through all 5,009 moves (the 139
of the demo and every move between the two levels, with and without a card) against the printed pieces and the
rails. Nothing touches. The tightest places, all calculated on `[assumed]` sizes: a held card passes 0.2 mm from a
pocket's guide lip (by design), and after homing the lift stops 0.38 mm under the bin above, which is thin (T-0129
works out whether the switch's travel fits).

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so your changes unticked nothing.** No lane has
finished its tasks, so none is at "report ready for final review".

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 5 of 10 | Proposed. Look first at the time table. Its times rest on the old flat 12 s (T-0062 redoes them). **A screen on the machine is coming (O-2)** | not yet |
| [bom](../lanes/bom/RECORD.md) | 3 of 7 | Proposed. Look first at decision 3: a cost floor of about $380 and $600 as the line past which you are asked again. Magnets and a screen will add to it | not yet |
| [cad](../lanes/cad/RECORD.md) | 9 of 15 | Proposed. Look first at decision 2: the upper level rests on a shelf along its front. **B-005 now tests it.** How covers are fixed will change (O-1) | not yet |
| [demo](../lanes/demo/RECORD.md) | 3 of 7 | Proposed. **Its decision to draw bought parts as plain boxes is the one you overrode (O-4)**; T-0127 rewrites it | not yet |
| [docs](../lanes/docs/RECORD.md) | 3 of 5 | Proposed. Look first at decision 3: who the guides are for (a first-time builder, no soldering, no mains, no compiling). Open: may the builder saw two aluminium bars (C-127) | not yet |
| [elec](../lanes/elec/RECORD.md) | 3 of 7 | Proposed. Look first at decision 2: two wall plugs, no mains inside, no stop button | not yet |
| [fw](../lanes/fw/RECORD.md) | 4 of 10 | Proposed. Look first at decision 3: after any fault the machine drops the card and finds its position again. **New: calibration by touch** (a note at its top) | not yet |
| [mech](../lanes/mech/RECORD.md) | 7 of 13 | Proposed. Look first at decision 3, why the lift tower exists. **O-1 and O-3 change it** (T-0070, T-0126) | not yet |
| [qa](../lanes/qa/RECORD.md) | 5 of 8 | Proposed. Look first at decision 1: how often the machine may be silently wrong or need you. Its numbers table is behind the pass marks (T-0113) | not yet |
| [sim](../lanes/sim/RECORD.md) | 7 of 15 | Proposed. Look first at decision 2: simulation is evidence for logic and geometry, never for anything that touches a card | not yet |
| [sys](../lanes/sys/RECORD.md) | 7 of 10 | Proposed. Look first at decision 2: which document wins when two disagree. **Now written down as ADR-0021** (C-133 to C-135) | not yet |
| [vision](../lanes/vision/RECORD.md) | 5 of 8 | Proposed. Look first at decision 2: the camera names the card right 99.8 % of the time and asks you to pick the printing for about half of all cards | not yet |

**Gate G1** (the agents' own) is still one step short: the second-stage pick-rig test names four parts that are
not in the priced parts list. They were looked up this run (T-0077); T-0086 writes them in.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**Changes since the last run (2026-12-05, 00:41 UTC): none.** No line added, dropped or swapped; no price changed
(`release/bom/bom.csv` and `human/orders/` are identical to the last run's).

| List | Lines | Total | State |
| --- | --- | --- | --- |
| **O-001** bench parts (recognition test B-001, hand pick rig B-002 stage 1) | 17 needed lines, 5 optional, and a mains cord only if you lack one; the Pi, card and Pi supply are struck because you own them | **$320.67** needed, **$398.74** with every optional line; shipping about $90 `[assumed]`, tax not included; prices read on 2026-12-04 | Unchanged |
| **O-002** lift axis and motors (B-002 stage 2) | not written | roughly $110 `[assumed]` | Parts looked up this run; T-0086 writes the list |
| The machine itself | no list yet | a floor of about $380 `[assumed]`; rails, belts, motors, fasteners, panes, magnets and a screen unpriced | T-0102 rolls it up |

**Changes coming, looked up this run but not yet in any list** (T-0077; T-0086 makes them):

- **Swap the vacuum tube** (line S-011): the tube listed is rated for a wider bend than the machine uses and its
  seller says "Not Rated for Vacuum". Replacement: SMC TU0425, $11.47 for 20 m against $13.95 (C-126).
- **Add** two 2020 aluminium bars 1.5 m ($22.00 each; the seller marks them end-of-life), a 200 mm lead screw
  ($7.99), a cable chain ($49.93 from the one US seller found; about $10 elsewhere), a motor ($9.62) and three more
  switches ($3.57 each). Prices read 2026-12-05.

**Has the design reached the point you named? No.** Working reading of that point (C-122; T-0118 confirms or
changes it, and now takes in your words that the demo is the integration environment): interfaces frozen and the
whole process passing in simulation (gate G2, which now includes the collision check), every printed part passing
its CAD checks, every bought part in one priced list read within 30 days, and the three guides drafted. Today: G1
is one step short, four of your changes are not designed, and the machine has no complete parts list.

Details of O-001, by seller: [`human/orders/order-01-bench.md`](orders/order-01-bench.md).

## 4. Bench work you can do any time (nothing to buy)

- **B-005 — the shelf joint (new):** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. It says whether an upper bin stays level as it fills, before six bins are printed.
  The print files come from the `cad` workflow's `print-files` artifact.
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print about 1.3–2 h, then measure): `human/bench/B-003-tolerance-coupon.md`.
  Gives the real clearances for every printed fit.

B-003 and B-005 need calipers; if you have none, they are an optional line of O-001 (S-034).

After you order: **B-001** (recognition) and **B-002 stage 1** (hand pick rig) are written to match the O-001 parts.
Stage 1 also needs five small printed parts that are not drawn yet (T-0060) and assumes a soldering iron, a
multimeter, a phone charger and a spare USB cable.

## 5. Calls you can override

Agents decided these instead of asking. To override, write your choice beside one; the synthesizer turns it into
rework. **C-126 to C-141 are new this run.** C-110 is overridden by you (O-4). C-124 builds on C-69. C-94, C-52 and C-53 are overtaken by C-106 and C-107.

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-140** | How your words of 2026-12-05 were read (synthesizer) | **All four taken as decided**, though you said "considering" and "potentially", because asked which to take up you said "All 3". Each went to the front of its lane's queue. "No rendering software, no physics engine" (ADR-0017) is read as still standing. The details you did not give (which screen, which covers) are the lanes' calls and will appear here | Treat the covers and the screen as ideas to cost first, and decide after | Stop the task; nothing is drawn or bought yet |
| **C-126** | Which tube carries the vacuum (T-0077) | **SMC TU0425**, rated by its maker for a 10 mm bend. The tube in the list is rated 15.9 mm, tighter than the machine's 15 mm loop allows, and is sold as "Not Rated for Vacuum" | Keep the listed tube and widen the loop to 16 mm | One line of the parts list; $11.47 for 20 m against $13.95 for 30 m |
| **C-127** | How to buy the two rails and the mast column (T-0077) | **Two 1.5 m bars from a US shop ($44), cut by hand** to 808 and 240 mm. No US shop was found that sells those lengths. This means a hacksaw, which the guides do not yet allow for (T-0115 decides; T-0086 keeps looking for cut pieces) | Three pre-cut pieces from a seller in China (800, 800, 250 mm, about $45): no cutting, slower, and a column 10 mm taller | Two lines; the taller column needs a check by `mech` |
| **C-128** | Which lift screw (T-0077) | **200 mm, in stock, $7.99**, trimmed to 182 mm | 250 mm made to order at $8.99 | One line |
| **C-129** | How many more switches (T-0077) | **Five in all** ($3.57 each) | Ten at $2.96 for spares ($29.60) | One quantity |
| **C-130** | How a part that is not designed yet looks in the demo (T-0080) | **A see-through box with amber stripes and "not designed yet" on every face** | Wireframe, or a grey ghost | One material |
| **C-131** | A bought part placed by both the CAD and the demo's own list (T-0080) | **Drawn once, where the CAD puts it**; every difference listed under Conflicts on the page | Draw both, so the disagreement is visible as two parts | One list; T-0110 removes the duplicates |
| **C-132** | What makes the collision check fail (T-0081) | **Only a real overlap.** Clearances are reported, smallest first, but a thin gap does not fail. Only printed pieces and the rails are obstacles; bought parts are added once their positions are settled | Also fail below a minimum gap; include bought parts now | About ten lines |
| **C-133** | Where the demo stands when documents disagree (T-0096, ADR-0021) | **The demo decides what the machine is and does** (which parts, how arranged, in what order, how settled). **It never decides a number**: sizes come from the interface documents and the CAD, and if the demo differs, the demo is corrected | The demo (or the simulation behind it) as the top authority for numbers too | Rewording one decision and re-pointing the tests |
| **C-134** | Is the collision check part of gate G2 (T-0096) | **Yes.** Outline boxes are allowed at G2; the real CAD of every part at G3 | Only the simulation lane's named checks | One line |
| **C-135** | When a 3 × 3 wall would come back to you (T-0096) | **If it falls below 45 storage pockets** (3,825 cards at 85 % full), two pockets of slack | 47, no slack | Wording |
| **C-136** | How the machine learns where its pockets are (T-0098) | **By itself, by touch**: the suction cup's own switch touches the sloped rim of each pocket on all four sides. You start it from the app with the pockets empty and the lid on | By eye: you jog the head over a marked card (about ±0.5 mm and 30 minutes of your time); or a second camera | A different setup chapter; a camera is a part to buy |
| **C-137** | How thorough the first calibration is (T-0098) | **Every pocket is touched: about 25 minutes unattended**, worst pocket within 0.17 mm `[derived from assumed]` | Three pockets per bin and work out the rest: 17 minutes, worst 0.31 mm | One constant |
| **C-138** | When calibration is repeated (T-0098) | **First build, after a bin is moved, or after two jams or failed picks in one bin within 50 moves.** Never on a schedule. One bin again takes about 6.5 minutes | A monthly check | One rule in the service |
| **C-139** | Where the corrections are kept (T-0098; keeps C-60) | **Pocket positions in the firmware; the service keeps a copy** and can restore them if the SD card is re-imaged | The service sends coordinates with every move | One macro and the service's adapter |
| **C-141** | What you print to test the shelf joint (T-0095, B-005) | **One real column of two bins, full depth, loaded with 200 real cards** (about 350 g of filament, overnight). Pass lines proposed: back edge under 0.30 mm when full, rear row moving under 0.10 mm from empty to full, under 0.50 mm after a week | Two small bin fronts and a lever with household weights: about 130 g, but a clamp, two plates and an uncertain load | One CAD file |
| **C-122** | What "integration tested and plans final" means, so this page can say when to order (synthesizer, from your words of 2026-12-04) | **Working reading:** gate G2 ticked (interfaces frozen, the whole process passing in simulation), simulation's named checks green at one commit, every printed part passing its CAD checks, every bought part priced within 30 days in one list, the three guides drafted. Simulation cannot prove anything that touches a card (suction, friction, print fits), so those stay unproven when you order; the bench tests B-001 and B-002 then run on the parts from that one order. T-0118 writes it as a decision | Order the bench parts earlier so the pick is proven before the machine's parts are bought (what the phases assumed until 2026-12-04) | None on paper until T-0118 lands; say "order the bench parts now" and B-001 and B-002 are ready to run |
| **C-124** | What carries the upper level, decided by `mech` (T-0093; confirms and extends C-69) | **cad's front shelf, plus a rib on each land between the front pockets, plus one rule: with a card held, the machine moves sideways only with the head over the rear row.** Costs about 0.5 min per 100 cards filed and about 38 min on a 21-hour first deck pull `[derived from assumed]`. The top rail is carried by the tower and end cap, not the lids; a loose printed prop holds an upper bin while you clip it | The shelf as drawn with no rule: half a second faster per move, but a filling upper bin's rear row sinks 0.2 mm, more than the half card the height check allows | Nothing printed yet: one CAD function and three firmware lines. After printing: six bins reprinted |
| **C-106** | How many cards may ask you for the printing (T-0090) | **About half, accepted for the first machine; the aim is a quarter.** On qa's figures that is about 12.6 minutes of picking printings per 100 cards. Cards the camera cannot name at all keep the old limit (at most 10 in 100). Replaces C-94 and C-52 | Hold the old 5 to 10 % and let the camera guess more (about 1 wrong printing in 1,200) | One row and one constant |
| **C-107** | How exactly a tray must re-seat (T-0090) | **Within ±0.7 mm, sagging under 1.5 mm**, provided the bench shows the card guides cope with 2 mm. Replaces C-53's ±0.25 mm | Keep ±0.25 mm and 1.0 mm | One row; a tighter tray means redesigning its hook |
| **C-108** | What "18 seconds per card" means (T-0090) | **An average.** The pass is 100 cards filed in 30 minutes. On assumed speeds that is met only if the top level fills first (35 min spread evenly) | A limit on every card | One sentence |
| **C-109** | The first pick-rig test (T-0090) | **No control board or firmware**: pump straight on the 24 V adapter, valve switched by hand, the vacuum sensor read by a short script on the Pi. The light strip runs off a phone charger and a cut USB cable. Assumes you own a soldering iron and a multimeter | Wait for the board and Klipper; buy a 5 V lead | None; a bought lead is a few dollars |
| **C-110** | How the blueprint draws bought parts (T-0103) | **Plain coloured boxes and cylinders at catalogue size; see-through and dashed wherever the position is only the demo lane's guess**, so nothing undesigned looks finished | Realistic models from the makers' CAD files | A redraw; the data stays  **OVERRIDDEN by Tyler, 2026-12-05 (O-4, section 0): as visually and functionally like the real thing as possible; real dimensions.** |
| **C-111** | What simulation is allowed to prove (T-0046) | **Logic and geometry only, never anything that touches a card.** A named set of CI checks, all green at once, gates G2 and the order for the whole machine; it does not hold back the two bench orders | A physics model; or hold every purchase until simulation passes | A new task; nothing built changes |
| **C-112** | How the finished release is judged (T-0039) | **A reader who is given only the `release/` folder** must be able to do every step; a failed bench test means redesign, never a waiver; a CI guard on your ticks and order approvals is proposed | A reader with the whole repository; case-by-case waivers | None yet; nothing is built |
| **C-113** | Who the guides are written for (T-0038) | **A first-time builder working alone with the printer, a screwdriver and a hex key: no soldering, no mains wiring, no compiling firmware.** Three of those promises depend on other lanes (T-0087, T-0117) | Assume a hobbyist with a soldering iron | Wording, plus the parts that make it true |
| C-94 | The review rate against its target (T-0035). **Overtaken by C-106** | Both left standing: the rule that never names a wrong printing asks about 51.5 % of cards; the quality target says 5 to 10 %. The report states the gap; `qa` restates the target (T-0090) | Loosen the rule (about 1 wrong printing per 1,200 for 2 points fewer asks), or rewrite the target at once | None on paper; one constant in the code |
| C-95 | The camera's lens (T-0035) | The **standard-lens Camera Module 3** is named before the bench test B-001 has compared lenses | Present the lens as undecided until B-001 | One paragraph; the station's depth changes if the wide lens wins |
| C-96 | How the lift finds its position (T-0072, ADR-0020) | **Upward, on one switch on the beam**; zero is the top and heights count down. Homing can never drive the cup into a closed bin | A switch at the bottom plus one at the ceiling | One switch and one input; one constant and the software's height table |
| C-97 | The build guides (T-0021) | **Three guides** (assembly, setup, user manual); **no soldering and no mains wiring assumed**; pictures generated from the CAD and the demo, only where a step can go wrong; at most 12 steps a chapter; bases and rail first, bins last | One long guide; photographs or drawings; a picture for every step; shell first | Headings and wording; nothing is written yet |
| C-98 | A dead synthesizer run (T-0078) | Its lock counts as dead after **3 hours, or 1 hour if it never got past its first commit**; the next run closes it and carries on without asking you | Wait for you, as on 2026-12-04 | One constant |
| **C-68** | How the machine's cost is stated (T-0037) | **A floor: "at least about $380"**, with the unpriced lines named (rails, belts, fasteners, window panes, filament); passing about **$600** would be put to you again | A guessed total or range; another line or none | One paragraph once prices are read |
| **C-69** | What carries the upper level (T-0067) | **A shelf**: a 16 mm lintel across the front of each bin and three printed wedge clips, because the retriever sweeps everything behind. Calculated sag 0.36 mm full, 0.71 mm with creep `[assumed]`, in 1.9 mm of room. `mech` confirms or changes it in T-0093; B-005 tests it | Posts on the pocket walls plus a rule that the track moves only with the head over the back row; or solid sides and a different retriever | Posts are one function in the CAD; the rule touches firmware, twin and ADR-0016 |
| **C-70** | Outside depth (T-0067) | **247 mm** (back panel inside the corridor) | 250 mm, or ADR-0016's 244 | One constant |
| **C-71** | Trays (T-0067) | The **input/output bin must be on the top level**; the tray's push tab is removed and its face sits 6.4 mm lower | Keep the tab and raise the level pitch | One line; pitch is a reprint |
| **C-72** | How sure the camera must be of a printing (T-0073) | **Whole collector line read (number and set code), and no other printing could print the same line**; otherwise it asks. 0 wrong in 2,800 test images; **51.5 % of cards ask** | Number alone: about 2 points fewer asks, 1 wrong printing per 1,200 | One constant |
| **C-73** | Which document wins (T-0030) | **Your decisions, then a bench measurement, then the interface document, then the owning lane's newest ADR, then everything else.** The twin and demo are not in the list: a twin number that differs from its interface document is a defect. T-0096 squares this with "the demo is the blueprint" | The twin or demo as the authority for numbers | A paragraph |
| **C-74** | What "frozen at G2" covers (T-0030) | **Names, shapes, frames and pin tables.** A measured value replaces an assumed one with a change-log line; tuning is outside | Every number frozen, each change by ADR | None on paper; the strict version costs an ADR per bench result |
| **C-75** | A firmware fault (T-0034) | **Everything off, the held card is dropped, the machine re-homes** | Keep the pump on through a fault | The pump's fault default; risks a pump stuck on |
| **C-76** | Firmware (T-0034) | **Stock Klipper**, never compared with another; any patch or add-on would be put to you | Marlin or grblHAL on the same board | Rewrite the config and the motion adapter |
| **C-77** | The architecture document (T-0066) | **Rewritten as v1** for the enclosed machine; your approved text stays in git history and section 8 lists every difference | Keep the approved wording with notes | Revert one file |
| **C-78** | How capacity is stated (T-0030, T-0066) | **Full and at 85 %**: first build 2,900 full, about 2,465 at 85 %; a 3 × 3 wall about 3,995, nothing to spare against 4,000 | Full figure only | Wording |
| **C-41** | What the first order covers (T-0022) | B-001 and B-002 **stage 1** only, plus the board and 24 V adapter that power the pump | Also the lift axis and three motors now, roughly $110 more | None: it becomes O-002 |
| **C-42** | What "overnight" means (T-0020) | **10 hours** for the first pull of a new deck, which sets 15 s per move | 8 h or 12 h | One number: 12 h relaxes the move to 18 s, 8 h tightens it to 12 s |
| **C-43** | How often the machine may need you (T-0020) | **1 stop in 2,000 moves**: filing 100 cards runs through 19 times in 20; a new deck usually needs one visit | 1 in 18,000 (a new deck untouched 9 times in 10) | None on paper; tighter makes a roller feeder more likely |
| **C-44** | How often the catalog may be silently wrong (T-0020) | **1 in 10,000 moves**: about one first deck pull in six leaves one card misplaced | 1 in 30,000 (one in sixteen) | None on paper; it sets how long the MVP runs audited |
| **C-45** | A card whose name is sure but whose printing is not (T-0023) | **Filed, and listed in the app for you to pick the printing** | Sent to the reject tray: about half of a stack today (51.5 %) | One branch in the software (T-0085) |
| **C-46** | Stopping the machine (T-0033) | **Pull the 24 V plug**; no stop button or power switch in the MVP | A latching stop button or inline switch | One bought part and one hole in the base |
| **C-47** | Wiring for a first-time builder (T-0033) | **No soldering or crimping**, one wiring table, every lead labelled. Three parts are not yet shown to allow it (T-0087) | Soldered joints where cheaper | Guide wording and a few parts |
| **C-48** | A card the machine has lost track of (T-0075) | It is recorded as **missing**: left out of exports until fed in again, or you write it off | Counted as owned, like a card checked out to a deck | One line in the export |
| **C-49** | Things you may already own (T-0022) | Pi 4, microSD, Pi supply and mains cord are listed **"only if you do not own one"** ($109.31) | Assume owned and leave out | Strike the lines |
| C-01 | Pi 4 memory | Design recognition for a **2 GB** Pi 4 | 4 or 8 GB headroom | None |
| C-02 | Where parts ship | **US, 120 V, Type A** | UK or EU | Re-source some links and two adapters |
| C-03 | Comparison arm in the pick-rig order | **Include** as an optional line (about $12 + £15) | Leave out | Strike the line before approving O-001 |
| C-04 | SolidCraft access | **Run it in GitHub Actions** (T-0056) | Allow the download; or drop it | None |
| C-05 | Wall plugs | **Two**: 24 V adapter and the Pi's own supply | One plug, about $29 more, soldered regulator | Two parts, one wiring step |
| C-06 | Moxfield CSV | **Accept every known column variant** | Wait for your sample export | None |
| C-07 | When cards are identified | **Once, at intake** | Camera on the carriage | Fallback in ADR-0013, about £14 |
| C-08 | Calipers | **Optional line** in O-001 | You own a pair | Strike the line |
| C-09 | Filament | **PLA**; PETG near motors and camera | All PETG | Reprint |
| C-10 | Where the retriever changes level (T-0064) | A **lift tower** 120 mm wide at the left end and a 50 mm cap at the right; wall 818 mm wide, all 36 pockets kept | A floorless pocket column inside the bins: nothing added outside, 4 pockets lost, a second bin variant | Twin roles and one bin print |
| C-11 | Level height (T-0064) | **100 mm** per level; two levels are 273 mm tall | Stay at 90 mm with notched pocket walls or a cord drive in a 5 mm band | One number; reprint bins if already printed |
| C-12 | Trays and the retriever (T-0064) | The retriever **releases the latch, springs pop the tray 18 mm, you pull it out**; MVP: you press the tray face | Full powered eject with a constant-force spring and soft stop | A spring and a stop |
| C-13 | Rear wall (T-0065) | A **separate back panel** per bin, held by base and lid: a bin cannot carry its own rear wall because the mast sweeps the corridor | One tall panel per column | One part |
| C-14 | What the camera can be trusted for today (T-0058) | The **card name** (99.8 %, never confidently wrong on 2,800 real images). The **printing** is not trusted: 9.2 % confidently wrong; T-0073 fixes the rule | Trust the confident flag for printings now | None; it is a reporting stance |
| C-15 | A dropped card (T-0059) | The machine **stops and asks you to look** | Log it as missing and carry on | One transition; risk is a card fouling the carriage |
| C-16 | App sign-in (T-0036) | **None** on the home network | A password or PIN | One login step |
| C-17 | App layout (T-0036) | **Eight screens**: Home, Add cards, Search, Retrieve, Decks, Review, Needs attention, Export and setup | Fewer, busier screens; a wizard per job | Screen work only |

Smaller calls, each cheap to reverse; the finding named has the alternative and cost. C-121, C-123 and C-125 are new this run.

| # | Finding | Chose |
| --- | --- | --- |
| C-121 | T-0082 | Speed limits are read from the firmware's own file, not copied; a command of several moves is timed stop to stop (about 12 ms a corner slow against Klipper); the 5 s for a picture and its identification is charged when the card arrives at the station; vacuum is given 0.3 s to build (the pass mark allows 1.0 s); "overnight" is compared with 10 hours (C-42); the planner's own file was left for lane `app`; two tests that were already failing were marked "expected to fail until T-0104" so the check is green and turns red if T-0104 forgets them; the flat 12 s was removed outright; the worker edited one sentence of the demo page and two workflows outside its listed outputs |
| C-125 | T-0093 | The firmware enforces the travel rule, keyed on the pump being on (not the software's plan); the lower of two stiffening figures is relied on (5.5 times, not 9.9); creep is taken as half the plastic's stiffness; lids go on after the rail, pressed from above; the change is treated as a detail inside the shell, so the mech report stays Proposed without a new headline; the rail's stiffness figure was assumed, not looked up (margin 3.7 times; T-0077 looks it up) |
| C-123 | synthesizer | Merged T-0093 as it stands (other lanes' drawings and firmware follow as T-0121 to T-0123). Merged T-0082 though the planner does not yet call the new timing itself (the worker said so; T-0062 does it); **did not loosen either speed you accepted** and moved the two fixes up instead; closed two worker runs that had gone six hours without a commit (one had real work, kept on its branch, and its task says to start from it; the other had none); corrected three lane reports that still said an order was waiting for you; made three tasks from your one-order decision (T-0118 to T-0120); **did not tick G1** (same reason as C-120) |
| C-114 | T-0090 | The lift's zero must repeat within 0.05 mm over ten homes (to 0.10 mm with an extra reference touch; being corrected, T-0113); a tray pop of 10 mm counts as released (the design says 18); a height alarm is confirmed by one second touch; the pump's plug is tried on jumper pins before it is cut; only the synthesizer or a chat session with you may write a bench test as "passed" |
| C-115 | T-0103 | Seventeen placements nobody had decided, all placeholders: track rail 16 mm right of centre, track motor upright in the tower base, belt under the bins' floor, home switches by the track motor, low on the mast and at the beam root, Pi front-left with the board beside it, pump and valve on the right, power jack in the end cap's back wall, fixed wiring kept out of the trough; spares not drawn; the wide-lens camera not drawn |
| C-116 | T-0079 | The CAD writes its own small 3D file format instead of a library's; meshes are an artifact of the CI run, not committed; the two bought rails count as "designed"; parts with no seat get no position rather than a guess; the worker edited a README and added a test outside its listed outputs |
| C-117 | T-0046 | Running the firmware behind its web interface in CI is parked (first real exchange is on the Pi); five end-to-end scenarios instead of four; the simulated camera reads perfectly until a synthetic one exists; round invented fault rates until the thresholds are wired in |
| C-118 | T-0106 | Upper end segments and back panels go on with the upper level (chapter 8); bins and clips before panels; no step written for window panes or for lowering the lids because nothing drawn says how; a "Looks like" column until pieces carry IDs; instructions run past the 25-word guide rather than splitting one action in two |
| C-119 | T-0038, T-0039 | Both reports skipped the retired "ask for approval in the inbox" step; the qa report wrote a third decision (how the release is checked) though told to add none; the docs report left guide delivery undecided |
| C-120 | synthesizer | Merged all seven pull requests (six partly met, each said so); **set the demo report to Proposed myself** with a note rather than making a task of one word; dropped the sim lane's own clearance sweep (T-0044) as a duplicate of cad's and demo's; **did not tick G1** because the second-stage bench test names four unpriced parts; left `P-` part numbers and the window pane as proposals because cad already has five tasks ready |
| C-99 | T-0072 | A second touch is the same command repeated after backing off 3 mm; a touch at the photo station is refused; two commands added (`SET_POCKET_OFFSET`, `TRAY_RELEASE`); position corrections kept per pocket, up to ±3.0 mm; the worker wrote ADR-0020 and edited the motion interface itself |
| C-100 | T-0068 | Tower stays 120 mm and cap 50 mm (46 would fit); lift motor on the tower side; reach is cut short to 108.2 mm while a card is held, instead of moving the front wall; clearance floors of 2.0, 1.0, 1.9 and 0.15 mm; typical sizes used for parts not yet chosen, with no lookup |
| C-101 | T-0084 | On the blueprint a number is "designed" if measured from the CAD or code or verified at a source; a calculated or untagged one is "concept"; "proven" needs a bench result marked passed; a lane's deliverable is the first sentence of its report |
| C-102 | T-0021 | Steps numbered `chapter.step` and frozen at the first build; "front" is the tray side and "left" the tower end; remote access left out of the setup guide; a checker script for the guides lives in the docs lane |
| C-103 | T-0035 | What in recognition would be put to you again: a different or moving camera, more than one look per card, any rule that could name a wrong printing, sending unsure cards to reject, an internet or paid service, foils, camera parts over about $50 |
| C-104 | T-0078 | The run-lock check now runs on a trigger that lets a branch edit its own copy of the check (the old trigger never started, and its reason could not be read from a session); a throwaway pull request was opened to prove a duplicate claim is closed |
| C-105 | synthesizer | Merged all six pull requests (one partly met); raised the docs report to the top priority band; left the one-line blueprint fix to the demo worker already editing that file; created no new cad task though three were proposed (the lane has five ready) |
| C-79 | T-0067 | The shelf is held down by printed wedge clips pushed in from the front (screws would break "no tools to stack"); unused clip slots are left open |
| C-80 | T-0067 | Tower and end cap are one U-shaped piece per level with their own rear wall; rails seat on a rib with a printed snap, no screws; rail underside 36 mm above the base floor |
| C-81 | T-0067 | "More than about twenty distinct printed pieces" would need your re-approval (was "about a dozen", C-39; the shell is 15) |
| C-82 | T-0067 | The slow geometry checks run once per source version in CI, not on every build |
| C-83 | T-0073 | A set whose printed numbers differ from the database (`ulst`) was added to the rule after the first test run showed 1 wrong in 1,200; said so in the results rather than hidden |
| C-84 | T-0073 | The list offered for review holds only printings not ruled out, best guess first; the reader may only choose among printings that look alike |
| C-85 | T-0063 | The twin still builds the old open wall unless asked; the enclosed machine becomes the default once the software's tests move (T-0091, T-0092) |
| C-86 | T-0063 | A pile on a tray sits 1.8 mm higher than in a pocket, as drawn; the interface document says 6 mm (T-0094 settles it) |
| C-87 | T-0063 | The photo station is not a pocket; the camera reads nothing without the lights; the latch command travels to the tray itself and does not refuse with a card held |
| C-88 | T-0063 | In the twin a tray not pushed home sits 2 mm out and cards may jam; at a power cut a held card falls into the pocket mouth and the lift holds; a card released on a blocked mouth stays there |
| C-89 | T-0034 | Motors park and switch off after 10 idle minutes, never during a job; what would need your re-review in firmware is listed in the report |
| C-90 | T-0037 | O-002's roughly $110 is counted in the cost floor though unpriced; the report keeps three headline decisions with staging folded into the first |
| C-91 | T-0066 | New risk RK-28 (a card where no hand can reach) rated Medium, owned by mech; RK-17 retired; the register was refreshed beyond the rows asked for; ADR-0012's two swapped part numbers corrected |
| C-92 | T-0030 | The first build would be put to you again if storage fell under 27 pockets, or a 3 × 3 wall fell short of about 4,000 cards (it is at 3,995: T-0096 makes this a number) |
| C-93 | synthesizer | Merged all seven pull requests though five were partly met (each said so and proposed the rest); treated "ask for approval in the retired inbox" as met by listing the reports here; gave `mech` the shelf decision; let one app task change one line of the twin; moved the last four report tasks up |
| C-50 | T-0020 | Double picks: the 2 % bench limit stays, on condition the software undoes a double on the spot and B-002 shows the head can tell one card from two |
| C-51 | T-0020 | Three pick attempts before the machine stops (B-002 said one retry) |
| C-52 | T-0020 | Review queue: up to 10 % of an awkward test deck, aiming at 5 % of ordinary filing. **Overtaken by C-106** |
| C-53 | T-0020 | Tray re-seats within ±0.25 mm. **Overtaken by C-107** |
| C-54 | T-0020 | Pass numbers proposed for your own G4 check (three 100-card runs, a hand audit after 3,000 moves); G4 stays yours and you can ignore them |
| C-55 | T-0022 | Head spring from Lee Spring in the US at $9.21 each, slightly different size from the UK part first chosen |
| C-56 | T-0022 | LED strip is a 5 m roll that cuts every 25 mm, posted from China in 7–12 days (no US strip found with CRI 90 and a short cut) |
| C-57 | T-0022 | Solder-lug switch version; board from a US warehouse at $35.95; hook-up wire as an optional line; no USB cable until the board's socket type is known; shipping shown as $10 a parcel `[assumed]` |
| C-58 | T-0023 | Five interface documents drafted by `sys` for the owning lanes in one go; where two decisions disagree the newer one by the owning lane is taken (level 100 mm, track 649 mm, reach 117 mm) |
| C-59 | T-0023 | Photo station stays where the demo shows it (behind the feed tray) until T-0088 decides; the foot of the lift tower would give two pockets back |
| C-60 | T-0023 | The firmware holds the pocket positions from calibration; the software names pockets by number |
| C-61 | T-0023 | One switch loop for all three trays, read by the Pi (not one input per tray) |
| C-62 | T-0023 | A first app-to-service interface written though no lane had proposed one; nothing is built on it yet |
| C-63 | T-0033 | The electrical parts passing about $240 in total would count as a headline change needing your re-review |
| C-64 | T-0031, T-0033 | Both reports describe the ADR-0016 machine; the elec report made the wiring-rules decision itself (C-47) |
| C-65 | T-0075 | The catalog rejects an unknown fault cause; a card you take out of a jam counts as missing; the database syncs to disk at every commit so a power cut cannot lose the card in flight |
| C-66 | T-0075 | At intake a card of a printing the catalog lists as missing continues that record (oldest missing first, then oldest checked-out) |
| C-67 | synthesizer | Closed three abandoned worker runs (one had unfinished recognition code, kept on its branch for the next worker); moved four lane-report tasks up so G1 is reached sooner; let the sim report be written before its camera and adapter tasks |
| C-18 | T-0064 | Track is one bought rail in the base, swapped for a longer one when a bin is added (not a printed segment per bin) |
| C-19 | T-0064 | Mast is one piece per wall height; adding a level means a new column and screw |
| C-20 | T-0064 | Tray travels the full 97 mm on two-stage runners, so the whole pile is outside |
| C-21 | T-0064 | Tray latch is a printed hook under spring load, not a bought push-push latch |
| C-22 | T-0064 | Lift keeps V-wheels on the mast (a miniature rail would make both end modules about 19 mm narrower) |
| C-23 | T-0064 | Twin moved to 100 mm in the same change; two part lookups that hit an approval prompt were tagged `[assumed]` (T-0077 verifies them) |
| C-24 | T-0065 | Bin side walls solid and 1.05 mm thin, inside the 216 mm pitch. **ADR-0016 wants them open above the pockets; T-0067 reconciles** |
| C-25 | T-0065 | Bins only touch sideways; bases are tied by printed bow-tie keys |
| C-26 | T-0065 | Bins stack on a snap bead, no screws |
| C-27 | T-0065 | A pile on a tray sits 1.8 mm higher than in a pocket (needs a calibration offset) |
| C-28 | T-0065 | Tray hangs on runner tails that reach into the pocket behind |
| C-29 | T-0065 | One window pane over three view slots; pane printed in clear PETG |
| C-30 | T-0059 | A double pick on a transfer is repaired from two height readings, without the camera |
| C-31 | T-0059 | After a power cut, pockets whose heights read as expected are trusted again |
| C-32 | T-0059 | A card held over an open tray waits with the pump running, no time limit |
| C-33 | T-0059 | Three failed picks mark the pocket suspect; the job carries on |
| C-34 | T-0059 | Clearing a jam: you answer one question and one touch checks the answer |
| C-35 | T-0058 | Scryfall's "do not distort or blur card images" read as a rule about showing images; degraded test copies exist only in memory on the CI runner |
| C-36 | T-0058 | The machine files English paper cards; tokens, emblems, art cards and oversized cards are out of the test sample |
| C-37 | T-0058 | The real-image test runs on every change to the recognition code (about 35 min, no downloads after the first) |
| C-38 | T-0036 | Dug cards are left where they land; two pockets are kept for returned decks |
| C-39 | T-0032 | "More than about a dozen distinct printed pieces" would need your re-approval |
| C-40 | synthesizer | Merged the bins after moving them to the 100 mm level myself, so `main` stayed buildable; the rest of ADR-0016 is T-0067 |

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008). Remote access stays off the MVP (Q-007, ADR-0011). Enclosed stackable bins with
front trays (ADR-0015). The demo is the blueprint: geometry-true and checked in CI, no Blender, no physics engine
(ADR-0017, 2026-12-04).

## 6. Changes to requirements or architecture

`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md`: **no edit this run, but one is coming from you.** A screen on the
machine (O-2) changes the requirements and reverses ADR-0022's "no screen on the machine"; T-0125 writes the change
into both documents with your words and date. Removable magnetic covers (O-1) change ADR-0015's "unbroken lid";
T-0070 says what of it stands.

Decisions that did change this run:

- **Which document wins** (ADR-0021, T-0096; accepted by the synthesizer as a detail-level decision): your recorded
  decisions, then a bench measurement, then the interface document, then the owning lane's newest decision. The
  simulation, the CAD and the demo are copies of those. Gate G2 freezes names, shapes, frames and pin tables, not
  numbers that a bench test will replace. `meta/PROTOCOL.md` now points to it and says only the synthesizer or a
  human-assist session records a bench test as passed or failed.
- **Calibration** (the motion interface, ICD-03 section 6, T-0098): C-136 to C-139.
- **The demo is drawn from the CAD and checked for collisions** (T-0080, T-0081): section 1.
- **The simulation's tests no longer depend on the old open wall** (T-0091); the app's service is the last thing
  on it (T-0092).

Still open from earlier runs, each with an owner:

- Conflicts found by placing every part (T-0103): the lift screw and the reach pulley against the top rail, the
  reach motor not in line with the beam (T-0055, T-0126); light strips 31 mm against 60 mm (T-0088); the parts list
  has fewer springs, switches and kits than the machine uses and no motors, rails or belts yet (T-0086).
- Nothing drawn holds a window pane; pieces carry no number or "front" mark (cad, proposed).
- Two files say where bought parts are and disagree; the CAD's wins (T-0110, running).
- The simulation is behind the motion interface (T-0104). Neither speed you accepted is met on the configured
  limits (T-0109, T-0094, T-0113): 32 to 41 minutes per 100 cards filed, about 21 hours for a first deck pull.
- Tray floor 9.0 against 4.8 mm, lift tolerance, depth 244 in the interface document against 247 (T-0094); where
  the photo station sits (T-0088).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
