# Inbox for Tyler

Newest first. The synthesizer adds items; answer inline and it will pick them up.

## Open

- 2026-12-01 — **Q-002 (from ADR-0011, your question about a web lane; nothing is blocked on it):** the proposal is
  *no new lane*. The `app` lane already owns the web app and the Moxfield export. `docs/decisions/ADR-0011-remote-access-and-interop.md`
  proposes: the same Pi-served app reached from outside your home over a private network (Tailscale, free for personal use),
  export as a file or a URL other tools can pull, and Moxfield updated by a manual CSV import (Moxfield documents no way
  for a program to write to a collection). Two things only you can answer:
  1. Do you want to reach the catalog from outside your home network in the MVP? It means installing the Tailscale app on each phone or laptop you view it from.
  2. Is a manual "export here, import in Moxfield" step acceptable for the MVP?
  Requirements are unchanged until you answer; a yes to 1 adds "remote view" as a Want.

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

- 2026-12-01 — G0 packet: all five decisions recorded in `human/GATES.md`; G0 ticked.
- 2026-12-01 — `docs/ARCHITECTURE.md` gained a Simulation row (new `sim` lane), at Tyler's request.
