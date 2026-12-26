# Inbox archive — `vision`

Older entries, oldest first. Agents do not read this file.

- from T-0068: the head's backing plate is at most 64.9 × 90.3 mm → see `lanes/cad/findings/T-0068.md`
- from T-0084: five rows of ICD-06 carry no evidence tag → see `lanes/sim/findings/T-0084.md`
- from T-0035 (own lane): T-0108 decides how the index reaches the machine and the station background. Still proposed, not tasks: stamped twins by image, the collector line at camera resolution, old frames, a capture script and focus sweep → see `lanes/vision/findings/T-0035.md`
- from T-0020: B1 becomes "≥ 90 confident and right" (TH-R3); confident-and-wrong 0 in at least 1,500 real images (TH-R1, to be split by name and printing in T-0090); recognition slowest ≤ 6 s on the Pi → see `lanes/qa/thresholds.md` section 6
- from T-0022: B-001's strip cannot be cut short; S-004 is now a 5 mm COB strip cut every 25 mm with clip-on leads (S-030), bare-wire ends, so "any phone charger" no longer plugs in; a 5 V source is unchosen (T-0052) → see `lanes/bom/findings/T-0022.md`
- from T-0023: **you own ICD-06**: the `outcome` (`exact` / `name_only` / `none`) and `candidates` fields are new and need implementing (T-0073's branch already returns candidates); background behind the card is undefined (conflict 8); station position is open (conflict 4, T-0088) → see `docs/interfaces/ICD-06-vision.md`
- from T-0075: ICD-05's `ident_log` holds one printing or none; it waits for your result shape → see `docs/interfaces/ICD-05-catalog-schema.md` section 5
- from T-0033: two cut 100 mm strip pieces need clip connectors or solder; a pre-wired light would keep the build solder-free → see `lanes/elec/RECORD.md` decision 3
- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. Camera, light and shroud need a place in the CAD assembly (T-0061, T-0079) → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0058: the collector-line rule makes printings confidently wrong (promo, prerelease and List cards print the ordinary card's number); T-0073 replaces it, T-0074 builds the full-size index; the vision report (T-0035) should say "hash gives the name", not "collector line gives the printing" → see `lanes/vision/findings/T-0058.md`
- from T-0059: a camera failure is treated as "no match" and the card goes to the reject tray; a double at intake is caught by height, not by the camera → see `software/service/STATE_MACHINE.md`
- from T-0064: a camera at the foot of the lift well would give back the two station pockets (19 and 1); lights must fit 114 mm of width. Open; propose it from T-0035 or T-0061 if it looks worth a task → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from T-0065: pocket 19 (photo station) is behind the feed tray; the tray's runner tails pass through tunnels in that pocket's side walls 3.0–10.8 mm above the floor line, so cutting the floor out for the camera must leave those walls → see `lanes/cad/findings/T-0065.md`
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
- from T-0066: RK-14 asks for 0 confident-and-wrong printings in CI before B-001 can pass (T-0073 shows 0 of 2,800); RK-17 is retired → see `lanes/sys/findings/T-0066.md`
- from T-0073: (own lane) the review rate (51.5 %) is probably understated for heavily reprinted names because the sample index caps printings at 12 per name; a full index built without `LINE_FIELDS` would silently bring the wrong printings back (added to T-0074). Unlisted renumbered sets are the known remaining risk (T-0101) → see `lanes/vision/findings/T-0073.md`
- from T-0090: TH-R1 is now TH-R1a (wrong name) and TH-R1b (wrong printing, plus none among twins, in CI on the full-size index); TH-R2a `none` keeps the old limits, TH-R2b `name_only` about 50 % accepted with a 25 % target; B-001 has a twins group and List cards, and its Part B waits on an index on the Pi (T-0074, T-0108) → see `lanes/qa/thresholds.md`, `human/bench/B-001-recognition-bench.md`
- from T-0103: the blueprint draws the light strips 31 mm either side of the lens against ADR-0006's 60 mm, and the lens at Z 30 under position 19 (T-0088 decides) → see `lanes/demo/findings/T-0103.md`
- from T-0096: ICD-06 "Thresholds" and the vision report still cite TH-R1 and TH-R2 by their old names (now TH-R1a/b, TH-R2a/b); conflict 18 (`candidates` shape) is T-0097's with your agreement; the station background closes conflict 8 (T-0108) → see `docs/interfaces/README.md`
- from T-0080: the camera is a bought part in `components.json` and no longer a row of the panel's part table → see `lanes/demo/findings/T-0080.md`
- from T-0125: recognition shares the Pi with a full-screen browser; B-001 measures it (T-0146) → see `lanes/sys/findings/T-0125.md`
- from T-0042: a synthetic camera exists (`simulation/camera`); `synth_compatible_photograph` drops into `real_eval.py` (T-0160, after T-0157 fixes a mirrored light map) → see `lanes/sim/findings/T-0042.md`
- from T-0142: the camera's 150 mm cable sets where the Pi can sit; re-run `pi_reach.py` if the station moves (T-0088 amended) → see `lanes/elec/findings/T-0142.md`
- from T-0157: the harsh row is now name 99 %, printing 93 %, confident 77 %; T-0160 is unblocked → see `lanes/sim/findings/T-0157.md`
- from T-0043: `vision` owns `Camera`, `Picamera2Camera` (not written) and an `identify` wrapper that never raises; re-measure accuracy on trixie's libraries (18 against 19 of 20) → see `docs/decisions/ADR-0008-hardware-adapters-and-pi-parity.md`
- from T-0156: a capture that fails is a FAULT (`sensor_failed`) with the card held, not an unidentified card → see `lanes/app/findings/T-0156.md` (T-0181)
