# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-04, R-20261204-1503-synth.
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Order O-001 is ready for your approval** (section 3): bench parts for the two bench tests, **$320.67** needed,
   up to **$502.19** with a Pi 4 and the optional lines, about $90 shipping `[assumed]`, before tax. Strike any line
   you do not want, then write "approved" beside it. One set (pump and valve) has about two weeks' lead time, so this
   is the longest wait in the project.
2. **Four lane reports are now readable**: [app](../lanes/app/RECORD.md), [cad](../lanes/cad/RECORD.md),
   [elec](../lanes/elec/RECORD.md) and [mech](../lanes/mech/RECORD.md) (section 2). elec and mech are new today.
3. **Two bench jobs need nothing bought** (section 4): measure real cards (10 minutes), print the tolerance coupon.
4. Thank you for switching GitHub Pages on: the demo link in section 1 is live and rebuilt on every merge.

## 1. See it — the 3D demo (the project's blueprint, ADR-0017)

**https://tylergauntlett.github.io/magic-slot/** — live; last published from `main` at 5f087de on 2026-12-04.
It is also at the top of the main `README.md`.

The machine is closed, stackable bins (ADR-0015) with the mechanics of ADR-0016: the track runs in the base, the mast
stands in a corridor at the back, a fixed beam reaches over the pockets, and the retriever changes level in a lift
tower at the left end. A stack on the feed tray goes in card by card, each picked, photographed and filed; one pick is
forced to miss and the machine recovers; the catalog is searched; two cards come out to the retrieved tray, one dug
from under three others. At the end the head presses the tray's latch, the tray pops 18 mm, and a hand pulls it out.

Today the demo is drawn by hand from the twin's numbers. Six tasks (T-0079 to T-0084) make it draw the real CAD
parts, check collisions along the motion in CI, and show what each pull request changes.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. "Proposed" means written and readable now.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 5 of 8 | **Proposed**. Look first at the time table: one card in minutes, a first 100-card deck overnight | not yet |
| [bom](../lanes/bom/RECORD.md) | 1 of 4 | Draft (T-0037 next) | not yet |
| [cad](../lanes/cad/RECORD.md) | 5 of 11 | **Proposed, partly out of date**: written before the tower and the 100 mm level; a note at its top says what changed (T-0067 rewrites it) | not yet |
| [docs](../lanes/docs/RECORD.md) | 0 of 2 | Draft | not yet |
| [elec](../lanes/elec/RECORD.md) | 3 of 7 | **Proposed (new)**. Look first at decision 2: two wall plugs, no mains inside, and no stop button; you stop it by pulling the 24 V plug. A note at its top corrects three figures from the order | not yet |
| [fw](../lanes/fw/RECORD.md) | 1 of 3 | Draft (T-0034 next) | not yet |
| [mech](../lanes/mech/RECORD.md) | 6 of 10 | **Proposed (new)**. Look first at decision 3, why the lift tower exists. Nothing in it is proven on hardware until B-002 | not yet |
| [qa](../lanes/qa/RECORD.md) | 2 of 5 | Draft; its main content, the pass thresholds, is written (`lanes/qa/thresholds.md`) | not yet |
| [sim](../lanes/sim/RECORD.md) | 2 of 13 | Draft | not yet |
| [sys](../lanes/sys/RECORD.md) | 4 of 6 | Draft (T-0030 next) | not yet |
| [vision](../lanes/vision/RECORD.md) | 3 of 6 | Draft (T-0035) | not yet |

No lane has all its tasks done, so none is at "report ready for final review".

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

## 4. Bench work you can do any time (nothing to buy)

- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size, and the card thickness the height check uses.
- **B-003 — A1 tolerance coupon** (print about 1.3–2 h, then measure): `human/bench/B-003-tolerance-coupon.md`.
  Gives the real clearances for every printed fit. Print files are in the `cad` CI run's `print-files` artifact.

When O-001 arrives: B-001 and B-002 are being brought into line with the parts actually ordered and with the new
pass marks (T-0090); use the versions on `main` at that time.

## 5. Calls you can override

Agents decided these instead of asking. To override, write your choice beside one; the synthesizer turns it into
rework. C-41 to C-49 are new this run and are the ones you would notice; C-01 to C-17 are unchanged.

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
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

Smaller calls, each cheap to reverse; the finding named has the alternative and cost. C-50 to C-67 are new this run.

| # | Finding | Chose |
| --- | --- | --- |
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

No change to `docs/REQUIREMENTS.md` or `docs/ARCHITECTURE.md` this run. Changes around them:

- **ADR-0017 (you, 2026-12-04): the demo is the project's blueprint.** Every lane designs to fit it or changes it on
  purpose; a headline decision is not done until the demo shows it.
- **Interface documents now exist for every boundary** (`docs/interfaces/`, all Draft, frozen at G2): mechanical,
  electrical, motion, service API, catalog, vision. Writing them turned up **14 places where lanes disagree**, each
  now with an owner (`docs/interfaces/README.md`). The three that matter: how the lift homes safely with the head
  down inside a closed bin (T-0072), what happens to a card whose printing is unsure (C-45, T-0085), and where the
  photo station sits (T-0088).
- **The catalog interface (ICD-05) gained a "missing" card** and records what the software does after a fault (T-0075).
- **Pass marks exist for every bench test** (`lanes/qa/thresholds.md`), built on C-42 to C-44. Honest limit: no
  bench test planned can prove the two rate targets; the MVP's own audited running is the real evidence.
- **`docs/ARCHITECTURE.md` no longer describes the machine** (it predates the enclosed bins and the tower). T-0066
  rewrites it and the change will be listed here.
- Still open from last run: ADR-0016's changes to the form you chose (lift tower, fixed beam, trays pop rather than
  eject); "never reaches inside" has no answer for a jam or a dropped card (T-0070); printings are not trustworthy
  yet (T-0073, half done).

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "approve O-001", "override C-46:
add a stop button", "B-004 results: …", "tick L-app". A human-assist session records it.
