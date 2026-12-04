# B-001: Recognition bench

Requested by: T-0016 · Status: requested

Not runnable yet: it needs the parts below (an order is a proposal until Tyler approves it; T-0022 builds that
proposal) and, for Part B, the recognition software from T-0017. Part A can be run as soon as the parts arrive.
The architecture schedules this bench for phase F3.

## Why

Two questions, both blocking the camera decision in `docs/decisions/ADR-0006-camera.md`:

1. Does the chosen camera, at the chosen distance and lighting, give a sharp, glare-free picture of a whole
   card? (Part A — decides standard lens at 110 mm versus wide lens at 60 mm.)
2. How often does the software name the exact printing correctly from those pictures, and how long does it take
   on the Pi 4? (Part B — decides whether hash plus OCR is good enough or needs rework.)

No mechanics are involved. Cards are placed by hand.

## You need

Prices are list prices seen 2026-12-01, for orientation only. IDs follow ADR-0012: `S-` is a bought part, `P-` a
printed part; things you already own that are not part of the machine have no ID.

| Item | ID | Printed or bought | Notes |
| --- | --- | --- | --- |
| Raspberry Pi 4 with power supply and microSD card | S-001 | Bought (or already owned) | The project computer (R9). Model and memory size not specified by this test. |
| Raspberry Pi Camera Module 3, standard lens | S-002 | Bought | $32.95 in stock `[verified: https://www.sparkfun.com/raspberry-pi-camera-module-3.html, 2026-12-01]`; £24.00, sold out `[verified: https://thepihut.com/products/raspberry-pi-camera-module-3, 2026-12-01]`. Comes with a 15-pin cable that fits the Pi 4. |
| Raspberry Pi Camera Module 3 Wide | S-003 | Bought | $45.05 in stock `[verified: https://www.sparkfun.com/raspberry-pi-camera-module-3-wide-angle.html, 2026-12-01]`; £33.60 `[verified: https://thepihut.com/products/raspberry-pi-camera-module-3, 2026-12-01]`. The fallback; tested side by side. |
| 5 V USB white LED strip, 4000 K, CRI 90 or higher, at least 0.5 m | S-004 | Bought | Example $3.98 per metre `[verified: https://superlightingled.com/90cri-dc5v-usb-320-chipsm-high-density-flexible-fcob-led-light-strip-p-3969.html, 2026-12-01]`. Check where it may be cut before ordering. |
| USB power source for the strip | — | Owned | Any phone charger. Do not power the strip from the Pi. |
| Card stand | P-001 | Printed (design not yet made) or improvised | Holds a card flat, face down, over a 95 × 70 mm window, with the camera below looking up. Two camera heights: lens 110 mm and 60 mm below the card face. Two strip positions: 60 mm either side of centre and 40 mm below the card; 65 mm either side and 30 mm below. Matte black inside. A cardboard box cut to these sizes is acceptable for a first run. |
| Diffuser | P-002 | Printed or improvised | Thin white print, baking paper or frosted tape over each strip. |
| Ruler with millimetre marks | — | Owned | Photographed to measure field and detail. |
| Test cards | — | Owned | 100 cards chosen as in step 9. |

## Steps

### Part A — picture quality (no recognition software)

1. Connect the standard camera to the Pi 4's camera socket with the Pi switched off, then start the Pi.
2. Mount the camera in the stand with the lens 110 mm below the card window. Mount the two strips 60 mm either
   side of centre, 40 mm below the card, behind the diffuser. Switch the strips on and cover the stand so no room
   light gets in.
3. Lay the ruler across the window, long way, and take a picture:
   `rpicam-still --autofocus-mode manual --lens-position 9.1 -o ruler_long.jpg`
4. Turn the ruler to the short way and take `ruler_short.jpg` the same way.
5. Place an ordinary card face down and take pictures at lens positions 8.0, 8.5, 9.0, 9.5, 10.0 and 10.5
   (change the number in the command; name the files `focus_8.0.jpg` and so on).
6. Using the sharpest lens position from step 5, photograph five cards: one ordinary, one foil, one with a dark
   frame, one visibly curled, one old or worn.
7. Time ten pictures in a row: `time rpicam-still --autofocus-mode manual --lens-position <best> -o t.jpg`,
   and note each "real" time.
8. Swap to the wide camera at 60 mm with strips 65 mm either side and 30 mm below. Repeat steps 3 to 7, using
   lens positions 15.0, 16.0, 16.7, 17.5 and 18.5 in step 5.

### Part B — recognition accuracy (needs T-0017's software)

9. Choose 100 cards: 40 ordinary recent cards; 20 that exist in several printings (same name, different sets);
   10 foils; 10 basic lands; 10 older or worn cards; 10 of anything else unusual (split, double-faced, full-art,
   non-English if to hand). Write down the exact set and collector number of each beforehand.
10. With the better camera setup from Part A, photograph each card once, placed roughly centred by hand without
    care for exact straightness.
11. Run the recognition software over the 100 pictures on the Pi 4 and save its output (card named, confidence,
    time taken).
12. Compare each answer with the list from step 9.

## Record

Thresholds are provisional `[assumed]` until `qa` sets them in T-0020.

| Measurement | Pass threshold | Result |
| --- | --- | --- |
| A1. Field seen, long way × short way, mm (read from the ruler pictures), each camera | at least 100 × 75 mm | |
| A2. Detail: pixels between two ruler marks 10 mm apart, at the centre and near a corner, each camera | at least 250 pixels per 10 mm at the centre; corner at least 80 % of centre | |
| A3. Sharpest lens position, each camera, and whether the collector line (bottom-left small print) is readable by eye at 100 % zoom | readable at centre-placed and at 5 mm off-centre | |
| A4. Range of lens positions over which the collector line stays readable | at least ±0.5 around the best value | |
| A5. Glare: for each of the five cards, is any part of the card washed out to white? Where? | none on ordinary, dark and worn cards; note foil and curled separately | |
| A6. Evenness: is one side or the corners visibly darker? | no visible band or dark corner | |
| A7. Seconds per picture, average of ten | 2 s or less | |
| B1. Cards named with the exact printing correct, out of 100 | at least 95, counting only answers the software reports as confident | |
| B2. Cards the software was confident about but got wrong | 0 | |
| B3. Cards sent to review (low confidence) | 10 or fewer | |
| B4. Which groups from step 9 the failures fall in | (no threshold; guides rework) | |
| B5. Seconds per card for recognition on the Pi 4, average and slowest | average 3 s or less | |

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you.
