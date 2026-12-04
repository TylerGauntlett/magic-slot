# Review — Tyler's one page

Rewritten by the synthesizer every run (ADR-0014). Last update: 2026-12-04, R-20261204-0545-synth.
**Nothing in the project waits on you** except spending money (section 3) and work only hands can do (section 4).
Everything else is for you to look at when you like and override if you disagree.

## 1. See it — the 3D demo

This render is the common target every lane builds toward; it is also at the top of the main `README.md`.

**https://tylergauntlett.github.io/magic-slot/** — rebuilt by CI on every change to `main` (source in `demo/`).
**One-time switch needed:** agents cannot change repository settings, so the page goes live once you set
*Settings → Pages → Source* to **GitHub Actions**. Until then, each `demo` workflow run keeps the page as its
`github-pages` artifact, and the 2026-12-04 build was also published as a Claude artifact.

The machine is closed, stackable bins (ADR-0015). A stack set on the feed tray, which slides out of the front, goes in card by card, each
picked, photographed over the photo station and filed; one pick is forced to miss and the
machine recovers; the catalog is searched; two cards come out to the retrieved tray, which is pushed out the front, one dug from under three others and the pocket
restored. Every motion is a real command to the machine twin, on the wall geometry the lanes have chosen so far.
The "Lanes & reports" button shows each lane's progress.

## 2. Lane reports

Each lane's headline design and final report, in `lanes/<lane>/RECORD.md`. A tick from you in `human/GATES.md`
completes a lane; no work waits on it. None is written yet: the report tasks (T-0030 to T-0039, T-0046) are being
worked now and arrive as pull requests.

| Lane | Tasks done | Report | Reviewed by you |
| --- | --- | --- | --- |
| [app](../lanes/app/RECORD.md) | 2 of 5 | Draft | not yet |
| [bom](../lanes/bom/RECORD.md) | 0 of 2 | Draft | not yet |
| [cad](../lanes/cad/RECORD.md) | 3 of 7 | Draft | not yet |
| [docs](../lanes/docs/RECORD.md) | 0 of 2 | Draft | not yet |
| [elec](../lanes/elec/RECORD.md) | 2 of 4 | Draft | not yet |
| [fw](../lanes/fw/RECORD.md) | 1 of 2 | Draft | not yet |
| [mech](../lanes/mech/RECORD.md) | 4 of 6 | Draft | not yet |
| [qa](../lanes/qa/RECORD.md) | 1 of 3 | Draft | not yet |
| [sim](../lanes/sim/RECORD.md) | 2 of 8 | Draft | not yet |
| [sys](../lanes/sys/RECORD.md) | 3 of 5 | Draft | not yet |
| [vision](../lanes/vision/RECORD.md) | 2 of 4 | Draft | not yet |

## 3. Orders awaiting your approval

The only thing in the project that spends money. Approve by writing "approved" beside it (or telling a chat session).

- **O-001 — bench parts for B-001 (recognition) and B-002 stage 1 (hand pick rig)**: **$320.67** needed, up to
  **$502.19** with a Pi 4 and the optional lines; shipping about $90 `[assumed]`, tax not included. Prices read
  2026-12-04. Proposal: [`human/orders/order-01-bench.md`](orders/order-01-bench.md). Unblocks B-001 and B-002
  stage 1 only; every lane keeps designing on `[assumed]` values meanwhile. Approval: _not yet_

## 4. Bench work you can do any time (nothing to buy)

Each replaces an `[assumed]` number with a measured one. Nothing is blocked on them.

- **B-004 — measure real cards** (about 10 minutes, calipers or a ruler): `human/bench/B-004-measure-cards.md`.
  Settles 63 × 88 vs 63.5 × 88.9 mm, which sets the pocket size.
- **B-003 — A1 tolerance coupon** (print about 1.3–2 h, then measure): `human/bench/B-003-tolerance-coupon.md`.
  Gives the real clearances for every printed fit. Print files are in the `cad` CI run's `print-files` artifact.

## 5. Calls you can override

Agents decided these instead of asking (they were Q-001 to Q-006 and two finding questions). Each is the option
cheapest to reverse. To override, write your choice beside it; the synthesizer turns it into rework.

| # | Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- | --- |
| C-01 | Pi 4 memory (was Q-001) | Design recognition to fit a **2 GB** Pi 4 | Use 4 or 8 GB headroom | None if you have more; the 2 GB design runs on any Pi 4 |
| C-02 | Where parts ship (was Q-002) | **US, 120 V, Type A plug** | UK or EU | Re-source some vendor links and the two power adapters; no design change |
| C-03 | Comparison arm in the pick-rig order (was Q-003) | **Include** as an optional line (about $12 + £15) | Leave out | Strike the line before approving O-001 |
| C-04 | SolidCraft access (was Q-004) | **Run it in GitHub Actions**, which can download it (T-0056) | Allow the download for agent sessions; or drop it | None |
| C-05 | Wall plugs (was Q-005) | **Two plugs**: 24 V adapter for the machine, official supply for the Pi | One plug, about $29 more and a soldered regulator | Swap two parts and one wiring step |
| C-06 | Moxfield CSV format (was Q-006) | Import and export **accept every known column variant** and report unknown columns; checked on your first real import | Wait for a sample export from you | None; a sample dropped in `human/` sharpens it |
| C-07 | When cards are identified (T-0053) | **Once, at intake**, over a fixed photo station; suspect pockets are re-checked | Camera on the carriage, every moved card checked | Fallback in ADR-0013: extender pair, about £14, and a heavier carriage |
| C-08 | Calipers (T-0013) | Add **digital calipers** to O-001 as an optional line | You already own a pair | Strike the line |
| C-09 | Filament (T-0013) | **PLA**, the A1 default; PETG only for parts near motors and the camera (RK-11) | All PETG | Reprint; no design change |

Already decided by you: filing 100 cards in about 30 minutes is fine; an overnight first pull of a new deck is fine;
no fixed day-one card count (Q-008, 2026-12-01). Remote access stays off the MVP, kept on the roadmap (Q-007, ADR-0011).

## 6. Changes to requirements or architecture

- **ADR-0015 (your direction, 2026-12-04):** enclosed, stackable tissue-box bins; track and retriever inside a back
  corridor; feed and retrieved piles under openings on top. The demo shows it (Closed / X-ray / Shell off). The
  mechanics (T-0064) and the printed shell (T-0065) are being designed; `docs/ARCHITECTURE.md` follows when they land.
- **Front eject trays (your choice, 2026-12-04; replaces the lid caddies):** the feed, retrieved and reject piles
  slide out through the front of one bin, so the pile comes to you and the lid stays unbroken. MVP is a manual
  push-latch; the retriever pushing the tray out is an upgrade, shown in the demo but unproven until a bench step
  measures the arm's reach and push force.

## How to respond

Edit this file on GitHub, or tell any Claude chat attached to the project, e.g. "override C-03: leave it out",
"approve O-001", "B-004 results: …", "tick L-cad". A human-assist session records it.
