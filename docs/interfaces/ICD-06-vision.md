# ICD-06: Vision — picture in, identification out; capture geometry and lighting

Status: Draft (T-0023, 2026-12-04; frozen at G2). **Draft, ready to freeze** (T-0208, 2026-12-09): sections 1 and 1a carry the station ADR-0013 Amendment 1 decided, its lights and its tolerances; sections 2 to 5 agree with the code (T-0181) · Owner lane: `vision` · Consumer lanes: `app`, `elec`, `mech`, `cad`, `qa`

Drafted by `sys` from ADR-0006, ADR-0013 and findings T-0016, T-0017 and T-0058. No real photograph has been taken:
B-001 does that. `vision` owns this file from here on.

## What crosses this boundary

Three things. **Outward to `mech`, `cad` and `elec`:** the geometry, light and background the photo station must
provide (sections 1 and 1a). **Inward to `app`:** one function that takes a picture and returns which printing it
shows, how sure it is, and why (sections 2 to 4). **Onto the Pi:** the recognition index, a file built in CI and
fetched by the install and by an update the user starts (section 5; `docs` writes the user's side in
`release/guide/SETUP.md` chapter 6).

## Definition

### 1. Capture geometry (what the station must provide)

| Quantity | Value | Tag |
| --- | --- | --- |
| Camera | Raspberry Pi Camera Module 3, standard lens (S-002); fallback Module 3 Wide (S-003) | [assumed] choice of ADR-0006; B-001 decides on measurements |
| View | From below, looking up at the face of the card held on the cup | [assumed] choice of ADR-0013 |
| Card | 63.5 × 88.9 mm, the larger design card of ICD-01 section 1; every "in view" and gap figure below is for it (the smaller, 63 × 88, widens each gap by 0.25 and 0.45 mm) | [assumed] ICD-01; B-004 measures |
| Where the station is | The card is held at travel height over **position 19** (column 0, rear row, level 1; 7 in the numbering by column), which has walls and no floor. The camera is in **bay 1**, the bottom-level position directly below, lens up. Neither stores cards | ADR-0013 Amendment 1 (T-0088); README conflict 4 |
| Lens to card face | **112.8 mm**: lens face at Z 30.0, card face at Z 142.8 (cad's bin frame). 110.8 to 113.7 mm on a machine whose level 1 is calibrated −2.0 to +0.9 mm off the drawing (ICD-03 `SET_LEVEL_OFFSET`): the bin, its walls and the travel height move together, the lens does not. The lens focuses from 100 mm. The fallback lens (60 mm) has no place in this station | [derived] ADR-0013 Amendment 1; `lanes/vision/station_geometry.py`; the 2.0 mm card clearance in it is [assumed] |
| Clear depth below the card | 125 mm: Z 17.8 to 142.8. The camera board's back is at Z 18.5 | [derived] ADR-0013 Amendment 1 |
| Orientation | Card's long side along the sensor's long side | [assumed] choice of ADR-0006 |
| Field at the card | 146.6 × 84.1 mm at about **30.7 pixels per mm** (31.3 to 30.5 over the offset range above), square pixels: 4608 × 2592 px with the focal length taken from the 41° vertical field. (The 66° horizontal figure would give 2.5 % more across; the two datasheet angles are rounded differently and B-001 measures the real one) | [derived] ADR-0006's figures × 112.8 / 110; `simulation/camera/camera.py` (`F_PX`) is still at 110 mm (`sim`, proposed) |
| Card position | Centred within **±1.45 mm** each way: the 0.75 mm placing budget of ICD-01 section 4 plus 0.7 mm of play in the feed tray. The whole card is in view up to 2.63 mm off centre across and 3.38 mm along; past that position 19's wall hides an edge (the old ±5 mm cannot be had through a 64.9 mm opening). Height within ±0.5 mm of the calibrated travel height (ICD-01 section 4); the fixed focus tolerates ±2.5 mm | ±1.45 [derived from assumed] ADR-0013 Amendment 1; 2.63 and 3.38 [derived] `station_geometry.py`; ±2.5 [assumed] ADR-0006 |
| Card rotation and tilt | Turned within ±2.0° in the card's plane; tilted within ±1.5° about either card axis | [assumed]: the ranges the synthetic camera draws from (`simulation/camera/camera.py`, `Degradation.yaw_deg`, `tilt_deg`) and its accuracy runs were scored on; B-001 part A measures them |
| Focus | Fixed lens position, about **8.9 dioptres** at 112.8 mm (8.8 to 9.0 over the offset range), found once at calibration on the machine's own height and stored; no autofocus per picture | [derived] ADR-0013 Amendment 1 |
| Lights | Two **75 mm** pieces of 5 V, 4000 K, CRI ≥ 90 LED strip (S-004; three 25 mm cuts, the longest that fits bay 1's 90.3 mm), parallel to the card's long edges, centred **29.9 mm** either side of the lens axis (the seat allows 29.7 to 29.9) and centred along the bay, emitting face up at Z 32.0: **110.8 mm below the card**, inside bay 1 below its wall top (Z 40.8). Over each strip a diffuser, then a linear polarising film, both films the same way round; over the lens a linear polariser turned 90° to them. 1.2 W for the pair | positions [derived] ADR-0013 Amendment 1 and cad's seats (finding T-0061); length and evenness `station_geometry.py`; polarisers [assumed] until B-001 (A5, A8) |
| Why polarisers | Each strip is mirrored on a glossy card 15.1 mm from its centre, and no place inside one pocket puts that image off the card (ADR-0013 Amendment 1). Crossed polarisers remove a mirror image wherever the strips are. Expected cost: about a sixth of the light gets through both, an exposure near 20 ms at gain 1. Foil cards through crossed polarisers are unknown | 15.1 [derived]; the light cost and exposure [assumed: 40 % through each film, 85 lm/W, f/1.8], B-001 A8 measures |
| Evenness of the light on the card | Darkest point (the corners) **0.73** of the brightest with 75 mm pieces: under half a stop. 0.71 with 50 mm pieces, 0.74 with strips the bay's whole length: length hardly matters at this distance. It falls under 0.70 only if the strips come nearer than 99 mm to the card, and bay 1's wall top keeps them 102 mm away or more | [derived from assumed]: bare Lambertian line sources, no diffuser, nothing bounced off the walls (`station_geometry.py`; the model that gave 0.37 for ADR-0006's strips 40 mm under the card, finding T-0042); B-001 A6 |
| Background and shroud | **Round the card in the picture: a dark gap, then position 19's walls in one matte grey (section 1a).** Matte black for what faces up at the card from below it (what the glossy card mirrors into the lens): bay 1, the camera's mount, the strips' surroundings. A black background cut name accuracy from 99.3 % to 92.0 % on stand-ins (finding T-0017) and to 93.5 % on real images with today's way of finding the card; section 1a says how this station finds it instead | real-image figure [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47286504729, 2026-12-04] finding T-0058; section 1a's figures [assumed] (synthetic, `lanes/vision/BACKGROUND-SWEEP.md`) |

### 1a. The background: what the camera sees round the card (T-0108; closes README conflict 8)

Written in terms of the picture, so it holds wherever the station is and whatever is in view. The **card plane** is
the card's face at the station; a distance "at the card plane" is measured there as seen from the lens (a surface
farther away must be larger by (lens to surface) / (lens to card) to cover the same part of the picture).

| Quantity | Requirement | Tag |
| --- | --- | --- |
| What counts as background | Everything in the picture that is not the card, from the card's edge out to the **window**: the card's calibrated place grown by the placement tolerance plus 2.5 mm on every side, at the card plane. The service crops each picture to the window before identifying it | 2.5 mm: with less, 81 % of stand-ins are confident against 97 % at 2.5 mm and 98 to 99 % at 4 to 9 mm `[assumed: BACKGROUND-SWEEP.md section 4]` |
| Colour | **Neutral mid-grey.** In the picture, at the exposure set at calibration, the window's background reads a median of **110 to 170 of 255, aim 140** | Black-bordered stand-ins: name right 91 % at 20, 97 % at 50 to 80, 99 to 100 % from 110 up. White-bordered: 100 % from 110 to 200, 58 % at 230 `[assumed: BACKGROUND-SWEEP.md section 1]`. The range keeps away from both ends; real white and silver borders are B-001's |
| Finish | **Matte**: no gloss, so no light source shows in it. Printed in one matte grey filament (the same spool for every printed surface in the window, the pick head's included) | [assumed] |
| Evenness | Within ±10 levels of its median across the window for today's `recog.locate`; **no limit is set once the service finds the card against the empty station** (next row) | ±10: 100 % right; ±20: 43 %; ±30 and more: 0 to 1 % `[assumed: BACKGROUND-SWEEP.md section 3]`; against the empty station, ±30 and ±45 give 100 % `[assumed: section 6]` |
| The empty station | At calibration the service photographs the station with the head parked where it holds a card but **no card**, and finds each card against that picture (the difference, scaled to the picture's brightness), with the card's calibrated place as a further candidate. So what is in view must not change between calibration and use: nothing in the window moves except the card | [assumed] design, measured on stand-ins in `BACKGROUND-SWEEP.md` sections 5 and 6; written by the task proposed in finding T-0108 |
| A band at the card's edge | Anything of another brightness touching the card's edge (a gap to a wall, the space above the card seen past its edge) is **at most 1 mm wide** at the card plane | Today's locate: 1 mm costs nothing, 2 mm halves the confident share (95 % to 51 %), 3 mm leaves 8 to 14 %, 5 mm loses the name (27 to 45 %). With the calibrated place a 3 mm band gives 78 % confident and the name right on all; against the empty station 89 % confident `[assumed: BACKGROUND-SWEEP.md sections 2, 5, 6]` |
| What stays matte black | Every surface below the card plane that faces up at the card: the camera's bay, its mount, the strips' surroundings, the shroud. The glossy card mirrors these into the lens | [assumed] ADR-0006's glare geometry |
| Room light | Kept out, as now; the background's level is set by the station's own lights | [assumed] |

For the station as ADR-0013 Amendment 1 draws it (`elec` T-0088, in review on 2026-12-09: the card held 2.0 mm above
position 19's walls, lens 112.8 mm below): the window is 19's four inner walls and lead-in, which are printed in the
grey; **and between the card's edge and the walls' narrowest edge there is a strip of about 2.9 mm across and 3.8 mm
along at the card plane, through which the camera sees whatever is above the card** (34.4 − 31.5 and 47.8 − 44.0,
from that amendment's figures `[derived]`). The head cannot fill it: a backing plate is at most the pocket's opening
(T-0068), which seen from the lens is hidden behind the card. That strip breaks the 1 mm band row. Either the card is
photographed inside 19's narrow part (its face at Z 136.5 or lower, walls 0.7 mm from the card), or the service relies
on the empty-station and calibrated-place candidates (89 % and 78 % confident on stand-ins against 95 to 99 %). Which
one is `elec`'s and `cad`'s (T-0088, T-0061); B-001 part A measures the real strip.

### 2. Identification call

In-process on the Pi: the service calls `recog.Vision(camera, index).identify()` (ADR-0008's `Vision` port: `identify`
of `camera.capture()`), or `recog.Index.identify(picture)` when it already holds the picture, then `.record()`.
`software/recognition/cli.py identify` prints the same record as one JSON line per photo, with `photo` (the file name)
in front.

Input: one picture as captured, an H × W × 3 array of 8-bit BGR, at least 64 px a side
(`recog.check_picture`); no cropping or straightening required of the caller.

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
| Its durable home | **A GitHub Release of this repository**, tag `index-YYYYMMDD` (the date in the Default Cards file's name), two assets: `index.npz` and its manifest `index.json`. A release file must be under 2 GiB, and there is no limit on a release's total size or bandwidth; GitHub's page on releases says nothing of release files expiring. A workflow artifact, where the index lives today, is kept at most 90 days on a public repository, so the one from run 47404038115 goes on 2027-03-04 | [verified: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases, 2026-12-09]; [verified: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository, 2026-12-09]; the repository is public [verified: `gh api repos/TylerGauntlett/magic-slot`, 2026-12-09] |
| The first release | Made **from the artifact of run 47404038115 before 2027-03-04**: no new pass over Scryfall's images. Until it exists, nothing on a Pi can be filled (B-001 part B included) | [derived] |
| Size | 10.9 MB today, about 106 bytes per face; new printings add well under 1 MB a year | 10.9 MB [verified: run 47404038115 above]; per face [derived]; growth [assumed]: a few thousand faces a year |
| Format | **Format 2 (decided here, not yet written): columns.** `hashes` (N × 32 bytes), one array per field, `name` as a number into a table of names, plus `format: 2` and `hash_version` inside the file. Format 1 (today's `recog.Index.save`: one JSON string of N records) stays readable, so nothing waits on format 2. Format 2 exists to bring the loaded cost down from about 103 MB to about the file's size, for the Pi that also runs the service and a full-screen browser (T-0125) | format 1 cost [verified: run 47606391664 above]; format 2's saving [assumed] until measured |
| Manifest `index.json` | `format`, `hash_version`, the Default Cards file name and its `updated_at`, `faces`, `printings`, `sha256` of `index.npz`, the `AUDIT_KEY` it was audited under and the audit's result, the URL of the run that built it, and the release it was built on top of (none for a full build) | [assumed] list; the task that writes the workflow may add fields, not remove these |
| Delivered at setup | **No step of the user's own.** The software install (`SETUP.md` chapter 2) downloads the newest release whose `format` and `hash_version` the installed software reads, checks the `sha256`, and keeps it in the service's data directory. The setup screen then shows the index's date and printing count. Without internet on the Pi, the same two files are copied in from another computer (USB stick or `scp`) and the service checks them the same way | [assumed] |
| Updated in CI | A **scheduled workflow on `main`, once a month, and on demand** (`workflow_dispatch`): reads Scryfall's bulk-data listing; if Default Cards is newer than the last release, hashes **only the faces whose id or image address is not in the last index** (a new set is hundreds of images, not 100,000), drops printings no longer in Default Cards, re-runs the renumbered-set audit with `AUDIT_KEY` set to the new file's name, scores the 1,200 test photos against the new index, and **publishes only if the audit passes and none of the test photos is confident and wrong** (TH-R1a, TH-R1b). A full rebuild happens only when `hash_version` changes (a change to `recog.hash_card`) | monthly [assumed]; the gates are TH-R1a/b [assumed in `lanes/qa/thresholds.md`] |
| Updated on the Pi | **Only when the user asks**, from the app's setup screen ("Card data: date, printings. Check for an update"). Never in the background in the MVP. The service downloads to a new file, checks `sha256`, `format` and `hash_version`, then swaps it in between two cards (never during an identification) and keeps the previous file for one step back. No catalog record is rewritten: a filed card keeps its Scryfall `id` | [assumed]; that Scryfall ids do not change across bulk files is [assumed] |
| A card newer than the index | Comes back `name_only` (another printing of a name the index holds) or `none` (a new name), **never `exact`**: the printed line names a set or number no candidate in the index prints. It is filed or rejected as section 3 says and fixed on the review screen, or re-run once the index is updated | [assumed] from T-0073's rule; not yet tested (a held-out-set test is proposed in finding T-0108) |
| Scryfall's terms | The index is a derived recognition aid (hashes, ids and the few fields that tell printings apart), not a copy of Scryfall's data or images; publishing it in a release is a judgment call recorded in finding T-0108. If Scryfall objects, the fallback is that the Pi builds its own index from the bulk file, a one-off of hours at setup | Scryfall's wording [verified in finding T-0074]; reading of it [assumed] |

## Verification

- CI: `software/recognition` tests, among them `test_icd06.py`, which reads section 2's table and holds it and the
  failure rule to the code, through the synthetic station camera; the `vision-real` workflow on real Scryfall images
  (finding T-0058).
- Background (section 1a): `python3 lanes/vision/background_sweep.py` on stand-in cards (`lanes/vision/BACKGROUND-SWEEP.md`);
  on the real station, B-001 part A photographs the empty station and reads the window's median, spread and the strip
  at the card's edge.
- Index (section 5): the release's `sha256`, checked by the install and by every update; the publishing workflow's
  audit and its 1,200-photo score.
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
