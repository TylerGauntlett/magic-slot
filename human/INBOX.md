# Inbox for Tyler

Newest first. The synthesizer adds items; answer inline and it will pick them up.

## Open

Eight questions (Q-001 to Q-008). **Q-008 matters most: it decides whether the storage concept is fast enough for you.** Only Q-004 blocks a task. One-line answers are enough.

- 2026-12-01 — **B-004 (from T-0051): a ten-minute job you can do now, with nothing to buy.** Measure a dozen cards and a
  100-card stack with calipers (or a ruler): `human/bench/B-004-measure-cards.md`. It settles whether a card is 63 × 88 or
  63.5 × 88.9 mm, which fixes the pocket size before any pocket is drawn. Not a question; write the numbers into that file.
- 2026-12-01 — **Q-008 (from T-0019 and your statement on speed): is this fast enough?** You said decks should go in "fairly quickly" and cards "can take minutes to return". The retrieval simulation (`lanes/app/findings/T-0019.md`, all times [assumed] until the pick rig measures seconds per move) gives, for the 3 × 2 wall holding 2,600 cards at 12 s per move:
  - Filing 100 cards: about 20 minutes (one move per card). At 20–30 s per move, 33–50 minutes.
  - One card out: about 9 minutes on average, 16 minutes if unlucky.
  - **A 100-card deck pulled for the first time: about 6 hours** (3 hours at 6 s per move). No pocket depth or software policy in the study gets it under 2 hours.
  - The same deck pulled again after being returned together: about 25 minutes.
  Three things to answer: (1) what "fairly quickly" means as a number for filing a 100-card deck; (2) whether an overnight run for a brand-new deck is acceptable, given that single cards and repeat decks take minutes; (3) roughly how many cards go in on day one, and how often you expect to pull a whole new deck. If (2) is no, the mechanism has to change (ADR-0001 option D, a feeder per pocket), not the software. Until you answer, hours-long deck pulls are not treated as accepted.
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
- 2026-12-01 — **Q-007 (from ADR-0011, your question about a web lane; nothing is blocked on it):** the proposal is
  *no new lane*. The `app` lane already owns the web app and the Moxfield export. `docs/decisions/ADR-0011-remote-access-and-interop.md`
  proposes: the same Pi-served app reached from outside your home over a private network (Tailscale, free for personal use),
  export as a file or a URL other tools can pull, and Moxfield updated by a manual CSV import (Moxfield documents no way
  for a program to write to a collection). Two things only you can answer:
  1. Do you want to reach the catalog from outside your home network in the MVP? It means installing the Tailscale app on each phone or laptop you view it from.
  2. Is a manual "export here, import in Moxfield" step acceptable for the MVP?
  Requirements are unchanged until you answer; a yes to 1 adds "remote view" as a Want.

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

- 2026-12-01 — **Tyler, on speed (in reply to the T-0019 retrieval-time finding, PR #19):** "Decks should be entered into the catalog fairly quickly but can take minutes to return cards."
  Recorded as: intake speed is the priority; retrieval taking minutes is acceptable. Not yet settled, asked back to Tyler:
  what "fairly quickly" means as a number for a 100-card deck (the simulation gives about 20 min at 12 s per card, and T-0001 marks 12 s as optimistic),
  and whether "minutes" covers a first pull of a whole deck, which the simulation puts at hours. Until he answers, do not treat hours-long deck pulls as accepted.
- 2026-12-01 — G0 packet: all five decisions recorded in `human/GATES.md`; G0 ticked.
- 2026-12-01 — `docs/ARCHITECTURE.md` gained a Simulation row (new `sim` lane), at Tyler's request.
