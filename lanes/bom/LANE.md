# Lane `bom` — Sourcing

## Scope

Every bought part with a part ID, verified vendor link, price, date checked and substitutes. Part IDs (ADR-0012): `S-nnn` bought, `P-nnn` printed, `F-nnn` fasteners; `B-nnn` is a bench request only. The register is `lanes/bom/build_bom.py`, which writes `release/bom/bom.csv`; next free IDs are S-056 and F-006 (S-042 is the cover reed sensors, S-043 the screen of T-0143; neither has a row yet). Each row has a `use` column (machine, bench only, owned) and the script prints the machine total (T-0102).

## Key questions for F1

- Is each part available to a hobbyist today?
- What are acceptable substitutes?

## Working agreements

- Read `INBOX.md` before starting any task in this lane.
- Changes that affect another lane go through an ICD or ADR, not a private assumption.
