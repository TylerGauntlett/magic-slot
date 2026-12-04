# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-04, run R-20261204-0545-synth (human-requested,
interactive with Tyler).

## Where we are

Phase **F1 Discover**. G0 ticked. **The project now runs under ADR-0014: agents decide, record judgment calls and
keep going; nobody waits on Tyler** except to spend money (orders) and do bench work. G1–G3 are agent gates.
Tyler reviews three things in `human/REVIEW.md`: the 3D demo, the lane reports, the orders. Scheduled workers are
back on (every 3 h) with the synthesizer every 8 h.

Next gate: **G1 (agent)**. Not met: lane reports are all Draft, ICDs not drafted (T-0023), thresholds (T-0020) and
order proposal O-001 (T-0022) not written.

## What is settled

- Baseline concept: stacked-pocket wall, one suction picker (ADR-0001). MVP is the 3 × 2 wall.
- Speed (Tyler, Q-008): filing 100 cards in about 30 min is fine; an overnight first pull of a new deck is fine; no fixed
  day-one count. Remote access off the MVP, kept on the roadmap (Q-007, ADR-0011).
- **CAD toolchain: build123d 0.13.0** (ADR-0004). CI rejects any part over 250 mm or whose geometry drifts from the lock.
- **F1 reconciliation** (ADR-0012): lights 5 V strip from the 24 V rail; vacuum sensor on the Pi's I2C; pump in the
  plinth; design card 63.5 × 88.9 mm until B-004; IDs `S-` bought, `P-` printed, `F-` fasteners, `B-` bench only;
  ICD-05 gained a pocket check log and `pocket_state` view.
- **Judgment calls C-01 to C-09** (`human/REVIEW.md`) replace the old questions: 2 GB Pi, US/120 V, comparison arm
  optional, SolidCraft via CI, two wall plugs, tolerant Moxfield CSV, identify at intake only, calipers optional, PLA.

- **Form (Tyler, ADR-0015 with addendum 2):** enclosed, stackable tissue-box bins; track and retriever inside a back
  corridor; **feed, retrieved and reject piles on trays that slide out the front of one input/output bin** (manual
  push-latch for the MVP, retriever-pushed eject as an unproven upgrade); unbroken lid; the user never reaches inside.
  Mechanics in T-0064 (reopens ADR-0003's X rail), shell and trays in T-0065, twin in T-0063.
- **The 3D demo is the common target** all lanes build toward (README, `demo/`). A change that alters the machine's
  form or process updates the demo in the same PR.

## Proposed headline decisions (go into lane reports; Tyler reviews after the fact)

| Decision | Proposal | Where |
| --- | --- | --- |
| Pick head | 13 mm bellows cup, 24 V pump and valve in the plinth; Omron D2F-01FL switch, RS 821-251 spring; peel posts behind the lip | ADR-0002, finding T-0054 |
| Axes | X: GT2 belt on one 2020 rail; Z: T8 leadscrew 8 mm lead (2 mm fallback); Y: belt arm | ADR-0003 |
| Electronics | SKR Mini E3 V3.0, three 17HS19-2004S1, 24 V 90 W adapter, Pi on its own supply | ADR-0005 |
| Camera and Pi | Fixed photo station in the plinth in front of the input pocket; Pi beside it; 29 storage pockets | ADR-0013 |
| Pocket mouth | 2.5 mm lead-in fits today's 72 × 97 mm pitch if clearance ≤ 0.7 mm per side; headroom 49.2 mm | finding T-0057 |
| Catalog | Append-only logs, placement is their replay, SQLite | ICD-05 |

## Built and checked

- **Machine twin** (`simulation/twin`, T-0041): 36 pockets, faults injected; 42 tests. A double pick is contained only
  with three rules together and touch repeatability near 0.03 mm (1σ) [assumed].
- **Klipper in CI** (`simulation/klipper`, T-0040): batch mode, no hardware; a broken config is rejected.
- **Recognition prototype** (`software/recognition`, T-0017): 99.3 % exact printing on drawn stand-ins; real-image run
  is T-0058 (in CI, which can reach Scryfall).
- **3D demo** (`demo/`, ADR-0014): built from the twin by CI and published to GitHub Pages.
- Risk register `docs/risks.md` (T-0002, 27 risks); board validation in CI (T-0003); A1 tolerance coupons and B-003 (T-0013).

## What is in motion

- Merged 2026-12-04: #18, #25–#28, #30–#36 (all PRs that were waiting). Findings routed to lane inboxes.
- New tasks: T-0058 (vision, real images in CI), T-0059 (app, pick-and-place state machine), T-0060 (cad, pick head),
  T-0061 (cad, photo station), T-0062 (app, deck planner with copy choice), T-0063 (sim, photo station in the twin
  and demo). T-0056 (SolidCraft) unblocked via CI.
- Lane report tasks T-0031 to T-0036 are ready; each fills `meta/templates/report.md`.
- 21 tasks ready across all 11 lanes. Workers pick one per lane, three at a time.

## Waiting on the physical world (nothing else waits)

- O-001 (bench parts order) — written by T-0022, then Tyler approves in `human/REVIEW.md`. Gates B-001, B-002 only.
- B-003 (coupon) and B-004 (measure cards) are runnable now with nothing to buy; their results replace [assumed] numbers.

## Cross-lane watch list

- **Deck pulls are the weak point** (T-0019, RK-13): accepted overnight for the MVP; T-0062 measures the gain from copy choice.
- **Identification at intake only** (C-07): every later move trusts the stack-height check; T-0020 must set its
  threshold from that, and T-0059 must specify the re-verify of suspect pockets.
- **Headroom is 49.2 mm, not 56.5** (T-0057); ADR-0003's clearance split should read 0.7 / 2.1 / 1.7 mm.
- **The lift must hold unpowered**: B-002 steps 19–20 test it; the 2 mm-lead screw is the fallback.
- Agent sessions cannot reach third-party GitHub or Scryfall; **CI can** — use it (PROTOCOL ladder, rung 2).
- Finishing runs are refused permission to fire the next run, so the schedule is the pace (now every 3 h).
- ADR numbers: next free is 0016. Run ids should carry the lane (`R-YYYYMMDD-HHMM-worker-<lane>`).
- ADR-0012's small edits outside its files (`lanes/bom/LANE.md` ID line, `meta/PHASES.md`, sample tray card size) are
  still to do; the bom and cad lanes have them in their inboxes.

## Lane reports

All eleven at Draft. No lane is complete. The demo's "Lanes & reports" drawer and `human/REVIEW.md` show progress.
