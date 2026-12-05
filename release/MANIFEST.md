# Release manifest

The finished product is this folder. A row is done when the asset exists, is generated from the
listed source, and its check passes. Owned by `sys`; filled in from F3 onward.

| Asset | Path | Source lane | Generated from | Check | Status |
| --- | --- | --- | --- | --- | --- |
| Bill of materials | `release/bom/bom.csv` | bom | `lanes/bom/` | every row verified within 30 days; no `[assumed]` | not started |
| Printed parts | `release/print/*.3mf` | cad | `cad/` via CI | each part fits 250 mm cube; clean mesh | not started |
| Print plan | `release/print/print-plan.md` | cad | CI part list | every `P-` ID in BOM appears once | not started |
| Controller firmware config | `release/firmware/` | fw | `simulation/klipper/config/` and `release/firmware/versions.env`; board firmware built by CI (`fw-board`, T-0117) | loads in simulator; matches ICD-02 pin map | started: versions pinned and the board firmware builds to a pinned hash (T-0117); the Pi install script is T-0158; the match to ICD-02 is unchecked |
| Pi software | `release/software/` | app, vision | `software/` | install script runs on clean Pi OS image | not started |
| Assembly guide | `release/guide/ASSEMBLY.md` | docs | all lanes | every step's part IDs exist in BOM or print plan; cold-read passes | not started |
| Setup guide | `release/guide/SETUP.md` | docs | fw, app | followed once on real hardware | not started |
| User manual | `release/guide/USER_MANUAL.md` | docs | app | covers intake, search, retrieve, export, maintenance, troubleshooting | not started |

## How the pieces combine

1. Order everything in `bom.csv`. 2. Print everything in `print-plan.md`. 3. Follow `ASSEMBLY.md`,
which references parts only by ID. 4. Follow `SETUP.md` to flash `firmware/` and install `software/`.
5. Calibrate from the app. 6. Use per `USER_MANUAL.md`.
