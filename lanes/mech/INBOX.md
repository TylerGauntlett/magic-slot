# Inbox — `mech`

The synthesizer routes other lanes' findings here. Newest first.

- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. Your mechanisms will be collision-checked along every move in CI (T-0081); clearances you assert by arithmetic should also be in the CAD assembly → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0059: ADR-0015 says the user never reaches inside, but a jammed pocket mouth and a card dropped in the corridor need a hand; each tray needs a seated switch the service can read (T-0069, T-0070); `HOME` must raise the head before the reach moves → see `lanes/app/findings/T-0059.md`
- from T-0065: the rear wall is a separate back panel, so only base, lid and end caps can hold the corridor's back; the tray's rear tab stands 6 mm above the pocket walls; the wall behind a tray is 4.4 mm thick and has no pocket yet for a latch or switch; an open tray droops 1.2 mm from play alone → see `lanes/cad/findings/T-0065.md`
- from T-0058: the photo-station background should be mid-grey, not black → see `lanes/vision/findings/T-0058.md`
- from synthesizer: T-0055 is re-scoped by ADR-0016 to a fixed beam in a 15 mm band; the mech report (T-0031) must describe the tower, the fixed beam and the 100 mm level pitch → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from ADR-0015 addendum 2 (Tyler, 2026-12-04): **front eject trays replace the lid caddies.** Feed, retrieved and reject piles slide out through the front of one input/output bin; the lid is unbroken. T-0064 covers rails, latch, droop and the reach/push bench step → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 addendum (Tyler, 2026-12-04): **the user never reaches inside**: feed, retrieved and reject piles sit in **lift-out caddies**; retriever-raised presentation is an upgrade. T-0064 now covers seating, hook lip, detent and the arm-load bench step → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 (Tyler, 2026-12-04): the machine is **enclosed, stackable tissue-box bins** with the track and retriever inside a back corridor, and **feed / retrieved piles under openings on top**. Your report's form, envelope and axis layout must follow it; T-0064 settles corridor, rail-per-bin and mast (reopens ADR-0003's X rail) → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from T-0002: owns 10 of the 27 risks, 8 of them retired only by B-002, which makes B-002 the single most important activity in the project. → see `lanes/sys/findings/T-0002.md`
- from T-0013: pocket 3 of the gauge is the spec pocket. → see `lanes/cad/findings/T-0013.md`
- from T-0013: the rack parts give a first look only. → see `lanes/cad/findings/T-0013.md`
- from T-0017: what the camera sees around the card should not be black. → see `lanes/vision/findings/T-0017.md`
- from T-0040: move timing from batch mode reflects only the speeds and accelerations typed into the config, which are placeholders. → see `lanes/sim/findings/T-0040.md`
- from T-0041: B-002 should measure touch repeatability as a standard deviation over repeated touches of the same stack, with and without a card on the cup. → see `lanes/sim/findings/T-0041.md`
- from T-0050: the pump is off the picker, so the X moving mass is below the 2.5 kg assumed. → see `lanes/sys/findings/T-0050.md`
- from T-0051: B-002's printed test pocket P-03 is listed as "63 × 88 mm"; → see `lanes/mech/findings/T-0051.md`
- from T-0053: reserve the station envelope (ADR-0013 table): two front positions on the bottom level, 144 × 97 mm, 125 mm below the card face, the input pocket directly behind. → see `lanes/elec/findings/T-0053.md`
- from T-0057: headroom above the pocket walls is 49.2 mm, not 56.5 mm (ADR-0003). → see `lanes/cad/findings/T-0057.md`
- from T-0057: ADR-0003's split of the 8.5 and 8.1 mm (1.0 clearance, 1.5 and 1.1 land) should read 0.7 clearance, 2.1 and 1.7 land. → see `lanes/cad/findings/T-0057.md`
- from T-0057: the lead-in acts on a card still held by the cup. → see `lanes/cad/findings/T-0057.md`
- from T-0018: every pocket needs one stable identity in ICD-01 that maps one-to-one to the catalog `pocket_id`; the input pocket is uncatalogued → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0016: the camera needs about 125 mm of clear, dark height under the held card (75 mm with the wide lens) and 130 mm of width for lights, card flat within ±2.5 mm. ADR-0003 assumed 56.5 mm headroom and no photo station; where the camera sits is decided in T-0053 → see `docs/decisions/ADR-0006-camera.md`
- from T-0015: Klipper cuts motor power on any fault, so the lift must hold unpowered by itself (ADR-0003 bench check is now a requirement); each axis needs a home switch and the reach homes toward retracted → see `lanes/fw/findings/T-0015.md`
- from T-0014: pump and valve must be 24 V parts within about 12 W and 5 W (ADR-0002 choice P1 complies; the 5–6 V comparison arm needs its own source); one NEMA 17 per axis at about 1 A; one spare driver → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0012: geometry requirements should reach `cad` as numbers in ICD-01 that part files import; STEP files of every part come from the CI artifact → see `lanes/cad/findings/T-0012.md`
- from T-0011: (own lane) ADR-0003 counts the pump in the X moving mass, but ADR-0002 puts pump and valve in the plinth; ADR-0002 sized the tube for 648 mm of X travel, ADR-0003 says 576 mm. Settled in T-0050 → see `docs/decisions/ADR-0003-axes.md`
- from T-0001: design pockets for a 63.5 × 88.9 mm card until real cards are measured (T-0051); the spec pocket then leaves only 1.0 × 0.6 mm total clearance. Racks need adjustable mounts. Lift load is the carriage, not the card → see `docs/evidence-audit.md`
- from Tyler (2026-12-01): intake speed is the priority; retrieval may take minutes. Seconds per move now matters for filing as much as for digging → see `human/INBOX.md`
- from T-0019: keep the 100-card pocket: halving depth buys little. Seconds per move scales everything, and a deck pull is about 2,000 consecutive moves, so a 1-in-500 pick failure means about four interventions per deck. Proposed, not yet a task: move time as a function of pocket distance once ICD-01 has pitch and speeds → see `lanes/app/findings/T-0019.md`
