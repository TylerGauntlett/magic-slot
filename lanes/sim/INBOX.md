# Inbox — `sim`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0020: `params.ASSUMED_RATES` could move to the threshold rates (missed 5 %, double 2 %, jam 0.05 %); a local-recovery reference controller would show what TH-P2 really costs → see `lanes/qa/findings/T-0020.md`
- from T-0023 (T-0063): rename `FRONT_POCKET_Y_MM` (it is the rear row), replace `TRAVEL_X_MM`, `TRAVEL_Y_MM`, `TRAVEL_Z_MM` and `POCKET_MOUTH_MM` with the ADR-0016 values (conflicts 1, 3); a test that the twin equals ICD-01 section 2 and ICD-03's names would stop drift → see `docs/interfaces/README.md`
- from T-0075: the twin's catalog now has `service_pocket_height`, `service_inflight` and the view `missing`; `pocket_check_log.cause` is checked, so a controller writing an unlisted cause fails → see `lanes/app/findings/T-0075.md`
- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. You own it: T-0084 (blueprint panel), T-0080 (draw from CAD meshes), T-0081 (collision check in CI), T-0063 (no drawn-only steps), T-0082 (real move times), T-0083 (changes shown on PRs). No physics engine, no Blender → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0059: the twin needs a station move, tray switches, a `power_loss()` and a card that can stay on the cup at a blocked mouth; eight transitions cannot be exercised until then; `controller.py` could be replaced by `software/service/pickplace.py` or kept as the naive baseline (added to T-0063) → see `lanes/app/findings/T-0059.md`
- from T-0064: time the level change as a trip to the well (`WELL_X_MM`), add a tray-release command (pop to `TRAY_POP_MM`), move `TRAVEL_X/Y` to the enclosed values; `POCKET_MOUTH_MM` (56.5) is stale against finding T-0057 (added to T-0063) → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from T-0065: the demo draws the shell 3 mm outside the wall and a 244 mm bin with its own rear wall; real geometry is a 197 mm bin body, separate back panels, a 69.7 × 44.3 mm tray face and runner tails; tray pockets need a floor 1.8 mm higher (sizes in `cad/manifest.lock.json`) → see `lanes/cad/findings/T-0065.md`
- from ADR-0015 addendum 2 (Tyler, 2026-12-04): **front eject trays replace the lid caddies.** Feed, retrieved and reject piles slide out through the front of one input/output bin; the lid is unbroken. T-0063 adds an eject-tray command and an unseated-tray fault → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 addendum (Tyler, 2026-12-04): **the user never reaches inside**: feed, retrieved and reject piles sit in **lift-out caddies**; retriever-raised presentation is an upgrade. T-0063 adds a present-caddy command and an unseated-caddy fault → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 (Tyler, 2026-12-04): the machine is **enclosed, stackable tissue-box bins** with the track and retriever inside a back corridor, and **feed / retrieved piles under openings on top**. T-0063 now also moves the twin's default roles to `ENCLOSED_ROLES` and adds the level-change retract move; the demo already shows the concept → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0014 (2026-12-04): this lane owns the 3D demo (`demo/`); keep it truthful as the twin changes. T-0063 adds the photo station → see `demo/README.md`
- from T-0002: T-0045 should add a mid-move-fault scenario beside the injected double pick (RK-21). → see `lanes/sys/findings/T-0002.md`
- from T-0017: T-0042's synthetic camera can reuse `synth.photograph` and `synth.render`; → see `lanes/vision/findings/T-0017.md`
- from T-0040: batch mode gives exact step counts and Klipper's own move timing per command sequence, which the machine twin (T-0041) can use for durations instead of the 12 s planni… → see `lanes/sim/findings/T-0040.md`
- from T-0041: T-0045 (end to end) can use `catalog.diff(twin, db)` as its final assertion. → see `lanes/sim/findings/T-0041.md`
- from T-0050: if T-0040 copied the T-0015 skeleton, its lift moves correctly by coincidence (a 5:1 gear on 40 mm and an 8 mm screw both give 400 steps/mm [derived]) but describes th… → see `lanes/sys/findings/T-0050.md`
- from T-0053: stationary synthetic camera; → see `lanes/elec/findings/T-0053.md`
- from T-0057: a pocket captures a card up to 3.2 mm off centre (3.0 mm after card thickness) and holds it within ±0.7 mm. → see `lanes/cad/findings/T-0057.md`
- from T-0018: use the ICD's `replay()` as the twin's consistency check after every test → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0016: synthetic camera parameters: 4608 × 2592 px, 66° × 41°, 110 mm lens-to-card, card offset up to ±5 mm → see `docs/decisions/ADR-0006-camera.md`
- from T-0015: T-0040 can settle four items the documentation left open (PROBE with `z_offset: 0`, Moonraker trust of 127.0.0.1, warnings without printer sections, script timeout) and can start from the skeleton config, with Z corrected per ADR-0003 → see `lanes/fw/findings/T-0015.md`
- from T-0012: travel and interference checks can be written in build123d today; there is no proven route from CAD to URDF/MuJoCo, and SolidCraft was not run (T-0056, waiting on Q-004) → see `lanes/cad/findings/T-0012.md`
- from T-0011: model three ideal linear axes (X 576 mm, Z about 160 mm, Y about 200 mm) and inject ±0.75 mm placement error as a fault → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: the twin can model switch, valve and vacuum-sensor signals but not whether one card separates → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0001: twin parameters: 12–30 s per move and 0.305 mm per card, both [assumed] until B-002 → see `docs/evidence-audit.md`
- from ADR-0011: the end-to-end suite should cover export (byte-for-byte against a fixture) and deck import from a recorded fixture → see `docs/decisions/ADR-0011-remote-access-and-interop.md`
- from T-0019: `software/planner_sim/sim.py` is a pure ordering model (17 tests) the twin can reuse or check against → see `lanes/app/findings/T-0019.md`
- from T-0067: the demo and twin still show 244 mm depth, the tray push tab and solid bin sides; the drawn shell is 247 mm deep with a 16 mm front lintel, open sides and no tab. `wall_assembly()` is ready for T-0079 and T-0080; fix the `params.py` comment (194 + 50 = 244) there → see `lanes/cad/findings/T-0067.md`
- from T-0034: the twin still lacks `E_HOME_FAILED`, a shutdown state and a command that fails on demand (T-0100, after T-0072) → see `lanes/fw/findings/T-0034.md`
- from T-0030: a twin number that differs from its ICD is a defect (proposed authority order, ADR-0021 in T-0096) → see `lanes/sys/findings/T-0030.md`
- from T-0066: the four values `params.py` cites from the architecture should cite ICD-01 now that the architecture is v1 → see `lanes/sys/findings/T-0066.md`
- from T-0063: (own lane) `Twin()` still builds the open wall; 19 of the twin's own older tests and 53 service tests use the old numbering (T-0091, then app's T-0092) → see `lanes/sim/findings/T-0063.md`
