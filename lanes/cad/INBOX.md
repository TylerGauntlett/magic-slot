# Inbox — `cad`

The synthesizer routes other lanes' findings here. Newest first.

- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. T-0079 exports your parts as meshes plus an assembly manifest; the demo will draw only what you export, and mark the rest as placeholders → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0058: the surface behind the card at the photo station should be mid-grey; a matte black surround drops name accuracy from 99.8 % to 93.5 % on real images (T-0061) → see `lanes/vision/findings/T-0058.md`
- from T-0059: two states need a hand inside the machine (card lodged in a pocket mouth, card dropped in the corridor); mech decides the access in T-0070, cad then draws it → see `lanes/app/findings/T-0059.md`
- from T-0064: **ADR-0016 changes the bins**: level pitch 100 mm (done in `pocket_study.py` on merge of T-0065), bin sides open above the pocket walls, no rail features in bins, a tower segment and a cap segment per level, rail saddles and a trough in the base, top guide under the lid (T-0067); head at most 40 mm from cup lip to beam plus a release finger 34 mm off centre (T-0060) → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from synthesizer: **possible collision**: the tray's rear tab stands 6 mm above the pocket walls, while ADR-0016 carries a card 2.0 mm above them with 1.9 mm to spare under the bin above; ADR-0016 no longer pushes the tray, so the tab may simply go. T-0068 must assert it → see `cad/parts/bin_shell.py`, `simulation/twin/params.py`
- from synthesizer: `lanes/cad/RECORD.md` still describes 90 mm bins and a 648 mm wall; T-0067 brings decisions 1 and 2 up to ADR-0016 → see `lanes/cad/RECORD.md`
- from ADR-0015 addendum 2 (Tyler, 2026-12-04): **front eject trays replace the lid caddies.** Feed, retrieved and reject piles slide out through the front of one input/output bin; the lid is unbroken. T-0065 draws the tray and the input/output bin front → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 addendum (Tyler, 2026-12-04): **the user never reaches inside**: feed, retrieved and reject piles sit in **lift-out caddies**; retriever-raised presentation is an upgrade. T-0065 now draws the caddy → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 (Tyler, 2026-12-04): the machine is **enclosed, stackable tissue-box bins** with the track and retriever inside a back corridor, and **feed / retrieved piles under openings on top**. T-0065 draws the bin shell, lid and base; every piece ≤ 250 mm → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0014 (2026-12-04): judgment calls C-04 — run SolidCraft **in GitHub Actions** (T-0056 unblocked); C-09 — print in **PLA** (A1 default), PETG only where RK-11 says heat matters → see `human/REVIEW.md`
- from T-0002: decide which printed parts are PETG, at least motor-adjacent and camera parts, and say so in the record and print plan (RK-11). → see `lanes/sys/findings/T-0002.md`
- from T-0003: no change; → see `lanes/qa/findings/T-0003.md`
- from T-0013: T-0057 (pocket lead-in) and the B-002 printed parts should keep their clearances `[assumed]` and as named constants until B-003 results arrive, then take them from the… → see `lanes/cad/findings/T-0013.md`
- from T-0017: what the camera sees around the card should not be black. → see `lanes/vision/findings/T-0017.md`
- from T-0050: design card is 63.5 × 88.9 mm for anything a card goes into, 63 × 88 mm for anything that must stay inside the card. → see `lanes/sys/findings/T-0050.md`
- from T-0051: T-0057 (pocket lead-in) should take the card size as a named parameter, not a literal, and not treat a pocket size as final before B-004 results are in. → see `lanes/mech/findings/T-0051.md`
- from T-0053: a station block with two front positions open, and a camera, light and shroud mount in the plinth; → see `lanes/elec/findings/T-0053.md`
- from T-0054: the head-geometry table in B-002 is the brief for the head (P-01, P-02). → see `lanes/mech/findings/T-0054.md`
- from T-0057: B-003 (T-0013, in review) tests pockets with 0.25 and 0.3–0.5 mm clearance. → see `lanes/cad/findings/T-0057.md`
- from T-0016: design the camera and light shroud; the B-001 card stand (item P-06) is needed before that bench can run repeatably (proposed, not yet a task) → see `docs/decisions/ADR-0006-camera.md`
- from T-0014: control board is 103.75 × 70.25 mm (hole pattern unverified, T-0052); the 24 V adapter stays outside, so the plinth needs a barrel-jack entry and no mains inlet → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0011: pockets need a lead-in of at least 2.5 mm per side in X and Y, which uses nearly all the spare pitch (T-0057); bottom blocks carry a clip for a 2020 rail, not a rack; confirm the assumed layout of 3 pockets across × 2 deep per block → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: B-002 needs seven printed items (P-01 to P-07): pick head with swappable peel posts, test pocket with swappable lip inserts, handle, bracket. Proposed task, to be created once T-0054 fixes the spring, switch and post ranges → see `human/bench/B-002-pick-rig.md`
- from synthesizer: `cad/out/` is build output and is no longer committed (the T-0012 branch had committed it and `cad/.gitignore` did not match); `cad/parts/sample_tray.py` still uses a 63 × 88 mm card → see `cad/README.md`
- from T-0001: T-0013's tolerance coupon should include a card pocket at both card sizes (63 × 88 and 63.5 × 88.9 mm); the "PETG near motors" advice is unsourced → see `docs/evidence-audit.md`
- from T-0019: no change to pocket depth (100 cards); the output pocket must take a whole deck (100 cards) or the user empties it part-way → see `lanes/app/findings/T-0019.md`
