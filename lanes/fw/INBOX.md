# Inbox — `fw`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0068: with a card held the reach must stop at Y 108.2 mm; T-0109 adds the limit → see `lanes/cad/findings/T-0068.md`
- from T-0072 (own lane, review): the report still lists six error names including the two removed (status note added); T-0099 is narrowed, T-0100 rescoped, T-0098 takes the per-pocket ±3.0 mm offsets as input; a top-level `TOUCH` with a stuck switch runs to the end of travel (T-0109) → see `lanes/fw/findings/T-0072.md`
- from T-0021: `SETUP.md` chapter 3 stays empty until there is a flash route that needs no compiling → see `release/guide/SETUP.md`
- from T-0020: re-home the lift before any height check after its motor has been off (TH-P11); calibrate pocket positions per bin, not from CAD (TH-C1); mean move 15 s and filing cycle 13 s are the speed targets → see `lanes/qa/thresholds.md`
- from T-0023: **you own ICD-03**: nine command names and six error strings to accept or change; safe homing with the cup down inside a closed bin is open (conflict 6; T-0072 now carries it); run current 1.0 A (conflict 13) → see `docs/interfaces/ICD-03-motion.md`
- from T-0033: ADR-0016's "all trays shut" input has no board pin (ICD-02 puts the loop on Pi GPIO 17 `[assumed]`); `simulation/klipper/config/machine.cfg` has no lights output and CI does not check the SKR Mini E3 pin names → see `lanes/elec/findings/T-0033.md`
- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. Speed and acceleration limits in the Klipper configuration will set the blueprint's move times (T-0082) → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0059: the service needs `LIFT` and `GOTO_STATION` as named commands; after a power cut the head may be down inside a pocket, so `HOME` must raise it before the reach moves (the T-0015 skeleton homes Y first); a double touch could be one `PROBE` with samples and tolerance (T-0072) → see `lanes/app/findings/T-0059.md`
- from T-0064: X travel 649 mm with home in the well, Y travel 117 mm along a fixed beam, Z travel 141.3 mm for two levels (T-0072) → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from T-0065: stack height on a tray reads 1.8 mm high; the calibration table needs a floor offset per pocket → see `lanes/cad/findings/T-0065.md`
- from ADR-0015 addendum 2 (Tyler, 2026-12-04): **front eject trays replace the lid caddies.** Feed, retrieved and reject piles slide out through the front of one input/output bin; the lid is unbroken. Add an eject-tray macro and a tray-seated input to ICD-03 (instead of present-caddy) → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 addendum (Tyler, 2026-12-04): **the user never reaches inside**: feed, retrieved and reject piles sit in **lift-out caddies**; retriever-raised presentation is an upgrade. Add a present-caddy macro and a caddy-seated input to ICD-03 → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 (Tyler, 2026-12-04): the machine is **enclosed, stackable tissue-box bins** with the track and retriever inside a back corridor, and **feed / retrieved piles under openings on top**. Level changes need a retract-into-corridor move; add it to the motion command set (ICD-03) → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from T-0002: ICD-03 must state that every travel move retracts the reach first (RK-22); → see `lanes/sys/findings/T-0002.md`
- from T-0017: nothing changes. → see `lanes/vision/findings/T-0017.md`
- from T-0040: write the real config as `machine.cfg` + a pin file for the chosen board; → see `lanes/sim/findings/T-0040.md`
- from T-0041: ICD-03 needs a "raise to safe height" command, and fixed error strings for travelling with the head down and for commands issued away from a pocket. → see `lanes/sim/findings/T-0041.md`
- from T-0050: `[stepper_z]` is `rotation_distance: 8` with no `gear_ratio` (fallback 2); → see `lanes/sys/findings/T-0050.md`
- from T-0051: if foil and plain thickness differ by more than 0.05 mm, counting cards from stack height needs a thickness per card type, and the catalog needs to know which cards ar… → see `lanes/mech/findings/T-0051.md`
- from T-0053: one photo position in ICD-03 (reach Y = 48.5 mm over the station, fixed lift height) and a lights on/off command. → see `lanes/elec/findings/T-0053.md`
- from T-0054: probe pin polarity follows normally-closed wiring. → see `lanes/mech/findings/T-0054.md`
- from T-0018: ICD-03 needs an unambiguous "place confirmed" result per move and error codes that say whether the card is still in the source pocket, on the cup or dropped → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0016: ICD-03 needs a named photo position and a lights on/off command → see `docs/decisions/ADR-0006-camera.md`
- from T-0014: target board is the SKR Mini E3 V3.0, pin allocation in ADR-0005; the Pi and the board have separate supplies, so the MCU can disappear while Klipper is up → see `docs/decisions/ADR-0005-controller-and-power.md`
- from T-0011: drives are belt X, belt Y, T8 screw Z: steps/mm 80, 80, 400 (1600 on the fallback), i.e. `rotation_distance` 40, 40, 8 with no `gear_ratio`. The Z section of the T-0015 skeleton (40 mm, 5:1 gear) is out of date. Pocket positions come from an on-machine calibration table; always approach the stack downward → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: pick and place need "plunge until switch, record Z", pump and valve outputs and a vacuum check; a B-002 cycle script with logging is proposed (not yet a task: stage 2 hardware does not exist) → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0019: hours-long unattended sequences are the normal case for deck pulls: pause, resume and recover-after-error matter more than peak speed → see `lanes/app/findings/T-0019.md`
- from T-0063: the twin's name for the latch command is `tray_release(pocket_id)`, that is `TRAY_RELEASE POCKET=<id>`; it travels there itself and does not refuse with a card held. `sim twin` CI reads ICD-03's text and goes red if ICD-03 names it differently; `LIGHTS` stays its own command. For the T-0072 worker → see `lanes/sim/findings/T-0063.md`
- from T-0030: calibration (offsets, method, where they are stored) has no owner, no task and no ICD section though ICD-01, 03 and 04 lean on it: T-0098 → see `lanes/sys/findings/T-0030.md`
- from T-0034: (own lane) the report says O-001 carries one motor; it does not (motors are O-002). The report's "seven of nine commands in the twin" is overtaken by T-0063. Both are noted at the top of the report → see `lanes/fw/findings/T-0034.md`
- from T-0067: a rear-row stack on an upper level reads up to 0.17 mm lower with the bin full `[assumed]`; a possible travel rule (track moves only with the head over the back row) is being decided in T-0093 → see `lanes/cad/findings/T-0067.md`
