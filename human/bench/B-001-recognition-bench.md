# B-001: Recognition bench

Requested by: T-0016, brought into line with O-001 and the thresholds by T-0090; TH-R2b's 40-card mark corrected by T-0113; part A brought to the stand as drawn, O-003 and the index's release by T-0161 · Status: requested

Stages: Part A (picture quality) waits on order O-003 (its bench subset, marked ⚑ in
`human/orders/order-03-one-order.md`), on the three printed pieces of the stand and on two polarising filters with no
register row yet. Part B (recognition on the Pi) can use the full card index now: it is published as the GitHub
release `index-20261204` (finding T-0209).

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
| Card stand | P-001 | **Drawn** (`cad/parts/photo_station.py`, finding T-0061): three prints, about 476 cm³ of PLA. `photo_station_box` (black): the camera on four bosses with its lens face 112.8 mm under the card, the machine's two strip seats (channels either side of the axis, 110.8 mm under the card), and the fallback's ledges (60 mm out, 40 mm under the card). `photo_station_frame` (mid-grey): the card rest, the same opening as the machine's pocket 19, so the camera sees round the card what it sees in the machine; the card lies face down on four corner tabs. `photo_station_frame_wide` (mid-grey): the fallback's rest, which holds the card by ledges at its short ends |
| Diffuser | P-002 | Thin white print, baking paper or frosted tape over each strip |
| Polarising film over the strips, and a linear polariser over the lens | — | ADR-0013 Amendment 1: turned 90° to each other they take the strips' mirror image off the card. **No register row yet**: `vision` names them and `bom` prices them (finding T-0061). Without them, run the machine arrangement anyway and say so in Results: A5 then shows the glare the films are there to remove |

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
| TH-R1a | B. Cards given the **wrong name** with outcome `exact` or `name_only` | 0 of 100 | |
| TH-R1b | B. Cards with outcome `exact` and the **wrong printing**; the same count among the twins of step 9 | 0 of 100; 0 among the twins | |
| TH-R2a | B. Cards with outcome `none`; the same count among the 40 ordinary recent cards | ≤ 10 of 100; ≤ 2 of 40 | |
| TH-R2b | B. Cards with outcome `name_only`; the same count among the 40 ordinary recent cards; times the true printing was not in the list | record only of 100; ≤ 25 of 40; never | |
| TH-R3 | B. Cards with the name right and the printing either right or in the list offered; the same among the 40 ordinary recent cards | ≥ 90 of 100; ≥ 38 of 40 | |
| TH-R4 | B. Seconds per card for recognition on the Pi 4, mean and slowest | mean ≤ 3 s; slowest ≤ 6 s | |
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

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you. Part A and Part B separately.
