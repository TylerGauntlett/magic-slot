# Inbox — `cad`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0016: design the camera and light shroud; the B-001 card stand (item P-06) is needed before that bench can run repeatably (proposed, not yet a task) → see `docs/decisions/ADR-0006-camera.md`
- from T-0014: control board is 103.75 × 70.25 mm (hole pattern unverified, T-0052); the 24 V adapter stays outside, so the plinth needs a barrel-jack entry and no mains inlet → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0011: pockets need a lead-in of at least 2.5 mm per side in X and Y, which uses nearly all the spare pitch (T-0057); bottom blocks carry a clip for a 2020 rail, not a rack; confirm the assumed layout of 3 pockets across × 2 deep per block → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: B-002 needs seven printed items (P-01 to P-07): pick head with swappable peel posts, test pocket with swappable lip inserts, handle, bracket. Proposed task, to be created once T-0054 fixes the spring, switch and post ranges → see `human/bench/B-002-pick-rig.md`
- from synthesizer: `cad/out/` is build output and is no longer committed (the T-0012 branch had committed it and `cad/.gitignore` did not match); `cad/parts/sample_tray.py` still uses a 63 × 88 mm card → see `cad/README.md`
- from T-0001: T-0013's tolerance coupon should include a card pocket at both card sizes (63 × 88 and 63.5 × 88.9 mm); the "PETG near motors" advice is unsourced → see `docs/evidence-audit.md`
- from T-0019: no change to pocket depth (100 cards); the output pocket must take a whole deck (100 cards) or the user empties it part-way → see `lanes/app/findings/T-0019.md`
