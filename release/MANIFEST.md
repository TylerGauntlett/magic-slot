# Release manifest

The finished product is this folder. A row is done when the asset exists, is generated from the
listed source, and its check passes. Owned by `sys`; filled in from F3 onward. Each check is meant to become a CI
job before the row can be done: a check a person runs by hand is a check that stops being run. Today only the
firmware row's build and install are in CI (`fw-board`, `fw-pi-install`). *Status column refreshed 2026-12-06 by T-0097.*

| Asset | Path | Source lane | Generated from | Check | Status |
| --- | --- | --- | --- | --- | --- |
| Bill of materials | `release/bom/bom.csv` | bom | `lanes/bom/` | every row verified within 30 days; no `[assumed]` | started: 39 rows for the two bench orders, prices read 2026-12-04 and 2026-12-05; no machine total and about 20 decided parts without a row (T-0102) |
| Printed parts | artifact `print-set` of the `cad` workflow: `black-pla/`, `grey-pla/`, `black-petg/`, `bench-coupons/` (`*.3mf`), not committed (T-0473) | cad | `cad/parts/` by `cad/build.py`, laid out by `cad/print_set.py --pack` | `cad / build`: each part fits 250 mm, one valid solid, the shape the plan lists | Built by CI on every change of a part; nothing has been printed |
| Print plan | `release/print/print-plan.md` | cad | `cad/print_set.py --write`, from cad's manifest, `lanes/qa/supports.md`, the register and `cad/sliced.json` | `cad / build`: the page is what the parts give, and prints what the drawn machine holds; every `P-` ID appears once (OP-9) | Draft: 39 plates, sliced, not printed; fourteen kinds of piece wait for a bench reading or a redraw |
| Controller firmware config | `release/firmware/` | fw | `simulation/klipper/config/` and `release/firmware/` (`versions.env`, `install.sh`); board firmware built by CI (`fw-board`, T-0117); install checked by CI (`fw-pi-install`, T-0158) | loads in simulator; matches ICD-02 pin map; installs on a clean Pi OS; the guide release it pins (`GUIDE_TAG`) is what `release/guide/` builds (`lanes/fw/guide_pin.py`, T-0329) | started: versions pinned and the board firmware builds to a pinned hash with a pinned compiler (T-0117, T-0158); `install.sh` installs Klipper, Moonraker, the config and both services on arm64 Debian 13 and `HOME` runs through Moonraker to a simulated board (`fw-pi-install`, T-0158); the pin file is held to ICD-02 by `check_pins.py` (T-0099); not yet on a real Pi or board |
| Pi software | `release/software/` | app, vision | `software/` | install script runs on clean Pi OS image | started: `install.sh` puts the service and its systemd unit on arm64 Debian 13 and on the Pi OS image's files (`service install`, T-0354); switched on by the install since T-0395; it has not run on a real Pi |
| Assembly guide | `release/guide/ASSEMBLY.md` | docs | all lanes | every step's part IDs exist in BOM or print plan; cold-read passes | Draft: chapters 0 to 20 and 22 to 25, of 0 to 26, written (T-0378, T-0385, T-0399, T-0428, T-0424, T-0450, T-0461), every fit `[assumed]` |
| Setup guide | `release/guide/SETUP.md` | docs | fw, app | followed once on real hardware | Draft: chapters 1 to 7 written (T-0207, T-0267, T-0162, T-0429, T-0448, T-0461); 8 is not; not followed on hardware |
| User manual | `release/guide/USER_MANUAL.md` | docs | app | covers intake, search, retrieve, export, maintenance, troubleshooting | Draft: adding cards, retrieving, a stuck card, a loose card, every fault the machine can stop with (T-0207, T-0267), keeping the card data current; search, decks, review, export and storage wait on the app; not followed on hardware |
| Guide style | `release/guide/STYLE.md` | docs | — | the three guides follow it | Proposed (T-0021) |

## How the pieces combine

1. Order everything in `bom.csv`. 2. Print everything in `print-plan.md`. 3. Follow `ASSEMBLY.md`,
which references parts only by ID and puts the board's half of `firmware/` on the board while the bases are open. 4. Follow `SETUP.md`
to install the Pi's half and `software/`.
5. Calibrate from the app. 6. Use per `USER_MANUAL.md`.
