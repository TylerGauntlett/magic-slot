# Release manifest

The finished product is this folder. A row is done when the asset exists, is generated from the listed source, and its
check passes. Owned by `sys`. **Every row is held by at least one workflow in CI**; the column "Held by" names them, and each
starts when that row's files or sources change. Nothing in this folder has been tried on real hardware yet.

This page gives no counts, prices or dates: they stand on the pages it links, which are generated or checked where they
stand. `lanes/sys/check_manifest.py`, run by `release checks` on every pull request, fails when a figure is written
here, a link or a workflow's name goes dead, a file of this folder has no row, or a guide's status here is not the guide's own.

| Asset | Path | Source lane | Generated from | Check | Held by | Status |
| --- | --- | --- | --- | --- | --- | --- |
| Bill of materials | `release/bom/bom.csv` | bom | `lanes/bom/build_bom.py` | the file is what the register gives; every row is drawn in the blueprint or excluded with a reason; at the order point every price was read within 30 days (OP-8); nothing in it assumed | `bom`, `release checks`, `demo` | **Priced, not ordered.** One list for the machine and the bench tests. Lines, sellers and totals: [What it costs](../human/orders/order-03-one-order.md#what-it-costs); how old the prices are: [Where it stands](../human/orders/order-03-one-order.md#where-it-stands) |
| Printed parts | artifact `print-set` of the `cad` workflow: one `.3mf` for each piece, in a folder for each filament; not committed | cad | `cad/parts/` by `cad/build.py`, packed by `cad/print_set.py --pack` | each part fits the printer, is one valid solid and has the shape the plan lists | `cad`, `demo` (its job `cad / build`) | **Built by CI, not printed.** Every change of a part builds the set again. How to get it: [Where the files are](print/print-plan.md#where-the-files-are) |
| Print plan | `release/print/print-plan.md` | cad | `cad/print_set.py --write`, from `cad/manifest.lock.json`, `lanes/qa/supports.md`, the register and `cad/sliced.json` | the page is what the parts give, and prints what the drawn machine holds; every `P-` ID appears once (OP-9) | `demo` (its job `cad / build`), `bom`, `release checks` | **Draft.** Sliced, not printed. [The plates, in order](print/print-plan.md#the-plates-in-order); [the pieces that must wait](print/print-plan.md#what-waits) for a bench reading or a redraw; [the filament](print/print-plan.md#how-much-filament) |
| Controller firmware and its install | `release/firmware/` | fw | `simulation/klipper/config/`, `release/firmware/versions.env`, `release/firmware/install.sh` | the board's file builds to the pinned hash; the config loads in the simulator and matches ICD-02's pin map; the install passes on the Pi OS image (OP-10) | `fw-board`, `fw-pi-install`, `sim-klipper` | **Draft.** The install puts Klipper, Moonraker, the config and their services on the Pi OS image's files, and `HOME` then runs through Moonraker to a simulated board |
| Files the install downloads: the board's `firmware.bin`, the card data, the guides as web pages | GitHub releases of this repository, pinned by name and checksum in `release/firmware/versions.env` | fw, vision, docs | `release/firmware/build.sh`, `software/recognition/full_index.py`, `demo/guide/build_guide.py` | each pinned release holds the pinned file; the pinned guides are what `release/guide/` builds (OP-10) | `fw-board`, `vision index`, `guide pages`, `fw-pi-install` | **Published and pinned.** A guide edited since its release puts that pin behind: `lanes/fw/guide_pin.py` says so, and the guides are published and pinned again as the last change before the order point |
| Pi software | `release/software/` | app, vision | `software/service/`, `software/app/web/`, `software/recognition/` | the install passes on the Pi OS image and the installed service answers (OP-10) | `service install`, `service` | **Draft.** The install puts on the service, which starts with the Pi once the motors have been checked by hand, and the machine's own screen (`card-catalog-screen`) |
| Assembly guide | `release/guide/ASSEMBLY.md` | docs | all lanes | the step format; every part ID is in the bill of materials or the print plan; a cold read passes (OP-11) | `release checks`, `guide pages`, `bom` | **Draft.** Written from the drawn machine; [the newest cold read](../lanes/qa/cold-read/OP-11-239974c11898.md) found every part and tool it needs on a list (OP-11). Nobody has built from it yet. What is not written yet is marked `OPEN` where it belongs |
| Setup guide | `release/guide/SETUP.md` | docs | fw, app | the step format; its install commands run as they are printed; followed once on real hardware | `release checks`, `guide pages`, `fw-pi-install` | **Draft.** Written from the design; [the newest cold read](../lanes/qa/cold-read/OP-11-239974c11898.md) found no gap in it. What is not written yet is marked `OPEN` where it belongs |
| User manual | `release/guide/USER_MANUAL.md` | docs | app | the step format; the screens and buttons it names are the app's; covers intake, search, retrieve, export, maintenance, troubleshooting | `release checks`, `guide pages` | **Draft.** Written from the app as it is built; [the newest cold read](../lanes/qa/cold-read/OP-11-239974c11898.md) found no gap in it. What is not written yet is marked `OPEN` where it belongs; what wears and how often to clean it waits for the first build |
| Guide style | `release/guide/STYLE.md` | docs | — | the guides follow it | `release checks`, `guide pages` | **Proposed.** |

The whole folder is read together at one commit by the `order point` workflow (OP-8 to OP-11 of ADR-0023).

## How the pieces combine

1. Order everything in `bom.csv`.
2. Print everything in `print-plan.md`.
3. Follow `ASSEMBLY.md`, which references parts only by ID and puts the board's half of `firmware/` on the board while the bases are open.
4. Follow `SETUP.md` to install the Pi's half and `software/`.
5. Calibrate from the app.
6. Use per `USER_MANUAL.md`.
