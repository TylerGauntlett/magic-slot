# Inbox — `sim`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0018: use the ICD's `replay()` as the twin's consistency check after every test → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0016: synthetic camera parameters: 4608 × 2592 px, 66° × 41°, 110 mm lens-to-card, card offset up to ±5 mm → see `docs/decisions/ADR-0006-camera.md`
- from T-0015: T-0040 can settle four items the documentation left open (PROBE with `z_offset: 0`, Moonraker trust of 127.0.0.1, warnings without printer sections, script timeout) and can start from the skeleton config, with Z corrected per ADR-0003 → see `lanes/fw/findings/T-0015.md`
- from T-0012: travel and interference checks can be written in build123d today; there is no proven route from CAD to URDF/MuJoCo, and SolidCraft was not run (T-0056, waiting on Q-004) → see `lanes/cad/findings/T-0012.md`
- from T-0011: model three ideal linear axes (X 576 mm, Z about 160 mm, Y about 200 mm) and inject ±0.75 mm placement error as a fault → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: the twin can model switch, valve and vacuum-sensor signals but not whether one card separates → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0001: twin parameters: 12–30 s per move and 0.305 mm per card, both [assumed] until B-002 → see `docs/evidence-audit.md`
- from ADR-0011: the end-to-end suite should cover export (byte-for-byte against a fixture) and deck import from a recorded fixture → see `docs/decisions/ADR-0011-remote-access-and-interop.md`
- from T-0019: `software/planner_sim/sim.py` is a pure ordering model (17 tests) the twin can reuse or check against → see `lanes/app/findings/T-0019.md`
