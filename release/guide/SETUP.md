# Setup guide

Status: Skeleton (T-0021, 2026-12-04). Headings only; steps follow `STYLE.md`. Starts where `ASSEMBLY.md` ends: a closed machine that has never been switched on.

## Before you start
<!-- source: STYLE.md; release/MANIFEST.md "How the pieces combine" steps 4-5 -->

### What you need
<!-- source: gathered from the steps; none known yet -->

## 1. Prepare the Pi
<!-- source: meta/PHASES.md release bundle ("flash, install, first boot, calibration"); requirement R9 -->

## 2. Install the software
<!-- source: release/MANIFEST.md row "Pi software" (install script on a clean Pi OS image); meta/PHASES.md ("one-command install") -->

## 3. Put the firmware on the control board
<!-- source: lanes/fw/findings/T-0034.md (a way to flash without compiling is needed and not yet designed); lanes/fw/RECORD.md -->

## 4. First power-up
<!-- source: meta/PHASES.md ("first boot"); lanes/elec/RECORD.md decision 2 (two wall plugs, no power switch) -->

## 5. Open the app
<!-- source: lanes/app/RECORD.md decision 1 (web app served by the Pi on the home network, no install, no account) -->

## 6. Load the card data
<!-- source: lanes/vision/findings/T-0058.md (Scryfall bulk-data listing, JSON Lines file) -->

## 7. Calibrate
<!-- source: lanes/app/RECORD.md decision 1, "Export and setup" screen (offset per column and level, one camera focus setting); owner of calibration is T-0098 -->

## 8. File your first cards
<!-- source: release/MANIFEST.md row "Setup guide" (followed once on real hardware); hands over to USER_MANUAL.md -->

## If setup stops
<!-- source: STYLE.md ("If not" on every step); contents unknown until the steps exist -->
