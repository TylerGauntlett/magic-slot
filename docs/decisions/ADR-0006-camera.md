# ADR-0006: Camera and lighting geometry

Status: Proposed
Lanes affected: vision, mech, cad, elec, fw, sim, bom
Tier: **headline** — this is decision 1 of `lanes/vision/RECORD.md` ("Camera and lighting"). The synthesizer may
merge it as the lane's proposal; it is settled only when Tyler approves the vision record (T-0035) and bench
test B-001 confirms it.

Run: R-20261201-2035-worker (T-0016). All lookups made 2026-12-01.
Reconciled by ADR-0012 (2026-12-01): how the lights are powered. Where the camera sits is decided by T-0053 (ADR-0013).

## Decision in one paragraph

Use the **Raspberry Pi Camera Module 3 (standard lens)**, fixed under the held card and looking up, at a
**working distance of 110 mm** from lens to card face, with the card's long side along the sensor's long side.
Focus is set once in software to a fixed position, not hunted per shot. Light the card with **two diffused
high-CRI white LED strips**, one along each long edge of the card, set outside the zone where they would
mirror into the lens, inside a matte-black shroud that blocks room light. **Fallback: Camera Module 3 Wide at
60 mm** if the carriage cannot give 110 mm. Bench test B-001 buys both lenses and decides on measurements.

## Context

The architecture puts a Pi camera on the lift carriage, looking up at the face of the card the cup is holding,
with diffused LED strips; "Camera cannot focus at carriage distance" is a listed top risk to be settled from
the datasheet. Recognition (hash against Scryfall images, then OCR of the collector line) needs the whole card
in frame, sharp small text, and no glare patches. No carriage design exists yet, so the distance "the carriage
allows" is unknown; this ADR therefore states the distance each camera **needs** and hands that to `mech`.

## What must fit in the frame

| Quantity | Value | Tag |
| --- | --- | --- |
| Card, larger of two published sizes | 63.5 × 88.9 mm | [verified: https://draftsim.com/mtg-card-size/, 2026-12-01; https://mtg.wiki/page/Card gives 63 × 88 mm] |
| Allowance for the card sitting off-centre or skewed on the cup | 5 mm on every side | [assumed] |
| Field the camera must cover | **100 × 75 mm** | derived: 88.9 + 2 × 5 ≈ 100; 63.5 + 2 × 5 ≈ 75 |

## Cameras compared (datasheet figures)

Source for the Camera Module 3 rows: Raspberry Pi's product brief
`[verified: https://cdn.sparkfun.com/assets/c/b/3/a/1/Camera_Module_3_Product_Brief.pdf, 2026-12-01]`.
Source for the Camera Module 2 row: Raspberry Pi camera documentation
`[verified: https://www.raspberrypi.com/documentation/accessories/camera.html, 2026-12-01 — read through a page summary, not verbatim]`.

| | Camera Module 3 | Camera Module 3 Wide | Camera Module 2 |
| --- | --- | --- | --- |
| Sensor, pixels | Sony IMX708, 4608 × 2592 | same | 3280 × 2464 (8 MP); sensor changes from IMX219 to IMX355 for units made from November 2026 |
| Focus | Motorised autofocus | Motorised autofocus | Fixed at the factory; adjustable by turning the lens |
| **Minimum focus distance** | **10 cm** | **5 cm** | about 10 cm |
| Field of view, horizontal × vertical | 66° × 41° | 102° × 67° | 62.2° × 48.8° |
| Focal length, aperture | 4.74 mm, F1.8 | 2.75 mm, F2.2 | 3.04 mm |
| Board size | 25 × 24 × 11.5 mm | 25 × 24 × 12.4 mm | about 25 × 24 × 9 mm |
| Connector | 15-pin, 1 mm pitch flat cable (the Pi 4's camera socket) | same | same |
| In production until | at least January 2030 | same | not checked |

## Geometry worked

The field seen at distance `d` is `2 · d · tan(angle / 2)` in each direction. Turned round, the distance needed
to see a width `w` is `d = w / (2 · tan(angle / 2))`. The larger of the two results governs.

| Camera | For 100 mm along the long side | For 75 mm along the short side | **Distance needed** | Minimum focus | Verdict |
| --- | --- | --- | --- | --- | --- |
| Module 3 | 100 / (2 · tan 33°) = 77 mm | 75 / (2 · tan 20.5°) = 100 mm | **100 mm** | 100 mm | Fits with no margin at 100 mm; use 110 mm |
| Module 3 Wide | 100 / (2 · tan 51°) = 40 mm | 75 / (2 · tan 33.5°) = 57 mm | **57 mm** | 50 mm | Fits; use 60 mm |
| Module 2 | 100 / (2 · tan 31.1°) = 83 mm | 75 / (2 · tan 24.4°) = 83 mm | 83 mm, but cannot focus closer than about 100 mm | about 100 mm | Works only at 100 mm, with a hand-set lens |

At the chosen distances:

| Camera at distance | Field seen | Margin beyond the 75 mm needed | Detail on the card | Depth in focus |
| --- | --- | --- | --- | --- |
| Module 3 at 110 mm | 143 × 82 mm | 7 mm | 2592 / 82.3 = 31.5 pixels per mm | about 5.4 mm |
| Module 3 Wide at 60 mm | 148 × 79 mm | 4 mm | 2592 / 79.4 = 32.6 pixels per mm at the centre | about 5.9 mm |
| Module 2 at 100 mm | 121 × 91 mm | 16 mm | 2464 / 90.7 = 27.2 pixels per mm | not worked |

All derived from the datasheet angles above. Depth in focus uses the thin-lens estimate `2 · N · c · d² / f²`
with a blur limit `c` of two pixels (0.0028 mm) `[assumed]`; it says a card curled by up to about ±2.5 mm stays
sharp, which must be confirmed on the bench.

So the top risk is answered: **a full card can be focused, but only from 100 mm or more with the standard lens,
or from 57 mm with the wide lens.** The carriage must be designed around one of those two numbers.

## Options

Prices are single-unit list prices seen 2026-12-01, before shipping; `bom` (T-0022) owns the order.

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **A. Camera Module 3, 110 mm** | Official part, supported on every Pi with a camera socket, in production to 2030. Least lens distortion and the most even sharpness and brightness across the card. Focus can be locked in software. More room to place lights outside the glare zone. | Needs about 125 mm of clear height below the card on the carriage (110 mm plus the 11.5 mm board and a mount). Sits only 10 mm inside its focus range. | £24.00, sold out `[verified: https://thepihut.com/products/raspberry-pi-camera-module-3, 2026-12-01]`; $32.95, in stock `[verified: https://www.sparkfun.com/raspberry-pi-camera-module-3.html, 2026-12-01]` |
| **B. Camera Module 3 Wide, 60 mm** | Same sensor and software. Saves about 50 mm of carriage height. | Wide lenses bend straight edges and lose sharpness and brightness toward the corners — where the collector line is `[assumed; not quantified in the datasheet]`. Lights must sit closer and at steeper angles. | £33.60 `[verified: https://thepihut.com/products/raspberry-pi-camera-module-3, 2026-12-01]`; $45.05, in stock `[verified: https://www.sparkfun.com/raspberry-pi-camera-module-3-wide-angle.html, 2026-12-01]` |
| C. Camera Module 2 | Cheapest historically. | Lens must be hand-turned to focus at 100 mm; fewer pixels; the sensor is changing this month, so guides and software settings written for the old one may not match a newly bought unit. | not looked up |
| D. HQ Camera with a separate lens | Best image quality. | 38 × 38 mm board, 30 g before the lens, a lens to choose and focus by hand; far more than this job needs. | not looked up |

## Decision

**A, with B as the fallback**, both tested in B-001 so the choice rests on measurements. Details that follow from
it:

- **Orientation**: card long side along the sensor's long (4608-pixel) side.
- **Focus**: fixed, not automatic. The camera software takes a lens position in dioptres, which is 1 divided by
  the distance in metres `[verified: https://www.raspberrypi.com/documentation/accessories/camera-software.html, 2026-12-01]`:
  110 mm → about 9.1; 60 mm → about 16.7. The same page warns that lens calibration differs between
  individual modules, so the exact number is found once per machine during setup (a focus sweep) and stored.
- **Lighting geometry**. A glossy card acts as a mirror. A light at sideways offset `x` from the lens axis and
  height `h` below the card is seen reflected at a point `x · d / (d + h)` from the card's centre. To keep that
  point off the card (half-width 31.75 mm plus the 5 mm allowance = 36.75 mm), each strip must sit further out
  than `36.75 · (d + h) / d`.
  - Module 3 at `d` = 110 mm, strips 40 mm below the card: beyond 50 mm from the axis → place at **60 mm**.
  - Wide at `d` = 60 mm, strips 30 mm below the card: beyond 55 mm → place at **65 mm**.
  - Two strips, each about 100 mm long, parallel to the card's long edges, behind a diffuser (white printed
    or frosted plastic), all inside a matte-black shroud. Positions are `[derived]`; a curled card shifts the
    mirror point, so the bench records glare directly.
- **Light source**: 5 V high-CRI white LED strip, 4000 K. Example: 5 V USB strip, CRI above 90, 8 W per metre,
  8 mm wide, $3.98 per metre `[verified: https://superlightingled.com/90cri-dc5v-usb-320-chipsm-high-density-flexible-fcob-led-light-strip-p-3969.html, 2026-12-01 — read through a page summary; the summary gives the cut interval as 50 cm, which would not allow 100 mm pieces and must be checked before ordering]`.
  Two 100 mm pieces draw about 1.6 W, 0.32 A at 5 V `[derived]`.
- **Why controlled light matters**: a card-scanning vendor reports dim, uneven or glaring light making shiny
  finishes read as plain cards `[verified: https://www.ludex.com/blog/trading-card-university/how-lighting-affects-trading-card-scan-accuracy-in-ludex/, 2026-12-01 — one vendor's single example, not data]`.
  Foil is not catalogued (R5) but foil cards will still pass through and must be identified.

## Consequences

- **`mech` / `cad`**: reserve a clear, dark volume under the held card: 110 mm lens-to-card (fallback 60 mm), plus
  about 15 mm for board and mount, and at least 130 mm wide for the two strips. The card must be presented flat,
  face down, at the same height every time to within about ±2.5 mm. Nothing may cross the view while the picture
  is taken.
- **`elec`**: the camera's flat cable is the open problem. The Pi 4 uses the 15-pin socket; the stock cable is
  150 to 200 mm `[verified: product brief says 200 mm; https://thepihut.com/products/raspberry-pi-camera-module-3 says 150 mm, 2026-12-01]`
  and a 200 mm replacement is £1.30 `[verified: https://thepihut.com/collections/raspberry-pi-store/products/flex-cable-for-raspberry-pi-camera-or-display-200mm-8, 2026-12-01]`.
  A camera riding a carriage that travels about 0.6 m from a stationary Pi needs a much longer, repeatedly
  flexed cable; whether that works was **not verified**. Alternatives: the Pi rides on the picker, or the camera
  stays fixed at one photo station that the picker visits. Lights need 5 V at about 0.5 A. The control board's outputs switch 24 V, so the 5 V comes from the
  24 V rail through a step-down regulator and is switched by board output FAN1; it is never taken from the Pi
  (ADR-0005, ADR-0012; regulator chosen by T-0052).
- **`fw`**: a "photo position" (ICD-03) where the card is held still over the camera; lights on only for the shot.
- **`vision`** (T-0017): expect about 31 pixels per mm, i.e. a card about 2800 × 2000 pixels. Capture at full
  resolution with fixed focus, fixed exposure and fixed white balance so every picture is comparable.
- **`sim`** (T-0042): synthetic camera parameters — 4608 × 2592, 66° × 41°, 110 mm, card offset up to ±5 mm.
- **Revisit if**: B-001 shows the standard lens cannot hold focus at 110 mm, or glare persists with strips at
  60 mm, or `mech` cannot give 125 mm of height — then take B. If B's corners are too soft for the collector line
  as well, a fixed photo station with more room becomes the next option.

## Amendment 1 (T-0482, 2026-12-28): how a held card stands over the camera

A held card is not flat: the bellows draws its middle up and the head's peel posts hold its sides down. From a flat card on the relaxed lip
(the 112.8 mm of ICD-01 section 5), the face's middle stands **up to 4.0 mm further** from the lens (the bellows' whole stroke, with any posts) and
its lowest edge **up to 0.3 mm nearer** (3.1 mm with the posts as drawn before T-0482, bellows fully closed). The bow is at most **4.3 mm**
`[derived from assumed: lanes/mech/peel_posts.py]`. So the ±2.5 mm asked above is met only about a focus set **1.9 mm beyond** the flat card's distance:
from there the whole face lies within ±2.2 mm. Focused on the flat card, the middle of the face is 1.5 mm outside. Nothing drawn moves: the camera's focus is a
setting, and `vision` decides it. B-002 step 38 measures the closing and the hang.

## Amendment 2 (T-0508, 2026-12-29): the focus is set 2.0 mm beyond a flat card

`vision` decides what Amendment 1 left open. Over every case of `lanes/mech/peel_posts.py`, looked at over the whole face and not only at its middle and edges, a held
card's face lies **0.3 mm nearer to 4.5 mm further** than a flat card on the relaxed lip (the middle of a short end stands a little higher than the card's middle, which
Amendment 1 did not count). **The lens is focused 2.0 mm beyond the flat card: 114.8 mm, about 8.7 dioptres**, not the 1.9 mm Amendment 1 worked out nor the 9.1 dioptres of
the Decision above (110 mm) or ADR-0013's 8.9 (112.8 mm). The blur disc is then at most 1.7 px anywhere on the face, inside the 2 px this ADR allows; focused on the flat card it would be
3.1 `[derived from assumed: lanes/vision/bowed_focus.py]`. ICD-06 section 1 carries the value and how the machine finds it.
