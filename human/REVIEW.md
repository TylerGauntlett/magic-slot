# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-05, R-20261205-0041-synth.
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

**Recorded from you on 2026-12-05 (human-assist R-20261205-0135, after looking at the demo of T-0080). Four
overrides; the next synthesizer run turns each into tasks. Your words:**

> "I'm considering things like magnetic covers around the body so the external walls can be quickly removed to get to
> the bins. Also potentially an lcd attached to the machine that lets you see the catalog, similar to a 3d printer
> screen. Also connection points between the rails doesn't seem to connect (the top rail visually doesn't do
> anything). The demo should be as life like representation as possible compared to the real thing"
>
> Asked which of the three to take up: "All 3. All components should be a visually similar and functional to real
> life as possible. This is a integration env that shows the real dimensions of the pieces and the functionality"

- **O-1. Magnetic covers.** The external walls come off quickly, held by magnets, to get to the bins. Changes how
  the back panels, lids and side pieces are fixed (cad, mech), adds magnets and steel to the parts list (bom), and
  answers the open jam-access question (T-0070, ADR-0018). The top rail's loads must not go through a panel that
  comes off (T-0093 put them on the tower and end cap).
- **O-2. A screen on the machine** that shows the catalog, like a 3D printer's. **This reverses ADR-0022 decision 5
  ("no screen on the machine") and is a requirements change** (`docs/REQUIREMENTS.md`, `docs/ARCHITECTURE.md`): app,
  elec, bom, cad and demo are affected. Which screen, where it sits and what it shows beyond the catalog are not
  stated: agents decide and record the calls.
- **O-3. The top rail must visibly and really do something.** Nothing is designed that rides in it: the mast stops
  under it. Design the piece that guides the top of the mast, and the connection points of both rails (mech, cad),
  so the demo shows them joined.
- **O-4. Overrides C-110: every component as visually and functionally like the real thing as possible.** The demo
  is the integration environment: real dimensions of every piece and real function. Bought parts become real
  outlines at real size (the alternative C-110 named: models from the makers' CAD files) instead of plain boxes;
  parts not designed yet get designed; mounts, fasteners and moving elements are shown. ADR-0017's "no Blender, no
  physics engine" was not mentioned and is read as still standing (my reading, not his words).

1. **Nothing to approve, and nothing to order yet.** The parts lists did not change this run (section 3). The design
   has **not** reached the point you named ("fully integration tested and plans finalized"). Nobody had written down
   what that point is checked by, so this run put a working reading on it (C-122, section 5) and made it a task
   (T-0118). This page will say so at the top when it is reached.
2. **Bench jobs you can do any time, nothing bought** (section 4): measure real cards (B-004, about 10 minutes) and
   print the tolerance coupon (B-003). Both feed sizes every lane is still assuming.
3. **The machine as configured is slower than the two speeds you accepted** (T-0082, merged this run). Move times
   are now worked out from distance and the firmware's speed limits instead of a flat 12 seconds. On those limits,
   all still `[assumed]`: filing 100 cards takes **32 to 41 minutes** (you said about 30 is fine) and the first pull
   of a new 100-card deck takes **about 21 hours** (you said overnight is fine; read as 10 hours, C-42). Over half of
   it is one thing: the suction cup creeps down to the pile at 5 mm/s from full height. Two changes, neither built
   yet, bring it to 23 to 32 minutes and 8.6 hours: come down fast and slow only for the last 3 mm (fw, T-0109,
   moved up) and keep a spare pocket on each level (mech, T-0094). **Nothing for you to do**; your two speeds stand
   as the targets and no pass mark was loosened. Say so if you would rather relax one.
4. **What carries the upper level is decided** (T-0093, merged this run; C-124, section 5). The upper bin still
   rests on the front edge of the bin below, now with small ribs between the front pockets so a filling bin does not
   sink (0.04 mm instead of 0.2 mm, calculated on `[assumed]` plastic). The ribs stand where a carried card used to
   cross, so **with a card on the cup the head now pulls back to the rear row before the machine moves sideways**:
   about half a minute more per 100 cards filed. The top rail is held by the tower and end cap, and the lids press
   on after it. Outside depth is 247 mm. The demo does not show the pull-back or the ribs yet (T-0123, T-0121).
5. **All twelve lane reports are readable** (section 2). None is "ready for final review" yet (no lane has finished
   its tasks), so there is nothing to tick.

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — live; last published from `main` on 2026-12-05 after T-0082 and T-0093
merged (the session it replays now takes 518 s of machine time, was 305 s; the pictures are unchanged). It is also at the top of the main `README.md`.

The machine is closed, stackable bins (ADR-0015) with the mechanics of ADR-0016: the track runs in the base, the mast
stands in a corridor at the back, a fixed beam reaches over the pockets, and the retriever changes level in a lift
tower at the left end. A stack on the feed tray goes in card by card, each picked, photographed and filed; one pick is
forced to miss and the machine recovers; the catalog is searched; two cards come out to the retrieved tray, one dug
from under three others. At the end the head presses the tray's latch, the tray pops 18 mm, and a hand pulls it out.

**The full build** (T-0103, your priority 0): motors, rails, belts, the lift screw, wheels, springs,
the control board, the Pi, camera and lights, pump, valve, tubing, switches, the power adapter outside and every
cable run. Seven switches turn categories on and off; "Exploded" pulls the machine apart; a click on any part says
what it is, its part number, which lane owns it and how settled it is. A solid part has a decided position; a
**see-through, dashed part is a placeholder** the demo lane put somewhere sensible (63 of 79 today). A phone on the
table stands for the web app; there is no screen on the machine. Nothing is proven: nothing has been on a bench.

What it does not show yet: the printed shell is still drawn by hand (244 mm deep; the CAD is 247, with a 16 mm
lintel and open bin sides), and the bought parts sit where the demo lane put them, up to 22 mm from where the CAD's
new assembly file puts the same parts. Next in the demo lane, all at the top of the queue: T-0080 (draw the real
CAD parts; the meshes now exist), T-0110 (one position per part, taken from the CAD), T-0081 (collisions along
every move), then T-0083 (show what each pull request changes).

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. "Proposed" means written and readable now. **All twelve are Proposed.**

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 5 of 10 | Proposed. Look first at the time table: one card in minutes, a first 100-card deck overnight. **Its times rest on the old flat 12 s** (now about 21 s a move, item 3 above; T-0062 redoes them). Its 2,600-card figure is now about 2,465 | not yet |
| [bom](../lanes/bom/RECORD.md) | 2 of 7 | Proposed. Look first at decision 3: the cost is a floor of about $380 with a list of what is unpriced, and $600 proposed as the line past which you are asked again | not yet |
| [cad](../lanes/cad/RECORD.md) | 8 of 14 | Proposed. Look first at decision 2: the upper level rests on a shelf along its front 19 mm, held by printed clips, and nothing printed has tested it. A note at its top adds the assembly file and what the guide found | not yet |
| [demo](../lanes/demo/RECORD.md) | 1 of 6 | Proposed. Look first at the "Conflicts reported" list on the page itself. A note at its top says where it already disagrees with the CAD | not yet |
| [docs](../lanes/docs/RECORD.md) | 3 of 5 | Proposed. Look first at decision 3: who the guides are written for (a first-time builder, alone, no soldering, no mains, no compiling). How you will read them (web page, printable file, in the app) is undecided (T-0116) | not yet |
| [elec](../lanes/elec/RECORD.md) | 3 of 7 | Proposed. Look first at decision 2: two wall plugs, no mains inside, no stop button. A note at its top corrects three figures; one more is wrong (it says O-001 includes a motor; it does not) | not yet |
| [fw](../lanes/fw/RECORD.md) | 3 of 8 | Proposed. Look first at decision 3: after any firmware fault the machine drops the card it holds and finds its position again. A note at its top: homing upward, thirteen commands, new error wording | not yet |
| [mech](../lanes/mech/RECORD.md) | 7 of 12 | Proposed. Look first at decision 3, why the lift tower exists, then the new rows on what carries an upper bin and the travel rule (**new**, T-0093). Now 247 mm deep. Nothing in it is proven until B-002 and B-005 | not yet |
| [qa](../lanes/qa/RECORD.md) | 5 of 8 | Proposed. Look first at decision 1: how often the machine may be silently wrong (1 move in 10,000) or need you (1 in 2,000), and that only your audited use of the finished machine can prove those. **Its numbers table is behind the pass marks** (T-0113): read the note at its top | not yet |
| [sim](../lanes/sim/RECORD.md) | 6 of 13 | Proposed. Look first at decision 2: simulation counts as evidence for logic and geometry and never for anything that touches a card. **A note at its top (new)** gives the move times from T-0082 | not yet |
| [sys](../lanes/sys/RECORD.md) | 6 of 9 | Proposed. Look first at decision 2: which document wins when two disagree, and what "frozen" will mean at G2. Then the capacity table in decision 3 | not yet |
| [vision](../lanes/vision/RECORD.md) | 5 of 8 | Proposed. Look first at decision 2: the camera names the card right 99.8 % of the time and was never sure and wrong in 2,800 test scans, by asking you to pick the printing for about half of all cards. Then decision 1: one fixed camera that sees each card once | not yet |

No lane has all its tasks done, so none is at "report ready for final review". No report you have ticked was changed
(none is ticked).

**Gate G1** (the agents' own, "every lane has decided") is one step short: the second-stage pick-rig test names
four parts that are not yet in the priced parts list (T-0077, then T-0086, at the front of the bom queue; neither
has run yet).

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**Changes since the last run (2026-12-04, 19:03 UTC): none.** No line was added, dropped or swapped; no price
changed (`release/bom/bom.csv` is byte-identical). The only edit to an order file was recording your approval.

| List | Lines | Total | State |
| --- | --- | --- | --- |
| **O-001** bench parts (recognition test B-001, hand pick rig B-002 stage 1) | 17 needed lines, 5 optional, and a mains cord only if you lack one; the Pi, card and Pi supply are struck because you own them | **$320.67** needed, **$398.74** with every optional line; shipping about $90 `[assumed]`, tax not included; prices read on 2026-12-04 | List approved by you 2026-12-04. Not ordered, by your choice |
| **O-002** lift axis and motors (B-002 stage 2) | not written | roughly $110 `[assumed]` | Parts not yet priced (T-0077, then T-0086) |
| The machine itself | no list yet | a floor of about $380 `[assumed]`; rails, belts, motors, fasteners and panes unpriced | T-0102 rolls it up |

**Has the design reached the point you named? No.** Working reading of that point (C-122; T-0118 confirms or changes
it): interfaces frozen and the end-to-end simulation passing (gate G2), the simulation lane's named set of checks
all green at one commit, every printed part passing its CAD checks, every bought part in the priced list with a
price read within 30 days, and the three guides drafted. Today: G1 is one step short, the end-to-end suite does not
exist, the machine has no complete parts list. T-0120 will fold all three lists into the one order you place.

Details of O-001, by seller: [`human/orders/order-01-bench.md`](orders/order-01-bench.md). The parts register still
shows the three Pi lines as "only if you do not own one"; the order file is right and T-0119 brings the register
into line. Your Freenove kit probably covers the optional wire set and a 5 V source for the light strip; not verified.

## 4. Bench work you can do any time (nothing to buy)

- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print about 1.3–2 h, then measure): `human/bench/B-003-tolerance-coupon.md`.
  Gives the real clearances for every printed fit. Print files are in the `cad` CI run's `print-files` artifact.

Coming: **B-005 — load the shelf joint** (two cut-down bin fronts and three clips, household weights, read the drop
now and after a week). The request is being written (T-0095).

After you order: **B-001** (recognition) and **B-002 stage 1** (hand pick rig) are written to match the O-001 parts
and the pass marks (T-0090). Stage 1 also needs five small printed parts that are not drawn yet (T-0060)
and assumes a soldering iron, a multimeter, a phone charger and a spare USB cable. One mark in B-002 (step 29, how
repeatably the lift finds its zero) is being corrected (T-0113); it belongs to stage 2, so it does not hold you up.

## 5. Calls you can override

Agents decided these instead of asking. To override, write your choice beside one; the synthesizer turns it into
rework. **C-122 and C-124 are new this run.** C-124 builds on C-69. C-94, C-52 and C-53 are overtaken by C-106 and C-107.

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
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

`docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md`: **no change this run.** The architecture was rewritten as v1 on
2026-12-04 (T-0066, C-77); three figures in it are behind and T-0097 corrects them (depth 244 mm, 247 as drawn; the
capacity row; no cost).

Decisions that did change this run:

- **How machine time is worked out** (T-0082): from distance and the firmware's limits, checked against the real
  firmware's own clock in CI, instead of a flat 12 s per move. Result in item 3 of section 0; full tables in
  `simulation/twin/TIMES.md`. The pass marks for time (TH-T1, TH-T3) are not met on these assumed limits; qa restates
  what meets them (T-0113) without moving your two speeds.
- **What carries an upper level** (T-0093, `docs/decisions/ADR-0016-bin-module-mechanics.md` Amendment 1): item 4
  of section 0 and C-124. It answers two things the assembly guide could not: an upper bin stands on a printed prop
  while it is clipped, and the rail goes in before the lids. New risk found: if the cup's switch failed, the lift
  could press on a stack with 14 times an upper shelf's working load; a motor current limit is being worked out
  (T-0052).
- **Ordering** (your words, 2026-12-04): one order at the end. The phases were written for bench orders arriving
  early, and gate G3 rests on bench results that need bought parts; T-0118 re-plans them (C-122).

Still open from earlier runs, each with an owner and none changing the outside of the machine:

- **Seven conflicts found by placing every part** (T-0103): the lift screw and the reach pulley against the top
  guide rail (0.5 mm and about 5.5 mm), the reach motor not in line with the beam (mech, T-0055); light strips
  drawn 31 mm from the lens against 60 mm decided (T-0088); the cart plate does not reach the mast and the track
  motor fits only because the tower has no floor (cad); the parts list has fewer springs, switches and kits than
  the machine uses and no motors, rails or belts yet (bom, T-0086).
- **Found by writing the assembly steps** (T-0106): nothing drawn holds a window pane; pieces carry no number or
  "front" mark (cad, proposed). The other two are answered above.
- **Two files say where parts are and disagree** (the demo's and the CAD's): the CAD's wins; T-0110 makes it one.
- **The twin is behind the motion interface** (2 tests, now marked and visible in CI): T-0104.
- Tray floor 9.0 against 4.8 mm, lift tolerance, depth 244 in the interface document against 247 (T-0094); where the photo station sits
  (T-0088); a jam or dropped card inside (T-0070); position corrections per pocket or per column and level (T-0098).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
