# Setup guide

Status: Draft (T-0021, T-0207, 2026-12-11; corrected by T-0267, 2026-12-13). Chapters 1, 6 and 7 are written from the design; nothing has been followed on hardware. Chapters 2 to 5 wait on the install chapter (T-0162), chapter 8 on the app. Steps follow `STYLE.md` and pass `python3 lanes/docs/check_guides.py`. Starts where `ASSEMBLY.md` ends: a closed machine that has never been switched on.

## Before you start
<!-- source: STYLE.md; release/MANIFEST.md "How the pieces combine" steps 4-5; release/firmware/README.md -->

This guide takes you from a closed machine that has never been switched on to a calibrated machine that has filed
its first cards.

**Directions.** *Front* is the side the trays slide out of. *Left* is the lift tower's end. *Top* is the lid. You
stand at the front.

**Order.** The control board is given its firmware first, from the same microSD card that becomes the Pi's card
afterwards. The machine needs only one card.

**Power.** The machine has two plugs and no power switch. The 24 V plug goes into the jack at the left end of the
lift tower and powers the control board, the motors, the pump, the valve and the lights. The Pi has its own USB-C
supply. Pulling the 24 V plug stops every motor, the pump, the valve and the lights at once; the Pi keeps running.

### What you need
<!-- source: gathered from the steps below; release/bom/bom.csv rows S-028, S-029, S-018; release/firmware/README.md -->

| Item | For | From |
| --- | --- | --- |
| The Pi's microSD card (S-028) | Chapter 1, then the Pi | `release/bom/bom.csv` |
| A computer with a microSD card reader and Raspberry Pi Imager installed | Writing the card | You |
| The file `firmware.bin` | Chapter 1 | The release (see the `OPEN` line in chapter 1) |
| A phone or laptop on the same home network as the Pi | Chapters 6 and 7 | You |

## 1. Put the firmware on the control board
<!-- source: release/firmware/README.md step 2; BIGTREETECH's wiki for the board (the update takes 10 s; the red status light blinks while it runs), read 2026-12-13; lanes/fw/findings/T-0117.md; lanes/bom/findings/T-0143.md (no second card; flash with the Pi's card first); ADR-0019 section 7 (the 24 V plug at the tower's left end) -->

The control board (S-017) runs the motors. It is given its firmware once, by a file on a microSD card: the board
reads the card when it is switched on. You never build the firmware yourself; you copy one ready-made file.

> OPEN: `firmware.bin` is built by CI as a workflow file (`card-catalog-board-firmware`), not published in a release, so a builder holding only `release/` has no copy, and a workflow file expires → `fw` (proposed in finding T-0207)

> OPEN: the board sits in the board base under a bin; whether its card slot can be reached in the closed machine, or this chapter moves into `ASSEMBLY.md` before the bin goes on, is not decided → `cad`, `mech` (proposed in finding T-0207)

### Step 1.1 · Erase the Pi's microSD card as FAT32

- **Tools:** a computer with a microSD card reader, Raspberry Pi Imager
- **Picture:** none needed
- **Warning:** Erasing removes everything on the card. Anything already on the Pi's card is rewritten in chapter 2 anyway.
- **Do:** In Raspberry Pi Imager, choose **Erase** as the operating system and the microSD card as the storage, and write.
- **Check:** Imager reports the write finished, and the computer shows the card as one empty drive.
- **If not:** If Imager does not list the card, take it out of the reader and put it back. `OPEN`: what to do when Imager's erase fails → `docs` (after the first build)

### Step 1.2 · Copy `firmware.bin` onto the empty card

- **Tools:** a computer with a microSD card reader
- **Picture:** none needed
- **Do:** Copy the file `firmware.bin` from the release onto the card's top folder, keeping its name exactly `firmware.bin`.
- **Check:** The card holds one file, named `firmware.bin`, and nothing else.
- **If not:** If the computer added `.txt` or another ending, or renamed it `firmware(1).bin`, rename it to `firmware.bin`: the board reads that name only.

### Step 1.3 · Eject the card from the computer

- **Tools:** a computer with a microSD card reader
- **Picture:** none needed
- **Do:** In the computer's file browser, eject the card before pulling it out of the reader.
- **Check:** The card's drive disappears from the computer before you pull it out.
- **If not:** If the computer says the card is in use, close the window showing it and eject again.

### Step 1.4 · Insert the card into the control board's card slot

- **Tools:** none
- **Picture:** required (where the board's card slot is, and which way up the card goes) — `img/S-1.4.png`, not rendered yet
- **Warning:** The 24 V plug must be out while the card goes in.
- **Do:** With the 24 V plug out, push the card into the control board's microSD slot, contacts first, until it stops.
- **Check:** The card sits flush in the slot and does not fall out when the machine is moved gently.
- **If not:** If it will not go in, turn it over: it fits one way only. `OPEN`: how the slot is reached in the closed machine → `cad`, `mech` (proposed in finding T-0207)

### Step 1.5 · Plug in the 24 V adapter to switch the board on

- **Tools:** none
- **Picture:** required (the 24 V jack at the left end of the lift tower) — `img/S-1.5.png`, not rendered yet
- **Warning:** Keep hands out of the machine: from here on it has power. The motors do not move by themselves, because the Pi is not running yet. Leave the plug in until step 1.6 is done: the board is writing its firmware.
- **Do:** At the left end of the lift tower, push the 24 V adapter's plug into the jack and plug the adapter into the wall.
- **Check:** Nothing moves, and nothing smells hot.
- **If not:** If anything moves, smells hot or smokes, pull the 24 V plug at once and do not plug it in again until you have found why. `OPEN`: what to look at first; the assembly guide's check before first power is not written yet → `docs`

### Step 1.6 · Wait one full minute while the board takes the firmware

- **Tools:** a clock or a phone
- **Picture:** none needed
- **Warning:** Do not pull the 24 V plug during this minute. Cut while the board is still writing, the firmware may not take, and the whole chapter must be done again.
- **Do:** With the 24 V plug in and nothing touched, wait one full minute by the clock.
- **Check:** A full minute has passed: six times the 10 s the board's maker gives for the update `[verified: https://global.bttwiki.com/SKR%20MINI%20E3.html, 2026-12-13, "the update will complete after 10S"]`.
- **If not:** If you can see the board's red status light and it is still blinking, wait until it stops: it blinks while the firmware is written `[verified: same page, 2026-12-13]`. `OPEN`: whether that light can be seen in the closed machine → `cad`, `mech` (proposed in finding T-0207)

### Step 1.7 · Pull the 24 V plug to switch the board off

- **Tools:** none
- **Picture:** none needed
- **Do:** At the left end of the lift tower, pull the 24 V plug out of its jack.
- **Check:** The machine is silent, and no light on the control board is lit.
- **If not:** The Pi cannot be running: its card is in the board. If a light stays on, it is the Pi's own power light, lit by its USB-C supply; that is fine, it does not power the board.

### Step 1.8 · Take the card out of the control board

- **Tools:** none
- **Picture:** none needed
- **Do:** Pull the microSD card straight out of the control board's slot.
- **Check:** You hold the card. It goes into the Pi in chapter 2; the board keeps its firmware without it.
- **If not:** If the card is stuck, check the 24 V plug is out before you pull harder.

**Chapter check.** The board has kept the firmware, but nothing shows it yet: the check is when the Pi and the board
first talk, after the install, and both report the same Klipper version (`v0.14.0-0-gc9559fa`). If they differ, the
board did not take the file: do this chapter again, waiting the full minute of step 1.6.

> OPEN: the step that shows both versions is part of the install chapter → T-0162

## 2. Prepare the Pi
<!-- source: release/firmware/README.md step 1 (Raspberry Pi OS Lite 64-bit written with Raspberry Pi Imager; user, Wi-Fi and SSH set in Imager); meta/PHASES.md release bundle -->

> OPEN: writing Raspberry Pi OS Lite (64-bit) to the card erased in chapter 1, with user name, Wi-Fi and SSH set in Imager, then the card into the Pi → T-0162

## 3. Install the software
<!-- source: release/firmware/README.md steps 3 and 4 (clone the repository, run install.sh as the Imager user, exit codes 2 and 3, the incoming/ folder); release/MANIFEST.md row "Pi software" -->

> OPEN: logging in to the Pi, copying the repository and running `install.sh` with the board plugged in by USB, and the version check that closes chapter 1 → T-0162

## 4. First power-up
<!-- source: meta/PHASES.md ("first boot"); lanes/elec/RECORD.md decision 2 (two wall plugs, no power switch); lanes/app/findings/T-0076.md (kiosk: full-screen browser at scale 2 opening a local start page) -->

> OPEN: the order of the two plugs, and the machine's own screen starting full screen on the app → T-0162, `app`

## 5. Open the app
<!-- source: lanes/app/RECORD.md decision 1 (web app served by the Pi on the home network, no install, no account) -->

> OPEN: the address the phone opens, and the QR code on the machine's screen (More → Phone); no app is built yet → `app`

## 6. Check the card data
<!-- source: lanes/vision/findings/T-0108.md (Impacts → docs: no user step on a Pi with internet); release/firmware/install.sh section 6 (only the pinned release's files are taken; a file in incoming/ with another checksum is left and named; the NOT DONE line names the release page); docs/interfaces/ICD-06-vision.md section 5; lanes/fw/findings/T-0256.md; lanes/vision/findings/T-0209.md (the release page); release/firmware/README.md step 4 (index in ~/card-catalog/index/, previous kept, exit 3, incoming/) -->

The machine names a card by comparing its picture with the **card data**: a file that describes every English
printing, built by the project and published on the project's release page. The install in chapter 3 downloads it,
checks it and puts it on the Pi, so on a Pi with internet there is nothing to do here but look. The card data that
was there before an update is kept, one step back.

### Step 6.1 · Find the card data's date on the setup screen

- **Tools:** a phone or laptop with the app open
- **Picture:** none needed
- **Do:** In the app, open **More** › **Export and setup**, and read the **Software version** line.
- **Check:** The line names the card data with a date.
- **If not:** If no card data is named, the install could not download it: it ended with `NOT DONE` lines. Do step 6.2. `OPEN`: the screen's wording for "no card data" → `app`

### If the Pi has no internet

The install ends with `NOT DONE: …` lines naming what it could not download. For the card data, the line names the
release to download it from: the one this release of the software was built and checked with, never a newer one.
Fetch its two files on another computer and give them to the Pi.

### Step 6.2 · Download the two card data files on another computer

- **Tools:** a computer with internet
- **Picture:** none needed
- **Do:** From the release page the install's `NOT DONE` line names, download `index.npz` and `index.json`.
- **Check:** You have two files, `index.npz` (about 11 MB) and `index.json` (small) `[verified: https://github.com/TylerGauntlett/magic-slot/releases/tag/index-20261204, 2026-12-09, finding T-0209: 10,854,752 bytes]`.
- **If not:** If the release page shows a newer release named `index-` and a date, leave it: the install takes only the release its line names. A newer one comes later, from the app (user manual, chapter 10).

### Step 6.3 · Copy both files into the Pi's `incoming` folder

- **Tools:** a USB stick, or a computer that can reach the Pi with `scp`
- **Picture:** none needed
- **Do:** Copy `index.npz` and `index.json` into the folder `~/card-catalog/incoming/` on the Pi, by USB stick or `scp`.
- **Check:** On the Pi, this command lists both files; their names do not matter:

        ls ~/card-catalog/incoming/

- **If not:** If the folder does not exist, the install has not run yet: chapter 3 first.

### Step 6.4 · Run the install again to take the files in

- **Tools:** a keyboard and screen on the Pi, or an `ssh` login to it
- **Picture:** none needed
- **Do:** Logged in to the Pi as the user set in Imager, type this command:

        ~/magic-slot/release/firmware/install.sh

- **Check:** It prints a line starting `index: installed`, it ends with no `NOT DONE` line, and step 6.1's line now names the card data with a date.
- **If not:** A file whose checksum is not the one the install expects is not taken, whatever its name: a line says the `incoming` folder holds files this run did not use and names them, and the card data's `NOT DONE` line comes again. Download both files again in step 6.2, from the release that line names.

**Chapter check.** Until the card data is on the Pi, the machine cannot name any card. With it, the setup screen
names it with a date.

## 7. Calibrate
<!-- source: docs/interfaces/ICD-03-motion.md section 6 (everything found by touch, pockets empty, nothing held; verify, restore, one bin again); lanes/fw/findings/T-0098.md (Impacts → docs); lanes/vision/findings/T-0108.md (an empty-station photo at calibration); lanes/app/findings/T-0076.md (Calibrate on the setup screen, cover-on check first) -->

The machine never works from the drawings. It finds the centre of every pocket, the top of every bin and the floor
of every empty pocket by touching them with the cup on its pick head, and keeps what it found. It does this by
itself, with every cover on and every pocket and tray empty. You start it and wait.

**When to calibrate again.** After the first build; after a bin was taken off or a column re-stacked; and when the
machine asks for it. The machine checks one pocket a bin by itself when a bin gives trouble, and calibrates that bin
again if the check fails. Adding a column calibrates the new column by itself.

### Step 7.1 · Empty the three trays and push them in

- **Tools:** none
- **Picture:** none needed
- **Do:** Empty each of the three trays, pulling it out by the lip along the top of its face, and leave it pushed fully in.
- **Check:** Each tray is back flush with the bin front, and the app's **Home** shows all three trays shut.
- **If not:** If a tray shows open, pull it out and push it in again until the magnet holds it.

### Step 7.2 · Start the first calibration from the setup screen

- **Tools:** a phone or laptop with the app open, or the machine's own screen
- **Picture:** none needed
- **Warning:** From here the machine moves by itself. Keep every cover on and hands out until it says it has finished.
- **Do:** In the app, open **More** › **Calibrate**, and start the first-time calibration.
- **Check:** **Home** says the machine is calibrating, and the retriever starts to move.
- **If not:** If the app says a cover is open, check that every lid and back cover is down, the end cap is on, and every column is pushed up against the one before. `OPEN`: the button names, which follow the calibration job → T-0226

### Step 7.3 · Wait for the calibration to finish

- **Tools:** none
- **Picture:** none needed
- **Do:** Leave the machine alone until **Home** says the calibration has finished.
- **Check:** **Home** says the calibration finished and the machine is idle. `OPEN`: how long it takes on a real machine; the screen shows the time it expects → B-002
- **If not:** If it stops and names a pocket, that pocket's bin is not seated square or the sloped mouth of that pocket is damaged: look at it with that column's lid off. `OPEN`: how the reader re-seats a bin, and whether calibration then restarts whole or for that bin → T-0226

**Chapter check.** Home says the machine is idle and calibrated, and no item waits under **Needs attention**.

> OPEN: the camera's focus and a picture of the empty photo station are taken at calibration (`camera_focus`); whether that is part of the same job or a second button is not decided → T-0226

## 8. File your first cards
<!-- source: release/MANIFEST.md row "Setup guide" (followed once on real hardware); hands over to USER_MANUAL.md -->

> OPEN: a short first filing (a few cards, then a search and a retrieval) that proves the setup, written once the app's Add cards screen is built → `app`, `docs`

## If setup stops
<!-- source: STYLE.md ("If not" on every step); release/firmware/README.md step 4 ("If it stops for the network") -->

| What you see | What it means | What to do |
| --- | --- | --- |
| The install stops before installing anything and says the network cannot be reached (exit status 2) | The Pi has no internet; nothing was changed | Connect the Pi to the internet and run it again |
| The install ends with `NOT DONE: …` lines (exit status 3) | Everything is installed except the card data or the guide pages | Run it again once the Pi is online, or do steps 6.2 to 6.4 |
| The install says `~/card-catalog/incoming` holds files it did not use, and the card data's `NOT DONE` line comes again | A file copied in is not the one the install expects: another release, or damaged in the copy | Steps 6.2 to 6.4 again, from the release the `NOT DONE` line names |
| The Pi and the board report different Klipper versions | The board did not take the firmware | Chapter 1 again |

> OPEN: the rest of this table, once the steps have been followed on hardware → `docs` (after the first build)
