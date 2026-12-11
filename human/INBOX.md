# Inbox for Tyler — archived 2026-12-04

**Retired by ADR-0014. Tyler's page is now `human/REVIEW.md`.** Agents no longer ask questions; the open ones
below were closed by judgment calls listed in `human/REVIEW.md` → "Calls you can override". Kept for history.

## For the synthesizer: architecture changes to list in `human/REVIEW.md` section 6

- 2026-12-06 — **T-0139:** `docs/ARCHITECTURE.md` section 5 (build stages) now follows `meta/PHASES.md` and ADR-0023:
  nothing bought before G3, the order point; Tyler places one order; B-001 and B-002 run first on delivery, in F4,
  then the MVP (G4). Was: B-001 and B-002 in F3 on orders O-001 and O-002. No design changed. ADR-0014 decision 5
  carries a dated "superseded in part by ADR-0023" note.

## Closed by judgment call on 2026-12-04 (were open)

Six questions (Q-001 to Q-006). Only Q-004 blocks a task; the rest sharpen work already running. One-line answers are enough.

- 2026-12-01 — **B-004 (from T-0051): a ten-minute job you can do now, with nothing to buy.** Measure a dozen cards and a
  100-card stack with calipers (or a ruler): `human/bench/B-004-measure-cards.md`. It settles whether a card is 63 × 88 or
  63.5 × 88.9 mm, which fixes the pocket size before any pocket is drawn. Not a question; write the numbers into that file.
- 2026-12-01 — **Q-002 (from T-0010, T-0014): which country do parts ship to, and what is your mains voltage and plug?**
  Verified listings so far are split between US and UK shops, and the electronics choice assumes the US. The bench order proposal (T-0022) will assume US until you say otherwise.
- 2026-12-01 — **Q-003 (from T-0010): include the optional comparison arm in the pick-rig bench order?**
  A second cup (16 mm) and a cheaper 5 V pump and valve, about $12 plus £15. It tells us whether the cheaper pump is good enough. Yes or no.
- 2026-12-01 — **Q-004 (from T-0012, blocks T-0056): SolidCraft could not be tested.** Its engine downloads from `github.com/tangency-labs/solidcraft`, which agent sessions cannot reach. Pick one: (a) allow that download for agent sessions, (b) add its Linux CLI archive to this repo's releases, (c) drop SolidCraft. Print files do not depend on it; build123d is chosen (ADR-0004).
- 2026-12-01 — **Q-005 (from T-0014): are two wall plugs acceptable (one for the machine, one for the Pi)?**
  It avoids all mains wiring and soldering. A single plug costs about $29 more and needs a regulator soldered. This also changes the architecture's "5 V buck for the Pi" line.
- 2026-12-01 — **Q-006 (from T-0018): please export your Moxfield collection as CSV and drop the file, or just its first two lines, into `human/`.**
  No official description of the import columns exists and third parties disagree. Nothing is blocked yet.
- 2026-12-01 — **Q-001 (from T-0001):** how much RAM does your Raspberry Pi 4 have (2, 4 or 8 GB)? The spec assumes 4 GB or more; the vision lane will size recognition to what you have.
For your information, no answer needed:

- 2026-12-01 — **`docs/ARCHITECTURE.md` changed (T-0050, ADR-0012). Nothing you approved was reworded.**
  Seven subsystem rows (track, lift, pick head, vacuum, control electronics, motion firmware, camera), three risk rows and
  the MVP build-stage line each gained a note beginning "Proposal pending in lane record", linking the lane's proposal.
  The approved text is still there beside each note. Each proposal comes to you in its lane record at G1.
  The same change settled how the first lane decisions fit together (`docs/decisions/ADR-0012-f1-reconciliation.md`):
  lights are a 5 V strip run from the machine's 24 V supply; the vacuum sensor is read by the Pi; the pump stays in the base;
  everything is designed for a 63.5 × 88.9 mm card until you measure real ones; and part numbers in the two bench
  requests now read `S-…` for bought parts and `P-…` for printed ones (`B-…` only ever means a bench request).
- 2026-12-01 — **Three lane proposals depart from the approved baseline. Nothing is settled; each comes to you in its lane record at G1.** `docs/ARCHITECTURE.md` has not been edited for them.
  - Track: one bought aluminium rail with a belt across the whole wall, instead of a printed rack built into each block. Better proven, but adding a column later means a longer rail (a few euros) and re-calibrating (ADR-0003).
  - Lift: a leadscrew on a second rail, instead of a geared motor climbing a printed rack (ADR-0003).
  - Camera: standard-lens Camera Module 3 at 110 mm from the card, which needs about 125 mm of clear height under the held card. Where the camera and the Pi sit is now an open design question (ADR-0006, T-0053).
- 2026-12-01 — **Two bench requests are written but not runnable yet**: `human/bench/B-001-recognition-bench.md` and `human/bench/B-002-pick-rig.md`. Their parts lists are proposals; the order comes to you for approval at G1 (T-0022). Nothing has been ordered.
- 2026-12-01 — **Worker runs report that firing the next `magic-slot worker` run was denied by a permission check**, so chaining between worker runs is not happening and the schedule is the only pace. If you want chaining, the scheduled tasks need permission to fire each other.
- 2026-12-01 — **`docs/ARCHITECTURE.md` changed (T-0001, evidence audit).**
  Nothing in the approved concept changed. What changed is how sure the document says we are:
  - Card size now reads "63 × 88 mm nominal, 63.5 × 88.9 mm by the inch definition". Two sources disagree, so pockets are designed for the larger size until real cards are measured.
  - The 12 s per card move figure is now marked optimistic. It is one commercial sorter's best-case claim for a simpler move. Retrieval could be two to three times slower than the spec's 8–9 minutes per card until the pick rig measures it.
  - The separator lip against double picks is now marked as our own unproven idea. The spec said Magic Sorter ships it; that could not be confirmed.
  - The camera row and risk now carry the checked lens data: the Wide camera needs about 60 mm between lens and card.
  - One risk added: recognition running on the Pi alone is unproven (the Pi scanner the spec cites used a cloud service).
  - Full table of all 40 claims and what is still unverified: `docs/evidence-audit.md`.

## Answered

- 2026-12-01 — **Q-008 answered (Tyler, chat, R-20261201-2113-human-assist).** His words, by part:
  1. Filing speed: "30 min per 100 cards is fine." Recorded as the intake target: 100 cards filed in 30 minutes or less, unattended (18 s per card).
  2. First pull of a whole new deck taking hours: "slow is fine here." Overnight first pulls are **accepted for the MVP**. ADR-0001 option D (a feeder per pocket) is not needed on speed grounds.
  3. Asked whether "a brand-new 100-card deck takes an overnight run, a repeat deck about half an hour" is fast enough: "yes."
  4. Day-one card count: "Instead of trying to decide a number up front, calculate what is reasonably possible and use that. The MVP does not need to be practical, just usable."
     Recorded as: no fixed day-one load. The lanes work out what the 3 × 2 wall can reasonably hold and do, and that becomes the MVP figure. Usable, not practical, is the MVP bar.
     How often he pulls a whole new deck was not answered; do not block on it.
- 2026-12-01 — **Q-007 answered (Tyler, chat, R-20261201-2113-human-assist):** on ADR-0011, "Ignore for MVP but keep on roadmap."
  Recorded as: remote access and the ADR's new interop work (export URL, deck fetch by URL, setup-guide section) are **out of the MVP and kept as roadmap items**. No Tailscale work, no new tasks from ADR-0011 before the MVP.
  R4 ("export for Moxfield") predates the ADR and is left as it stands; `docs/REQUIREMENTS.md` is unchanged. For the synthesizer: set ADR-0011 to deferred, keep its proposed tasks out of the ready queue, and give the roadmap a home if it has none.
- 2026-12-01 — **Tyler, on speed (in reply to the T-0019 retrieval-time finding, PR #19):** "Decks should be entered into the catalog fairly quickly but can take minutes to return cards."
  Recorded as: intake speed is the priority; retrieval taking minutes is acceptable. Not yet settled, asked back to Tyler:
  what "fairly quickly" means as a number for a 100-card deck (the simulation gives about 20 min at 12 s per card, and T-0001 marks 12 s as optimistic),
  and whether "minutes" covers a first pull of a whole deck, which the simulation puts at hours. Until he answers, do not treat hours-long deck pulls as accepted.
- 2026-12-01 — G0 packet: all five decisions recorded in `human/GATES.md`; G0 ticked.
- 2026-12-01 — `docs/ARCHITECTURE.md` gained a Simulation row (new `sim` lane), at Tyler's request.
- 2026-12-06 — `docs/ARCHITECTURE.md` changed (T-0097, R-20261206-1016-synth): widths 634 / 850 / 1,066 mm; depth as four figures (247 / 250 / 251 / 254); height 275; a Cost section (about $710 in parts for the first build, incomplete, T-0200 corrects it); magnetic lift-off covers and 2 kg on top; trays held by a magnet; capacity compared at 85 %. `meta/PHASES.md`: G5's cold read is now by an agent given only the `release/` folder. Listed in `human/REVIEW.md` section 6.
- 2026-12-09 — No change to `docs/REQUIREMENTS.md` or `docs/ARCHITECTURE.md` (R-20261209-0523-synth). Decisions and interfaces changed by merges: ADR-0013 Amendment 1 (T-0088, where the photo station sits), ICD-06 sections 1a and 5 (T-0108), ICD-03 (T-0128, two calibration commands), the docs report's decisions 3 and 4 (T-0115, T-0116), the bom report's decision 3 (T-0102), `meta/PROTOCOL.md` (T-0107). All in `human/REVIEW.md` section 6.
- 2026-12-09 — No change to `docs/REQUIREMENTS.md` or `docs/ARCHITECTURE.md` (R-20261209-1540-synth). Changed by merges: ICD-04 largely rewritten to match the screens, still Draft (T-0150); ADR-0026 decision 1 worded more exactly (T-0134); two workflows that write to the repository (the hand-started `order point` job, T-0138; the index's publish job, T-0209). ADR-0028 and the protocol's resumable-run rules came in with #232, merged by Tyler through human-assist session R-20261209-1428-assist.
- 2026-12-09 — No change to `docs/REQUIREMENTS.md` or `docs/ARCHITECTURE.md` (R-20261209-1642-synth). Changed by merges: the collision check now takes bought parts and the retriever's drawn parts, with seven listed conflicts (T-0135); the `vision real` workflow gained a job that scores real cards through the simulated camera (T-0160). No decision or interface document changed.
- 2026-12-11 — No change to `docs/REQUIREMENTS.md` or `docs/ARCHITECTURE.md` (R-20261211-0624-synth). Changed by merges: ICD-03 sections 1 and 4 (T-0224, one-sided arrival, ids held to the measured wall), ICD-04 sections 1 to 2d with `software/app/openapi.yaml` (T-0219); both still Draft. `meta/order_point.py` (T-0225). Workflow `service` also runs `software/app/`. No ADR changed. All in `human/REVIEW.md` section 6.
