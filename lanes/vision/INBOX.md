# Inbox — `vision`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0018: ICD-06 output must be a Scryfall card `id` (or none) plus a confidence; failures are logged too; recognition targets the Default Cards set only → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0014: lights are budgeted as a switched 24 V output with 5 W allowed; ADR-0006 chose a 5 V strip: settled in T-0050. B-001 needs only the Pi and its official supply → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0010: the camera cannot see a double pick (the second card hides behind the first); the camera cable shares the X and Z umbilical with the 4 mm vacuum tube → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0001: no outside example of recognition running on a Pi alone was found, so T-0017 should report time and memory per card on Pi-class hardware; stream the 420 MB Default Cards file; Moss Machine code is CC BY-NC-SA, reference only → see `docs/evidence-audit.md`
