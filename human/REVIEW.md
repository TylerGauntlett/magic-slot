# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-04, R-20261204-0814-synth.
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 0. For you now

1. **Turn on GitHub Pages (one switch, still off).** *Settings → Pages → Source → GitHub Actions*. The `demo`
   workflow builds the page on every merge, but its publish step fails with "Ensure GitHub Pages has been enabled"
   (run 47297161829, 2026-12-04). Until then the link in section 1 does not show the current machine.
2. **The machine's shape changed today; look at it when you can** (section 6). It gained a slim lift tower at the
   left end and each level grew from 90 to 100 mm: about **818 wide × 250 deep × 273 mm tall**, up from 648 × 250 × 253.
3. **Two lane reports are written**: [app](../lanes/app/RECORD.md) and [cad](../lanes/cad/RECORD.md) (section 2).
4. No order is waiting yet. O-001 is being written now (pull request #48) and will appear in section 3.

## 1. See it — the 3D demo

This render is the common target every lane builds toward; it is also at the top of the main `README.md`.

**https://tylergauntlett.github.io/magic-slot/** — live once Pages is on (item 1 above). Meanwhile each `demo`
workflow run keeps the page as its `github-pages` artifact, and `python3 demo/build.py` builds it locally.

The machine is closed, stackable bins (ADR-0015) with the mechanics of ADR-0016: the track runs in the base, the mast
stands in a corridor at the back, a fixed beam reaches over the pockets, and the retriever changes level in a lift
tower at the left end. A stack on the feed tray goes in card by card, each picked, photographed and filed; one pick is
forced to miss and the machine recovers; the catalog is searched; two cards come out to the retrieved tray, one dug
from under three others. At the end the head presses the tray's latch, the tray pops 18 mm, and a hand pulls it out.

## 2. Lane reports

Each lane's headline design, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md` completes a lane; no
work waits on it. "Proposed" means written and readable now.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 4 of 7 | **Proposed**. Look first at the time table: one card in minutes, a first 100-card deck overnight | not yet |
| [bom](../lanes/bom/RECORD.md) | 0 of 3 | Draft | not yet |
| [cad](../lanes/cad/RECORD.md) | 5 of 10 | **Proposed, partly out of date**: written before the tower and the 100 mm level; a note at its top says what changed (T-0067 rewrites it) | not yet |
| [docs](../lanes/docs/RECORD.md) | 0 of 2 | Draft | not yet |
| [elec](../lanes/elec/RECORD.md) | 2 of 5 | Draft | not yet |
| [fw](../lanes/fw/RECORD.md) | 1 of 3 | Draft | not yet |
| [mech](../lanes/mech/RECORD.md) | 5 of 9 | Draft (T-0031) | not yet |
| [qa](../lanes/qa/RECORD.md) | 1 of 4 | Draft | not yet |
| [sim](../lanes/sim/RECORD.md) | 2 of 8 | Draft | not yet |
| [sys](../lanes/sys/RECORD.md) | 3 of 6 | Draft | not yet |
| [vision](../lanes/vision/RECORD.md) | 3 of 6 | Draft (T-0035) | not yet |

No lane has all its tasks done, so none is at "report ready for final review".

## 3. Orders awaiting your approval

The only thing in the project that spends money. Approve by writing "approved" beside it (or telling a chat session).

- **O-001 — bench parts for B-001 (recognition) and B-002 stage 1 (hand pick rig)**: **$320.67** needed, up to
  **$502.19** with a Pi 4 and the optional lines; shipping about $90 `[assumed]`, tax not included. Prices read
  2026-12-04. Proposal: [`human/orders/order-01-bench.md`](orders/order-01-bench.md). Unblocks B-001 and B-002
  stage 1 only; every lane keeps designing on `[assumed]` values meanwhile. Approval: _not yet_

## 4. Bench work you can do any time (nothing to buy)

- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size and whether a held card clears the lift well.
- **B-003 — A1 tolerance coupon** (print about 1.3–2 h, then measure): `human/bench/B-003-tolerance-coupon.md`.
  Gives the real clearances for every printed fit. Print files are in the `cad` CI run's `print-files` artifact.

## 5. Calls you can override

Agents decided these instead of asking. To override, write your choice beside one; the synthesizer turns it into
rework. C-01 to C-09 are unchanged; C-10 onward are new this run, the ones you would notice first.

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| C-01 | Pi 4 memory | Design recognition for a **2 GB** Pi 4 | 4 or 8 GB headroom | None |
| C-02 | Where parts ship | **US, 120 V, Type A** | UK or EU | Re-source some links and two adapters |
| C-03 | Comparison arm in the pick-rig order | **Include** as an optional line (about $12 + £15) | Leave out | Strike the line before approving O-001 |
| C-04 | SolidCraft access | **Run it in GitHub Actions** (T-0056) | Allow the download; or drop it | None |
| C-05 | Wall plugs | **Two**: 24 V adapter and the Pi's own supply | One plug, about $29 more, soldered regulator | Two parts, one wiring step |
| C-06 | Moxfield CSV | **Accept every known column variant** | Wait for your sample export | None |
| C-07 | When cards are identified | **Once, at intake** | Camera on the carriage | Fallback in ADR-0013, about £14 |
| C-08 | Calipers | **Optional line** in O-001 | You own a pair | Strike the line |
| C-09 | Filament | **PLA**; PETG near motors and camera | All PETG | Reprint |
| **C-10** | Where the retriever changes level (T-0064) | A **lift tower** 120 mm wide at the left end and a 50 mm cap at the right; wall 818 mm wide, all 36 pockets kept | A floorless pocket column inside the bins: nothing added outside, 4 pockets lost, a second bin variant | Twin roles and one bin print |
| **C-11** | Level height (T-0064) | **100 mm** per level; two levels are 273 mm tall | Stay at 90 mm with notched pocket walls or a cord drive in a 5 mm band | One number; reprint bins if already printed |
| **C-12** | Trays and the retriever (T-0064) | The retriever **releases the latch, springs pop the tray 18 mm, you pull it out**; MVP: you press the tray face | Full powered eject with a constant-force spring and soft stop | A spring and a stop |
| **C-13** | Rear wall (T-0065) | A **separate back panel** per bin, held by base and lid: a bin cannot carry its own rear wall because the mast sweeps the corridor | One tall panel per column | One part |
| **C-14** | What the camera can be trusted for today (T-0058) | The **card name** (99.8 %, never confidently wrong on 2,800 real images). The **printing** is not trusted: 9.2 % confidently wrong; T-0073 fixes the rule | Trust the confident flag for printings now | None; it is a reporting stance |
| **C-15** | A dropped card (T-0059) | The machine **stops and asks you to look** | Log it as missing and carry on | One transition; risk is a card fouling the carriage |
| **C-16** | App sign-in (T-0036) | **None** on the home network | A password or PIN | One login step |
| **C-17** | App layout (T-0036) | **Eight screens**: Home, Add cards, Search, Retrieve, Decks, Review, Needs attention, Export and setup | Fewer, busier screens; a wizard per job | Screen work only |

Smaller calls from this run, each cheap to reverse; the finding named has the alternative and cost.

| # | Finding | Chose |
| --- | --- | --- |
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
front trays (ADR-0015).

## 6. Changes to requirements or architecture

- **ADR-0016 (agents, 2026-12-04) changes two things in the form you chose in ADR-0015.** The 50 mm corridor
  cannot hold a retracted arm (138 mm short) or let a held card through (63.5 mm through 47 mm). So nothing retracts:
  a fixed beam reaches over the pockets, and the retriever changes level in a **lift tower at the left end**. And the
  retriever **cannot push a tray out**; it releases the latch and the tray pops 18 mm. Bins stay closed and
  stackable, the lid unbroken, and nobody reaches inside in normal use. `docs/ARCHITECTURE.md` follows in T-0066.
- **"Never reaches inside" has two exceptions with no answer yet**: a card jammed in a pocket mouth and a card dropped
  in the corridor. T-0070 decides the access (ADR-0017).
- **The wall's two ends are open in the drawn parts** until the tower and cap are drawn (T-0067).
- **Recognition**: the catalog can rely on card names; printings need the rule change in T-0073. Retrieval by name is
  unaffected; exports with prices would be.

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-11: stay at 90 mm",
"approve O-001", "B-004 results: …", "tick L-app". A human-assist session records it.
