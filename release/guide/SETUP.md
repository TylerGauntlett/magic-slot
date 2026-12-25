# Setup guide

Status: Draft (T-0021, T-0207, 2026-12-11; corrected by T-0267, 2026-12-13; chapters 2 to 4 and the camera steps by T-0162, 2026-12-23; the address by T-0301, 2026-12-24; the service's install, chapter 5 and the app's words by T-0429, 2026-12-25). Chapters 1 to 7 are written from the design; nothing has been followed on hardware. Chapter 8 is not written. Steps follow `STYLE.md` and pass `python3 lanes/docs/check_guides.py`. Starts where `ASSEMBLY.md` ends: a closed machine whose control board has had power only for a test.

## Before you start
<!-- source: STYLE.md; release/MANIFEST.md "How the pieces combine" steps 4-5; release/firmware/README.md -->

This guide takes you from a closed, newly built machine to a calibrated machine that has filed
its first cards.

**Directions.** *Front* is the side the trays slide out of. *Left* is the lift tower's end. *Top* is the lid. You
stand at the front.

**Order.** The control board is given its firmware first, from the same microSD card that becomes the Pi's card
afterwards. The machine needs only one card.

**Power.** The machine has two plugs and no power switch. The 24 V plug goes into the jack at the left end of the
lift tower and powers the control board, the motors, the pump, the valve and the lights. The Pi has its own USB-C
supply. Pulling the 24 V plug stops every motor, the pump, the valve and the lights at once; the Pi keeps running.
During setup the Pi is switched on in chapter 2 and the control board in chapter 3, before the install, which looks
for the board. The motors turn for the first time in steps 4.9 to 4.11, one at a time and by 5 mm each. "What moves by itself" in chapter 3 says what to expect from then on.

**Commands.** Steps in chapters 3, 4 and 6 have commands to type. Type or copy each one exactly, then press Enter. A command
has finished when the line that ends in `$` comes back.

### What you need
<!-- source: gathered from the steps below; release/bom/bom.csv rows S-028, S-029, S-018; release/firmware/README.md -->

| Item | For | From |
| --- | --- | --- |
| The Pi's microSD card (S-028) | Chapter 1, then the Pi | `release/bom/bom.csv` |
| The Pi's USB-C supply (S-029) and the 24 V adapter (S-018) with its mains cord (S-032) | Power | `release/bom/bom.csv` |
| The USB cable from the Pi (S-001) to the control board (S-017), already in the machine (S-059) | Chapter 3 | Fitted in the assembly guide |
| A computer with a microSD card reader, Raspberry Pi Imager (version 2 or later) installed, and a command window: Terminal on a Mac or Linux, PowerShell on Windows | Writing the card, and typing commands to the Pi | You |
| Your home Wi-Fi's name and password, and internet through it | Chapters 2 and 3 | You |
| Five or more different cards, out of their sleeves | Chapter 7, the camera | You |
| The file `firmware.bin` | Chapter 1 | The release (see the `OPEN` line in chapter 1) |
| A phone or laptop on the same home network as the Pi | Chapters 3 to 7 | You |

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
- **If not:** If anything moves, smells hot or smokes, pull the 24 V plug at once and do not plug it in again until you have found why. The board alone passed its first power in chapter 8 of the assembly guide, so look first at what was connected after that: the motors, the pump, the valve and the lights.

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
first talk, after the install, and both report the same version of Klipper, the firmware's name. Steps 4.1 to 4.4 show
both, and chapter 4 says what to do if they differ.

## 2. Prepare the Pi
<!-- source: release/firmware/README.md step 1 (Raspberry Pi OS Lite 64-bit written with Raspberry Pi Imager; user, Wi-Fi and SSH set in Imager); https://www.raspberrypi.com/documentation/setup/ (Imager's pages in order, the card's way round, five minutes to start), read 2026-12-23; finding T-0162 (why the list's image and not a downloaded one) -->

The Pi (S-001) is the machine's computer. Its system is written onto the microSD card on your computer, together with
your Wi-Fi's name and a user name, so the Pi needs no keyboard or screen of its own.

### What to enter in Raspberry Pi Imager
<!-- source: https://www.raspberrypi.com/documentation/setup/ and https://www.raspberrypi.com/documentation/computers/imager.html (the Customisation pages; the user name's letters; <hostname>.local), read 2026-12-23 -->

| Page | Enter |
| --- | --- |
| Hostname | `card-catalog` |
| Localisation | Your country's capital, time zone and keyboard |
| User | A user name in small letters, for example `cards`, and a password you choose. Write both down: steps 3.2 and 3.3 need them |
| Wi-Fi | Your home Wi-Fi's name and password |
| Remote access | **Enable SSH** switched on, with a password (not a key) |

If Imager offers anything else, such as Raspberry Pi Connect, leave it off: the machine does not use it.

### Step 2.1 · Choose the Pi, its system and the card in Raspberry Pi Imager

- **Tools:** a computer with a microSD card reader, Raspberry Pi Imager
- **Picture:** none needed
- **Do:** With the card (S-028) in the reader, choose **Raspberry Pi 4**, **Raspberry Pi OS Lite (64-bit)** and the card on Imager's first three pages.
- **Check:** Imager moves on to its **Customisation** page.
- **If not:** If the list shows no Lite system, look inside its other Raspberry Pi OS entry for the one with both **Lite** and **64-bit** in its name. If the customisation page is skipped, you chose a downloaded file: go back and pick the system from Imager's own list.

### Step 2.2 · Fill in Imager's customisation pages

- **Tools:** a computer with a microSD card reader, Raspberry Pi Imager
- **Picture:** none needed
- **Warning:** A spelling mistake in the Wi-Fi's name or password shows only later, as a Pi that cannot be reached. Read both twice.
- **Do:** On Imager's customisation pages, enter the values of the table above, page by page.
- **Check:** Imager reaches its **Writing** page, and the summary there names the Pi, the Lite system and your card.
- **If not:** If a page does not let you go on, it marks the value it refuses: a user name takes small letters, digits, `_` and `-` only, and starts with a letter.

### Step 2.3 · Write the card

- **Tools:** a computer with a microSD card reader, Raspberry Pi Imager
- **Picture:** none needed
- **Warning:** Writing removes everything on the card, `firmware.bin` too. The control board has already taken it.
- **Do:** Press **Write**, confirm that the card may be erased, and leave Imager alone until it has written and checked the card.
- **Check:** Imager shows its **Done** page with no error.
- **If not:** Write the card again from step 2.1. If it fails twice, the card or the reader is bad: try another.

### Step 2.4 · Insert the card into the Pi's card slot

- **Tools:** none
- **Picture:** required (where the Pi's card slot is, and which way round the card goes) — `img/S-2.4.png`, not rendered yet
- **Way round:** The card's label faces away from the Pi, its metal contacts toward the Pi's board.
- **Warning:** The Pi's USB-C supply must be unplugged while the card goes in.
- **Do:** With the Pi's USB-C supply unplugged, slide the card into the slot on the underside of the Pi until it stops.
- **Check:** The card stops without a click and stays in when you let go.
- **If not:** If it will not go in, turn it over; do not force it. `OPEN`: how the Pi's card slot is reached in the closed machine → T-0300

### Step 2.5 · Plug in the Pi's USB-C supply

- **Tools:** none
- **Picture:** none needed
- **Do:** Plug the Pi's USB-C supply (S-029), whose cord leaves the machine beside the 24 V jack, into the wall.
- **Check:** Nothing in the machine moves: this plug powers only the Pi and its screen.
- **If not:** If anything smells hot, unplug the supply at once. `OPEN`: whether a light on the Pi can be seen in the closed machine → T-0300

### Step 2.6 · Wait five minutes while the Pi starts for the first time

- **Tools:** a clock or a phone
- **Picture:** none needed
- **Warning:** Do not unplug the Pi during this wait: it is setting up its card.
- **Do:** Leave the Pi alone for five full minutes by the clock.
- **Check:** Five minutes have passed, the longest its maker gives a Pi to start `[verified: https://www.raspberrypi.com/documentation/setup/, 2026-12-23, "If your Raspberry Pi doesn't boot within 5 minutes, check the status LED."]`.
- **If not:** There is nothing to see yet. Step 3.2 shows whether the Pi has started.

**Chapter check.** The Pi has its card and its power. The proof that it started and joined your Wi-Fi is the login in
step 3.2.

## 3. Install the software
<!-- source: release/software/README.md and release/software/install.sh (the lines it prints, held to this chapter and to the last table by lanes/docs/test_check_guides.py); software/service/STATE_MACHINE.md sections 4, 11 and 12 (what start-up sends); release/firmware/README.md steps 3 and 4 (clone the repository, run install.sh as the Imager user, exit codes 2 and 3, the incoming/ folder); release/firmware/install.sh (the lines it prints); lanes/elec/findings/T-0052.md and register row S-059 (the USB-A to Micro-B data cable; the board is not powered by it); release/MANIFEST.md row "Pi software" -->

Two commands install everything. The first (step 3.5) puts in what the machine's movements need, at the versions this
release was tested with. They are listed in `release/firmware/versions.env`; the install reads them from there, and you
never choose one. The second (step 3.6) puts in the **service**: the program that drives the machine, keeps the catalog
and answers the app.

### What moves by itself
<!-- source: software/service/STATE_MACHINE.md section 4 (BOOT: HOME, then the count; the look at a tray), section 11 ("When the count runs"; "Never calibrated"), section 12 (cover_open_at_start, cover_closed); docs/interfaces/ICD-03-motion.md section 1 (HOME ends in the well; MEASURE_WALL runs to the end cap and back; every motor command is refused with the cover loop open) -->

Until step 4.9 no motor turns. Steps 4.9 to 4.11 move one part at a time by 5 mm, each time you press Enter, to show that
every motor turns the right way. The service waits for that check: it starts at step 4.12, and never before. From then on the
machine moves **without being asked** in these cases:

- **When the service starts**: at the end of step 4.12, and every time the Pi starts with the 24 V plug in. The retriever finds its
  home in the lift tower, runs once along the whole wall to the end cap to count the columns, and goes back to the tower.
- **When the last open cover goes back on.** With a lid, a back cover or the end cap off it starts no move, and it waits.
  As soon as the last one is closed it does the same as at a start. Have your hands clear before you close it.

After that it stands still until you start something in the app. On a new machine no card moves before the calibration in
chapter 7. Later, once cards are in the machine, it may also finish a move that a power cut interrupted, look at a tray you
have pushed back in, check a column you added, or measure its pockets again after something stopped the retriever.

**To stop it**, pull the 24 V plug. To go on afterwards, take your hands out, put the plug back and restart the Pi with
`sudo reboot`: it moves again by itself, as at every start.

### Step 3.1 · Plug in the 24 V adapter

- **Tools:** none
- **Picture:** none needed
- **Warning:** Keep hands out of the machine: from here on it has power.
- **Do:** At the left end of the lift tower, push the 24 V adapter's plug (S-018) into its jack.
- **Check:** Nothing moves, and nothing smells hot. The control board is now on, so the install can find it.
- **If not:** If anything moves, smells hot or smokes, pull the 24 V plug at once and do not plug it in again until you have found why.

### Step 3.2 · Open a login to the Pi from your computer

- **Tools:** a computer with a command window, on the same home network as the Pi
- **Picture:** none needed
- **Do:** In the computer's command window, type this command, with your own user name from chapter 2 in place of `cards`:

        ssh cards@card-catalog.local

- **Check:** After you answer `yes` to the question about connecting to a new computer, and type your password, the line ends in `cards@card-catalog:~ $`. The password does not show while you type it.
- **If not:** If it says `Permission denied`, the user name or the password is not the one from chapter 2: type the command again. If the name is not found or nothing answers, wait five more minutes and try again. Next, connect the Pi to your router with an Ethernet cable, if its socket can be reached. Otherwise the Wi-Fi's name or password on the card is wrong: unplug the Pi and do chapter 2 again. If it says the host's identification has changed, because the card was written a second time, type `ssh-keygen -R card-catalog.local` and try again.

### Step 3.3 · Type the command that installs `git`

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        sudo apt-get update && sudo apt-get install -y git

- **Check:** The `$` line comes back, and no line above it starts with `E:`. If it asks for a password, it is the one from chapter 2.
- **If not:** A line starting with `E:` or `Err:` that names a web address means the Pi has no internet: check your router, and type the command again.

### Step 3.4 · Copy the project onto the Pi

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        git clone --depth 1 https://github.com/TylerGauntlett/magic-slot ~/magic-slot

- **Check:** The `$` line comes back, and no line above it starts with `fatal:`.
- **If not:** If it says the folder already exists and is not empty, the copy is already there: go on to step 3.5. If it says the address could not be resolved or reached, the Pi has no internet: check your router, and type the command again. The copy is the project's newest state: the first numbered release is made when the whole design has passed its checks, and this command then names it.

### Step 3.5 · Run the install

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Warning:** Leave both plugs in and the command window open until it has finished. If it is cut short all the same, nothing is lost: run it again.
- **Do:** In the login to the Pi, type this command, without `sudo` in front:

        ~/magic-slot/release/firmware/install.sh

- **Check:** Near the end a line starts with `install: done.`, and further up one starts with `install: board: /dev/serial/by-id/usb-Klipper_`. No line has `WARNING`, `FAIL` or `NOT DONE` in it. `OPEN`: how long it takes on a real Pi → B-002
- **If not:** Find the line in the table "If setup stops" at the end of this guide, and do what it says there. Running the install again never does harm.

### Step 3.6 · Run the service's install

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Warning:** The first time, nothing moves in this step. If you come back to it after step 4.12, close every cover and keep your hands out: the machine may move at its end.
- **Do:** In the login to the Pi, type this command, without `sudo` in front:

        ~/magic-slot/release/software/install.sh

- **Check:** The last line starts with `install: done: the service waits, and no motor turns`. No line has `WARNING`, `FAIL` or `NOT SWITCHED ON` in it. Nothing moves. After step 4.12 the last line starts with `install: done: http://` instead.
- **If not:** If a line says `WARNING: /dev/i2c-1 is not there yet`, the Pi needs one restart: type the command below, and wait five minutes. Log in again as in step 3.2 and run this step's command once more: that line is gone. For any other line, look in the table "If the service's install stops" at the end of this guide. Running this install again never does harm.

        sudo reboot

**Chapter check.** The last run of the first install printed a line starting with `install: done.`, the last run of the
second one a line starting with `install: done: the service waits`, and neither printed a line with `WARNING`, `FAIL`,
`NOT DONE` or `NOT SWITCHED ON` in it. Nothing has moved.

## 4. Check the firmware, the switches and the motors
<!-- source: release/firmware/README.md step 5; release/firmware/install.sh (its last line builds the expected version from versions.env the same way as step 4.1); human/bench/B-002-pick-rig.md step L (the two questions to Moonraker); https://www.klipper3d.org/Status_Reference.html (mcu_version, state), read 2026-12-23 -->

First the firmware (steps 4.1 to 4.6), then every switch and every motor (steps 4.7 to 4.12), before anything moves by itself.

The firmware has two halves, one on the control board (chapter 1) and one on the Pi (chapter 3). They must be the same
version. The first four steps read the version they should have, and then ask both halves. If both are right, go on to step 4.7. Keep the login from step 3.2
open.

### Step 4.1 · Read the version this release needs

- **Tools:** the login to the Pi, pen and paper
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command, and write down what it prints:

        . ~/magic-slot/release/firmware/versions.env; echo "$KLIPPER_REF-0-g${KLIPPER_COMMIT:0:7}"

- **Check:** It prints one line that starts with `v` and has `-0-g` in it. This is the version both halves must show.
- **If not:** If it says there is no such file, the project is not on the Pi: do step 3.4.

### Step 4.2 · Ask whether the Pi and the board are talking

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        curl -s http://127.0.0.1:7125/printer/info | grep -o '"state":[^,}]*'

- **Check:** It prints `"state": "ready"`, with or without the space.
- **If not:** If it prints `startup` or nothing, wait a minute and type it again. If it prints `error` or `shutdown`, or still nothing, type the command below: the text after `state_message` says what is wrong. If that text says the board cannot be reached, check the 24 V plug and the USB cable (S-059), and do step 3.5 again. If it speaks of an older version of the firmware on the MCU, which is the control board, do steps 4.5 and 4.6. It also says to recompile; you never do that, because `firmware.bin` is ready-made.

        curl -s http://127.0.0.1:7125/printer/info

### Step 4.3 · Read the version of the Pi's half

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        curl -s http://127.0.0.1:7125/printer/info | grep -o '"software_version":[^,}]*'

- **Check:** The version it prints is the one you wrote down in step 4.1, letter for letter.
- **If not:** The Pi's half is not the one this release installs: do step 3.5 again, and then this step.

### Step 4.4 · Read the version of the control board's half

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        curl -s 'http://127.0.0.1:7125/printer/objects/query?mcu' | grep -o '"mcu_version":[^,}]*'

- **Check:** The version it prints is the one you wrote down in step 4.1, letter for letter.
- **If not:** If it prints another version, do steps 4.5 and 4.6. If it prints nothing, the board is not being heard: go back to step 4.2.

### If the board's version is wrong

The board did not take its file, or took a `firmware.bin` from another release. It must be given the file again, by a
microSD card. The Pi's own card now holds the Pi's system, so use **another** microSD card if you can.

### Step 4.5 · Switch the Pi off

- **Tools:** the login to the Pi, a clock or a phone
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command, and wait one full minute after it:

        sudo poweroff

- **Check:** The login closes by itself, and `ssh` no longer reaches the Pi.
- **If not:** If it asks for a password, it is the one from chapter 2.

### Step 4.6 · Pull both plugs

- **Tools:** none
- **Picture:** none needed
- **Do:** Unplug the Pi's USB-C supply and the 24 V adapter from the wall.
- **Check:** Nothing in the machine hums or lights up.
- **If not:** Look for a plug still in the wall: the machine has two.

Now give the board its file again, and check once more:

- **With another microSD card:** download `firmware.bin` again, do chapter 1 with that card, and leave the Pi's own card
  in the Pi. If you have done step 4.12 before, close every cover and keep your hands out, because then **the machine moves by
  itself once the Pi has started**. Do steps 3.1, 2.5, 2.6, 3.2 and 3.5, in this order, so that the board has
  power before the Pi looks for it. Then come back to step 4.1.
- **With only the Pi's card:** download `firmware.bin` again, take the card out of the Pi, and do chapters 1 to 3
  again in full, because step 1.1 erases the card. Then come back to step 4.1.

If the board's version is still wrong after that, `OPEN`: what to look at next → `fw` (after the first build)

> OPEN: the app has a layout for the machine's own screen, but nothing opens it there when the Pi starts, so the screen does not show the app yet; use a phone or laptop wherever this guide offers the machine's own screen → `app` (proposed in finding T-0429)

### Check the switches and the motors
<!-- source: release/firmware/check-motors.py (the words it prints; held to these steps by lanes/docs/test_check_guides.py), machine.cfg CHECK_MOTOR and ICD-03 section 1 "The setup check's command"; ICD-01 sections 4 to 6 (where each switch stands, the well); ICD-02 section 8 (the labels); the assembly guide's chapters 20 and 21 (lids, back covers, the cart slid into the lift tower) -->

The machine finds its place by driving each part toward a switch until it clicks. If a motor turned the wrong way, or a switch
did not answer, that part would run into its stop instead. No machine can tell this about itself, so you look once, before it
drives on its own. The mast is the upright post that rides on the cart. "Toward you" and "away from you" are said for someone
standing **behind** the machine.

Each command below ends with a line that starts with `PASSED` or with `NOT PASSED`. After `NOT PASSED` the text says what to do,
and the same command may be typed again as often as you like. Before you pull or plug any motor or switch cable, **pull the
24 V plug**.

### Step 4.7 · Take off the lift tower's lid and the first two back covers

- **Tools:** none
- **Picture:** none needed
- **Do:** Behind the machine, take off the first two back covers and the lift tower's lid.
- **Check:** From behind you can reach the mast and the coupler at its foot, and the mast slides by hand along the wall behind the first two bins.
- **If not:** If the mast does not slide, look for a wire in its way. If it slides only with a jerk, a motor is still holding it: the command of step 4.8 lets it go. If the beam rests on a bin, turn the coupler until it is clear above them.

### Step 4.8 · Press each switch once by hand

- **Tools:** the login to the Pi, where you can read it from behind the machine
- **Picture:** none needed
- **Warning:** Move everything gently, and stop at the click: behind the track's switch stand thin legs that break. Turn the lift only inside the lift tower.
- **Do:** In the login to the Pi, type this command, and do with your hands what each line asks:

        ~/magic-slot/release/firmware/check-motors.py switches

- **Check:** Each of the four switches shows `PRESSED` and then `LET GO`, and the last line is `PASSED: switches`.
- **If not:** A switch that shows nothing for three minutes ends the check, and the text names its wire and its socket on the control board. If another switch answers in its place, their two plugs are swapped. A switch that reads pressed all the time has a broken wire or a plug that is out. Put it right, and type the command again.

### Step 4.9 · Run the cart 5 mm by its motor

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Way round:** First slide the mast behind the middle of the first bins, with the lift as step 4.8 left it.
- **Warning:** The cart moves when you press Enter. Keep your hands out until it has stopped.
- **Do:** In the login to the Pi, type this command, press Enter when it asks, and watch the mast:

        ~/magic-slot/release/firmware/check-motors.py track

- **Check:** The mast moves slowly by 5 mm toward the end cap. You type `1`, and the last line is `PASSED: track`.
- **If not:** If it moves toward the lift tower, type `2`: the Pi turns that motor's direction round by itself, and you do this step once more to see it. If nothing or another part moves, type `3` or `4` and do what the text says: cable `W03 XM` belongs in socket XM.

### Step 4.10 · Run the pick head 5 mm by its motor

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Way round:** First slide the pick head about 20 mm away from you along its beam. The mast stays where step 4.9 left it.
- **Warning:** The pick head moves when you press Enter. Keep your hands out until it has stopped.
- **Do:** In the login to the Pi, type this command, press Enter when it asks, and watch the pick head:

        ~/magic-slot/release/firmware/check-motors.py reach

- **Check:** The pick head moves slowly by 5 mm away from you. You type `1`, and the last line is `PASSED: reach`.
- **If not:** If it moves toward you, type `2`, and do this step once more. If nothing or another part moves, type `3` or `4` and do what the text says: cable `W05 YM` belongs in socket YM.

### Step 4.11 · Run the lift 5 mm by its motor

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Way round:** First slide the mast into the lift tower until its switch clicks. Turn the coupler two full turns, so that the lift goes down.
- **Warning:** Leave the mast in the lift tower: anywhere else the beam would press on the bins. Keep your hands out until the lift has stopped.
- **Do:** In the login to the Pi, type this command, press Enter when it asks, and watch the lift:

        ~/magic-slot/release/firmware/check-motors.py lift

- **Check:** The lift goes down slowly by 5 mm and stands still for two seconds. You type `1`, and the last line is `PASSED: lift`.
- **If not:** If it goes up, type `2`, and do this step once more. If nothing or another part moves, type `3` or `4` and do what the text says: cable `W04 ZAM` belongs in socket ZAM.

### Step 4.12 · Close the machine and start the service

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Way round:** First put the lift tower's lid and both back covers on again, and push the three trays in. Leave the mast and the lift where they are.
- **Warning:** From this step on the machine moves by itself. Keep hands, hair and tools out. Stand where you can reach the 24 V plug, and pull it at once if anything hits, grinds or keeps humming against a stop.
- **Do:** In the login to the Pi, type this command, and press Enter when it asks:

        ~/magic-slot/release/firmware/check-motors.py start

- **Check:** The last line starts with `The Card Catalog service is running`. The retriever finds its home, runs along the wall and back, and stands still in the lift tower.
- **If not:** If the text says that a cover is open, press down each lid and each back cover, and the end cap. If it names a part that has not passed, do that part's step again. If it says that the service is not installed, do step 3.6. If the line is right and nothing moves, a cover is open or the machine has stopped itself: step 5.2 shows which.

If you change any motor's or switch's wiring later, do steps 4.7 to 4.12 again: the first command stops the service, and it
stays off until the last one.

**Chapter check.** Step 4.2 printed `ready`, and steps 4.3 and 4.4 both printed the version from step 4.1: the board has taken its
firmware, and the check left open in chapter 1 is done. Steps 4.8 to 4.11 each ended with `PASSED`, and the retriever stands
still in the lift tower.

## 5. Open the app
<!-- source: lanes/app/RECORD.md decision 1 (web app served by the Pi on the home network, no install, no account); software/app/web/app.js (the words on the screen); release/software/README.md ("The address", "If it does not answer"); software/service/STATE_MACHINE.md section 12 (a cover off at the start) -->

The app is a web page that the machine itself serves. On a phone or laptop in the same home network, its address is the machine's
name or its number:

- `http://card-catalog.local`, the name from chapter 2, with or without `.local`. If you chose another name there, use that one.
- The number your router gave the Pi, such as `http://192.168.1.20`. Your router's page lists it beside the name.

Type nothing after it. If the page says "Open the app at the machine's own address", the name you typed is not one of the
machine's: use its number. A router that calls the Pi `card-catalog-2` does that when two devices have the same name.

### Step 5.1 · Open the machine's address in a browser

- **Tools:** a phone or laptop on the same home network as the Pi
- **Picture:** none needed
- **Do:** In the browser's address bar, type `http://card-catalog.local` in full, with `http://` in front, and open it.
- **Check:** A page headed **Card Catalog** opens, with **Home**, **Add**, **Search**, **Retrieve** and **More** along one edge.
- **If not:** If the browser cannot find the name, use the Pi's number: the command below, typed in the login to the Pi, prints it. Take the first one, which has three dots in it, and open it with `http://` in front. If the browser finds the machine but it does not answer, look that the address starts with `http://` and not `https://`, and that the phone uses your home Wi-Fi and not its mobile data. If it still does not answer, look in the table "If setup stops" for "The app does not open".

        hostname -I

### Step 5.2 · Read the machine's state on Home

- **Tools:** a phone or laptop with the app open
- **Picture:** none needed
- **Do:** On **Home**, read the word at the top right, beside the page's name.
- **Check:** It says **Idle**. Below, the app may already ask for the camera to be calibrated: leave that for chapter 7, where the wall comes first.
- **If not:** **Starting** means that the machine is finding its home and counting its columns, or waits for a cover: if it stays, close every lid and back cover and the end cap, hands clear, because it moves as soon as the last one is closed. **Tray out**: push in the tray the app names. **Stopped**: tap the message under the page's name and read why. Put that right, take your hands out and press **I've looked: try again**; the machine moves again. **No answer**: look in the table "If setup stops" for "The app does not open".

> OPEN: a QR code on the machine's own screen, to open the app on a phone without typing the address, is not built → `app` (proposed in finding T-0429)

**Chapter check.** The app is open on your phone or laptop, and Home says **Idle**.

## 6. Check the card data
<!-- source: lanes/vision/findings/T-0108.md (Impacts → docs: no user step on a Pi with internet); release/firmware/install.sh section 6 (only the pinned release's files are taken; a file in incoming/ with another checksum is left and named; the NOT DONE line names the release page); docs/interfaces/ICD-06-vision.md section 5; lanes/fw/findings/T-0256.md; lanes/vision/findings/T-0209.md (the release page); release/firmware/README.md step 4 (index in ~/card-catalog/index/, previous kept, exit 3, incoming/) -->

The machine names a card by comparing its picture with the **card data**: a file that describes every English
printing, built by the project and published on the project's release page. The install in chapter 3 downloads it,
checks it and puts it on the Pi, so on a Pi with internet there is nothing to do here but look. The card data that
was there before an update is kept, one step back.

### Step 6.1 · Find the card data's date on the More screen

- **Tools:** a phone or laptop with the app open
- **Picture:** none needed
- **Do:** In the app, open **More**, and read the **Card data** line under **This machine**.
- **Check:** The line gives a number of printings and a date.
- **If not:** If it says **none**, the install could not download the card data: it ended with `NOT DONE` lines. If the Pi is online now, do steps 3.5 and 6.5. Otherwise go on with step 6.2.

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

- **Check:** It prints a line starting `install: index: installed`, and it ends with no `NOT DONE` line. The app shows the card data only after step 6.5.
- **If not:** A file whose checksum is not the one the install expects is not taken, whatever its name: a line says the `incoming` folder holds files this run did not use and names them, and the card data's `NOT DONE` line comes again. Download both files again in step 6.2, from the release that line names.

### Step 6.5 · Start the service again to load the card data

- **Tools:** a keyboard and screen on the Pi, or an `ssh` login to it
- **Picture:** none needed
- **Warning:** The machine moves by itself after this command, as at every start. Close every cover and keep your hands out first.
- **Do:** In the login to the Pi, type this command:

        sudo systemctl restart card-catalog

- **Check:** The retriever runs along the wall and back, and step 6.1's line now gives a number of printings and a date.
- **If not:** If the line still says **none**, do step 6.4 again and read its last lines: one of them says what is missing.

**Chapter check.** Until the card data is on the Pi, the machine cannot name any card. With it, the **More** screen
gives its number of printings and its date.

## 7. Calibrate
<!-- source: docs/interfaces/ICD-03-motion.md section 6 (everything found by touch, pockets empty, nothing held; verify, restore, one bin again); lanes/fw/findings/T-0098.md (Impacts → docs); lanes/vision/findings/T-0108.md (an empty-station photo at calibration); lanes/app/findings/T-0076.md (Calibrate on the setup screen, cover-on check first); lanes/app/findings/T-0295.md and docs/interfaces/ICD-04-service-api.md section 2.1 ("Calibrate the camera"); lanes/app/findings/T-0323.md (after a new cup) -->

The machine never works from the drawings. It finds the centre of every pocket, the top of every bin and the floor
of every empty pocket by touching them with the cup on its pick head, and keeps what it found. It does this by
itself, with every cover on and every pocket and tray empty. You start it and wait.

After that comes a second, shorter calibration, for the camera, which needs a few cards. Until it is done the machine
cannot read cards, so none can be added.

**When to calibrate again.** After the first build; after a bin was taken off or a column re-stacked; after the
suction cup was changed; after the catalog was put back from a backup; and when the machine asks for it. The machine checks one pocket a bin by itself when a bin gives trouble, and calibrates that bin
again if the check fails. Adding a column calibrates the new column by itself.

**When to calibrate the camera again.** When the app asks, which it may do after any full calibration. Also **without
being asked** after you reprint or move the bin the camera looks through, the pick head or the camera: the machine
cannot notice that by itself.

### Step 7.1 · Empty the three trays and push them in

- **Tools:** none
- **Picture:** none needed
- **Do:** Empty each of the three trays, pulling it out by the lip along the top of its face, and leave it pushed fully in.
- **Check:** Each tray is back flush with the bin front, and the app's **Home** shows all three trays shut.
- **If not:** If a tray shows as **out**, pull it out and push it in again until the magnet holds it.

### Step 7.2 · Start the wall's calibration from the Calibrate screen

- **Tools:** a phone or laptop with the app open, or the machine's own screen
- **Picture:** none needed
- **Warning:** From here the machine moves by itself until it has finished. Keep every cover on and hands out until then.
- **Do:** In the app, open **More** › **Calibrate**, and tap **Calibrate the whole wall**.
- **Check:** **Home** shows **Calibrating**, and the retriever starts to move.
- **If not:** If the app says a cover is open, check that every lid and back cover is down, the end cap is on, and every column is pushed up against the one before. If the button names a tray instead, push that tray in. Do not start with the camera: until the wall is calibrated the machine moves no card, and refuses.

### Step 7.3 · Wait for the calibration to finish

- **Tools:** none
- **Picture:** none needed
- **Do:** Leave the machine alone until **Home** no longer shows **Calibrating**.
- **Check:** The word at the top right is **Idle**, and Home's last line says `Last: calibrating · finished` and the time. `OPEN`: how long it takes on a real machine; the screen shows the time it expects → B-002
- **If not:** If the line says `did not finish`, open **More** › **What it has done** and read why. If it names a pocket, that pocket's bin is not seated square or the sloped mouth of that pocket is damaged: look at it with that column's lid off. `OPEN`: how the reader re-seats a bin, and whether calibration then restarts whole or for that bin → `app`

### Step 7.4 · Pull out the feed tray

- **Tools:** none
- **Picture:** none needed
- **Do:** At the left of the three trays, pull the feed tray out by the lip along the top of its face.
- **Check:** The tray slides out toward you, and **Home** shows the feed tray as **out**.
- **If not:** If it does not come, pull straight toward you by the lip: a magnet holds it shut, and nothing else does.

### Step 7.5 · Lay five or more different cards face down on the feed tray

- **Tools:** none
- **Picture:** none needed
- **Do:** Lay five or more different cards, out of their sleeves, face down and square in the tray.
- **Check:** You see only the backs, the stack lies flat, and no two of the cards are the same.
- **If not:** Swap any card that is there twice for another one. Any cards will do; the machine does not file them now.

### Step 7.6 · Push the feed tray back in

- **Tools:** none
- **Picture:** none needed
- **Do:** Push the feed tray straight in until its magnet pulls it shut.
- **Check:** **Home** shows all three trays shut, and the retrieved tray, the middle one, is still empty from step 7.1.
- **If not:** If the retrieved tray holds cards, take them out: the machine refuses to start until it is empty.

### Step 7.7 · Start the camera's calibration

- **Tools:** a phone or laptop with the app open, or the machine's own screen
- **Picture:** none needed
- **Warning:** The machine moves by itself again. Keep every cover on and hands out until it says it has finished.
- **Do:** In the app, open **More** › **Calibrate**, and tap **Calibrate the camera**.
- **Check:** **Home** shows **Calibrating**, and the retriever starts to move.
- **If not:** The app says what is in the way: a tray open, a cover off, cards on the retrieved tray, or a question waiting under **Needs attention**. Put that right and tap the button again.

### Step 7.8 · Wait for the camera's calibration to finish

- **Tools:** none
- **Picture:** none needed
- **Do:** Leave the machine alone while it photographs the empty photo station and five cards, one after another.
- **Check:** Home's last line says `Last: calibrating · finished` and the time, and five cards lie on the retrieved tray.
- **If not:** If the line says `did not finish`, **More** › **What it has done** says why, for example that the feed tray ran out. Do steps 7.4 to 7.7 again, with the cards from the retrieved tray put back on the feed tray.

### Step 7.9 · Take the cards out of the retrieved tray

- **Tools:** none
- **Picture:** none needed
- **Do:** Empty the retrieved tray, the middle one of the three, pulling it out by its lip, and leave it pushed fully in.
- **Check:** The retrieved tray is empty and shut. The cards are not in the catalog; add them in chapter 8 if you want them filed.
- **If not:** If fewer than five cards are there, look at the feed tray and **Needs attention** before you go on.

**Chapter check.** Home says the machine is idle, no item waits under **Needs attention**, and the app no longer asks
for the camera to be calibrated.

## 8. File your first cards
<!-- source: release/MANIFEST.md row "Setup guide" (followed once on real hardware); hands over to USER_MANUAL.md -->

> OPEN: a short first filing (a few cards, then a search and a retrieval) that proves the setup, is not written; the app's Add, Search and Retrieve screens are built → `docs` (proposed in finding T-0429)

## If setup stops
<!-- source: STYLE.md ("If not" on every step); release/firmware/README.md step 4 ("If it stops for the network") -->

| What you see | What it means | What to do |
| --- | --- | --- |
| The install stops before installing anything and says there is `no network`: `github.com` or `pypi.org` cannot be reached (exit status 2) | The Pi has no internet; nothing was changed | Connect the Pi to the internet, by an Ethernet cable to your router if the Wi-Fi does not work, and do step 3.5 again |
| The install ends with `NOT DONE: …` lines (exit status 3) | Everything is installed except the card data or the guide pages | Run it again once the Pi is online, and do step 6.5 if the service is already installed; or do steps 6.2 to 6.5 |
| The install says `~/card-catalog/incoming` holds files it did not use, and the card data's `NOT DONE` line comes again | A file copied in is not the one the install expects: another release, or damaged in the copy | Steps 6.2 to 6.5 again, from the release the `NOT DONE` line names |
| The install prints `WARNING: no board found` | The control board is off or not connected, or it has not taken its firmware | Check that the 24 V plug is in and the USB cable (S-059) is pushed home at both ends, and do step 3.5 again. If the line comes again, do steps 4.5 and 4.6 and what follows them |
| The install stops with `FAIL: this release is made for Raspberry Pi OS Lite (64-bit) on Debian 13 trixie; this is …` | The card holds another generation of Raspberry Pi OS, or a 32-bit one; nothing was changed | Write the card again from step 2.1. If Imager's **Raspberry Pi OS Lite (64-bit)** is newer than Debian 13, choose **Raspberry Pi OS (Legacy) Lite (64-bit)** if that one is Debian 13. If neither is, this release of the project is too old for a new card: use a newer release |
| The install ends with a line that has `FAIL:` in it | It stopped there; the line says why | Do what the line says, and step 3.5 again |
| The install ends with neither a `done.` line nor a `FAIL:` line, or the connection to the Pi is lost | It was cut short; what it had finished is kept | Steps 3.2 and 3.5 again: running it again does no harm |
| Step 4.2 does not say `ready` | The Pi's half of the firmware is not talking to the board | The **If not** line of step 4.2 |
| The app does not open, or says "Can't reach the machine's software" | The service is not running, or your phone does not reach the Pi | Log in as in step 3.2. If that fails too, the Pi is off or not on your network. If it works, type `systemctl status card-catalog`: with `active (running)` in it, the service runs and the address is wrong, so use the Pi's number (step 5.1). If `condition` stands in it, the motors have not been checked, or are being checked again: do steps 4.7 to 4.12. Otherwise do step 3.6 again, keeping clear of the machine. After five failed starts in half an hour `[derived: release/software/card-catalog.service]` the service stays off until then, or until the Pi is restarted; `journalctl -u card-catalog` prints what it said |
| The app says that the machine stopped itself | Something kept it from finding its home, counting its columns or reaching the board; the app's message says which | The **If not** line of step 5.2. If the message speaks of the controller, check the 24 V plug and the USB cable (S-059), and do step 4.2 |
| The Pi and the board report different versions, or the message says the board runs an older firmware | The board did not take the firmware, or took one from another release | Steps 4.5 and 4.6 and what follows them |

### If the service's install stops
<!-- source: release/software/install.sh, every line on which it stops (FAIL) or warns; lanes/docs/test_check_guides.py fails when this table lacks one or quotes one it does not print -->

These are the lines of step 3.6. `…` stands for a name, a number or a folder that differs from one Pi to another. "Step 3.6
again" always means: covers closed and hands out, because the machine may move at its end.

| The line has in it | What it means | What to do |
| --- | --- | --- |
| `FAIL: run this as the Pi's normal user, not root` | You typed `sudo` in front, or logged in as root | Step 3.6 again, as the user from chapter 2, without `sudo` |
| `FAIL: sudo is needed` | The Pi's system is not the one from chapter 2 | Write the card again from step 2.1 |
| `FAIL: … is missing: run this from a full copy of the repository` | The project's copy on the Pi is not whole | Type `rm -rf ~/magic-slot`, and do steps 3.4 and 3.6 again |
| `FAIL: this release is made for Raspberry Pi OS Lite (64-bit) on Debian 13 trixie; this is …` | The card holds another generation of the system | The same row of the table above |
| `FAIL: … belongs to …, not to …: run this as the user who ran release/firmware/install.sh` | Step 3.5 was done as another user | Log in as that user, the first name in the line, and do step 3.6 again |
| `FAIL: the home folder's name '…' has a character this script will not write into a unit` | The user's name has an unusual character in it | Write the card again from step 2.1, with a user name of small letters |
| `FAIL: the packages could not be installed` | The Pi has no internet, or a download failed | Connect the Pi to the internet, and do step 3.6 again |
| `FAIL: I2C could not be switched on` | The connection to the vacuum sensor (I2C) is still off | Type `sudo raspi-config`, choose **Interface Options**, **I2C**, and switch it on. Do step 3.6 again |
| `FAIL: the program does not load with this Pi's libraries` | A library is damaged or has the wrong version. A service that was there before is left as it was | Type `sudo apt-get update && sudo apt-get -y full-upgrade`, and do step 3.6 again. If the line comes again, this release does not fit the Pi's system: use a newer release |
| `FAIL: a step stopped with status …` | Something unforeseen; the lines above it say what | Put that right if you can, a full card for example, and do step 3.6 again |
| `WARNING: this is not Raspberry Pi OS` | The Pi's system is not the one from chapter 2: the camera and the trays cannot be read | Write the card again from step 2.1 |
| `WARNING: /dev/i2c-1 is not there yet` | The vacuum sensor's connection was switched on only now, and is there after a restart | The **If not** line of step 3.6. If it comes again after the restart, do as for `I2C could not be switched on` |
| `WARNING: systemd is not running here` | This is not a Pi that was started in the ordinary way | Write the card again from step 2.1 |
| `WARNING: no card data in …` | Step 3.5 ended with `NOT DONE`. The service runs, but cannot name cards | Chapter 6, from step 6.1 |
| `WARNING: Moonraker is not installed` | Step 3.5 was not done, or did not finish: the service has no machine to drive | Do step 3.5, and restart the Pi with `sudo reboot`, hands out of the machine |
| `NOT SWITCHED ON: this release's program cannot run the real machine yet` | The release is not finished: the lines after it name what is missing | Use a newer release |

> OPEN: the rest of these two tables, once the steps have been followed on hardware → `docs` (after the first build)
