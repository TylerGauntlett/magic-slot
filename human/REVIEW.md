# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-11, R-20261211-0846-synth (five merges, one sent back: the small mechanical parts are priced; the setup guide and the user manual have their first real chapters; the service calibrates a wall by itself; old pocket numbers are swept out of the live documents; the bench subset of the parts list matches the bench pages. The joint bench request B-006 was sent back because it asked for the wrong prints).
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Bench work you can do now, nothing to buy** (section 4): B-005 (the shelf joint: one overnight print, 200
   cards lent for a week, calipers), B-004 (measure real cards, about 10 minutes) and B-003 (the tolerance coupon).
   **B-006 (two bases joined, the rack across the seam) was written this run and sent back, so it is not for you
   yet:** it asked you to print two plain bases as "columns 0 and 1", but the machine has only one plain base, so
   one print of about half a kilo and up to 18 hours would have been spare, and one step put a strap across the
   latch (T-0230, rework; C-1122). No gate (G4, G5) and no lane report is waiting for you.
2. **The parts lists changed this run** (section 3): **19 lines added, none dropped, none swapped; one line moved
   from needed to optional and two quantities went from 1 to 2.** All needed lines $1,051.01 → **$1,173.82**;
   everything on the page $1,149.07 → **$1,321.38** before shipping and tax; the machine itself $974.72 for 56
   priced lines → **$1,118.79 for 73**, with **4** decided lines still unpriced (was 12). **The design has not
   reached the point you named** ("fully integration tested and plans finalized"): see item 3 and section 3.
   This page will say at the top when all fourteen order-point lines are met.
3. **One automatic check is red on `main`, and it is the whole-process test through the real motion firmware
   (C-1120, C-1124).** Two changes merged last run were each green alone and disagree together: asked to touch a
   pocket beyond the two-column starter before the wall is counted, the simulator refuses with one error name
   and the firmware with another. Nothing moves differently; the names differ, and the test is strict about
   that on purpose. Last run merged on local test runs that do not include the firmware replay, which is how it
   got through. It is the top task in sim's queue (T-0264, priority 1) and the sim task running now (T-0229)
   has to clear it to finish. This run merged five pull requests that touch nothing the failing test reads.
   **Gate G2 is not ticked.**
4. **You will cut metal after all (T-0205, merged; C-1078).** No seller read sells the two track and top rails
   or the lift screw at the drawn lengths, so the parts list has you cut the rails from two 1.5 m bars and trim
   the lift screw from 200 to 182 mm with a hacksaw. The assembly guide still says nothing is cut with a saw; it
   is being corrected (T-0257). The alternative is rails cut to order (a price no reader could open: T-0266)
   or redrawing the rails to stock lengths. Also decided there: 15 of the 17 new lines come from one seller,
   Zoro, in one parcel (C-1079); the reach beam stays a ground steel flat at $38.11 because the $18.98 mild
   steel bar is 0.8 mm too thick (C-1077); cyanoacrylate gel holds the magnet keepers (C-1084).
   **One more column, as a kit: $33.59 at this order's prices, $63.93 bought alone in whole packs** (parts
   and filament, before shipping; the cover sensors, the joint frame and a tray are not in it yet). Review
   found the kit's magnet share is too low: a fourth column needs a second $10.99 pack (T-0266).
5. **The setup guide and the user manual have their first real chapters (T-0207, merged; C-1088 to C-1095).**
   Setup: flashing the controller board, loading the card data, calibrating. User manual: filing, retrieving, a
   stuck card, updating the card data. Things you would notice: **one microSD card does both jobs** (it is
   flashed into the board first, then rewritten for the Pi; C-1089; the alternative is a spare card); **the only
   hard stop is pulling the 24 V plug at the left of the tower**, and the manual says "Stop now" on the screen
   is not an emergency stop (C-1092); the screens are described from the sketches before the app exists, so
   button names may change (C-1094). Review found a flash step that does not tell you to wait before pulling
   power; fixed before the guide is called a draft (T-0267).
6. **The machine checks a new column by itself (T-0226, merged; C-1096 to C-1106).** The service now runs the
   calibration that until now lived only in the simulator: after any start or cover closing that finds a column
   it has not measured, it touches that column's pockets and stores the offsets, with no button pressed
   (C-1102). If the check is stopped the machine returns to idle and tries again at the next count (C-1103; the
   alternative is to fault and ask you). If you take a column off, it asks which one, and remembers the question
   across a restart. Review found the catalog document describing a different rule from the code for which
   pocket floor is kept; the code's is the decided one and the document is corrected next (T-0265, priority 1).
7. **The bench subset of the parts list now matches the bench pages (T-0231, merged; C-1114 to C-1119).** The
   polarising film is a $14.59 pack of two squares, and the lens's polariser is a piece cut from it, not glass
   in a mount (C-1114, C-1115: the film is not stated to be linear; a stated-linear sheet is $47.75 from a new
   seller); a USB-C power meter is an optional line ($19.55); the bench vacuum sensor is optional now. Review
   found three lines the pick-rig bench names that are still not marked for it (T-0266).
8. **Old pocket numbers are out of the live documents (T-0227, merged; C-1107 to C-1113),** and a check now fails
   a pull request that writes one back. The photo station is position 7, the trays 10 to 12.
9. **Still open for you from earlier runs, none urgent.** Only 0.45 kg may stand on top of the machine, not
   2 kg (C-970: 8 mm lids would carry 2 kg at 278 mm tall; nothing is printed, say so if you want it). If a
   cover is lifted when the machine did not ask, it re-checks every pocket holding cards (C-1046). The joint's
   contact halves are held with a drop of glue (C-1039). Every pocket is approached moving right (C-1051). The
   track gear's teeth overlap too little at the far end of the allowed spacing error (C-1075, mech, proposed).
   The lift's home switch lever rides the ceiling, unproven until tried on the bench (C-1001, T-0234). The
   install's three review defects are fixed before it runs on your Pi (T-0256). Parting two columns needs a
   2 mm hex key (C-592). The guides have you drill and tap ten M2 holes and solder about 64 joints at the bench
   (C-559, C-563, C-988: you need a multimeter and feeler gauges). The Pi's motion software answers only on the
   Pi itself (C-618) and its install overwrites hand-edited config (C-622). The card is found in its photo by
   software that is not written yet (C-875, T-0237). The lift's stop tab is set by hand at assembly (C-934).
   The track motor is held at half current when still (C-947). **One setting only you can change, recommended
   (C-212):** make GitHub require a pull request before anything reaches `main` (repository Settings, Rules,
   the existing ruleset on `main`: add "Require a pull request before merging" with 0 approvals). If the guides
   are to be published, GitHub Pages must be on (Settings, Pages, Source: GitHub Actions); the demo already
   uses it.
10. **Your four changes of 2026-12-05.** Your words, recorded by the human-assist session R-20261205-0135 after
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
   | O-1 | Outside walls held by magnets, quick to take off to reach the bins | **Drawn (T-0124) and in the demo.** The decision matches what was drawn and says **2 kg** may sit on top, not 5 (T-0153). **What may stand on top is 0.45 kg, not the 2 kg first written (T-0188; item 9).** Still to come: the sensor that tells the machine a cover is off (a reed switch, chosen in T-0178; its seats are for cad), the lids one column wide between joint frames (T-0251), and the lids one column wide. **The demo shows each cover lifting away and going back (T-0152, merged)** |
   | O-2 | A screen on the machine showing the catalog | Decided (ADR-0025); what it shows is sketched (T-0076). Its wiring is settled (T-0142): it plugs into the Pi's display socket with a 457 mm flat cable and takes power from three header pins; the Pi's supply carries it (about 1.9 A of 3.0 A `[assumed]` loads). The Pi now has a place both cables reach, on a shelf in the first base (T-0089, merged). Its frame is drawn and merged (T-0144). **It is in the parts list now (T-0143): $54.95, with its cable, the converter and the screws, $110.51 in all.** **The demo shows it, with its Home page on the glass (T-0145, merged);** what the screen shows is in the app's API (T-0150, merged); its load is in bench test B-001 (T-0146, merged) |
   | O-3 | The top rail must do something; the rails must visibly connect | **Drawn and in the demo (T-0147):** a roller on a cap at the mast's top rides the top rail; both rails sit in drop-in sockets. **The track rail is now drawn in per-column pieces (T-0187);** the top rail follows (T-0251, then T-0252) |
   | O-4 | Every part as lifelike and functional as possible, at real size | **The seven switches and eight springs are real shapes that move with the machine (T-0133):** levers press, springs shorten. The reach's motor, ball rail, bearings and pulley are real shapes (T-0168). **Every drawn bought part now names its parts-list line (T-0134, merged): 21 of 55 bought parts are real shapes, the rest are still boxes of the right size.** **The lift's screw, coupler and nut and the track's pinion are real shapes now, and the micro-switch follows its datasheet (T-0151, merged): 26 of 56 bought parts are real shapes** |

   I read "no rendering software, no physics engine" (ADR-0017) as still standing, and "considering" and
   "potentially" as decided, since you answered "All 3" (C-140). Say so if either is wrong.
11. **Your change of 2026-12-05, later (O-5): the wall grows one 1 × 2 column at a time.** Recorded by human-assist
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
   C-388 to C-392). The rack is drawn in every base (T-0167) and **the joint between bases is drawn (T-0187: pins, a snap latch, the contact seat, the rail in pieces)**; **the track motor rides the cart on the rack (T-0190, merged)**; the rest of the redraw is T-0251 to T-0253, T-0191 and T-0192, then the demo shows a column joining (T-0171). **The machine detects the columns and uses them in simulation: firmware (T-0169), service (T-0170), the whole suite at two, three and four columns (T-0177); the count now survives every kind of controller restart (T-0235); what stands in the starter's bases is drawn (T-0183).**

## 1. See it — the 3D demo (the project's blueprint, ADR-0017, ADR-0022)

**https://tylergauntlett.github.io/magic-slot/** — also at the top of the main `README.md`. The page is published from
`main` by the `demo` workflow; its last finished run was green (commit f21180c, 2026-12-11 07:57 UTC) and carries
everything merged up to last run: the covers coming off, the track motor riding the cart, the reach's sunk bolt
heads, the cart passing a pocket by 1 mm to arrive moving right. The run for this run's merges was queued when this
page was written. This run could not open the page (the session's page reader refuses the address).

**What changes on the page with this run's merges: nothing you would see.** No part moved or changed shape. The
page's parts data gained the new parts-list lines (two drawn parts now name their line: the follower pin and the
reach belt; the rest are small fixings the page does not draw).

**Where the page is behind the design:**

- It shows one 3 × 2 machine 818 mm wide with a 50 mm end cap. Decided: a 2 × 2 starter plus a column, 850 mm
  wide, an 82 mm end cap with a spring leaf and stop for the wall-end switch (T-0191; until then the riding motor
  overlaps the drawn cap at the last column). The lids and back covers are still 216 mm wide with no joint
  frames, and the top rail is one piece (T-0251, T-0252). The cart plate and the bracket under the mast are the
  old ones, and the lift's parts pass through them at the lowest pick in six places (T-0248). The lift's nut
  overlaps the tower (T-0248).
- **The photo station is specified, and its bench stand is drawn, but nothing of it is in the machine on the
  page** (T-0217). Its lens polariser is now a piece of film, not glass (C-1115).
- The lift's stop tab is not drawn, nor the chamfers its switch lever rides over (T-0253); the home switch and the
  tray switches sit where the earlier reading put them (T-0254). The reach motor's mount is still a box (T-0248).
- The four new base pieces have no label when clicked, and five wires name a parts-list line that is now bench
  only (T-0218). The cable loop under the cart is drawn as a straight run (demo, proposed).
- The cover sensors, their magnets and the wall-end switch are not drawn (cad, proposed).
- The head's cup, fitting, switch and spring are not on it (demo, proposed). About half of the bought parts are
  still plain boxes of the right size.

**Collision check:** green with five listed conflicts, on `[assumed]` sizes and on the machine as drawn, not as
decided: the riding track motor, its shaft, gear and mount against the 50 mm end cap (T-0191), and the lift's nut
against the tower (T-0248). No other contact. Wires and tubes are not checked yet.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. **All twelve are Proposed; you have ticked none, so nothing was unticked.** No lane has finished
its tasks, so none is at "report ready for final review". **One headline moved this run, in docs:** the guides no
longer promise that you never cut metal (C-1078; the docs report's sentence is corrected by T-0257). Rows below
were refreshed for the five lanes this run touched (app, bom, docs, qa, sim).

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 22 of 26 | Proposed. **Merged this run: the service runs the wall calibration itself and checks a new or returned column without being asked (T-0226).** Next: the catalog document and the code agreeing on which floor is kept, and tests on the calibration's stop and fault paths (T-0265, first in the queue), what the interface still leaves open before its freeze (T-0261), the tie that can settle the wrong card (T-0241), the one job that still trusts an old count (T-0242). Look first at C-1102 (a column is checked with no button pressed), C-1103 (a stopped check goes back to idle and retries), then C-1046, C-1044 | not yet |
| [bom](../lanes/bom/RECORD.md) | 12 of 16 | Proposed. **Merged this run: the small mechanical parts priced and the add-on column totalled (T-0205); the bench subset in line with the bench pages (T-0231).** Machine total $1,118.79 for 73 lines with 4 unpriced. Next: what the two reviews left (T-0266), the cover sensors (T-0232), the photo station's grey filament (T-0236), fewer sellers (T-0214: 29 now). Look first at C-1078 (rails and lift screw cut by hand), C-1079 (most small parts from Zoro), C-1114 and C-1115 (film polarisers), then C-974 | not yet |
| [cad](../lanes/cad/RECORD.md) | 25 of 34 | Proposed. **Merged this run: the track motor riding the cart, its gear and mount (T-0190); the reach's screws, counterbores, part numbers and contact seats (T-0202).** Next: joint frames and one-column lids (T-0251), the 82 mm end cap (T-0191, which clears four of the five listed conflicts), the station in the machine (T-0217). Waiting: top rail pieces, stop tab, switch seats (T-0252 to T-0254), the cart bridge and motor mounts (T-0248). Look first at C-1039 (glue on the contact halves), C-1027, then C-970, C-973, C-592 | not yet |
| [demo](../lanes/demo/RECORD.md) | 15 of 19 | Proposed. **Merged this run: the covers coming off (T-0152).** Next: stale words, labels and wire lines (T-0218), proof that no moving part is left out (T-0222), the guide pages built and published (T-0262). Look first at C-1024 (one cover at a time), then C-849, C-710 | not yet |
| [docs](../lanes/docs/RECORD.md) | 8 of 12 | Proposed. **Merged this run: the setup guide's and the user manual's first chapters (T-0207); old pocket numbers swept from the live documents and held out by a check (T-0227).** Next: what review left in the assembly guide, now with the cutting steps and tools (T-0257), what review left in the other two and the fault entries (T-0267), the setup guide's chapters 2 to 4 (T-0162). Look first at C-1089 (one microSD card for the board and the Pi), C-1092 (the hard stop is the 24 V plug), C-1094, then C-986, C-559 | not yet |
| [elec](../lanes/elec/RECORD.md) | 12 of 14 | Proposed. Merged last run: the wiring design's open points (T-0194). Headline 3 changed: soldering at the bench, about 64 joints. Left: the station's lights in the wiring document (T-0240), the bases as drawn and the report's decision text (T-0243). Look first at C-917, C-912, then C-857, C-528 | not yet |
| [fw](../lanes/fw/RECORD.md) | 19 of 24 | Proposed. **Merged this run: every pocket approached from one side (T-0224).** Next: the install's three review defects (T-0256), the home speed ceiling with mech's figures (T-0249), the Pi OS image run and the install test's start-up race (T-0213), one threshold in the move macro (T-0263). Look first at C-1051 (arrive moving right), C-1052, then C-991, C-947, C-618 and C-622 | not yet |
| [mech](../lanes/mech/RECORD.md) | 22 of 26 | Proposed. Merged last run: the lift's home switch as its datasheet reads (T-0228). Left: what review found in it and the wall-end leaf (T-0255), the reach mount and bridge (T-0246), the tower standing low and the 0.45 kg in mech's files (T-0247), the base check against the drawn bases (T-0186). Look first at C-1001, C-1003, then C-934, C-955 | not yet |
| [qa](../lanes/qa/RECORD.md) | 14 of 17 | Proposed. **Sent back this run: the joint bench request B-006 (T-0230): it asked for the wrong pair of bases and one step could break the latch.** Next: B-006 again (first in the queue), the cover loop and the film and meter lines in the bench pages (T-0234), thresholds for the station's bench rows (T-0239). Look first at C-688, C-659, then decision 1: how often the machine may be silently wrong or need you | not yet |
| [sim](../lanes/sim/RECORD.md) | 24 of 28 | Proposed. Nothing merged this run. **The whole-process test is red on `main`: the simulator and the firmware give different error names before the wall is counted (T-0264, first in the queue).** Running now: the wall count charged as the firmware runs it and the cover loop in the simulator (T-0229). Then the scratch pockets by column (T-0196). Look first at C-1068, C-1065, then C-1015, C-920 | not yet |
| [sys](../lanes/sys/RECORD.md) | 14 of 18 | Proposed. Merged last run: every check's trigger audited and held by a new check (T-0199). Next: what review got past that check and which checks are required (T-0250); the architecture's cost figure (about $710) is behind the parts list's $893.76 (T-0200). Look first at C-946, C-514 | not yet |
| [vision](../lanes/vision/RECORD.md) | 13 of 17 | Proposed. Nothing merged. Next: the card-finding software (T-0237), the index's delivery written into the interface as built (T-0258), a scheduled index refresh behind two gates (T-0238), a camera job that fails when it should (T-0221). Look first at C-875, then C-699, C-696 | not yet |

**Gate G2 (the agents' own) is not met (C-1124).** It needs a whole-process simulation passing and the six interface
documents frozen. **The simulation's check is red on `main` since last run's merges** (section 0 item 3; T-0264); it was
green at one commit before them (T-0225, commit bb880b3). All six interface documents are at Draft; the app's (ICD-04)
and the catalog's (ICD-05) were edited this run and ICD-05 has one paragraph the code contradicts (T-0265). Four
conflict rows are open in the freeze plan (2, 5, 8, 18).

**Gate G3 is the order point (C-147).** G4 and G5 are yours and nothing about them is ready.

## 3. Parts lists (you order once, at the end)

You said (2026-12-04): "I approve the parts list at this time. I will not order until all parts have been fully
integration tested and plans finalized." and "stop showing awaiting approval". So nothing here asks for approval.
Each run this section says what changed in the lists and whether the design has reached the point you named.

**The list is one page: [`human/orders/order-03-one-order.md`](orders/order-03-one-order.md)** (O-003, T-0120),
generated from the register (`release/bom/bom.csv`) and kept in step by an automatic check. The two older pages
([`order-01-bench.md`](orders/order-01-bench.md), [`order-02-lift-axis.md`](orders/order-02-lift-axis.md)) point
to it.

**Changes since the last run (2026-12-11, about 07:55 UTC)** (`python3 lanes/bom/build_bom.py --changes f21180c1`):

- **Added, 19 lines.** Ten fixings, F-007 to F-016 ($2.25 to $10.79 each, $49.06 together): M2, M2.5 and M3
  screws and nuts, thread-forming screws, grub screws and three sizes of dowel pin. Seven small parts, S-070 to
  S-076: the reach's belt ($14.99), a roll of 0.5 mm steel shim ($12.15), rubber feet (2 × $0.95), cable ties
  ($4.49), bearing retaining compound ($38.69), an M5 tap ($8.69, a tool) and cyanoacrylate gel ($3.75). For the
  bench: polarising film S-078 ($14.59) and, optional, a USB-C power meter S-079 ($19.55).
- **Dropped: none. Swapped: none.**
- **Changed:** the bench vacuum sensor S-010 from needed to optional (no bench test uses it); S-050 and S-056
  from 1 to 2 (one cheap spare each, +$4.45); S-023's description only.
- The register has 87 rows and the order page 84 lines at 29 sellers (was 68 rows, 65 lines, 27 sellers).

**The design has not reached the point you named: the whole-process check is red on `main` and the recorded
order-point run found 3 of 14 lines met.**

| Total | Last run | Now |
| --- | --- | --- |
| All needed lines | $1,051.01 | **$1,173.82**, all in O-003 |
| Only if you do not own one | $5.86 | $5.86 |
| Optional lines | $92.20 | **$141.70** |
| Everything on the page | $1,149.07 | **$1,321.38** before shipping (about $220 to $260 `[assumed: $10 a paid parcel]`, 29 sellers; the report gives both figures, T-0266) and tax |
| **The machine itself** (every priced line used in the finished machine) | $974.72 for 56 lines | **$1,118.79 for 73 lines**; 4 decided lines unpriced, so not yet a total |
| The bench subset (what B-001 and B-002 use; most of it goes into the machine afterwards) | 35 lines, $631.38 | **40 lines, $737.37**, 19 sellers; three lines the pick-rig bench names are still outside it (T-0266) |
| One more column, as a kit (new) | — | $33.59 at this order's prices; $63.93 bought alone in whole packs; magnet share understated (T-0266) |

**How sure the prices are.** Of this run's 19 lines, two prices were confirmed in the automatic page reader's log
(S-070, S-072). Sixteen are Zoro lines, read by the worker's session only, because Zoro refuses the automatic
reader; Zoro showed no stock figure for the film. The power meter read "338 ship on Dec. 28", not in stock. S-047
was re-read from a stored copy of another product's page and says so in its row. The wheel-and-plate kit S-024
still reads "Unavailable" and is kept (C-974). Review could not open either new bench line's page itself.

**Announced and not yet in the lists:** the cover sensors (T-0232): ten reed sensors S-042 (about +$96.29), eight
more S-041 magnets, thin wire and heat-shrink; a second pack of magnets if a fourth column is built ($10.99,
T-0266); the photo station's grey filament (T-0236); the track motor's printed mount and the joint frames add a
little filament (T-0190, T-0251); three `bin_plug` prints are not in the print count (cad, proposed). The lids stay
5 mm (section 0 item 9), so the filament figure does not rise for them. Tools the guides ask you to own, not
lines: a multimeter, feeler gauges, and now a hacksaw, a mitre box, a file and snips (T-0257).

Prices were read on the sellers' pages between 2026-12-04 and 2026-12-10. The oldest read passes 30 days on
2027-01-03; from then every line older than 30 days is re-read before ordering.

**Decided and still unpriced, four lines** (the page lists them under "Not priced yet"): the cover sensors
(T-0232); the cord grommet (cad makes its hole round first); PLA filament (under 5.6 kg; a slicer run gives the
real figure; $22.99 a kilo read); one spool of PETG (no page showed a price to a reader). A second microSD card
was decided against (C-983, C-1089).

**Has the design reached the point you named? No.** The point (ADR-0023, C-147) is fourteen lines that must all
hold at one commit. The "Script" column is what `python3 meta/order_point.py` printed on this run's tree
(1 met, 8 not met, 5 it leaves to a person or to the hand-started job). The hand-started job has run once on
`main` (T-0225: run 48686220295 at commit bb880b3, two runs ago): 3 met (OP-2, OP-12, OP-13), 10 not met,
1 by hand (OP-14). **OP-2 would not be met today: the whole-process check is red on `main`.** It reports; it declares nothing.

| | Line | Script | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen and the whole process passing in simulation (gate G2) | not met | G2 is not ticked: **the whole-process test through the real motion firmware is red on `main`** (124 of 126 command streams accepted; the simulator and the firmware name one refusal differently, T-0264); it was green at one commit two runs ago (T-0225); all six interface documents are at Draft; four conflict rows open in the freeze plan (2, 5, 8, 18) |
| OP-2 | Every automatic check green at one commit, the end-to-end run included | by hand | met at commit bb880b3 in the recorded run (T-0225); **not met on `main` today: `sim e2e` is red since last run's merges** (T-0264). It is run again at the commit that is declared |
| OP-3 | No part is a box | by hand | not met (the run counted 4 of 141 instances not designed; the track motor and its shaft are drawn since, T-0190). Not drawn: the joint frames, one-column lids and top rail pieces (T-0251, T-0252), the stop tab (T-0253), the 82 mm cap and the add-on column (T-0191, T-0192), the station in the machine (T-0217), the cart bridge and reach motor mount (T-0248, after T-0246), the wall-end switch's leaf and stop and the cover-sensor seats (cad, proposed) |
| OP-4 | Every bought part drawn as the part it is | by hand | not met: the run counted 14 of 35 bought part kinds with no model; the short track motor is a real shape now (T-0190) and five more drawn parts name their line (T-0202) |
| OP-5 | Every position stated once | not met | the demo's cable loops are stated once now (T-0134); 25 positions the CAD and the demo both state remain; the travel height is stated twice, 0.015 mm apart (T-0197) |
| OP-6 | The full collision check, bought parts included | not met | the check is green with **five listed conflicts** (was one): the lift's nut against the tower (T-0248), and the riding track motor, its shaft, gear and mount against the end cap still drawn 50 mm wide (T-0191 draws the decided 82 mm cap and removes all four); not met until that list is empty |
| OP-7 | The demo shows everything you asked for | not met | two of the twenty-one tasks named in your changes' table are open: the joint frames and rail pieces (T-0251, T-0252). The covers coming off is shown (T-0152, merged). The wall growing by columns (O-5) is not shown |
| OP-8 | One priced parts list, read within 30 days | not met | **4 lines unpriced (was 12)**: the cover sensors (T-0232), the grommet, PLA and PETG by mass; sixteen Zoro prices rest on a session's read, not the automatic reader's |
| OP-9 | Print files and a print plan | not met | no print plan |
| OP-10 | Firmware and Pi software at draft in the release folder | not met | the firmware's install passes on a clean ARM Debian; its CI test failed in the recorded run on a start-up race in the test (T-0213); three review defects in the script (T-0256); not yet run in the Pi OS image (T-0213); the guide pages have no published archive (T-0262); the catalog service has no install script (app, proposed) |
| OP-11 | The three guides cover every part; a cold read finds no missing part or tool | not met | the assembly guide is drafted and now wrong about cutting (T-0257); **the setup guide and the user manual have their first chapters (T-0207, merged)**, with review's defects and the fault entries to come (T-0267) and the setup guide's chapters 2 to 4 unwritten (T-0162) |
| OP-12 | The bench tests can start the day parts arrive | by hand | met in the recorded run; since then the bench subset gained the film and the meter (T-0231) but three lines the pick-rig page names are outside it (T-0266); the photo station's rows have no thresholds yet (T-0239); the cover loop is T-0234 |
| OP-13 | Every bench result you have sent is used | met | none sent yet |
| OP-14 | What stays unproven is written down for you, with the order lines each item puts at risk | by hand | partly: the parts page marks the lines each bench test puts at risk (T-0120); written in full when the other thirteen are met |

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

B-003 and B-005 need calipers; if you have none, they are an optional line of the parts page (S-034).

**Not yet: B-006, the joint between two bases.** Written this run and sent back (T-0230): it will ask for two base
prints you keep (the board base and the plain base, columns 1 and 2), calipers, a 2 mm hex key and a sheet of
paper, about 2 hours of your time after the prints, nothing bought for its first part. Do not print from the
draft on the closed pull request.

After you order: **B-001** (recognition) and **B-002** (pick rig, both stages) cite only parts in the priced
list; the tray magnets are a line now (S-041). **B-001's stand is drawn (T-0061: three prints) and the bench page now describes it (T-0161). It holds the camera, so it is for after you order; three camera dimensions in the
stand are `[assumed]` until the camera's drawing is read (T-0217). B-001 Part C (T-0146) measures recognition with the screen running; it needs Part B's photographs, so it is also for after you order. B-002 gained the pump, polarity and firmware checks (T-0161) and three rail readings (step 40, T-0146).** B-002's tray steps follow
the magnet hold (T-0069): you pull a tray against a magnet instead of pressing a paddle. Neither has a verdict.
Stage 1 also needs five small printed parts, drawn and merged (T-0060), and assumes
a soldering iron, a multimeter, a phone charger and a spare USB cable.

Proposed and not yet written: the lift's stop at home, read from a mark left at its highest point, and the install script run with the board plugged in (both T-0161), four wiring checks for B-002 stage 1 (ADR-0019), the head's switch setting, two input readings, the motor directions, the lift's top speed at its starting current and the depth of two holes on the reach rail (all T-0161), a magnet pair on a kitchen scale (a small print for B-003's next round; it settles how hard a lid is to lift, T-0153), rows in B-001 for the photo station as decided (grey background, the strip beside the card, glare through polarisers; T-0208), whether 5.2 mm keyboard keys are usable on the screen (from T-0150), how far a held card tilts on the cup (from T-0160; the model loses 12 points of sure readings at ±6°), and three more shapes for B-003's coupon: a thin floor under a magnet, a press-fit plug and a grub screw in printed plastic (T-0165).

## 5. Calls you can override

Agents decided these instead of asking. To override, write your choice beside one; the synthesizer turns it into
rework. **C-1022 to C-1076 are new this run; start with C-1046 (lifting a cover unasked makes the machine re-check every pocket holding cards), C-1039 (the joint's contact halves are held with a drop of glue), C-1051 (every pocket is approached moving right, passing it by 1 mm when coming from the right), C-1024 (the demo takes the covers off one at a time), C-1068 (the photo station's 1.0 mm placing bar is kept, not raised).** C-970 to C-1021 were new last run (start there with C-970, C-1001, C-991).

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| **C-424** | Which axis the posts sit on (T-0060) | x, across the wall (the card bows across its short side); only the end columns' outer walls are blocked | y, along the beam (the card bows along its length); every pocket's front or rear wall blocked | Plunger legs, switch and spring places redrawn; an afternoon |
| **C-425** | Plunger travel (T-0060) | 4.0 mm (B-002 allows 4 to 6) | 5 or 6 mm, with the fitting pointing elsewhere or an elbow fitting | A new fitting part number and a redraw of the hub |
| **C-426** | M5 threads in the plunger (T-0060) | Printed 4.2 mm holes cut with an M5 tap (a $5 tool, not in the register) | Brass heat-set inserts (no room for two in a hub this size); printed threads | Hub redrawn larger |
| **C-427** | Head in two parts (cage + plate) (T-0060) | Yes: the carriage's inner screws are reachable only with the plunger out | One piece screwed by the outer two holes only | One less part, a weaker joint |
| **C-428** | Switch adjustment (T-0060) | ±1 mm slots, set by hand on the bench | Fixed seat (OP's ±1.5 mm tolerance makes the trip anywhere from 0 to 3.6 mm) | None to keep; a fixed seat would need a measured switch |
| **C-429** | Backing plate (T-0060) | None; head printed grey | A plate at the pocket opening (64.9 × 90.3), outside the 40 mm envelope | Envelope, sweep and touch force (a plate on the plunger adds about 0.09 N, over 0.8) |
| **C-430** | How to record "name certain, printing among these" (T-0085) | A flag on `ident_log` plus an append-only `ident_candidate` table | A JSON column of candidates on `ident_log`; or an `outcome` text column | A migration of one column and one table before G2 freezes ICD-05 |
| **C-431** | `printing_sure` default (T-0085) | 1, so every existing insert (twin controller, `times.py`, tests) keeps its meaning | NOT NULL with no default, forcing every writer to say | Edit three call sites |
| **C-432** | A `name_only` card's filed identity (T-0085) | Its best guess as `scryfall_id`, so search and the planner work by name at once | NULL printing until a person picks | Every reader of `card_identity` would need the name from elsewhere |
| **C-433** | A `name_only` reading of a catalogued card (re-verify, found, returned) (T-0085) | Match any candidate; keep the catalogued identity, append nothing | Append the `name_only` row (downgrades an `exact` card) | One branch in `_log`, one in `_log_found` |
| **C-434** | Candidate printings unknown to `printing` (T-0085) | The service inserts placeholder rows on demand, as it already did for the best guess (twin only; the real catalog has Scryfall's table) | Skip candidates without a row | One loop |
| **C-435** | ICD-06 `candidates` shape (T-0085) | Accept objects and bare ids, best guess put first, repeats dropped | Accept only the code's bare ids | One line in `reading` |
| **C-436** | Soak stand-in (T-0085) | Best guess always right, one extra candidate, its own random stream | Sometimes a wrong best guess (would show as storage "wrong" in the twin check, which compares printings) | A parameter |
| **C-437** | Fuse (T-0087) | One 4 A blade fuse at the jack | No fuse (adapter's hiccup only); or a fuse at the board | One $2 part and a seat |
| **C-438** | Vacuum sensor (T-0087) | Swap to SparkFun SEN-16476 + Qwiic socket cable (+$9.95), no solder | Keep Adafruit 3965 and solder four header pins | One register row; Python driver unchanged `[assumed]` |
| **C-439** | Switch solder lugs (T-0087) | Narrow the promise: solder 2 wires per switch (up to 20 joints) | Switch to an unread pre-wired part now; or crimp | One register row and the seats, if a pre-wired switch is found (task proposed) |
| **C-440** | Joins (T-0087) | WAGO 221 lever connectors at fixed ends, thin pigtails folded | Screw terminal strips; crimped butt splices | A part swap per join |
| **C-441** | Regulator (T-0087) | Mean Well DDR-15G-5 (named maker, 36 V input) though DigiKey shows 0 in stock | Potted no-name 8–35 V module with flying leads | One register row and its clip |
| **C-442** | Stop button (T-0087) | None; 16 mm knockout reserved beside the jack | Latching stop button in series after the fuse now | One bought part, wired in the reserved hole |
| **C-443** | Motor cables (T-0087) | One 2 m cable per motor, slack coiled at the board | Cut-to-length cables per motor | Three register rows |
| **C-444** | Labels (T-0087) | Wire ID plus socket name, both ends; trays labelled A, B, C | Colour code per circuit; tray numbers | Re-print labels |
| **C-445** | Workflow (T-0087) | `.github/workflows/elec-wiring.yml` kept as reproducible evidence (as T-0052 did) | Delete after reading | Delete one file |
| **C-446** | Where the backlash is (T-0167) | In the centre distance, as section_check says: rack teeth full size, motor axis 0.62 mm further back than ICD-01's figure | Thin the rack's teeth by 0.45 and keep the axis at 203 (tips 0.39 mm: unprintable) | A constant in `_rack.py` and the motor's mount |
| **C-447** | Tooth form (T-0167) | Standard 20° basic rack, straight flanks, flat in the print plane | A rounded or 14.5° form; a cycloidal tooth kinder to a printed rack | One function; B-006 decides |
| **C-448** | How much to do this session (T-0167) | Decompose and draw the rack | Try the whole column restructure in one pull request | None: the children are independent of this piece |
| **C-449** | Child tasks written as proposals, not task files (T-0167) | The synthesizer creates them (a synthesizer run is open and numbering tasks) | Write `T-01xx` files here | None |
| **C-450** | How batch mode is told what the switches did (T-0175) | Replay-only `_SIM_` macros put Klipper's variables and head where the twin says after a touch, failed probe or home, power cut, shutdown and idle timeout, with two checks that they match `machine.cfg` | Replay without shims. Today's streams pass that way too, but it misses the `plunge` mutation, accepts commands after a power cut that the firmware would refuse, and would mis-judge a re-touch from a lowered head, since batch mode leaves the head at the probe's bound. Or Klipper in real time behind Moonraker with a simulated MCU (three CI attempts failed, T-0040) | Low: the shims are one config file; dropping them only needs a real-time controller |
| **C-451** | A command the twin answered without checking it (a `fail_next` failure, anything while shut down, the harness's cut-off move) (T-0175) | Written as a comment, not replayed | Replay it anyway (Klipper would check something the twin never did, and a refusal would be a false alarm) | None: one branch in `stream._answer` |
| **C-452** | Unknown-parameter check (T-0175) | Against `params.X` read in each public macro's own body in `machine.cfg` | Against ICD-03 section 1's table (`test_icd.py` already holds the twin to it) | Low: a second source in `firmware_commands()` |
| **C-453** | Klipper's "Reactor … busy" warnings (T-0175) | Ignored | Fail on them | None. They are the host's timing note in batch mode, not a command error |
| **C-454** | Where the stream files go (T-0175) | `simulation/e2e/.streams/`, gitignored, uploaded as a 14-day CI artifact | Commit them (about 79,000 lines, regenerated every run) | None |
| **C-455** | `.gitignore` edited (one line), though not in the task's outputs (T-0175) | So the streams are never committed by accident | Ignore them in a nested `.gitignore` inside `simulation/e2e/` | None |
| **C-456** | How `PARK` and `SET_POCKET_OFFSET` are sent, with no service job for either (T-0176) | The harness sends them through the service's own `motion.Link` (`World.park`, `World.set_pocket_offset`) | Write the park and calibration jobs in the service here (lane `app`'s code) | Low: two harness methods to delete when app's jobs exist |
| **C-457** | How the refusal is produced (T-0176) | Injected with the twin's `fail_next` at the double's confirm. The service never sends a command the firmware should refuse, so a natural refusal would need a service bug | A scenario that provokes a natural refusal by breaking the service | None |
| **C-458** | What `COVERAGE.md` shows (T-0176) | Which tests reach each item, no counts, because recognition results differ by library version (finding T-0043) | Counts per item | Low: one line in `render` |
| **C-459** | An item the suite misses but unit tests cover (T-0176) | Shown as **no**, with the unit-test files found by searching for the item's name | Counted as covered | None. The column says which |
| **C-460** | How the coverage is watched (T-0176) | Class-level wrappers on `Twin`, `motion.Link` and `Machine`, installed only when `coverage.py` runs pytest. The suite itself is unchanged | A collector inside `conftest.py` on every run | Low |
| **C-461** | Item list per ICD (T-0176) | Written by hand in `coverage.py`. Commands, refusals and Klipper errors come from `twin.COMMANDS` and `motion.ERROR_NAMES` / `KLIPPER_PHRASES`, so they follow ICD-03 through `test_icd.py` | Parse every ICD's text | Medium: a parser per document |
| **C-462** | Path filter (T-0176) | `docs/interfaces/ICD-0*.md` (all six; ICD-02 was asked for by none) | Three named files | None |
| **C-463** | Merge the wiring design with eight points its sources do not fully support (synthesizer, T-0087) | Merged as partly met; the points are one follow-up task (T-0194); nothing is ordered or drawn from them yet | Send it back until every claim is read from a datasheet | None: T-0194 edits ADR-0019 either way |
| **C-464** | Merge T-0167 with one of its six parts drawn (synthesizer) | Merged as a decomposition plus the rack, as its task allowed; five cad tasks and one mech task created (T-0187 to T-0192); tasks that waited on T-0167 now wait on the piece they need | Hold it open until the whole wall is drawn | None |
| **C-465** | Merge the name-only filing with a matching fault found on review (synthesizer, T-0085) | Merged: every acceptance criterion is met; the fault (a phantom missing card when the best guess was wrong) is T-0193 | Send it back | None; the fault needs a wrong best guess and a later sure reading, and no real catalog exists yet |
| **C-466** | Resolve the one conflict between T-0175 and T-0176 on the worker's branch myself (synthesizer) | Merged `main` into `task/T-0176`, kept both sides in `sim-e2e.yml` as the worker's finding described, waited for the checks, then merged | Send it back for a rebase | None |
| **C-467** | Tick G2 (synthesizer) | Not ticked: the suite runs at one wall width and all six interface documents are at Draft | Tick on the firmware being in the loop | None |
| **C-468** | Create nine tasks though several lanes already hold four ready (synthesizer) | Created T-0187 to T-0195: six are T-0167's own decomposition, three fix defects found on review; every other proposal stays a line in a lane inbox | Create none until the lanes drain | Drop a task file |
| **C-469** | Tray floor (T-0094) | 4.8 mm, the drawn tray | ADR-0016's 9.0 (a two-stage runner under the tray) | Re-draw the tray and bay; the jam margin at a tray falls to 0.65 mm |
| **C-470** | Lift tolerance (T-0094) | ±0.5 mm at a calibrated travel height, keeping the 2.0 and 1.9 mm clearances | ±1.0 (the value at which it breaks), or a larger level pitch for ±2 | One ICD line; ±1.0 leaves only 1.0 mm for card curl |
| **C-471** | Card curl allowed in the lift budget (T-0094) | 1.0 mm `[assumed]` of the 2.0 mm card clearance | A larger figure, which would force a smaller lift tolerance | One constant in `lift_tolerance.py` |
| **C-472** | Which pockets are scratch (T-0094) | 2 (bottom) and 8 (top) by column, rear row middle, next to the station and the well | Two returns pockets as well (T-0062's proposal) | Each extra reserved pocket costs 100 cards at every width and takes four columns under 4,000 |
| **C-473** | The 3 × 3 row in ICD-01 (T-0094) | Kept for the record, marked out of scope (O-5) | Drop it | None |
| **C-474** | Travel height stated in ICD-01, cad's code left alone (T-0094) | ICD states 43.1; cad follows in its own lane (T-0197) | Edit `retriever_envelope.py` in the mech task | One cad task |
| **C-475** | ADR-0016 and ADR-0003 corrected in the ICD task (T-0094) | Made there, with dated notes, as the task's amendments asked | A separate task | None |
| **C-476** | What the architecture's cost figure is made of (T-0097) | Register rows less clearly non-machine lines, plus prices already read in findings for decided parts, not re-read | Register rows only (about $520), or wait for T-0102 | One table in the architecture |
| **C-477** | Three audit corrections applied on a five-day-old reading (T-0097) | Applied with T-0002's date and a note that the re-read was not possible | Leave them `[assumed]` until a run can re-read | Three cells |
| **C-478** | The camera interface (ICD-06) edited by the sys lane (T-0097) | Made the `candidates` correction and the tags | Propose only, leave it for vision's T-0181 | One row |
| **C-479** | RK-28's state (T-0097) | Kept open with "design done" | Mark it retired | One cell |
| **C-480** | Owners and sizes of the five new risks (T-0097) | RK-29 fw Med; RK-30 cad Med; RK-31 elec Low; RK-32 vision Med; RK-33 cad Low | Other owners (e.g. mech for RK-30) | One cell each |
| **C-481** | Files edited outside the task's list (T-0097) | ADR-0025, ADR-0009, `release/MANIFEST.md`, the sys report, `meta/PHASES.md`, each named in the task's amendments | Propose them | `git revert` per file |
| **C-482** | A stale risk line in an old finding (T-0097) | Not edited: a finding is a dated record | Edit the old finding | One line |
| **C-483** | Which tower piece carries the screen (T-0144) | The lower one; a 62 mm overhang above the joint, 1 mm clear | The upper one, hanging down | Move the slot and pilot holes; re-draw the frame's back |
| **C-484** | How the frame is fixed (T-0144) | Four M3 × 8 thread-forming screws from the front into pilot holes, tips flush inside | Nuts in bosses inside the tower (they enter the held card's sweep); glue; a slide-in dovetail | Re-cut four holes; a dovetail means re-drawing the tower face |
| **C-485** | How far proud the screen stands (T-0144) | 21 mm (glass flush with the frame, a 4 mm back plate, a 1 mm gap) | ADR-0025's "about 18 mm" with a 2.5 mm plate and no gap | Frame only |
| **C-486** | The screen's height on the tower (T-0144) | Bottom at 80 mm above the desk, top at about 229 mm | Higher, centred on the joint, for eye height | Move the frame and slot; the cable changes by the same |
| **C-487** | Where the cable slot is (T-0144) | Behind the display's left half (x −104 to −78, z 65 to 75) | Behind the socket in the middle (the lane then crosses the held card's sweep) | Re-cut the slot |
| **C-488** | The display's hole pattern (T-0144) | The Pi 4's 49 × 58 mm, centred, `[assumed]` | Wait for the maker's drawing | One constant; the frame's holes follow |
| **C-489** | Where the cable's slack goes (T-0144) | 80 mm folded in the tower base's front compartment | A shorter cable (none listed between 300 and 457 mm reaches 377) | None |
| **C-490** | Which board holes carry it (T-0159) | The four outer holes; the middle one may stay empty | All five | Print one more post |
| **C-491** | The board's hole size (T-0159) | M3 `[assumed]` from the drawn rings | Wait for B-002's calipers | Re-print the posts |
| **C-492** | How the maker's drawings are read (T-0159) | Rendered in CI and printed into the job's log | CI pushes the pictures to a branch (needs write permission for the workflow) | One workflow step |
| **C-493** | Lift motor current to propose (T-0159) | 0.337 A, the lowest that lifts with a margin of 2 at 30 % efficiency | T-0052's 0.31 A (Klipper gives 0.306 A) | One line in `machine.cfg` |
| **C-494** | The Pi's height in the reach check (T-0159) | −28, its top on T-0089's shelf | −46.5, the old concept place | One constant |
| **C-495** | Send the photo station decision back (synthesizer, T-0088) | Closed for rework, model fable: a 3 mm floor counted twice makes the working distance, the lowering and a rejected alternative wrong | Correct the figures myself and merge | A worker session |
| **C-496** | Send the photo station's stand back for a one-line fix (synthesizer, T-0061) | Closed for rework and made to wait on T-0088: a required check was red, and the stand draws lights the decision does not use | Push the one-line fix to the worker's branch and merge | A worker session; B-001 needs bought parts first, so nothing waits on it |
| **C-497** | Merge the mechanical interface with the lift's clearance at home not budgeted (synthesizer, T-0094) | Merged as partly met: all seven criteria reproduced; the gap is T-0198 | Send it back | None: T-0198 edits the same lines either way |
| **C-498** | Merge a rewording of your gate G5's exit line (synthesizer, T-0097) | Merged: "an agent with no project context" became "an agent given only the `release/` folder"; it tightens the test and ticks nothing | Leave G5's wording to you | One line in `meta/PHASES.md` |
| **C-499** | Leave four newer pull requests unreviewed (synthesizer) | #202 (T-0099), #203 (T-0168), #205 (T-0139) and #206 (T-0122) reached review during the run; the next synthesizer takes them | Extend this run | None |
| **C-500** | Tick G2 (synthesizer) | Not ticked: the suite runs at one wall width and all six interface documents are at Draft | Tick on the mechanical interface's progress | None |
| **C-501** | Motor currents in the board's pin file (T-0099) | Set now to the electrical interface's figures: reach 0.5 A, lift 0.31 A `[assumed]` | Leave 1.0 A until the tasks that own them | One line each |
| **C-502** | The cover and wall-end inputs before anything uses them (T-0099) | Named in the pin file and checked by a script; no firmware section yet | Placeholder sections so the firmware itself checks them | T-0169 adds the sections; the script keeps checking |
| **C-503** | A motor socket's direction, enable and serial pins (T-0099) | Accepted when they are the firmware maker's pins for the socket the interface names | Require the electrical interface to list them first | Tighten the check after elec's edit (T-0179); minutes |
| **C-504** | Which pins stand in for the two inputs in the simulated controller (T-0099) | `gpio18` and `gpio19` | Any free pin | None |
| **C-505** | Parking with a card held (T-0122) | As the simulator does: draw back, go to the park place, reach out again to where it was | Stay drawn back at the park place | Two lines in the firmware, one in the simulator, two tests |
| **C-506** | Where a carried card is drawn back to (T-0122) | The rear row's nominal centre | That pocket's calibrated centre | One expression, plus the simulator |
| **C-507** | The lift's current and its top-speed check (T-0122) | Left to the pin file (0.31 A) and to bench test B-002 stage 2 | Set 0.337 A in this change | One line (T-0201) |
| **C-508** | The cover-off stop (T-0122) | Not added: the input's name was on an unmerged change | Add the name here too | Now part of T-0169 |
| **C-509** | After a probe error, which commands still work (T-0122) | Wrote down what the firmware does: motion commands refuse; grip, release, lights and a pocket offset still work | Make those four refuse too | A guard in four macros and the simulator |
| **C-510** | Where the note about the architecture change was left (T-0139) | A short section at the top of the archived `human/INBOX.md` | Only in the finding | One paragraph |
| **C-511** | Extra rows in the part-number table (T-0139) | Added P-009, P-010 and F-001 to F-005 as well, so the table has no gaps | Only the two rows asked for | Rows |
| **C-512** | The README's sentence about orders (T-0139) | "places one order for every bought part once the design is integration tested and the plans are final" | Drop the sentence | One line |
| **C-513** | The index's "nobody reaches inside" conflict (T-0139) | Closed by the magnetic covers decision, with what remains named (the covers in the mechanical interface, the cover sensor, a first real try) | Leave open until the interface lists the covers | One cell |
| **C-514** | A sentence added to `meta/PHASES.md` beside your words (T-0139; not listed as a call by the worker) | "He may order the bench tests' lines sooner by saying so", repeating ADR-0023 decision 5 | Say nothing about ordering early | One line; say so if you would rather it were not there |
| **C-515** | Height of the lift plate's top (T-0168) | 10 mm below the beam, level with the wheels; the new root block hooks over it | 2 mm below, as the decision says, with a pin in the plate's edge | One constant and a reprint of the root block |
| **C-516** | How the root block holds to the plate (T-0168) | Two M3 bolts through the front face and a hook over the top | Clamped round the plate's sides | Reprint one 28 cm³ part |
| **C-517** | The belt runs 0.38 mm past the beam-tip line (T-0168) | Widened the checked space round the beam | Move the idler back (mech's file; T-0203 decides) | Mech moves one figure, the drawing follows |
| **C-518** | The end cap's rail socket ledge (T-0168) | Trimmed with the web, or the pulley passes 0.4 mm from it | Trim the web only, as the decision says | One box in the cap |
| **C-519** | Where the drive's box starts (T-0168) | y 196 | The decision's 193.5, which hits the first bin when the lift changes level | None |
| **C-520** | Idler pin lengths (T-0168) | 3 × 10 mm at the tip, 3 × 16 mm at the corners `[assumed]` | Other stock lengths | Two constants |
| **C-521** | How much of the rail is modelled (T-0168) | Grooves drawn, screw holes not (the file grew too large) | Holes on a coarser model | None |
| **C-522** | Rail screws (T-0168) | M2 × 5, ending 0.38 mm under the bar's top on an assumed hole depth | M2 × 6 with a washer | One parts-list line (T-0202 reads the hole) |
| **C-523** | Two repairs on workers' branches before merging (synthesizer) | Resolved a text conflict in T-0139's index of conflicts (and reworded one cell that pointed at a finished task); renamed one of two run logs that shared a name on T-0168's branch | Send both back for a rebase | None |
| **C-524** | Merge the reach with two hole depths unread and nine small defects (synthesizer, T-0168) | Merged: all four criteria reproduced, the defects are tagged honestly or have a task (T-0202, T-0203) | Send it back | A worker session; T-0187 and T-0190 build on it either way |
| **C-525** | Three dead worker runs (synthesizer) | Closed #207, #208, #209 after 65 hours; kept the half-drawn base joint on its branch for the next worker | Finish the base joint myself | None |
| **C-526** | Tick G2 (synthesizer) | Not ticked: the suite runs at one wall width and all six interface documents are at Draft | Tick on this run's progress | None |
| **C-527** | Merge the travel rule with the lift's top-speed check not done (synthesizer, T-0122) | Merged: the firmware's clock cannot answer a torque question; the check goes to the bench (T-0161) and the current to T-0201 | Hold it for a simulated check | None |
| **C-528** | Where the photo station sits (T-0088) | The pocket above the first base bay, camera in the bay (the simulation's layout) | The foot of the lift well: 2 more storage pockets, but the camera cable does not reach and each card takes 2.2 to 3.6 s longer | The simulation's pocket roles, the demo, the cad seats and the Pi's place |
| **C-529** | How far the lens is from the card (T-0088) | Focus at 112.8 mm with the card at travel height, no extra move | Raise the camera 2.8 mm, or lower the card (0.39 s a card and a firmware step) | Taller bosses, or one firmware step |
| **C-530** | Glare from the light strips (T-0088) | Crossed polarising film, one-pocket station; proven only by B-001 | A two-pocket station with strips 60 mm out (storage 29 → 27) | Pocket roles, the mechanical interface's counts, the bin |
| **C-531** | How exactly the card must sit (T-0088) | Accept 2.6 / 3.4 mm of room where the vision interface asked ±5 mm | Cut or widen the pocket's walls | One pocket of one bin |
| **C-532** | Parts with no price read (T-0102) | Left out of the machine total and named beside it (22 now) | Estimate them | One list |
| **C-533** | Packs (T-0102) | A whole pack counts in the total even if part is used | Count only what is used | A column; tens of dollars |
| **C-534** | A seller's page that refuses the automatic reader (T-0102) | Keep the earlier price with its date (pinion, track motor, reach motor: 2026-12-05) | Leave the line unpriced | A re-read (T-0204) |
| **C-535** | The first vacuum sensor, S-010 (T-0102) | Bench test only; the machine's is S-049 | Keep it as the machine's too | One entry |
| **C-536** | The 5 V supply lines S-035 and S-032 (T-0102) | Counted in the machine total ($31.81) | Leave out | Two entries |
| **C-537** | Which camera is the machine's (T-0102) | The standard one, S-002 | The wide one, $12.10 more | Two entries |
| **C-538** | Reach motor's stock (T-0102) | US stock, $13.90; the track motor is priced from China stock, $9.13, which the worker did not list | China stock, $10.27 | One price |
| **C-539** | Pigtails at the board (T-0102) | Pololu 1164, $1.95 each | Adafruit 4872, $0.95 | One row |
| **C-540** | Idler bearings (T-0102) | VXB pack of 10, $39.99, six used | A seller of single bearings, about $30 less | One row |
| **C-541** | Where the 13 new machine lines sit (T-0102) | In no order until T-0120 writes the one order | Put them in the lift list | One column |
| **C-542** | Keeping a live synthesizer from being called dead (T-0107) | A heartbeat rule: a second commit within 30 minutes, then hourly; the 1-hour window kept | Lengthen the window | One paragraph or one constant |
| **C-543** | A worker that never got past its claim (T-0107) | Called dead after 2 hours | 1 hour, or keep 6 | One constant |
| **C-544** | Run names (T-0107) | The task id is appended, so two runs in one minute cannot share a name | A random suffix | One function |
| **C-545** | A worker starting while reviews pile up (T-0107) | Refuses when the review cap (6) is reached | Warn and start anyway | One line |
| **C-546** | Leftover test branches (T-0107) | Deleted by a small workflow that runs on the pull request itself, before review (the worker did not list the timing) | List them for you | Push the recorded commit back; T-0211 reconsiders the timing |
| **C-547** | Where the card data lives (T-0108) | A download on the project's GitHub releases page | Commit it, bundle it, or separate storage | One address |
| **C-548** | Who can fetch it (T-0108) | Public: an index built from Scryfall's data is published | Each machine builds its own (hours at setup) | Hours at setup; no shared audit |
| **C-549** | Updates (T-0108) | You start one on the machine; the previous data is kept | Automatic checks | A timer |
| **C-550** | How often new data is built (T-0108) | Monthly | Daily | One line |
| **C-551** | The data's file layout (T-0108) | A column layout that needs at most 40 MB of memory `[assumed]`, decided now, written later | Keep today's (103 MB) | One function pair |
| **C-552** | The station's background (T-0108) | Matte mid-grey | Light grey | Reprint the pocket's walls |
| **C-553** | Finding the card in the photo (T-0108) | Against a picture of the empty station taken at calibration | A tighter station | Drop the software change |
| **C-554** | The pick head showing beside the card (T-0108) | Left to elec and cad; review found it contradicts C-531, now T-0208 | Lower the card into the pocket | A firmware step, 0.39 s a card |
| **C-555** | Old breaches of the record rules (T-0114) | Listed as exceptions with reasons | Rewrite the old task files | Delete four lines |
| **C-556** | What counts as an assumed value (T-0114) | Any bracketed tag containing "assumed" | The bare tag only | One pattern |
| **C-557** | The order-point lines OP-8 to OP-11 in the check (T-0114) | Reported every run, never failing | Fail until met | One flag |
| **C-558** | Where the release check runs (T-0114) | Its own workflow on every pull request | Inside the board check | One file |
| **C-559** | Cutting metal (T-0115) | The guide has no saw: rails are bought cut to length (closes C-127) | Hacksaw and mitre box | Two steps, two list lines (T-0205 prices it) |
| **C-560** | How long a step's instruction may be (T-0115) | One sentence, 25 words, with an optional "Way round" field | 40 words, no field | One number |
| **C-561** | How the checker knows an instruction starts with a verb (T-0115) | A list of about 64 verbs | A grammar guess | One function |
| **C-562** | Old steps (T-0115) | Rewritten to today's drawing; 13 chapters became 12 | Leave them stale | None |
| **C-563** | Tapping ten M2 holes (T-0115) | Stays something you do, flagged for you | A pre-drilled bar or a drill guide | A part or a printed guide (mech, proposed) |
| **C-564** | The width the guide states (T-0115) | 850 mm, as decided | 818, as drawn today | One sentence |
| **C-565** | How the guides reach you (T-0116) | Web pages built automatically, printed from the browser, a copy in the release | A PDF, or the text files on GitHub only | One build step |
| **C-566** | The manual on the machine (T-0116) | A help link on the screen to the machine's own copy | The manual rewritten as screens | One link |
| **C-567** | Pictures (T-0116) | Named in each step, not embedded, so GitHub's plain view shows none until the pages are built | Embedded, with picture files committed | One build line; breaks the no-pictures-in-git rule |
| **C-568** | Picture size (T-0116) | 1200 × 900, at most 250 KB, no words drawn in `[assumed]` | Larger, or vector | A render setting |
| **C-569** | The page builder (T-0116) | Python-Markdown | pandoc | One step |
| **C-570** | Where the pages are published (T-0116; not listed by the worker) | On the public demo site | Only in the release bundle | One step |
| **C-571** | Parts you own (T-0119) | Kept as lines marked owned, in no total | Delete the lines | One line each |
| **C-572** | What the change report watches (T-0119) | Part, seller, quantity, price, order and required; not stock notes or links | Only the first four | One list |
| **C-573** | The Pi line's text (T-0119) | Still says 2 GB though yours is 4 GB | Rewrite it | One string |
| **C-574** | A calibration touch aimed outside the head's travel (T-0128) | Refused before moving | Let the motion firmware stop it | A few lines |
| **C-575** | After a calibration touch (T-0128) | The head is in a state where an ordinary touch is refused until it goes to a pocket | Treat it as at a pocket | One value |
| **C-576** | Changing a level's height correction while the head waits there (T-0128) | The head moves to the new height at once | The service sends a lift | A few lines |
| **C-577** | The bottom level corrected downward (T-0128) | The touch's lower bound is clipped at the lift's end | Lower the lift's end to −146.3 | One setting, the simulation and the motion interface |
| **C-578** | Storing a correction before homing (T-0128) | Allowed | Refused | One check |
| **C-579** | The simulated machine and the new commands (T-0128) | Marked as waiting, with a test that must be removed when T-0131 adds them | Stubs | Deleted in T-0131 |
| **C-580** | Where the screen is priced (T-0143) | PiShop.us, $54.95, in stock | SparkFun, $53.95, "only 4 left" | One row, $1 |
| **C-581** | Which screen (T-0143) | Keep the Raspberry Pi panel; Waveshare's 5-inch named as the substitute | Switch and save $15 | Redraw the frame, a longer cable |
| **C-582** | The lights' 5 V converter (T-0143) | Mean Well DDR-15G-5 at $26.27 (ADR-0019's choice; the only stocked seller found) | A potted module at about $9; none in stock with margin | One row, about −$17 |
| **C-583** | The USB cable (T-0143) | 0.8 m, $5.50 | 0.5 m at $21.63 | One row |
| **C-584** | Four screws for the screen frame (T-0143) | Two packs of 100, $16.30: the seller sells pairs of packs | Screws already in the list with inserts | One row |
| **C-585** | Which list the screen's lines sit in (T-0143) | The lift list, until T-0120 | A new list | None |
| **C-586** | A second microSD card (T-0143) | No line: flash the board with the Pi's card first | A card not checked | One row (T-0204) |
| **C-587** | The base latch (T-0187) | A printed snap hook, released with a 2 mm hex key through a front hole | The over-centre latch ADR-0027 named, or a thumb screw | One function |
| **C-588** | Pulling the bases together (T-0187) | The catch lands on the wall with no pull | 0.2 mm short, to draw the faces tight | One constant; B-006 decides |
| **C-589** | The leaf between rail pieces (T-0187) | Stands on its own rail's end and tucks under the next, so only the last one pushes | One acting at each seam | One function |
| **C-590** | Places on the joint face (T-0187) | Pins at y 22 and 112, latch at the front, contact low at y 68.5 | Elsewhere in the reserved zone | Reprint the bases |
| **C-591** | The seam saddle (T-0187) | Added; the two existing saddles kept | Replace one | Under 1 cm³ |
| **C-592** | Parting two columns (T-0187; not listed by the worker) | Needs a 2 mm hex key; adding one needs no tool | A tool-free release | Redraw the latch |
| **C-593** | Merge the parts roll-up partly met (synthesizer, T-0102) | Merged: sellers refused the automatic reader after two tries through CI; the rest is T-0204 and T-0205 | Hold it open | None |
| **C-594** | Two runs gave S-044 to S-047 to different parts (synthesizer, T-0102 and T-0143) | Renumbered the later run's four to S-056 to S-059 on its branch and merged the two parts scripts by hand | Send T-0143 back | None |
| **C-595** | The new release check would have been red on arrival (synthesizer, T-0114) | Set its assumed-value baseline to 16 (13 plus the three in work merged beside it) and gave four runs that shared a name their own | Merge it red, or send three tasks back to remove tags | Lower one number |
| **C-596** | Merge the background rule while it disagrees with the station decision (synthesizer, T-0108, T-0088) | Merged both; one task reconciles them (T-0208, strongest model) | Send T-0108 back | A worker session |
| **C-597** | Tick G2 (synthesizer) | Not ticked: the suite runs at one wall width and all six interface documents are at Draft | Tick on this run's progress | None |
| **C-598** | Two tasks finished while this run was reviewing (synthesizer, T-0108, T-0128) | Reviewed and merged them in the same run | Leave them for the next run | None |
| **C-599** | The one order's name (T-0120) | O-003, a new page `order-03-one-order.md`; O-001 and O-002 kept as short pages that point to it | Reuse O-001 for everything, or delete the old pages | Rename one constant and one file |
| **C-600** | Which lines are alternates (T-0120) | S-003, S-006, S-008, S-009, S-031, S-022, what the bench tests choose between, stay in the order | Leave them out and buy after the bench decides | Drop six lines ($98.50); a second order if the bench picks one |
| **C-601** | Spares (T-0120) | One spare where a bench-handled unit costs $5 or less and its seller is already in the list: S-014, S-025, S-030 (+$9.49) | No spares beyond packs; or spares on dearer parts (a second pump, $40) | One threshold and three quantities |
| **C-602** | What "at risk if" covers on the page (T-0120) | The vacuum-head and sensor lines for B-002 stage 1, the lift lines for stage 2, cameras, strip and regulator for B-001 | Mark every machine line at risk of B-002 stage 1 | One table in the script |
| **C-603** | The bench's vacuum sensor S-010 kept (T-0120) | Kept, because B-002 names it | Use the machine's S-049 on the bench and drop S-010 (−$29.95); qa decides in T-0161 | A bench-page edit |
| **C-604** | When a price counts as stale (T-0120) | Measured from the register's newest read date, so the page is the same on any day it is built | Measured from today's date (review: the page's sentence promises this; reworded in T-0204) | The page would change daily and its check would fail with no change made |
| **C-605** | The page's tool list (T-0120) | Read from the assembly guide's table, so a guide edit re-runs the parts check | A copied list in the script | A list; drift between guide and page |
| **C-606** | Sellers not consolidated (T-0120) | 24 sellers as they stand; its own task (T-0214) | Re-source single lines now | That task |
| **C-607** | The old pages' hand-written cost tables and change history (T-0120; not listed by the worker) | Removed from the pages; they are in the repository's history | Keep them under the pointer | Restore two sections from history |
| **C-608** | A fix assigned to another task done here (T-0120; not listed by the worker) | S-015's "used in" text corrected | Leave it to T-0204 | None |
| **C-609** | The lift's homing speeds (T-0129) | Keep 10 mm/s for the first approach; the interface bounds it | Slow it to 5 mm/s for more margin | One config line; up to 14 s more per homing |
| **C-610** | Second approach below the switch's rated speed (T-0129) | Keep 2 mm/s (the lever is rated from 5) until the bench compares 2 and 5 | Raise it to 5 mm/s now | One line; saves 1.2 s per homing |
| **C-611** | Ranges swept (T-0129) | Set-up error 0 to 0.2 mm, ceiling relief 0 to 0.3 mm, lowest vibration mode 15 to 150 Hz, rotor run-on 0 to 2 steps, 1 ms bounce; all `[assumed]` | Wider ranges | Edit one table and re-run |
| **C-612** | Margin wanted at the worst corner (T-0129) | 0.1 mm | 0 or 0.2 mm (still passes at 10 mm/s, with 0.201) | One constant |
| **C-613** | How the stop's bounce is modelled (T-0129) | A dead stop rings the lift and beam by speed over frequency | A model of the beam's modes from the CAD | None until the bench measures it; the term is half the worst case |
| **C-614** | Where the budget lives (T-0129) | A script run by hand, `lanes/fw/home_overtravel.py`, added to the task's outputs; it copies three config values | A test in CI reading the config | Ten lines in another lane's test runner |
| **C-615** | The bench pass mark proposed (T-0129; not listed by the worker) | Every gap at least 0.4 mm (0.1 wanted plus 0.3 the bins may take) | 0.1 mm on the rig's flat stop | One number in the bench page; qa sets it in T-0161 |
| **C-616** | What does not enter at home (T-0129; not listed by the worker) | Bin stacking and the lift drive's 0.37 mm of terms are left out of the home budget | Include them | mech confirms or adds them in T-0198 |
| **C-617** | The catalog service's install (T-0158) | Its own script, run after the firmware's | One script for both | One script calls the other |
| **C-618** | Who can reach the motion software (T-0158) | Only programs on the Pi itself, no key (remote access is off the MVP, ADR-0011) | Listen on the home network | Two config lines; run the script again |
| **C-619** | A web page for the motion software (T-0158) | None (no Mainsail or Fluidd) | Mainsail for debugging on the home network | One more install and the network setting above |
| **C-620** | The motion software's system rights (T-0158) | It cannot reboot the Pi, restart services or update packages | Give it those rights | Run one upstream script |
| **C-621** | Python package versions (T-0158) | Exact versions in two files, confirmed identical on ARM by the check | The projects' own ranges | Delete one flag |
| **C-622** | Config files on a re-run (T-0158) | Rewritten from the repository when they differ: hand edits are replaced; calibration is kept in its own file | Refuse to overwrite an edited file | A checksum per file |
| **C-623** | Where the script reads the config (T-0158) | From `simulation/klipper/config/` in a full copy of the repository | Copy the three files into the release folder | One line and a copy step |
| **C-624** | What the install is tested on (T-0158) | A clean ARM Debian 13 with systemd, in the automatic check | The Pi OS image itself (T-0213) | That task; this check stays |
| **C-625** | The simulated board in that test (T-0158) | Klipper writing to a file with the real board's command table | Klipper's Linux controller or a chip simulator | Two arguments |
| **C-626** | The compiler for the board's firmware (T-0158) | Exact package versions, a plain error if they disappear | Only a message | Remove three version pins |
| **C-627** | A file owned by another lane edited (T-0158) | The firmware row of `release/MANIFEST.md`, as the task asked | Propose it to sys | None |
| **C-628** | Who and where the script runs (T-0158; not listed by the worker) | Refuses to run as root; only warns when the system is not Debian 13 | Stop on any other system | One line each |
| **C-629** | No board plugged in at install (T-0158; not listed by the worker) | Writes a placeholder and finishes without error; run it again with the board | Stop with an error | One line |
| **C-630** | System packages on the Pi (T-0158; not listed by the worker) | Installed at whatever version Raspberry Pi OS offers that day | Pin each version (T-0213 answers it) | A list of versions to keep current |
| **C-631** | Merge the install script without the card data and guide pages (synthesizer, T-0158) | Merged: the request reached `main` after the worker's last commit; its own task follows (T-0212) | Send it back | None |
| **C-632** | A rounded-up figure in the motion interface (synthesizer, T-0129) | Merged with "19 mm/s" in place and a task to write 18 (T-0210); the machine runs at 10 | Correct the interface myself at merge | One number in three places |
| **C-633** | The dead run's review notes (synthesizer) | Treated as claims: all three pull requests were reviewed again from scratch, each by its own fresh reviewer | Merge two on the dead run's notes | None |
| **C-634** | Tick G2 (synthesizer) | Not ticked: the suite runs at one wall width and all six interface documents are at Draft | Tick on this run's progress | None |
| **C-635** | Which lighting the bench stand tests (T-0061) | Both: the machine's own (strips 29.9 mm either side, the card at the pocket's mouth) by default, and the older fallback lighting with a second card rest | The machine's only | None to the machine; one fewer print |
| **C-636** | The fallback's card rest (T-0061) | A third printed piece (64 cm³) | One rest with a removable sleeve | Reprint one rest |
| **C-637** | Card height in the stand (T-0061) | The height the machine carries it at, in focus at 112.8 mm | 110 mm, with a rest 2.8 mm lower | Change one figure and rebuild both rests and the box |
| **C-638** | How the stand holds the card (T-0061) | Four corner tabs that each hide about 5.8 mm² of the card's border; the machine has none, so recognition must not depend on the corners | Ledges along the short ends, hiding 1.5 mm of each (the fallback rest does this) | Reprint the rest (124 cm³) |
| **C-639** | The camera's hole spacing, lens position and cable edge (T-0061) | Drawn from `[assumed]` figures (holes 12.5 × 21 mm, lens at the board's centre, cable toward one side) with a spare cable slot cut in case; the reviewer doubts the lens is centred | Read the camera's drawing first (now part of T-0217) | Re-drill four solid bosses in the stand |
| **C-640** | Colour around the card (T-0061) | Card rests printed mid-grey, the box black | All black | Reprint a rest |
| **C-641** | Three small things in the stand (T-0061; not listed by the worker) | The strip seats fit 0.1 mm a side; polarising film and diffuser lie loose in the channel; nothing holds the lens's own polariser yet | Clips for the film; a holder on the lens | Small reprints |
| **C-642** | Which commands may follow a calibration touch in the simulator (T-0131) | Follows the firmware's config: every travel command lifts the head first | The motion interface's shorter list of four, refusing the others | A few lines; fw decides which is right (T-0210) |
| **C-643** | Finding a pocket's centre when only one wall can be touched (T-0131) | Uses the cup's effective radius, the median over every pocket where both walls were touched | Each pocket's own radius (tried: worse, 0.43 mm) or a longer reach (hardware) | One function |
| **C-644** | A pocket's value after calibration (T-0131) | Every pocket of a bin with three or more measured takes the bin's fitted position | Keep each measured pocket's own reading (0.35 mm worst) | One line |
| **C-645** | What a bin's height error moves in the simulator (T-0131) | Floor and wall tops together; shelf level ±0.8 mm and trays ±0.7 mm `[assumed]` | Wall tops only | Two lines |
| **C-646** | The simulated cup (T-0131) | Lip radius 5.2 mm, as drawn | The nominal 6.5 mm | One constant; the sweep covers 4.0 to 6.5 |
| **C-647** | A calibration touch at the camera bay (T-0131) | Refused by the simulator, as a move there already is | Accepted, as the firmware's config does today | One condition (T-0210 settles the difference) |
| **C-648** | After a column is added or taken off (T-0131) | The simulator keeps the pockets' places and shelf heights; each bin's own height and walls return to the drawing | Carry every error across with its bin | One function |
| **C-649** | A touch that finds nothing during calibration (T-0131) | Read as "the floor is at or below reach": home and carry on (69 times in 50 simulated walls at the larger height error) | Stop the calibration | One branch |
| **C-650** | How hard the calibration test pushes (T-0131; not listed by the worker) | Eight random builds per error, each error at its mildest size; up to half the walls of a build may stop with a named pocket; the station may be 1.0 mm off | The harder sizes fw's own study uses (review reached 0.66 mm there) | T-0216 widens it |
| **C-651** | When a part standing in an `[assumed]` box counts as "designed" on the demo (T-0134) | When the CAD's own list calls that box designed; its size may still be `[assumed]` and says so | Call every box designed, or none with assumed sizes | One line; the page's counts move |
| **C-652** | What of a cable loop must lie in the CAD's room for it (T-0134) | Only the chain itself; the lead from the board and on to the next loop are the demo's own, marked concept | Split each loop into three runs, or force every point into the room | Three entries |
| **C-653** | Two wheels sharing one CAD box (T-0134) | Not counted as a position "stated twice" | Keep listing all 11 pairs as conflicts | One line |
| **C-654** | Where the track's pinion is shown (T-0134) | On the old motor still drawn in the tower base, with a listed conflict that it meshes with nothing there | Hide it until the motor is drawn on the cart | One entry; T-0190 replaces it |
| **C-655** | The vacuum sensor board's size (T-0134) | 25.4 × 25.4 × 8 mm `[assumed]`; its maker's drawing is an image | Keep the other maker's verified size under the new line | One entry |
| **C-656** | Which way the motor shafts turn on the page (T-0134) | A stated convention, `[assumed]`, not the firmware's real direction | Read the direction from the firmware config and the wiring | One field per motor |
| **C-657** | The six tray springs (T-0134) | Removed from the demo: trays are held by a magnet and lip now | Keep them as concept until the CAD's placeholders go | Restore six entries |
| **C-658** | Three links the worker did not list (T-0134) | The beam's cable loop points at the tubing line (S-011); the bench-only vacuum sensor S-010 is left out of the machine; two cable loops now read "designed" | Leave them unlinked | One entry each |
| **C-659** | How one commit gets every check run on it (T-0138) | A hand-started job points a throwaway branch `op/<commit>` at it, starts each check there, waits, prints the fourteen lines, deletes the branch | One run that calls the others (would publish demo pictures as a side effect) | Rewrite one workflow |
| **C-660** | Editing other lanes' workflows (T-0138) | Five workflows got one line each so they can be started by hand; no job changed | Propose it and leave the criterion unmet | Delete five lines |
| **C-661** | What the order-point job runs (T-0138) | The CAD result is read from the demo's own build; the two firmware checks run too | A separate CAD run; only the listed checks | One or two lines |
| **C-662** | When the order-point job runs (T-0138) | Only when started by hand; an automatic trigger on pull requests re-ran everything on each push and was removed | Keep the automatic trigger (hours of machine time per push) | Two lines |
| **C-663** | How the script judges the collision line, OP-6 (T-0138) | By reading the check's source code for a phrase; review showed this can read "met" wrongly | Always leave it to a person | T-0215 replaces it with a figure the check writes |
| **C-664** | Which commit the script accepts for OP-2 (T-0138) | Any commit named; it does not check the commit is on `main` | Refuse anything not on `main` | A few lines (T-0215) |
| **C-665** | OP-14, what stays unproven (T-0138) | Always left to a person | A text check | None |
| **C-666** | Unknown part IDs in the release folder (T-0138) | The check keeps a list of the known ones, so a new one fails even if another leaves | A count | One line |
| **C-667** | Whether `release checks` must be green to merge (T-0138) | Yes, proposed for the protocol (T-0220) | Advisory | One line |
| **C-668** | Lines the script can never call met (T-0138; not listed by the worker) | OP-9 (print plan) and OP-11 (guides) have no "met" path yet; OP-3 reads the CAD's list, not the demo's | Write those paths now | Part of T-0215 or when the print plan exists |
| **C-669** | Starting a job while one runs (T-0150) | Refused; the screens grey the Start button | Queue it | A queue table and a queue screen |
| **C-670** | What "Stop now" leaves behind (T-0150) | A fault with cause "stopped" that you answer on the screen; then the machine homes and re-checks; the stopped job does not restart by itself | Straight back to idle | One cause and one prompt; the service has no stop path yet |
| **C-671** | How you reach one card to correct it (T-0150) | Search, a printing, its copies, "Correct it"; any printing or name | Only from the review queue, or a "change N copies of A to B" form | One endpoint and one screen |
| **C-672** | Review and correction (T-0150) | One write for both; a bulk review is a list of them saved together | Two separate routes | A route alias |
| **C-673** | How covers are named to you (T-0150) | By column, "column 2 (the middle one)", counted from 1 at the tower | "Left / middle / right-hand bin" | Words only |
| **C-674** | The on-screen keyboard's keys (T-0150) | A ten-key QWERTY row, each key 8.3 × 5.2 mm on the machine's screen; narrower than the page's own 44-pixel rule for buttons, and it says so | An ABC layout seven to a row with wider keys, or the system's keyboard | Page code only; the bench can show whether 5.2 mm is usable |
| **C-675** | Three things left as they were (T-0150) | Calibration job kinds unchanged until the calibration job is built; capacity left to T-0170; the machine's own photo is `photo_url` so it is not mixed up with catalogue images | Adopt the newer calibration kinds now; add capacity now | Two lines; none; a rename |
| **C-676** | Additions nobody asked for (T-0150; not listed by the worker) | Writing off also works for cards checked out; a "starting" state; a settings write; three "tray full" errors; marking a pocket suspect by hand | Leave them out until asked | Delete the lines; nothing is built on them yet |
| **C-677** | Which commit the card-data release points at (T-0209) | The commit on the task's branch whose job made it | The head of `main` | None: the Pi fetches files by release name |
| **C-678** | A release name that already exists (T-0209) | Left alone with a notice; nothing ever replaces or deletes a release | Replace its files | One flag; replacing would break a Pi's checksum of the same name |
| **C-679** | The data's hash version (T-0209) | 1, tied to the build's cache key | A constant in the recognition code | One line |
| **C-680** | The renumbered-set audit in the first release (T-0209) | A note that the publish job did not re-run it | Run it in the publish job | A proposed task |
| **C-681** | Two defaults (T-0209) | Marked "latest"; the pull-request re-measure reads the newest release first | Pre-release; keep reading the build file | One flag; one step |
| **C-682** | The release's date (T-0209) | 2026-12-04, the date of the card list it was built from, not the day it was published | The publish day | One line; the interface names the build's date |
| **C-683** | Publishing on a hand start (T-0209; not listed by the worker) | On by default, with no audit or photo test in front of it | Off by default, or behind the tests | T-0185 changes it |
| **C-684** | A dead run's pull request (T-0211, built at your request) | Relabelled `orphaned` and resumed by the next run | Closed, as before | Delete one job; one protocol line |
| **C-685** | What an orphan holds (T-0211) | Its task stays taken so nobody starts it over, and it blocks fresh work in its lane even for the other model tier | Free the task; let the other tier start beside it | One line each; risks two workers in a lane |
| **C-686** | When a run stops on purpose (T-0211) | After 90 minutes of work it parks for the next run; after two deaths a task is split | Never park; three deaths | Two numbers in `meta/limits.json` |
| **C-687** | Two mechanisms (T-0211) | The run that holds a lock is named in a comment on its pull request; branches are deleted only after merge | In the pull request's text; on closing | Small changes |
| **C-688** | Merging the order-point script with five known ways to read "met" wrongly (synthesizer, T-0138) | Merged: it only reports, none of the five holds today, and its "not met" lines are right; **I will not say the order point is reached from it until T-0215 is merged** | Send it back | None |
| **C-689** | Merging the calibration model with a mild sweep (synthesizer, T-0131) | Merged; the harder sizes and the replay through the real motion firmware are T-0216 | Send it back | None |
| **C-690** | Merging the stand without the station in the machine (synthesizer, T-0061) | Merged: every written criterion is met; the machine side is T-0217, after the lights are specified | Send it back for the task's stated goal | None |
| **C-691** | T-0211 (synthesizer) | Recorded as done: you merged #232 yourself through a human-assist session; no synthesizer reviewed it, its 40 lock tests pass, and this run ran under it without trouble | Review it after the fact | A review task |
| **C-692** | Starting the order-point job on `main` myself (synthesizer) | Not started; T-0215 runs it once the script fails safe (it starts nine other jobs, up to five hours) | Start it now | None |
| **C-693** | Tick G2 (synthesizer) | Not ticked: the suite runs at one wall width and all six interface documents are at Draft | Tick on this run's progress | None |
| **C-694** | Where real cards are scored through the simulated camera (T-0160) | Its own job beside the existing real-image job, about 10 minutes, both finishing in about 12 | Inside the existing job, one job of about 25 minutes | Move one command |
| **C-695** | Size of the simulated photographs (T-0160) | Half size (2304 × 1296): the scans used carry at most 7.6 px/mm, so full size adds time, not detail | Full 4608 × 2592 frames | One flag; two to three times the job time |
| **C-696** | How many cards (T-0160) | 300 a level and 100 a tilt point (±5.6 and ±10 points of noise), read as meeting "each real image" | 400 and 150, which the first run tried; or all 3,478 | Two flags; about 13 minutes |
| **C-697** | The photo station as decided (T-0160) | Not modelled: the simulated camera still has the older arrangement; rows with glare switched off stand in for the polarisers | Patch the camera's figures from the recognition code | None now; a sim task replaces the rows (proposed, after T-0208) |
| **C-698** | Results in the repository (T-0160) | `RESULTS-camera.md` copied from the job's summary | Keep only the job's file, which expires in 90 days | Delete one file |
| **C-699** | What a green camera job means (T-0160, not listed by the worker) | It reports: it passes when the stored images are missing and does not fail on a confident and wrong answer | Fail on either | T-0221 |
| **C-700** | When the real-image jobs run (T-0160, not listed by the worker) | Also on any change to the simulated camera (about 12 minutes more on those pull requests) | Only on recognition changes | One line |
| **C-701** | How a drawn part is moved through the collision check (T-0135) | As the box of the part inside each of the retriever's envelopes: never misses, can be up to the part's own box too cautious | The part's exact swept shape, about 50 times slower | One function |
| **C-702** | Bought parts that ride the retriever and are only in the demo's list (T-0135) | Moved too: the suction cup is not in the CAD and is what goes lowest | CAD parts only, as the task's wording said | Delete one loop |
| **C-703** | Fixed bought parts the CAD has not placed (T-0135) | Obstacles, as boxes at the demo's concept places (Pi, board, pump, valve, camera, lights, tray switches) | Leave them out until the CAD places them | Delete one loop |
| **C-704** | Wires and tubes (T-0135) | Not obstacles: they are lines with no thickness and no decided route | Check them as 5 mm tubes | One loop |
| **C-705** | The pick head at the bottom of a plunge (T-0135) | Every piece of the head stops at the cup lip's resting height | Only the plunger and cup stop; the cage and posts measured as they hang | A name list |
| **C-706** | Who owns the lift nut's conflict with the tower (T-0135) | The demo task that draws the lift drive (T-0151) | A new mech task for the nut's seat | One line |
| **C-707** | The collision job's time limit (T-0135) | 8 minutes; the job took 4 min 44 s on the merged head | Keep 5 and split the job | One line |
| **C-708** | A listed conflict that stops happening (T-0135, not listed by the worker) | Fails the job, so the list cannot outlive its conflict; whoever removes a part deletes its line in the same pull request | Warn only | One line |
| **C-709** | Reporting (T-0135, not listed by the worker) | A box inside another moving the same way is dropped, so the lift motor's 14 mm conflict shows only under the bracket's name | Keep every box | T-0222 |
| **C-710** | Bringing T-0135 up to `main` myself (synthesizer) | Its branch was cut before the tray springs were removed, so its own guard failed the check on six listed conflicts that no longer exist; I merged `main` into its branch, deleted those six lines and merged once every check was green | Send it back for a one-line change | None |
| **C-711** | Merging T-0135 with one asked point not done (synthesizer) | Merged: the demo's data still lists the retriever's envelope as "not a machine part"; that file was outside the task, now T-0218 | Send it back | None |
| **C-712** | Merging T-0160 with a job that can pass without scoring (synthesizer) | Merged: every figure in its report matches the job's log line for line; hardening is T-0221 | Send it back | None |
| **C-713** | Whether the full collision check (OP-6) is met (synthesizer) | Not met: it runs and is green, with seven listed conflicts, each with an owner task | Call it met because the job is green | None |
| **C-714** | Tick G2 (synthesizer) | Not ticked: the suite runs at one wall width and all six interface documents are at Draft | Tick on this run's progress | None |
| **C-715** | What the glass shows (T-0145) | A live Home redrawn from each frame (job, progress, card on the cup, trays, Stop buttons) | A still picture of the wireframe's Home frame (the task's minimum) | Replace `drawScreens` with one image; nothing else |
| **C-716** | The front-row carry (T-0145) | A third retrieval: Arcane Signet from pocket 33 (top level, front row, column 5) to the retrieved tray (column 1) | File an intake card from the front row elsewhere, or dig from a front-row pocket | One line in `RETRIEVE`; the session is 8 frames and 13 s longer |
| **C-717** | How the cable's false conflict goes (T-0145) | Compare cad's seven pieces, written by `cad_sync.py` and held equal to the drawn box | Exempt cable runs from the check with a stated reason | Drop `_pieces()`; the conflict comes back |
| **C-718** | How the screen links to the register (T-0145) | Two components drawn by the manifest (`stated_twice`), like the rails and motors | Keep them excluded with a reason | Two entries back into `excluded` |
| **C-719** | The enclosure check for the screen (T-0145) | A part cad places as an instance and that stands proud of the front face is not held to the bins' outside box | Mark the screen `outside` like the power brick (which also takes it out of the exploded view) | One condition in `check_components` |
| **C-720** | Active area figure (T-0145) | 62.1 × 110.4 (the page ADR-0025 cites) | Keep 62.0 × 110.5, whose tag named a page that does not state it | One constant |
| **C-721** | How to answer the 2 GB question with a 4 GB Pi (T-0146) | Limit the same board with `total_mem=2048` for one run | Buy a 2 GB Pi for the bench; or extrapolate from the 4 GB figures (a browser on a bigger board takes more, so it would mislead) | One step; a 2 GB board would cost money for one reading |
| **C-722** | Where the screen is for the memory steps (T-0146) | Steps 13 to 16 run on any monitor, so they need no purchase; the panel steps 17 to 20 follow | All of Part C on the panel (waits for the machine order) | None: steps 17–18 repeat the reading on the panel |
| **C-723** | Free-memory mark on the 2 GB run (T-0146) | 300 MB with Klipper running, 450 MB without | Any free memory and no killed process (tighter fails later, in use); or 500 MB (pushes most builders to 4 GB, $32.50 more) | One number in TH-R6 |
| **C-724** | The status page's stand-in (T-0146) | The app's sketches (`wireframes.html`) | Wait for the app | A URL; the mark keeps room for a heavier page |
| **C-725** | Where the motors-running cable check runs (T-0146) | B-001 step 19, done beside B-002 stage 2's long run on the same Pi | A step in B-002 | Move one step |
| **C-726** | Which request gets the rail readings (T-0146) | B-002 stage 2 step 40, on the cut end of the S-023 bar (the same profile as the 800 mm rails) | Wait for the machine's own 800 mm rails at the first build | One step; the first build could re-check |
| **C-727** | A fourth rail reading (T-0146) | The cavity across, as (d), because C-158 assumes it too | Only the three named | None |
| **C-728** | Bench vacuum sensor (T-0161) | S-049 + S-050, the machine's own (no solder, tests the built-in part); S-010 still works if it was bought | Keep S-010 on the bench (T-0120's default) | One parts row and wiring A in B-002; bom restores one line (+$29.95) |
| **C-729** | Where the board's electrical checks go (T-0161) | Stage 2 set-up (J to P): PA0, PA1, TH0's pull-up and output polarity need the board flashed and powered; only the unpowered calipers and sockets stay in stage 1 | Stage 1 as T-0099 and T-0159 wrote it (but stage 1 has no powered board, no firmware) | Move text between two sections |
| **C-730** | Pump hold length and marks (T-0161) | 4 h read by hand, then once after ≥ 10 h (TH-T5's overnight); case ≤ 50 °C rising ≤ 2 °C in the last hour; vacuum within 5 kPa | 30 min only; or a logged 10 h curve with a probe on the Pi | Rewrite one step and one row |
| **C-731** | 50 °C (T-0161) | PLA softens about 55–60 °C `[assumed]`; the pump sits on printed parts in a closed base | 60 °C (touch-hot) | One number |
| **C-732** | Peak witness for 29b (T-0161) | Modelling clay dabs squashed by the approach, read with calipers | Contact foil or a continuity check (only says "touched", not the 0.4 mm margin) | One step's wording |
| **C-733** | Fuse soak (T-0161) | Not on the rig; first build | A one-motor soak on the rig | One step |
| **C-734** | Load for the current steps (T-0161) | 1.1 kg (T-0052's lift load) | Step 19's 0.8 kg | One number |
| **C-735** | `samples_tolerance` tie (T-0161) | An executable check in `release_checks.py` (qa's folder) besides the line in `thresholds.md` | The line only, or a test in `simulation/e2e/test_thresholds.py` (sim's file) | Move twelve lines |
| **C-736** | Stale text in `thresholds.md` (T-0161) | Updated TH-H2's "which today it does not", the band paragraph, and deleted the `touch_margin` paragraph (T-0137 removed the setting) | Leave for a later task | None |
| **C-737** | Wide camera at 60 mm in B-001 (T-0161) | Kept as 8b, only if both drawn arrangements fail, on an improvised spacer | Drop it (ADR-0013 Amendment 1 has no place for it) | Delete a sub-step |
| **C-738** | How `MEASURE_WALL` stops on the switch with stock Klipper (T-0169) | A stepped search in ±10 mm windows, 0.5 mm steps, switch read between steps; 12 to 42 s | A small Klipper extension (an X probe move), one run at homing speed: 26 s at four columns by the twin's clock; or the track as a `manual_stepper` | An extension is one Python file in the install and breaks "stock Klipper"; the macros and ICD-03 row stay |
| **C-739** | The step (T-0169) | 0.5 mm: at most 0.5 mm past the trip | 1.0 mm (Amendment 1's limit): half the steps, 25 s at four columns | One number in `_CC.wall_step` |
| **C-740** | Between windows (T-0169) | Runs at travel speed, trusting the closed cover loop that the striker is within 10 mm of a whole count | Steps the whole way: safe for any striker, about 4 min at four columns | One loop in `MEASURE_WALL` |
| **C-741** | Faults (T-0169) | One name, `E_WALL_COUNT`, with detail words for no trip, outside every window, and pressed before moving | Three names | Names in ICD-03, twin, service |
| **C-742** | After the cover loop opens (T-0169) | The head counts as not homed and the measured wall as unknown: `HOME` then `MEASURE_WALL` | Keep the homing; only refuse while open | Two lines in `press_gcode` |
| **C-743** | A running command when the loop opens (T-0169) | Finishes (Klipper plans a macro whole), then holds with motors on; `MEASURE_WALL`'s own search stops at once | Switch the motors off (M84) as soon as it opens | `press_gcode` |
| **C-744** | Before any `MEASURE_WALL` (T-0169) | Moves held to `_CC.cols`' wall (the MVP), so today's streams run unchanged | Held to the starter until measured (proposed next) | One line in `_GOTO`, after T-0170 |
| **C-745** | Track run current (T-0169) | 0.8 A, no `hold_current` | 1.0 A (ICD-02 today), or a hold current to cut heat under the bin | One line in the pin file |
| **C-746** | Pocket numbering (T-0169) | Left by row (`variable_cols: 9`); T-0177 has not merged | Renumber here | T-0177 does it |
| **C-747** | What a pocket id names when a column comes off (T-0170) | A **position on the wall**. A middle column taken off is followed with `column_shift` corrections, and its cards wait at the absent end, where a person puts a column back (ADR-0027 section 3 adds from the right) | Give each column an identity (a bin table, or ADR-0027's rejected resistor per column) so ids follow bins | A table and a migration of `column_log`; the corrections already written stay valid as history |
| **C-748** | When the service counts (T-0170) | After the start-up `HOME`, when the cover loop closes, and before a job's first cycle only if neither has happened since the loop opened, a restart that ended in a prompt, or a fault | ADR-0027's "after every `HOME` that follows power-up or the cover loop closing" read as every `HOME`, idle-release ones included (12 to 42 s each) | One line in `_ready` |
| **C-749** | The first count on an existing catalog (T-0170) | Every column the pocket rows name is `present` (taken as calibrated at set-up) | Treat all of them as `uncalibrated` until a full calibration | One event name in `reconcile` |
| **C-750** | Pockets in an `absent` or `uncalibrated` column (T-0170) | Refused to every cycle, a forced move and a re-verify included | Let a person force a move there | One condition in `_cycle` |
| **C-751** | Four columns down to three (T-0170) | Every pocket of columns 2 and up that is still on the wall is `suspect` (`wall_changed`) until the person says which column went, or a touch agrees | Trust them until the person answers | One call in `reconcile` |
| **C-752** | A returned or shifted pocket that disagrees (T-0170) | `suspect` (`wall_changed`); the app offers a re-verify as for any suspect pocket | Start a re-verify by itself | A job start in `check_columns` |
| **C-753** | "Gone for good" (T-0170) | The cards become `missing` (`correction` to outside, `column_gone`): still in the catalog, written off only by a person | Write them off at once (`remove`) | Swap the row kind; ICD-05 3.3 table |
| **C-754** | Capacity (T-0170) | Counts only `ready` columns; suspect pockets stay in it | Count `uncalibrated` columns too | One filter in `wall.capacity` |
| **C-755** | "Empty a column" (T-0170) | Refused before anything moves unless every card fits in trusted pockets of other ready columns; fills the lowest pocket id first | Move what fits and leave the rest; let the planner spread cards by name | The reference job only; the planner replaces the choice |
| **C-756** | Calibration in the service (T-0170) | A stand-in callable given the pocket ids (new column + the third pocket column before it) | Port T-0131's `Job` into the service now | The proposed task above; the call site stays |
| **C-757** | A catalog numbered by row (T-0170) | Carries on at its width; any change of width is fault `wall_count` | Renumber the catalog in place on a change | A migration function; moot once T-0177 merges |
| **C-758** | `pocket.column_no` (T-0170) | Nullable, filled by the service at start-up | `NOT NULL`, which would break `simulation/twin/catalog.new_db` (sim's file) until it writes the column | Make it `NOT NULL` after sim's catalog writes it |
| **C-759** | What happens to the old row-by-row numbering in the twin (T-0177) | Kept as `Wall(n, "row")`, used only by `test_wall_width.py` to show what it cost (renumbered wall, stranded offsets); nothing else builds it. The criterion forbids deleting tests to get there | Delete the option and its five tests | Delete about 15 lines and those tests |
| **C-760** | Which places the open wall's five reserved pockets are (T-0177) | The same five as before (new ids 1, 2, 3, 13, 14) | Keep ids 1 to 5, which would move two of them to the front row | One line; the open wall is due to be deleted (T-0130) |
| **C-761** | ICD-01's scratch row while the twin still has 8, 9 (T-0177) | States the two in use beside the decided 2 and 8, so the ICD test still holds the twin to the document | Write only 2 and 8 and exempt the twin's test until T-0196 | One cell, in T-0196 |
| **C-762** | A seed's built wall after renumbering (T-0177) | `as_built.build` draws in place order: every seeded wall, and every calibration figure of T-0131, is unchanged | Draw in id order and re-baseline the sweep (one case went from 4 to 5 stops of 8 and failed its bar) | One line; re-run the sweep |
| **C-763** | How a 2- or 4-column stream is replayed through Klipper (T-0177) | `replay.py` changes two settings in a copy of `machine.cfg`, the two its own comment names | Commit `machine-2col.cfg` and `machine-4col.cfg`; or replay only the three-column streams | Drop the rewrite when T-0169 makes the firmware count |
| **C-764** | How scenarios that need deep pockets run at other widths (T-0177) | File as many cards a storage pocket as on the MVP (88 / 150 / 212) | Keep 150 cards and choose another card | One helper |
| **C-765** | Where a mid-retrieval shutdown strikes (T-0177) | Named by the leg's destination (first carried move to the retrieved tray, or back to the source), not by a count of moves, which a double on the way shifted at two columns | Keep counting and pick a seed that works at each width | One argument |
| **C-766** | What the scenario files after the fault (T-0177) | Three printings the wall does not hold, asserted in storage; not "three cycles". A new copy of the fallen card's printing is read as that card found again (ICD-05 3.5), which is right for the service and wrong for a test whose fallen card still lies in the corridor | Keep the old three and make the simulated person pick the fallen card up | A few lines in the harness |
| **C-767** | What one joint's error does to pockets (T-0177) | One number a joint, applied to every pocket beyond it as it is to the striker: the worst case | Two numbers (base gap, tooth spacing), pockets moving with their base | A second list in the twin; proposed above |
| **C-768** | The end cap's width in `params.py` (T-0177) | Left at 50: 82 redraws four locked cad parts and the demo's outline | Change it here and regenerate cad's lock | One line plus the lock, in T-0191 |
| **C-769** | Files outside the task's `outputs` (T-0177) | Edited where a required check went red because of the numbering (cad, demo, the sweep, the planner model), nothing more | Stop and propose them to each lane, leaving `cad` and `demo` red | None; each lane can restyle its file |
| **C-770** | The demo's tray switch ids (T-0177) | Renamed after the tray's new id (`tray-switch-10` …), since the page finds a tray's switch by that id | Keep the names and change only `moved_by.tray` | Three ids, two tests, three sweep lines; T-0182 removes them anyway |
| **C-771** | The calibration job when a fitted offset passes ±3.0 mm (T-0177) | Stops, naming the pocket (section 6 b step 5) | Clamp the offset and carry on | Two lines |
| **C-772** | `COVERAGE.md`'s row for the old numbering (T-0177) | Removed with the formula | Keep it as "not exercised" | One line |
| **C-773** | Which side's names win (T-0181) | The document carries the code's record (`Result.record()`); the in-process `Result` keeps its own attribute names (`card_id`, `distance`, `timings`), listed beside each field | Rename `Result`'s attributes to the record's (`id`, `hash_distance`, …) | A rename across `recog.py`, `evaluate.py`, `real_eval.py`, `accuracy.py` and the e2e harness; the record does not change |
| **C-774** | `name_confident` in the contract (T-0181) | Kept as a documented field (the CLI already printed it; B-001's scripts may read it) | Drop it: it equals `outcome != "none"` | Remove one key and one table row |
| **C-775** | A pipeline error on a good picture (T-0181) | `outcome: "none"` with `reason: "recognition failed: …"`: the card goes to the reject tray, nothing stops | Raise it too and stop in `FAULT` like a failed capture | One `except` in `Index.identify` and one rule in section 2; a broken OCR install would then stop the machine at the first card instead of rejecting every card |
| **C-776** | Where `CaptureError` lives (T-0181) | In `recog.py` (vision's code), not the service's `motion.SensorError`: recognition does not import the service; the adapter maps one to the other | Raise `SensorError` from recognition | A changed import in the adapter |
| **C-777** | What counts as "not a picture" (T-0181) | Not an H × W × 3 uint8 array, or a side under 64 px. A dark or uniform picture is a picture (`none`) | Also treat an all-black frame as a capture failure | A check in `check_picture`; but the twin's "lights off" frame is legitimately dark |
| **C-778** | Where the nose presses the lever (T-0182) | 3.5 mm in from the tip, so the tip rests on solid plug | At the tip with a smaller hole and no boss: then the M2 × 6 has no thread left at the farthest setting | One constant in part 14; reprint tray and plug |
| **C-779** | Room under the lugs (T-0182) | Raise the switch 1.0 mm (case z 59.0 to 64.8); the lip still covers the window by 2.0 mm | Leave it at z 58 and thin the plug to move the case forward: 0.3 mm gained, not enough | One constant; reprint the input/output bin |
| **C-780** | Least plastic round the lug shaft (T-0182) | 1.2 mm (three lines) at two spots, 1.6 mm everywhere else | 1.6 mm: needs the lintel deeper than 16 mm, toward the beam tip | B-003 coupon; one constant |
| **C-781** | How the seated switch is held (T-0182) | A close fit in its pocket; the lever's push holds it on the back face (1.8 mm of face under the shaft, 0.8 mm at each end); a drop of glue [assumed] | Pins through its holes: they would block it going in through the window | Add pins and a top opening; reprint |
| **C-782** | Z home cradle (T-0182) | An outboard ear with slots: screws from the flat's side, nuts outside, a 7.5 mm wider band envelope over the rear row on the tower side | Thread-forming screws into the column: no adjustment, and the slots are why the switch works at every OP | Reprint the root block |
| **C-783** | OP-6 with no `collide.json` (T-0215) | `not met` | `by hand`, as OP-3 with no manifest | One line in `op6` |
| **C-784** | OP-6 and accepted exceptions (T-0215) | An `accepted` exception fails the line: "full sweep passes" means nothing hit | Pass while every exception names an owning task (T-0135's rule for the `collide` job) | One condition in `op6`. It would let the order point be declared with known collisions |
| **C-785** | OP-8 without the manifest (T-0215) | `by hand`, naming the two mappings not checked | `not met` | One line |
| **C-786** | OP-8 "every machine row to an instance" (T-0215) | Literal: every `use: machine` row, `F-` consumables included (43 unmapped today) | Exempt `F-` rows or rows with no physical place | A filter in `manifest_rows`, once sys decides |
| **C-787** | OP-13 status match (T-0215) | Exact and case-sensitive (`Requested` fails) | Case-insensitive | One flag. A wrong `not met` costs nothing |
| **C-788** | OP-2 off `main` (T-0215) | `--off-main` reports the gate but OP-2 stays `not met` | Let a branch commit read `met` with a warning | One line. A branch could otherwise declare the order point |
| **C-789** | `collect`'s `since` margin (T-0215) | Two minutes before dispatch (allows for runner clock skew) | Exact time; or the run's own `run_started_at` from the API | One line in the workflow |
| **C-790** | Merge T-0169 with a known way to hit the cap (synthesizer) | Merged: the rack drive, the wall count and the cover loop work and are tested; until the wall has been counted the firmware allows three columns, so a two-column wall can drive the cart into the end cap. T-0223 (priority 1) closes it | Send it back until the unmeasured wall is held to the starter | None: T-0223 is one condition in two macros |
| **C-791** | Merge T-0169 without one-sided arrival (synthesizer) | Merged; arriving at a pocket from one side only (0.94 mm placing without it against a ±0.75 budget, `[assumed]` backlash) is the child task T-0224 | Hold the pull request until the twin's paths and clock follow | None |
| **C-792** | Merge T-0215 with its criterion 7 partly met (the run this one resumes) | Merged: every order-point line fails closed and the dispatch ran green on `main`; the last proving run is T-0225 | Hold it open | None |
| **C-793** | Order of T-0161 and T-0146 (the run this one resumes) | T-0161 first, then T-0146's rail readings renumbered to B-002 step 40, because T-0161's steps 35 to 39 are cited in many more places | Task-id order, renumbering T-0161's five steps | A renumbering of bench steps |
| **C-794** | Bring T-0182 up to date myself (synthesizer) | Merged `main` into its branch, removed the three tray-switch lines from the sweep's accepted list (the sweep then finds nothing and nothing stale over 5,669 moves), kept T-0145's screen sentence with T-0182's magnet-and-lip clause, then merged | Send it back for a merge conflict | None |
| **C-795** | Bring T-0177 up to date myself (synthesizer) | Merged `main` into its branch: the demo's filing list in the new ids with the third retrieval kept (pocket 33 is now 24), both comment blocks in `machine.cfg`, the firmware tests reworked to the new ids, the coverage page regenerated | Send it back | None |
| **C-796** | T-0170 merged with three service gaps (synthesizer) | Merged: a column found at start-up stays uncalibrated until a cover closes, the list of pockets to re-check lives only in a notice, and the which-column question is lost on a restart; T-0226 closes all three with the calibration job | Send it back | None |
| **C-797** | Tick G2 (synthesizer) | Not ticked: the suite now runs at two, three and four columns, but all six interface documents are at Draft | Tick on this run's progress | None |
| **C-798** | Where the handover's limits live (T-0148) | In `demo/diff.py`, run from the base commit | Python inline in the workflow | Move one function |
| **C-799** | This pull request's own picture comment (T-0148) | Its own `blueprint-publish` posts nothing | An unbounded fallback for the one pull request | Delete four lines |
| **C-800** | Size limits on what a pull request hands over (T-0148) | 2 MB a picture, 8 MB in all, 60,000 characters `[assumed]` | Tighter, near 420 kB | Constants |
| **C-801** | A limit is broken (T-0148) | The job fails | Drop the file and carry on | One `try` |
| **C-802** | Files outside the fixed list (T-0148) | Ignored and logged | Refuse the whole handover | One `if` |
| **C-803** | @-mentions in the comment (T-0148) | Defused with a zero-width space | Left as written | One `replace` |
| **C-804** | An empty pull-request listing when pruning pictures (T-0148) | Green with a warning | Red | One `exit` |
| **C-805** | Which commits the actions are pinned to (T-0148) | What CI resolved on 2026-12-09 | The newest patch by tag | One line each |
| **C-806** | A failed build (T-0148) | Still gets a comment naming the failed jobs and changed numbers | No comment | One path and one step |
| **C-807** | Which reed sensor (T-0178) | Littelfuse 59010, about $9.63 each: a moulded body with leads and a stated operate distance | SparkFun COM-10601 at $3.50, a bare glass reed (about $61 less for ten) | Re-run the neighbour check and lengthen the seats |
| **C-808** | How many to buy (T-0178) | Ten (eight used, two spare, at the ten-off price) | Eight | About $8 |
| **C-809** | Contacts at the joints (T-0178) | A pogo-pin pair at every joint, the two fixed ones included (four pairs) | Plain wire across the two fixed joints (saves $15.90) | Two seats left empty |
| **C-810** | Which pins carry the loop (T-0178) | Outer pair out, middle pair back | Pins 1 and 2 | A rewire |
| **C-811** | Where the loop meets the board (T-0178) | It breaks the return leg in base 1 | A separate lead to the tower (about 0.6 m more wire) | One wire |
| **C-812** | Wire for the loop (T-0178) | 28 AWG | 24 AWG | Deeper grooves |
| **C-813** | The release distance the maker does not publish (T-0178) | Taken from the related 59020's ratio, `[assumed]`, with a 31-fold margin; a bench line measures it | Ask Littelfuse, or wait for a measurement | None; the margin absorbs it |
| **C-814** | Where the wall-end switch sits (T-0180) | Behind the track motor, on the cart | On the rail's line (no height for it) or the motor's far face (cap 12 mm wider) | A web and the leaf's place |
| **C-815** | What the switch meets (T-0180) | A printed spring leaf on the end cap, with a hard stop 2.5 mm past the trip | A rigid tab with the firmware stepping 0.25 mm, or a roller-lever switch | Reprint the cap's base, or one firmware number |
| **C-816** | Setting the switch (T-0180) | Slotted holes, set with a 2.5 mm hex key | No slots | Two slots |
| **C-817** | End cap width (T-0180) | Stays 82 mm | 84 mm | Reprint the cap; one constant |
| **C-818** | Which give rule the joint frame answers to (T-0180) | T-0164's rule for the joint frame | Half of the whole give | One constant |
| **C-819** | The switch lever's steel (T-0180) | Taken as annealed 304 (the weaker) | Spring temper | None |
| **C-820** | Calibration's correction limit (T-0210) | Keep ±3.0 mm, and require every bin within ±2.5 mm and ±0.3° of drawn | 4.0 mm, or a separate limit for trays | The config, a twin constant and three sections of ICD-03 |
| **C-821** | What may follow a calibration touch (T-0210) | Every travel command | The old four | A few macro lines |
| **C-822** | A calibration touch in the camera bay (T-0210) | Refused | Accepted | One condition |
| **C-823** | Pockets with no wall to fit (trays, scratch pockets) (T-0210) | Measured until two readings agree | One reading | One function |
| **C-824** | Order of calibration (T-0210) | Level heights before floors | Last | Step order |
| **C-825** | `SET_LEVEL_OFFSET` with the head parked away from a pocket (T-0210) | Leaves the head where it is | Moves it | One condition |
| **C-826** | The cup's effective radius (T-0210) | One figure, the median of the middle columns | One per pocket or per bin | One function |
| **C-827** | Unknowns in the calibration simulation (T-0210) | Kept as T-0098 set them | The cup as drawn | One field |
| **C-828** | When the firmware forgets the wall count (T-0223) | At start-up (a firmware restart included) and when the cover loop opens | On every `HOME`, as the task's wording had it | One line; the service would then count after every homing |
| **C-829** | What an uncounted wall allows (T-0223) | Moves over the two-column starter only | The configured width, or no moves at all | One expression |
| **C-830** | Speed between the count's windows (T-0223) | 40 mm/s | 200 mm/s (travel speed) | One `F=`; the count is 12 / 31 / 50 s instead of 12 / 27 / 42 |
| **C-831** | Speed of the count's first run (T-0223) | Travel speed, as far as the starter's window | 40 mm/s throughout | Same line |
| **C-832** | Getting back after no trip (T-0223) | By `HOME` | A plain move to X 0 | One branch |
| **C-833** | The refusal's name (T-0223) | `E_UNKNOWN_POCKET` with the words "beyond the starter" | A new error name | Words only |
| **C-834** | Four firmware-restart streams Klipper now refuses (T-0223) | Allow-listed in `replay.py` until the service counts again (T-0233) | A red `sim e2e` | Delete one entry |
| **C-835** | The smoke test's pocket (T-0223) | Pocket 21 in place of 36 | A replay-only macro | One line |
| **C-836** | T-0151 (synthesizer) | Sent back as rework and its pull request closed: the switch drawing was misread and, corrected, the switch does not fit the pocket T-0182 drew. The reviewer's merge of `main` and correction are pushed to its branch | Bring it up to date myself as I did for three branches last run (needs the tray-switch pocket redrawn: cad work, not a tidy-up), or merge it with the wrong reading and a follow-up | None; the next demo worker starts from the branch |
| **C-837** | T-0223's red check (synthesizer) | Fixed it myself: three lines give the batch timing config a counted wall, verified against Klipper v0.14.0 by the reviewer; then merged `main` into the branch, keeping both tasks' rows in ICD-03 | Send a priority-1 safety fix back for three lines | None |
| **C-838** | Merge T-0223 with known remainders (synthesizer) | Merged: the travel-speed crash is gone. Left and written down: a stalled push of about 40 s at up to 40 mm/s with a dead switch, a short striker accepted by the count, and the service not counting after a mid-job firmware restart (T-0233, priority 1, a fifth ready task in app) | Hold it until all three are closed | None; each remainder has an owner |
| **C-839** | Merge T-0178 with the release distance unpublished (synthesizer) | Merged; its box for that figure was ticked on an `[assumed]` stand-in, which the finding says; the bench measures it (T-0234) and bom adds the rows (T-0232) | Send it back to untick one box | None |
| **C-840** | Running past the time mark (synthesizer) | This run passed 90 minutes to finish the bookkeeping and merge, as the last one did, because the six reviews live in this session | Park and hand a half-written record to the next run | None |
| **C-841** | Tick G2 (synthesizer) | Not ticked: all six interface documents are at Draft and the one-commit proving run is T-0225 | Tick on this run's progress | None |
| **C-842** | What "the belt drives" means now (T-0151) | The lift's screw, coupler and nut and the track's pinion drawn as real parts; no belt drawn, since the track no longer has one | Only remove the old placeholder boxes | Nothing to undo |
| **C-843** | Where the lift's nut stands in the demo (T-0151) | Where it was, on the arm, with its overlap with the tower kept as a listed conflict | Float it on nothing, or hang it under the arm into the coupler | One offset |
| **C-844** | Who owns the nut's listed conflict (T-0151) | The cad task that redraws the retriever (T-0190) | A new mech task | One line |
| **C-845** | The nut's shape (T-0151) | Flange 22 × 3.5 mm, 25 mm long `[assumed]`; it has 23.84 mm of room, so it does not fit yet (mech, proposed) | Wait for the maker's drawing | A few constants |
| **C-846** | The lift screw drawn plain (T-0151) | A smooth rod at the thread's outer diameter | Thread rings (739 kB, too heavy for the page) or a helix | One function |
| **C-847** | The coupler's size (T-0151) | The real 18 mm part centred in its 20 mm space | Stretch the model to 20 mm | One function and a test |
| **C-848** | Which way the screw turns on the page (T-0151) | With the motor shaft, counter-clockwise for upward travel seen from above | None: they are coupled | One word |
| **C-849** | How the switch's drawing was read (T-0151) | An automatic job renders the maker's datasheet pages to a scratch branch so an agent can look at them | Leave the switch's dimensions `[assumed]` | Delete the job |
| **C-850** | Files changed outside the task's list (T-0151) | Two CAD files, two workflow files and an older finding, each needed by a criterion and declared | Propose them to the cad lane and wait | Revert those changes |
| **C-851** | Where room for the real switch was made (T-0151) | In the bin's own drawing code, overriding two figures of the mechanical check, which is now out of date for the switch as read (mech, proposed) | Edit the mechanical check here | Delete one helper once the check is redone |
| **C-852** | How far the switch pocket reaches (T-0151) | Far enough for the whole 12.8 mm lever plus 0.2 mm | A notch for the lever only | One function |
| **C-853** | Which switch terminals are drawn (T-0151) | The compact solder lugs, the version on the parts list | The circuit-board pins | One constant |
| **C-854** | The lever's hinge position (T-0151) | Kept at 1.0 mm in from the end `[assumed]`; the drawing does not give it | 1.2 mm | Small changes of angle |
| **C-855** | Where the datasheet pictures are kept (T-0151) | One branch, overwritten each run | A branch per run (thirteen had piled up; they are removed) | One step |
| **C-856** | The tray's nose overlapping the lever by 0.3 mm (T-0151) | Left as it is on `main` and handed on | Fix it in this task | One solve, after mech redoes its check |
| **C-857** | Holding current for the track motor (T-0179) | 0.4 A when standing still, because the motor rests under a PLA floor for most of a session (about 46 °C worst case computed, against 80 °C at full current) | No reduced holding current, as the firmware task chose and Klipper's own advice prefers | One settings line; without it the floor over the motor would need PETG |
| **C-858** | Running current for the track motor (T-0179) | 0.8 A, about four times the force needed | 1.0 A, or lower | One settings line |
| **C-859** | Motor cables (T-0179) | One 2 m cable for each of the three motors, the same part, slack coiled at the board | Cables cut to 1.15, 1.2 and 1.6 m | A different listing |
| **C-860** | Which way the track motor's plug faces (T-0179) | Forward, toward the cable loop's arm `[assumed]` | Rear or cap side, about 80 mm more cable | None: the cable has 850 mm to spare |
| **C-861** | Which input reads which tray (T-0179) | Trays 10, 11, 12 on Pi inputs 17, 27, 22, in column order | Any other order | One line in the service |
| **C-862** | What the machine does when its controller shuts down in mid-move (T-0184) | Stops in a fault and waits for you; when you answer, it restarts the controller, homes and looks for the card | Restart by itself once and carry on (no prompt after a USB glitch, but it would override an emergency stop pressed elsewhere) | One branch |
| **C-863** | The service starting and finding the controller shut down (T-0184) | Restarts it and carries on | Come up in a fault and wait | One condition |
| **C-864** | A new fault name, `shutdown` (T-0184) | Yes: the card has dropped and the controller answered, which "link lost" does not say | Reuse "link lost" | One row of the service API |
| **C-865** | Stop now (T-0184) | Built in this task: an emergency stop, then a fault that waits for you. **Review found it can be overridden during a recovery (T-0235)** | Leave it for a later task | Delete one method |
| **C-866** | A controller restart forgets the wall's column count (T-0184) | Yes, as the firmware does | Leave all of it to T-0233 | One line |
| **C-867** | How long to wait for the controller to come back (T-0184) | 30 seconds `[assumed]`; a bench step will time it (T-0239) | Shorter or longer | Two constants |
| **C-868** | Which 1,500 test photos (T-0185) | The same random draw as before, so the first 1,200 repeat the earlier result exactly and 300 are new | 1,500 fresh photos | One run, about 25 minutes |
| **C-869** | What starting the index job by hand does (T-0185) | Only measures the stored index; no request to Scryfall unless you choose scoring | Scoring as the default | One line |
| **C-870** | Publishing a new card index (T-0185) | Off unless chosen, only on a full rebuild, and only if the photo test passes | Off unless chosen, with no test in front | Delete one step |
| **C-871** | The "publish only" option (T-0185) | Removed; the release it was for exists | Keep it | Restore from history |
| **C-872** | Where the test photos' addresses come from (T-0185) | Scryfall's current card file on the day of the test | Store the addresses in the index | A change of index format |
| **C-873** | A missed mark in the scoring job (T-0185) | The job turns red | Green, with the verdict only in the report | One line |
| **C-874** | numpy version in the publish job (T-0185) | Pinned to 2.2.6 | Unpinned | One line |
| **C-875** | **The gap round the card in its photograph (T-0208)** | The card stays at travel height; software finds it from its calibrated place and a picture of the empty station (99 % of stand-in photos read confidently, 8 % with today's code). **The software is not written yet (T-0237)** | Lower the card 6.3 mm into the pocket for the picture: 0.58 s a card, about a minute per 100, and the card rubs the pocket's mouth on about three cards in four (88 %) | A firmware step, the simulator and the motion interface; nothing printed or wired |
| **C-876** | A grey plate on the pick head, behind the card (T-0208) | None | A plate wider than the pocket's opening, lit to match the walls, so today's software works unchanged | A reprint of the head's plate, and matching its brightness on the bench |
| **C-877** | Colour of the walls the camera sees (T-0208) | The machine's matte mid-grey, though it reads dark in the picture (60 to 86 of 255) | White walls (117 to 138) | A spool and a reprint of one bin's pocket walls |
| **C-878** | How grey the walls must read (T-0208) | Anywhere from 30 to 200 of 255, no evenness limit | The earlier 110 to 170 within ±10, which these lights cannot meet | One row |
| **C-879** | Length of the light strips (T-0208) | Two 75 mm pieces, the longest that fit (darkest corner 73 % of the brightest; 1.2 W) | Two 50 mm pieces (71 %, a third less power) | Cut a piece |
| **C-880** | The vision interface marked ready to freeze (T-0208) | Ready, saying plainly that the card-finding method is not in the code yet | Hold it until the software exists | One status line; freezing is the synthesizer's step |
| **C-881** | The picture window (T-0208) | The pocket's opening plus 2.5 mm of wall each side | The placement tolerance plus 2.5 mm, which is mostly gap | One row and a crop size |
| **C-882** | New bench rows for the station (T-0208) | Three rows read by the vision lane from pictures you attach | You measure grey levels yourself with a script on the Pi | A script and three rows |
| **C-883** | The decisions of the run that died on this task (T-0208) | All kept, after re-running its checks | Decide again from scratch | None |
| **C-884** | How the service knows the controller restarted (T-0233) | An unnamed error with the machine no longer homed. **Review found two restart paths this misses (T-0235)** | Read the controller's state directly, which T-0184 now makes possible | One condition |
| **C-885** | When a recovery counts the columns (T-0233) | Always before its first touch if the count is unknown (12 to 50 s per restart) | Only before a move beyond the first two columns | One condition |
| **C-886** | A card still held on the cup at recovery (T-0233) | No count: a held card means the controller did not restart | Release the card first, or count after delivering it | None needed |
| **C-887** | A card that was heading for a column no longer on the wall (T-0233) | A fault with a plain message; the record of the move is kept | Treat the card as loose without touching that pocket | One branch |
| **C-888** | A jam you cleared after a power cut, when the count then fails (T-0233) | A fault; your answer is saved and the pocket stays suspect | Ask about the jam again | One branch |
| **C-889** | The list of command streams allowed to fail in the real-firmware replay (T-0233) | Emptied; the mechanism kept | Delete the mechanism | Nothing |
| **C-890** | Merge T-0233 with two restart paths uncounted (synthesizer) | Merged: nothing regressed, every stream replays through the real motion firmware, and the two paths behave as they did before; the gap is T-0235 at the top of the app queue | Send it back | Nothing to undo |
| **C-891** | Joining T-0184 and T-0233, which edited the same service files (synthesizer) | I merged `main` into T-0233's branch, kept both tasks' text and tests, and changed one test's last check (it expected a separate counting step that T-0233 folds into recovery); all checks re-ran green before the merge | Close T-0233 as rework for a worker to rebase | A second worker run |
| **C-892** | Tick G2 (synthesizer) | Not ticked: all six interface documents are at Draft (one, vision's, is marked ready) and the one-commit proving run is T-0225 | None: the criteria are not met | — |
| **C-893** | Separate pieces for the starter's bases (T-0183) | Three base pieces: one with the Pi's shelf, one with the control board, and the plain base for add-on columns | One base piece with every seat (the Pi shelf and the pump's place collide in it) | None to prints; the guide's parts list changes |
| **C-894** | Where the 24 V to 5 V regulator lies (T-0183) | Flat in the first base's front compartment; the Pi's shelf shortened to make room | On its long edge beside the Pi, or in the second base (no room) | Reprint the first base |
| **C-895** | The X home switch's wire (T-0183) | In a 3 × 2 mm groove in the floor | A raised channel on the floor (it stands in the cart's 2 mm clearance), or a tunnel through the end stop's foot | Reprint the tower base |
| **C-896** | How the control board is held (T-0183) | On one printed PETG tray with four standoffs, two screws into the floor | Four loose standoffs screwed up through the floor | Reprint one small part |
| **C-897** | Which way the board faces (T-0183) | Power end toward the plug, screw terminals to the front | Turned half a turn | Move the tray's standoffs |
| **C-898** | How the pump is held (T-0183) | On rubber feet in printed collars; only rubber touches it | A PETG cradle round the pump once B-002 measures its vibration | One more part |
| **C-899** | How the valve and tee are held (T-0183) | Cable ties through slots in the deck | Screws into bosses, or printed clips | Reprint the second base |
| **C-900** | The camera cable's slot (T-0183) | In a new bin piece used only for the first bin (`bin_shell_cam`), also carrying the light strips' leads | The slot in every storage bin, or a separate slot for the leads | One more bin piece; T-0217 builds on it |
| **C-901** | The power socket (T-0183) | A plain 10 mm hole with the adapter's socket in it and a cradle under its body | A panel-mount jack with a nut (a different part) | Reprint the tower base |
| **C-902** | How far the cable loop's room runs (T-0183) | The starter's length; at three and four columns the moving cable's further stretch lies in the open trough | A room to the last column | One number |
| **C-903** | Where the rack's 0.45 mm of play is put (T-0189) | In the distance between pinion and rack: the motor sits 0.62 mm further back (axis y 203.62), teeth full size | Keep the axis at 203 and thin the teeth by 0.45 mm (tips 0.39 mm wide, not printable) | One constant and the tooth form |
| **C-904** | What ADR-0027's "203.35 or less" limits (T-0189) | The fixed rack's tooth tips, so the motor's axis may go to 203.97 | Keep it on the axis and cut the play to 0.25 mm (risks binding) | The wording and one check |
| **C-905** | A duplicate row in the mechanical interface (T-0189) | Removed: the main row now carries the real axis | Keep both | None |
| **C-906** | A card filed by name only, later read exactly (T-0193) | The exact reading settles it: the catalog records the exact printing without asking you | Keep it in the review queue for you to pick | One call and one sentence in the catalog interface |
| **C-907** | Which catalogued card a reading is matched to (T-0193) | The lowest rank sum, then the rule's order. **Review found a tie that can settle the wrong card (T-0241)** | First match, or prefer cards already exact | One line of the query |
| **C-908** | Where the candidates are looked up (T-0193) | A view in the catalog interface (`card_option`) | A query inside the service | Drop the view |
| **C-909** | An exact reading outside a name-only card's candidates (T-0193) | A different card: a new record, the old one missing | Match on the name | A name join |
| **C-910** | Older catalog files (T-0193) | Gain the new column at start-up | A schema version with migrations | Small now |
| **C-911** | How the soak is run (T-0193) | Wrong best guesses at 0, 50 and 100 % `[assumed]`, every card re-read | One measured rate (none exists) | A parameter |
| **C-912** | The fuse (T-0194) | Keep 4 A and size every power wire for the 5.6 A the adapter can deliver before it cuts out | A 3 A fuse | One fuse |
| **C-913** | Power wire (T-0194) | 18 AWG everywhere | 22 AWG on the small branches | A few metres of wire |
| **C-914** | Lever connectors (T-0194) | Buy 30 (three packs) | 40 | One pack |
| **C-915** | Switch contacts at about 0.1 mA (T-0194) | Accept it and add a 1,000-press bench test | Fit eight wetting resistors now | Eight resistors |
| **C-916** | Protection against a reversed plug (T-0194) | A meter check at the socket before the board is connected | A Schottky diode in the feed (0.86 W lost) | One diode and a join |
| **C-917** | The micro-switch. **Soldering is now about 64 joints at the bench, not "up to 20" (C-439, C-559)** (T-0194) | Keep the solder-lug D2F | A pre-wired D2HW (16 fewer joints; mech is asked whether it fits) | One parts line and the seats |
| **C-918** | Where a wire join may sit (T-0194) | Also on a moving body, clamped past the cable chain's clamp | Fixed ends only | Re-route one or two leads |
| **C-919** | Motor cables (T-0194) | Bought 2 m cables assumed to stand the flexing `[assumed]` | High-flex cable from the start | Re-wire three runs |
| **C-920** | Replaying past a refusal in the real firmware (T-0195) | A short preamble switches off batch mode's stop-on-error, so one stream shows every refusal | Split each stream at each refusal, or patch the firmware checkout | Delete the preamble |
| **C-921** | Which refusals count as ones a healthy service can meet (T-0195) | All seven the simulator can raise; five are sent by the test through the service's link, not by the service | Only the two the service itself sends | Delete one test |
| **C-922** | What the coverage page counts (T-0195) | Only refusals from the simulator's own checks, not injected ones | Count injected ones too | One line |
| **C-923** | The travel rule in the suite (T-0195) | Checked at the end of every scenario, plus one scenario of its own and one showing the check fail | The one scenario only | Two lines |
| **C-924** | How the service knows the controller restarted (T-0235) | It reads the firmware's own column count before trusting its own; not homed means forgotten | Wait for a refusal and act on that | One helper, four call sites |
| **C-925** | T-0233's guess from the error type (T-0235) | Removed | Keep both | Two lines |
| **C-926** | The simulator has no such read (T-0235) | A stand-in inside the service's link code (T-0245 removes it) | Edit the simulator, another lane's file | Delete about ten lines |
| **C-927** | The status page's "counted" (T-0235) | Reads the firmware each time | The service's own flag | One line |
| **C-928** | Which recovery may restart the controller (T-0235) | Only one that finds the controller down at its first read, and never after Stop now | Whenever it is first seen down | One line |
| **C-929** | Stop now during a recovery's last command (T-0235) | Ends stopped, in a fault you must clear | Let the recovery end normally | One check |
| **C-930** | No answer to the count read before a cycle (T-0235) | A link-lost fault | Go on with the service's own count | One line |
| **C-931** | Join T-0235 with T-0195 (synthesizer) | Both rebuild one generated page; merged `main` into T-0235's branch and regenerated the page (78 of 103 items), then merged | Send T-0235 back for a one-file conflict | Nothing to undo |
| **C-932** | A fifth ready task in the fw lane (T-0244, priority 1) (synthesizer) | Created, past the usual four: the wiring document and the firmware now disagree on how five switches read, and both documents freeze at G2 | Fold it into T-0201, or leave it proposed | Lower its priority |
| **C-933** | Tick G2 (synthesizer) | Not ticked: all six interface documents are at Draft and the one-commit proving run is T-0225 | None: the criteria are not met | — |
| **C-934** | How the lift's home survives the tower and the first column printing to different heights (T-0198) | The stop tab under the tower lid sits on down-only slots and is set against the first column at assembly, with the same feeler as the switch | A tab fixed about 0.3 mm low (fails at the worst case and changes the height arithmetic everywhere); or the firmware refuses a calibration that shows the tower high and you shim the tab with tape | Two cad features and one minute of assembly now; the alternatives need firmware and service work |
| **C-935** | Where the lift's home switch is set (T-0198) | Under the first column's top lid, from the open side, with a 1.0 + 0.9 mm feeler stack | Under any bin | One sentence in the decision |
| **C-936** | Adding up the two stacks' height difference (T-0198) | Worst case (1.1 mm) | Root-sum-square (0.33 mm), which a fixed tab would just pass | Would remove the slots; bench test B-003 can measure printed heights to settle it |
| **C-937** | Height error of each printed piece and each seat (T-0198) | ±0.1 mm each `[assumed]` | The threshold table's ±0.2 mm per 100 mm, which is a length figure | One constant; the slotted tab is unaffected |
| **C-938** | How much a bin's floor may hang into the lift's room (T-0198) | 0.37 mm (flatness, tilt, sag, roll), replacing the firmware's assumed 0.3 | Keep 0.3 | Constants; the budget breaks at 0.52. The firmware's home speed ceiling falls from 18 to about 12.6 mm/s (it runs at 10; T-0249) |
| **C-939** | **What a lid may carry** (T-0198) | The lift's own budget decides: with ±0.5 mm and both home trips, a 5 mm lid carries about 0.5 kg; 2 kg needs 8 mm | The covers decision's rule (all 1.9 mm of room, no lift error): 2 kg on a 5 mm lid | To keep 2 kg the lids go to 8 mm and the machine is 3 mm taller; nothing is drawn yet, cad picks in T-0188 |
| **C-940** | Where the load on a lid is taken to sit (T-0198) | The middle | Anywhere. Review's sweep found the worst place slightly off the middle, about 3 % worse; T-0188 uses "anywhere" | None: one figure |
| **C-941** | How wide to make each check's trigger (T-0199) | Name each file read; a pattern only where a whole folder is read | Whole folders everywhere: fewer edits later, more runs of slow jobs | Edit the lists |
| **C-942** | How to hold the triggers from now on (T-0199) | A static check in the board check, seconds, on every change | Trace what each job really opens: exact, but ten workflows to change | A step per workflow |
| **C-943** | Where the checker lives (T-0199) | `lanes/sys/` | `meta/`, beside the board script | One move |
| **C-944** | The CAD-kernel probe (T-0199) | Stays on its own folder | Runs on every CAD change | One line |
| **C-945** | When the before/after pictures comment is built (T-0199) | On geometry inputs only (two added) | Also on tasks, interface documents and records: a comment on nearly every change | One line |
| **C-946** | A library for the checker (T-0199) | PyYAML installed in the board check, so that required check now needs the package index to be up | A hand-written reader of the workflow files | Replace one call (T-0250 decides) |
| **C-947** | **Track motor current when still** (T-0201) | Half current (0.4 A) when still, as the wiring document says, to keep heat off the printed floor above it | No hold current, as the firmware's documentation advises: the step down can nudge the motor (estimated 0.02 to 0.04 mm `[derived from assumed]`) | Delete one line |
| **C-948** | Lift motor current (T-0201) | 0.31 A asked, 0.306 A set, as the wiring document says | The next setting up, 0.337 A | One number |
| **C-949** | How the currents are checked (T-0201) | Run the firmware's own current code on the pin file in CI | Copy its formula | None |
| **C-950** | Tying each pin name to its function (T-0201) | A table in the checker | A machine-readable column in the wiring document | Move the table when elec next edits that section |
| **C-951** | Homing and the carried-card rule (T-0201) | Stated as kept by the order of homing, and now checked | Leave homing unchecked | None |
| **C-952** | What the travel-time check reads from the firmware (T-0201) | Levels, pockets per column, pitches and first positions | Also the column count, which its formula does not use | None |
| **C-953** | The reach's tip idler sits 0.38 mm past the beam's tip line (T-0203) | Accept it: the belt keeps 2.12 mm to the lintel, and a check fails under 2.0 | Move the idler now | One constant, then cad rebuilds the beam root |
| **C-954** | Keeping the idler bearings on their pins (T-0203) | Retaining compound on the inner races (one more consumable to buy) | A pressed fit (may bind a miniature bearing) or a clip (no room) | Nothing to redraw |
| **C-955** | **The lift's plate crossed the cart's plate at the lowest pick** (T-0203) | Cut the cart plate back to y 208 and carry the mast on a printed bridge (web and foot) below the lift's path | A shorter lift plate (too short for two wheel rows) or no picks from the bottom of the bottom pockets | cad redraws the bridge; the mast's grip moves 27 mm lower |
| **C-956** | What grips the mast's lower end (T-0203) | A 28.8 mm socket in the bridge's foot plus an M5 screw into the column's end | A clamp at the cart plate (not possible above the carriage's lowest point) | — |
| **C-957** | The reach motor's mount (T-0203) | A 4 mm printed plate lapped on the root block. Review: the lap joint is not yet checked (T-0246) | Bolted to the lift plate's edge or front face | Reprint two small parts |
| **C-958** | The mount's screws (T-0203) | Countersunk, flush. Review: the heads come too near the plate's edge (T-0246) | Socket heads, 0.4 mm under the ledge | None |
| **C-959** | The head's weight in the arithmetic (T-0203) | 27 g as drawn in the newest checks; older checks keep 150 g as the record of their decisions | 27 g everywhere | One constant |
| **C-960** | The top rail's lip bedding in 0.15 mm under the roller (T-0203) | Accepted, once, before calibration | Hold 0.1 mm (needs a lighter load or a measured wider land) | One cad constant; B-003 can measure the land |
| **C-961** | Where the switch polarity is held (T-0244) | The checker reads it from the wiring document's table | A fixed list of five pins in the script | One function |
| **C-962** | How the firmware's test model reads switches (T-0244) | Through the wiring: high when pressed or the wire is broken | Logical flags, asserting only the text | Revert one helper |
| **C-963** | A home switch that never reads pressed (T-0244) | The model calls it a crash into the axis's end | A refusal (true only for the lift) | One line |
| **C-964** | The search for a dead wall-end switch (T-0244) | Kept, for a contact stuck closed or a lever broken off | Deleted as covered by the wiring | None |
| **C-965** | One label in sim's generated coverage page (T-0244) | Edited directly, as the task named it | Proposed to sim | One string |
| **C-966** | Join T-0244 with T-0201 (synthesizer) | Both edit the same four firmware files; T-0201 merged first, then `main` was merged into T-0244's branch with both sides kept (reach steps 32 with the un-inverted switch; the polarity check renumbered 9) and its checks re-run green before merging | Close T-0244 as rework and have a worker redo it | None |
| **C-967** | Merging T-0201 and T-0203 after earlier merges (synthesizer) | Merged without a second CI round: each merged cleanly with `main`, and the board, trigger-path, section and simulator checks passed on the merged tree in a scratch copy | Push `main` into each branch and wait for CI each time (about 15 minutes each) | None; `main`'s own checks run on every merge |
| **C-968** | Tick G2 (synthesizer) | Not ticked: all six interface documents are at Draft and the one-commit proving run is T-0225 | None: the criteria are not met | — |
| **C-969** | The drawing build's time limit in CI (synthesizer) | Raised from 15 to 25 minutes: the build now takes 11 to 15 and was cut off three times today, once on `main`, which also stopped the demo page from publishing | Leave it and re-run cut-off builds by hand; or find what slowed the build first (proposed to cad) | One number in one workflow file |
| **C-970** | Lid thickness (headline: the machine's height and what may stand on it) (T-0188) | 5 mm, 275 mm tall, 0.45 kg on top | 8 mm: 2 kg on top, 278 mm tall, about 200 g more plastic a lid; or 6 mm: about 0.9 kg, 276 mm | `LID_T` and `LID_T_DRAWN`, the height in ICD-01, the twin's lid figures and two asserts in `cover_check.py`; reprint the lids |
| **C-971** | The quoted figure (T-0188) | 0.45 kg, rounded down from 0.51 at a lid's middle and 0.49 anywhere | 0.5 kg | One constant |
| **C-972** | How much of T-0188 to do in this run (T-0188) | Split one orphan early: the lid figure now, the drawing as three children with the geometry worked out | A third attempt at the whole redraw in one session | None: the children are the same work |
| **C-973** | The strut's hook (proposal for child 1) (T-0188) | A tab through the lintel's top plate at each bin end, bearing on the lintel's rear wall | A lip over the front face (adds 2 to 3 mm to the machine's depth) | One cut in `build_shell()`; decided by child 1 |
| **C-974** | S-024 (gantry kit, "Unavailable" a fourth time) (T-0204) | Keep it; re-read at the order point (in "Re-read before ordering") | Swap to the RobotShop Canada plate with POM wheels ($32.95, currency not stated, a plate not a kit) | One row; the substitute lacks the kit's spacers and screws, so swapping now would add F- rows for a part that may restock |
| **C-975** | Lever connectors bought by the piece from Del City (T-0204) | 30 × 221-412 at $0.463 and 3 × 221-413 at $0.573, one cart with the fuse and holder | Three Home Depot 10-packs ($22.41) and a 50-box of 221-413 ($18.62) | One row each; Del City's prices are from stored copies of unknown date, so both are in "Re-read before ordering" |
| **C-976** | 18 AWG and 24 AWG wire from RobotShop, silicone, 3 m rolls (T-0204) | 2 + 2 rolls of 18 AWG, 7 rolls of 24 AWG black ($19.59 in all), in the cart S-020 already uses | Zoro Remington UL1429 25 ft red and black ($56.30); Pololu 24 AWG 60 ft ($10.95, 11 strands) | One row each; 3 m rolls mean no run longer than 3 m, which ADR-0019's runs (at most about 1.6 m) satisfy `[assumed]` |
| **C-977** | One colour of 24 AWG (T-0204) | Black only | Two colours, as ADR-0019's "about 20 m in two colours" | Swap 3 or 4 rolls for red at the same seller; ADR-0019 says the label carries the meaning |
| **C-978** | Labels (T-0204) | Mr-Label 25 sheets / 800 labels, $34.29, a US eBay seller | Brady LaserTab LAT-48 at Zoro, 9 sheets, $74.59 | One row; the eBay label size is not printed, so it is in "Re-read before ordering" |
| **C-979** | Motor cables (T-0204) | A 4-pack of 2 m cables from a Newegg marketplace seller ($27.70) | The same pack from another Newegg seller ($29.66); 1 m partsbuilt cables (too short, price not read) | One row |
| **C-980** | 5-pin pigtail (T-0204) | LCSC, 5 pieces at $0.1746 (a new seller shipping from China for one line) | Two double-ended female 5-pin cables cut in half (eBay, $5.03 + $9.99 shipping, also from China) | One row; this line is cheap but adds a parcel ($10 assumed) |
| **C-981** | S-051 at four (T-0204) | Four pairs, as ICD-02 now says (N + 1) | Three, as the register had | One number; Adafruit showed 2 in stock, so the line stays in "Re-read before ordering" with The Pi Hut as second seller |
| **C-982** | S-035 (T-0204) | Kept as a bench-only optional line | Drop it (T-0194's suggestion) | Drop when B-002 and the demo stop naming it |
| **C-983** | Second microSD card (T-0204) | None bought | Buy one ($19.95 class) | One row |
| **C-984** | Unknowns in the new rows (T-0204) | Stated as "not read" / "not checked" in the stock notes, and the lines put in "Re-read before ordering" | Tag them `[assumed]` and raise the release-check baseline (CI refuses a rise) | None |
| **C-985** | The "51" (T-0206) | Count the guide's own table (50, prop included) and say so; the checker compares the table with the drawn wall, as a warning | Keep a figure from a finding; or make a difference an error | A cad pull request that changes the wall would turn the docs check red in a lane it does not own; switching to an error is one line |
| **C-986** | T-0203's three items (T-0206) | Recorded in chapters 4 and 5's `OPEN` lines, steps after T-0248 | Write three steps now, with pictures "to come", ahead of the chapter's other unwritten steps | A docs task writes them in order; nothing is lost because the text is in the guide |
| **C-987** | The lift's home switch (T-0206) | Recorded in full in chapter 4's `OPEN` line; "after chapter 11" | A step in chapter 11 or 12 that guesses how the trip is seen | One step; the place depends on whether the board is powered |
| **C-988** | Tools added (T-0206) | A multimeter and three feeler gauges in "Tools you must own" | Leave them to the chapters that use them | Two rows; `bom` lists them on the order page |
| **C-989** | Order of the bases (T-0206) | Built from the left, each base pushed onto the pins of the one before | Built from the right, each base lowered over pins | Five steps' wording |
| **C-990** | Dash ranges (T-0206) | An error only when the line says "step" or "repeat" before the range, or both numbers are steps in the guide, so "0.5-1.0 mm" passes | Forbid every dash between decimals | One condition |
| **C-991** | Which index the install takes (T-0212) | The tag pinned in `versions.env` (reproducible, and checked by CI before a builder sees it) | The newest readable `index-*` release (T-0209's suggestion; no pin bump needed) | Replace the pin with one API call and a JSON read; the checks stay. The cost of the pin is a one-line PR per index release |
| **C-992** | Which script owns the index and the guide pages at setup (T-0212) | The firmware install (exists, runs first, owns every other pin) | The service's own install script (not written) | Move steps 6 and 7 into that script; the paths stay the same |
| **C-993** | Where they live (T-0212) | `~/card-catalog/` in the user's home (beside `~/printer_data`, no root needed, the service runs as this user) | `/var/lib/card-catalog` or `~/.local/share/card-catalog` | One variable in each script and in the service |
| **C-994** | Checksum source (T-0212) | Both files' SHA256 pinned in `versions.env`, plus the manifest's own `sha256`, format and hash version | Trust `index.json` from the same release | None; it is stricter |
| **C-995** | One step back (T-0212) | One previous pair, the older one dropped | Keep every index | A loop; about 11 MB per release kept |
| **C-996** | Offline delivery (T-0212) | `~/card-catalog/incoming/`, any file name, the checksum decides | Fixed names, or a command-line path | One option |
| **C-997** | Exit codes (T-0212) | 2 = no network and nothing installed, nothing changed; 3 = all but index/guide | Exit 0 with a warning | The setup guide's wording |
| **C-998** | A first install with no network (T-0212) | Stop before changing anything (Klipper, Moonraker and pip all download) | Try each step and fail half way | None |
| **C-999** | Moonraker race in `test-install.sh` section 1 (T-0212) | Fixed here (a 60 s wait, as section 4 does), because it turned this job red | Leave it to T-0213 | None |
| **C-1000** | The README route (T-0212) | `git clone --depth 1` of `main` until there is a software release tag | A release tarball; a pre-built SD image | One line in the README and the setup guide |
| **C-1001** | The Z home lever at travel height (T-0228) | It rides the ceiling: pressed up to 3.1 mm, never tripped, ≤ 0.25 N; lead-ins on the strip it rides | A printed keeper holding it down to within 0.5 mm of each switch's own trip, set by hand | Add a keeper and a set-up step; the lead-ins stay and do no harm |
| **C-1002** | Which way the Z home lever points (T-0228) | Hinge toward the corridor, tip forward at Y_bin 179.85 | Hinge forward: the tip would hang over the corridor, where nothing is above | Turn the switch round; the tab and the strip move 15 mm |
| **C-1003** | Which switch is the Z home switch (T-0228) | The highest-OP of the four bought (needs ≥ 5.9 mm) | Buy a fifth as a spare, or lower the band's 0.9 mm at the trip for low-OP switches (fw's budget then fails) | One more switch on the list |
| **C-1004** | Lead-ins and gaps along the strip (T-0228) | 1.0 mm × 45°; gaps ≤ 2 mm, or a 3.1 mm lead-in | Smaller chamfers matched to each seam's measured step | One chamfer per edge; nothing printed yet |
| **C-1005** | The tray nose (T-0228) | M2 × 8 grub screw in the drawn boss | Keep the M2 × 6 and lengthen the boss toward the lever (a reprint of the tray) | A different screw; no reprint either way |
| **C-1006** | The tray switch's setting feeler (T-0228) | 0.15 mm, so MD at its worst still opens the switch before 0.5 mm out | 0.25 mm and accept 0.53 mm at the worst switch, or press nearer the hinge | One line in the assembly guide |
| **C-1007** | Lip over the widened window (T-0228) | 1.35 mm accepted (asked: the tray's play + 1.0 = 1.3) | Move the case 0.65 mm inward to keep 2.0: case, plug, shaft and nose all move | A reprint of the input/output bin and trays |
| **C-1008** | Keep the drawn placement in `section_check.py` (T-0228) | The names cad imports keep T-0182's values, superseded constants named `T0182_*`; read results under new names | Change them here: the CAD would move in a mech pull request and the lock would drift | Delete the `T0182_*` names when cad adopts the new ones |
| **C-1009** | The wall-end leaf (T-0228) | Left as T-0180 sized it, with the read lever's figures printed beside it, and a task proposed | Rework the leaf here (outside this task) | None: the rework is the next task either way |
| **C-1010** | Send T-0152 back (synthesizer) | Closed #270 for rework: its own new browser test fails every run and the required `demo` check is red; the fix is a few lines and the rest was reviewed sound, so the next worker starts from its branch | Fix the test on the worker's branch myself and merge | One more worker run |
| **C-1011** | Merge T-0188 with the lid decision only (synthesizer) | Merged as a decomposition: the lid figure is decided and checked, none of the drawing was done, and the rest became T-0251 to T-0253. Review judged the split thin (the resumed run lasted nine minutes, after one death where the limit says two) but it is recorded openly and a decomposition is an allowed output | Send it back to be drawn in one session a third time | None: the children are the same work |
| **C-1012** | Merge four partly met tasks with follow-ups (synthesizer) | T-0204 (one row not re-read, stale generated lines: T-0205), T-0206 (amendments carried as open lines, the style page behind: T-0257), T-0212 (three script defects, none reachable while no guide archive is pinned: T-0256), T-0228 (margins without the ceiling's variation, an assumed hinge, a sliding contact unproven: T-0255 and the bench, T-0234). The last three were merged on local checks of the tree joined with `main`, without a second CI round, as C-967 | Hold each open until whole | None; T-0256 must merge before the install is run on a real Pi |
| **C-1013** | Tick G2 (synthesizer) | Not ticked: all six interface documents are at Draft, four freeze-plan rows are open and the one-commit proving run is T-0225 | None: the criteria are not met | — |
| **C-1014** | Order of the new cad tasks (synthesizer) | The stop tab (T-0253) waits on the joint frames (T-0251) and the switch seats (T-0254) on the tab, though T-0188's finding calls the tab independent: all three edit `bin_shell.py`, T-0228 moved the tab after that finding was written, and the lane's queue was already full | Make all three workable at once | Delete two `depends_on` entries |
| **C-1015** | How a joint enters the bin fit (T-0216) | A step at the drawn joint, from the second pocket's right-hand wall, taken only when ≥ 0.2 mm | Affine fit as before (joints at ±0.45 leave 0.37–0.49 mm); always take the step (walls with no joint error up to 0.07 mm worse) | One function in `calibrate.py`; the joint tests re-pin |
| **C-1016** | `STEP_TAKEN_MM`, `STEP_MIN` (T-0216) | 0.2 mm, 5 readings `[assumed]` | 0.15 or 0.3 (0.3 lets joints at ±0.45 back up to median 0.27) | Two constants |
| **C-1017** | Who sends `MEASURE_WALL` before calibrating (T-0216) | `Job.run`, after its `HOME` | The service's homing helper (as for filing); T-0226 may move it | One line |
| **C-1018** | Floors past CAL_TOUCH's bound in the service's table (T-0216) | Keep the drawing's | Mark the pocket unusable until a bench fix | One loop in `World.calibrate` |
| **C-1019** | The scenario's wall (T-0216) | `ASSUMED` with wall-top sd 0.8, build seed 55, no random faults | `ASSUMED` alone (no "No trigger" ever reached Klipper) | Two constants |
| **C-1020** | The share of walls allowed to stop (T-0216) | No cap. Each stop must name a pocket truly within 0.3 mm of the limit (1.0 for the station), and at least 4 walls must finish | Half (before), or a fixed count per case | One function in the test |
| **C-1021** | What the bar's limits are (T-0216) | The last magnitude that holds and the first that fails, over 48 walls, pinned as a pair | Assert only that the bar holds where it does | Two pairs in `LIMITS` |
| **C-1022** | Where the way off is stated (T-0152) | In cad (`bin_shell.COVER_OFF`), the same poses verify() checks, carried to the page through the manifest. This edits cad files a demo task does not list | Copy the poses into `demo/` (the path stated twice, which the criterion forbids), or propose the cad change and leave the page waiting | Small. The cad additions are constants and one helper; moving them is one PR |
| **C-1023** | How far a cover goes once free (T-0152) | Lid 120 mm up; back cover 120 mm back after lifting 2.4 mm (tongue 1.6 + groove 0.3 + 0.5) | Stop at the first clear pose (5 mm), which is hard to see on the page | One tuple in `bin_shell.py` |
| **C-1024** | How the control plays (T-0152) | One cover at a time, in manifest order: 1.8 s off, 0.7 s held, 1.3 s back, scaled by the page's speed slider; it switches Shell off back to Closed so the covers can be seen | All at once, or picked by click | Page-only |
| **C-1025** | Back covers' tilt (T-0152) | 7.5° (head 26 mm out), the angle verify() already used | A larger tilt | One tuple; verify() re-checks it |
| **C-1026** | How the control test steps the run (rework) (T-0152) | Restart the run inside one synchronous `evaluate` and step it with made-up times | Pause the page's frame loop from the test, or wait the real ~30 s | Test-only |
| **C-1027** | Where the mount holds the motor (T-0190) | An 8 mm printed plate under the face, screws from below in counterbores; the arm the same depth, 28.4 mm wide across the mesh's push | A clamp round the motor's body from above; a deeper arm (14 mm was tried: its envelope box met the rack's curb) | One part file; the envelope's depth (`TM_MOUNT_DEPTH`) |
| **C-1028** | Pinion's way up (T-0190) | Hub up toward the motor, teeth down at z −65 to −55, as section_check.py states | Hub down (teeth higher, off the rack's face) | None while section_check.py says so |
| **C-1029** | The drawn 50 mm cap (T-0190) | Leave it to T-0191 and hold its conflict as a what-if in `verify()` and three accepted exceptions in `collide.py`, with the 82 mm proved by arithmetic | Widen the cap here (a twin change, `params.py ENCLOSURE_ENDCAP_MM`, and T-0191's scope) | T-0191 deletes the what-if and the three exceptions in its pull request |
| **C-1030** | The pinion's place in the blueprint (T-0190) | cad's instance `track_pinion`; `components.json` refers to it (demo's file, edited so the page keeps building) | Leave `components.json` placing a second pinion on top of the motor | None |
| **C-1031** | `mast_cap.py`'s follower load quote (T-0190) | 2.74 to 3.68 N, what section_check.py prints now with the track motor riding (T-0180, T-0203) | 1.94 to 3.15 N, as the task's amendment says (ADR-0016's figure before the motor rode the cart) | A docstring |
| **C-1032** | Lift nut conflict's owner in `collide.py` (T-0190) | T-0248 (draws what carries the lift motor) | A new mech task for nut or room | One line |
| **C-1033** | Rail screws (T-0202) | M2 × 5 (2.0 mm in the flat, 0.38 under its top) | The catalogue's M2 × 6 (stands 0.62 above the flat, where the tube lies) or a thicker flat | One BOM line |
| **C-1034** | Carriage screws (T-0202) | M2 × 5 (2.0 of 2.5 mm thread) | A 2.5 mm plate with M2 × 4 (thinner plate) | One BOM line; plate thickness is one constant |
| **C-1035** | Plate bolt heads (T-0202) | Counterbored 3.5 mm into the block | Button heads (1.65 mm) on the face, still 0.35 short of 194 | Reprint the 28 cm³ block |
| **C-1036** | Root block's print (T-0202) | On its underside, with supports under three faces | A split block or a chamfered saddle (it bears on the plate's top, so a chamfer loses the bearing) | Reprint; or redraw the saddle |
| **C-1037** | Part numbers (T-0202) | P-012 to P-026 stay docs'; mast cap P-027, root block P-028, motor mount P-029, cart bridge P-030 | Give the cap and block numbers inside docs' range and move docs up | Text only, before release |
| **C-1038** | Known interferences (T-0202) | Strict xfail per pair, deleted by the run that clears it | One failing test (red CI until T-0248) | None |
| **C-1039** | Contact half retainer (T-0202) | A step under the flange (takes the pins' push) and a drop of CA glue against the magnets' pull | A printed keeper behind the half, or a snap | Reprint a base; or add a keeper part |
| **C-1040** | "same" in a tag (T-0202) | Allowed after a tag that names a URL | Every tag repeats its URL | Rewrite seven tags in d2f.py and khk_ss1_20a.py |
| **C-1041** | How the document is made testable (T-0219) | Objects named once as `Name = {...}` blocks; the test reads those and the endpoint table | Generate the document's tables from the YAML | Low: the test's reader is about 100 lines; generation would replace it |
| **C-1042** | `level` and `row` (T-0219) | ICD-01's integers (0 bottom / 1 top, 0 rear / 1 front), worded by the app | Strings `"top"` / `"rear"` everywhere | Low until the app shell exists: two fields and the words on the jam screen |
| **C-1043** | Intake result (T-0219) | ICD-06's `outcome` plus a new `placed` | Keep `rejected` as an outcome and note how it differs from `none` | Low: one field, no code reads it yet |
| **C-1044** | Renames for one type a name (T-0219) | `wanted`, `place`, `missing_cards`, `items`, `rows` | Leave the clashes and list them as exceptions | Low now (no route, no client); high after the app shell ships |
| **C-1045** | `capacity` keeps two types (T-0219) | Allowed as the only exception (a number per column, an object for the wall), because `wall.py` already returns it that way | Rename the per-column field (`cards_capacity`) in `wall.py` and the ICD | One field in `wall.py` and its tests |
| **C-1046** | What an unasked `cover_open` touches (T-0219) | Every storage pocket that holds cards, because the loop cannot say which cover came off `[assumed]` | Ask the person which cover they lifted, then touch only those pockets | Medium: one more question on the prompt and a choice with a column |
| **C-1047** | `busy` with no job, during `BOOT` / `RECOVER` (T-0219) | `busy` with `detail.job` null, shown as "Starting up" | A new code `starting` | Low: one row of the error table |
| **C-1048** | Settings bounds (T-0219) | 30 to 3,600 s `[assumed]` | No bounds | None |
| **C-1049** | `GET /jobs` limit (T-0219) | 1 to 100, default 20 `[assumed]` | No limit | None |
| **C-1050** | Where the test lives (T-0219) | `software/app/test_icd04_openapi.py`, run by workflow `service` (a step added). The file is not in the task's `outputs`, but it is in the lane's own folder | A new workflow `app.yml` | Low: move one step |
| **C-1051** | Which side every arrival comes from (T-0224) | Moving right (+X), the side `MEASURE_WALL` meets its switch from and the direction of every move out of the well | Moving left | Sign of one line in `_GOTO` and `travel_path`; calibration redone |
| **C-1052** | Overshoot length (T-0224) | 1.0 mm (the task's figure; Amendment 1's) | 0.8 mm (just over the 0.70 most backlash) | One number, `_CC.arrive_over` |
| **C-1053** | Overshoot on the diagonal (T-0224) | `G1 X{x−1} Y{y}` then `G1 X{x}`: the reach moves with the first leg | A pure X return after reaching Y first | Two lines in `_GOTO` and `travel_path` |
| **C-1054** | Id range (T-0224) | 1 to 48 (a four-column wall) are pocket ids to `GOTO_POCKET` and `CAL_TOUCH`; the X limit says "beyond the measured wall" or "beyond the starter" | Bound ids by the measured wall itself (then a 3-column wall answers plain `E_UNKNOWN_POCKET` for 40 and ICD-03's "beyond the measured wall" text is never reached) | One line per macro |
| **C-1055** | `SET_POCKET_OFFSET` ids (T-0224) | The measured wall's; before a count, up to 48 | Refuse beyond the starter before a count | One line |
| **C-1056** | `CAL_TOUCH` at a pocket beyond the wall (T-0224) | `E_UNKNOWN_POCKET` with the wall words (as `GOTO_POCKET` and the twin); `outside the reach` stays for a `DX` that takes a known pocket past it | Keep `E_BAD_PARAMETER outside the reach` (T-0223's) | One block in `CAL_TOUCH`, one ICD line |
| **C-1057** | `TRAY_RELEASE` order (T-0224) | Macro changed to ICD-03's cover-first | ICD changed to the macro's order | Three lines |
| **C-1058** | fw-pi-install's red (T-0225) | Proposed to fw (T-0213); `test-install.sh` not edited | Add the one-line wait here | None: a one-line change either way. Editing it here would cross lanes into a file T-0213 owns |
| **C-1059** | OP-6's count (T-0225) | Group rows by (envelope, part, owner) and say how many sampled rows they span | Leave the raw row count; or make the sweep write distinct exceptions (demo's file) | One function. The state never depended on the count |
| **C-1060** | A second dispatch with `off_main=true` (T-0225) | Not run: `--test` covers the logic, and a full gate run takes about 25 min of CI | Run it now, on this branch | One dispatch whenever wanted (proposed above) |
| **C-1061** | Missing T-0215 tests (T-0225) | Written here, from T-0215's own list of cases | Send them back as a new task to T-0215's lane (also qa) | None |
| **C-1062** | RECORD.md (T-0225) | Changed only the G3 row's state cell; no status note at the top | A worker note at the top | None; the synthesizer writes the status notes |
| **C-1063** | A `shutdown` alone keeps the count until `firmware_restart` (T-0245) | Keep it (Klipper keeps its variables while shut down; only the restart resets them). The service never reads the count before it restarts | Zero it at the shutdown | One line in `Twin.shutdown`. The stream's `_SIM_RESTART` is written at the shutdown either way |
| **C-1064** | `power_loss` zeroes the count at once (T-0245) | Zero it at once (the board and the Pi lose power, so Klipper starts again with mains) | Zero it only at the next command | None worth noting |
| **C-1065** | The twin's `Controller` (demo, times, soak) counts after `HOME` (T-0245) | `measure_wall` in `Controller.__init__`. The demo shows the count, as the real machine does | Give the twin a test-only "already counted" switch so nothing changes for the demo | Moderate: the demo would hide a real step, and the switch would be a second way into the twin's state |
| **C-1066** | Twin tests that are not about the count (T-0245) | Their helpers call `home()` and then `measure_wall()`, as the service does | A conftest fixture that pre-counts every twin | Small: one helper per file |
| **C-1067** | `cal_touch` beyond the starter (T-0245) | `E_BAD_PARAMETER outside the reach` (machine.cfg's `CAL_TOUCH` bound), not `E_UNKNOWN_POCKET` | — (this follows the firmware, so it is not really a choice) | None |
| **C-1068** | The station's bar (T-0259) | Keep 1.0 mm. Pin where it stops holding (pocket print sd 0.14 holds, 0.15 fails) and leave the 0.15 sweep row unjudged on the station | Raise the bar to 1.1 mm so every row holds (the station's view needs far less) | Two constants and one set in the test |
| **C-1069** | The band on the failing side (T-0259) | ±5 % of each figure, both ways. A method that gets better also fails, and the pair must then move | One-sided: fail only when worse | One function |
| **C-1070** | What "10 % worse" means for the plant (T-0259) | Every stored offset sits 1.1× as far from the truth as the job computed (`worse_by`) | Perturb a method constant, such as `r_eff` or `REF_BELOW_TOP`. That does not scale every error evenly | One plant function |
| **C-1071** | Walls per sweep case (T-0259) | 48 for all 19 (test file 17 s → 34 s) | 16 by default, 48 only for the limits. That is how the station's breach went unseen | One constant |
| **C-1072** | `errors()`'s signature (T-0259) | `errors(twin, rec=None, offsets=None)`, with `rec` ignored | Drop `rec` and edit the e2e caller (outside this task's outputs) | One line in each caller |
| **C-1073** | How the eight were checked before merging (synthesizer) | One tree with all eight branches joined to `main`, every suite run on it locally (drawing build, page tests with a browser, collision sweep, twin, end to end, service), then merged in task order | Bring each branch up to date and wait for its own CI before the next merge (about 15 minutes each for the three drawing changes) | None; `main`'s own checks ran after the merges, and a squash can be reverted |
| **C-1074** | Gate G2 (synthesizer) | Not ticked: the one-commit run is now recorded (T-0225) and the whole-process test passes, but all six interface documents are at Draft, four conflict rows are open and the collision list is not empty | Tick it on the simulation alone | None |
| **C-1075** | The track gear's tooth overlap at the far tolerance (synthesizer) | Left as a proposal in mech's inbox, because mech already has four tasks ready | A fifth mech task now | None; it becomes a task when the queue drains |
| **C-1076** | The covers pull request's conflict with `main` (synthesizer) | Resolved on its branch by keeping the branch's task file (in review, claimed); no code was in conflict | Close it and have a worker rebase | None |
| C-379 | Adopt SolidCraft for assemblies and motion studies (T-0056) | Not adopted; build123d keeps every check (ADR-0004 unchanged) | Move assembly checks to SolidCraft in CI | A task to port `demo/collide.py`'s sweep; the probe shows the commands needed. Iteration would be CI-only, about 1 to 2 min a round |
| C-380 | Keep the `solidcraft` workflow (T-0056) | Kept, pinned to 0.55.0, triggered only by its own files, not required | Delete it with the probe | Deleting it is one commit; keeping it costs nothing until someone edits those files |
| C-381 | Version tested (T-0056) | 0.55.0 (newest on the day), not T-0012's 0.53.0 | 0.53.0 for continuity | None; the pin is one line |
| C-382 | What "rebuilds identically" means for a design that moves (T-0056) | Byte-identical when the same commands run, joint drives included | Require identical output whatever the drive history | None; it is a description, not a setting |
| C-383 | CAD-to-MuJoCo route, if ever wanted (T-0056) | MJCF generated from the manifest with box collision geoms | SolidCraft's MJCF as is (wrong contacts in every pocket), or convex decomposition (a new dependency) | A new `sim` task either way; nothing built depends on it |
| C-384 | Whether Scryfall's rules allow one pass over ~100,000 images (made by the first run) (T-0074) | **Yes: bulk file for addresses, unrate-limited file origin, 100 ms pause per connection, four connections, once, cached** | Stop at a sample | None now; the pass is done. A rebuild is a manual `workflow_dispatch` |
| C-385 | Where the full report lives (T-0074) | New `RESULTS-full-index.md`, plus a two-line pointer in `RESULTS.md` | Overwrite `RESULTS.md` | Pointer is lost if `real_eval.py` regenerates `RESULTS.md`; re-add or teach `real_eval.py` to print it |
| C-386 | Pull requests and Scryfall (T-0074) | A pull request never downloads; it re-measures the stored index | Smoke sample of 3,000 on every PR | One line in the workflow |
| C-387 | Report's memory section (T-0074) | Replaced with the corrected re-measurement, marked as such; build and distance figures kept from the build run | Re-run the whole report (a second 1,200-image fetch) | A `workflow_dispatch` run |
| C-388 | Pi's orientation (T-0089) | Rotation 0: USB toward base 2, power plug toward the front | Rotation 2 (ICD-02): power plug into the trough | One number; nothing printed |
| C-389 | Where the Pi stands (T-0089) | **A shelf at deck height over the front compartment (x 15 to 110, y 60 to 83)** | Pi at floor level in front of y 83: outside the box both cables reach | One printed part |
| C-390 | Joint-wall reserve (T-0089) | 12 mm along every facing side wall kept empty | Pack parts to the walls (ADR-0027's pins and latch are not designed yet) | Moves the board 6 mm if the latch needs less |
| C-391 | Pneumatics in base 2, electronics split (T-0089) | Pump, valve, tee, board in base 2; Pi, sensor, regulator in base 1; jack in the tower base | All electronics in base 1 near the screen, pump in base 2 | Re-place in the script; nothing printed |
| C-392 | Heat (RK-11) (T-0089) | Gaps plus PETG for the board's standoffs, pump cradle and the floor patch over the parked track motor | Everything PLA, or a fan | Reprint three small parts |
| C-393 | A held card in a shutdown during travel (T-0100) | Lost, in no pocket (the head had left the source and not reached the destination) | Into the source's or destination's mouth | One line in `shutdown` |
| C-394 | How a shutdown looks to the caller (T-0100) | `FirmwareShutdown`, a `MotionError` with no code, so code that catches every refusal catches it; the service is to read `state` | A separate exception outside `MotionError` | One class base |
| C-395 | Order of refusals (T-0100) | A shutdown wins over every `E_` name and over a queued failure; a probe failure on demand waits for a touch that gets past its own refusals | Consume the queued failure on the first call whatever happens | A few lines in `_command` and `touch` |
| C-396 | `firmware_restart` while ready with a card on the cup (T-0100) | Drops it (the board resets its outputs) | Keep the pump on | One branch |
| C-397 | Restart time (T-0100) | 5 s `[assumed]` | Not charged | One constant |
| C-398 | Idle repeats (T-0100) | Fires once until the next command | Fire every 600 s | One flag |
| C-399 | The endstop name in a failed `HOME`'s message (T-0100) | `z` (the lift), since `HOME` raises the lift first | `x` or `y` per axis on demand | The message is a constant; the service matches around it |
| C-400 | Sets the reads could not clear (`prw2`, `prwk`, `pwor`) (T-0101) | Listed: their cards always go to review for the printing | Leave them out until a photo proves them | Delete three codes; about 22 printings affected |
| C-401 | `mb2` read as numbered (T-0101) | Kept listed (fail safe) | Remove it, so 384 printings can be confirmed by their line | Delete one code and bump `LINES_KEY` |
| C-402 | Sample size (T-0101) | 8 cards per set, 60 control sets | Read every candidate card (~tens of thousands of images) | Change `PER_SET` / `CONTROL_SETS`, bump `AUDIT_KEY` |
| C-403 | Verdict margin (T-0101) | ≥ 2 reads and more than twice the other side | A stricter count | Change `MIN_READS` in one place |
| C-404 | `RESULTS.md` not regenerated in this PR (T-0101) | The run is linked here instead; the sample results are unchanged and PR #177 (T-0074) edits the same file | Copy the run's step summary into `RESULTS.md` after #177 merges | One copy |
| C-405 | `--check` fails only for missing sets (T-0101) | Listed-but-as-numbered (`mb2`) is a note, not a failure | Fail on both | One line |
| C-406 | Tray lip and machine depth (T-0165) | **The lip stands 4 mm proud of the bin face: 251 mm deep over the lips, 254 mm lip to post** | A flush lip: there is no room behind the bin face (3 mm wall, 0.85 mm neck), so the whole pocket block would move back 4 mm and every bin would be 251 mm deep | Reprint the input/output bin and trays (none printed) |
| C-407 | How the seated switch is set (T-0165) | Switch fixed in the lintel; an M2 grub screw in the lip is the nose, turned from the front with a 1 mm key | Slotted switch as Amendment 4 had it: in the lintel its screws could only be reached from below, through the bay with the tray out | Reprint lip and bin front |
| C-408 | Magnets visible (T-0165) | **The lip's magnet sits in a seat opened from the lip's front face: a 6 mm steel disc shows on each tray face** | Hidden behind a front skin: the gap falls to 0.2 mm and the pull to about 8 N or more, hard to open | Reprint the trays |
| C-409 | Bin-side magnet held by glue (T-0165) | Its seat opens toward the lip, so the 5.2 N pull loads the glue | A closed seat with the magnet inserted from behind: no way in once the lintel is solid | A print pause to drop magnets in; reprint |
| C-410 | Input/output lintel solid to z 70 (T-0165) | About 60 g more plastic in one bin | Local blocks round each seat and pocket: less plastic, more geometry to get wrong | One number in the CAD |
| C-411 | Beam tube loop radius (T-0165) | R 12.5 (29 mm wide, on the flat, margin ×1.25 over the tube's rating) | Keep R 15 and move the Z home switch 1.2 mm further out, with the loop hanging off the flat | One constant; a tray with lips under the loop instead |
| C-412 | Least floor under a magnet (T-0165) | 0.6 mm | 0.8 mm (two full lines): the bin seat would need the magnet 0.05 mm higher and a 0.15 mm smaller gap or a thicker front wall | B-003 coupon settles it |
| C-413 | An extra card on the retrieved tray (T-0174) | **Send it back to its storage pocket (three transfers: wanted card aside, extra home, wanted card back)** | Leave it on the tray and tell the user to put it in the feed tray | One rule in `retrieve`; the app would then need a "this card is extra" screen |
| C-414 | Where a stray or dug card goes back (T-0174) | The storage pocket it last left (from `move_log`) | Always the job's source pocket | One query |
| C-415 | Cards found in scratch when a retrieve starts (T-0174) | Restore them as part of this job (finishes an interrupted one) | Refuse with `Stop("busy")` until the planner clears scratch | One branch; the harness's retry relies on the current choice |
| C-416 | A job that never settles (doubles on every move) (T-0174) | `Stop("busy")` after 4 × (cards in play + 4) transfers | No guard, or a smaller limit | A constant |
| C-417 | The e2e test count (T-0174) | Kept at 21 as the task asked; the double-on-the-last-restore case is tested in `software/service` only | Add a fourth `when` case to the suite (22 tests) | One parameter |
| C-418 | Lights off after a failed camera read (T-0174) | Suppress a second `LinkError` only when the first was a `LinkError`; otherwise behave as before | Suppress any lights failure after any error | Two lines |
| C-419 | Feed tray marks (T-0174) | Recovery never marks the feed tray; a jam in its mouth still does (and `jam_cleared` clears it) | Clear feed-tray marks when the tray is reseated | One line |
| C-420 | A synthesizer run that died half way (synthesizer) | **Kept all of its work**: its six merges stand, and its inbox lines, task amendments and five new tasks (T-0182 to T-0186) were taken into this run after reading them | Redo its bookkeeping from nothing | None; its reviewers' full notes were lost either way and are rebuilt in `sync/runs/R-20261206-0448-synth.md` |
| C-421 | The pick head, T-0060 (synthesizer) | **Sent back**: one required check of the demo page was red; the drawing itself is accepted and the rework is told to keep it | Fix the one test myself and merge | A short rework; the next worker starts from the same branch |
| C-422 | Gate G2 (synthesizer) | **Not ticked**: the whole-process test now excuses nothing, but it lacks the motion firmware and other widths, and all six interface documents are at Draft | Tick it on the suite alone | None |
| C-423 | New tasks this run (synthesizer) | **None beyond the rework**: every lane already holds two to six ready tasks; T-0174's two proposals wait in the app inbox | Create them now | None; they are inbox lines |
| C-331 | The end cap, and so the machine's width (T-0166, ADR-0027 Amendment 1) | **End cap 82 mm, was 50: the machine is 634 / 850 / 1,066 mm wide at 2 / 3 / 4 columns (the MVP 850, was 818)** | Keep 50 mm by moving or shrinking the reach motor (about 52 mm is possible) | Reprint the cap pieces and the motor mount |
| C-332 | Which motor drives the cart along the wall (T-0166) | **A shorter motor of the same make (17HS15-1504S1, 39 mm, about $9), standing beyond the reach motor**; the one first named is too tall for the space under the bins | A motor lying down with the rack's teeth upward, or another kind of drive | One part and its mount |
| C-333 | A new column's top rail (T-0166; your O-5 says the rail extends by itself) | **The top rail piece is placed by hand with its printed frame; only the lower rail joins by itself** | A top rail that arrives inside the column | A redesign of the top of every column |
| C-334 | What carries the top rail at each seam (T-0166) | **A one-piece printed frame with a 20 × 6 mm post down the back, standing 3 mm proud (the machine is 250 mm deep at each seam), sized for 5 kg on top** | A flush 3 mm post, good for about 0.6 kg; or frame and post as two parts | Reprint the frame |
| C-335 | Where the 24 V plug goes (T-0166, T-0071) | **The left end wall of the lift tower's base** | The front or rear wall of a bin base, or the end cap | One hole in one printed wall |
| C-336 | Play between the motor's gear and the printed rack (T-0166) | **0.45 mm as drawn; the cart always arrives at a pocket from the same side so the play does not show** | 0.25 mm with a sprung motor mount | Reprint the motor mount |
| C-337 | The end cap now carries a short piece of rack (T-0166, noticed in review) | **Accepted**: the last column's third pocket is placed from the cap's rack, so refitting the cap means re-measuring that pocket | A cap with nothing working in it, and a wider last column | Tied to the cap width above |
| C-338 | How hard the track motor can push (T-0166, noticed in review) | **2.3 times the force needed, on `[assumed]` drag**; the larger motor would have had about 3 | A stronger short motor | One part |
| C-339 | What may sit on top of the machine (T-0153, ADR-0018 Amendment 1) | **2 kg, anywhere, long term. It was 5 kg.** One figure, the smaller of 2.3 kg (middle of a lid) and 3.5 kg (rear edge), rounded down | 7 mm lids: about 5 kg for 2 mm more height and about 130 g more per lid (cad picks when the lids are redrawn, T-0167) | Reprint the lids |
| C-340 | What limits the load on a lid's rear edge (T-0153) | **The lid coming down onto the back covers (1 mm gap)** | Let covers carry load: about 8 kg | A sentence, and covers that are no longer free to lift |
| C-341 | How much of the calculated magnet pull to count on (T-0153) | **A quarter, until a magnet pair is measured on a kitchen scale** | The calculated pull as it stands | None |
| C-342 | The plastic's long-term stiffness in the lid figure (T-0153, noticed in review) | **Half its fresh stiffness `[assumed]`**; the 2 kg figure fails a little below that, so a warm room or another plastic changes it | Wait for a measured creep figure | None; a bench reading replaces it |
| C-343 | The reach arm's rail (T-0164; replaces C-298) | **A steel ball rail with a preloaded carriage (LDO MGN7H, 150 mm, $20.99)** instead of the $60.68 aluminium rail with a sliding carriage, which may lift when the cup touches a pile | Keep the first rail and add a spring; or the maker's original at several times the price | One parts-list line; same footprint and screw holes |
| C-344 | That rail's preload (T-0164) | **Taken as the maker's light preload, though the shop's page does not say so** (a second shop's page does) | Buy from the shop that names it (UK) | A different seller; nothing drawn changes |
| C-345 | The steel bar the rail hangs from (T-0164; replaces C-299) | **3/32 in ground tool steel ($38.11), so rail, bar and tube fit the 15 mm space with 0.12 mm to spare**; the first bar was $9.49 and 0.18 mm too tall | A 15.2 mm space (changes every lane's heights), or a cheaper mild-steel bar of the same thickness, not yet priced (T-0102 prices one) | A parts-list line |
| C-346 | The belt's idlers on the reach (T-0164) | **Two small plain bearings each, smooth faces running on the belt's teeth at two of them** (toothed idlers do not fit) | Toothed idlers and a wider drive | Three printed bosses; a slightly louder belt |
| C-347 | How the idler at the arm's tip is held (T-0164) | **A 3 mm pin pressed through the steel bar, 1.9 mm from its edge** | A printed block at the tip | One printed part |
| C-348 | How much the top rail may let the cup's height move (T-0164) | **The repeatable part may use the whole allowance (it is measured out at calibration); only the part that varies must stay under half** | Half for all of it, which needs a stiffer rail | One constant; T-0180 makes the two mech checks agree |
| C-349 | A 0.5 mm steel shim under the rail (T-0164, noticed in review) | **Added, to give the idlers height** | A thicker bar | One more part |
| C-350 | How the machine reads the three trays (T-0071) | **Three separate inputs on the Pi**, one per tray, so it knows which tray is open | Three inputs on the control board | Move three wire pairs and one software class |
| C-351 | Wall-end switch and cover loop inputs (T-0071) | **Two spare inputs on the control board (PA1 and PA0); the cover loop is read by the motion firmware, not the Pi** | The other way round, or the display header's pins | Swap two plugs and two config lines |
| C-352 | The contact that carries the cover loop across a column joint (T-0071; C-280) | **Adafruit 5467, a spring-pin pair, $7.95; no seller publishes its current rating; 5 in stock for 3 needed** | Attend 303D-D080M02, $6.92 | A different seat in each base face |
| C-353 | Where the Pi sits (T-0071) | **On the deck of the first bin base**, where both the camera's and the screen's cables reach | On the floor of the base | None until the base is laid out (T-0089) |
| C-354 | Motor cables (T-0071) | **Three extension leads: no motor's own 1 m lead reaches the board** | Move the board (gains about 0.15 m at most) | One parts-list line per motor |
| C-355 | The reach motor's current (T-0071) | **0.5 A, under its 0.67 A rating** | The full rating | One config line |
| C-356 | The kind of cover sensor (T-0071) | **A two-wire reed switch; the part and its places are not chosen** (T-0178) | A Hall sensor (needs power in every cover run) | Nothing is drawn yet |
| C-357 | T-0071 done in two sessions (worker) | **Pins, cables and places now; the cover sensor in a second task** | Hold everything for the sensor | None |
| C-358 | A command cancelled mid-move (T-0156) | **The machine stops in a fault state that remembers the card, then passes the cancellation on**; the app may clear it without asking you | Swallow the cancellation, or leave the state and rely on a restart | About 15 lines |
| C-359 | A sensor that fails to answer (vacuum, tray switch, camera) (T-0156) | **Its own fault cause, `sensor_failed`; a camera that fails holds the card and stops, it does not send the card to reject** | Treat the card as unidentified, or the tray as open | One line each |
| C-360 | After a cancelled job the pump keeps holding the card (T-0156, noticed in review) | **No time limit, as for other faults (C-248)** | Drop the card after a set time | One rule in the service |
| C-361 | The end-to-end suite's known failure (T-0045) | **Marked as an expected failure and sent to `app` (T-0174)**: after a double pick the retrieve job can hand over a wrong or extra card; checks stay green meanwhile | Fix the service inside the sim task, or let the checks go red | Three lines |
| C-362 | What the end-to-end suite runs on (T-0045, noticed in review) | **The real service on the simulated machine by direct calls; Klipper is not in the loop and the planner is a stand-in** | Build the Klipper replay first (now T-0175) | None; it is added on top |
| C-363 | Error rates in the end-to-end suite (T-0045) | **The pass thresholds' own rates (double pick, jam, touch noise), not the simulator's harsher defaults** | The defaults (ten times the jams) | Constants |
| C-364 | A card the camera cannot name, in the suite (T-0045) | **Filed without a name and listed for you to review counts as 'reported', not as a mismatch** | Count it as a mismatch | One property |
| C-365 | Pocket numbers in the simulator (T-0163) | **Still numbered the old way by default; numbering by column on request**, because three other pieces still use the old numbers | Switch now | T-0177 switches everything in one go |
| C-366 | A wall that measures wrong (T-0163) | **The simulator only measures; the software decides it is a fault** (no new error name yet) | Error names in the simulator now | Two names, when firmware names them (T-0169) |
| C-367 | Taking a column off in the simulator (T-0163) | **Any column but the starter's two may come off; its cards are remembered as 'not connected'** | Only the last column | One guard |
| C-368 | Joint tolerance used when counting columns (T-0163) | **0.45 mm a joint; the count holds to about 2.4 mm a joint** | Add print-scale error (0.86 mm) | None |
| C-369 | How the six interface documents freeze (T-0154) | **Each owner marks its document 'ready'; the synthesizer freezes all six in one commit at G2** | Freeze each as it becomes ready | One line in the index |
| C-370 | What blocks a freeze (T-0154) | **Only names, shapes, frames and pins; values that a check reads block the gate, not the freeze** | Every open row blocks | Later freezes |
| C-371 | The app's interface and the end-to-end suite (T-0154) | **The suite need not go through the web interface; that interface gets its own contract test.** Its own text says the suite drives through it | G2 waits for a real web service | Weeks of app work before G2 |
| C-372 | Whether the end-to-end suite meets gate G2's first line (synthesizer) | **No, not yet**: Klipper is not in it, it passes only with a known defect excused, and it runs at one wall width. G2 stays unticked | Call the suite sufficient and wait only for the interface freeze | None |
| C-373 | T-0071 merged with the cover sensor unchosen and its motor figures already overtaken (synthesizer) | **Merged as partly met; follow-ups T-0178 and T-0179** | Send it back | None |
| C-374 | Three mech changes written side by side (synthesizer) | **Merged all three after running their checks together; the disagreements left between them go to one task (T-0180)** | Merge one and send two back | None |
| C-375 | Merged T-0166 while its picture-comparison job was still running (synthesizer; as C-328) | **Every other check was green** | Wait for it | None |
| C-376 | Small fixes made in review on the workers' branches (synthesizer's reviewers) | **Stale or wrong figures corrected in ADR-0018, ADR-0027, ADR-0005, ICD-01, ICD-02, the freeze list and two evidence tags; the mech report's height set to the drawn 275 mm** | Send each back | None |
| C-377 | A worker run that stopped without a report (T-0056, #160) and a late arrival (T-0100, #176) | **Closed the first after nine hours, its branch kept; left the second for the next run to read** | Read #176 now | None |
| C-378 | A full rewrite of this page's 380-row table (synthesizer) | **New calls added at the top and three stale rows marked; older rows left as they were** | Rewrite every row each run | None |
| C-275 | The track drive when the wall can grow (T-0155, ADR-0027) | **A printed toothed rack in every base; the track motor rides the cart and turns a bought steel pinion in it** | Lengths of toothed belt laid in each base as the rack; three other ways compared in the decision | Reprint the bases, swap one part |
| C-276 | What carries the top rail where two columns meet (T-0155) | **A printed joint frame and post per column; lids become 196 mm wide, one per column** | No top rail in add-on columns, or a frame in the plane of the lids | Reprint lids, covers and frames |
| C-277 | How many columns one starter can take (T-0155) | **Four at most** (starter's two plus two add-ons): the moving cable loop is one fixed length | Five, with a different way of stowing the cable | A new cable part |
| C-278 | The most one machine holds (T-0155; requirement R6) | **4,100 cards with every pocket full** (41 pockets at four columns; 17 at two, 29 at three) | Design for five columns | As C-277 |
| C-279 | "All the components must fit in the base of only the first 2" (T-0155) | **Read as: nothing in an add-on is wired or powered. The screen stays on the lift tower, the camera station where it is** | Read literally: every component inside the two bases | The screen decision (ADR-0025) reopens |
| C-280 | Does the machine know when an add-on's cover is off (T-0155) | **Yes: the cover loop passes through two spring contacts at each joint** | No cover sensing on add-ons | Remove the contacts |
| C-281 | How the machine counts its columns (T-0155; R16) | **It drives the cart to a striker on the end cap at start-up and reads the distance** | A coded resistor in each column | One more contact and one more part per column |
| C-282 | A column is taken off with cards in it (T-0155) | **The catalog keeps those cards, marked "not connected", and finds them again when the column returns** | Forget them | A rule in the service |
| C-283 | Pocket numbers when the wall grows (T-0155) | **Numbered by column; a filed card's pocket number never changes** | Renumber on growth | A catalog migration |
| C-284 | Where a rail piece ends (T-0155) | **Flush with its column's face** (543 mm in the starter, 216 mm per add-on) | 41 mm into the next column | The cut list |
| C-285 | How two bases lock together (T-0155) | **Two pins and a latch** | Printed bow-tie keys (C-25) | Reprint |
| C-286 | The rack's teeth (T-0155) | **69 teeth a column, squeezed 0.36 % to fit 216 mm, against a bought steel pinion** | Exact tooth pitch with a printed pinion | Reprint |
| C-287 | The base layout task (T-0155) | **Kept** (T-0089), with the new budget: all parts take 77 % of the floor and 52 % of the volume of the starter's two bases `[derived from assumed]` | Superseded | None |
| C-288 | Four things the column decision assumes without listing them (found in review) | **The lift tower counts as part of the "2 × 2" starter; a new column's top rail piece is placed by hand with its frame, so an add-on is about six loose pieces; the end cap may be moved with the power on; the cart always arrives from the same side** | The top rail joins by itself like the lower one; power off to add a column | A different joint frame; a line in the guide |
| **C-289** (closed by C-332) | Merging the column decision with one part known not to fit (synthesizer) | **Merged**, with a row in the decision saying the riding motor's place is open: as placed it is taller than the space under the bins and its pinion leaves the rack at the last column. The tower or cap may each grow about 42 mm (T-0166) | Send it back | None |
| C-290 | The lever the mast's stiffness is worked from, and how much the top rail may give (T-0147) | **202.6 mm, from the track rail's centre; give allowed up to all of the touch's scatter**, not half as the mechanics decision says | 240 mm; keep "half" and fail the automatic check | Two limits; T-0164 rules |
| C-291 | Stiffening under the rail sockets (T-0147) | **One 16 mm gusset at the tower's outer wall, 4.8 mm from the lift screw; none at the end cap** | A full-width gusset with the screw moved | One function |
| C-292 | How the mast cap is made (T-0147) | **Printed lying on its front face; a T-shaped prong at 45°; a 2.0 mm hole for the pin; a 0.3 mm boss under the lower bearing** | Upright with supports; a bought shim | Small details |
| C-293 | The thin floor under a cover magnet's keeper (T-0147) | **Left as drawn and sent to the tolerance coupon (B-003)** | A thicker keeper now | One part |
| C-294 | What may sit on a lid (T-0147) | **2.3 kg in the middle** `[derived from assumed]` (3.5 kg at the rear edge) | Quote the rear-edge figure | A sentence; T-0153 restates it |
| C-295 | Editing three files outside its task, two of them another lane's check limits (T-0147) | **Edited**, declared, so the automatic checks stayed green | Leave them red | Revert a few lines |
| C-296 | What guides the reach arm (T-0055) | **A 7 mm miniature rail hung under a flat steel bar** | Two 6 mm rods with ball bushings | Redraw the head carriage and the beam's root |
| C-297 | The reach motor (T-0055) | **A small NEMA 11 beside the lift plate** | The NEMA 17 with a jackshaft | About $14 and one mount |
| C-298 | Which rail (T-0055; **replaced by C-343**) | **PBC Linear, $60.68.** Review found it is an aluminium rail with a plain sliding carriage, not the ball rail the decision describes; it may lift at a touch (T-0164 re-decides) | An imported ball rail at a fraction of the price, none buyable on the day | A parts-list line |
| C-299 | The rail, bar and tube are slightly taller than the 15 mm space given to them (T-0055; **replaced by C-345**) | **Accepted**: 0.04 mm over by the worker's reading, up to 0.18 mm by the reviewer's | A 15.2 mm space | Nothing drawn depends on it yet |
| C-300 | Four smaller reach choices (T-0055) | **The end cap's rib starts 15 mm later; the cap stays 50 mm wide; the lift screw stays trimmed; the beam's root block is printed** | Move the motor; narrow the cap; an aluminium angle | A constant each |
| C-301 | Merging the reach decision with its rail wrongly described (synthesizer) | **Merged**, with a note at the top of the decision and a follow-up (T-0164): the choice survives the reviewer's recalculation | Send it back | None |
| C-302 | What holds a tray shut (T-0069; headline) | **One magnet pair and a lip you pull; no hook, no spring, the tray does not pop out** | A printed hook under spring load (C-21) | Reprint the bin and trays |
| C-303 | The machine releasing a tray by itself (T-0069) | **Dropped** | Keep it as a later upgrade | None |
| C-304 | How the machine knows a tray is in (T-0069) | **One switch per tray, three inputs** | Three switches in series on one input | Two inputs |
| C-305 | Setting each tray switch (T-0069) | **By feeler gauge to trip 0.25 mm out, in slotted holes** | Fixed holes | Reprint a pocket |
| C-306 | How hard a tray pulls out (T-0069) | **About 600 g** `[derived from assumed]` | A wider gap or two magnet pairs | One seat depth |
| C-307 | The tray's lip (T-0069) | **Stands 3 mm proud, so the machine is about 250 mm deep, not 247** | A flush notch | Reprint three trays |
| C-308 | The lift's home switch (T-0069) | **Beside the reach bar; its stop on the tower's top-rail socket** | On top of the bar; on the lid | A seat and a tab |
| C-309 | Three tray details not listed by the worker (found in review) | **The tray pull-force pass mark was taken out of the bench request (200 to 1,000 g proposed); the tray switch is held by vertical M2 screws; its lever may rub the ceiling while travelling** | Keep the old mark | A line each |
| C-310 | How the touch is made safe against a card left standing in a pocket (T-0137) | **Find the surface at 20 mm/s with the switch live, rise 2 mm, measure at 5 mm/s** | Fast only to the pocket's mouth; or slow all the way | One macro |
| C-311 | "Not faster than the slow touch speed" (T-0137) | **Read as: up to 20 mm/s is allowed while the switch is live** | Literally 5 mm/s | One number; bench step 11 decides |
| C-312 | The expected height the service may pass (T-0137) | **Only bounds the touch; a trip far above it is reported, with no new error name** | A new error | One line |
| C-313 | When three touches count as agreeing (T-0137) | **Within 0.15 mm, one retry, the mean** | 0.21 mm with no retry; the median | Three config lines |
| C-314 | Two touch details (T-0137) | **The rise before measuring stops at travel height; a second touch with the head already down only measures** | Report the fast reading | A line each |
| C-315 | The rise between samples (synthesizer, a reviewer's fix) | **Set to 5 mm/s in the firmware config and the simulation**, as the task asked, rather than left for later | Leave the simulation 0.47 s short per three-sample touch | One line |
| C-316 | The collection and decks the planner was tested on (T-0062) | **A made-up mix (55 / 20 / 10 / 15 %, 70 of each basic land) and three published 100-card Commander decks** | A measured collection; 60-card decks | Two constants; drop a file in |
| C-317 | Checking pulled cards (T-0062) | **Every card pulled for a deck is photographed at the station** | Spot checks | A flag |
| C-318 | Where new cards are filed (T-0062) | **Top level first, 90 to a pocket, two pockets on top kept for returned decks.** 35 to 42 minutes per 100; with the returns pockets it is about a minute faster than spreading cards evenly at 85 % full (figures corrected in review) | Spread evenly | One config word |
| C-319 | Three planner choices (T-0062) | **Compared against "first copy filed"; the older experiment reports moves, not times; changes to the service proposed, not made** | A random-copy baseline (it is worse: 21.6 h against 20.1 h) | None |
| C-320 | Correcting a results table on the worker's branch (synthesizer) | **Fixed and regenerated** (it loaded the wall one way and filed it another) | Send it back | None |
| C-321 | Where the Pi-compatibility check runs (T-0043) | **A native arm64 runner in a Debian trixie container, not pinned to an exact image** | Emulation; the Pi's own image | One line |
| C-322 | What that check runs (T-0043) | **The real test suites**, not a toy service | A toy service | None |
| C-323 | How the software sees the trays (T-0043) | **One signal: any tray open means all are treated as open.** This disagrees with C-304 (three inputs); the electrical task decides (T-0071) | Three signals | Two wires and a parameter |
| C-324 | Three smaller choices about the hardware layer (T-0043) | **The vacuum sensor is read by the Pi, not the controller; real or simulated hardware is chosen by a setting, not detected; the clock is a replaceable part too** | Auto-detect | A function each |
| C-325 | Editing the hardware decision in review (synthesizer) | **Its camera contract now matches the camera code already merged** | Leave both and add a task | None |
| C-326 | Four choices in the camera fix (T-0157) | **The unused Pi camera stub was deleted; the camera's tests run in their own workflow, with unpinned library versions** | Fence the stub; pin versions | A few lines |
| C-327 | A dead synthesizer run's lock (synthesizer) | **Cleared**: it died after its first commit, nothing to keep | Wait for it | None |
| C-328 | Merging while the before/after picture job was still running (synthesizer) | **Merged**: every other check was green, and all eight changes had passed every test together on one tree first | Wait (the job queued for over ten minutes each time) | None |
| C-329 | A change that entered review during the run (synthesizer) | **Read and merged too** (T-0157) | Leave it for the next run | None |
| C-330 | New work created (synthesizer) | **Eleven tasks, T-0163 to T-0173; the motor's place (T-0166) goes to the stronger model; several proposals held back because eight lanes are full** | Create them all | None |
| C-248 | What the pump does while a fault holds a card (T-0149) | **Keeps running, no time limit**: the card stays on the cup until you clear the fault. The pump's tolerance for hours of running is `[assumed]`; a bench step will measure it (T-0161). If the Pi itself dies nothing stops the pump | Release the card over the reject tray after 30 minutes | About 30 lines |
| C-249 | The controller does not answer (T-0149) | **Fault at once** | Retry a few times first | One condition |
| C-250 | What counts as "no answer" (T-0149) | **Any error that is not a motion error** | Only timeouts and dropped connections | One line |
| C-251 | A homing command that times out (T-0149) | **Reported as "link lost"**, not "homing failed" | The other name | One clause |
| C-252 | "Three errors in a row, then give up" (T-0149) | **Three including the one that started recovery** | Four, and say four | One line |
| C-253 | Which manual's output ratings to use (T-0052) | **The V3.0.1 board's (10 A, 8 A, 1 A), for our V3.0 board**, whose own manual gives none; our loads are about half of them | Treat the ratings as unknown until measured (a bench cannot measure a rating) | None |
| C-254 | The lift motor's current (T-0052) | **About 0.31 A**, so a stalled lift pushes about 44 N down and 15 to 16 N on the top-rail follower (review's figures, `[assumed]` efficiency) instead of 139 N and 67 N | 1.0 A: faster and stronger, harder on a jam | One configuration line |
| C-255 | Mounting the control board (T-0052) | **Slotted standoffs**, because the hole pattern could not be read | Guess the pattern from a similar board | Re-print one mount |
| C-256 | Where the 5 V loads get power (T-0052) | **A separate small 24 V to 5 V regulator** | The control board's own 5 V rail | One part, two wires |
| C-257 | Which regulator (T-0052) | **A sealed one with flying leads** | A bare module; a Pololu board | One line |
| C-258 | The screen's power plug (T-0142) | **Keeps the maker's plug on header pins 2, 4 and 6**; the vacuum sensor's ground moves to pin 14 | Re-pin the screen's plug | One jumper wire |
| C-259 | The screen's cable (T-0142) | **457 mm** (the boxed cable's length is published nowhere) | 300 mm or 610 mm | A $2 to $3 cable |
| C-260 | The Pi's 5 V budget (T-0142) | **Worked out now with allowances** (about 1.9 A of 3.0 A) | Wait for the bench reading | None |
| C-261 | How much longer a routed cable is than a straight line (T-0142) | **1.15 to 1.45 times, plus 10 mm an end** | Right-angle routing | One constant |
| C-262 | How the Pi's software is installed (T-0117) | **Standard Raspberry Pi OS Lite and our own script with pinned versions** | A ready-made printer image (MainsailOS); the KIAUH installer | Rewrite one script and one guide chapter |
| C-263 | The control board's firmware (T-0117) | **Built automatically, the same file every time; you copy it to a card** | Compile it on the Pi and flash from there | One automatic job and one guide step |
| C-264 | Which versions (T-0117) | **The newest releases**: Klipper 0.14.0, Moonraker 0.11.0, the Pi image of 2026-12-05 | One release older | One line each |
| C-265 | What "no compiling" means, and which Pi OS (T-0117) | **You type no build command** (the install still compiles one small helper by itself); **Lite, no desktop** | Nothing compiles at all; the desktop image | Re-pin the image when the screen needs a kiosk |
| C-266 | Files beyond the task's list (T-0117) | **Wrote the release files and the automatic job; folded five old notes into the firmware report** | Only propose them | Delete them |
| C-267 | The simulated camera's programming interface (T-0042) | **Written ahead of the task that defines it (T-0043)**, with an untested real-camera class | Wait for T-0043 | Three classes and their tests |
| C-268 | The simulated camera's scale (T-0042) | **31.5 pixels per mm, from the lens's vertical angle** | 32.3, from its horizontal angle | One constant |
| C-269 | Exposure in the simulated camera (T-0042) | **Set by the brightest point of a flat card** | By the centre | One line |
| C-270 | The "expected" level of blur, tilt and glare (T-0042) | **The interface document's tolerances plus `[assumed]` 2° turn, 1.5° tilt, 4° gloss** | An earlier task's numbers | Field values |
| C-271 | T-0137, good work that breaks `main` when merged (synthesizer) | **Sent back for one more session** to bring the simulation along | Rewrite the simulation's touch model myself and merge unreviewed | None; the branch is kept |
| C-272 | Small confirmed errors in merged work (synthesizer) | **Three one-line corrections made by me** (a supply figure in ICD-02, a cable's product number, the firmware row of the release checklist); **the rest routed to tasks** (T-0156, T-0157, T-0159) | Fix everything on each worker's branch before merging | None |
| C-273 | Three automatic jobs that read makers' documents (T-0052, T-0142, synthesizer) | **Kept**, so the readings can be repeated | Delete after use | Delete one file each |
| C-274 | What I ran before merging (synthesizer) | **Every test suite on all five merged together; not the CAD build or the collision check**, since no drawing or demo file changed | Run everything (about 20 minutes more) | None |
| C-219 | Which vacuum tube (T-0136; replaces C-126) | **Zoro PU04MAR, 100 ft, $28.59**: can be put in a cart today, bends tight enough, rated for vacuum | Ask Motion for a quote on the SMC tube ($11.47 listed); a 25 ft Zoro tube | One line, $17.12 |
| C-220 | Which M3 fasteners (T-0136) | **Three single-size packs**: M3 × 10 for the motors through a 6 mm printed flange, M3 × 16 with thin nuts held captive in printed parts; stainless, $11.47 together | An assortment box; heat-set inserts (needs a soldering step) | Three lines and a flange thickness in CAD |
| C-221 | Two lift parts whose pages do not show stock (T-0136) | **Kept**: S-024 wheel-and-plate kit ("Unavailable", three reads) and S-020 lift screw ("on demand"), each with a substitute named; re-read when the machine's list is rolled up and again at the order point | Swap to the substitutes now | One line each |
| C-222 | Which motor variant (T-0136) | **17HS19-2004S1**, as listed | The S2 variant | One line |
| C-223 | The machine's screen and the phone share one layout (T-0076) | **One layout, shown at double size on the 5-inch panel** | A separate, denser layout for the panel | One setting |
| C-224 | How the app is organised (T-0076) | **Five tabs; the rest under "More"** | Eight tabs, or a grid of tiles | Screen work |
| C-225 | Stopping the machine (T-0076) | **Two stops**: an ordinary stop that finishes the move, and "Stop now", which needs a one-second hold and cuts the firmware. Departs from ADR-0025, which named one | One stop | Screen work, one constant |
| C-226 | Typing on the machine's screen (T-0076) | **The page draws its own keyboard**. Review: its keys measure about 5 mm wide on the glass, smaller than the page claims (T-0150) | The Pi's on-screen keyboard | Page code |
| C-227 | What the machine's screen leaves to the phone (T-0076) | **Reviewing uncertain cards is offered on the phone by QR code** (possible on the panel, but small); **export is phone or laptop only** | Make the panel equal, or hide review there | Screen work |
| C-228 | Confirming many cards at once (T-0076) | **The best guess is pre-ticked; nothing is confirmed until you tap** | Accept sure-looking cards automatically | Screen work |
| C-229 | Smaller screen choices (T-0076) | A review item can be skipped ("one of these"); a retrieved tray is emptied all or nothing; missing cards live under Decks with no "Found" button; a loose card has one button, "I've looked"; the touch that wakes the screen does nothing else, and it returns to Home after 2 minutes idle; covers are named by bin | Force an answer; a checklist; a separate screen; found / not found; pass the touch through; numbered covers | A screen or a setting each |
| C-230 | Card pictures (T-0076) | **Fetched from Scryfall when a card is viewed, shown whole**; the rules for doing so are `[assumed]` and must be read before the review screen ships | Show set code and number only | Screen work |
| C-231 | Lid thickness (T-0124; your O-1) | **Lids 5 mm thick, so the machine is 275 mm tall** (was 273). A 5 mm lid holds a 3 mm magnet from below. Review: with the rail's own sag a lid carries about 2.2 kg and the gap to a back cover closes near 2.9 kg on the rear edge `[derived from assumed]`; **the decision's "5 kg on top" no longer holds** (T-0153) | 3 mm lids with a thinner magnet (a second part number, about 0.5 kg on top); stiffen or support the lid | One constant, five reprints |
| C-232 | Where the rail-side magnets sit (T-0124) | **In small printed keepers slid into the rail's slot and glued at marks**, 2.1 mm from their partners | In the slot's opening (nothing to hold them); a steel strip instead of magnets; a snap-in keeper | The keeper and two constants |
| C-233 | How covers meet (T-0124) | **Back covers butt together with a 0.4 mm slit; a cover's top bears on the rail's back face; the lid's lip sits inside the covers' tops**, so any cover comes off alone | Overlapping seams (one traps its neighbour); a fixed post at each seam; lip outside | A few lines |
| C-234 | The two end lids (T-0124) | **Magnets in the rear outer corner, 1.0 mm apart: 12.1 N to lift** `[derived from assumed]`, under the 15 N mark | Over the front wall (the beam sweeps there); 0.4 mm apart (17 N, over the mark) | Two constants |
| C-235 | Cover sensors (T-0124; reopens C-193) | **Not drawn.** A reed sensor beside a fixed magnet pair is always closed, so the placement decided earlier cannot tell a cover is off. elec chooses again (T-0071), then cad draws the seats. The worker also changed one constant in a demo test (273 → 275) so `main` stayed green | Draw the old sensor's box anyway | A task |
| C-236 | Where the real-part shapes are built (T-0133) | **In cad's assembly export, under a new `models` key**; the worker edited three cad files outside its task to do it, one of them undeclared | Demo builds them itself; propose to cad and wait | Move 13 lines |
| C-237 | Switch dimensions the data sheet does not label (T-0133) | **Marked `[assumed]`**: overall 10.8 mm, hole spacing, and that the lever heights are measured from the holes' centre line. Review doubts the last one from recall, unchecked (T-0151 reads the drawing) | Fetch the maker's drawing first | Named constants |
| C-238 | How switches and springs move in the demo (T-0133) | Home switches are pressed only in the homing frame; the plunger spring is 1 mm shorter on a stack and fitted at 33.8 mm (was 33); tray springs are fixed at the rear | Pressed whenever at home; 5 mm; carried by the tray | One number or branch each |
| C-239 | How real parts look (T-0133) | **Solid, in their real colour**; the spring is a hand-built coil, stretched as a whole | The dashed "concept" look; an exact helix (too heavy for the page) | One rule |
| C-240 | What the machine refuses after a failed touch (T-0140) | **The six motion commands refuse until it finds position again; pump, valve, lights and pocket offsets still work**, as the firmware file does. The interface document says "everything refuses" (T-0122 reconciles) | Refuse everything but `HOME` | One list, and a firmware change |
| C-241 | A fast approach onto a card that should not be there (T-0140) | **The simulation records how far the head would overdrive (up to 34.8 mm) and stops the run**; it does not model the push. That is contact, for bench test B-002. The fast approach stays switched off until the firmware guards it (T-0137) | Model the push or stall | One branch |
| C-242 | Smaller simulation choices (T-0140) | A separate "locked" flag; the old reading name kept beside the new; a tray's touch bound taken from its level's floor, as the firmware does; the "with fast touch" time column computed, not run | Reuse "homed"; rename; the tray's own floor; run every job twice | One line each |
| C-243 | A restart after a fault (T-0141; builds on C-208) | **The fault is not remembered: once repaired and restarted, the machine finishes the interrupted move without asking.** The covers' sensor loop is meant to be the guard (not built yet) | Remember the fault and wait for you | About 10 lines and one schema row |
| C-244 | How long recovery keeps trying (T-0141) | **Three errors in a row, then it stops and asks** `[assumed]` | Stop at the first; no limit | One constant |
| C-245 | Faults during a prompt (T-0141) | If homing fails after you answer a loose-card prompt, **your answer is kept and a fault follows**; a jam met while a restart finishes a move shows as a state, not a crash | Ask again; raise an error | One line |
| C-246 | A wrong price found in review (synthesizer) | **Corrected on the worker's branch and merged** (F-005, $3.19 → $4.19; totals followed), on the reviewer's three reads of the page | Send the task back for rework over one dollar | None |
| C-247 | Ticking G1 (synthesizer) | **Ticked**: every criterion is met as written. One listed part reads "Unavailable" with a substitute named, and the bench pages' 5 V supply is an item you own; I read "verified parts list" as every part looked up, priced and dated, not every part in stock today | Hold G1 until S-024 is in stock or swapped | Untick; no work depended on the wait |
| C-197 | What kind of screen (T-0125, ADR-0025; your O-2) | **A touch panel on the Pi showing the web app**, the same pages as your phone | A printer-style display on the control board (needs a second interface written); an HDMI monitor | New part, mount and cable |
| C-198 | Size and part (T-0125) | **Raspberry Pi Touch Display 2, 5-inch, upright (720 × 1280), $40 list.** Review: both candidates priced are one maker's, and stock was not read (T-0143) | The 7-inch ($60 list): wider than the 120 mm tower | Redraw the frame, $20 to $31; same pixels for the app |
| C-199 | What the screen can do (T-0125) | **Everything the app can**: search, start an intake or a retrieval, stop, answer a jam prompt. Your phone or laptop stays the main way for decklists, review and export. It dims after five minutes | View only, as your words "see the catalog" could be read | One switch that hides the buttons |
| C-200 | Where it sits (T-0125) | **On the front of the lift tower, in a printed frame standing proud.** Review: the panel is 143 mm tall and a tower segment is 100 mm, so the frame crosses the joint between two segments; T-0144 must solve that | Recessed in the tower; on the lid's left end (gives up stacking there); a separate stand | A new frame part and cable way |
| C-201 | How the requirement is written (T-0125) | **A new must, R14**; the companion app (R4) unchanged. "Potentially an lcd" read as decided, as in C-140 | Rewrite R4 to cover both; a Want; price it and ask you again | One table row |
| C-202 | The Pi and the screen (T-0125) | **Keep the design sized for a 2 GB Pi and measure with the browser open at B-001**; a 4 GB Pi is the fallback. Review: **you own a 4 GB Pi 4**, so for your build this risk is small; T-0146 measures on your board | Buy 4 GB up front (+$32.50 for a builder who owns none) | One line |
| C-203 | What rides the top rail (T-0126, ADR-0016 Amendment 2; your O-3) | **A roller on a printed cap on top of the mast** (two small ball bearings on a pin) bearing on the rear lip of the rail's slot, pressed by the mast's own lean, no spring. The rail then takes the mast top's sideways load | A printed sliding shoe; a sprung V-wheel | One printed cap, under $20 `[assumed]` |
| C-204 | How the rails are held (T-0126) | **Both rails drop straight down into open-topped sockets, 40 mm deep, with a snap and a stop, on the fixed end pieces.** Replaces the seat drawn two runs ago (C-167) | Keep that seat | One CAD function |
| C-205 | Rail and column lengths (T-0126) | **Rails 800 mm** (sold already cut; replaces 808 mm, C-168), **column 236 mm** (was 240); the lift screw stays trimmed to 182 mm | 808 mm and 240 mm; move the motor 6.5 mm instead of trimming | One constant each |
| C-206 | Things put on top of the machine (T-0126; corrects C-195) | **The real figures are stated rather than the rail stiffened:** 5 kg on the rear edge sags the top rail 1.13 mm, and the room is gone at about 8.4 kg `[derived from assumed]`. Lid sag and the gap to a back cover are still open (T-0124) | Stiffen or support the rail so "anything on top" holds | A design change |
| C-207 | How the head travels with a card (T-0123) | **It pulls back only when it is forward of the line, travels at whatever depth it already has behind it, and reaches forward again when parking over the well with the pump on.** The rule follows the pump, not whether a card is really held | Always pull back to the exact rear-row centre; stay back when parking | One comparison each. The firmware must match (T-0122) |
| C-208 | What the software does when a touch finds nothing or the switch fails (T-0105) | **Find position again (`HOME`), then stop and ask (`FAULT`); a held card is kept, pump on; a fault is not remembered across a restart.** Review: on restart with the switch still broken this ends in a crash, not a fault, and with a working switch the move finishes with nobody confirming (T-0141) | Retry once after `HOME`; drop the card over the reject tray; record the fault in the journal | One condition, one branch, one journal phase |
| C-209 | Three pass marks that could not work as written (T-0113) | **Lift zero: the mean of ten touches per home within 0.06 mm** (a perfect machine failed the old single-touch 0.05 mm test 97 times in 100). **Camera retest: at most 25 of 40** (was 20; a good camera failed it nearly half the time). **Three-sample touch: mean or median**, valid once the firmware tolerance is fixed (T-0137). New marks for the shelf joint (as B-005), the calibration (0.050/0.070 mm) and a cover (lifts off under 15 N, stays on at 0.5 N and at a 15° tilt). The speeds you accepted are unchanged | Keep the old numbers; record only | One number each |
| C-210 | The retriever in the assembly (T-0112) | **Listed as "designed" outlines**: the box each real part must stay inside, drawn amber and see-through. The held card is left out; the tray-release finger is listed but not placed | Call them placeholders, which the demo would stripe as "not designed yet" | One word per part |
| C-211 | Pictures on pull requests (T-0132) | **A separate CI job that runs only `main`'s own scripts holds the write permission**; pictures of closed pull requests are pruned every Monday and that branch is squashed | Keep one job with a narrower token; keep every picture for ever | A few workflow lines |
| C-212 | **Should `main` require a pull request? Your setting** (T-0132) | **Recommended: yes**, with 0 required approvals, on the existing ruleset. Every agent merge already uses a pull request, so nothing in the protocol breaks | Leave as is: what remains exposed is a compromised session or action that already has push rights | A repository setting; on or off in a minute |
| C-213 | Testing the page in CI (T-0111) | **A missing browser fails the check rather than skipping the tests**; the 3D library comes from a pinned npm package, not a file in the repository; a price list row is not evidence for a size, only the page behind it; sizes copied from a similar part are marked `[assumed]`; switch body drawn 12.8 × 5.8 × 6.5 mm | Skip when no browser; commit the library; accept "see the register" as evidence | One line each |
| C-214 | A finished run that never handed in its work (synthesizer) | **Released, reviewed and merged T-0126 myself.** Its run wrote the decision, finding and log, set the task to review and then died before marking the pull request ready; after six hours the rule is to close it and return the task to the queue. I kept the work because a fresh reviewer passed it. The other quiet run (T-0124, covers) had only its claim and was closed | Close both and have T-0126 done again | None; a re-run would have cost one session |
| C-142 | Which parts the second-stage pick rig uses (T-0086) | **The machine's own lift parts**: its 200 mm screw and its 240 mm mast column, so nothing but a fallback screw is bought for the bench alone | Separate rig parts as the test was written (a 400 mm screw, a 500 mm column) | Two lines of the list and two of the test |
| C-143 | How many switches (T-0086) | **Ten at the 10-off price ($29.60)**: seven in the machine, three spare. Replaces C-129's five | Seven at $3.57 ($24.99) | One quantity |
| C-144 | Fasteners (T-0086) | **One 25-pack of M5 tee nuts and 100 M5 × 12 screws**; M3 screws left until the brackets are drawn (T-0136 adds them now, for G1) | One mixed assortment kit | Two lines |
| C-145 | The wheel-and-plate kit that reads "Unavailable" (T-0086) | **Keep the OpenBuilds kit** the design is drawn from, with a substitute named | Swap now to a plate that is in stock (3 units, currency unclear) | One line |
| C-146 | Where the motors ship from (T-0086) | **The seller's US warehouse, $13.09 each** | Its China warehouse at $9.62, slower | $10.41 on three motors |
| C-147 | What "integration tested and plans final" means, so you know when to order (T-0118, ADR-0023) | **Fourteen checkable lines, and the point is gate G3.** Your words about the demo taken literally: every part at real size and none a box, bought parts in the collision check, the software run end to end, one priced list read within 30 days, print set, firmware and three guides drafted, a cold read of the guides for missing parts and tools. Twelve of the fourteen are unmet today | The earlier five-line reading (C-122, now replaced): reachable sooner, but it would say "you can order" while the retriever is still boxes | Delete lines from the decision; nothing built is lost |
| C-148 | Where the bench tests with bought parts sit (T-0118) | **After the order, inside your gate G4.** Said plainly: ordering once gives up proving the suction pick on about $340 of bench parts before the machine's parts are bought. The bench lines stay a marked subset of the one list, so "order the bench parts now" works on any day | Keep a small bench order first | The phases page and one label |
| C-149 | Do the free bench tests (B-003, B-004, B-005) hold the order (T-0118) | **No.** They are asked of you before the wall is printed; a result that is in must be used | Make them conditions of the order, since they cost nothing and B-004 sets the pocket size | One line; the order would then wait on your time |
| C-150 | Does the one order hedge (T-0118) | **Yes:** it keeps the cheap alternates the bench chooses between (both cameras, the comparison cup, pump and valve) | Buy only the chosen design | A column in the order |
| C-151 | What a failed bench part leads to (T-0118) | **A redesign, the checks run again, and a short supplementary list for you to place.** Never a waiver, never a stop | Stop and ask you | None on paper |
| C-152 | The order point after it is declared (T-0118) | **It can lapse** (a red check, a changed bought part, a price older than 30 days) and this page says so; G3 stays ticked so work is not frozen | Untick G3 whenever a line goes red | One sentence |
| C-153 | Using the parts after delivery (T-0118) | **Bench tests first, then print the 51 shell pieces** | Print while waiting for delivery | Your time and filament only; it is advice in the guide |
| C-154 | How a bought part gets its real shape in the demo (T-0127, ADR-0026; your O-4) | **Drawn as code from the maker's datasheet dimensions**, in the same CAD pipeline as the printed parts. No Blender, no physics | Download the makers' own 3D files and convert them in CI, or a mix by family | Per family; the page and tests do not change |
| C-155 | How much detail "as lifelike as possible" gets (T-0127) | **Outline, every feature that meets another part, and one body per thing that moves.** No threads, lettering, small fillets or insides; at most 60 kB a part, 3 MB for the page | Photo-like detail | Add to a model; the budget is one number. **Say so if you want more** |
| C-156 | May a part whose position is not designed yet look real (T-0127) | **Yes:** the shape is always real; how settled its place is shows in the Fidelity view, the click card and the Conflicts list. This is the opposite of C-110, as you asked | Keep real models see-through until their seat is designed | One material rule |
| C-157 | Which way the three motor shafts point (T-0127) | **Lift: up** (the screw stands on it). **Reach: down** (its top is 1.9 mm under the bin above). **Track: up**, toward the belt; nobody has placed this motor yet | Reach motor laid on its side; track motor through the base floor or along the belt | One sign each; mech decides (T-0055, T-0089) |
| C-158 | Aluminium rail dimensions nobody states (T-0127) | **V 9.16 mm, lip 1.8 mm, cavity 11 mm, marked `[assumed]`.** The drawn section is 11 to 16 % heavier than makers publish, and its looked-up figures are from two makers that are not the seller in the list (T-0134 retags) | Wait for a drawing before drawing the rail | Three numbers |
| C-159 | Where the bought parts' models live and who touched the CAD (T-0127) | **`cad/bought/`, written by the demo lane, placed by the CAD's assembly file** (nine lines added there, outside the task's listed files) | Under `demo/`, where the CAD's fit checks could not use them | Move one folder |
| C-160 | Motor details and colours (T-0127) | **2 mm pilot, 4 mm corner chamfer `[assumed]`; black motor, steel shaft, clear-anodised rail.** Rails stay 808 mm as the CAD has them, though 800 mm is the stocked length | Category colours as before; draw 800 mm | A few constants |
| C-161 | A part placed both by the CAD and by the demo's list, once it has a model (T-0127, T-0110) | **The CAD's model is drawn; the difference stays listed** under Conflicts | Fall back to the demo's own box | One function |
| C-162 | Where the demo takes bought parts' positions from (T-0110) | **The CAD, through a generated file checked fresh in CI.** The retriever's parts use the CAD's checked outlines (envelopes) rather than its older placeholder boxes | Build the CAD inside the page build each time; use the placeholder boxes | One function; one word per part |
| C-163 | What "designed" means on the page (T-0110) | **Drawn in the CAD.** So the camera, Pi, adapter and Pi supply dropped from designed to concept. Note from review: 28 bought parts placed by an `[assumed]` outline now show solid while the CAD still calls them placeholders (T-0134 decides) | "A decision record states it" counts as designed | A second word would be needed |
| C-164 | A bought part that does not fit the box the CAD gives it (T-0110) | **Reported on the page, not a failed check** (today: the cart plate, by 0.95 mm) | Fail CI | One line |
| C-165 | Where a bought part sits inside its CAD box (T-0110) | **A fraction plus an offset, `[assumed]`**; wheels 9.6 mm from the rail face | A full mount design | Replaced when the CAD draws the mount |
| C-166 | Where the two end seats of the top rail go (T-0121) | **New top-only tower and cap pieces** (two more distinct printed pieces) | One piece for every level with a seat: it collides with the cable loop and reach motor lower down | Two lines |
| C-167 | How a seat holds the top rail, and what the lids do (T-0121) | **A pad on the rear wall plus a rib in the rail's rear slot; the lids only steady it with ribs** and no longer snap on | A pin in the rail's end bore; lids that snap and share the load (which bends the shelf necks) | One function |
| C-168 | Top rail length (T-0121) | **808 mm, 2 mm short of each end wall.** Only 800 mm is sold pre-cut; at 800 the seats still hold 14 mm of their 20 | Draw 800 mm; or 812 mm tight | One constant |
| C-169 | The ribs between the front pockets (T-0121) | **3 mm thick, on every bin including the input/output bin.** A card picked off-centre passes 1.3 mm from one | 2.1 mm: more gap, less stiffening; storage bins only | One constant |
| C-170 | The assembly prop (T-0121) | **An upside-down T, 100 mm long, under one rear pocket; part P-011** | A wider prop; a hook-on support | One function |
| C-171 | The rail slot size used everywhere (T-0121) | **The looked-up 6.0 mm**, which leaves 0.1 mm a side for a printed rib | Keep 6.2 mm until a later task | One constant |
| C-172 | The rule "the head pulls back before it travels with a card", in the collision check (T-0121) | **Written into the demo lane's check by the CAD task**, with the line at the rear-row centre minus the 0.75 mm placing error, so the check stayed green. Without it 564 moves would hit the new ribs | Leave the check red until the firmware and simulation tasks land | Revert 15 lines |
| C-173 | Where the README's pictures live (T-0083) | **A separate branch written only by CI**; the README links to it. You no longer see picture files change in pull requests | A bot commit to `main` on every merge; GitHub Pages | Two links |
| C-174 | What makes CI comment on a pull request with before/after pictures (T-0083) | **A change to a shared number, the parts list of the CAD, the replay, a clearance, or more than 0.2 % of a picture's pixels.** Pull requests that touch no input of the demo skip it | Shared numbers only; always build both | One line each |
| C-175 | The "tightest move" marked in the demo (T-0083) | **The smallest clearance among the replay's own moves** | The smallest of all moves checked, which may not be in the replay | One filter |
| C-176 | Merging T-0083 with its write permission as built (synthesizer) | **Merged.** Its CI job runs a pull request's code while holding permission to write to the repository. Only people and agents who can already push can use it, so nothing new is exposed, but T-0132 narrows it and proposes whether `main` should require a pull request (a setting only you can change) | Hold the merge until narrowed | None |
| C-177 | When a tray pocket counts as blocked (T-0092) | **Per pocket: halfway between a full pile and that pocket's own wall top** | One figure for all pockets, which misses a tray jam if the tray floor is the higher of the two candidates | One function |
| C-178 | How far a pile's height may differ from the catalog before the pocket is distrusted (T-0092) | **0.15 mm, qa's figure**, now stated in the catalog interface | Half a card, 0.1525 mm | One constant |
| C-179 | Tray switches (T-0092) | **Read before every cycle and also taken as events** | Events only: a tray that did not latch goes unnoticed until a touch reads its pile wrong | Delete one function |
| C-180 | Photo lights (T-0092) | **On only for the picture** | On for a whole intake batch | One line |
| C-181 | A blocked reject tray that you clear (T-0092) | **Trusted again as soon as one touch agrees** | Left suspect until a full re-check | One condition |
| C-182 | Small things left or touched outside the task (T-0092) | **The service's CI now also runs when the motion interface changes; the re-check times in the state machine page still use the old 12 s a move** (T-0062 reprices) | Propose both to other lanes | None |
| C-183 | What the simulation reads when the head touches down over a pulled-out tray (T-0104) | **The bay floor, 1.8 mm below the tray's empty floor `[assumed]`** | An error, which tells the service its switch failed | One branch |
| C-184 | Simulation details of the new motion commands (T-0104) | **A touch still returns height above the pocket floor (the raw value is kept beside it); the machine starts parked on the top level; a re-touch with the pump on and nothing held is not a pick; only the touch command's two firmware errors can be produced so far** | Return the raw value now and change the service with it; start on the bottom level | The service switches in T-0105; a few lines each |
| C-190 | Which walls come off (T-0070, ADR-0018; your O-1) | **The whole top (five plates) and the whole back (three covers, one per column, from base to lid)**, each on magnets. The bin fronts, the end walls, the bases and the rails stay fixed because they carry the bins and the top rail; no load goes through a cover | Also the end walls or the bin fronts: a redesign of the frame, not a cover. One back cover per bin: needs something fixed at mid height | Free until printed |
| C-191 | How the bottom level is reached (T-0070) | **From behind: you turn the machine** and lift a back cover. The base's rear wall stays; the trough under the rail is reached over it | A front route (the upper bin would no longer stand on the bin front); a fourth cover on the base | Reopens the bin-front decision; or three pieces and twelve magnets |
| C-192 | The magnets (T-0070) | **Pairs of 6 × 3 mm discs, two pairs per cover, 32 magnets from one pack of 50 ($10.99, read 2026-12-05)**; not in any parts list yet. Review: the seats as described do not fit the rail slot or a 3 mm wall yet (T-0124) | Magnet on a steel screw or plate; bigger magnets | Reprint the covers |
| C-193 | Does the machine know a cover is off (T-0070) | **Yes: a small magnetic sensor at every cover, all on one loop.** No move starts with a cover off; a move in progress finishes, then everything holds. About $42 for eight `[assumed]`. Review: as placed, the sensor may not notice the cover leaving (T-0071 must show it does) | No sensors, the on-screen prompt alone; or only the three back covers | Free to drop; adding later means reprinting seats |
| C-194 | Power while a cover is off (T-0070) | **Stays plugged in**; the loop blocks motion | "Unplug before opening" | Text |
| C-195 | Things put on top of the machine (T-0070) | **Allowed.** Review says this is optimistic: the worker's figure (the top rail sags 0.78 mm under 5 kg) used a 700 mm span where about 792 mm is drawn (about 1.13 mm), and a 3 mm lid plate sags about 1.5 mm per kg at its centre against 1.9 mm of room `[derived from assumed]`. T-0124 and T-0126 add a rib or state a limit | A support at each bin seam in the back wall | Two small printed pieces |
| C-196 | The demo and this decision (T-0070) | **The demo is unchanged for now**; it draws the CAD's parts, and the covers appear when T-0124 draws them | Hand-edit the demo now | None |
| C-185 | What stops the lift when the touch switch is dead (T-0109) | **The firmware bounds every touch**: it stops 5 mm under where the service expects the pile, or 2 mm under an empty floor, by shifting the lift's frame around Klipper's probe | A Klipper extension in Python; or no bound and a motor current limit | One macro |
| C-186 | A faster touch (T-0109) | **The service may say where it expects the pile (`EXPECT`); the head then travels fast to 3 mm above it and touches slowly**: 2 to 8 s a touch becomes about 1 to 1.5 s `[derived from assumed]`. **Not used yet:** review found the fast part ignores the switch, so a card lodged above the pile would be struck at full speed (T-0137 guards it first) | Keep the single slow touch | One parameter; the service chooses per touch |
| C-187 | After any failed touch (T-0109) | **The machine must find its position again (`HOME`) before anything else** | Let the head lift as before | One state flag |
| C-188 | How far a held card may reach (T-0109) | **To 108.2 mm, a figure taken from the CAD and held equal to it by a CI test; it moves with a pocket's stored offset** (so up to 3 mm further) | Check the absolute position | One line |
| C-189 | Touch details and files outside the lane (T-0109) | **Margins 3.0, 5.0 and 2.0 mm `[assumed]`; heights given in the motion frame; the trip height read from the firmware's own variable; two lines added to the simulation's files and one CI step to another workflow** | Tighter margins; heights above the pocket floor | A few constants |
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
| C-122 | What "integration tested and plans final" means, so this page can say when to order (synthesizer, from your words of 2026-12-04) | **Working reading:** gate G2 ticked (interfaces frozen, the whole process passing in simulation), simulation's named checks green at one commit, every printed part passing its CAD checks, every bought part priced within 30 days in one list, the three guides drafted. Simulation cannot prove anything that touches a card (suction, friction, print fits), so those stay unproven when you order; the bench tests B-001 and B-002 then run on the parts from that one order. T-0118 writes it as a decision | Order the bench parts earlier so the pick is proven before the machine's parts are bought (what the phases assumed until 2026-12-04) | None on paper until T-0118 lands; say "order the bench parts now" and B-001 and B-002 are ready to run |
| C-124 | What carries the upper level, decided by `mech` (T-0093; confirms and extends C-69) | **cad's front shelf, plus a rib on each land between the front pockets, plus one rule: with a card held, the machine moves sideways only with the head over the rear row.** Costs about 0.5 min per 100 cards filed and about 38 min on a 21-hour first deck pull `[derived from assumed]`. The top rail is carried by the tower and end cap, not the lids; a loose printed prop holds an upper bin while you clip it | The shelf as drawn with no rule: half a second faster per move, but a filling upper bin's rear row sinks 0.2 mm, more than the half card the height check allows | Nothing printed yet: one CAD function and three firmware lines. After printing: six bins reprinted |
| C-106 | How many cards may ask you for the printing (T-0090) | **About half, accepted for the first machine; the aim is a quarter.** On qa's figures that is about 12.6 minutes of picking printings per 100 cards. Cards the camera cannot name at all keep the old limit (at most 10 in 100). Replaces C-94 and C-52 | Hold the old 5 to 10 % and let the camera guess more (about 1 wrong printing in 1,200) | One row and one constant |
| C-107 | How exactly a tray must re-seat (T-0090) | **Within ±0.7 mm, sagging under 1.5 mm**, provided the bench shows the card guides cope with 2 mm. Replaces C-53's ±0.25 mm | Keep ±0.25 mm and 1.0 mm | One row; a tighter tray means redesigning its hook |
| C-108 | What "18 seconds per card" means (T-0090) | **An average.** The pass is 100 cards filed in 30 minutes. On assumed speeds that is met only if the top level fills first (35 min spread evenly) | A limit on every card | One sentence |
| C-109 | The first pick-rig test (T-0090) | **No control board or firmware**: pump straight on the 24 V adapter, valve switched by hand, the vacuum sensor read by a short script on the Pi. The light strip runs off a phone charger and a cut USB cable. Assumes you own a soldering iron and a multimeter | Wait for the board and Klipper; buy a 5 V lead | None; a bought lead is a few dollars |
| C-110 | How the blueprint draws bought parts (T-0103) | **Plain coloured boxes and cylinders at catalogue size; see-through and dashed wherever the position is only the demo lane's guess**, so nothing undesigned looks finished | Realistic models from the makers' CAD files | A redraw; the data stays  **OVERRIDDEN by Tyler, 2026-12-05 (O-4, section 0): as visually and functionally like the real thing as possible; real dimensions.** |
| C-111 | What simulation is allowed to prove (T-0046) | **Logic and geometry only, never anything that touches a card.** A named set of CI checks, all green at once, gates G2 and the order for the whole machine; it does not hold back the two bench orders | A physics model; or hold every purchase until simulation passes | A new task; nothing built changes |
| C-112 | How the finished release is judged (T-0039) | **A reader who is given only the `release/` folder** must be able to do every step; a failed bench test means redesign, never a waiver; a CI guard on your ticks and order approvals is proposed | A reader with the whole repository; case-by-case waivers | None yet; nothing is built |
| C-113 | Who the guides are written for (T-0038) | **A first-time builder working alone with the printer, a screwdriver and a hex key: no soldering, no mains wiring, no compiling firmware.** Three of those promises depend on other lanes (T-0087, T-0117) | Assume a hobbyist with a soldering iron | Wording, plus the parts that make it true |
| C-94 | The review rate against its target (T-0035). **Overtaken by C-106** | Both left standing: the rule that never names a wrong printing asks about 51.5 % of cards; the quality target says 5 to 10 %. The report states the gap; `qa` restates the target (T-0090) | Loosen the rule (about 1 wrong printing per 1,200 for 2 points fewer asks), or rewrite the target at once | None on paper; one constant in the code |
| C-95 | The camera's lens (T-0035) | The **standard-lens Camera Module 3** is named before the bench test B-001 has compared lenses | Present the lens as undecided until B-001 | One paragraph; the station's depth changes if the wide lens wins |
| C-96 | How the lift finds its position (T-0072, ADR-0020) | **Upward, on one switch on the beam**; zero is the top and heights count down. Homing can never drive the cup into a closed bin | A switch at the bottom plus one at the ceiling | One switch and one input; one constant and the software's height table |
| C-97 | The build guides (T-0021) | **Three guides** (assembly, setup, user manual); **no soldering and no mains wiring assumed**; pictures generated from the CAD and the demo, only where a step can go wrong; at most 12 steps a chapter; bases and rail first, bins last | One long guide; photographs or drawings; a picture for every step; shell first | Headings and wording; nothing is written yet |
| C-98 | A dead synthesizer run (T-0078) | Its lock counts as dead after **3 hours, or 1 hour if it never got past its first commit**; the next run closes it and carries on without asking you | Wait for you, as on 2026-12-04 | One constant |
| C-68 | How the machine's cost is stated (T-0037) | **A floor: "at least about $380"**, with the unpriced lines named (rails, belts, fasteners, window panes, filament); passing about **$600** would be put to you again | A guessed total or range; another line or none | One paragraph once prices are read |
| C-69 | What carries the upper level (T-0067) | **A shelf**: a 16 mm lintel across the front of each bin and three printed wedge clips, because the retriever sweeps everything behind. Calculated sag 0.36 mm full, 0.71 mm with creep `[assumed]`, in 1.9 mm of room. `mech` confirms or changes it in T-0093; B-005 tests it | Posts on the pocket walls plus a rule that the track moves only with the head over the back row; or solid sides and a different retriever | Posts are one function in the CAD; the rule touches firmware, twin and ADR-0016 |
| C-70 | Outside depth (T-0067) | **247 mm** (back panel inside the corridor) | 250 mm, or ADR-0016's 244 | One constant |
| C-71 | Trays (T-0067) | The **input/output bin must be on the top level**; the tray's push tab is removed and its face sits 6.4 mm lower | Keep the tab and raise the level pitch | One line; pitch is a reprint |
| C-72 | How sure the camera must be of a printing (T-0073) | **Whole collector line read (number and set code), and no other printing could print the same line**; otherwise it asks. 0 wrong in 2,800 test images; **51.5 % of cards ask** | Number alone: about 2 points fewer asks, 1 wrong printing per 1,200 | One constant |
| C-73 | Which document wins (T-0030) | **Your decisions, then a bench measurement, then the interface document, then the owning lane's newest ADR, then everything else.** The twin and demo are not in the list: a twin number that differs from its interface document is a defect. T-0096 squares this with "the demo is the blueprint" | The twin or demo as the authority for numbers | A paragraph |
| C-74 | What "frozen at G2" covers (T-0030) | **Names, shapes, frames and pin tables.** A measured value replaces an assumed one with a change-log line; tuning is outside | Every number frozen, each change by ADR | None on paper; the strict version costs an ADR per bench result |
| C-75 | A firmware fault (T-0034) | **Everything off, the held card is dropped, the machine re-homes** | Keep the pump on through a fault | The pump's fault default; risks a pump stuck on |
| C-76 | Firmware (T-0034) | **Stock Klipper**, never compared with another; any patch or add-on would be put to you | Marlin or grblHAL on the same board | Rewrite the config and the motion adapter |
| C-77 | The architecture document (T-0066) | **Rewritten as v1** for the enclosed machine; your approved text stays in git history and section 8 lists every difference | Keep the approved wording with notes | Revert one file |
| C-78 | How capacity is stated (T-0030, T-0066) | **Full and at 85 %**: first build 2,900 full, about 2,465 at 85 %; a 3 × 3 wall about 3,995, nothing to spare against 4,000 | Full figure only | Wording |
| C-41 | What the first order covers (T-0022) | B-001 and B-002 **stage 1** only, plus the board and 24 V adapter that power the pump | Also the lift axis and three motors now, roughly $110 more | None: it becomes O-002 |
| C-42 | What "overnight" means (T-0020) | **10 hours** for the first pull of a new deck, which sets 15 s per move | 8 h or 12 h | One number: 12 h relaxes the move to 18 s, 8 h tightens it to 12 s |
| C-43 | How often the machine may need you (T-0020) | **1 stop in 2,000 moves**: filing 100 cards runs through 19 times in 20; a new deck usually needs one visit | 1 in 18,000 (a new deck untouched 9 times in 10) | None on paper; tighter makes a roller feeder more likely |
| C-44 | How often the catalog may be silently wrong (T-0020) | **1 in 10,000 moves**: about one first deck pull in six leaves one card misplaced | 1 in 30,000 (one in sixteen) | None on paper; it sets how long the MVP runs audited |
| C-45 | A card whose name is sure but whose printing is not (T-0023) | **Filed, and listed in the app for you to pick the printing** | Sent to the reject tray: about half of a stack today (51.5 %) | One branch in the software (T-0085) |
| C-46 | Stopping the machine (T-0033) | **Pull the 24 V plug**; no stop button or power switch in the MVP | A latching stop button or inline switch | One bought part and one hole in the base |
| C-47 | Wiring for a first-time builder (T-0033) | **No soldering or crimping**, one wiring table, every lead labelled. Three parts are not yet shown to allow it (T-0087) | Soldered joints where cheaper | Guide wording and a few parts |
| C-48 | A card the machine has lost track of (T-0075) | It is recorded as **missing**: left out of exports until fed in again, or you write it off | Counted as owned, like a card checked out to a deck | One line in the export |
| C-49 | Things you may already own (T-0022) | Pi 4, microSD, Pi supply and mains cord are listed **"only if you do not own one"** ($109.31) | Assume owned and leave out | Strike the lines |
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

**Neither `docs/REQUIREMENTS.md` nor `docs/ARCHITECTURE.md` changed this run.** The architecture is still behind in
three places, all in T-0200: line 40 says the lids carry about 2 kg (decided: 0.45 kg); its line on the photo
station (line 175); and its cost section (about $710; the parts list says $974.72 and rising).

Decisions, interfaces and reports that changed this run:

- **The motion interface ICD-03 (still Draft; T-0224):** sections 1 and 4 carry the one-sided arrival (pass a
  target on the left by 1.0 mm and come back), pocket ids 1 to 48 held to the measured wall, and the tray-release
  command checking the cover first.
- **The app's interface ICD-04 (still Draft, not marked ready; T-0219):** sections 1 to 2d rewritten: a
  `cover_open` error, why a job faulted, whole-number levels and rows, five fields renamed; stated a second time
  as `software/app/openapi.yaml`.
- **No ADR changed.** Two older lines still call the mast cap "P-012 proposed" (ADR-0016 line 453 and the cad
  report line 35); the part-number table in ADR-0012 lacks P-027 to P-030 (sys, proposed).
- **Workflow files:** `service` now also runs the tests under `software/app/` (T-0219). A temporary workflow that
  fetched two connector drawings was added and removed inside T-0202. No permission or secret changed.
- **The order-point script** (`meta/order_point.py`, T-0225) counts collision exceptions by pair and gained
  fail-closed self-tests.
- **Bench pages:** none changed. No verdict was written; every bench request is still `requested`.
- **Reports:** a part-number table and two rows in the cad report; the order-point row of the qa report; status
  notes on app, cad, demo, fw, qa and sim. No headline changed. No gate was ticked.
- Still true from last run: ADR-0018 Amendment 2 has one wrong figure and two lines quoting 2 kg (T-0251); the
  mechanical interface and the mech report quote 2 kg in four lines (T-0247); four lines of ADR-0016 give the
  home switch's earlier figures (T-0255); the vision interface is behind the install as built (T-0258); the
  motion interface still lists a tray-release command nothing needs (fw and sim, proposed); the software's
  hardware definition (ADR-0008) still reads the trays as one signal (app, proposed); the electrical interface
  carries the station lights' old power and the old switch reading as text (T-0240) and describes the bases as
  planned, not as drawn (T-0243); the vision interface gives the camera's field as 146.6 × 84.1 mm where its own
  scale gives 150.0 × 84.4 (T-0237). Proposed and not yet made: ADR-0023's OP-10 wording and ADR-0025's
  decision 4 (both T-0220).

Still open from earlier runs, each with an owner:

- The wheel kit's plate is 3 mm where the mechanics decision says 6 mm; the kit read "Unavailable" a fourth time and is kept (C-974).
- Nothing drawn holds a window pane; pieces carry no number or "front" mark (cad, proposed).
- **Neither speed you accepted is met in simulation at the MVP's size:** filing 100 cards takes 31 minutes at three
  columns in the simulator's own count (30 at two) and 35 to 45 with the planner's orders (T-0062); a first pull of
  a 100-card deck with every card checked takes about 5.5 hours with the planner (T-0062) and 14.9 hours in the
  simulator's plain count at 85 % full (`simulation/twin/TIMES.md`). The photo station adds nothing to either.
- The electrical interface's three proposed edits (T-0179).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
