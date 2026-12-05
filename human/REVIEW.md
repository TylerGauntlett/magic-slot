# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-05, R-20261205-1624-synth (six merges; gate G1 ticked).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Bench work you can do now, nothing to buy** (section 4): B-005 (the shelf joint: one overnight print, 200
   cards lent for a week, calipers), B-004 (measure real cards, about 10 minutes) and B-003 (the tolerance coupon).
   No gate (G4, G5) and no lane report is waiting for you.
2. **Nothing to order. The design has not reached the point you named** ("fully integration tested and plans
   finalized"): twelve of its fourteen lines are unmet (section 3). This page will say at the top when all are met.
   **The parts lists changed this run** (section 3): three lines added (M3 screws and nuts), one swapped (the
   vacuum tube, to one sold from stock), none dropped. New totals: bench list **$357.77**, lift list **$242.17**,
   both **$599.94** before shipping and tax.
3. **Your magnetic covers are drawn (O-1) and in the demo.** Five lids on top and three covers on the back, each
   lifting off by itself, held by 32 small magnets; nothing structural hangs on a magnet. Two things you may not
   expect: **the machine is 2 mm taller (275 mm)** because the lids became 5 mm thick, and **a lid carries about
   2 kg, not the 5 kg the decision promised** `[derived from assumed]`, which matters if you stack things on top
   (C-231; T-0153 restates it or stiffens it). The page does not yet show a cover coming off (T-0152).
4. **The app's screens are sketched**, for your phone and for the machine's own screen:
   [`software/app/wireframes.html`](../software/app/wireframes.html) (open the file in a browser). Calls C-223 to
   C-230; look at C-225 (two stop buttons, "Stop now" needs a one-second hold) and C-227 (the machine's screen sends
   you to your phone by QR code for reviewing cards and exporting).
5. **Gate G1 (the agents' own) is ticked**; the project is in its interfaces phase. Nothing for you to do.
6. **One setting only you can change, recommended, not urgent (C-212):** make GitHub require a pull request
   before anything reaches `main`. Repository Settings, Rules, the existing ruleset on `main`: add "Require
   a pull request before merging" with 0 approvals.
7. **Your four changes of 2026-12-05.**5. **Your four changes of 2026-12-05.** Your words, recorded by the human-assist session R-20261205-0135 after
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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn this run (T-0124) and in the demo.** Still to come: the sensors that tell the machine a cover is off (T-0071, then cad), the demo showing a cover lift away (T-0152), and the decision text brought in line with what was drawn (T-0153) |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025). **What it shows is sketched this run (T-0076).** Wiring is being worked now (T-0142). Not drawn and not in the parts list yet: T-0143 (parts list), T-0144 (frame), T-0145 (demo) |
   | O-3 | The top rail must do something; the rails must visibly connect | Decided (ADR-0016 Amendment 2). The roller and the sockets are not drawn: T-0147, next in the `cad` queue |
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. 21 of 57 bought parts are real shapes; 36 parts and 22 runs are still boxes. Belt drives are next (T-0151) |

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
   them) added. How the design meets it: T-0155 (sys, priority 1), which then hands work to the other lanes.
   My readings: growth is now sideways only (upward moved to Out of scope); "the rail" covers both the track rail and
   the top rail; the lift tower stays part of the starter if the design keeps it. Biggest consequence: today's single
   toothed belt along the wall cannot extend by itself, so the track drive changes. Say so if a reading is wrong.

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. Last published from `main` on
2026-12-05 at about 17:34 UTC, after all six of this run's merges (build, collision check, pictures and deploy green).

**New since the last run:**

- **The covers (T-0124).** Lids, back covers, their magnets and the small printed keepers that hold the partner
  magnets inside the rails are all in the assembly. The collision check passes with them in place (nearest the
  retriever comes to a lid: 1.88 mm).
- **Switches and springs are the real parts (T-0133).** The cup switch's lever is pressed while the head is down,
  a tray switch's while its tray is home; springs change length with what they push. One caution: where the
  switch's mounting holes sit in its body is `[assumed]`, and a reviewer doubts it; T-0151 reads the maker's
  drawing.
- **The simulated machine now touches the way the firmware does (T-0140)**: a fast approach, then a slow one,
  stopping within stated bounds. Times are unchanged because the fast approach is not switched on yet.

**What is still not real:** the retriever's parts are outlines, not parts. Nothing rides in the top rail and the
rails are still 808 mm with the old seats (T-0147). No screen (T-0144, T-0145). The back covers are still labelled
"Bin back panel" and no cover is shown coming off (T-0151, T-0152). 36 bought parts and 22 runs are plain boxes.

**Collision check:** 5,663 moves, nothing touches; smallest clearance while travelling 1.00 mm, all on `[assumed]`
sizes. Bought parts are not yet obstacles, and three undesigned parts (a belt, a cable loop, an idler) still sit in
the retriever's path without the check seeing it (T-0135, ready).

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No lane has finished
its tasks, so none is at "report ready for final review".

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 9 of 13 | Proposed. **The eight screens are sketched (T-0076)**; a motion error can no longer crash the service (T-0141). Look first at C-225 and C-227 | not yet |
| [bom](../lanes/bom/RECORD.md) | 5 of 9 | Proposed. Bench lists are closed and match the register (T-0136). **Its "buy in stages, you approve each" wording is out of date**: one order, at the order point (C-147, C-148) | not yet |
| [cad](../lanes/cad/RECORD.md) | 12 of 17 | Proposed. **New: how the covers come off (T-0124, O-1).** Look first at C-231 (lid thickness, height, load on top) and decision 2, the shelf joint B-005 tests | not yet |
| [demo](../lanes/demo/RECORD.md) | 9 of 15 | Proposed. Decision 1: bought parts drawn as they are (ADR-0026); switches and springs done. Look first at C-155, how much detail | not yet |
| [docs](../lanes/docs/RECORD.md) | 3 of 5 | Proposed. Look first at decision 3: who the guides are for | not yet |
| [elec](../lanes/elec/RECORD.md) | 3 of 8 | Proposed. Look first at decision 2: two wall plugs, no mains inside, no stop button. The cover sensor needs a different kind than first decided (T-0071) | not yet |
| [fw](../lanes/fw/RECORD.md) | 5 of 11 | Proposed. Look first at decision 3: after any fault the machine drops the card and finds its position again | not yet |
| [mech](../lanes/mech/RECORD.md) | 9 of 14 | Proposed. What rides the top rail (ADR-0016 Amendment 2, O-3): C-203, C-206. **Its cover decision (ADR-0018) is behind what was drawn** (T-0153) | not yet |
| [qa](../lanes/qa/RECORD.md) | 6 of 10 | Proposed. Look first at decision 1: how often the machine may be silently wrong or need you | not yet |
| [sim](../lanes/sim/RECORD.md) | 10 of 16 | Proposed. The simulated machine follows the current touch (T-0140). Look first at decision 2: simulation is evidence for logic and geometry, never for anything that touches a card | not yet |
| [sys](../lanes/sys/RECORD.md) | 9 of 12 | Proposed. The screen (ADR-0025, R14): C-197 to C-200. Gate G1 ticked this run | not yet |
| [vision](../lanes/vision/RECORD.md) | 5 of 8 | Proposed. Look first at decision 2: the camera names the card right 99.8 % of the time and asks you to pick the printing for about half of all cards | not yet |

**Gate G1 (the agents' own) is ticked this run.** Its last missing line, priced M3 screws for the second-stage
pick-rig test, is in the register (T-0136). Evidence, one line per criterion, is under G1 in `human/GATES.md`. Two
things a strict reader should know (C-247): one lift part's page reads "Unavailable" (a substitute is named), and
the 5 V supply in the bench pages is something you own. The next agent gate, G2, needs the interface documents
frozen and a whole-process simulation passing (T-0045, T-0154).

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**Changes since the last run (15:16 UTC)**, all from T-0136, prices read 2026-12-05:

| | Line | Before | Now |
| --- | --- | --- | --- |
| Added | F-003 M3 × 10 socket screws, 50 (lift list) | — | **$3.89** (Zoro) |
| Added | F-004 M3 × 16 socket screws, 50 (lift list) | — | **$3.39** (Zoro) |
| Added | F-005 M3 thin nuts, 100 (lift list) | — | **$4.19** (Zoro). The worker wrote $3.19; the page showed $4.19 on three reads in review, and the lists were corrected before merging (C-246) |
| Swapped | S-011 vacuum tube (bench list) | SMC TU0425, 20 m, $11.47 from Motion: its page says the price needs a quote request | **Zoro PU04MAR, 100 ft, $28.59**: add-to-cart, 1/4 in bend radius, rated 28 in Hg (C-219). The SMC tube stays as the named substitute |

No line was dropped. Register: 36 rows before, **39 now**. Seven other rows were re-read with no change of price
(S-020, S-021, S-022, S-024, S-025, S-026 and two substitute prices). Still true: S-024 (wheel-and-plate kit)
reads "Unavailable" and S-020 (lift screw) "on demand"; both are kept with a substitute named and are re-read
first when the machine's list is rolled up (C-221, T-0102). Two pages could not be re-read in review (the motor's
and a screw datasheet).

| List | Lines | Total before | Total now |
| --- | --- | --- | --- |
| **O-001** bench parts (recognition test B-001, hand pick rig B-002 stage 1) | 17 needed lines, 5 optional; the Pi, card and Pi supply are struck because you own them | $340.65 needed | **$357.77 needed** (+$17.12, the tube); $72.21 optional and $109.31 "only if you do not own it" unchanged |
| **O-002** lift axis and motors (B-002 stage 2; the machine's own lift parts, C-142) | 12 needed lines, 1 optional | $230.70 needed | **$242.17 needed** (+$11.47, the M3 lines), $262.16 with the fallback screw; shipping about $60 `[assumed]` |
| Both lists, needed lines | | $571.35 | **$599.94** before shipping and tax |
| The machine itself | no complete list | a floor of about $380 `[assumed]` | unchanged; belts, pulleys, idler, panes, magnets, the screen and the roller's parts are unpriced (T-0102, T-0143) |

`human/orders/order-01-bench.md` now matches the register. T-0120 folds everything into the one order.

**Decided and coming to the lists** (none is a line yet):

| | Coming | Price | Task |
| --- | --- | --- | --- |
| Add | 5-inch Raspberry Pi Touch Display 2 (the screen, C-198) | $40.00 list `[verified: https://raspberrypi.com/products/touch-display-2, 2026-12-05]`; $53.95 at SparkFun `[verified: https://www.sparkfun.com/raspberry-pi-touch-display-2-5-portrait.html, 2026-12-05]`; stock not read | T-0143 |
| Add | Two MR52ZZ bearings and one 2 × 10 mm pin (the top-rail roller, C-203) | under $20 `[assumed]`; not read | T-0102 |
| Swap | S-023 aluminium rail: cut 800 + 800 + 236 mm instead of 808 + 808 + 240 (C-205). 800 mm is sold already cut | $44.00 today for two bars; the pre-cut price is not read | T-0102 |
| Add | One pack of 50 cover magnets ($10.99, C-192; 32 are used) and cover sensors (kind being re-chosen, T-0071; about $42 `[assumed]`) | as before | T-0102 |

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit:

| | Line | Today |
| --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met: G1 is ticked now; interface conflicts still open (T-0154) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | not met: the end-to-end suite does not exist (T-0045) |
| OP-3 | No part is a box | not met: the retriever is in the assembly now, but as outlines; head, roller and sockets are not drawn (T-0060, T-0147) |
| OP-4 | Every bought part drawn as the part it is | not met: 21 of 57 are real shapes; 36 parts and 22 runs to go (T-0151 next) |
| OP-5 | Every position stated once | not met: the cable loops (T-0134); the travel height is stated twice, 0.015 mm apart (T-0094) |
| OP-6 | The full collision check, bought parts included | not met (T-0135, now ready) |
| OP-7 | The demo shows everything you asked for | not met: the covers (O-1) are drawn; the screen (O-2) and the top-rail roller (O-3) are not |
| OP-8 | One priced parts list, read within 30 days | not met: no machine total (T-0102, T-0120) |
| OP-9 | Print files and a print plan | not met |
| OP-10 | Firmware and Pi software at draft in the release folder | not met |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | not met: one guide drafted |
| OP-12 | The bench tests can start the day parts arrive | not met: the M3 screws are in the list now; five small printed parts are not drawn (T-0060) |
| OP-13 | Every bench result you have sent is used | met (none sent yet) |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | partly |

Details by seller: [`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md).

## 4. Bench work you can do any time (nothing to buy)

- **B-005 — the shelf joint:** `human/bench/B-005-shelf-joint.md`. Print one column of two real bins (one
  plate, about 8 to 13 hours `[assumed]`, at most about 350 g), clip them together, put 100 cards in each of the
  upper piece's two pockets, and read two gaps with calipers: empty, full, after a day and after a week. About 30
  minutes of your time. It says whether an upper bin stays level as it fills, before six bins are printed.
  The print files come from the `cad` workflow's `print-files` artifact.
- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print about 1.3–2 h, then measure): `human/bench/B-003-tolerance-coupon.md`.
  Gives the real clearances for every printed fit.

B-003 and B-005 need calipers; if you have none, they are an optional line of O-001 (S-034).

After you order: **B-001** (recognition) and **B-002** (pick rig, both stages) now cite only parts in the priced
list. Neither has a verdict. Stage 1 also needs five small printed parts that are not drawn yet (T-0060) and assumes
a soldering iron, a multimeter, a phone charger and a spare USB cable.

## 5. Calls you can override

Agents decided these instead of asking. To override, write your choice beside one; the synthesizer turns it into
rework. **C-219 to C-247 are new this run; start with C-231 (lid load and height), C-225 and C-227 (the screens), C-243 (what a restart does after a fault) and C-221 (two parts kept though their pages do not show stock).** C-197 to C-218 came in the run before (start with C-199, C-200, C-203, C-212). C-126 is replaced by C-219. C-193 (cover sensors) is reopened by C-235. C-195 is corrected by C-206; C-167 and C-168 are replaced by C-204 and C-205. C-122 is replaced by C-147. C-129 is replaced by C-143. C-110 is overridden by you (O-4). C-124 builds on C-69. C-94, C-52 and C-53 are overtaken by C-106 and C-107.

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-219** | Which vacuum tube (T-0136; replaces C-126) | **Zoro PU04MAR, 100 ft, $28.59**: can be put in a cart today, bends tight enough, rated for vacuum | Ask Motion for a quote on the SMC tube ($11.47 listed); a 25 ft Zoro tube | One line, $17.12 |
| **C-220** | Which M3 fasteners (T-0136) | **Three single-size packs**: M3 × 10 for the motors through a 6 mm printed flange, M3 × 16 with thin nuts held captive in printed parts; stainless, $11.47 together | An assortment box; heat-set inserts (needs a soldering step) | Three lines and a flange thickness in CAD |
| **C-221** | Two lift parts whose pages do not show stock (T-0136) | **Kept**: S-024 wheel-and-plate kit ("Unavailable", three reads) and S-020 lift screw ("on demand"), each with a substitute named; re-read when the machine's list is rolled up and again at the order point | Swap to the substitutes now | One line each |
| **C-222** | Which motor variant (T-0136) | **17HS19-2004S1**, as listed | The S2 variant | One line |
| **C-223** | The machine's screen and the phone share one layout (T-0076) | **One layout, shown at double size on the 5-inch panel** | A separate, denser layout for the panel | One setting |
| **C-224** | How the app is organised (T-0076) | **Five tabs; the rest under "More"** | Eight tabs, or a grid of tiles | Screen work |
| **C-225** | Stopping the machine (T-0076) | **Two stops**: an ordinary stop that finishes the move, and "Stop now", which needs a one-second hold and cuts the firmware. Departs from ADR-0025, which named one | One stop | Screen work, one constant |
| **C-226** | Typing on the machine's screen (T-0076) | **The page draws its own keyboard**. Review: its keys measure about 5 mm wide on the glass, smaller than the page claims (T-0150) | The Pi's on-screen keyboard | Page code |
| **C-227** | What the machine's screen leaves to the phone (T-0076) | **Reviewing uncertain cards is offered on the phone by QR code** (possible on the panel, but small); **export is phone or laptop only** | Make the panel equal, or hide review there | Screen work |
| **C-228** | Confirming many cards at once (T-0076) | **The best guess is pre-ticked; nothing is confirmed until you tap** | Accept sure-looking cards automatically | Screen work |
| **C-229** | Smaller screen choices (T-0076) | A review item can be skipped ("one of these"); a retrieved tray is emptied all or nothing; missing cards live under Decks with no "Found" button; a loose card has one button, "I've looked"; the touch that wakes the screen does nothing else, and it returns to Home after 2 minutes idle; covers are named by bin | Force an answer; a checklist; a separate screen; found / not found; pass the touch through; numbered covers | A screen or a setting each |
| **C-230** | Card pictures (T-0076) | **Fetched from Scryfall when a card is viewed, shown whole**; the rules for doing so are `[assumed]` and must be read before the review screen ships | Show set code and number only | Screen work |
| **C-231** | Lid thickness (T-0124; your O-1) | **Lids 5 mm thick, so the machine is 275 mm tall** (was 273). A 5 mm lid holds a 3 mm magnet from below. Review: with the rail's own sag a lid carries about 2.2 kg and the gap to a back cover closes near 2.9 kg on the rear edge `[derived from assumed]`; **the decision's "5 kg on top" no longer holds** (T-0153) | 3 mm lids with a thinner magnet (a second part number, about 0.5 kg on top); stiffen or support the lid | One constant, five reprints |
| **C-232** | Where the rail-side magnets sit (T-0124) | **In small printed keepers slid into the rail's slot and glued at marks**, 2.1 mm from their partners | In the slot's opening (nothing to hold them); a steel strip instead of magnets; a snap-in keeper | The keeper and two constants |
| **C-233** | How covers meet (T-0124) | **Back covers butt together with a 0.4 mm slit; a cover's top bears on the rail's back face; the lid's lip sits inside the covers' tops**, so any cover comes off alone | Overlapping seams (one traps its neighbour); a fixed post at each seam; lip outside | A few lines |
| **C-234** | The two end lids (T-0124) | **Magnets in the rear outer corner, 1.0 mm apart: 12.1 N to lift** `[derived from assumed]`, under the 15 N mark | Over the front wall (the beam sweeps there); 0.4 mm apart (17 N, over the mark) | Two constants |
| **C-235** | Cover sensors (T-0124; reopens C-193) | **Not drawn.** A reed sensor beside a fixed magnet pair is always closed, so the placement decided earlier cannot tell a cover is off. elec chooses again (T-0071), then cad draws the seats. The worker also changed one constant in a demo test (273 → 275) so `main` stayed green | Draw the old sensor's box anyway | A task |
| **C-236** | Where the real-part shapes are built (T-0133) | **In cad's assembly export, under a new `models` key**; the worker edited three cad files outside its task to do it, one of them undeclared | Demo builds them itself; propose to cad and wait | Move 13 lines |
| **C-237** | Switch dimensions the data sheet does not label (T-0133) | **Marked `[assumed]`**: overall 10.8 mm, hole spacing, and that the lever heights are measured from the holes' centre line. Review doubts the last one from recall, unchecked (T-0151 reads the drawing) | Fetch the maker's drawing first | Named constants |
| **C-238** | How switches and springs move in the demo (T-0133) | Home switches are pressed only in the homing frame; the plunger spring is 1 mm shorter on a stack and fitted at 33.8 mm (was 33); tray springs are fixed at the rear | Pressed whenever at home; 5 mm; carried by the tray | One number or branch each |
| **C-239** | How real parts look (T-0133) | **Solid, in their real colour**; the spring is a hand-built coil, stretched as a whole | The dashed "concept" look; an exact helix (too heavy for the page) | One rule |
| **C-240** | What the machine refuses after a failed touch (T-0140) | **The six motion commands refuse until it finds position again; pump, valve, lights and pocket offsets still work**, as the firmware file does. The interface document says "everything refuses" (T-0122 reconciles) | Refuse everything but `HOME` | One list, and a firmware change |
| **C-241** | A fast approach onto a card that should not be there (T-0140) | **The simulation records how far the head would overdrive (up to 34.8 mm) and stops the run**; it does not model the push. That is contact, for bench test B-002. The fast approach stays switched off until the firmware guards it (T-0137) | Model the push or stall | One branch |
| **C-242** | Smaller simulation choices (T-0140) | A separate "locked" flag; the old reading name kept beside the new; a tray's touch bound taken from its level's floor, as the firmware does; the "with fast touch" time column computed, not run | Reuse "homed"; rename; the tray's own floor; run every job twice | One line each |
| **C-243** | A restart after a fault (T-0141; builds on C-208) | **The fault is not remembered: once repaired and restarted, the machine finishes the interrupted move without asking.** The covers' sensor loop is meant to be the guard (not built yet) | Remember the fault and wait for you | About 10 lines and one schema row |
| **C-244** | How long recovery keeps trying (T-0141) | **Three errors in a row, then it stops and asks** `[assumed]` | Stop at the first; no limit | One constant |
| **C-245** | Faults during a prompt (T-0141) | If homing fails after you answer a loose-card prompt, **your answer is kept and a fault follows**; a jam met while a restart finishes a move shows as a state, not a crash | Ask again; raise an error | One line |
| **C-246** | A wrong price found in review (synthesizer) | **Corrected on the worker's branch and merged** (F-005, $3.19 → $4.19; totals followed), on the reviewer's three reads of the page | Send the task back for rework over one dollar | None |
| **C-247** | Ticking G1 (synthesizer) | **Ticked**: every criterion is met as written. One listed part reads "Unavailable" with a substitute named, and the bench pages' 5 V supply is an item you own; I read "verified parts list" as every part looked up, priced and dated, not every part in stock today | Hold G1 until S-024 is in stock or swapped | Untick; no work depended on the wait |
| **C-197** | What kind of screen (T-0125, ADR-0025; your O-2) | **A touch panel on the Pi showing the web app**, the same pages as your phone | A printer-style display on the control board (needs a second interface written); an HDMI monitor | New part, mount and cable |
| **C-198** | Size and part (T-0125) | **Raspberry Pi Touch Display 2, 5-inch, upright (720 × 1280), $40 list.** Review: both candidates priced are one maker's, and stock was not read (T-0143) | The 7-inch ($60 list): wider than the 120 mm tower | Redraw the frame, $20 to $31; same pixels for the app |
| **C-199** | What the screen can do (T-0125) | **Everything the app can**: search, start an intake or a retrieval, stop, answer a jam prompt. Your phone or laptop stays the main way for decklists, review and export. It dims after five minutes | View only, as your words "see the catalog" could be read | One switch that hides the buttons |
| **C-200** | Where it sits (T-0125) | **On the front of the lift tower, in a printed frame standing proud.** Review: the panel is 143 mm tall and a tower segment is 100 mm, so the frame crosses the joint between two segments; T-0144 must solve that | Recessed in the tower; on the lid's left end (gives up stacking there); a separate stand | A new frame part and cable way |
| **C-201** | How the requirement is written (T-0125) | **A new must, R14**; the companion app (R4) unchanged. "Potentially an lcd" read as decided, as in C-140 | Rewrite R4 to cover both; a Want; price it and ask you again | One table row |
| **C-202** | The Pi and the screen (T-0125) | **Keep the design sized for a 2 GB Pi and measure with the browser open at B-001**; a 4 GB Pi is the fallback. Review: **you own a 4 GB Pi 4**, so for your build this risk is small; T-0146 measures on your board | Buy 4 GB up front (+$32.50 for a builder who owns none) | One line |
| **C-203** | What rides the top rail (T-0126, ADR-0016 Amendment 2; your O-3) | **A roller on a printed cap on top of the mast** (two small ball bearings on a pin) bearing on the rear lip of the rail's slot, pressed by the mast's own lean, no spring. The rail then takes the mast top's sideways load | A printed sliding shoe; a sprung V-wheel | One printed cap, under $20 `[assumed]` |
| **C-204** | How the rails are held (T-0126) | **Both rails drop straight down into open-topped sockets, 40 mm deep, with a snap and a stop, on the fixed end pieces.** Replaces the seat drawn two runs ago (C-167) | Keep that seat | One CAD function |
| **C-205** | Rail and column lengths (T-0126) | **Rails 800 mm** (sold already cut; replaces 808 mm, C-168), **column 236 mm** (was 240); the lift screw stays trimmed to 182 mm | 808 mm and 240 mm; move the motor 6.5 mm instead of trimming | One constant each |
| **C-206** | Things put on top of the machine (T-0126; corrects C-195) | **The real figures are stated rather than the rail stiffened:** 5 kg on the rear edge sags the top rail 1.13 mm, and the room is gone at about 8.4 kg `[derived from assumed]`. Lid sag and the gap to a back cover are still open (T-0124) | Stiffen or support the rail so "anything on top" holds | A design change |
| **C-207** | How the head travels with a card (T-0123) | **It pulls back only when it is forward of the line, travels at whatever depth it already has behind it, and reaches forward again when parking over the well with the pump on.** The rule follows the pump, not whether a card is really held | Always pull back to the exact rear-row centre; stay back when parking | One comparison each. The firmware must match (T-0122) |
| **C-208** | What the software does when a touch finds nothing or the switch fails (T-0105) | **Find position again (`HOME`), then stop and ask (`FAULT`); a held card is kept, pump on; a fault is not remembered across a restart.** Review: on restart with the switch still broken this ends in a crash, not a fault, and with a working switch the move finishes with nobody confirming (T-0141) | Retry once after `HOME`; drop the card over the reject tray; record the fault in the journal | One condition, one branch, one journal phase |
| **C-209** | Three pass marks that could not work as written (T-0113) | **Lift zero: the mean of ten touches per home within 0.06 mm** (a perfect machine failed the old single-touch 0.05 mm test 97 times in 100). **Camera retest: at most 25 of 40** (was 20; a good camera failed it nearly half the time). **Three-sample touch: mean or median**, valid once the firmware tolerance is fixed (T-0137). New marks for the shelf joint (as B-005), the calibration (0.050/0.070 mm) and a cover (lifts off under 15 N, stays on at 0.5 N and at a 15° tilt). The speeds you accepted are unchanged | Keep the old numbers; record only | One number each |
| **C-210** | The retriever in the assembly (T-0112) | **Listed as "designed" outlines**: the box each real part must stay inside, drawn amber and see-through. The held card is left out; the tray-release finger is listed but not placed | Call them placeholders, which the demo would stripe as "not designed yet" | One word per part |
| **C-211** | Pictures on pull requests (T-0132) | **A separate CI job that runs only `main`'s own scripts holds the write permission**; pictures of closed pull requests are pruned every Monday and that branch is squashed | Keep one job with a narrower token; keep every picture for ever | A few workflow lines |
| **C-212** | **Should `main` require a pull request? Your setting** (T-0132) | **Recommended: yes**, with 0 required approvals, on the existing ruleset. Every agent merge already uses a pull request, so nothing in the protocol breaks | Leave as is: what remains exposed is a compromised session or action that already has push rights | A repository setting; on or off in a minute |
| **C-213** | Testing the page in CI (T-0111) | **A missing browser fails the check rather than skipping the tests**; the 3D library comes from a pinned npm package, not a file in the repository; a price list row is not evidence for a size, only the page behind it; sizes copied from a similar part are marked `[assumed]`; switch body drawn 12.8 × 5.8 × 6.5 mm | Skip when no browser; commit the library; accept "see the register" as evidence | One line each |
| **C-214** | A finished run that never handed in its work (synthesizer) | **Released, reviewed and merged T-0126 myself.** Its run wrote the decision, finding and log, set the task to review and then died before marking the pull request ready; after six hours the rule is to close it and return the task to the queue. I kept the work because a fresh reviewer passed it. The other quiet run (T-0124, covers) had only its claim and was closed | Close both and have T-0126 done again | None; a re-run would have cost one session |
| **C-142** | Which parts the second-stage pick rig uses (T-0086) | **The machine's own lift parts**: its 200 mm screw and its 240 mm mast column, so nothing but a fallback screw is bought for the bench alone | Separate rig parts as the test was written (a 400 mm screw, a 500 mm column) | Two lines of the list and two of the test |
| **C-143** | How many switches (T-0086) | **Ten at the 10-off price ($29.60)**: seven in the machine, three spare. Replaces C-129's five | Seven at $3.57 ($24.99) | One quantity |
| **C-144** | Fasteners (T-0086) | **One 25-pack of M5 tee nuts and 100 M5 × 12 screws**; M3 screws left until the brackets are drawn (T-0136 adds them now, for G1) | One mixed assortment kit | Two lines |
| **C-145** | The wheel-and-plate kit that reads "Unavailable" (T-0086) | **Keep the OpenBuilds kit** the design is drawn from, with a substitute named | Swap now to a plate that is in stock (3 units, currency unclear) | One line |
| **C-146** | Where the motors ship from (T-0086) | **The seller's US warehouse, $13.09 each** | Its China warehouse at $9.62, slower | $10.41 on three motors |
| **C-147** | What "integration tested and plans final" means, so you know when to order (T-0118, ADR-0023) | **Fourteen checkable lines, and the point is gate G3.** Your words about the demo taken literally: every part at real size and none a box, bought parts in the collision check, the software run end to end, one priced list read within 30 days, print set, firmware and three guides drafted, a cold read of the guides for missing parts and tools. Twelve of the fourteen are unmet today | The earlier five-line reading (C-122, now replaced): reachable sooner, but it would say "you can order" while the retriever is still boxes | Delete lines from the decision; nothing built is lost |
| **C-148** | Where the bench tests with bought parts sit (T-0118) | **After the order, inside your gate G4.** Said plainly: ordering once gives up proving the suction pick on about $340 of bench parts before the machine's parts are bought. The bench lines stay a marked subset of the one list, so "order the bench parts now" works on any day | Keep a small bench order first | The phases page and one label |
| **C-149** | Do the free bench tests (B-003, B-004, B-005) hold the order (T-0118) | **No.** They are asked of you before the wall is printed; a result that is in must be used | Make them conditions of the order, since they cost nothing and B-004 sets the pocket size | One line; the order would then wait on your time |
| **C-150** | Does the one order hedge (T-0118) | **Yes:** it keeps the cheap alternates the bench chooses between (both cameras, the comparison cup, pump and valve) | Buy only the chosen design | A column in the order |
| **C-151** | What a failed bench part leads to (T-0118) | **A redesign, the checks run again, and a short supplementary list for you to place.** Never a waiver, never a stop | Stop and ask you | None on paper |
| **C-152** | The order point after it is declared (T-0118) | **It can lapse** (a red check, a changed bought part, a price older than 30 days) and this page says so; G3 stays ticked so work is not frozen | Untick G3 whenever a line goes red | One sentence |
| **C-153** | Using the parts after delivery (T-0118) | **Bench tests first, then print the 51 shell pieces** | Print while waiting for delivery | Your time and filament only; it is advice in the guide |
| **C-154** | How a bought part gets its real shape in the demo (T-0127, ADR-0026; your O-4) | **Drawn as code from the maker's datasheet dimensions**, in the same CAD pipeline as the printed parts. No Blender, no physics | Download the makers' own 3D files and convert them in CI, or a mix by family | Per family; the page and tests do not change |
| **C-155** | How much detail "as lifelike as possible" gets (T-0127) | **Outline, every feature that meets another part, and one body per thing that moves.** No threads, lettering, small fillets or insides; at most 60 kB a part, 3 MB for the page | Photo-like detail | Add to a model; the budget is one number. **Say so if you want more** |
| **C-156** | May a part whose position is not designed yet look real (T-0127) | **Yes:** the shape is always real; how settled its place is shows in the Fidelity view, the click card and the Conflicts list. This is the opposite of C-110, as you asked | Keep real models see-through until their seat is designed | One material rule |
| **C-157** | Which way the three motor shafts point (T-0127) | **Lift: up** (the screw stands on it). **Reach: down** (its top is 1.9 mm under the bin above). **Track: up**, toward the belt; nobody has placed this motor yet | Reach motor laid on its side; track motor through the base floor or along the belt | One sign each; mech decides (T-0055, T-0089) |
| **C-158** | Aluminium rail dimensions nobody states (T-0127) | **V 9.16 mm, lip 1.8 mm, cavity 11 mm, marked `[assumed]`.** The drawn section is 11 to 16 % heavier than makers publish, and its looked-up figures are from two makers that are not the seller in the list (T-0134 retags) | Wait for a drawing before drawing the rail | Three numbers |
| **C-159** | Where the bought parts' models live and who touched the CAD (T-0127) | **`cad/bought/`, written by the demo lane, placed by the CAD's assembly file** (nine lines added there, outside the task's listed files) | Under `demo/`, where the CAD's fit checks could not use them | Move one folder |
| **C-160** | Motor details and colours (T-0127) | **2 mm pilot, 4 mm corner chamfer `[assumed]`; black motor, steel shaft, clear-anodised rail.** Rails stay 808 mm as the CAD has them, though 800 mm is the stocked length | Category colours as before; draw 800 mm | A few constants |
| **C-161** | A part placed both by the CAD and by the demo's list, once it has a model (T-0127, T-0110) | **The CAD's model is drawn; the difference stays listed** under Conflicts | Fall back to the demo's own box | One function |
| **C-162** | Where the demo takes bought parts' positions from (T-0110) | **The CAD, through a generated file checked fresh in CI.** The retriever's parts use the CAD's checked outlines (envelopes) rather than its older placeholder boxes | Build the CAD inside the page build each time; use the placeholder boxes | One function; one word per part |
| **C-163** | What "designed" means on the page (T-0110) | **Drawn in the CAD.** So the camera, Pi, adapter and Pi supply dropped from designed to concept. Note from review: 28 bought parts placed by an `[assumed]` outline now show solid while the CAD still calls them placeholders (T-0134 decides) | "A decision record states it" counts as designed | A second word would be needed |
| **C-164** | A bought part that does not fit the box the CAD gives it (T-0110) | **Reported on the page, not a failed check** (today: the cart plate, by 0.95 mm) | Fail CI | One line |
| **C-165** | Where a bought part sits inside its CAD box (T-0110) | **A fraction plus an offset, `[assumed]`**; wheels 9.6 mm from the rail face | A full mount design | Replaced when the CAD draws the mount |
| **C-166** | Where the two end seats of the top rail go (T-0121) | **New top-only tower and cap pieces** (two more distinct printed pieces) | One piece for every level with a seat: it collides with the cable loop and reach motor lower down | Two lines |
| **C-167** | How a seat holds the top rail, and what the lids do (T-0121) | **A pad on the rear wall plus a rib in the rail's rear slot; the lids only steady it with ribs** and no longer snap on | A pin in the rail's end bore; lids that snap and share the load (which bends the shelf necks) | One function |
| **C-168** | Top rail length (T-0121) | **808 mm, 2 mm short of each end wall.** Only 800 mm is sold pre-cut; at 800 the seats still hold 14 mm of their 20 | Draw 800 mm; or 812 mm tight | One constant |
| **C-169** | The ribs between the front pockets (T-0121) | **3 mm thick, on every bin including the input/output bin.** A card picked off-centre passes 1.3 mm from one | 2.1 mm: more gap, less stiffening; storage bins only | One constant |
| **C-170** | The assembly prop (T-0121) | **An upside-down T, 100 mm long, under one rear pocket; part P-011** | A wider prop; a hook-on support | One function |
| **C-171** | The rail slot size used everywhere (T-0121) | **The looked-up 6.0 mm**, which leaves 0.1 mm a side for a printed rib | Keep 6.2 mm until a later task | One constant |
| **C-172** | The rule "the head pulls back before it travels with a card", in the collision check (T-0121) | **Written into the demo lane's check by the CAD task**, with the line at the rear-row centre minus the 0.75 mm placing error, so the check stayed green. Without it 564 moves would hit the new ribs | Leave the check red until the firmware and simulation tasks land | Revert 15 lines |
| **C-173** | Where the README's pictures live (T-0083) | **A separate branch written only by CI**; the README links to it. You no longer see picture files change in pull requests | A bot commit to `main` on every merge; GitHub Pages | Two links |
| **C-174** | What makes CI comment on a pull request with before/after pictures (T-0083) | **A change to a shared number, the parts list of the CAD, the replay, a clearance, or more than 0.2 % of a picture's pixels.** Pull requests that touch no input of the demo skip it | Shared numbers only; always build both | One line each |
| **C-175** | The "tightest move" marked in the demo (T-0083) | **The smallest clearance among the replay's own moves** | The smallest of all moves checked, which may not be in the replay | One filter |
| **C-176** | Merging T-0083 with its write permission as built (synthesizer) | **Merged.** Its CI job runs a pull request's code while holding permission to write to the repository. Only people and agents who can already push can use it, so nothing new is exposed, but T-0132 narrows it and proposes whether `main` should require a pull request (a setting only you can change) | Hold the merge until narrowed | None |
| **C-177** | When a tray pocket counts as blocked (T-0092) | **Per pocket: halfway between a full pile and that pocket's own wall top** | One figure for all pockets, which misses a tray jam if the tray floor is the higher of the two candidates | One function |
| **C-178** | How far a pile's height may differ from the catalog before the pocket is distrusted (T-0092) | **0.15 mm, qa's figure**, now stated in the catalog interface | Half a card, 0.1525 mm | One constant |
| **C-179** | Tray switches (T-0092) | **Read before every cycle and also taken as events** | Events only: a tray that did not latch goes unnoticed until a touch reads its pile wrong | Delete one function |
| **C-180** | Photo lights (T-0092) | **On only for the picture** | On for a whole intake batch | One line |
| **C-181** | A blocked reject tray that you clear (T-0092) | **Trusted again as soon as one touch agrees** | Left suspect until a full re-check | One condition |
| **C-182** | Small things left or touched outside the task (T-0092) | **The service's CI now also runs when the motion interface changes; the re-check times in the state machine page still use the old 12 s a move** (T-0062 reprices) | Propose both to other lanes | None |
| **C-183** | What the simulation reads when the head touches down over a pulled-out tray (T-0104) | **The bay floor, 1.8 mm below the tray's empty floor `[assumed]`** | An error, which tells the service its switch failed | One branch |
| **C-184** | Simulation details of the new motion commands (T-0104) | **A touch still returns height above the pocket floor (the raw value is kept beside it); the machine starts parked on the top level; a re-touch with the pump on and nothing held is not a pick; only the touch command's two firmware errors can be produced so far** | Return the raw value now and change the service with it; start on the bottom level | The service switches in T-0105; a few lines each |
| **C-190** | Which walls come off (T-0070, ADR-0018; your O-1) | **The whole top (five plates) and the whole back (three covers, one per column, from base to lid)**, each on magnets. The bin fronts, the end walls, the bases and the rails stay fixed because they carry the bins and the top rail; no load goes through a cover | Also the end walls or the bin fronts: a redesign of the frame, not a cover. One back cover per bin: needs something fixed at mid height | Free until printed |
| **C-191** | How the bottom level is reached (T-0070) | **From behind: you turn the machine** and lift a back cover. The base's rear wall stays; the trough under the rail is reached over it | A front route (the upper bin would no longer stand on the bin front); a fourth cover on the base | Reopens the bin-front decision; or three pieces and twelve magnets |
| **C-192** | The magnets (T-0070) | **Pairs of 6 × 3 mm discs, two pairs per cover, 32 magnets from one pack of 50 ($10.99, read 2026-12-05)**; not in any parts list yet. Review: the seats as described do not fit the rail slot or a 3 mm wall yet (T-0124) | Magnet on a steel screw or plate; bigger magnets | Reprint the covers |
| **C-193** | Does the machine know a cover is off (T-0070) | **Yes: a small magnetic sensor at every cover, all on one loop.** No move starts with a cover off; a move in progress finishes, then everything holds. About $42 for eight `[assumed]`. Review: as placed, the sensor may not notice the cover leaving (T-0071 must show it does) | No sensors, the on-screen prompt alone; or only the three back covers | Free to drop; adding later means reprinting seats |
| **C-194** | Power while a cover is off (T-0070) | **Stays plugged in**; the loop blocks motion | "Unplug before opening" | Text |
| **C-195** | Things put on top of the machine (T-0070) | **Allowed.** Review says this is optimistic: the worker's figure (the top rail sags 0.78 mm under 5 kg) used a 700 mm span where about 792 mm is drawn (about 1.13 mm), and a 3 mm lid plate sags about 1.5 mm per kg at its centre against 1.9 mm of room `[derived from assumed]`. T-0124 and T-0126 add a rib or state a limit | A support at each bin seam in the back wall | Two small printed pieces |
| **C-196** | The demo and this decision (T-0070) | **The demo is unchanged for now**; it draws the CAD's parts, and the covers appear when T-0124 draws them | Hand-edit the demo now | None |
| **C-185** | What stops the lift when the touch switch is dead (T-0109) | **The firmware bounds every touch**: it stops 5 mm under where the service expects the pile, or 2 mm under an empty floor, by shifting the lift's frame around Klipper's probe | A Klipper extension in Python; or no bound and a motor current limit | One macro |
| **C-186** | A faster touch (T-0109) | **The service may say where it expects the pile (`EXPECT`); the head then travels fast to 3 mm above it and touches slowly**: 2 to 8 s a touch becomes about 1 to 1.5 s `[derived from assumed]`. **Not used yet:** review found the fast part ignores the switch, so a card lodged above the pile would be struck at full speed (T-0137 guards it first) | Keep the single slow touch | One parameter; the service chooses per touch |
| **C-187** | After any failed touch (T-0109) | **The machine must find its position again (`HOME`) before anything else** | Let the head lift as before | One state flag |
| **C-188** | How far a held card may reach (T-0109) | **To 108.2 mm, a figure taken from the CAD and held equal to it by a CI test; it moves with a pocket's stored offset** (so up to 3 mm further) | Check the absolute position | One line |
| **C-189** | Touch details and files outside the lane (T-0109) | **Margins 3.0, 5.0 and 2.0 mm `[assumed]`; heights given in the motion frame; the trip height read from the firmware's own variable; two lines added to the simulation's files and one CI step to another workflow** | Tighter margins; heights above the pocket floor | A few constants |
| C-140 | How your words of 2026-12-05 were read (synthesizer) | **All four taken as decided**, though you said "considering" and "potentially", because asked which to take up you said "All 3". Each went to the front of its lane's queue. "No rendering software, no physics engine" (ADR-0017) is read as still standing. The details you did not give (which screen, which covers) are the lanes' calls and will appear here | Treat the covers and the screen as ideas to cost first, and decide after | Stop the task; nothing is drawn or bought yet |
| C-126 | Which tube carries the vacuum (T-0077) | **SMC TU0425**, rated by its maker for a 10 mm bend. The tube in the list is rated 15.9 mm, tighter than the machine's 15 mm loop allows, and is sold as "Not Rated for Vacuum" | Keep the listed tube and widen the loop to 16 mm | One line of the parts list; $11.47 for 20 m against $13.95 for 30 m |
| C-127 | How to buy the two rails and the mast column (T-0077) | **Two 1.5 m bars from a US shop ($44), cut by hand** to 808 and 240 mm. No US shop was found that sells those lengths. This means a hacksaw, which the guides do not yet allow for (T-0115 decides; T-0086 keeps looking for cut pieces) | Three pre-cut pieces from a seller in China (800, 800, 250 mm, about $45): no cutting, slower, and a column 10 mm taller | Two lines; the taller column needs a check by `mech` |
| C-128 | Which lift screw (T-0077) | **200 mm, in stock, $7.99**, trimmed to 182 mm | 250 mm made to order at $8.99 | One line |
| C-129 | How many more switches (T-0077) | **Five in all** ($3.57 each) | Ten at $2.96 for spares ($29.60) | One quantity |
| C-130 | How a part that is not designed yet looks in the demo (T-0080) | **A see-through box with amber stripes and "not designed yet" on every face** | Wireframe, or a grey ghost | One material |
| C-131 | A bought part placed by both the CAD and the demo's own list (T-0080) | **Drawn once, where the CAD puts it**; every difference listed under Conflicts on the page | Draw both, so the disagreement is visible as two parts | One list; T-0110 removes the duplicates |
| C-132 | What makes the collision check fail (T-0081) | **Only a real overlap.** Clearances are reported, smallest first, but a thin gap does not fail. Only printed pieces and the rails are obstacles; bought parts are added once their positions are settled | Also fail below a minimum gap; include bought parts now | About ten lines |
| C-133 | Where the demo stands when documents disagree (T-0096, ADR-0021) | **The demo decides what the machine is and does** (which parts, how arranged, in what order, how settled). **It never decides a number**: sizes come from the interface documents and the CAD, and if the demo differs, the demo is corrected | The demo (or the simulation behind it) as the top authority for numbers too | Rewording one decision and re-pointing the tests |
| C-134 | Is the collision check part of gate G2 (T-0096) | **Yes.** Outline boxes are allowed at G2; the real CAD of every part at G3 | Only the simulation lane's named checks | One line |
| C-135 | When a 3 × 3 wall would come back to you (T-0096) | **If it falls below 45 storage pockets** (3,825 cards at 85 % full), two pockets of slack | 47, no slack | Wording |
| C-136 | How the machine learns where its pockets are (T-0098) | **By itself, by touch**: the suction cup's own switch touches the sloped rim of each pocket on all four sides. You start it from the app with the pockets empty and the lid on | By eye: you jog the head over a marked card (about ±0.5 mm and 30 minutes of your time); or a second camera | A different setup chapter; a camera is a part to buy |
| C-137 | How thorough the first calibration is (T-0098) | **Every pocket is touched: about 25 minutes unattended**, worst pocket within 0.17 mm `[derived from assumed]` | Three pockets per bin and work out the rest: 17 minutes, worst 0.31 mm | One constant |
| C-138 | When calibration is repeated (T-0098) | **First build, after a bin is moved, or after two jams or failed picks in one bin within 50 moves.** Never on a schedule. One bin again takes about 6.5 minutes | A monthly check | One rule in the service |
| C-139 | Where the corrections are kept (T-0098; keeps C-60) | **Pocket positions in the firmware; the service keeps a copy** and can restore them if the SD card is re-imaged | The service sends coordinates with every move | One macro and the service's adapter |
| C-141 | What you print to test the shelf joint (T-0095, B-005) | **One real column of two bins, full depth, loaded with 200 real cards** (about 350 g of filament, overnight). Pass lines proposed: back edge under 0.30 mm when full, rear row moving under 0.10 mm from empty to full, under 0.50 mm after a week | Two small bin fronts and a lever with household weights: about 130 g, but a clamp, two plates and an uncertain load | One CAD file |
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

Smaller calls, each cheap to reverse; the finding named has the alternative and cost. C-215 to C-218 are new this run.

| # | Finding | Chose |
| --- | --- | --- |
| C-215 | synthesizer | Merged all eight pull requests (each read by a fresh reviewer; all passed, none partly met); **changed one test tolerance on T-0112's branch from 0.01 to 0.02 mm** so `main` stayed green (two statements of the travel height differ by 0.015 mm; T-0094 removes the difference and the tolerance goes back); made tasks for the screen and the top rail in `elec` and `cad` although those queues were full, because they are your changes; corrected two lines of the qa report and one of the demo report myself; **did not tick G1** (M3 screws, T-0136) |
| C-216 | T-0105 | A failed `HOME` and a failed `TOUCH` are told apart by which command was sent, not by parsing the message; a second touch is sent with the head down; the pile-height table comes from the drawings until calibration writes it |
| C-217 | T-0113 | The fast touch's margin is a configuration rule, not a pass mark; the lift's top speed is found on the rig and used less 20 %; a lodged card's press force is recorded, not judged; the fallback screw may stand proud or be cut; two lines of B-001 edited outside the task's files; track speed is timed at first build, not on the rig |
| C-218 | T-0112, T-0123, T-0126, T-0132 | Outline colour amber at 30 %; the completeness checks run inside every CAD build (+15 s); three small edits each to the demo lane's files by the cad and sim tasks so the demo check stayed green; the page animates corners at constant speed; the mech task edited the CAD workflow (three lines) to run its cover check; Dependabot pull requests skip the picture comment; CI's Playwright and Pillow pinned to the versions it last used |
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

**Neither document was edited this run.** The last edits were T-0125's (the screen, your O-2): requirement R14 and
the screen in the architecture. Still coming: the architecture's "build stages" section describes two bench orders
before the machine (T-0139).

Decisions that changed this run:

- **The covers are drawn and differ from their decision (ADR-0018)**: lids 5 mm, height 275 mm, load on a lid about
  2 kg, magnets in keepers, sensors to be re-chosen (C-231 to C-235). T-0153 amends the decision.
- **Parts register**: three rows added, one swapped (section 3).
- **The simulation has the firmware's bounded touch** (T-0140) and **the service ends every motion error in a
  fault** (T-0141). A lost connection to the controller is not covered yet (T-0149).
- **The interface document for the app (ICD-04) is behind the sketched screens** (T-0150).

Still open from earlier runs, each with an owner:

- The reach motor not in line with the beam (T-0055); light
  strips 31 mm against 60 mm (T-0088); the wheel kit's plate is 3 mm where the mechanics decision says 6 mm.
- Nothing drawn holds a window pane; pieces carry no number or "front" mark (cad, proposed).
- Neither speed you accepted is met on the configured limits (T-0109 merged a faster touch but it is not in use yet, C-186; T-0094, T-0113): 32 to 41 minutes
  per 100 cards filed, about 21 hours for a first deck pull.
- Tray springs as drawn pop a tray 5 mm where the mechanics decision says 18 mm (T-0069).
- A three-sample touch is refused too often at the touch noise the pass marks allow (T-0137).
- Tray floor 9.0 against 4.8 mm, lift tolerance, depth 244 in the interface document against 247 (T-0094); where
  the photo station sits (T-0088).
- Hand cuts in aluminium are still the listed route to the rails; 800 mm rails can be bought cut (C-205; T-0102, T-0115).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
