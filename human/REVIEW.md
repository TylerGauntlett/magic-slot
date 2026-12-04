# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-04, R-20261204-1757-synth.
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Order O-001 is still waiting for your approval** (section 3): bench parts for the two bench tests, **$320.67**
   needed, at most **$398.74** now that the Pi lines are struck, about $90 shipping `[assumed]`, before tax. Strike
   any line you do not want, then write "approved" beside it. The pump and valve set has about two weeks' lead time,
   so this is the longest wait in the project.
2. **Three more lane reports are readable, seven of eleven in all**: [sys](../lanes/sys/RECORD.md),
   [fw](../lanes/fw/RECORD.md) and [bom](../lanes/bom/RECORD.md) are new; [cad](../lanes/cad/RECORD.md) was rewritten
   for the drawn shell (section 2).
3. **`docs/ARCHITECTURE.md` was rewritten** to describe the enclosed machine (section 6). No decision in it is new.
4. **The machine will cost several times the first guess**: at least about $380 in bought parts, with rails, belts,
   fasteners and filament still unpriced, against $110–160 in the spec (C-68, bom report decision 3).
5. **About half of all cards will ask you which printing they are** (C-72). The camera now never names a printing it
   cannot prove, which took confidently wrong printings from 9.2 % to none in the test, at that price.
6. **Bench jobs that need nothing bought** (section 4): measure real cards (10 minutes), print the tolerance coupon.
   A third is being written: load-testing the printed joint that carries the upper level (B-005).
7. A synthesizer run stalled at 15:58 UTC when its session hit its limit and held the lock for two hours with seven
   pull requests waiting; you cleared it. Nothing was lost. A rule so that the next one clears itself is in T-0078.

## 1. See it — the 3D demo (the project's blueprint, ADR-0017)

**https://tylergauntlett.github.io/magic-slot/** — live; last published from `main` at 9d059b1 on 2026-12-04.
It is also at the top of the main `README.md`.

The machine is closed, stackable bins (ADR-0015) with the mechanics of ADR-0016: the track runs in the base, the mast
stands in a corridor at the back, a fixed beam reaches over the pockets, and the retriever changes level in a lift
tower at the left end. A stack on the feed tray goes in card by card, each picked, photographed and filed; one pick is
forced to miss and the machine recovers; the catalog is searched; two cards come out to the retrieved tray, one dug
from under three others. At the end the head presses the tray's latch, the tray pops 18 mm, and a hand pulls it out.

Today the demo is drawn by hand from the twin's numbers, and since this run **it lags the drawn parts**: the printed
shell (T-0067) is 247 mm deep, not 244, has a 16 mm lintel across the front of each bin, open bin sides and no push
tab on the tray. Every card is now photographed at the station with the lights on, and the page refuses to show a
movement the twin did not make (T-0063). T-0079 and T-0080 make it draw the real CAD parts; T-0081 to T-0084 check
collisions along the motion and show what each pull request changes.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. "Proposed" means written and readable now.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 5 of 9 | **Proposed**. Look first at the time table: one card in minutes, a first 100-card deck overnight. Its 2,600-card figure is now about 2,465 | not yet |
| [bom](../lanes/bom/RECORD.md) | 2 of 5 | **Proposed (new)**. Look first at decision 3: the cost is a floor of about $380 with a list of what is unpriced, and $600 proposed as the line past which you are asked again | not yet |
| [cad](../lanes/cad/RECORD.md) | 6 of 12 | **Proposed, rewritten today**. Look first at decision 2: the upper level rests on a shelf along its front 19 mm, held by printed clips, and nothing printed has tested it | not yet |
| [docs](../lanes/docs/RECORD.md) | 0 of 2 | Draft | not yet |
| [elec](../lanes/elec/RECORD.md) | 3 of 7 | **Proposed**. Look first at decision 2: two wall plugs, no mains inside, no stop button. A note at its top corrects three figures; one more is wrong (it says O-001 includes a motor; it does not) | not yet |
| [fw](../lanes/fw/RECORD.md) | 2 of 5 | **Proposed (new)**. Look first at decision 3: after any firmware fault the machine drops the card it holds and finds its position again. Almost none of the firmware is written yet | not yet |
| [mech](../lanes/mech/RECORD.md) | 6 of 12 | **Proposed**. Look first at decision 3, why the lift tower exists. It still says 244 mm deep (247 as drawn). Nothing in it is proven on hardware until B-002 | not yet |
| [qa](../lanes/qa/RECORD.md) | 2 of 5 | Draft; its main content, the pass thresholds, is written (`lanes/qa/thresholds.md`) | not yet |
| [sim](../lanes/sim/RECORD.md) | 3 of 15 | Draft | not yet |
| [sys](../lanes/sys/RECORD.md) | 6 of 8 | **Proposed (new)**. Look first at decision 2: which document wins when two disagree, and what "frozen" will mean at G2. Then the capacity table in decision 3 | not yet |
| [vision](../lanes/vision/RECORD.md) | 4 of 7 | Draft (T-0035) | not yet |

No lane has all its tasks done, so none is at "report ready for final review". No report you have ticked was changed
(none is ticked).

## 3. Orders awaiting your approval

The only thing in the project that spends money. Approve by writing "approved" beside it (or telling a chat session).

- **O-001 — bench parts for B-001 (recognition) and B-002 stage 1 (hand pick rig)**: **$320.67** needed, up to
  **$502.19** with a Pi 4, card and supply (only if you do not own them, $109.31) and the optional lines ($72.21:
  comparison arm, calipers, hook-up wire); shipping about $90 `[assumed]`, tax not included. Every price was read
  on the seller's page on 2026-12-04. Nine to twelve sellers, one cart each; four things to check in the cart are listed in
  the proposal: [`human/orders/order-01-bench.md`](orders/order-01-bench.md). Unblocks B-001 and B-002 stage 1
  only; every lane keeps designing on `[assumed]` values meanwhile. Approval: _not yet_
  **You said (2026-12-04) you own a Pi 4 (CanaKit 4 GB starter kit) and a Freenove RFID starter kit**: the Pi, microSD
  and Pi supply lines are struck, so the most the order can come to is **$398.74**, and PiShop.us drops out. The
  Freenove kit probably also covers the optional wire set and a 5 V source for the light strip; not verified yet.
- Coming: **O-002**, the lift axis and motors for B-002 stage 2 (roughly $110 `[assumed]`), once its parts are
  priced (T-0077, T-0086). Not ready; nothing to do yet.
- The parts register still shows the three Pi lines as "only if you do not own one"; the order file is right and
  T-0086 brings the register into line.

## 4. Bench work you can do any time (nothing to buy)

- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print about 1.3–2 h, then measure): `human/bench/B-003-tolerance-coupon.md`.
  Gives the real clearances for every printed fit. Print files are in the `cad` CI run's `print-files` artifact.

Coming: **B-005 — load the shelf joint** (two cut-down bin fronts and three clips, household weights, read the drop
now and after a week). The request is being written (T-0095).

When O-001 arrives: B-001 and B-002 are being brought into line with the parts actually ordered and with the new
pass marks (T-0090); use the versions on `main` at that time.

## 5. Calls you can override

Agents decided these instead of asking. To override, write your choice beside one; the synthesizer turns it into
rework. C-68 to C-78 are new this run and are the ones you would notice; C-01 to C-17 and C-41 to C-49 are unchanged.

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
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
| **C-45** | A card whose name is sure but whose printing is not (T-0023) | **Filed, and listed in the app for you to pick the printing** | Sent to the reject tray: about a third of a stack today | One branch in the software (T-0085) |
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

Smaller calls, each cheap to reverse; the finding named has the alternative and cost. C-79 to C-93 are new this run.

| # | Finding | Chose |
| --- | --- | --- |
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
| C-52 | T-0020 | Review queue: up to 10 % of an awkward test deck, aiming at 5 % of ordinary filing (about 1 min of your time per 100 cards) |
| C-53 | T-0020 | Tray re-seats within ±0.25 mm. **ADR-0016 designs to ±0.7 mm; T-0090 reconciles** |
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

`docs/REQUIREMENTS.md`: no change. **`docs/ARCHITECTURE.md` was rewritten (v0 to v1, T-0066)**:

- It now describes the machine as decided since G0: closed bins 100 mm high, lift tower 120 mm and end cap 50 mm,
  fixed beam, photo station, trays, picks sequenced by the software on the Pi, two wall plugs. Its section 8 is a
  16-row table of every difference from what you approved, each with its source. **No decision in it is new**; all
  come from ADRs 0002 to 0016 and the interface documents. It says an interface document wins over it.
- Three figures in it are already behind and T-0097 corrects them: depth 244 mm (247 as drawn); the capacity row
  sets your approved "about 2,600" (at 85 % fill) beside "about 2,900 full" (like for like: about 2,465); no cost.
- The risk table moved to `docs/risks.md` (28 risks; new: a card lying where no hand can reach, T-0070).

Changes around them this run:

- **ADR-0003 and ADR-0015 are annotated, not rewritten**: every replaced statement has a dated note pointing at
  ADR-0016. Your ADR-0015 text is intact.
- **The printed shell is fully drawn** (T-0067): 15 distinct pieces, 51 in the first build, 818 × 247 × 273 mm, largest
  piece 247 mm. It differs from ADR-0016 in three ways: 3 mm deeper, a lintel across the front of each bin, and the
  upper level resting on a front shelf (C-69 to C-71).
- **Recognition** (T-0073): the result now says `exact`, `name_only` or `none`, as the interface asked.
- **The twin is the enclosed machine** (T-0063), tested against the text of two interface documents.
- **New disagreements found, each with an owner**: tray floor height 9.0 mm in the interface document against 4.8 mm
  drawn; lift tolerance ±2 mm against 1.9 mm of clearance; depth 244 against 247 mm (all T-0094); the 18 s per
  filed card pass mark against 23.5 s on the bottom level in the twin (T-0090).
- Still open from earlier: how the lift homes safely with the head down in a closed bin (T-0072, running); where the
  photo station sits (T-0088); a jam or dropped card inside (T-0070).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "approve O-001", "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
