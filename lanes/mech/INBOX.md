# Inbox — `mech`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0018: every pocket needs one stable identity in ICD-01 that maps one-to-one to the catalog `pocket_id`; the input pocket is uncatalogued → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0016: the camera needs about 125 mm of clear, dark height under the held card (75 mm with the wide lens) and 130 mm of width for lights, card flat within ±2.5 mm. ADR-0003 assumed 56.5 mm headroom and no photo station; where the camera sits is decided in T-0053 → see `docs/decisions/ADR-0006-camera.md`
- from T-0015: Klipper cuts motor power on any fault, so the lift must hold unpowered by itself (ADR-0003 bench check is now a requirement); each axis needs a home switch and the reach homes toward retracted → see `lanes/fw/findings/T-0015.md`
- from T-0014: pump and valve must be 24 V parts within about 12 W and 5 W (ADR-0002 choice P1 complies; the 5–6 V comparison arm needs its own source); one NEMA 17 per axis at about 1 A; one spare driver → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0012: geometry requirements should reach `cad` as numbers in ICD-01 that part files import; STEP files of every part come from the CI artifact → see `lanes/cad/findings/T-0012.md`
- from T-0011: (own lane) ADR-0003 counts the pump in the X moving mass, but ADR-0002 puts pump and valve in the plinth; ADR-0002 sized the tube for 648 mm of X travel, ADR-0003 says 576 mm. Settled in T-0050 → see `docs/decisions/ADR-0003-axes.md`
- from T-0001: design pockets for a 63.5 × 88.9 mm card until real cards are measured (T-0051); the spec pocket then leaves only 1.0 × 0.6 mm total clearance. Racks need adjustable mounts. Lift load is the carriage, not the card → see `docs/evidence-audit.md`
- from Tyler (2026-12-01): intake speed is the priority; retrieval may take minutes. Seconds per move now matters for filing as much as for digging → see `human/INBOX.md`
- from T-0019: keep the 100-card pocket: halving depth buys little. Seconds per move scales everything, and a deck pull is about 2,000 consecutive moves, so a 1-in-500 pick failure means about four interventions per deck. Proposed, not yet a task: move time as a function of pocket distance once ICD-01 has pitch and speeds → see `lanes/app/findings/T-0019.md`
