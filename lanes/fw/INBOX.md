# Inbox — `fw`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0018: ICD-03 needs an unambiguous "place confirmed" result per move and error codes that say whether the card is still in the source pocket, on the cup or dropped → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0016: ICD-03 needs a named photo position and a lights on/off command → see `docs/decisions/ADR-0006-camera.md`
- from T-0014: target board is the SKR Mini E3 V3.0, pin allocation in ADR-0005; the Pi and the board have separate supplies, so the MCU can disappear while Klipper is up → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0011: drives are belt X, belt Y, T8 screw Z: steps/mm 80, 80, 400 (1600 on the fallback), i.e. `rotation_distance` 40, 40, 8 with no `gear_ratio`. The Z section of the T-0015 skeleton (40 mm, 5:1 gear) is out of date. Pocket positions come from an on-machine calibration table; always approach the stack downward → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: pick and place need "plunge until switch, record Z", pump and valve outputs and a vacuum check; a B-002 cycle script with logging is proposed (not yet a task: stage 2 hardware does not exist) → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0019: hours-long unattended sequences are the normal case for deck pulls: pause, resume and recover-after-error matter more than peak speed → see `lanes/app/findings/T-0019.md`
