# ICD-01: Mechanical — frames, pocket grid, envelopes

Status: Draft (T-0023, 2026-12-04; amended by T-0166, 2026-12-05, for ADR-0027, by T-0094, 2026-12-06, and by T-0177, 2026-12-09; frozen at G2) · Owner lane: `mech` · Consumer lanes: `cad`, `fw`, `sim`, `app`, `elec`, `vision`, `docs`

Drafted by `sys` from ADR-0003, ADR-0012, ADR-0013, ADR-0015, ADR-0016 and findings T-0057 and T-0064. Nothing here
is measured on hardware. Where those documents disagree, this draft picks one value and
[`README.md`](README.md) lists the conflict. `mech` owns this file from here on and may reshape it before G2.

## What crosses this boundary

Where things are: the frames every lane measures in, the pocket grid and its numbering, the travel of each axis,
and the space each part must stay inside. `cad` draws to it, `fw` and `sim` move in it, `app` addresses pockets by it.

## Definition

### 1. Frames

Two frames, both right-handed, millimetres. **Use the bin frame for parts and the motion frame for moves.**

| Frame | X | Y | Z | Used by |
| --- | --- | --- | --- | --- |
| **Bin frame** (ADR-0016) | Along the wall, 0 at the left edge of the first storage bin, increasing to the right. The lift tower is at negative X | 0 at the **inside of the bins' front wall** (the user's side), increasing to the back; the outside front face is at −3, pockets end at 194, the back panel is 241 to 244 (ADR-0016 Amendment 1) | 0 at the underside of the bottom bins, increasing upward. The base module is at negative Z | `cad`, `mech`, drawings, guides |
| **Motion frame** (firmware) | Track. 0 at the well centre (home), increasing to the right | Reach. 0 with the head at the **corridor end** of the beam (home), increasing toward the front | Lift. 0 at the lift's home switch, increasing upward | `fw`, `sim`, `app` |

Axis letters are fixed: **X = track, Y = reach, Z = lift** (finding T-0015: `PROBE` moves Z, so Z must be the lift).

Conversion `[derived]` from the [assumed] sizes in section 2:

| Motion | = | Working |
| --- | --- | --- |
| X_motion | X_bin + 37 | well centre is 37 mm left of the first bin's edge (ADR-0016) |
| Y_motion | 155.5 − Y_bin | the head travels from Y_bin 155.5 (10 mm behind the rear-row centre) to 38.5 (10 mm in front of the front-row centre) |
| Z_motion | b − (100 × (L − 1) + 84.1), for a wall of L levels; b is the underside of the beam band in Z_bin | Z_motion is 0 where the lift's upward home switch trips at the top of the tower (ADR-0020); a level's travel height is 1.0 under the top level's trip, so the top level travels at b = 100 × (L − 1) + 83.1 (section 4) and Z_motion −1.0. Nominal: the switch is set by hand (ADR-0016 Amendment 4, slotted ±1.5) and each level is calibrated |

### 2. Pocket grid

| Quantity | Value | Tag |
| --- | --- | --- |
| Design card, for anything a card goes into | 63.5 × 88.9 mm | [assumed] ADR-0012; B-004 measures |
| Design card, for anything that must stay inside the card | 63 × 88 mm | [verified: https://mtg.wiki/page/Card, 2026-12-01] via ADR-0012 |
| Card thickness | 0.3048 mm | [verified: https://mtg.wiki/page/Card, 2026-12-01] via ADR-0003 |
| Storage bin outside, W × D × H | 216 × 247 × 100 mm (Y_bin −3 to 244: 3 front wall + 194 pockets + 47 corridor + 3 back panel) | [measured: cad lock, finding T-0067]; ADR-0016 Amendment 1 (was 244, which left out the front wall: conflict 17) |
| Pockets per bin | 3 across (X) × 2 deep (Y), one layer | [assumed] ADR-0003 |
| Column pitch (X) | 72 mm | [derived] 216 ÷ 3 |
| Row pitch (Y) | 97 mm | [derived] 194 ÷ 2 |
| Level pitch (Z) | **100 mm** | [assumed] ADR-0016; was 90 in ADR-0003 (README, conflict 1) |
| Pocket opening | card + 0.7 mm clearance per side; 2.5 mm lead-in at 30° | [assumed] finding T-0057 |
| Pocket floor above the bin's underside | 3.0 mm | [assumed] ADR-0003 |
| Pocket wall top above the bin's underside | 40.8 mm | [measured: finding T-0057, on the CAD solid] |
| Pocket capacity | 100 cards (30.5 mm) | [assumed] ICD-05 section 3.2 |
| Tray pocket floor above the bin's underside | 4.8 mm (3.0 bin floor + 0.2 gap + 1.6 tray floor): a tray's pile sits **1.8 mm** above a storage floor. One number for the drawn tray and the twin (`TRAY_FLOOR_RISE_MM`) | [measured: cad/parts/bin_shell.py `TRAY_DATUM`, finding T-0065]; was 9.0 from ADR-0016's two-stage runner (3 + 4 + 2), which the drawn tray replaced (conflict 15, T-0094) |
| Tray mouth: where a card lodged in a tray mouth reads | 36.0 mm above the tray's pile floor (wall top 40.8 − 4.8), against a full tray pile of 30.5 mm; the service's jam threshold for a tray is the midpoint, **33.25 mm**, leaving 2.75 mm each side (a storage pocket: 37.8 and 34.15, 3.65 each side) | [derived] from the rows above; `software/service/pickplace.py` `in_mouth_mm` (finding T-0092) |

**Numbering, by column (ADR-0027, T-0166).** The wall is `N` bin columns wide (2 = the starter, 3 = the MVP, at most
4). Bin columns `column` count from 0 at the tower; within a bin column the pocket `k` counts 0 to 2 from the left;
rows `row` from **0 at the rear (next to the corridor) to 1 at the front**; levels `level` from 0 at the bottom.

```
pocket_id = 12 × column + 6 × level + 3 × row + k + 1     starter: 1 to 24; MVP: 1 to 36; four columns: 1 to 48
```

A pocket keeps its number when a column is added: column `N` brings ids `12 N + 1` to `12 N + 12`. ICD-05's
`pocket_id` is this number. Pocket column `col` below is `3 × column + k`.

This is the only numbering (T-0177): the twin (`simulation/twin/params.py` `Wall`), the firmware's pocket lookup
(`machine.cfg` `_GOTO`, `CAL_TOUCH`) and the service's fixtures use it, and `simulation/twin/test_icd.py` holds the twin
to the line above. The formula that counted row by row along the whole wall is gone; an id written before 2026-12-09
(a finding, an old run log) is in that numbering and names another pocket. Note the twin's constant
`FRONT_POCKET_Y_MM` names row 0, which since ADR-0015 is the **rear** row (README, conflict 3).

Pocket centre, nominal `[derived]`:

| | Bin frame | Motion frame |
| --- | --- | --- |
| X | 36 + 72 × col, with col = 3 × column + k | 73 + 72 × col |
| Y | 145.5 − 97 × row | 10 + 97 × row |
| Z of the pocket floor | 100 × level + 3 | — (the head finds the stack by touch) |

Nominal centres are for planning and drawing only. **The machine works from a calibration (ICD-03 section 6): each
pocket's centre is found by touching its lead-in, stored per pocket in the firmware, and each level's travel height
is corrected from the measured wall tops** (finding T-0098), because a 0.2 % print error over one bin is already
0.43 mm. The lead-in (2.5 mm at 30°, finding T-0057) is therefore a calibration feature: its angle and its top edge
do not change without telling `fw`. Every pocket with a floor keeps it, tray pockets included; the station pocket is
never touched.

### 3. Reserved positions (all in bin column 0, so the same at 2, 3 and 4 columns)

| Position | Pockets | Tag |
| --- | --- | --- |
| Input/output bin | The top-left bin | [assumed] twin `ENCLOSED_ROLES` |
| Feed, retrieved, reject trays | 10, 11, 12 (top level, front row, pocket columns 0 to 2) | [assumed] same; ids [derived] from section 2 |
| Scratch | 8, 9 (top level, rear row, middle and right: what the twin and the service use until T-0196 moves them). **Decided: one per level, 2 (bottom, rear row, middle) and 8 (top, rear row, middle)**; 9 becomes storage | [assumed] ADR-0016; **decided by T-0094** (conflict 9): one per level takes 4,103 level changes in a first deck pull to 129 and 22.0 h to 18.0 h `[computed from assumed: finding T-0082, seed 0]`. The twin's `ENCLOSED_ROLES` follows in lane `sim` |
| Photo station | 7 has no floor; the camera bay takes 1 below it | [assumed] twin `STATION_POCKETS`; position not settled (README, conflict 4) |
| Storage | 29 at the MVP (36 − 5 − 2); in general 12 N − 7: 17, 29, 41 pockets at 2, 3, 4 columns | [derived] |
| Well (level change, park, home) | In the lift tower, X_bin −37 | [assumed] ADR-0016 |

**Pocket and capacity budget** `[derived from assumed]`: 6 pockets a bin, 100 cards a pocket (section 2), 85 % as
the planning fill (G0 architecture, build stage 4). Reserved: 3 trays, 2 scratch, 2 station positions (the station
and the camera bay under it), all in bin column 0, so the count reserved does not change with width.

| Wall (columns × levels) | Positions | Reserved | Storage | Cards full | Cards at 85 % | Against R6 (about 4,000) |
| --- | --- | --- | --- | --- | --- | --- |
| 2 × 2, the starter | 24 | 7 | 17 | 1,700 | 1,445 | — |
| **3 × 2, the MVP** | 36 | 7 | **29** | **2,900** | **2,465** | 62 % at 85 % |
| 4 × 2, starter + 2, the widest (ADR-0027) | 48 | 7 | 41 | 4,100 | 3,485 | met only full |
| 3 × 3, for the record: growing upward is out of scope (O-5, ADR-0027) | 54 | 7 | 47 | 4,700 | 3,995 | 5 short at 85 % |

**One scratch pocket per level does not change the count**: the wall keeps two scratch pockets, one on each level,
in place of two on the top. A third scratch pocket (one per level and a spare on top) would cost 100 cards at every
width: 40 storage pockets and **4,000 cards full, 3,400 at 85 % at four columns**, so R6 would be met full by no margin
at all. So the budget stays at two. A 3-level wall would need a third scratch pocket to keep one per level (46
storage, 3,910 at 85 %); its numbering would also need `18 × column` in place of `12 × column` (section 2), which is
one more reason it stays out of scope. RK-25 (capacity) is unchanged by this task: R6 is met at four columns only
with every pocket full (ADR-0027).

### 4. Axis travel

| Axis | Travel | Home | Tag |
| --- | --- | --- | --- |
| X track | 649 mm at the MVP; in general **216 N + 1 mm**, well centre to the last pocket column's centre: 433, 649, 865 mm at N = 2, 3, 4. The wall-end switch on the cart trips on the cap's striker 5 mm further `[assumed]`, at 216 N + 6; past the trip the cart has at least 1.18 mm before the hard stop, so `MEASURE_WALL` must stop within **0.98 mm** of the trip (it stops within 0.5) and must never reach the striker's window at travel speed (section 6) | At the well | [derived] ADR-0016, ADR-0027; `lanes/mech/section_check.py`; was 576 (README, conflict 2) |
| Y reach | 117 mm (head along the fixed beam) | Corridor end | [derived] ADR-0016; was "about 200" |
| Z lift | 141.3 mm for two levels; +100 per level. Of it, **41.3** is the travel from a level's travel height down to a touch on the last card in a pocket: the cup lip goes from 43.1 to 3.3 (39.8) and on by the switch's 1.5 mm of travel at the trip | At the top: 0 where the upward switch trips (ADR-0020) | [derived] ADR-0016, ADR-0020; `lanes/mech/section_check.py`, `cad/parts/retriever_envelope.py` `B_MIN`; was "about 160" |

**Travel height, stated once.** On level `n` (0 at the bottom) a carrying head travels with its **cup lip 43.1 mm
above that level's bin underside**: wall top 40.8 + card clearance 2.0 + one card 0.3 `[derived from assumed: section
2, ADR-0016]`. The underside of the beam band is then at `b = 100 n + 83.1` (lip + head 40.0), its top at
`100 n + 98.1`, 1.9 mm under the bin above. Every other statement reads this one: the twin's 43.1 and the cad
envelope's 43.115 (it adds the card as 0.305 and the wall as 40.81) differ by 0.015 mm, which is rounding, not
geometry; `cad/parts/retriever_envelope.py` should take the twin's constants (proposed to `cad`). ADR-0016's headroom
table (cup lip 43.1 above the underside, 40.1 above an empty floor) and the twin's lift reach of 41.3 are the same geometry: 40.1 is
lip to an empty floor, 41.3 is lift travel to a tripped touch on one card (40.1 − 0.3 + 1.5), so they differ by 1.2 mm
by definition (finding T-0079's "1.2 mm difference" is settled as no difference).

Positioning the drive must deliver: place error within **±0.75 mm** in X and Y `[assumed, ADR-0003]`; **lift within
±0.5 mm of a level's calibrated travel height** `[derived from assumed: lanes/mech/lift_tolerance.py, T-0094]` (was
±2 mm, ADR-0003, set against 56.5 mm of headroom: conflict 16). The drive's own terms (zero across homes, the level
offset's touch, nut backlash, step, 10 K of temperature) sum to 0.37 mm worst case. With ±0.5 the beam band keeps
1.03 mm to the bin above after the bin's height (TH-C1), its seat and the shelf's sag, and a held card keeps 1.5 mm
over the wall tops for its own curl and sag. **No clearance grows.** It breaks if the held card's edge hangs more
than 1.5 mm below the lip plane (B-002), the shelf sags more than 1.18 mm after calibration (B-005), or the nut's
backlash exceeds 0.23 mm (B-002 stage 2). ±2 mm would have left −0.47 mm at the ceiling. The plunge itself ends on
the switch, so it needs no lift tolerance. The pocket mouth captures a card up to 3.0 mm off centre `[measured in
CAD: finding T-0057]`.

### 5. Envelopes

| Part | Must stay inside | Tag |
| --- | --- | --- |
| Any printed part | 250 × 250 × 250 mm | CLAUDE.md constraint; CI-enforced (ADR-0004) |
| Outside width | **120 tower + 216 N + 82 cap: 634, 850, 1,066 mm** at N = 2, 3, 4 (the cap was 50: 602, 818, 1,034) | [derived from assumed] T-0166, `section_check.py` "end cap width needed" |
| Outside depth | **247 mm at the bins** (Y_bin −3 to 244); **250 at a seam post** (each joint frame's post stands 3 mm proud of the back covers, to 247); **251 over the tray lips** (the 4.0 mm lips stand in front of the input/output bin, from −7); **254 lip to post**. The footprint a shelf must hold is 254 | [measured: cad lock, findings T-0067, T-0165]; ADR-0016 Amendments 1 and 4 (was 244: conflict 17) |
| Outside height | **275 mm** for two levels: 70 base + 2 × 100 + 5 lid; +100 per level | [measured: cad lock, finding T-0124]; ADR-0018 Amendment 1 (was 273 with a 3 mm lid) |
| Corridor, clear | Y_bin 194 to 241, open bin to bin sideways and vertically | [assumed] ADR-0015, ADR-0016 |
| Mast and lift carriage | Y_bin 210 to 239; riding parts reach, along X from the mast centre, **76.8 mm toward the tower** (the lift motor, in the base) and **toward the cap 107.0 mm below Z_bin −2** (the track motor and the wall-end switch, section 6) **and 62.7 mm above it** (the NEMA 11 reach motor, ADR-0016 Amendment 3 C5). This is the one statement of the overhang; ADR-0016 and ADR-0027 point here | [derived from assumed] ADR-0016, ADR-0027 Amendment 1; `section_check.py` blocks "T-0166" and "T-0180" |
| Headroom above the wall tops, per level | 59.2 mm: 2.0 gap + 0.3 card + 40.0 head + 15.0 beam band + 1.9 spare | [derived] ADR-0016 |
| Pick head | At most 40.0 mm from the relaxed cup lip to the underside of the beam; nothing above the 15 mm band | [assumed] ADR-0016 |
| Pick head, near the cup | When the cup's switch trips, nothing on the head within 14 mm of the cup axis is lower than 5 mm above the cup lip (peel posts included), or calibration cannot touch the lead-in | [derived from assumed] finding T-0098 |
| Bins | No rail features; sides open above the wall tops over the full depth, so the beam passes from bin to bin | ADR-0016 |
| Track | Bought 2020 rail in the base, centre Y_bin 165; a second under the lid guides the mast top. **Both in pieces: 543 mm in the starter (X_bin −111 to 432), 216 mm in each add-on, each ending flush with its column's right face**; ends meet on a wedge rib 12 mm long, step ≤ 0.2 mm, gap ≤ 0.3 mm | [assumed] ADR-0027 section 2; B-006 (proposed) measures the step |
| Photo station | 125 mm clear below the card face (110 to the lens + 15); view cone 143 × 82 mm at the card; card height repeatable within ±2.5 mm | [derived] ADR-0006, ADR-0013 |
| Tray | Slides 97 mm out of the front; re-seats within ±0.7 mm (TH-Y1; design target 0.6 mm in total, ±0.3), which holds only if the lead-in passes at 2.0 mm (TH-P14); front-edge droop under 1.5 mm with 100 cards (TH-Y5) | [assumed] ADR-0015, ADR-0016; `lanes/qa/thresholds.md` (conflict 12) |
| Tube and head cable | 2.0 m; 1.40 m used on a 4 × 3 wall | [derived, loop radii assumed] ADR-0016 |

### 6. What ADR-0027 adds: the track drive and the pieces of a growing wall

All `[assumed design value]` unless tagged, each checked in `lanes/mech/section_check.py` (blocks "T-0166" and "T-0180"); nothing
is drawn yet (`cad`, T-0167). Riding parts are given from the mast centre, + toward the cap.

| Part | Envelope or rule | Tag |
| --- | --- | --- |
| Rack, one per base | A curb on the trough floor, Y_bin 180 to tooth tips at **194.0**, Z_bin −67 to −54; teeth on the rear face, module 1, **69 teeth in 216 mm** (pitch 3.1304 mm), pitch line Y_bin 193; ends at each face in the middle of a tooth gap. The tower base has none | [derived] ADR-0027 section 1 |
| Rack stub, on the end cap's base | 22 teeth (68.9 mm) from the cap's joint face; the pinion is on it whenever the mast is right of the last column's middle pocket | [derived] |
| Track motor (rides the cart) | StepperOnline 17HS15-1504S1, 42 × 42 × **39** mm, shaft down. Axis X +85.85, **Y_bin 203.62** (T-0189: rack pitch line 193 + pinion pitch radius 10 + 0.62 for the backlash below; 203 gives none); body X +64.7 to +107.0, Y_bin 182.47 to 224.77, Z_bin −42 to −3; shaft end at −66 | [verified: https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-63-74oz-in-1-5a-42x42x39mm-4-wires-w-1m-cable-connector-17hs15-1504s1, 2026-12-05] size; place [derived] |
| Pinion | KHK SS1-20A on that shaft, teeth Z_bin −65 to −55, hub above; 62.61 mm a turn | [verified: https://www.zoro.com/khk-usa-steel-spur-gears-ss1-20a/i/G604669976, 2026-12-05, via ADR-0027] |
| Backlash | 0.45 mm drawn in **the centre distance, not the teeth** (rack teeth full size, 20° basic rack `[assumed]`; the axis 0.45 / (2 tan 20°) = 0.62 mm past one pitch radius; pinion tips 0.87 mm off the rack's roots, 0.53 at the closest), 0.20 to 0.70 with the centre distance ±0.34 mm; **every pocket is approached from the same side** (without it the placing budget is not met) | [derived from assumed] |
| Tooth spacing across a seam | within ±0.15 mm | [assumed] B-006 |
| Retriever overhang from the mast centre | As section 5 ("Mast and lift carriage"): 76.8 toward the tower; toward the cap 107.0 below Z_bin −2, 62.7 above | [derived] |
| End cap | **82 mm wide** (was 50; **confirmed by T-0180, not 84**): 107.0 − 36 + 5 (trip) + 2.5 (to the hard stop) + 0.5 (motor to wall there) + 3 shell. Carries the rack stub, the striker leaf and the stop face; no rail, no socket, no wiring but the cover-loop link | [derived from assumed] |
| Striker and wall-end switch: the count | The switch **trips** 5 mm past the last pocket column (travel 216 N + 6: 438, 654, 870). Column count `N = round((T − 438) / 216) + 2` for a measured travel `T`; a remainder over ±10 mm is a fault. The trip sits within **±2.9, ±3.4, ±3.8 mm** of its nominal at 2, 3, 4 columns (a joint's 0.45 each, backlash 0.70, setting 0.2, the leaf's bend before the trip up to 1.12), inside the ±10 mm window with 5 mm to spare | [assumed] ADR-0027 section 6; tolerance [derived from assumed] |
| Wall-end switch (rides the cart) | Register row S-015's D2F hinge-lever switch, **behind the track motor**: on edge, lever toward the cap, hinge at the top. Datum (its holes' centre line) X +94.0 from the mast, in holes **slotted ±3.0 along X**; case Y_bin 230.1 to 235.9, Z_bin −14.8 to −2.0; lever tip at Z_bin −13.8, trips at X +100.8, at rest never past X +107.0. Two M2 screws along Y into a 3 mm web (Y_bin 227.1 to 230.1) on the track motor's mount. Its wires follow the motor's leads to the loop arm. 2.33 mm behind the motor's body with its axis at Y_bin 203.62 (T-0189) | [derived from assumed]; switch [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-09, via T-0129]: OP 6.8 ± 1.5, OT ≥ 0.55, FP ≤ 10, OF ≤ 0.25 N |
| Striker: a leaf | A printed leaf **2.0 mm (X) × 8 mm (Y_bin 229 to 237)** standing from the cap base's floor (Z_bin −67) to Z_bin −10, its face (lever side) **69.8 mm into the cap** from its joint face with the mast at the trip: X_bin 501.8, 717.8, 933.8 at N = 2, 3, 4. It bends 0.22 to 0.41 N/mm at the lever's tip, so the lever trips with the leaf bent at most 1.12 mm and, past the lever's 0.55 mm of overtravel, the leaf bends instead of the lever: at most 1.14 N on the lever at the hard stop (an annealed lever yields at 1.71). Bent as far as it ever goes it is 3.9 mm short of the cap's wall. Nothing else stands in the cap at Y_bin 227 to 239 below Z_bin −2 | [derived from assumed] PLA modulus ±30 % |
| Hard stop | The track motor's mount (an 8 × 8 mm bumper level with the motor's far side, X +107.0) meets a **stop face on the cap base 0.5 mm proud of its inner wall**, **2.5 mm after the trip**: the furthest the cart can ever go; the motor's body is then 0.5 mm from the wall. At assembly the switch is slid in its slots until it trips with **a 2.5 mm hex key's shank** between bumper and stop face (±0.2). It takes the track motor's 45 N stall; met at the search's 40 mm/s it is a stall and lost steps (`HOME` after), never at travel speed (56 mJ at 200 mm/s) | [derived from assumed] |
| Stopping distance for `MEASURE_WALL` | **At most 0.98 mm past the trip** (least room 1.18 mm: 2.5 set − 0.2 setting − 1.12 the leaf's bend before the trip, less 0.2 for the cart's spring). The stepped search stops within 0.5 | [derived from assumed] T-0180; fw finding T-0169 |
| Joint frame, one per column, at its right edge | One printed L, 249 × 205 mm, 20 mm wide (X): a strut in the lids' thickness (Z_bin 200 to 205, Y_bin −2 to 247) hooked into the top bin's front, on a post 20 × 6 mm (Y_bin 241 to 247) standing on the base's rear wall. Its rib in the top slot joins two top rail pieces | [derived from assumed] |
| Top rail piece of a column | Snapped to its joint frame before the frame goes on; the two are fitted as one piece, left end first under the rib of the frame before it. **It is not in the column when the base is pushed on; only the track rail joins by itself** | T-0166, judgment call |
| Cable loop | Flat on the starter's floor: fixed end X_bin 425, fixed run Y_bin 85 to 100, moving run Y_bin 138 to 153, Z_bin −67 to −50, radius 26.5 mm; one 600 mm chain serves N = 2 to 4. Moving end on an arm at X +44. An add-on base keeps the lane Y_bin 138 to 153 clear | [derived from assumed] ADR-0027 section 4 |
| Trough keep-out | **Nothing fixed stands in a base behind Y_bin 128 above Z_bin −64, except the rail, its saddles, the rack curb and the loop's lane.** The cart, lift motor and mast foot sweep to 2 mm from the rear wall | [derived] `cad/parts/retriever_envelope.py` |

## Verification

- `cad` CI: every part within 250 mm; geometry lock (`cad/manifest.lock.json`).
- `lanes/mech/section_check.py` reads `simulation/twin/params.py` and fails if a stack-up in section 5 or a figure in section 6 stops fitting.
- To add at F2: one test that the twin's pocket coordinates equal section 2 of this file, so the numbers cannot drift.
- Bench: B-002 steps 21 and 22 (placing), 23 to 25 (tray); B-003 (print accuracy); B-004 (card size).

## Open in this draft

Photo-station position (conflict 4, T-0088); the base module's internal layout as drawn (T-0089 placed it, T-0183
draws it); access to a jammed pocket mouth and a card dropped in the corridor (ADR-0018; the covers are not yet
listed here). Closed since the first draft: Z home (ADR-0020), scratch pockets (one per level, T-0094), depth, tray
floor and lift tolerance (T-0094). Each is in [`README.md`](README.md).

## Change log

- 2026-12-04, T-0023: first draft.
- 2026-12-05, T-0166 (ADR-0027): numbering by column (the along-the-wall formula kept beside it until the twin follows); reserved ids in both numberings; X travel as 216 N + 1 and the
  striker; outside width with an 82 mm cap (was 50); rails in 543 and 216 mm pieces; new section 6 (rack, track
  motor, pinion, cap stub, joint frame, cable loop, trough keep-out). Still Draft: nothing in section 6 is drawn,
  the twin still numbers along the wall (T-0163), and T-0094's items (depth, height, tray floor, lift tolerance,
  scratch pockets) are untouched.
- 2026-12-06, T-0094: bin frame's front face at −3 and back panel 241 to 244; bin outside 216 × 247 × 100; outside
  depth as four figures (247 bins, 250 post, 251 tray lips, 254 lip to post) and height 275 (were 244 and 273);
  tray floor **4.8 mm**, the drawn tray's (was 9.0), with the tray mouth and its jam threshold; calibration wording
  per pocket by touch on the lead-in (finding T-0098) and the head's near-cup envelope; scratch pockets one per level,
  2 and 8 by column (were 8 and 9, both on top); the pocket and capacity budget for 2, 3 and 4 columns and a 3 × 3
  wall; Z conversion from the top switch (ADR-0020); travel height stated once (cup lip 43.1 over the level's
  underside) and the 41.3 / 40.1 mm figures reconciled; **lift tolerance ±0.5 mm at travel height** (was ±2 mm);
  the tray row's stale `qa` note dropped. Conflicts 9, 12, 15, 16, 17 settled (README).
- 2026-12-09, T-0177: one numbering. The along-the-wall formula and its ids in section 3 are deleted now that the
  twin, `machine.cfg` and the service's fixtures number by column. Section 3's scratch row states the two pockets in
  use today (8, 9) beside the decided pair (2, 8) until T-0196 moves the twin.
- 2026-12-10, T-0180: the wall-end switch (behind the track motor, slotted, set with a 2.5 mm hex key), the striker as
  a printed leaf, the hard stop 2.5 mm past the trip and `MEASURE_WALL`'s stopping distance (0.98 mm) in section 6 and
  the X row; the cap confirmed at 82 mm; the overhang stated once in section 5 (107.0 below Z_bin −2 on the cap side,
  62.7 above, 76.8 toward the tower).
