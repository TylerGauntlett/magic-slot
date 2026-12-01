# Inbox for Tyler

Newest first. The synthesizer adds items; answer inline and it will pick them up.

## Open

- 2026-12-01 — **For your information, no answer needed: `docs/ARCHITECTURE.md` changed (T-0001, evidence audit).**
  Nothing in the approved concept changed. What changed is how sure the document says we are:
  - Card size now reads "63 × 88 mm nominal, 63.5 × 88.9 mm by the inch definition". Two sources disagree, so pockets are designed for the larger size until real cards are measured.
  - The 12 s per card move figure is now marked optimistic. It is one commercial sorter's best-case claim for a simpler move. Retrieval could be two to three times slower than the spec's 8–9 minutes per card until the pick rig measures it.
  - The separator lip against double picks is now marked as our own unproven idea. The spec said Magic Sorter ships it; that could not be confirmed.
  - The camera row and risk now carry the checked lens data: the Wide camera needs about 60 mm between lens and card.
  - One risk added: recognition running on the Pi alone is unproven (the Pi scanner the spec cites used a cloud service).
  - Full table of all 40 claims and what is still unverified: `docs/evidence-audit.md`.
- 2026-12-01 — **Q-001 (from T-0001, answer when convenient; nothing is blocked on it):** how much RAM does your Raspberry Pi 4 have (2, 4 or 8 GB)? The spec assumes 4 GB or more; the vision lane will size recognition to what you have.

## Answered

- 2026-12-01 — **Tyler, on speed (in reply to the T-0019 retrieval-time finding, PR #19):** "Decks should be entered into the catalog fairly quickly but can take minutes to return cards."
  Recorded as: intake speed is the priority; retrieval taking minutes is acceptable. Not yet settled, asked back to Tyler:
  what "fairly quickly" means as a number for a 100-card deck (the simulation gives about 20 min at 12 s per card, and T-0001 marks 12 s as optimistic),
  and whether "minutes" covers a first pull of a whole deck, which the simulation puts at hours. Until he answers, do not treat hours-long deck pulls as accepted.
- 2026-12-01 — G0 packet: all five decisions recorded in `human/GATES.md`; G0 ticked.
- 2026-12-01 — `docs/ARCHITECTURE.md` gained a Simulation row (new `sim` lane), at Tyler's request.
