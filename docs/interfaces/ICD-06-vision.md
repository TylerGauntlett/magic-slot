# ICD-06: Vision — picture in, identification out; capture geometry and lighting

Status: **Frozen** (gate G2, 2026-12-28, R-20261228-1511-synthesizer: names, shapes, frames and pin tables change only by an ADR naming every lane affected; a bench measurement may replace an `[assumed]` value with one change-log line; tuning values stay outside the freeze: ADR-0021 decision 5, `README.md`). Before the freeze: Draft (T-0023, 2026-12-04; frozen at G2). **Draft, ready to freeze** (T-0208, 2026-12-10; kept by T-0237 and T-0258, 2026-12-13, by T-0282 and T-0294, 2026-12-22, by T-0238, 2026-12-25, and by T-0325, 2026-12-26): sections 1 and 1a carry the station ADR-0013 Amendment 1 decided, its lights and its tolerances; section 1a's way of finding the card is in `recog` and its calibration record is held to the code by a test; sections 2 to 4 agree with the code (T-0181, T-0237); section 5's paths, pins, exit codes and re-run rule are the firmware install's as built and a test holds them to it (T-0258, T-0256, T-0294). **The service's half of section 5 is built but for "Check for an update"** (T-0324, T-0341; "What the service must do"); it runs on the simulated machine, and on a Pi once the motion client and the camera adapter exist · Owner lane: `vision` · Consumer lanes: `app`, `fw`, `docs`, `elec`, `mech`, `cad`, `qa`

Drafted by `sys` from ADR-0006, ADR-0013 and findings T-0016, T-0017 and T-0058. No real photograph has been taken:
B-001 does that. `vision` owns this file from here on.

## What crosses this boundary

Three things. **Outward to `mech`, `cad` and `elec`:** the geometry, light and background the photo station must
provide (sections 1 and 1a). **Inward to `app`:** one function that takes a picture and returns which printing it
shows, how sure it is, and why (sections 2 to 4). **Onto the Pi:** the recognition index, a file built in CI, kept in a
release, put in `~/card-catalog/index/` by the firmware install (`fw`) at the pinned release, and replaced only by a
newer pin or by an update the user starts (section 5; `docs` writes the user's side in `release/guide/SETUP.md`
chapter 6).

## Definition

### 1. Capture geometry (what the station must provide)

| Quantity | Value | Tag |
| --- | --- | --- |
| Camera | Raspberry Pi Camera Module 3, standard lens (S-002); fallback Module 3 Wide (S-003) | [assumed] choice of ADR-0006; B-001 decides on measurements |
| View | From below, looking up at the face of the card held on the cup | [assumed] choice of ADR-0013 |
| Card | 63.5 × 88.9 mm, the larger design card of ICD-01 section 1; every "in view" and gap figure below is for it (the smaller, 63 × 88, widens each gap by 0.25 and 0.45 mm) | [assumed] ICD-01; B-004 measures |
| Where the station is | The card is held at travel height over **position 7** (column 0, rear row, level 1; ICD-01 section 3, numbered by column), which has walls and no floor. The camera is in **bay 1**, the bottom-level position directly below, lens up. Neither stores cards | ADR-0013 Amendment 1 (T-0088); README conflict 4 |
| Lens to card face | **112.8 mm**: lens face at Z 30.0, card face at Z 142.8 (cad's bin frame). 110.8 to 113.7 mm on a machine whose level 1 is calibrated −2.0 to +0.9 mm off the drawing (ICD-03 `SET_LEVEL_OFFSET`): the bin, its walls and the travel height move together, the lens does not. The lens focuses from 100 mm. The fallback lens (60 mm) has no place in this station | [derived] ADR-0013 Amendment 1; `lanes/vision/station_geometry.py`; the 2.0 mm card clearance in it is [assumed] |
| Clear depth below the card | 125 mm: Z 17.8 to 142.8. The camera's lowest point, the back of its cable socket, is at Z 18.7, 0.9 mm inside it | [derived] ADR-0013 Amendment 2 |
| Camera mount (as drawn, T-0217) | Four bosses **18.45 mm** tall from bay 1's floor top (Z 3.0), under the board's four 2.2 mm holes (12.5 × 21.0 mm pattern): the board's back at **Z 21.45**, the lens face at Z 30.0. The lens axis is on bay 1's centre and **6.15 mm off the hole pattern's centre**, toward the board's socket edge; the cable leaves that edge and runs over bay 1's floor to the bin's slot in front of y 128 (cad's concern; nothing of it is in view) | board, holes, depth 8.55 and socket [verified: https://pip-assets.raspberrypi.com/categories/1207-design-files/documents/RP-008153-DS-1-camera-module-3-standard-mechanical-drawing.pdf, 2026-12-11]; heights [derived] ADR-0013 Amendment 2; `cad/parts/photo_station.py` `bay_checks()` |
| Orientation | Card's long side along the sensor's long side | [assumed] choice of ADR-0006 |
| Field at the card | **150.0 × 84.3 mm** at about **30.7 pixels per mm** (31.3 to 30.5 over the offset range above), for a flat card at 112.8 mm. **A card the head holds is drawn up to the posts, 2.5 mm further away: about 30.1 pixels per mm, and that is the `px_per_mm` the station calibration is told**; it follows level 1's offset: 30.73 × 112.8 / (115.3 + offset), 30.6 to 29.8 over the offset range (`pi_camera.py` `for_height`, T-0547) (told 30.7, the outline is 2 % too large and a real card's collector line is read less often: 41 % of printings certain instead of 52 % `[computed from assumed: software/recognition/RESULTS-bowed.md]`). Square pixels: 4608 × 2592 px with the focal length taken from the 41° vertical field, so both sides come from the one px/mm. (The 66° horizontal figure would give 2.5 % more across; the two datasheet angles are rounded differently and B-001 measures the real one. *Corrected 2026-12-13, T-0237: this row said 146.6 × 84.1, which is ADR-0006's 110 mm field scaled, not 30.7 px/mm with square pixels*) | [derived] `lanes/vision/station_geometry.py` `px_per_mm()`, `field()` from ADR-0006's 4608 × 2592 px and 41°; `simulation/camera/camera.py` (`F_PX`) is still at 110 mm (`sim`, proposed) |
| Card position | Centred within **±1.45 mm** each way: the 0.75 mm placing budget of ICD-01 section 4 plus 0.7 mm of play in the feed tray. The whole card is in view up to 2.63 mm off centre across and 3.38 mm along; past that position 7's wall hides an edge (the old ±5 mm cannot be had through a 64.9 mm opening). Height within ±0.5 mm of the calibrated travel height (ICD-01 section 4); the fixed focus tolerates ±2.5 mm | ±1.45 [derived from assumed] ADR-0013 Amendment 1; 2.63 and 3.38 [derived] `station_geometry.py`; ±2.5 [assumed] ADR-0006 |
| Card rotation and tilt | Turned within ±2.0° in the card's plane; tilted within ±1.5° about either card axis | [assumed]: the ranges the synthetic camera draws from (`simulation/camera/camera.py`, `Degradation.yaw_deg`, `tilt_deg`) and its accuracy runs were scored on; B-001 part A measures them |
| Focus | Fixed lens position, about **8.7 dioptres**: focused at 114.8 mm, **2.0 mm beyond** a flat card, because the head bows the card it holds: its face lies from 0.3 mm nearer to 4.5 mm further than a flat card's 112.8 mm (ADR-0006 Amendment 2). From there the whole face is sharp, the blur disc at most 1.7 px. 8.9 to 8.6 over the offset range. Found once at calibration on the machine's own height and stored; no autofocus per picture. **How it is found:** the lens position at which the whole face of the calibration's five cards, held by the head, is sharpest, averaged over the five. **As built (T-0547, `software/service/focus.py`):** each card is photographed at 7 positions 0.13 dioptres apart round the one expected at this height, and further on while the picture still gets sharper, up to 1.04 dioptres; the peak between them is worked out. By the model it stops 2.5 to 2.9 mm beyond the flat card. The camera uses 8.7 until the first calibration (`software/service/pi_camera.py`), which leaves at most 0.34 dioptres of bow and height together `[derived from assumed]`; B-001 row A4 asks the lens for ±0.5 | [derived from assumed] `lanes/vision/bowed_focus.py`, from `lanes/mech/peel_posts.py`; T-0508 |
| Lights | Two **75 mm** pieces of 5 V, 4000 K, CRI ≥ 90 LED strip (S-004; three 25 mm cuts, the longest that fits bay 1's 90.3 mm), parallel to the card's long edges, centred **29.9 mm** either side of the lens axis (bay 1's seat allows 29.7 to 29.95: its outer face is the bay wall, T-0217) and centred along the bay, emitting face up at Z 32.0: **110.8 mm below the card**, inside bay 1 below its wall top (Z 40.8). Over each strip a diffuser, then a linear polarising film, both films the same way round; over the lens a linear polariser turned 90° to them. 1.2 W for the pair | positions [derived] ADR-0013 Amendment 1 and cad's seats (finding T-0061); length and evenness `station_geometry.py`; polarisers [assumed] until B-001 (A5, A8, A11) |
| Why polarisers | Each strip is mirrored on a glossy card 15.1 mm from its centre, and no place inside one pocket puts that image off the card (ADR-0013 Amendment 1). Crossed polarisers remove a mirror image wherever the strips are. Expected cost: about a sixth of the light gets through both, an exposure near 20 ms at gain 1. Foil cards through crossed polarisers are unknown | 15.1 [derived]; the light cost and exposure [assumed: 40 % through each film, 85 lm/W, f/1.8], B-001 A8 measures |
| Evenness of the light on the card | Darkest point (the corners) **0.73** of the brightest with 75 mm pieces: under half a stop. **With the bridge across position 7's opening (ADR-0020 Amendment 1; drawn by T-0465) 0.61**, at the corners of the rear end only: the bar keeps up to 17 % of the light off the last 14 mm there. Recognition does not notice (section 1a, "The bridge"). 0.71 with 50 mm pieces, 0.74 with strips the bay's whole length: length hardly matters at this distance. It falls under 0.70 only if the strips come nearer than 99 mm to the card, and bay 1's wall top keeps them 102 mm away or more | [derived from assumed]: bare Lambertian line sources, no diffuser, nothing bounced off the walls (`station_geometry.py`; the model that gave 0.37 for ADR-0006's strips 40 mm under the card, finding T-0042); B-001 A6 |
| Background and shroud | **Round the card in the picture: a gap, then position 7's walls in one matte mid-grey (section 1a).** Black for what faces up at the card from below it (what the glossy card mirrors into the lens): bay 1, the camera's mount, the strips' surroundings; plain black PLA will do, and the camera's pale cable may stay as it is (section 1a). A black background cut name accuracy from 99.3 % to 92.0 % on stand-ins (finding T-0017) and to 93.5 % on real images with today's way of finding the card; section 1a says how this station finds it instead | real-image figure [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47286504729, 2026-12-04] finding T-0058; section 1a's figures [assumed] (synthetic, `lanes/vision/BACKGROUND-SWEEP.md`) |

### 1a. The background: what the camera sees round the card (T-0108, T-0208; closes README conflict 8)

Written in terms of the picture, so it holds wherever the station is and whatever is in view. The **card plane** is
the card's face at the station; a distance "at the card plane" is measured there as seen from the lens (a surface
farther away must be larger by (lens to surface) / (lens to card) to cover the same part of the picture).

| Quantity | Requirement | Tag |
| --- | --- | --- |
| What counts as background | Everything in the picture that is not the card, out to the **window**: the opening the card is seen through (position 7's narrow edge, as the lens sees it) plus 2.5 mm of its wall on every side, at the card plane. In this station that is the card's calibrated place plus **5.13 mm a side across and 5.88 mm along** (73.8 × 100.7 mm: 2.63 and 3.38 mm of gap round a centred card, then 2.5 mm of wall). The window is fixed in the picture and found once, at calibration; the card moves inside it by the placement tolerance of section 1, **±1.45 mm** each way. The service crops each picture to the window before identifying it | 2.5 mm of wall: with 1.5 mm of background, 81 % of stand-ins are confident against 97 % at 2.5 mm and 98 to 99 % at 4 to 9 mm `[assumed: BACKGROUND-SWEEP.md section 4]`. Sizes [derived] `lanes/vision/station_geometry.py`. (The first rule, calibrated place + tolerance + 2.5 mm = 3.95 mm a side, would have held 1.32 and 0.57 mm of wall: mostly gap) |
| Colour | **Neutral mid-grey**, the one grey of ADR-0013 Amendment 1. In the picture, at the exposure set at calibration, position 7's walls read a median of **30 to 200 of 255** inside the window. Expected: about 60 to 86, because the walls get 0.22 (long walls) to 0.33 (end walls) of the light at the card's centre; a white print would read about 117 to 138 | Walls reading 30, 60, 80, 110 and 170: 99 to 100 % of black-bordered stand-ins confident with this station's way of finding the card (next row but two) `[assumed: BACKGROUND-SWEEP.md sections 7 to 9]`; light on the walls and the levels `[derived from assumed]` `station_geometry.py` (gamma 2.2, a card's white at 230, a grey print reflecting 0.2 to 0.3). T-0108's 110 to 170 was for today's `recog.locate` on a uniform background and no longer binds. 200: white-bordered stand-ins fell to 58 % at 230 with today's locate `[assumed: section 1]`; real white and silver borders are B-001's |
| Finish | **Matte**: no gloss, so no light source shows in it. Position 7's walls are printed in one matte grey filament (one spool for every wall surface in the window). What shows through the gap at the card's edge (the pick head's underside and above it) may be any colour and brightness: see the gap's row. *Corrected 2026-12-13, T-0237: this row asked for the head in the walls' grey, a rule for today's `recog.locate` that section 1a's way of finding the card dropped* | [assumed] |
| Evenness | **No limit in this station.** (A station relying on today's `recog.locate` alone would need the background within ±10 levels of its median) | Against the empty station, slopes of ±30 and ±45 give 99 to 100 % `[assumed: BACKGROUND-SWEEP.md section 6]`; today's locate: ±10 100 % right, ±20 43 %, ±30 and more 0 to 1 % `[assumed: section 3]` |
| How the card is found | The service offers the hash search two sets of candidates and keeps the nearest match. **(a) The calibrated place and 24 places round it**: a 5 × 5 grid of card outlines, out to the placement tolerance each way; these need nothing of the background. **(b) The difference from a picture of the empty station**, taken at calibration with the head parked where it holds a card but **no card**, scaled to the picture's brightness. So what is in view must not change between calibration and use: nothing in the window moves except the card, and the empty picture is taken again whenever the station, the head or the exposure changes | [assumed] design. **In `recog` since T-0237**: `identify(picture, station=calibration)` with the record below. Two figures, both synthetic, black border, 100 photos a row, 0 confident and wrong: **99 % confident when the calibration is perfect** (the drawn place and the exact empty picture, put in by hand; white border 52 %; with today's `recog.locate` 8 %) `[assumed: BACKGROUND-SWEEP.md section 7]`; **98 % when `recog.calibrate()` makes it from five stand-in cards**, a fresh calibration for every photo, its place 0.81 mm off on average and 1.44 mm at worst; name right 100 % in both `[assumed: section 10]`. Through such a calibration (a) alone gives 94 %, and (b) alone 98 % even from three cards `[assumed: section 10]`: **either half finds the card, and both are kept because they fail differently**. (a) carries a card (b) cannot see, one as dark as the gap; (b) carries a card further from its place than the grid spans, which a real calibration can cause (below). `test_station.py` holds each half. On the full index (102,848 faces plus the stand-ins) with pictures at the sensor's 4608 × 2592 px and a five-card calibration 1.56 mm off at the worst corner: **0.41 s a card mean, 0.47 s slowest**, 40 of 40 confident, 0 wrong, on a 4-CPU GitHub runner, not a Pi `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51000898721, 2026-12-22]` (`software/recognition/RESULTS-station.md`); CI fails over 1.0 s mean `[assumed]` or on one wrong confident answer. On the Pi: B-001 Part B, against TH-R4's 3 s mean and 6 s slowest |
| The gap at the card's edge | Between the card's edge and position 7's narrow edge the camera sees past the card, to the underside of the pick head and whatever is above it. The gap is **2.63 mm across and 3.38 mm along** round a centred card; 1.18 to 4.08 and 1.93 to 4.83 mm with the card at its tolerance; 2.61 to 2.67 and 3.36 to 3.44 mm over level 1's calibrated offset. **Its brightness is not specified**: it may read anything, as long as it is the same at calibration and in use. (A station relying on today's `recog.locate` alone would need the gap at most 1 mm wide, or reading within about 10 levels of the walls) | Gap [derived] `station_geometry.py`. A gap reading 20 or 60 against walls at 110: 99 and 100 % confident with this station's way of finding the card `[assumed: BACKGROUND-SWEEP.md sections 7, 8]`. Today's locate: a 1 mm band costs nothing, 2 mm halves the confident share, 3 mm leaves 8 to 14 % `[assumed: section 2]`; a gap reading 100 or 110 against walls at 110 gives 100 %, at 90 22 % `[assumed: section 8]` |
| The bridge | **A bar crosses the picture past the card's rear end** (ADR-0020 Amendment 1, drawn by T-0465): its side face from 50.7 to 52.9 mm from the lens axis at the card plane, its underside from there to 58.0. **It may be any colour**; the walls' grey, since it is part of the same print. The window ends 50.3 mm from the axis when the calibration is perfect, 0.35 mm short of the bar (0.13 with level 1 at +0.9), and about one calibration in three takes a sliver of it in. That is allowed: it is in the empty picture too. A wider bar costs nothing up to the width tried, 3 mm nearer the card, as far as recognition goes | Geometry [derived] `station_geometry.py` `bridge()`. Same cards and seeds without and with it: 97.5 and 97.5 % confident at `expected`, 87.0 and 86.5 % at `harsh`, name right 100 %, 0 confident and wrong `[assumed: lanes/vision/BRIDGE-SWEEP.md]` |
| What stays black | Every printed surface below the card plane that faces up at the card: the camera's bay (bay 1), its mount, the lens film's holder, the strips' surroundings. The glossy card mirrors these into the lens. **Plain black PLA will do; matte is better but not required.** Bay 1 is part of the camera bin (`bin_shell_cam`), printed black; position 7's grey walls are part of the input/output bin above it (`bin_shell_io`) | [assumed] ADR-0006's glare geometry. No strip shines on a face down there that looks up, so what a card mirrors is dim: from a plain black floor at most 0.048 of what the card's white sends back, from a matte one 0.008 `[derived from assumed]` `station_geometry.py` `cable()`. Same cards and seeds without and with the plain floor: 97.5 and 97.5 % confident at `expected`, 86.5 and 87.0 % at `harsh`; on a card mirroring as a foil does, 98.0 and 87.5 % `[assumed: lanes/vision/CABLE-SWEEP.md]` |
| The camera's flat cable | **Stays pale, not blackened and not covered.** It runs at Z 20, 10 mm below the lens face, so the camera does not see it. A flat card mirrors it from 4 to 14 mm off its long centre line, on the side the cable leaves by. On an ordinary card that adds 0.8 % of the card's white, on a foil card about 11 %. If B-001 (step 7f) shows print that cannot be read under it, it gets a black cover | Geometry and light [derived from assumed] `station_geometry.py` `cable()`. Same cards and seeds: ordinary card 97.5 and 98.0 % confident at `expected`, 86.5 and 87.0 % at `harsh`; foil 97.5 and 87.0 %; name right 100 %, 0 confident and wrong. A foil card so bowed that the image covers its whole length: 92.0 and 81.5 %, name right 99.5 and 99.0 %, still 0 confident and wrong `[assumed: lanes/vision/CABLE-SWEEP.md]` |
| Room light | Kept out, as now (the covers are on); the background's level is set by the station's own lights | [assumed] |

**The decision behind these rows (T-0208).** ADR-0013 Amendment 1 holds the card 2.0 mm above position 7's walls, so
a gap of 2.6 by 3.4 mm shows round it, where T-0108's first version of this section allowed 1 mm. Three ways to
close the difference were weighed on the same stand-ins, in the station as drawn (card within ±1.45 mm and ±2°):

| | **Chosen: the card stays at travel height; the software finds it as in "How the card is found"** | Lower the card into position 7's narrow part | Keep today's software and make the gap read like the walls |
| --- | --- | --- | --- |
| Confident, black / white border | **99 % / 53 %** | 88 % / 61 % | 100 % / not run, if gap and walls agree within about 10 levels; 22 % at 20 levels apart |
| Name right | 100 % | 100 % | 100 %; 93 % at 20 levels apart |
| Time per filed card | 0 s of motion; about 0.3 s more computing `[measured on a desktop; the Pi is B-001's]` | **+0.58 s**, 1.0 min per 100 cards: 6.33 mm down and up `[derived: movetime.move_s, machine.cfg limits assumed]` | 0 |
| What it touches | `recog.locate` and a calibration step in the service (unwritten) | `GOTO_STATION` in the firmware, the twin and ICD-03; the card enters a mouth 0.7 mm wider than itself a side while up to 1.45 mm off centre, so it meets the lead-in on about three cards in four `[derived: uniform error each way]` | A grey plate on the head above the card, reaching past the pocket's opening (the head's plate is at most the opening, T-0068, and is hidden behind the card), lit to the walls' level within 10: walls and plate get different light |
| To undo | Remove the candidates; nothing printed or wired changes | Remove the step | Reprint the head's plate |

All figures `[assumed: BACKGROUND-SWEEP.md sections 7 and 8]` (synthetic) unless tagged otherwise. The first is
chosen: it is the only one that changes nothing drawn, wired or moved, it scores highest on the stand-ins, and it
drops the limits on evenness and wall colour that the lights cannot meet under one pocket. **ADR-0013 Amendment 1
stands as written; no Amendment 2.** What would break it: a card more than 2.63 mm off centre across (an edge hidden
behind the wall; at ±4 and ±6 mm 96 and 93 % of stand-ins are still confident `[assumed: section 9]`), or a view
through the gap that differs between calibration and use. B-001 part A measures the real gap, the walls' level and
the glare (rows A9 to A11); B-002 measures where the card really hangs.

#### The station calibration record (T-0237)

What "How the card is found" needs is one record, made at calibration and handed to every identification
(`recog.StationCalibration`; `recog.calibrate(empty, with_card, px_per_mm)` makes it, `.save()` and `.load()` keep
it in one `.npz` file). Its fields, in this order (`recog.CALIBRATION_FIELDS`; `software/recognition/test_icd06.py`
reads this table and fails if it differs from the code):

| Field | Type | What it holds |
| --- | --- | --- |
| `format` | integer | 1. `load` refuses any other |
| `frame` | (height, width) px | The size of the camera picture the calibration was taken from. A picture of another size is a capture error (`recog.CaptureError`, "retake the calibration"), never an identification of the wrong part of the picture; a picture already cut to the window is accepted as it is |
| `window` | (x, y, width, height) px | The window of the background row: the card's calibrated place plus **5.13 mm a side across and 5.88 mm along** (`recog.STATION_MARGIN_MM`). Every picture is cut to it before anything else |
| `place` | 4 × 2 px, window coordinates | The card's calibrated outline: a card of 63.5 × 88.9 mm at `px_per_mm`, centred and turned as the mean of where the cards in the calibration pictures were found against the empty one |
| `tolerance_px` | number | **1.45 mm** (`recog.STATION_TOLERANCE_MM`, section 1's placement tolerance) at `px_per_mm` |
| `grid` | integer | **5**: the 5 × 5 places of (a), the calibrated place and 24 round it, out to the tolerance each way (`recog.STATION_GRID`) |
| `empty` | window-sized 8-bit BGR picture | (b)'s empty station: the head parked where it holds a card, no card, the station's lights on, the exposure set, the lens where the five cards were sharpest (T-0547) |
| `settings` | JSON object | What the pictures were taken with, keys `taken_at`, `px_per_mm`, `exposure_us`, `gain`, `lens_position`, `level_offset_mm`, `station_dx_mm`, `station_dy_mm` (`recog.CALIBRATION_SETTINGS`). `recog` reads only `px_per_mm`; the service fills the rest and compares them before each use |

**Taken** with one picture of the empty station and **five or more** of a card held at the station
(`recog.CALIBRATION_CARDS`), the card picked up afresh for each (any cards; the mean of where they hang is the place).
On the machine all of these are taken at the lens position expected for the
station's height, and give the place; then the lens goes to where the five were sharpest (section 1, "Focus") and the empty station is pictured
once more, which is the `empty` kept (T-0547). Each card hangs anywhere within ±1.45 mm and about ±2°, so the place is itself uncertain: from five cards its worst
corner is within 1.31 mm in 95 of 100 calibrations and past the grid's 1.45 mm in about 2; from the median of three, as
first written, in about 41 `[assumed: BACKGROUND-SWEEP.md section 11]`. The grid does not widen for those 2: (b) finds
the card then. `calibrate` refuses (`ValueError`, take the pictures again) a picture in which no card is found, or
one whose card is more than 3.4 mm from the middle of the others. A card's black parts do not differ from the empty
station, so a card dark at one end is seen short; `calibrate` leaves such a picture out of the mean, and refuses when they
are half or more of the pictures (T-0548). **Retaken** whenever any key of
`settings` changes (the exposure, the gain, the focus position; level 1's calibrated offset and the station's own X and Y
offset, which move the card and may move the walls in the picture, each past its tolerance below), whenever the head or anything in the window is reprinted or moved, and whenever the camera's
picture size changes (which `recog` refuses on its own). The service stores it as a file beside the catalog, named by a row
of `service_station_cal` (ICD-05 3.12), and takes it with the job "Calibrate the camera" (ICD-04 section 2, `calibrate` with
`what` `camera`): five cards from the feed tray (T-0295). Without a record, `identify` falls back to today's
`recog.locate` on the whole picture, which section 1a's gap defeats: the service must not file cards at the station
without one.

**When the station's stored offset changes (T-0325).** `station_dx_mm` and `station_dy_mm` are the station's own offset
(ICD-05 3.11, position 7), which every calibration of the whole wall writes afresh. What a change does to the picture depends
on what moved, which the service cannot tell:

| The offset changed by, across and along at once | Card alone moved, walls where they were: calibration kept | The bin moved and the card with it: calibration kept |
| --- | --- | --- |
| 0 | 99 / 86 % confident | the same |
| 0.5 mm | 99 / 89 % | 97 / 89 % |
| 1.0 mm | 99 / 87 % | 96 / 82 % |
| 2.0 mm | 100 / 86 % | **73 / 59 %** |
| 3.0 mm | 100 / 85 % | 31 / 25 % |
| 5.0 mm | not run: past the walls | 0 / 0 % |

At `expected` / `harsh`, 100 stand-ins a row, none confident and wrong `[assumed: lanes/vision/OFFSET-SWEEP.md]`. The
difference picture carries a card that moved over a station that did not: retaking gains nothing there. It does not carry a
station that moved, because then the walls differ from the empty picture too. So **each of the two counts as unchanged within
1.0 mm** and ends the calibration past it. A second calibration of the same wall differs by 0.2 mm in the median and 0.88 at
most of 92 walls, at a touch noise of 0.05 mm `[assumed: same file, section 2]`, so without the tolerance each would end it.
`level_offset_mm` counts as unchanged within 0.15 mm (T-0390); every other key ends it at any change. **What this does not
see:** a calibration of the station's bin alone does not measure the station, so after that bin is moved the whole wall is
calibrated, then the camera.

### 2. Identification call

In-process on the Pi: the service calls `recog.Vision(camera, index, station=calibration).identify()` (ADR-0008's
`Vision` port: `identify` of `camera.capture()`), or `recog.Index.identify(picture, station=calibration)` when it
already holds the picture, then `.record()`. `calibration` is the station calibration record of section 1a; without
it (`None`, the default) the card is found by `recog.locate` on the whole picture, which suits a scan or a card on a
plain background, not the station.
`software/recognition/cli.py identify` prints the same record as one JSON line per photo, with `photo` (the file name)
in front.

Input: one picture as captured, an H × W × 3 array of 8-bit BGR, at least 64 px a side
(`recog.check_picture`); no cropping or straightening required of the caller. With a station calibration the
picture must also be the size the calibration was taken at (its `frame`), or already cut to its `window`; any other
size is a failed capture (`recog.CaptureError`, rule 2 below): the camera's mode changed, so retake the calibration.

Output: one record with exactly these fields, in this order (`recog.RECORD_FIELDS`, `Result.record()`). The second
column is where the in-process `Result` keeps each value; `software/recognition/test_icd06.py` reads this table and
fails if either column differs from the code.

| Field | On `Result` | Type | Meaning |
| --- | --- | --- | --- |
| `outcome` | `outcome` | `"exact"`, `"name_only"`, `"none"` | `exact`: printing identified. `name_only`: the card name is trusted, the printing is a best guess. `none`: nothing trustworthy (section 3) |
| `id` | `card_id` | Scryfall id or null | The best printing; ICD-05's `scryfall_id` |
| `name`, `set`, `collector_number` | `name`, `set`, `collector_number` | text or null | Of that printing |
| `confident` | `confident` | boolean | The printing is certain; always equal to `outcome == "exact"` |
| `name_confident` | `name_confident` | boolean | The name is certain; always equal to `outcome != "none"` |
| `confidence` | `confidence` | number 0 to 1 | **A ranking aid, not a probability** (finding T-0017). Compare it only with thresholds `vision` publishes; never show it as a percentage |
| `reason` | `reason` | text | Why it is or is not trusted, for the review screen |
| `candidates` | `candidates` | list of Scryfall ids (text) | The printings the card may be, **best guess first and the best guess included**; `[id]` alone when the printing is certain. For the review screen; the service stores the list as JSON (ICD-05). *Corrected 2026-12-06 (T-0097): this row said a list of `{id, name, set, collector_number}` objects; the code returns bare ids, as finding T-0073 records. The service accepts either form.* |
| `hash_distance` | `distance` | integer, bits of 256, or null | Diagnostic: hash distance of the chosen printing |
| `seconds` | `timings` (summed) | number | Diagnostic: time spent finding, hashing and reading the card |

#### When it fails

The rule, stated here only:

1. **Unsure is an answer.** For every picture, `identify` returns a record. When it cannot trust the printing it
   says `name_only`; when it cannot trust the name, or finds no card (an empty station, the lights off), `none`;
   in both cases with a `reason`. The service files `name_only` for review and sends `none` to the reject tray
   (section 3).
2. **A failed capture is not an answer.** If the camera raises, times out or returns something that is not a picture
   (input rule above), `identify` raises `recog.CaptureError` and returns nothing. The service stops in `FAULT` with
   cause `sensor_failed` (ICD-04, `detail.sensor: "camera"`) and **the card stays on the cup**; it is not sent to
   the reject tray (finding T-0156). `Vision.identify` chains whatever the camera raised as the error's
   `__cause__`; a cancellation (`asyncio.CancelledError`) passes through unchanged, for the service's `cancelled`
   cause. The CLI prints such a photo as `photo` and `error` only and exits with status 1.
3. **A pipeline that breaks on a good picture is an answer, with its reason.** If recognition itself raises on a
   picture that passed the input rule (a bug, a broken OCR install), `identify` returns `outcome: "none"` with a
   `reason` that begins `recognition failed:` and names the error, so the card goes to the reject tray and the
   person sees why. Nothing else raises.

### 3. What "confident" may be trusted for

*Updated 2026-12-06 (T-0097): the table below is the first measurement, kept for the record. The printing rule it
called for has since been replaced (finding T-0073) and run against the full index (finding T-0074):*

| | Before (T-0058) | Rule replaced (T-0073) | Full index (T-0074) |
| --- | --- | --- | --- |
| Confident with the wrong printing, expected conditions | 110 of 1,200 | **0 of 1,200** | **0 of 1,200** |
| Confident and wrong, all five scenarios | 211 of 2,800 | **0 of 2,800** | — |
| Sent to review | 34.3 % | 51.5 % | 53.0 % |
| Tag | as below | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04] | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47404038115, 2026-12-04] |

So `exact` can now be trusted for the printing **on degraded scans**; 0 of 2,800 bounds the rate below roughly 0.1 %
for cards like the sample. Real camera photographs are B-001's. The review rate (53.0 %) is above the 25 % target and
near the about 50 % accepted for the MVP (TH-R2b, `lanes/qa/thresholds.md`). The rule below still holds.

First measurement, on 1,200 degraded copies of real Scryfall images under expected conditions `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47286504729, 2026-12-04]` (finding T-0058):

| | Result |
| --- | --- |
| Card **name** right | 99.8 %; 0 confident with the wrong name |
| Exact **printing** right | 88.2 % |
| Reported confident, printing wrong | 110 of 1,200 (9.2 %): promo, prerelease-stamped and "The List" versions print the same collector number and set code as the ordinary card |
| Sent to review | 412 of 1,200 (34 %) |

On that first measurement `confident` was trustworthy for the **name** and not for the printing. The contract, kept
by the replaced rule:

- The service treats `exact` as final, `name_only` as "file the card, list it for review", `none` as "reject tray".
- `vision` must return `name_only`, not `exact`, whenever more than one printing shares the collector line it read.
- Requirement R1 ("identify each to the exact printing") is met for a `name_only` card only after a person picks the printing.

### 4. Time and resources

| Quantity | Limit | Tag |
| --- | --- | --- |
| Picture | 2 s or less, mean (TH-R4) | [assumed] B-001 A7 |
| Identification on the Pi 4 | 3 s mean or less, 6 s for the slowest card (TH-R4) | [assumed] B-001 B5, `lanes/qa/thresholds.md` TH-R4; 149 ms measured on x86-64, not a Pi (finding T-0017) |
| Index on disk | 10.9 MB for 102,848 faces (hashes 3.3 MB of it) | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47404038115, 2026-12-04] (finding T-0074) |
| Index in memory, loaded | Format 1: about 103 MB resident (176 MB with the process), peak 300 MB while loading. Format 2 (section 5): 40 MB or less, peak 80 MB or less | format 1 [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47606391664, 2026-12-06]; format 2 limits [assumed], measured by the task that writes it |
| Index build, delivery, refresh | Section 5 | — |

### 5. The recognition index: where it is built, how it reaches the Pi, how it is updated (T-0108)

The index is the one file recognition needs besides its code: a 256-bit hash of every face of every English paper
printing in Scryfall's Default Cards, with the fields that tell printings apart (`id`, `name`, `set`,
`collector_number` and `recog.LINE_FIELDS`). It holds no image and no rules text.

| Question | Decision | Tag |
| --- | --- | --- |
| Where it is built | **In GitHub Actions on this repository, never on the Pi.** A first build streams about 100,000 images (10.9 GB) at Scryfall's pace, 48 minutes on four runners; on one connection the 100 ms courtesy pause alone is 2.9 hours; and the renumbered-set audit (T-0101) that keeps `exact` honest runs in CI | build figures [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47404038115, 2026-12-04]; 102,848 × 0.1 s = 2.9 h [derived] |
| Its durable home | **A GitHub Release of this repository**, tag `index-YYYYMMDD` (the date in the Default Cards file's name), two assets: `index.npz` and its manifest `index.json`. A release file must be under 2 GiB, and there is no limit on a release's total size or bandwidth; GitHub's page on releases says nothing of release files expiring. Nothing reads the workflow artifact it was first published from (run 47404038115's, gone on 2027-03-04): every job takes the newest release and checks its `sha256`, or stops | [verified: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases, 2026-12-09]; the repository is public [verified: `gh api repos/TylerGauntlett/magic-slot`, 2026-12-09] |
| The first release | **`index-20261204`**, made from the artifact of run 47404038115 by `vision-index.yml`'s publish job (T-0209): no new pass over Scryfall's images. `index.npz` 10,854,752 bytes, `index.json` 732 bytes; 101,510 printings, format 1, hash version 1 | [verified: https://github.com/TylerGauntlett/magic-slot/releases/tag/index-20261204, read with `gh api repos/TylerGauntlett/magic-slot/releases`, 2026-12-10] (finding T-0212) |
| Size | 10.9 MB today, about 106 bytes per face; new printings add well under 1 MB a year | 10.9 MB [verified: run 47404038115 above]; per face [derived]; growth [assumed]: a few thousand faces a year |
| Format | **Format 2 (decided here, not yet written): columns.** `hashes` (N × 32 bytes), one array per field, `name` as a number into a table of names, plus `format: 2` and `hash_version` inside the file. Format 1 (today's `recog.Index.save`: one JSON string of N records) stays readable, so nothing waits on format 2. Format 2 exists to bring the loaded cost down from about 103 MB to about the file's size, for the Pi that also runs the service and a full-screen browser (T-0125) | format 1 cost [verified: run 47606391664 above]; format 2's saving [assumed] until measured |
| Manifest `index.json` | As written by the publish job: `format`, `hash_version`, `bulk_file` and `bulk_updated_at` (the Default Cards file and its date), `faces`, `printings`, `names`, `eligible_faces`, `failed_faces`, `sha256` and `bytes` of `index.npz`, `audit` (`key`, the audit's `AUDIT_KEY`, named after the Default Cards file it read; `result`; and `renumbered_sets`, the `recog.RENUMBERED_SETS` it passed with), `photos` (the test photos' score: `scored`, `confident_wrong_printing`, `confident_wrong_name`, `review`), `built_by_run`, `built_on`, `published_by_run`, and `base_release` (null for a full build). A reader may rely on these; a later job may add fields, not remove or rename them. **`index-20261204` was made before the audit gate:** it has no `renumbered_sets` and its `audit.result` says the audit was not re-run | [measured: `software/recognition/index_refresh.py` `make_manifest`, run by `vision-index.yml`'s job `gate`; held by `test_icd06.py`] |
| Manifest fields the Pi reads today | `sha256`, `format`, `hash_version`, `printings`, `bulk_updated_at` and `bulk_file`, all by the install. **`bulk_updated_at` is how a re-run tells that an installed index is newer than the pin** (`bulk_file`'s date if it is missing): an index without either date is replaced by the pin | [measured: `install.sh` `index_about()` and step 6; held by `test_icd06.py`] |
| Which release is installed | **The manifest names no release tag.** The tag is `index-` and the first eight digits of the date in `bulk_file`: `default-cards-20261204100628.jsonl.gz` is `index-20261204`. The workflow makes the tag by the same rule, so it holds for every release. Two releases are compared by that date | [measured: `index_refresh.py` `release_tag`; the published `index.json` read with `gh api`, 2026-12-22] |
| Delivered at setup | **No step of the user's own on a Pi with internet.** The **firmware install**, `release/firmware/install.sh` step 6 (the one script a builder runs, `SETUP.md` chapter 3), puts the index on the Pi. It takes **exactly the pinned release**, never a newer one by itself; a newer index comes only from the service's update (below), or from a pull request that changes the pin | [measured: `install.sh` step 6; `release/firmware/README.md` step 4]; behaviour [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51015949334, 2026-12-22] |
| The pin | `release/firmware/versions.env`: `INDEX_TAG`, `INDEX_SHA256` (of `index.npz`), `INDEX_JSON_SHA256` (of `index.json`), `INDEX_FORMAT` and `INDEX_HASH_VERSION` (what the installed software reads: **format 1, hash version 1**). **All five change together, in one pull request that `fw-pi-install` tests**; `fw` makes it when `vision` publishes a release worth taking. The tag's value is `versions.env`'s to say, not this document's: a new pin of the same format and hash version changes nothing here | [measured: `versions.env`, the `INDEX_*` block; names, format and hash version held by `test_icd06.py`] |
| Checks at setup | Both files must have the pinned SHA256s. A **download** that does not is refused (exit 1); a file in `incoming/` that does not is left there and named, and the search goes on. `index.json` must name that `index.npz` in its `sha256` and carry the pinned `format` and `hash_version` (else exit 1). A refusal leaves the index in place as it was, and no half-made folder | [measured: `install.sh` `fetch_pinned()` and step 6]; refusals [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51015949334, 2026-12-22] (`test-install.sh` 6a, 6b) |
| Where it lives on the Pi | Under `~/card-catalog/`: the table "Folders on the Pi" below | — |
| One step back | Whatever replaces the pair in `index/` leaves the replaced pair in `index/previous/`, and the older pair there is dropped: one step back, never more. A re-run whose pin is the pair in `previous/` takes it from there with no download | [measured: `install.sh` step 6]; [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51015949334, 2026-12-22] (`test-install.sh` 6c, 6d) |
| How a pair is swapped in | The new `index/` is built whole beside the old one as `.index.new` (the pair, and `previous/` holding the pair it replaces), marked complete by the file `.index.ready`, then renamed in: `index/` to `.index.old`, `.index.new` to `index/`; then the marker and `.index.old` are removed. A run cut off at any point loses nothing: the next run finishes a swap that was marked, puts `.index.old` back if `index/` is missing, and drops an unmarked `.index.new`. **One lock covers it** ("The lock on the card data" below). So **the folder itself is replaced**: a reader opens the files by path and does not hold the folder | [measured: `install.sh` `swap_in()` and `finish_swap()`]; killed at each of four points [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51015949334, 2026-12-22] (`test-install.sh` 6e) |
| Offline route | A first install without the network stops before changing anything (exit 2). An installed Pi does all that needs no download; what it could not get is a `NOT DONE:` line each, the index's naming the release page (exit 3). The two files are then fetched on another computer and copied into `~/card-catalog/incoming/` (USB stick or `scp`); **the file names do not matter, the checksum decides**; the install is run again. Once a pinned file is installed its copy in `incoming/` is removed, with a line; files nothing asked for are left and named | [measured: `install.sh` steps 0 and 6, `fetch_pinned()`, `drop_installed()`]; [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51015949334, 2026-12-22] (the two "No network" steps) |
| A re-run over an index that is not the pin | **The pin is a floor** (`fw`, T-0256). An installed pair is **kept**, and the run says so, when its two files belong together, its format and hash version are the pinned ones, and its Default Cards date (`bulk_updated_at`) is later than the date in `INDEX_TAG`: a user's update survives a re-run. `CARD_CATALOG_INDEX=pinned` in the environment puts the pin in its place. Any other pair (older, of no known date, damaged, unreadable format) is replaced by the pin **if the pin can be had** (from `previous/`, `incoming/` or the release); if not, it stays where it is and the run ends with exit 3. Lowering `INDEX_TAG` therefore does not by itself take a bad newer index off a Pi | [measured: `install.sh` step 6, `index_about()`]; [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51015949334, 2026-12-22] (`test-install.sh` 6d) |
| The guide pages | Not part of recognition, delivered the same way (`install.sh` step 7): one archive, asset `GUIDE_ASSET` of release `GUIDE_TAG`, its SHA256 `GUIDE_SHA256`, all three in `versions.env`; only plain files and folders inside its own folder; unpacked whole into `~/card-catalog/guide/` with `index.html` at its top and `.release` (tag and SHA256) beside it. Swapped in as the index is, through `.guide.new`, `.guide.ready` and `.guide.old`; the pages replaced are not kept. Offline, the archive goes into `incoming/` like the index. **Release `guide-20261226`** (`guide-pages.tar.gz`, 140,297 bytes) **is pinned in `versions.env`** (T-0329); `lanes/fw/guide_pin.py` names what differs once `release/guide/` moves on, and the order point (OP-10) is not met until the pin follows; with `GUIDE_TAG` empty the install says so and leaves `guide/` as it is | release [verified: https://github.com/TylerGauntlett/magic-slot/releases/tag/guide-20261226, read with `gh api`, 2026-12-26]; [measured: `install.sh` step 7; `versions.env` `GUIDE_*`]; the pinned archive and stand-ins [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51972007978, 2026-12-26] (`test-install.sh` section 7) |
| Updated in CI | **Once a month, by itself:** `vision-index.yml` runs on `main` on the 5th at 04:23 UTC, and on demand (`action` = `refresh`; without `publish` = true that is a dry run that stops after the gates). It takes one copy of Default Cards; if that is newer than the newest release, it hashes **only new faces and faces whose picture was replaced**, carries the other hashes over, takes every other field from the new file and drops printings no longer in it. A picture counts as replaced when the number that ends its address is later than the last release's file, less a day. As a check on that, 200 kept faces drawn at random are hashed again. **It stops, red, before any gate** when there are more than 10,000 faces to hash, when more than 1% of the last index has gone from Default Cards, when more than 2% of the pictures to hash cannot be fetched, or when of the 200 kept faces more than 1% of them hash differently. **Photo gate:** 1,500 test photos against this very file, none confident and wrong (TH-R1a, TH-R1b). **Audit gate:** the renumbered-set audit, read again from the same Default Cards file, finds no set missing from `recog.RENUMBERED_SETS`; it fails too when under 95% of the audit's cards could be fetched. Past both, release `index-YYYYMMDD` is made; otherwise the last release stays as it is and the run is red. A release is never replaced or deleted. **A full rebuild** (`action` = `rebuild-full`, by hand) is needed when `hash_version` changes (a change to `recog.hash_card`) or one of the stops above is genuine; with `publish` = true it passes the same two gates. Only `main` can publish. **GitHub switches the schedule off after 60 days without activity in the repository**; it is then switched on again by hand, or the refresh started by hand | the 60 days [verified: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows, 2026-12-25]; the rest [measured: `vision-index.yml`, jobs `refresh-plan` to `release`; `index_refresh.py`; figures held by `test_icd06.py`]; a dry run on 2026-12-25 hashed 397 faces, kept 102,490 and passed both gates without publishing [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51796081063, 2026-12-25]; that the number in an address is the time its picture was replaced, and every limit in this row but TH-R1a/b's: [assumed] |
| Updated on the Pi | Only when the user asks, by the service: "What the service must do" below. **Not built** | — |
| A card newer than the index | Comes back `name_only` (another printing of a name the index holds) or `none` (a new name), **never `exact`**: the printed line names a set or number no candidate in the index prints. It is filed or rejected as section 3 says and fixed on the review screen, or re-run once the index is updated | [assumed] from T-0073's rule; not yet tested (a held-out-set test is proposed in finding T-0108) |
| Scryfall's terms | The index is a derived recognition aid (hashes, ids and the few fields that tell printings apart), not a copy of Scryfall's data or images; publishing it in a release is a judgment call recorded in finding T-0108. If Scryfall objects, the fallback is that the Pi builds its own index from the bulk file, a one-off of hours at setup | Scryfall's wording [verified in finding T-0074]; reading of it [assumed] |

#### Folders on the Pi

All under **`~/card-catalog/`**, in the home of the Pi's normal user, who runs the install and the service. Nothing in
them is root's. "Install's name" is the variable in `install.sh`.

| Path | Install's name | What it holds |
| --- | --- | --- |
| `~/card-catalog/index/` | `IDX` | The index in use: `index.npz` and `index.json`. Made by the install |
| `~/card-catalog/index/previous/` | `IDX/previous` | The pair it replaced; absent until something is replaced |
| `~/card-catalog/incoming/` | `INCOMING` | Files copied in by hand. Made by the install |
| `~/card-catalog/guide/` | `GUIDE` | The guide pages; absent until a guide release is pinned and installed |

**Names the install keeps for itself** in `~/card-catalog/`: `.index.new`, `.index.ready`, `.index.old`, `.guide.new`,
`.guide.ready`, `.guide.old`, the lock `.card-data.lock` (below), and `.staging-index` and `.staging-guide` (an earlier version's, deleted at every run).
Whatever another program leaves under one of these, the lock's file apart, is deleted, or taken for a swap to finish, by the next run of the
install. Any other name there is the service's to use (ICD-04 puts `photos/` there); the install does not touch it. Two such names
are the setup check's, not the service's: `motors-checked` and `motors-check/`, written by `release/firmware/check-motors.py` (T-0448).
[measured: `install.sh` steps 6 and 7; both tables and this list held by `test_icd06.py`]

**The lock on the card data** (T-0343): `.card-data.lock` in `~/card-catalog/`. A program takes an exclusive `flock` on this file before
it touches any `.index.*`, `.guide.*` or `.staging-*` name, `index/` or `guide/`, and keeps it until it has finished with them. The
lock is the kernel's: it is free as soon as its holder ends, however it ends, a power cut included. The file is empty, means
nothing by being there, and is never deleted. A program that starts others keeps the lock from them (`9>&-`).

- **The install** holds it from the start of step 6 until step 7 is done or it stops, downloads included. If it is taken it says so and waits
  until it is free, with no limit: a holder that dies frees it. A second install at the same time waits for the first and then finds its work done.
- **The service** holds it while it settles and reads the index, and again while it settles the guide pages. If it is taken it waits
  at most 5 s each time (10 s in all), then settles nothing and reads `index/` as it is: the pair there, or, in the moment between the
  two renames, no card data. It starts either way. An index the install puts in after that is used from the service's next start,
  **which the install sees to** (T-0356): once it has let the lock go, it restarts the unit `card-catalog` if it replaced `index/` and the unit is
  active, also when it stopped at an error after that. It leaves a stopped unit alone, and restarts nothing for the guide pages.
- It is not `service.lock`, which the service holds for as long as it runs.

[measured: `test_card_data.py`, the section on the lock: steps 6 and 7 of `install.sh` run beside `card_data`, 2026-12-26]; the service's 5 s [assumed]

#### How the install ends

| Exit | Meaning |
| --- | --- |
| 0 | Everything is in place. The index may be the pin or a newer one that was kept |
| 1 | Anything else the install itself refuses, said in a `FAIL:` line: a wrong checksum, manifest or archive; also an installed Pi without the network that lacks a system package or must move to another Klipper or Moonraker version. A program it calls that fails (`apt-get`, `git`, `pip`) ends the run this way too, whatever that program's own status was (T-0213). What was done before it stays, and running the install again carries on from there |
| 2 | Klipper or Moonraker is not installed yet and `github.com` **or** `pypi.org` cannot be reached; or both are cloned but their Python packages are not all in, and `pypi.org` cannot be reached (T-0213). Nothing was changed |
| 3 | Everything is in place except the index, the guide pages or both, which could not be had: no network, **or a download that failed with the network up** (a release or asset that is missing, a transfer that broke). One `NOT DONE:` line for each. An index that was already there still works |

[measured: `install.sh` step 0, `die()`, `fetch_pinned()` and its last lines]; 1, 2 and 3 [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51015949334, 2026-12-22]
(3 there is the no-network case). 3 with the network up and a release that does not exist, the index in place left
as it was [measured: steps 6 and 7 of `install.sh` run on their own, 2026-12-22, finding T-0294]. `pip` ending
with 3, `git` with 2 and `apt-get` with 100 each end the install with 1 and a `FAIL:` line, and `pypi.org` out of
reach with a Python environment missing ends it with 2 [measured: `test-install.sh` section 8, fw-pi-install run 51393837232, 2026-12-23]

#### What the service must do

The first four duties are built and a program runs them (T-0324, `software/service/card_data.py`; its tests, `test_card_data.py`, run the
install's own `finish_swap()` on the same leftovers and compare). The fifth is proposed (findings T-0258, T-0294 and
T-0324), and the paths and rules here are what it builds to. `software/service/serve.py` (T-0341) starts the service,
which loads the index before the machine moves and serves the guide pages and `/status` over HTTP; CI runs it on the
machine twin and the simulated camera `[measured: software/service/test_serve.py]`. **On a Pi it runs the
real machine** since T-0395 (`software/service/pi_inputs.py`; the camera's adapter is `software/service/pi_camera.py`,
T-0396), tried on stand-ins only: no real camera, pin or sensor has been read yet. The service's own install,
`release/software/install.sh` (T-0354), puts it on the Pi switched on.

| Duty | Rule | State |
| --- | --- | --- |
| Read the index | At start, first take the lock on the card data and settle a swap that was cut off, by the rule in "How a pair is swapped in" (with the lock held by another program: settle nothing). Then `index/index.npz` and `index/index.json`, opened by path. The manifest's `sha256` must be that `index.npz`'s, and its `format` and `hash_version` ones `recog` reads. If not, or with no index, **the service starts without recognition** and says there is no card data; it does not fail to start | Built: `card_data.CardData.load` (the swap: `card_data.settle`); the machine refuses to read cards without it, `pickplace.Machine._cannot_read`, ICD-04 `no_card_data` |
| Say which release is installed | ICD-04 `/status` `version.index` is the tag worked out from `bulk_file` ("Which release is installed" above), read from the file each time the index is loaded, not remembered: a re-run of the install may have changed it. Empty with no index. The setup screen shows it with the date and `printings` | Built: `card_data.CardData.load` works it out (`release_tag`), kept as `CardData.tag`; the date and `printings` are `CardData.status`, ICD-04 `card_data` |
| Fetch nothing at its own install | The service's install assumes the firmware install ran first and downloads neither the index nor the guide pages | Built: `card_data.CardData.load` and `card_data.Guide` read the folders and nothing else, and a test refuses an import that could reach a network. The service's install, `release/software/install.sh` (T-0354), takes its libraries from Debian's packages, downloads nothing else, and warns when `index/` has no index; the `service install` workflow holds it to that |
| Serve the guide pages | `guide/`, for the help link. With no `guide/index.html`, say the pages are not installed | Built: `card_data.Guide.page`, ICD-04 `GET /guide/{path}` and `guide_not_installed`, answered by `software/service/api.py` |
| "Check for an update" | **Only when the user asks**, from the setup screen ("Card data: date, printings. Check for an update"); never in the background in the MVP. Look for an `index-*` release dated later than the installed one whose `format` and `hash_version` it reads **and whose `audit.renumbered_sets` names no set missing from its own `recog.RENUMBERED_SETS`** (else the software has to be updated first: with an older list, `exact` could be wrong for that set). Download both files to a folder of the service's own under `~/card-catalog/`, **named none of the install's names above**, and check `sha256`, `format` and `hash_version`. Then, between two cards and never during an identification, take the lock on the card data and swap the pair in **exactly as "How a pair is swapped in" says, with the same three `.index.*` names**, so that either program can finish what the other left, and `index/previous/` holds the pair replaced. What `.index.ready` holds is text: the install prints it at the end of its line when it finishes the swap. Keep the published `index.json` unchanged: its `bulk_updated_at` is what makes a re-run of the install keep the update. No catalog record is rewritten: a filed card keeps its Scryfall `id` | Not built: `app`, proposed. That Scryfall ids do not change across bulk files is [assumed] |

## Verification

- CI: `software/recognition` tests, among them `test_icd06.py`, which reads section 2's table and holds it and the
  failure rule to the code, through the synthetic station camera; the `vision-real` workflow on real Scryfall images
  (finding T-0058).
- Background (section 1a): `python3 lanes/vision/background_sweep.py` on stand-in cards (`lanes/vision/BACKGROUND-SWEEP.md`),
  `lanes/vision/bridge_sweep.py` with and without the bridge (`lanes/vision/BRIDGE-SWEEP.md`), and
  `lanes/vision/offset_sweep.py` with the station's place moved (`lanes/vision/OFFSET-SWEEP.md`; `test_station.py` runs a short one in CI);
  on the real station, B-001 part A photographs the empty station and reads the window's median, spread and the strip
  at the card's edge.
- Index (section 5): `test_icd06.py` reads section 5 and holds its folders, reserved names, pin names, format, hash
  version, exit codes, manifest fields and tag rule to `install.sh`, `versions.env` and `vision-index.yml`, and refuses a
  citation by line number; `vision-real` runs it when any of these files changes. What the install does is tested by
  `test-install.sh` (`fw-pi-install`); what the service does with it by `software/service/test_card_data.py` (`service`). The release's `sha256` is checked by the install; the publishing workflow scores
  1,500 photos and re-runs the audit (T-0238). `test_index_refresh.py` tests the refresh and both gates on stand-in
  faces, `test_index_workflow.py` who may write, what is pinned and when a release is made.
- Bench: B-001 part A (geometry, glare, focus, background), part B (accuracy and time on the Pi, with the index from
  the release).
- Thresholds: `lanes/qa/thresholds.md` TH-R1a, TH-R1b, TH-R2a, TH-R2b, TH-R3 to TH-R5 (TH-R1 and TH-R2 were split by T-0090).

## Change log

- 2026-12-04, T-0023: first draft.
- 2026-12-06, T-0097 (sys, for `vision`): `candidates` corrected to the code's bare ids; section 3 gains the results of T-0073 and T-0074; five Tag cells given an evidence tag; threshold names updated. No behaviour changed.
- 2026-12-09, T-0108 (`vision`): section 1a, the background in the picture (colour, finish, window, band, the empty
  station; closes conflict 8); section 5, the recognition index (built in CI, kept in a GitHub Release, fetched by the
  install, updated monthly in CI and on the Pi when the user asks; format 2 by columns); section 4's index rows point to
  it. The code does not yet crop to the window, find the card against the empty station or read format 2: finding
  T-0108 proposes the tasks.
- 2026-12-09, T-0181 (`vision`): section 2 rewritten against the code. The record's fields are the code's
  (`recog.RECORD_FIELDS`; `name_confident` added, which the CLI already printed; `hash_distance` and `seconds` split
  into two rows), with the in-process `Result` name beside each, and a test reads the table. The failure rule is
  stated once ("When it fails"): unsure is an answer; a failed capture raises `recog.CaptureError` and the service
  stops in `FAULT` (`sensor_failed`) with the card held (T-0156), replacing "a camera failure is `outcome: "none"`";
  a pipeline error on a good picture is `none` with its reason. Section 1: the field is about 146 × 82 mm at
  31.5 px/mm; rotation and tilt tolerances added `[assumed]`. Section 4: the 6 s slowest-card limit. Status names
  what is left: section 1 (T-0208).
- 2026-12-10, T-0208 (`vision`; line added by T-0237, the run wrote none): section 1 rewritten for the station of
  ADR-0013 Amendment 1 (112.8 mm, 30.7 px/mm, the strips and polarisers, ±1.45 mm); section 1a's window, gap and
  "How the card is found"; marked ready to freeze.
- 2026-12-11, T-0269 (`cad`; line added by T-0237, the run wrote none): section 1's camera mount row (bosses 18.45 mm,
  board's back Z 21.45, lens 6.15 mm off the hole pattern), the clear-depth row and the strip seat's 29.7 to 29.95 mm.
- 2026-12-13, T-0237 (`vision`): section 1a's way of finding the card is now `recog`'s (`StationCalibration`,
  `calibrate`, `identify(..., station=)`), measured as written on the stand-ins (100 % confident, black border) and
  timed on the full index in CI (0.41 s a card, not a Pi); new "The station calibration record" (fields, when taken
  and retaken), held to the code by `test_icd06.py`; section 2's call takes the calibration, and a picture of another
  size than it was taken at is a failed capture. Corrected: the field (150.0 × 84.3 mm, not 146.6 × 84.1); the
  Finish row no longer asks for the head in the walls' grey; section 5 scores 1,500 test photos and names the
  workflow's `action` input; the desktop timing tagged `[measured: …]` replaced by the CI one. Still ready to freeze.
- 2026-12-13, T-0258 (`vision`): section 5 states the index's delivery as built by T-0212. "Delivered at setup" no
  longer says the software install takes the latest index it can read: the firmware install takes exactly the release pinned in
  `release/firmware/versions.env` (five `INDEX_*` values, changed together). New rows: the pin, the checks at setup,
  where it lives on the Pi (`~/card-catalog/index/`, `index/previous/`, `incoming/`, `guide/`), one step back, the
  offline route (exit 2 and 3, `incoming/`, the checksum decides), a re-run over a newer index (open, T-0256) and the
  guide pages (none published, `GUIDE_TAG` empty). "The first release" names `index-20261204`; the manifest row lists
  the fields the publish job writes; "Updated on the Pi" writes to the same paths. Each row points at the file that
  implements it. Still ready to freeze.
- 2026-12-11, T-0269 (`cad`; line added by T-0274): section 1 took the station as drawn: the "Camera mount" row (bosses 18.45 mm,
  board's back Z 21.45, lens axis 6.15 mm off the holes), the clear-depth row's lowest point (socket back, Z 18.7) and the
  strip seat's range (29.7 to 29.95 mm). Nothing optical changed.
- 2026-12-22, T-0274 (`cad`): the camera mount row says the cable runs over bay 1's floor, not on it (ADR-0013
  Amendment 3). Nothing optical changed.
- 2026-12-22, T-0282 (`vision`): "How the card is found" gives two figures and what each assumes (99 % confident with a
  perfect calibration, 98 % through `recog.calibrate()` on five stand-in cards) and says what each half of the method
  is for; the calibration is taken from **five or more** cards and their mean (was three or more, the median), with how
  far off that leaves the place and what `calibrate` refuses; timing from the CI run of this change. The record's
  fields and the call are unchanged. Still ready to freeze.
- 2026-12-22, T-0294 (`vision`): section 5 made true of what is built and marked where it is not. New tables: the
  folders and the names the install keeps for itself, how the install ends (exit 0 to 3, wider than stated before), and
  what the service must do (none of it built; one proposed `app` task). The re-run row is closed with `fw`'s rule
  (T-0256): the pin is a floor, a newer index is kept, `CARD_CATALOG_INDEX=pinned` overrides. New rows: the manifest
  fields the Pi reads, `bulk_updated_at` among them; how the installed release is known (`bulk_file`'s date); how a pair
  is swapped in, which the service's update must follow. Corrected: the index's home is the release, not an artifact;
  copies in `incoming/` are removed once installed; guide release `guide-20261213` exists and is not pinned yet (T-0299);
  the monthly refresh is not built (T-0238). Citations are by step or function. `fw` and `docs` are consumer lanes. No
  path, pin name or field was renamed. Still ready to freeze.
- 2026-12-22, T-0324 (`app`): section 5's first four duties of the service are built (`software/service/card_data.py`);
  their State cells name the functions. No rule changed.
- 2026-12-23, T-0341 (`app`): the service has a program and an HTTP server (`software/service/serve.py`, `api.py`), so the
  first four duties run, in CI on the simulated machine; what a Pi still lacks is named. No rule changed.
- 2026-12-23, T-0354 (`app`): the service's own install exists (`release/software/install.sh`) and keeps to "Fetch nothing at
  its own install". No rule, path or name changed.
- 2026-12-24, T-0396 (`vision`): the camera adapter for the Pi exists (`software/service/pi_camera.py`). It gives section 1's
  picture and fails by rule 2 of "When it fails". It also keeps the white balance fixed, at the strips' 4000 K where the
  camera allows it, so that a card's colours do not shift the next picture's. No rule, field or name changed.
- 2026-12-25, T-0448 (`fw`, added in review): "Folders on the Pi" names the two entries the setup check of the motors writes. No rule or path changed.
- 2026-12-26, T-0468 (`vision`): the bridge across position 7's opening. Section 1's evenness is 0.61 with it (0.73 without), and
  section 1a gains its row: any colour, no change to the window or to how the card is found. Still ready to freeze.
- 2026-12-26, T-0325 (`vision`): `settings` gains `station_dx_mm` and `station_dy_mm`, each unchanged within 1.0 mm, and section
  1a says why ("When the station's stored offset changes"). It also says where the service keeps the record and how it is
  taken, as built. ICD-04's `changed` and ICD-05 3.12 name the two keys. No other field changed. Still ready to freeze.
- 2026-12-25, T-0238 (`vision`): "Updated in CI" describes the monthly refresh as built: what it hashes, what stops it, the
  photo gate and the audit gate. The manifest's `audit` gains `renumbered_sets` (a field added, none renamed), and the
  service's "Check for an update" refuses an index that names a set its own software does not know. The measuring job no
  longer falls back to an unchecked artifact. Nothing on the Pi's side that is built changed. Still ready to freeze.
- 2026-12-26, T-0329 (`fw`): "The guide pages" names the release pinned now, `guide-20261226`, and the check that says when it
  falls behind the guides. No rule, path or pin name changed. Still ready to freeze.
- 2026-12-26, T-0343 (`fw`): section 5 gains the lock on the card data, `.card-data.lock`: the install and the service both take it before
  they touch the dotted names, so a service start can no longer break a running install. The swap's names and order did not
  change. Still ready to freeze.
- 2026-12-27, T-0356 (`fw`): "The lock on the card data" says that the install restarts a running service after it replaced the index.
  Nothing the service has to do changed. Still ready to freeze.
- 2026-12-28, T-0474 (`vision`), after the freeze: what the card mirrors from below must be black, no longer *matte* black, and section 1a gains
  a row for the camera's flat cable: it stays pale. Section 1a also says which bin is black and which is grey. No name, shape, frame or field changed.
- 2026-12-29, T-0508 (`vision`), after the freeze: section 1's row "Focus" moves from a flat card's 8.9 dioptres to 8.7, 2.0 mm beyond it, for a card the
  head has bowed, and says how the calibration finds it (`app` builds that). Row "Field at the card" gives
  the pixels per mm of a held card, 30.1, for `px_per_mm`. Tuning values; no name, shape, frame or field changed.
- 2026-12-31, T-0548 (`vision`): section 1a, "Taken": a sentence on cards that are black at one end, which `calibrate` leaves out of the mean instead of refusing the set. No field, name or tolerance changed.
- 2026-12-31, T-0547 (`app`), after the freeze: section 1's rows "Field at the card" and "Focus" say what the service now does (the scale follows level 1's
  offset; how the focus is searched), and section 1a that the `empty` kept is taken at the focus found. No name, shape, frame or field changed.
