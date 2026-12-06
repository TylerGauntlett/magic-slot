# ICD-01: Mechanical — frames, pocket grid, envelopes

Status: Draft (T-0023, 2026-12-04; amended by T-0166, 2026-12-05, for ADR-0027; frozen at G2) · Owner lane: `mech` · Consumer lanes: `cad`, `fw`, `sim`, `app`, `elec`, `vision`, `docs`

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
| **Bin frame** (ADR-0016) | Along the wall, 0 at the left edge of the first storage bin, increasing to the right. The lift tower is at negative X | 0 at the bins' **front face** (the user's side), increasing to the back; pockets end at 194, the back face is 244 | 0 at the underside of the bottom bins, increasing upward. The base module is at negative Z | `cad`, `mech`, drawings, guides |
| **Motion frame** (firmware) | Track. 0 at the well centre (home), increasing to the right | Reach. 0 with the head at the **corridor end** of the beam (home), increasing toward the front | Lift. 0 at the lift's home switch, increasing upward | `fw`, `sim`, `app` |

Axis letters are fixed: **X = track, Y = reach, Z = lift** (finding T-0015: `PROBE` moves Z, so Z must be the lift).

Conversion `[derived]` from the [assumed] sizes in section 2:

| Motion | = | Working |
| --- | --- | --- |
| X_motion | X_bin + 37 | well centre is 37 mm left of the first bin's edge (ADR-0016) |
| Y_motion | 155.5 − Y_bin | the head travels from Y_bin 155.5 (10 mm behind the rear-row centre) to 38.5 (10 mm in front of the front-row centre) |
| Z_motion | Z_bin − Z_home | Z_home is set when the lift's home position is drawn; open (README, conflict 6) |

### 2. Pocket grid

| Quantity | Value | Tag |
| --- | --- | --- |
| Design card, for anything a card goes into | 63.5 × 88.9 mm | [assumed] ADR-0012; B-004 measures |
| Design card, for anything that must stay inside the card | 63 × 88 mm | [verified: https://mtg.wiki/page/Card, 2026-12-01] via ADR-0012 |
| Card thickness | 0.3048 mm | [verified: https://mtg.wiki/page/Card, 2026-12-01] via ADR-0003 |
| Storage bin outside, W × D × H | 216 × 244 × 100 mm | [assumed] ADR-0016 (ADR-0015 had 90 high) |
| Pockets per bin | 3 across (X) × 2 deep (Y), one layer | [assumed] ADR-0003 |
| Column pitch (X) | 72 mm | [derived] 216 ÷ 3 |
| Row pitch (Y) | 97 mm | [derived] 194 ÷ 2 |
| Level pitch (Z) | **100 mm** | [assumed] ADR-0016; was 90 in ADR-0003 (README, conflict 1) |
| Pocket opening | card + 0.7 mm clearance per side; 2.5 mm lead-in at 30° | [assumed] finding T-0057 |
| Pocket floor above the bin's underside | 3.0 mm | [assumed] ADR-0003 |
| Pocket wall top above the bin's underside | 40.8 mm | [measured: finding T-0057, on the CAD solid] |
| Pocket capacity | 100 cards (30.5 mm) | [assumed] ICD-05 section 3.2 |
| Tray pocket floor above the bin's underside | 9.0 mm (3 floor + 4 runner + 2 tray) | [assumed] ADR-0016 |

**Numbering, by column (ADR-0027, T-0166).** The wall is `N` bin columns wide (2 = the starter, 3 = the MVP, at most
4). Bin columns `column` count from 0 at the tower; within a bin column the pocket `k` counts 0 to 2 from the left;
rows `row` from **0 at the rear (next to the corridor) to 1 at the front**; levels `level` from 0 at the bottom.

```
pocket_id = 12 × column + 6 × level + 3 × row + k + 1     starter: 1 to 24; MVP: 1 to 36; four columns: 1 to 48
```

A pocket keeps its number when a column is added: column `N` brings ids `12 N + 1` to `12 N + 12`. ICD-05's
`pocket_id` is this number. Pocket column `col` below is `3 × column + k`.

**Until the twin, the service and the demo follow (T-0163, T-0170, T-0171), they number along the whole wall**, row by
row, for a wall `C` pocket columns wide, and `simulation/twin/test_icd.py` holds them to this line:

```
pocket_id = level × (2 × C) + row × C + col + 1          MVP: C = 9, ids 1 to 36
```

The task that moves the twin to numbering by column deletes this second formula and the old ids in section 3. Note the twin's constant `FRONT_POCKET_Y_MM` names row 0, which since ADR-0015 is the **rear** row (README, conflict 3).

Pocket centre, nominal `[derived]`:

| | Bin frame | Motion frame |
| --- | --- | --- |
| X | 36 + 72 × col, with col = 3 × column + k | 73 + 72 × col |
| Y | 145.5 − 97 × row | 10 + 97 × row |
| Z of the pocket floor | 100 × level + 3 | — (the head finds the stack by touch) |

Nominal centres are for planning and drawing only. **The machine works from a calibration table** (an offset per
pocket column, in X and in Y, and per level, recorded on the built machine: ADR-0003, `lanes/app/RECORD.md`), because a 0.2 % print error
over one bin is already 0.43 mm.

### 3. Reserved positions (all in bin column 0, so the same at 2, 3 and 4 columns)

| Position | Pockets | Tag |
| --- | --- | --- |
| Input/output bin | The top-left bin | [assumed] twin `ENCLOSED_ROLES` |
| Feed, retrieved, reject trays | 28, 29, 30 (along-the-wall numbering, MVP; top level, front row, columns 0 to 2). **By column: 10, 11, 12** | [assumed] same; ids by column [derived] |
| Scratch | 20, 21 (along the wall). **By column: 8, 9** | [assumed] same; ADR-0016 asks for one per level instead (README, conflict 9) |
| Photo station | 19 has no floor; the camera bay takes 1 below it (along the wall). **By column: 7 and 1** | [assumed] twin `STATION_POCKETS`; position not settled (README, conflict 4) |
| Storage | 29 at the MVP (36 − 5 − 2); in general 12 N − 7: 17, 29, 41 pockets at 2, 3, 4 columns | [derived] |
| Well (level change, park, home) | In the lift tower, X_bin −37 | [assumed] ADR-0016 |

### 4. Axis travel

| Axis | Travel | Home | Tag |
| --- | --- | --- | --- |
| X track | 649 mm at the MVP; in general **216 N + 1 mm**, well centre to the last pocket column's centre: 433, 649, 865 mm at N = 2, 3, 4. The wall-end switch on the cart meets the cap's striker 5 mm further `[assumed]`, at 216 N + 6, and stops within 1 mm | At the well | [derived] ADR-0016, ADR-0027; `lanes/mech/section_check.py`; was 576 (README, conflict 2) |
| Y reach | 117 mm (head along the fixed beam) | Corridor end | [derived] ADR-0016; was "about 200" |
| Z lift | 141.3 mm for two levels; +100 per level | Open | [derived] ADR-0016; was "about 160" |

Positioning the drive must deliver: place error within **±0.75 mm** in X and Y, lift within **±2 mm** to enter a
level `[assumed, ADR-0003]`. The pocket mouth captures a card up to 3.0 mm off centre `[measured in CAD: finding T-0057]`.

### 5. Envelopes

| Part | Must stay inside | Tag |
| --- | --- | --- |
| Any printed part | 250 × 250 × 250 mm | CLAUDE.md constraint; CI-enforced (ADR-0004) |
| Outside width | **120 tower + 216 N + 82 cap: 634, 850, 1,066 mm** at N = 2, 3, 4 (the cap was 50: 602, 818, 1,034) | [derived from assumed] T-0166, `section_check.py` "end cap width needed" |
| MVP outside, depth and height | 244 × 273 mm (194 + 50; 70 base + 2 × 100 + 3 lid). Depth and height are T-0094's to restate (drawn: 247 and 275); each joint frame's post stands 3 mm proud of the back covers | [derived from assumed] ADR-0016 |
| Corridor, clear | Y_bin 194 to 241, open bin to bin sideways and vertically | [assumed] ADR-0015, ADR-0016 |
| Mast and lift carriage | Y_bin 210 to 239; riding parts reach 76.8 mm toward the tower and **107.0 mm toward the cap** along X from the mast centre (the track motor, section 6; was 76.8 each way) | [derived from assumed] ADR-0016, ADR-0027 Amendment 1 |
| Headroom above the wall tops, per level | 59.2 mm: 2.0 gap + 0.3 card + 40.0 head + 15.0 beam band + 1.9 spare | [derived] ADR-0016 |
| Pick head | At most 40.0 mm from the relaxed cup lip to the underside of the beam; nothing above the 15 mm band | [assumed] ADR-0016 |
| Bins | No rail features; sides open above the wall tops over the full depth, so the beam passes from bin to bin | ADR-0016 |
| Track | Bought 2020 rail in the base, centre Y_bin 165; a second under the lid guides the mast top. **Both in pieces: 543 mm in the starter (X_bin −111 to 432), 216 mm in each add-on, each ending flush with its column's right face**; ends meet on a wedge rib 12 mm long, step ≤ 0.2 mm, gap ≤ 0.3 mm | [assumed] ADR-0027 section 2; B-006 (proposed) measures the step |
| Photo station | 125 mm clear below the card face (110 to the lens + 15); view cone 143 × 82 mm at the card; card height repeatable within ±2.5 mm | [derived] ADR-0006, ADR-0013 |
| Tray | Slides 97 mm out of the front; re-seats within ±0.7 mm (design target ±0.3); front-edge droop at most 1.5 mm with 100 cards | [assumed] ADR-0015, ADR-0016; `qa` proposes ±0.25 and 1.0 in `lanes/qa/thresholds.md` (in review) |
| Tube and head cable | 2.0 m; 1.40 m used on a 4 × 3 wall | [derived, loop radii assumed] ADR-0016 |

### 6. What ADR-0027 adds: the track drive and the pieces of a growing wall

All `[assumed design value]` unless tagged, each checked in `lanes/mech/section_check.py` (block "T-0166"); nothing
is drawn yet (`cad`, T-0167). Riding parts are given from the mast centre, + toward the cap.

| Part | Envelope or rule | Tag |
| --- | --- | --- |
| Rack, one per base | A curb on the trough floor, Y_bin 180 to tooth tips at **194.0**, Z_bin −67 to −54; teeth on the rear face, module 1, **69 teeth in 216 mm** (pitch 3.1304 mm), pitch line Y_bin 193; ends at each face in the middle of a tooth gap. The tower base has none | [derived] ADR-0027 section 1 |
| Rack stub, on the end cap's base | 22 teeth (68.9 mm) from the cap's joint face; the pinion is on it whenever the mast is right of the last column's middle pocket | [derived] |
| Track motor (rides the cart) | StepperOnline 17HS15-1504S1, 42 × 42 × **39** mm, shaft down. Axis X +85.85, Y_bin 203; body X +64.7 to +107.0, Y_bin 181.85 to 224.15, Z_bin −42 to −3; shaft end at −66 | [verified: https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-63-74oz-in-1-5a-42x42x39mm-4-wires-w-1m-cable-connector-17hs15-1504s1, 2026-12-05] size; place [derived] |
| Pinion | KHK SS1-20A on that shaft, teeth Z_bin −65 to −55, hub above; 62.61 mm a turn | [verified: https://www.zoro.com/khk-usa-steel-spur-gears-ss1-20a/i/G604669976, 2026-12-05, via ADR-0027] |
| Backlash | 0.45 mm drawn in, 0.20 to 0.70 with the centre distance ±0.34 mm; **every pocket is approached from the same side** (without it the placing budget is not met) | [derived from assumed] |
| Tooth spacing across a seam | within ±0.15 mm | [assumed] B-006 |
| Retriever overhang from the mast centre | 76.8 mm toward the tower (unchanged), **107.0 mm toward the cap** (was 76.8) | [derived] |
| End cap | **82 mm wide** (was 50). Carries the rack stub and the striker; no rail, no socket, no wiring but the cover-loop link | [derived] |
| Striker and wall-end switch | The cart's switch lever is 5 mm short of the striker with the mast at the last pocket column. Column count `N = round((T − 438) / 216) + 2` for a measured travel `T`; a remainder over ±10 mm is a fault | [assumed] ADR-0027 section 6 |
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

Z home position and how the lift homes safely; photo-station position; scratch pockets per level; the base module's
internal layout (rail, pump, valve, board, supply, Pi and camera bay share 70 mm); access to a jammed pocket mouth
and to a card dropped in the corridor. Each is in [`README.md`](README.md).

## Change log

- 2026-12-04, T-0023: first draft.
- 2026-12-05, T-0166 (ADR-0027): numbering by column (the along-the-wall formula kept beside it until the twin follows); reserved ids in both numberings; X travel as 216 N + 1 and the
  striker; outside width with an 82 mm cap (was 50); rails in 543 and 216 mm pieces; new section 6 (rack, track
  motor, pinion, cap stub, joint frame, cable loop, trough keep-out). Still Draft: nothing in section 6 is drawn,
  the twin still numbers along the wall (T-0163), and T-0094's items (depth, height, tray floor, lift tolerance,
  scratch pockets) are untouched.
