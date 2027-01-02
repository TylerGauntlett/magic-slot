# Setup guide

Status: Draft (T-0021, T-0207, 2026-12-11; corrected by T-0267, 2026-12-13; chapters 2 to 4 and the camera steps by T-0162, 2026-12-23; the address by T-0301, 2026-12-24; the service's install, chapter 5 and the app's words by T-0429, 2026-12-25; the board's firmware and the Pi's card moved to the assembly guide by T-0461, 2026-12-26; read cold and corrected by T-0355, 2026-12-26; the first build's readings by T-0510, 2026-12-29; where its pages are by T-0550, 2026-12-31). Chapters 1 to 7 are written from the design; nothing has been followed on hardware. Chapter 8 is not written. Steps follow `STYLE.md` and pass `python3 lanes/docs/check_guides.py`. Starts where `ASSEMBLY.md` ends: a closed machine whose control board has its firmware and whose Pi has started once.

## Before you start
<!-- source: STYLE.md; release/MANIFEST.md "How the pieces combine" steps 4-5; release/firmware/README.md -->

This guide takes you from a closed, newly built machine to a calibrated machine that has filed
its first cards.

**Directions.** *Front* is the side the trays slide out of. *Left* is the lift tower's end. *Top* is the lid. You
stand at the front.

**Order.** The control board got its firmware, and the Pi its card, in the assembly guide, while the bases were open. Chapter 1
lists what must be done before a bin stands over them.

**Power.** The machine has two plugs and no power switch. The 24 V plug goes into the jack at the left end of the
lift tower and powers the control board, the motors, the pump, the valve and the lights. The Pi has its own USB-C
supply. Pulling the 24 V plug stops every motor, the pump, the valve and the lights at once; the Pi keeps running.
During setup the Pi is switched on in chapter 2 and the control board in chapter 3, before the install, which looks
for the board. The motors turn for the first time in steps 4.9 to 4.11, one at a time and by 5 mm each. "What moves by itself" in chapter 3 says what to expect from then on.

**Commands.** Steps in chapters 3 to 6 have commands to type. Type or copy each one exactly, then press Enter. A command
has finished when the line that ends in `$` comes back.

**Readings for the first build.** Nobody has built this machine yet. Bench page B-007 has the readings that only the first one can give, numbered
2.1, 2.2 and so on: they are the steps of that page, not of this guide. A line that starts **First build:** gives their numbers where they
are due. They need the assembly guide's tools as well.
Some come before the machine first moves by itself, and B-007 says "stop" where a missed mark must be put right first.

**The first build needs the whole repository**, not only the guides: `https://github.com/TylerGauntlett/magic-slot`, free and without an account. B-007 is a
file in its folder `human/bench/`. Write what you read into that page, in its record table and under **Results**.

### What you need
<!-- source: gathered from the steps below; release/bom/bom.csv rows S-028, S-029, S-018; release/firmware/README.md -->

| Item | For | From |
| --- | --- | --- |
| The Pi's USB-C supply (S-029) and the 24 V adapter (S-018) with its mains cord (S-032) | Power | `release/bom/bom.csv` |
| The USB cable from the Pi (S-001) to the control board (S-017), already in the machine (S-059) | Chapter 3 | Fitted, proved and taped in the assembly guide |
| A computer with a command window: Terminal on a Mac or Linux, PowerShell on Windows. In chapter 4 you read it from behind the machine, so a laptop is best | Typing commands to the Pi | You |
| Pen and paper, and a clock or a phone | Step 4.1; the waits | You |
| The user name and the password you gave the Pi in Raspberry Pi Imager | Chapters 3 to 6 | You wrote them down in the assembly guide |
| Your home Wi-Fi, with internet through it | Chapters 2 and 3 | You |
| Five or more different cards, out of their sleeves | Chapter 7, the camera | You |
| A phone or laptop on the same home network as the Pi | Chapters 5 to 7 | You |
| Only if a card has to be written again: a microSD card reader and Raspberry Pi Imager; for the control board also a second microSD card, a 1.5 mm hex key, the assembly prop (P-011) and polyimide tape (S-085) | After step 4.6; near the end of this guide | You; the assembly guide used the same |

## 1. What is done already
<!-- source: ASSEMBLY.md chapters 9 and 10; lanes/elec/findings/T-0300.md and ICD-02 section 7 (what is reached with the machine closed) -->

Three things were done on the open bases, and this guide builds on them:

| Done | Where | What showed it |
| --- | --- | --- |
| The control board (S-017) has its firmware | Assembly guide, chapter 9 | The name that starts with `usb-Klipper_`, at the end of chapter 10 of the assembly guide |
| The Pi (S-001) has its card, its user name and your Wi-Fi | Assembly guide, chapter 10 | You logged in to it |
| The USB cable between them (S-059) carries data, and both its plugs are taped | Assembly guide, chapter 10 | The same name; neither plug moves |

**If one of them is not done, do it before you go on.** With the machine closed, no hand reaches the control board, its card slot or
either end of that cable: the second bin column has to be opened first (chapters 19 to 21 of the user manual). The Pi's card can still be changed: see "If the Pi's card has to be written
again" near the end of this guide.

## 2. Switch the Pi on
<!-- source: ASSEMBLY.md chapter 10 (the first start); https://www.raspberrypi.com/documentation/setup/ (five minutes to start), read 2026-12-23; lanes/elec/findings/T-0300.md, "Wording for the docs lane" (the lights) -->

The Pi is the machine's computer. Its power supply is separate from the 24 V adapter, and its cord leaves the machine beside the 24 V jack.

**First build:** before step 2.1, take readings 2.1 and 2.2 of B-007, about an hour: open column 2 once and close it, and try every place a
person is sent to. Nothing is plugged in yet. Two rows of reading 2.2 wait until the Pi runs, after step 2.2.

### Step 2.1 · Plug in the Pi's USB-C supply

- **Tools:** none
- **Picture:** none needed
- **Do:** Plug the Pi's USB-C supply (S-029), whose cord leaves the machine beside the 24 V jack, into the wall.
- **Check:** Nothing in the machine moves: this plug powers only the Pi and its screen. Whatever the screen shows or does not show is fine for now.
- **If not:** If anything smells hot, unplug the supply at once. You cannot see the Pi's lights from outside. To look at them, lift off the lift tower's lid and hold a phone a hand's length down in the tower, its camera to the right: a red light means the Pi has power, a flickering green one that it reads its card.

### Step 2.2 · Wait up to five minutes while the Pi starts

- **Tools:** a clock or a phone
- **Picture:** none needed
- **Do:** Leave the Pi alone for five full minutes by the clock.
- **Check:** Five minutes have passed, the longest its maker gives a Pi to start `[verified: https://www.raspberrypi.com/documentation/setup/, 2026-12-23, "If your Raspberry Pi doesn't boot within 5 minutes, check the status LED."]`.
- **If not:** There is nothing to see yet. Step 3.2 shows whether the Pi has started.

**Chapter check.** The Pi has its power. The proof that it started and is on your Wi-Fi is the login in step 3.2.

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

- **When the service starts**: at the end of step 4.12, and every time the Pi starts with the 24 V plug in. Running
  either install again can start it anew too; the install then says `restarting card-catalog` or `card-catalog restarted`. The retriever finds its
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
- **Way round:** The plug into the jack first, the mains cord (S-032) into the wall last.
- **Warning:** Keep hands out of the machine: from here on it has power.
- **Do:** At the left end of the lift tower, plug the 24 V adapter (S-018) into its jack and into the wall.
- **Check:** Nothing moves, and nothing smells hot. The control board now has power. You cannot see its light from outside: step 3.5 shows whether it is on.
- **If not:** If anything moves, smells hot or smokes, pull the 24 V plug at once and do not plug it in again until you have found why. The board alone passed this in the assembly guide, so look first at what was connected after that: the motors, the pump, the valve and the lights.

### Step 3.2 · Open a login to the Pi from your computer

- **Tools:** a computer with a command window, on the same home network as the Pi
- **Picture:** none needed
- **Do:** In the computer's command window, type this command, with your own user name in place of `cards`:

        ssh cards@card-catalog.local

- **Check:** After you type your password, the line ends in `cards@card-catalog:~ $`. The password does not show while you type it.
- **If not:** If it says `Permission denied`, the user name or the password is not the one you gave the Pi in Raspberry Pi Imager: type the command again. If it asks about connecting to a new computer, answer `yes`. If the name is not found or nothing answers, wait five more minutes and try again. If it still fails, check that your computer and the Pi use the same Wi-Fi, and that its name and password have not changed since the assembly guide: a new name or password means writing the card again, as "If the Pi's card has to be written again" near the end of this guide says. If it says the host's identification has changed, because the card was written a second time, type `ssh-keygen -R card-catalog.local` and try again.

### Step 3.3 · Type the command that installs `git`

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        sudo apt-get update && sudo apt-get install -y git

- **Check:** The `$` line comes back, and no line above it starts with `E:`. If it asks for a password, it is the one you log in with.
- **If not:** A line starting with `E:` or `Err:` that names a web address means the Pi has no internet: check your router, and type the command again. If the line says `Could not get lock`, the Pi is updating itself: wait five minutes, and type it again.

### Step 3.4 · Copy the project onto the Pi

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        git clone --depth 1 https://github.com/TylerGauntlett/magic-slot ~/magic-slot

- **Check:** The `$` line comes back, and no line above it starts with `fatal:`.
- **If not:** If it says the folder already exists and is not empty, the copy is already there: go on to step 3.5. If the power or the connection was cut while it copied, type `rm -rf ~/magic-slot` first, and this step's command again. If it says the address could not be resolved or reached, the Pi has no internet: check your router, and type the command again. The copy is the project's newest state: the first numbered release is made when the whole design has passed its checks, and this command then names it.

### Step 3.5 · Run the install

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Warning:** Leave both plugs in and the command window open until it has finished. If it is cut short all the same, nothing is lost: run it again.
- **Do:** In the login to the Pi, type this command, without `sudo` in front:

        ~/magic-slot/release/firmware/install.sh

- **Check:** Near the end a line starts with `install: done.`, and further up one starts with `install: board: /dev/serial/by-id/usb-Klipper_`. No line has `WARNING`, `FAIL` or `NOT DONE` in it. The `done.` line also names what chapter 4 does: do step 3.6 first. `OPEN`: how long it takes on a real Pi → B-002
- **If not:** Find the line in the table "If setup stops" at the end of this guide, and do what it says there. Running the install again never does harm.

### Step 3.6 · Run the service's install

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Warning:** The first time, this downloads about half a gigabyte and takes a while, and nothing moves. If you come back to it after step 4.12, close every cover and keep your hands out: the machine may move at its end.
- **Do:** In the login to the Pi, type this command, without `sudo` in front:

        ~/magic-slot/release/software/install.sh

- **Check:** The last line starts with `install: done: the service waits, and no motor turns`. No line has `WARNING`, `FAIL` or `NOT SWITCHED ON` in it. Nothing moves. The machine's own screen lights up and says **Not set up yet**: the app opens there by itself in step 4.12. After step 4.12 the last line starts with `install: done: http://` instead.
- **If not:** If a line says `no screen found on the Pi's DISPLAY socket`, go on with this guide on a phone; step 5.3 looks at the screen. If a line says `WARNING: /dev/i2c-1 is not there yet`, the Pi needs one restart: type the command below, and wait five minutes. Log in again as in step 3.2 and run this step's command once more: that line is gone. For any other line, look in the table "If the service's install stops" at the end of this guide. Running this install again never does harm.

        sudo reboot

**Chapter check.** The last run of the first install printed a line starting with `install: done.`, the last run of the
second one a line starting with `install: done: the service waits`, and neither printed a line with `WARNING`, `FAIL`,
`NOT DONE` or `NOT SWITCHED ON` in it. Nothing has moved.

## 4. Check the firmware, the switches and the motors
<!-- source: release/firmware/README.md step 5; release/firmware/install.sh (its last line builds the expected version from versions.env the same way as step 4.1); human/bench/B-002-pick-rig.md step L (the two questions to Moonraker); https://www.klipper3d.org/Status_Reference.html (mcu_version, state), read 2026-12-23 -->

First the firmware (steps 4.1 to 4.6), then every switch and every motor (steps 4.7 to 4.12), before anything moves by itself.

The firmware has two halves, one on the control board (from the assembly guide) and one on the Pi (chapter 3). They must be the same
version. The first four steps read the version they should have, and then ask both halves. If both are right, go on to step 4.7. Keep the login from step 3.2
open.

### Step 4.1 · Read the version this release needs

- **Tools:** the login to the Pi, pen and paper
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command, and write down what it prints:

        . ~/magic-slot/release/firmware/versions.env; echo "$KLIPPER_REF-0-g${KLIPPER_COMMIT:0:7}"

- **Check:** It prints one line that starts with `v` and has `-0-g` in it. This is the version both halves must show.
- **If not:** If it says there is no such file, the project is not on the Pi: do step 3.4. If it prints only `-0-g`, the dot and the space at the start of the command were left out: type it again with them.

### Step 4.2 · Ask whether the Pi and the board are talking

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        curl -s http://127.0.0.1:7125/printer/info | grep -o '"state":[^,}]*'

- **Check:** It prints `"state": "ready"`, with or without the space.
- **If not:** If it prints `startup` or nothing, wait two minutes and type it again. **If the 24 V plug has been out** since the Pi was started, the firmware does not come back by itself: with the plug in again, type the first command below, wait a minute, and do this step again. If it still does not print `ready`, type the second command: the text after `state_message`, or after `message`, says what is wrong. If that text says the board cannot be reached (`Unable to connect`, `Lost communication`), check the 24 V plug, type the first command once more and wait two minutes. Only if it still says so has the USB cable come loose: see the row `WARNING: no board found` in "If setup stops". If it says `Klippy Host not connected`, or nothing is printed at all, do step 3.5 again. If it speaks of an older version of the firmware on the MCU, which is the control board, do steps 4.5 and 4.6. It also says to recompile; you never do that, because `firmware.bin` is ready-made.

        sudo systemctl restart klipper

        curl -s http://127.0.0.1:7125/printer/info

### Step 4.3 · Read the version of the Pi's half

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        curl -s http://127.0.0.1:7125/printer/info | grep -o '"software_version":[^,}]*'

- **Check:** The version it prints is the one you wrote down in step 4.1, letter for letter, between the last two quotation marks.
- **If not:** The Pi's half is not the one this release installs: do step 3.5 again, and then this step.

### Step 4.4 · Read the version of the control board's half

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command:

        curl -s 'http://127.0.0.1:7125/printer/objects/query?mcu' | grep -o '"mcu_version":[^,}]*'

- **Check:** The version it prints is the one you wrote down in step 4.1, letter for letter, between the last two quotation marks.
- **If not:** If it prints another version, do steps 4.5 and 4.6. If it prints nothing, the board is not being heard: go back to step 4.2.

### If the board's version is wrong

The board talks to the Pi, so it has a firmware, but one from another release. It must be given the file again, by a microSD card,
and its card slot is under the second bin column, which has to be opened with a hex key.

### Step 4.5 · Switch the Pi off

- **Tools:** the login to the Pi, a clock or a phone
- **Picture:** none needed
- **Do:** In the login to the Pi, type this command, and wait one full minute after it:

        sudo poweroff

- **Check:** The login closes by itself, and `ssh` no longer reaches the Pi.
- **If not:** If it asks for a password, it is the one you log in with.

### Step 4.6 · Pull both plugs

- **Tools:** none
- **Picture:** none needed
- **Do:** Unplug the Pi's USB-C supply and the 24 V adapter from the wall.
- **Check:** Nothing in the machine hums or lights up.
- **If not:** Look for a plug still in the wall: the machine has two.

Now give the board its file again, and check once more:

Open the second bin column as chapters 19 and 20 of the user manual say: it takes a 1.5 mm hex key, and the cards stay in their bins.

With that column open, do chapter 9 of the assembly guide with **another** microSD card and a fresh copy of `firmware.bin` from
the page that chapter names, and leave the Pi's own card in the Pi. Close the column with chapter 21 of the user manual, but stop before its last
two steps, which plug the machine in and wait for it: that is done here. If you have done step 4.12 before, close every cover and keep your hands out, because then
**the machine moves by itself once the Pi has started**. Do steps 3.1, 2.1, 2.2, 3.2 and 3.5, in this order, so that the board has power
before the Pi looks for it. Then come back to step 4.1. If the wall had been calibrated before (chapter 7), do steps 7.1 to 7.3 again at the end: two bins have been
moved.

If the board's version is still wrong after that, `OPEN`: what to look at next → `fw` (after the first build)

### Check the switches and the motors
<!-- source: release/firmware/check-motors.py (the words it prints; held to these steps by lanes/docs/test_check_guides.py), machine.cfg CHECK_MOTOR and ICD-03 section 1 "The setup check's command"; ICD-01 sections 4 to 6 (where each switch stands, the well); ICD-02 section 8 (the labels); the assembly guide's chapters 26 and 27 (lids, back covers, the cart slid into the lift tower) -->

The machine finds its place by driving each part toward a switch until it clicks. If a motor turned the wrong way, or a switch
did not answer, that part would run into its stop instead. No machine can tell this about itself, so you look once, before it
drives on its own. The mast is the upright post that rides on the cart. "Toward you" and "away from you" are said for someone
standing **behind** the machine.

The commands of steps 4.8 to 4.11 end with `PASSED`, or with a line that starts with `NOT PASSED`. After `NOT PASSED` the text says
what to do, and the same command may be typed again as often as you like. Where a command asks what you saw and you are not sure, type
`5`: it moves the part once more. Before you pull or plug any motor or switch cable, **pull the 24 V plug**. When it is back in,
type the command again: it finds the firmware stopped and starts it by itself, which takes up to two minutes. If it asks for a password,
it is the one you log in with.

**The lift tower's lid stays on whenever the mast slides into the tower or out of it.** The lid holds down the thin lever of the lift's
home switch. With the lid off, the lever stands up and catches on the parts beside it. The lid comes off only while the mast stands in the
tower, so that you reach the coupler and the threaded rod above it. Turning either one raises or lowers the lift: turn it a little and
watch which way the arm goes.

### Step 4.7 · Take off the first two back covers

- **Tools:** none
- **Picture:** none needed
- **Do:** Behind the machine, take off the first two back covers, tipping each one's top toward you and lifting it off its foot.
- **Check:** From behind you can reach the mast and the coupler at its foot, and the mast slides by hand along the wall behind the first two bins.
- **If not:** If the mast does not slide, look for a wire in its way. If it slides only with a jerk, a motor is still holding it: the command of step 4.8 lets it go. If the beam rests on a bin, turn the coupler until it is clear above them.

### Step 4.8 · Press each switch once by hand

- **Tools:** the login to the Pi, where you can read it from behind the machine
- **Picture:** none needed
- **Way round:** Keep the lift tower's lid on. Take it off for the fourth switch only, the lift's, once the mast is back in the tower.
- **Warning:** Move everything gently, and stop at the click: behind the track's switch stand thin legs that break. Turn the lift only inside the lift tower.
- **Do:** In the login to the Pi, type this command, and do with your hands what each line asks:

        ~/magic-slot/release/firmware/check-motors.py switches

- **Check:** Each of the four switches shows `PRESSED` and then `LET GO`, and the last line is `PASSED: switches`.
- **If not:** A switch that shows nothing for three minutes ends the check, and the text names its wire and its socket on the control board. If another switch answers in its place, their two plugs are swapped. A switch that reads pressed all the time has a broken wire or a plug that is out. Put it right, and type the command again. `OPEN`: whether a hand reaches the coupler or the rod from above, past the arm → B-007, reading 2.2

### Step 4.9 · Run the cart 5 mm by its motor

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Way round:** First put the lift tower's lid back on. With the lift as step 4.8 left it, slide the mast behind the middle of the first bins. If the lid does not lie flat, the lift stands too high: lower it until the lid does.
- **Warning:** The cart moves when you press Enter. Keep your hands out until it has stopped.
- **Do:** In the login to the Pi, type this command, press Enter when it asks, and watch the mast:

        ~/magic-slot/release/firmware/check-motors.py track

- **Check:** The mast moves slowly by 5 mm toward the end cap. You type `1`, and the last line is `PASSED: track`.
- **If not:** If it moves toward the lift tower, type `2`: the Pi turns that motor's direction round by itself, and you do this step once more to see it. If nothing or another part moves, type `3` or `4` and do what the text says: cable `W03 XM` belongs in socket XM.

**First build:** reading 2.3 of B-007 is taken in this step and in steps 4.10 and 4.11. Write down how each part moved, and each motor for which you typed `2`.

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
- **Way round:** First, with the lift tower's lid on, slide the mast into the tower until its switch clicks. Now take the lid off, and turn the coupler two full turns, so that the lift goes down.
- **Warning:** Leave the mast in the lift tower: anywhere else the beam would press on the bins. Keep your hands out until the lift has stopped.
- **Do:** In the login to the Pi, type this command, press Enter when it asks, and watch the lift:

        ~/magic-slot/release/firmware/check-motors.py lift

- **Check:** The lift goes down slowly by 5 mm and stands still for two seconds. You type `1`, and the last line is `PASSED: lift`.
- **If not:** If it goes up, type `2`, and do this step once more. If nothing or another part moves, type `3` or `4` and do what the text says: cable `W04 ZAM` belongs in socket ZM (the board leaves the A out).

**First build:** take readings 2.4 and 2.5 of B-007 now, **before step 4.12**: whether the machine sees each cover that is raised, and whether the lift finds its switch over the first pocket column. Where one of them says "stop", do not go on to step 4.12.

### Step 4.12 · Close the machine and start the service

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Way round:** First put the lift tower's lid and both back covers on again, and push the three trays in. Leave the mast and the lift where they are.
- **Warning:** From this step on the machine moves by itself. Keep hands, hair and tools out. Stand where you can reach the 24 V plug, and pull it at once if anything hits, grinds or keeps humming against a stop.
- **Do:** In the login to the Pi, type this command, and press Enter when it asks:

        ~/magic-slot/release/firmware/check-motors.py start

- **Check:** The last line starts with `The Card Catalog service is running`. The retriever finds its home, runs along the wall and back, and stands still in the lift tower.
- **If not:** If the text says that a cover is open, press down each lid and each back cover, and the end cap. If it names a part that has not passed, do that part's step again. If it says that the service is not installed, do step 3.6. If it says `the service did not start`, look in the table "If setup stops" for "The app does not open". If the line is right and nothing moves, a cover is open or the machine has stopped itself: step 5.2 shows which.

If you change any motor's or switch's wiring later, do steps 4.7 to 4.12 again: the first command stops the service, and it
stays off until the last one.

**Chapter check.** Step 4.2 printed `ready`, and steps 4.3 and 4.4 both printed the version from step 4.1: the board has taken its
firmware, in the version this release needs. Steps 4.8 to 4.11 each ended with `PASSED`, and the retriever stands
still in the lift tower.

## 5. Open the app
<!-- source: lanes/app/RECORD.md decision 1 (web app served by the Pi on the home network, no install, no account); software/app/web/app.js (the words on the screen); release/software/README.md ("The address", "If it does not answer"); software/service/STATE_MACHINE.md section 12 (a cover off at the start); step 5.3: release/software/screen.py, screen.html, lanes/app/findings/T-0521.md -->

The app is a web page that the machine itself serves. On a phone or laptop in the same home network, its address is the machine's
name or its number:

- `http://card-catalog.local`, the name you gave the Pi, with or without `.local`. If you chose another one, use that one.
- The number your router gave the Pi, such as `http://192.168.1.20`. Your router's page lists it beside the name.

Type nothing after it. If the page says "Open the app at the machine's own address", the name you typed is not one of the
machine's: use its number. If two devices have the same name, the network calls one of them `card-catalog-2`; the machine also
answers at `http://card-catalog-2.local`.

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

**First build:** with **Idle** on Home, take reading 3.1 of B-007 here, before the calibration: whether the user manual alone gets a retriever home that stands half out of the lift tower.

### Step 5.3 · Look at the machine's own screen

- **Tools:** the login to the Pi
- **Picture:** none needed
- **Do:** Touch the screen on the front of the lift tower once.
- **Check:** It shows the same Home as your phone, upright, with **Idle** at the top right and the red button **Stop now** near the bottom. From now on it opens this page by itself whenever the Pi starts, and its light goes off when nobody has touched it for 5 minutes.
- **If not:** The machine works without its screen: use a phone or laptop until it is right. In the login to the Pi, type the command below. If its last line says `no panel on the DISPLAY socket`, the screen's flat cable or its power plug is loose: do steps 4.5 and 4.6, press both ends of each home, and switch on again. If the last line says `shows http://localhost`, `backlight on` or `backlight off`, the page is there and the panel shows nothing: look at the same two plugs. If it says `the browser ended`, type `sudo reboot`, hands out of the machine. `OPEN`: what to do when the picture stands on its head → `docs` (after B-001 step 18)

        journalctl -t card-catalog-screen -n 20

**First build:** take reading 3.7 of B-007 here, before the calibration: the picture, the touch and the light of this screen, and whether it comes up at each of five starts.

> OPEN: a QR code on the machine's own screen, to open the app on a phone without typing the address, is not built → `app` (proposed in finding T-0429)

**Chapter check.** The app is open on your phone or laptop and on the machine's own screen, and Home says **Idle** on both.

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
- **If not:** If the release page shows a newer release named `index-` and a date, leave it: the install takes only the release its line names. Newer card data comes later, with a newer release of the software (user manual, chapter 10).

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
itself, with every cover on and every tray empty. On a new machine the pockets are empty too; later the cards in them stay where
they are. You start it and wait.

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
- **Check:** **Home** shows **Calibrating the wall**, and the retriever starts to move.
- **If not:** If the app says a cover is open, check that every lid and back cover is down, the end cap is on, and every column is pushed up against the one before. If the button names a tray instead, push that tray in. Do not start with the camera: until the wall is calibrated the machine moves no card, and refuses.

**First build:** note the time when you tap the button: reading 3.2 of B-007.

### Step 7.3 · Wait for the calibration to finish

- **Tools:** none
- **Picture:** none needed
- **Do:** Leave the machine alone until **Home** no longer shows **Calibrating the wall**.
- **Check:** The word at the top right is **Idle**, and Home's last line says `Last: calibrating · finished` and the time. Expect about 10 minutes with two columns, 16 with three and 22 with four `[assumed: the speeds of the simulated machine; settled by reading 3.2 of B-007]`
- **If not:** If the line says `did not finish`, open **More** › **What it has done** and read why. If it names a pocket, that pocket's bin is not seated square or the sloped mouth of that pocket is damaged: look at it with that column's lid off. The machine may move by itself when the lid goes back on: have your hands out before you close it. `OPEN`: how the reader re-seats a bin, and whether calibration then restarts whole or for that bin → `app`

**First build:** note the time once more for reading 3.2 of B-007, and take reading 3.3 straight away: what the calibration found.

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
- **If not:** Swap any card that is there twice for another one. Almost any cards will do, but leave out ones with a black text box: the machine cannot see where those end. It does not file the cards now.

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
- **Check:** **Home** shows **Calibrating the camera**, and the retriever starts to move.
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

**First build:** after the chapter check below, take reading 3.8 of B-007: where the camera's lens was sharpest, and whether room light reaches it. Then take reading 3.4: the cart runs fast for about 11 minutes with the pump on.

**Chapter check.** Home says the machine is idle, no item waits under **Needs attention**, and the app no longer asks
for the camera to be calibrated.

## 8. File your first cards
<!-- source: release/MANIFEST.md row "Setup guide" (followed once on real hardware); hands over to USER_MANUAL.md -->

**First build:** with the first cards, take readings 3.5 and 3.6 of B-007, and in the weeks after that 4.1 to 4.4.

> OPEN: a short first filing (a few cards, then a search and a retrieval) that proves the setup, is not written; the app's Add, Search and Retrieve screens are built → `docs` (proposed in finding T-0429)

## If setup stops
<!-- source: STYLE.md ("If not" on every step); release/firmware/README.md step 4 ("If it stops for the network") -->

| What you see | What it means | What to do |
| --- | --- | --- |
| The install stops before installing anything and says there is `no network`: `github.com` or `pypi.org` cannot be reached (exit status 2) | The Pi has no internet; nothing was changed | Check that your router is on and has internet, and do step 3.5 again |
| The install ends with `NOT DONE: …` lines (exit status 3) | Everything is installed except the card data or the guide pages | Run it again once the Pi is online, and do step 6.5 if the service is already installed; or do steps 6.2 to 6.5 |
| The install says `~/card-catalog/incoming` holds files it did not use, and the card data's `NOT DONE` line comes again | A file copied in is not the one the install expects: another release, or damaged in the copy | Steps 6.2 to 6.5 again, from the release the `NOT DONE` line names |
| The install prints `WARNING: no board found` | The control board is off or not connected, or its USB cable has come loose: board and cable worked in the assembly guide | Check that the 24 V plug is in, and do step 3.5 again. If the line comes again, the USB cable (S-059) has come loose. Its end at the board is under the second bin column, which has to be opened with a hex key: do steps 4.5 and 4.6, and then chapters 19 to 21 of the user manual, which press that plug home |
| The install stops with `FAIL: this release is made for Raspberry Pi OS Lite (64-bit) on Debian 13 trixie; this is …` | The card holds another generation of Raspberry Pi OS, or a 32-bit one; nothing was changed | Write the card again, as "If the Pi's card has to be written again" says. If Imager's **Raspberry Pi OS Lite (64-bit)** is newer than Debian 13, choose **Raspberry Pi OS (Legacy) Lite (64-bit)** if that one is Debian 13. If neither is, this release of the project is too old for a new card: use a newer release |
| The install prints `WARNING: no network`, or a `WARNING:` that `github.com` or `pypi.org` cannot be reached, or that it `could not download` a file | The Pi's internet was gone for a while; what needs no download is done | Check your router, and do step 3.5 again |
| The install ends with a `FAIL:` line that says `is missing: run this from a full copy of the repository` | The project's copy on the Pi is not whole | Type `rm -rf ~/magic-slot`, and do steps 3.4 and 3.5 again |
| The install stops with `FAIL: another git is still at work after … s` | Git, the program that fetches the firmware's source, is busy in the folder the line names, so the install left that folder alone | Wait until nothing else is being installed on the Pi, and do step 3.5 again. If the line comes again, restart the Pi with `sudo reboot`, hands out of the machine, wait five minutes, and do steps 3.2 and 3.5 again: a lock that is left over after the restart is cleared by the install itself |
| The install ends with any other line that has `FAIL:` in it | It stopped there; the line says why | Do what the line says, and step 3.5 again |
| The install ends with neither a `done.` line nor a `FAIL:` line, or the connection to the Pi is lost | It was cut short; what it had finished is kept | Steps 3.2 and 3.5 again: running it again does no harm |
| Step 4.2 does not say `ready` | The Pi's half of the firmware is not talking to the board | The **If not** line of step 4.2 |
| The app does not open, or says "Can't reach the machine's software" | The service is not running, or your phone does not reach the Pi | Log in as in step 3.2. If that fails too, the Pi is off or not on your network. If it works, type `systemctl status card-catalog`: with `active (running)` in it, the service runs and the address is wrong, so use the Pi's number (step 5.1). If `condition` stands in it, the motors have not been checked, or are being checked again: do steps 4.7 to 4.12. Otherwise do step 3.6 again, keeping clear of the machine. After five failed starts in half an hour `[derived: release/software/card-catalog.service]` the service stays off until then, or until the Pi is restarted; `journalctl -u card-catalog` prints what it said |
| The app says that the machine stopped itself | Something kept it from finding its home, counting its columns or reaching the board; the app's message says which | The **If not** line of step 5.2. If the message speaks of the controller, check the 24 V plug, and do step 4.2 |
| The Pi and the board report different versions, or the message says the board runs an older firmware | The board has a firmware from another release | Steps 4.5 and 4.6 and what follows them |

**To use a newer release**, where a table or the user manual says so: with every cover closed and your hands out, type `rm -rf ~/magic-slot`, and do steps
3.4 to 3.6 and 4.1 to 4.4 again. Your cards' catalog and the calibration are not in that folder, and stay.

### If the service's install stops
<!-- source: release/software/install.sh, every line on which it stops (FAIL) or warns; lanes/docs/test_check_guides.py fails when this table lacks one or quotes one it does not print -->

These are the lines of step 3.6. `…` stands for a name, a number or a folder that differs from one Pi to another. "Step 3.6
again" always means: covers closed and hands out, because the machine may move at its end.

| The line has in it | What it means | What to do |
| --- | --- | --- |
| `FAIL: run this as the Pi's normal user, not root` | You typed `sudo` in front, or logged in as root | Step 3.6 again, as the user you gave the Pi, without `sudo` |
| `FAIL: sudo is needed` | The Pi's system is not the one from the assembly guide | Write the card again, as "If the Pi's card has to be written again" says |
| `FAIL: … is missing: run this from a full copy of the repository` | The project's copy on the Pi is not whole | Type `rm -rf ~/magic-slot`, and do steps 3.4 and 3.6 again |
| `FAIL: this release is made for Raspberry Pi OS Lite (64-bit) on Debian 13 trixie; this is …` | The card holds another generation of the system | The same row of the table above |
| `FAIL: … belongs to …, not to …: run this as the user who ran release/firmware/install.sh` | Step 3.5 was done as another user | Log in as that user, the first name in the line, and do step 3.6 again |
| `FAIL: the home folder's name '…' has a character this script will not write into a unit` | The user's name has an unusual character in it | Write the card again, as "If the Pi's card has to be written again" says, with a user name of small letters |
| `FAIL: the packages could not be installed` | The Pi has no internet, or a download failed | Connect the Pi to the internet, and do step 3.6 again |
| `FAIL: I2C could not be switched on` | The connection to the vacuum sensor (I2C) is still off | Type `sudo raspi-config`, choose **Interface Options**, **I2C**, and switch it on. Do step 3.6 again |
| `FAIL: the program does not load with this Pi's libraries` | A library is damaged or has the wrong version. A service that was there before is left as it was | Type `sudo apt-get update && sudo apt-get -y full-upgrade`, and do step 3.6 again. If the line comes again, this release does not fit the Pi's system: use a newer release |
| `FAIL: a step stopped with status …` | Something unforeseen; the lines above it say what | Put that right if you can, a full card for example, and do step 3.6 again |
| `WARNING: this is not Raspberry Pi OS` | The Pi's system is not the one from the assembly guide: the camera and the trays cannot be read | Write the card again, as "If the Pi's card has to be written again" says |
| `WARNING: /dev/i2c-1 is not there yet` | The vacuum sensor's connection was switched on only now, and is there after a restart | The **If not** line of step 3.6. If it comes again after the restart, do as for `I2C could not be switched on` |
| `WARNING: systemd is not running here` | This is not a Pi that was started in the ordinary way | Write the card again, as "If the Pi's card has to be written again" says |
| `WARNING: no card data in …` | Step 3.5 ended with `NOT DONE`. The service runs, but cannot name cards | Chapter 6, from step 6.1 |
| `WARNING: Moonraker is not installed` | Step 3.5 was not done, or did not finish: the service has no machine to drive | Do step 3.5, and restart the Pi with `sudo reboot`, hands out of the machine |
| `NOT SWITCHED ON: this release's program cannot run the real machine yet` | The release is not finished: the lines after it name what is missing | Use a newer release |

### If the Pi's card has to be written again
<!-- source: lanes/elec/findings/T-0300.md, "Wording for the docs lane" and its Evidence (the card's row); ICD-02 section 7; ASSEMBLY.md chapter 10; the tower's lid on while the mast moves: ICD-01 section 5, "The lift's stop in the tower" (T-0467) -->

A hand reaches the card from the lift tower, with the machine closed. Everything on the card goes, and chapters 3 to 7 have to
be done again.

1. If you can log in to the Pi, type `sudo poweroff` and wait one full minute. Pull both plugs out of the wall.
2. Take off the first two back covers. Leave the lift tower's lid on for now: it keeps a small switch on the lift out of harm while the
   mast moves. From behind, slide the mast by hand to the second bin column. Then lift off the lift tower's lid.
3. From above, reach down in the lift tower to its floor, and to the right through the opening behind the front wall. The card stands out
   of the Pi's left end, under its board. Pull it straight toward you, and do not let it drop. Nobody has tried this reach yet.
4. On your computer, write the card as the first three steps of the assembly guide's chapter 10 say.
5. Slide the card back into the same slot, its label away from the Pi's board, until it stops.
6. Put the lift tower's lid on again **first**. Then, from behind, slide the mast gently back into the lift tower, and put the back covers on.
7. On your computer, type `ssh-keygen -R card-catalog.local`, so that it accepts the new card. Go on from step 2.1.

> OPEN: the rest of these two tables, once the steps have been followed on hardware → `docs` (after the first build)
