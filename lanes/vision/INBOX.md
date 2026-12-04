# Inbox — `vision`

The synthesizer routes other lanes' findings here. Newest first.

- from ADR-0015 (Tyler, 2026-12-04): the machine is **enclosed, stackable tissue-box bins** with the track and retriever inside a back corridor, and **feed / retrieved piles under openings on top**. Photo station is the open-floor position behind the feed pocket, camera in the bin below (ADR-0013 unchanged in principle) → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0014 (2026-12-04): judgment call C-01 — size recognition to a **2 GB** Pi 4 (runs on any Pi 4); C-07 — photograph each card **once, at intake**, re-check only suspect pockets (ADR-0013 option D) → see `human/REVIEW.md`
- from T-0002: T-0017 should report memory use; → see `lanes/sys/findings/T-0002.md`
- from T-0041: a camera check in transit sees the *lower* card of a pair, so it flags a double whenever the two printings differ and misses it when they match. → see `lanes/sim/findings/T-0041.md`
- from T-0050: nothing changes in ADR-0006's choice. → see `lanes/sys/findings/T-0050.md`
- from T-0051: B-004 records the worst curl of a card lying on a table, against ADR-0006's ±2.5 mm allowance. → see `lanes/mech/findings/T-0051.md`
- from T-0053: ADR-0006 is unchanged except "on the lift carriage" becomes "fixed station". → see `lanes/elec/findings/T-0053.md`
- from T-0018: ICD-06 output must be a Scryfall card `id` (or none) plus a confidence; failures are logged too; recognition targets the Default Cards set only → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0014: lights are budgeted as a switched 24 V output with 5 W allowed; ADR-0006 chose a 5 V strip: settled in T-0050. B-001 needs only the Pi and its official supply → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0010: the camera cannot see a double pick (the second card hides behind the first); the camera cable shares the X and Z umbilical with the 4 mm vacuum tube → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0001: no outside example of recognition running on a Pi alone was found, so T-0017 should report time and memory per card on Pi-class hardware; stream the 420 MB Default Cards file; Moss Machine code is CC BY-NC-SA, reference only → see `docs/evidence-audit.md`
