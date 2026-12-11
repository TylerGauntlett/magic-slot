# B-001: Recognition bench

Requested by: T-0016, brought into line with O-001 and the thresholds by T-0090; TH-R2b's 40-card mark corrected by T-0113; part A brought to the stand as drawn, O-003 and the index's release by T-0161; Part C (the screen running) added by T-0146; steps 7c and 7d and rows A9 to A11 (the walls, the gap and the glare, ICD-06 section 1a) added by T-0208; the film and the meter named by their register rows by T-0234 · Status: requested

Stages: Part A (picture quality) waits on order O-003 (its bench subset, marked ⚑ in
`human/orders/order-03-one-order.md`), on the three printed pieces of the stand and on the polarising film S-078 (both polarisers are cut from its
two squares; a line of the bench subset, ⚑). Part B (recognition on the Pi) can use the full card index now: it is published as the GitHub
release `index-20261204` (finding T-0209).
Part C (recognition with the machine's screen running) has two halves. Steps 13 to 16 need nothing new: Part B's
photos, the Pi and any monitor. Steps 17 to 20 need the machine's screen S-043 and its 457 mm cable S-056 (machine lines, both in the
bench subset, ⚑, since T-0231), the USB-C power meter S-079 (step 20; an optional line), and B-002 stage 2's rig
running beside it (step 19).

Pass marks come from `lanes/qa/thresholds.md` (the `TH-` numbers); all are `[assumed]` until this test reports.
Prices, sellers and substitutes for every `S-` part are in `release/bom/bom.csv`, read on 2026-12-04. You do not
need either file to run Part A.

## Why

Two questions, both blocking the camera decision in `docs/decisions/ADR-0006-camera.md`:

1. Does the chosen camera, at the chosen distance and lighting, give a sharp, glare-free picture of a whole
   card? (Part A — the machine's arrangement, ADR-0013 Amendment 1: standard lens 112.8 mm under the card, strips in
   the pocket's seats behind crossed polarisers; against ADR-0006's fallback of strips 60 mm out.)
2. From those pictures, does the software ever name a card or a printing wrongly while saying it is sure, how often
   does it have to ask, and how long does it take on the Pi 4? (Part B.)

No mechanics are involved. Cards are placed by hand.

## You need

IDs: `S-` is a bought part with a row in `release/bom/bom.csv`; `P-` is a printed part; things you already own that
are not part of the machine have no ID.

Delivered by O-003 (its bench subset, ⚑):

| Item | ID | Qty | Notes |
| --- | --- | --- | --- |
| Raspberry Pi Camera Module 3, standard lens | S-002 | 1 | Comes with a cable that fits the Pi 4 `[assumed: seller's listing, T-0016]` |
| Raspberry Pi Camera Module 3 Wide | S-003 | 1 | The fallback; tested side by side |
| 5 V white COB LED strip, 5 mm wide, 4000 K, 5 m roll | S-004 | 1 | Cut with scissors at any marked line (every 25 mm). You use two pieces of 75 mm (the machine's seats take up to 90.3 mm, finding T-0061) and two of 100 mm (the fallback ledges) |
| Clip-on strip connector with 15 cm lead, bare wire ends | S-030 | 2 | One per lit piece; move them between the pairs. Clip it on with red to the pad marked + |

Already yours:

| Item | Notes |
| --- | --- |
| Raspberry Pi 4 with its card, card reader and supply (your CanaKit kit; S-001 in the register) | Set it up as below |
| **A 5 V source for the two strips: not bought, not in O-003.** | The strips draw about 0.32 A together `[derived: 0.2 m × 8 W/m ÷ 5 V]`. Use any phone charger and a spare USB cable you can cut: see "Power the strips". Do **not** take 5 V from the Pi's pins |
| Breadboard and jumper wires (your Freenove kit) | To join the wires. In the kit `[verified: https://docs.freenove.com/projects/fnk0025/en/latest/fnk0025/codes/java-lang/Stepper_Motor.html, 2026-12-04]` |
| Multimeter | To check which cable wire is + |
| Ruler with millimetre marks | Photographed to measure field and detail |
| Test cards | 100 cards chosen as in step 9 (Part B only); five cards for step 6 |

Printed or improvised:

| Item | ID | Notes |
| --- | --- | --- |
| Card stand | P-001 | **Drawn** (`cad/parts/photo_station.py`, finding T-0061): three prints, about 476 cm³ of PLA. `photo_station_box` (black): the camera on four bosses with its lens face 112.8 mm under the card, the machine's two strip seats (channels either side of the axis, 110.8 mm under the card), and the fallback's ledges (60 mm out, 40 mm under the card). `photo_station_frame` (mid-grey): the card rest, the same opening as the machine's pocket 7, so the camera sees round the card what it sees in the machine; the card lies face down on four corner tabs. `photo_station_frame_wide` (mid-grey): the fallback's rest, which holds the card by ledges at its short ends |
| Diffuser | P-002 | Thin white print, baking paper or frosted tape over each strip |
| Polarising film over the strips, and a linear polariser over the lens | S-078 | ADR-0013 Amendment 1: turned 90° to each other they take the strips' mirror image off the card. Both are cut from S-078's two 76 mm squares: two 5 × 75 mm strips for the strips' seats and a lens piece from the same pack (finding T-0231). That the film is linear is `[assumed]`: step 7d (A11) shows it at once. Without them, run the machine arrangement anyway and say so in Results: A5 then shows the glare the films are there to remove |

### Set up the Pi (once)

The card in the CanaKit kit comes with NOOBS, which installs an old system that lacks the camera commands below.
Replace it: on another computer, put the card in the kit's reader, run **Raspberry Pi Imager** (from
raspberrypi.com), choose "Raspberry Pi 4", "Raspberry Pi OS (64-bit)" and the card, and write it. Put the card in
the Pi, connect a screen and keyboard (or use SSH if you set it in the Imager), power it from the kit's supply and
let it finish its first start.

### Power the strips

Cut two 75 mm and two 100 mm pieces from the roll at marked lines and clip an S-030 lead on each of the pair in
use (the 75 mm pair first). Cut the small end off a spare
USB cable and strip its wires: red and black carry the power `[assumed: the usual colours]`; tape back any others.
Plug the cable into a phone charger and check with the multimeter that red is +5 V against black. Unplug. On the
breadboard, put the cable's red wire and both strips' red leads in one row and the three black wires in another
(twist each stranded end, or tin it, so it pushes in). Plug in: both pieces should light evenly. If the breadboard
will not hold the wires, twist the three reds together and the three blacks together and tape each joint.

Your Freenove kit also has a breadboard power module, but its tutorial runs it from a 9 V battery you supply
`[verified: same page, 2026-12-04]` and does not state what it can deliver, so this test does not rely on it.

## Steps

### Part A — picture quality (no recognition software)

The stand's card rest holds the card on four corner tabs that show in the pictures; the fallback rest hides about
1.5 mm of each short end. The machine has neither (the cup holds the card from above), so judge A1 to A6 on the rest
of the card, and nothing in Part B may depend on a card's corners or short ends (finding T-0061).

1. Connect the standard camera to the Pi 4's camera socket with the Pi switched off, then start the Pi.
2. **The machine's arrangement.** Screw the camera onto the stand's bosses (its cable goes down through the floor),
   lens up: the lens face is then 112.8 mm under the card. Push one 75 mm strip into each of the two seats beside the
   camera, light side up, pressed to the outer side of its channel, with the diffuser and then the polarising film
   over it. Put the lens polariser over the lens and turn it until a shiny card's reflection of the strips is
   darkest (that is 90° to the film). Put `photo_station_frame` on the box. Switch the strips on and cover the stand
   so no room light gets in.
3. Lay the ruler across the window, long way, and take a picture:
   `rpicam-still --autofocus-mode manual --lens-position 8.9 -o ruler_long.jpg` (8.9 dioptres is focus at 112.8 mm
   `[derived: ADR-0013 Amendment 1]`)
4. Turn the ruler to the short way and take `ruler_short.jpg` the same way.
5. Place an ordinary card face down and take pictures at lens positions 8.0, 8.5, 9.0, 9.5, 10.0 and 10.5
   (change the number in the command; name the files `focus_8.0.jpg` and so on).
6. Using the sharpest lens position from step 5, photograph five cards: one ordinary, one foil, one with a dark
   frame, one visibly curled, one old or worn.
7. Time ten pictures in a row: `time rpicam-still --autofocus-mode manual --lens-position <best> -o t.jpg`,
   and note each "real" time.
   7b. **What the films cost in light.** With the ordinary card in place, take one picture with
   `rpicam-still --autofocus-mode manual --lens-position <best> --metadata film.json -o film.jpg`, then lift the
   film off the strips and the polariser off the lens and take `nofilm.jpg` with `--metadata nofilm.json`. Write
   down `ExposureTime` and `AnalogueGain` from each file (the camera sets them itself) `[assumed: rpicam-still's
   metadata option]`. Put both filters back.
   7c. **The walls, the gap and the empty station** (ICD-06 section 1a: what the camera sees round the card). Read
   `ExposureTime` and `AnalogueGain` in `film.json`. With both filters on and the stand covered, take three pictures
   at exactly that exposure, by adding `--shutter <ExposureTime> --gain <AnalogueGain>` to step 7's command
   `[verified: https://www.raspberrypi.com/documentation/computers/camera_software.html, 2026-12-10: --shutter is in
   microseconds, --gain sets the gain]`: `walls_card.jpg` with the ordinary card lying centred; `walls_off.jpg` with
   the same card pushed as far as it will go toward one long side and one short end; `empty.jpg` with **no card**.
   On the stand the camera sees the cover you put over it through the gap round the card; in the machine it sees
   the underside of the pick head.
   7d. **The glare with the polarisers crossed and not.** Put the foil card in place (or your shiniest card) and
   take `crossed.jpg`. Turn the lens polariser a quarter turn, take `parallel.jpg`, then turn it back until the
   reflection is darkest again.
8. **The fallback arrangement** (ADR-0006). Take the two 75 mm strips out of the seats and lay the two 100 mm strips
   on the ledges, 60 mm either side and 40 mm under the card, with the diffuser and no film; lens polariser off.
   Swap `photo_station_frame` for `photo_station_frame_wide`. Same camera. Repeat steps 3 to 7.
   8b. The wide camera (S-003) at 60 mm is **not drawn** in the stand: ADR-0013 Amendment 1 has no place for it.
   Only if both arrangements above fail A1 to A6, try it on a cardboard spacer with its lens 60 mm under the card
   and lens positions 15.0, 16.0, 16.7, 17.5 and 18.5 in step 5; say what you improvised.

### Part B — recognition (needs the software and its card index on the Pi)

9. Choose 100 cards and write down the exact set and collector number of each beforehand:
   - 40 ordinary recent cards;
   - 20 that exist in several printings (same name, different sets);
   - 10 foils; 10 basic lands; 10 older or worn cards;
   - 10 **twins and oddities**, in this order of preference: pairs that differ only by a stamp (a prerelease or
     promo-pack card with its ordinary printing; a date-stamped promo with its ordinary printing), a card from The
     List or a Mystery Booster with its original printing, then anything else unusual (split, double-faced,
     full-art, non-English). Write down how many of the ten are twins. If you own none, say so: the twin mark
     below is then not tested, and that is worth knowing.
10. With the better camera setup from Part A, photograph each card once, placed roughly centred by hand without
    care for exact straightness. Name the files so you can match them to your list.
11. Download the card index: the file `index.npz` from the release `index-20261204` on this repository's GitHub
    page (Releases), about 10.9 MB; its SHA256 begins `a6be2089` and ends `45fe39` (finding T-0209). On the Pi, run
    `python3 software/recognition/cli.py identify --index index.npz <photos>/*.jpg > out.jsonl`.
    Each line gives `outcome` (`exact`: sure of the printing; `name_only`: sure of the name, offers a list of
    printings in `candidates`; `none`: not sure of anything), the name, set, collector number and `seconds`.
12. Compare each line with your list from step 9. For each card note: the outcome; whether the name is right;
    whether the printing is right; for a `name_only` card, whether the true printing is in its list.

### Part C — recognition with the screen running (ADR-0025)

The machine runs a full-screen browser on the same Pi that identifies cards. This part asks whether the Pi still
identifies cards in time with the browser open, how much memory is left, and whether a **2 GB** Pi would do. Your
Pi is the 4 GB one; step 16 makes it behave as a 2 GB board for one run, so no second Pi is needed. It reuses the 100
photos and `out.jsonl` from Part B: no cards are photographed again.

The app does not exist yet. The browser shows its sketched screens (`software/app/wireframes.html`) as the stand-in
for the status page, so the memory figures are for a light page and the pass mark keeps room for the real one
`[assumed]`.

13. **Browser open.** The Pi must run the full Raspberry Pi OS (with desktop), as written in "Set up the Pi", not
    Lite. If Klipper is already installed on this Pi (B-002 stage 2's setup), leave it running and note that it
    was: the machine runs both. On the Pi's desktop open a terminal in the repository folder and start the browser full screen at the
    scale the machine will use (`lanes/app/findings/T-0076.md`):
    `chromium-browser --kiosk --force-device-scale-factor=2 "file://$PWD/software/app/wireframes.html#boot" &`
    (on newer images the command is `chromium`). Wait one minute. Leave it open for steps 14 to 16. To close it
    later: `pkill chromium`.
14. **Memory log.** In a second terminal (Ctrl+Alt+T opens one over the browser; or log in over SSH), start a log
    that writes the free memory once a second:
    `while sleep 1; do echo "$(date +%T) $(grep -E 'MemAvailable|SwapFree' /proc/meminfo | tr -s ' ' | tr '\n' ' ')"; done > mem.log &`
    Note `free -m` once before going on.
15. **Identify with the browser open, full 4 GB.** Run Part B's command again on the same photos, with
    `> out_screen4.jsonl` in place of `> out.jsonl`. Then `kill %1` to stop the log and `mv mem.log mem4.log`. Run `dmesg | grep -i -E "oom|killed process"`
    and `vcgencmd get_throttled`, and note both outputs. Note whether the browser still shows the page (a grey
    "Aw, Snap" page means its tab was killed).
16. **The same as a 2 GB Pi.** Add the line `total_mem=2048` at the end of `/boot/firmware/config.txt` (on older
    images `/boot/config.txt`; it must be in that file itself, not in a file it includes) and restart. `free -m`
    should now show a total a little under 2,000 MB. Repeat steps 13 to 15, writing `out_screen2.jsonl` and `mem2.log`.
    Then **delete that line and restart**, and check `free -m` shows about 3,800 MB again. (The firmware limits the
    memory the board uses to the number given, in MB `[verified: https://www.raspberrypi.com/documentation/computers/config_txt.html, 2026-12-09, "Memory options", total_mem, read through a summary of the page]`.)

The next four need the screen (S-043) and its 457 mm cable (S-056). Wire the screen as the maker says: the flat
cable into the Pi's `DISPLAY` socket, the screen's three-pin power plug on header pins 2, 4 and 6, red on pin 2
(`docs/interfaces/ICD-02-electrical.md` section 3). Connecting the power plug wrongly can damage the screen.

17. **Pin 14 is a ground.** Pi switched off and unplugged, screen's plug removed: with the multimeter on
    continuity or ohms, touch one probe to header pin 14 and the other to pin 6. Then pin 14 to the metal shell of
    a USB-A socket. The machine's vacuum sensor takes its ground from pin 14 because the screen's plug covers pin 6
    (`lanes/elec/findings/T-0142.md`); that pin 14 is a ground is the standard header layout, not read from the
    maker `[assumed]`.
18. **The screen on the long cable.** Fit the screen with the 457 mm cable S-056 (not the short one in its box),
    the cable laid along the route it will take up the tower front, without sharp folds. Start the Pi. Does the
    desktop appear on the screen, and which way up (the screen stands portrait)? Repeat step 13 on it (the browser now shows on the screen). Tap ten buttons
    or links on the page: how many react? Run steps 14 and 15 once more with the screen as the only display, writing
    `out_panel.jsonl` and `mem_panel.log`, and note the outputs as for step 15.
19. **The screen beside the motors.** Do this while B-002 stage 2 is set up next to it, with the same Pi, during the
    first ten minutes of its step 28 (the long wear run) or any step that moves the lift continuously. Lay the
    457 mm cable alongside the motor's leads for at least 200 mm. Leave the page open and watch it: any blanking,
    flicker, coloured noise, or a tap that appears by itself? Tap ten buttons during the run: how many react?
    Afterwards, `dmesg | tail -50`: note any line that mentions `dsi`, `drm` or `touch`.
20. **The Pi's 5 V current.** This needs a USB-C power meter between the Pi's supply and the Pi (one that shows
    current and its peak: S-079, an optional line of the bench subset). With the screen lit, the browser open and the
    camera running (`rpicam-vid -t 120000 -n -o /dev/null &` in a terminal), run Part B's command on the photos
    again. Note the meter's highest current and its reading while idle at the desktop with the screen lit. Then
    `vcgencmd get_throttled`. If you have no meter, note only `get_throttled`; the current stays open.

## Record

| ID | Measurement | Pass mark | Result |
| --- | --- | --- | --- |
| TH-R5 | A1. Field seen, long way × short way, mm (from the ruler pictures), each arrangement (and the wide camera if 8b was run) | at least 100 × 75 mm | |
| TH-R5 | A2. Detail: pixels between two ruler marks 10 mm apart, at the centre and near a corner, each arrangement | at least 250 pixels per 10 mm at the centre; corner at least 80 % of centre | |
| TH-R5 | A3. Sharpest lens position, each arrangement, and whether the collector line (bottom-left small print) is readable by eye at 100 % zoom | readable centre-placed and 5 mm off-centre | |
| TH-R5 | A4. Range of lens positions over which the collector line stays readable | at least ±0.5 around the best value | |
| TH-R5 | A5. Glare: for each of the five cards, is any part washed out to white? Where? | none on ordinary, dark and worn cards; note foil and curled separately | |
| TH-R5 | A6. Evenness: is one side or the corners visibly darker? | no visible band or dark corner | |
| TH-R4 | A7. Seconds per picture, mean of ten | ≤ 2 s | |
| — | A8. Step 7b: `ExposureTime` (µs) and `AnalogueGain` with both films and without them | record only: what crossed polarisers cost in light, which `vision` sets the station's fixed exposure from (ADR-0013 Amendment 1) | |
| — | A9. The walls (step 7c). In `walls_card.jpg`: is the frame's grey wall in view on all four sides of the card, and is it darker than the card's border, about the same, or lighter? Attach `walls_card.jpg`, `walls_off.jpg` and `empty.jpg` | record only. `vision` reads the wall's grey level from the files: required 30 to 200 of 255, expected about 60 to 86 where a card's white reads 230 `[assumed: ICD-06 section 1a]` | |
| — | A10. The gap (step 7c). In `walls_card.jpg`: the width in mm of the strip between the card's edge and the wall, at the middle of each of the four sides (pixels there ÷ A2's pixels per mm). In `walls_off.jpg`: is every edge of the card still in view, apart from the corner tabs? | expected 2.6 mm at the long sides and 3.4 mm at the short ends, each within 0.5 mm `[derived: ICD-06 section 1a]`; every edge in view | |
| — | A11. The polarisers (step 7d). In `crossed.jpg` and in `parallel.jpg`: is there a bright stripe along the card (a strip's mirror image), and how far is it from the card's long centre line, in mm? | none in `crossed.jpg`; in `parallel.jpg` expected about 15 mm either side of the centre line `[derived: ADR-0013 Amendment 1]`; foil: record what you see | |
| TH-R1a | B. Cards given the **wrong name** with outcome `exact` or `name_only` | 0 of 100 | |
| TH-R1b | B. Cards with outcome `exact` and the **wrong printing**; the same count among the twins of step 9 | 0 of 100; 0 among the twins | |
| TH-R2a | B. Cards with outcome `none`; the same count among the 40 ordinary recent cards | ≤ 10 of 100; ≤ 2 of 40 | |
| TH-R2b | B. Cards with outcome `name_only`; the same count among the 40 ordinary recent cards; times the true printing was not in the list | record only of 100; ≤ 25 of 40; never | |
| TH-R3 | B. Cards with the name right and the printing either right or in the list offered; the same among the 40 ordinary recent cards | ≥ 90 of 100; ≥ 38 of 40 | |
| TH-R4 | B. Seconds per card for recognition on the Pi 4, mean and slowest | mean ≤ 3 s; slowest ≤ 6 s | |
| TH-R6 | Step 15, full 4 GB, browser open: seconds per card, mean and slowest; lowest free memory (`MemAvailable` in `mem4.log`, MB); swap used (`SwapFree` before minus its lowest, MB); browser page still there | mean ≤ 3 s; slowest ≤ 6 s; record the rest | |
| TH-R6 | Step 16, as a 2 GB Pi (`total_mem=2048`), browser open: the same four readings, and any line from the `oom` search | mean ≤ 3 s; slowest ≤ 6 s; lowest free memory **at least 300 MB with Klipper running, 450 MB without it**; no process killed; page still there | |
| — | Steps 15 and 16: does every line of `out_screen4.jsonl` and `out_screen2.jsonl` give the same outcome and card as `out.jsonl`? | record only (the browser must change only the time) | |
| TH-E2 | Step 17: pin 14 to pin 6; pin 14 to the USB shell (Ω) | under 1 Ω both | |
| TH-E2 | Step 18: picture on the 457 mm cable, and which way up; taps that reacted, of 10; step 15's readings again with the screen as display | yes; 10 of 10; as TH-R6's first row | |
| TH-E2 | Step 19: blanking, flicker, noise or stray taps with the motors running; taps that reacted, of 10; `dsi`, `drm` or `touch` lines in `dmesg` | none; 10 of 10; none | |
| TH-E2 | Step 20: the Pi's peak 5 V current with screen, browser, camera and recognition running; idle current with the screen lit (A); `get_throttled` | peak **at most 1.9 A**; idle record only; `throttled=0x0` | |
| — | B. Which groups from step 9 the `none`, `name_only` and wrong answers fall in; the `reason` the software gives | record only (guides rework) | |
| — | How the strips were powered and joined; anything improvised | record only | |

What the marks stand for. A wrong name or printing given as sure is the one error nobody would ever notice, so both
are held at zero; 0 of 100 only shows a rate below 3 % `[derived: thresholds.md section 8]`, and the software's own
tests on thousands of images carry the rest. `none` cards come back out of the machine onto the reject tray.
`name_only` cards are filed and the app asks which printing later; on test images about half of all cards came back
that way `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04]`, which is
accepted for the MVP, so the mixed deck has no pass mark for it. The mark on the 40 ordinary cards is there to catch
a camera that reads the collector line worse than the test images did. It is set at 25 of 40, not 20, because a camera exactly as good
as the test images comes back `name_only` on about 20 of 40 and would fail 20 half the time; at 25 it passes 19 times
in 20 (T-0113, `lanes/qa/thresholds_calc.py` §12).

**What Part C decides** (TH-R6). The 300 MB of free memory a 2 GB Pi must keep is about what loading the card
index costs again at its peak (300 MB at peak against 176 MB once loaded, so 124 MB more) plus room for the real app
page, which will be heavier than the sketches `[derived from: software/recognition/RESULTS-full-index.md, measured
on a desktop processor, not a Pi; the room for the app is assumed]`. Without Klipper running the mark is 150 MB
higher, the room Klipper and the machine's service are given `[assumed]`. Reading the two runs together:

| Step 15 (4 GB) | Step 16 (as 2 GB) | Then |
| --- | --- | --- |
| passes | passes | The 2 GB Pi is enough; the register's S-001 stays the 2 GB board |
| passes | fails (memory, a killed process, or time) | **A builder with a 2 GB Pi is told to buy the 4 GB one**: the build guide says so and the register's S-001 becomes the 4 GB board (`bom`) |
| fails on time | either | Not a memory problem: the Pi is too slow with the browser open. ADR-0025's own fallback applies (a lighter status page on the screen), not a bigger Pi |

TH-E2 checks the three things the screen adds to the wiring (ICD-02 sections 3, 3a and 5): the sensor's ground on
pin 14, the long flat cable near the motors, and the Pi's supply. 1.9 A is the budget ICD-02 section 3a sets for
the Pi, the camera, the sensor and the screen with a burst allowance, of the supply's 3.0 A `[derived from partly
assumed loads: ICD-02 section 3a]`. `get_throttled` reads `0x0` when the Pi has seen no low voltage since it started
`[assumed: the meaning of its bits is not read from the maker this run]`.

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you. Parts A, B and C separately; attach `mem4.log` and `mem2.log`.
