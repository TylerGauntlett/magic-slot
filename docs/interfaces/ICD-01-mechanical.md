# ICD-01: Mechanical — frames, pocket grid, envelopes

Status: Draft (T-0023, 2026-12-04; frozen at G2) · Owner lane: `mech` · Consumer lanes: `cad`, `fw`, `sim`, `app`, `elec`, `vision`, `docs`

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

**Numbering.** Columns `col` count from 0 at the left; rows `row` from **0 at the rear (next to the corridor) to 1 at
the front**; levels `level` from 0 at the bottom. For a wall `C` columns wide:

```
pocket_id = level × (2 × C) + row × C + col + 1          MVP: C = 9, ids 1 to 36
```

This is the numbering the twin and the demo already use (`simulation/twin/twin.py`). ICD-05's `pocket_id` is this
number. Note the twin's constant `FRONT_POCKET_Y_MM` names row 0, which since ADR-0015 is the **rear** row (README, conflict 3).

Pocket centre, nominal `[derived]`:

| | Bin frame | Motion frame |
| --- | --- | --- |
| X | 36 + 72 × col | 73 + 72 × col |
| Y | 145.5 − 97 × row | 10 + 97 × row |
| Z of the pocket floor | 100 × level + 3 | — (the head finds the stack by touch) |

Nominal centres are for planning and drawing only. **The machine works from a calibration table** (an offset per
column and per level, recorded on the built machine: ADR-0003, `lanes/app/RECORD.md`), because a 0.2 % print error
over one bin is already 0.43 mm.

### 3. Reserved positions (MVP, 3 × 2 bins)

| Position | Pockets | Tag |
| --- | --- | --- |
| Input/output bin | The top-left bin | [assumed] twin `ENCLOSED_ROLES` |
| Feed, retrieved, reject trays | 28, 29, 30 (top level, front row, columns 0 to 2) | [assumed] same |
| Scratch | 20, 21 | [assumed] same; ADR-0016 asks for one per level instead (README, conflict 9) |
| Photo station | 19 has no floor; the camera bay takes 1 below it | [assumed] twin `STATION_POCKETS`; position not settled (README, conflict 4) |
| Storage | the other 29 | [derived] 36 − 5 − 2 |
| Well (level change, park, home) | In the lift tower, X_bin −37 | [assumed] ADR-0016 |

### 4. Axis travel (MVP)

| Axis | Travel | Home | Tag |
| --- | --- | --- | --- |
| X track | 649 mm (well centre to the last column centre), plus overtravel to be set with the end stops | At the well | [derived] ADR-0016; was 576 (README, conflict 2) |
| Y reach | 117 mm (head along the fixed beam) | Corridor end | [derived] ADR-0016; was "about 200" |
| Z lift | 141.3 mm for two levels; +100 per level | Open | [derived] ADR-0016; was "about 160" |

Positioning the drive must deliver: place error within **±0.75 mm** in X and Y, lift within **±2 mm** to enter a
level `[assumed, ADR-0003]`. The pocket mouth captures a card up to 3.0 mm off centre `[measured in CAD: finding T-0057]`.

### 5. Envelopes

| Part | Must stay inside | Tag |
| --- | --- | --- |
| Any printed part | 250 × 250 × 250 mm | CLAUDE.md constraint; CI-enforced (ADR-0004) |
| MVP outside | 818 × 244 × 273 mm (120 tower + 3 × 216 + 50 cap; 194 + 50; 70 base + 2 × 100 + 3 lid) | [derived from assumed] ADR-0016 |
| Corridor, clear | Y_bin 194 to 241, open bin to bin sideways and vertically | [assumed] ADR-0015, ADR-0016 |
| Mast and lift carriage | Y_bin 210 to 239; riding parts reach 76.8 mm each way along X from the mast centre | [derived from assumed] ADR-0016 |
| Headroom above the wall tops, per level | 59.2 mm: 2.0 gap + 0.3 card + 40.0 head + 15.0 beam band + 1.9 spare | [derived] ADR-0016 |
| Pick head | At most 40.0 mm from the relaxed cup lip to the underside of the beam; nothing above the 15 mm band | [assumed] ADR-0016 |
| Bins | No rail features; sides open above the wall tops over the full depth, so the beam passes from bin to bin | ADR-0016 |
| Track | One bought 2020 rail in the base, centre near Y_bin 165; second 2020 rail under the lid guides the mast top | [assumed] ADR-0016; 750 mm length not verified |
| Photo station | 125 mm clear below the card face (110 to the lens + 15); view cone 143 × 82 mm at the card; card height repeatable within ±2.5 mm | [derived] ADR-0006, ADR-0013 |
| Tray | Slides 97 mm out of the front; re-seats within ±0.7 mm (design target ±0.3); front-edge droop at most 1.5 mm with 100 cards | [assumed] ADR-0015, ADR-0016; `qa` proposes ±0.25 and 1.0 in `lanes/qa/thresholds.md` (in review) |
| Tube and head cable | 2.0 m; 1.40 m used on a 4 × 3 wall | [derived, loop radii assumed] ADR-0016 |

## Verification

- `cad` CI: every part within 250 mm; geometry lock (`cad/manifest.lock.json`).
- `lanes/mech/section_check.py` reads `simulation/twin/params.py` and fails if a stack-up in section 5 stops fitting.
- To add at F2: one test that the twin's pocket coordinates equal section 2 of this file, so the numbers cannot drift.
- Bench: B-002 steps 21 and 22 (placing), 23 to 25 (tray); B-003 (print accuracy); B-004 (card size).

## Open in this draft

Z home position and how the lift homes safely; photo-station position; scratch pockets per level; the base module's
internal layout (rail, pump, valve, board, supply, Pi and camera bay share 70 mm); access to a jammed pocket mouth
and to a card dropped in the corridor. Each is in [`README.md`](README.md).

## Change log

- 2026-12-04, T-0023: first draft.
