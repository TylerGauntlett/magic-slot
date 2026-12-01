# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-01, runs R-20261201-2041-synth and R-20261201-2051-synth.

## Where we are

Phase **F1 Discover**. G0 is ticked. Next gate: **G1** (all lane records at Proposed + bench parts order). Not ready:
no record is drafted yet, and the risk register, thresholds and order proposal do not exist.

## What is settled

- Baseline concept: stacked-pocket wall, one suction picker (ADR-0001, accepted at G0). MVP is the 3 × 2 wall.
- Minutes-per-card retrieval is acceptable for the MVP. **Tyler, 2026-12-01: intake speed is the priority; returning cards may take minutes.**
  Whole-deck pulls taking hours are *not* accepted (Q-008). No budget ceiling; prefer reasonably cheap parts.
- **CAD toolchain: build123d 0.13.0** (ADR-0004, accepted). `cad/build.py` and the `cad` CI job reject any part over
  250 mm or whose geometry differs from `cad/manifest.lock.json`. Build output is not committed.
- **Klipper can run the machine** (finding T-0015): no gap forces another firmware. The service, not a macro,
  sequences each pick; the vacuum sensor is read by the Pi; every move goes through a named macro.
- **Retrieval simulated** (finding T-0019, `software/planner_sim/`): one card about 9 min; a first 100-card deck pull about
  6 h at 12 s per move, whatever the pocket depth; a returned deck re-pulls in about 25 min. Keep 100-card pockets.
- **Evidence audit done** (`docs/evidence-audit.md`): 40 external claims, 20 verified, 20 assumed, 7 corrected.

## Proposed, not settled (headline decisions; go to Tyler in the lane records at G1)

| Decision | Proposal | Where |
| --- | --- | --- |
| Pick head | 13 mm 1.5-fold silicone bellows cup, 24 V pump and vent valve in the plinth, 2.0 m tube; peel posts + pocket lip + stack-height detection against double picks | ADR-0002 |
| Axes | X: GT2 belt on one bought 2020 V-slot rail (not a rack per block). Z: T8 leadscrew, 8 mm lead. Y: belt-driven arm | ADR-0003 |
| Electronics | SKR Mini E3 V3.0, three 17HS19-2004S1 motors, 24 V 90 W desktop adapter, Pi on its own official supply; $120.65 | ADR-0005 |
| Camera | Camera Module 3 standard lens at 110 mm, fixed focus, two diffused 5 V high-CRI strips; fallback Wide at 60 mm | ADR-0006 |
| Catalog | Two append-only logs (moves, identifications); placement is their replay; SQLite | ICD-05 (Draft) |
| Remote view and interop | No web lane: the Pi-served app over a private overlay network (Tailscale), export as file and URL, manual Moxfield import | ADR-0011 |

## What is in motion

- Running now: T-0040 (sim, Klipper in simulation, PR #18).
- Merged today: nine task PRs (T-0001, T-0010, T-0011, T-0012, T-0014, T-0015, T-0016, T-0018, T-0019) and two
  human-assist PRs (#21 ADR-0011, #22 Tyler's statement on speed). All task PRs passed review.
  T-0012 passed with one criterion partly met (SolidCraft not run); the remainder is T-0056, blocked on Q-004.
- New tasks: T-0050 (sys, resolve contradictions), T-0051 (mech, measure-cards bench request), T-0053 (elec, camera
  and Pi placement), T-0054 (mech, head spring and switch, extend B-002), T-0057 (cad, pocket lead-in) are ready;
  T-0052 (elec, board limits) and T-0055 (mech, reach-arm guide) wait on them. T-0023 (ICDs) now waits on T-0050.
- The ready queue is 17 besides the one running, above the 3–8 guideline, because the project was seeded with one opening task per
  lane. No further tasks should be added until it drains; proposals not yet made into tasks are listed in the lane inboxes.
- Bench requests written, not runnable until parts are approved at G1: B-001 (recognition), B-002 (pick rig).

## Waiting on Tyler

Eight questions in `human/INBOX.md`. **Q-008 is the important one**: is an overnight run for a brand-new 100-card deck
acceptable, and what does "fairly quickly" mean for filing? A no sends the storage concept back to ADR-0001 option D.
Only Q-004 blocks a task (T-0056).

- Q-001 Pi RAM · Q-002 shipping country and mains · Q-003 comparison arm in the bench order (about $12 + £15)
- Q-004 SolidCraft access · Q-005 two wall plugs or one · Q-006 a Moxfield CSV export sample
- Q-007 remote view over Tailscale and manual Moxfield import (ADR-0011) · Q-008 speed

## Cross-lane watch list

- **Deck pulls are the weak point of the concept** (T-0019): a first pull lifts about three quarters of the collection,
  about 2,000 moves. Pick reliability thresholds (T-0020) must be set from that, and the risk register (T-0002) must carry it.
- **Contradictions between the F1 decisions** (all in T-0050): light voltage (24 V output vs 5 V strip); the firmware
  skeleton's geared lift vs the leadscrew; vacuum sensor on the board vs on the Pi; pump in the plinth vs on the
  picker, and 648 vs 576 mm of X travel; 63 × 88 vs 63.5 × 88.9 mm cards; part and bench ID prefixes; no
  "suspect pocket" state in ICD-05; stale rows in `docs/ARCHITECTURE.md`.
- **Camera position is unresolved** (T-0053): ADR-0006 needs about 125 mm under the held card and the camera cable is
  150–200 mm, against 56.5 mm of pocket headroom and about 0.6 m of carriage travel. A fixed photo station is an option.
- **Card size**: design to 63.5 × 88.9 mm until Tyler measures cards (T-0051 writes the request).
- **Placing needs a lead-in**: pocket clearance does not buy tolerance; only a mouth lead-in of at least 2.5 mm per side
  does, and it may force a wider pocket pitch and block (T-0057). Pocket positions need on-machine calibration:
  A1 print scale error is about 0.4 %, about 2.7 mm across the wall.
- **12 s per move is a best case**; plan across 12–30 s until B-002 measures it.
- **The lift must hold unpowered**: Klipper cuts motor power on any fault. An 8 mm-lead screw may back-drive; the
  2 mm-lead screw is the drop-in fallback. Bench check to be added to B-002 (T-0054).
- Unverified and needed before G2: SKR Mini E3 output current limits (T-0052); Moxfield import columns (Q-006);
  Opulo pump vacuum, flow and current (measured in B-002).
- No price was verified before today; verified prices so far are in ADR-0002, ADR-0003, ADR-0005, ADR-0006. T-0022 owns the order.
- Two tasks carry the same run id (`R-20261201-2023-worker`: T-0012 and T-0014); the second run log is
  `sync/runs/R-20261201-2023-worker-T-0014.md`. Run ids should include seconds or the lane to avoid this.
- Worker-to-worker chaining is being denied by a permission check (run logs 2035, 2040); the schedule is the pace.
- ADR numbers: 0011 is remote access; T-0050 writes ADR-0012 and T-0053 writes ADR-0013. Take the next free number at write time.
- No Docker daemon in agent sessions. `__pycache__` is now ignored; it used to be committed and made every PR conflict.

## Lane records

All eleven are at Draft. T-0034 (fw record) and T-0036 (app record) are ready. The mech record (T-0031) now waits on T-0053 and T-0057, and the
elec record (T-0033) on T-0050, so they are not drafted on numbers that are about to change. No lane is awaiting approval yet.
