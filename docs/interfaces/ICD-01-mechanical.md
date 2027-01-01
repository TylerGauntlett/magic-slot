# ICD-01: Mechanical — frames, pocket grid, envelopes

Status: **Frozen** (gate G2, 2026-12-28, R-20261228-1511-synthesizer: names, shapes, frames and pin tables change only by an ADR naming every lane affected; a bench measurement may replace an `[assumed]` value with one change-log line; tuning values stay outside the freeze: ADR-0021 decision 5, `README.md`). Before the freeze: Draft, **ready to freeze** (T-0393, 2026-12-27) (T-0023, 2026-12-04; amended by T-0166, 2026-12-05, for ADR-0027, by T-0094, 2026-12-06, by T-0177, 2026-12-09, by T-0180, 2026-12-10, by T-0198, 2026-12-10, by T-0297, 2026-12-22, by T-0328, 2026-12-23, by T-0386, 2026-12-24, by T-0196, 2026-12-25, by T-0464, 2026-12-26, by T-0465, 2026-12-26, and by T-0393, 2026-12-27; frozen at G2) · Owner lane: `mech` · Consumer lanes: `cad`, `fw`, `sim`, `app`, `elec`, `vision`, `docs`

Drafted by `sys` from ADR-0003, ADR-0012, ADR-0013, ADR-0015, ADR-0016 and findings T-0057 and T-0064. Nothing here
is measured on hardware. Where those documents disagree, this draft picks one value and
[`README.md`](README.md) lists the conflict. `mech` owns this file from here on and may reshape it before G2.

## What crosses this boundary

Where things are: the frames every lane measures in, the pocket grid and its numbering, the travel of each axis,
and the space each part must stay inside. `cad` draws to it, `fw` and `sim` move in it, `app` addresses pockets by it.

**The pocket table is also a data file, [`ICD-01-wall.json`](ICD-01-wall.json)** (T-0386): the grid, the reserved positions, the
trays and the station of sections 2 and 3, as a program needs them. The twin (`simulation/twin/params.py`) and the service of a real
machine (`software/service/hardware.py` `drawn_wall`) both build their wall from it, and neither types those numbers again. The
tables below hold each number's evidence tag. A change to one of these numbers changes the table and the file in one pull
request: `software/service/test_drawn_wall.py` fails while they differ. The firmware keeps its own copy in `machine.cfg`, which
`simulation/klipper/test_macros.py` holds to the same numbers.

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
| Z_motion | b − (100 × (L − 1) + 84.1), for a wall of L levels; b is the underside of the beam band in Z_bin | Z_motion is 0 where the lift's upward home switch trips at the top of the tower (ADR-0020); a level's travel height is 1.0 under the top level's trip, so the top level travels at b = 100 × (L − 1) + 83.1 (section 4) and Z_motion −1.0. Nominal: the switch is set by hand (ADR-0016 Amendment 4, slotted ±1.5), the tower's stop is set level with column 0's lid (section 4, "The ceiling at home"), and each level is calibrated |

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
| Scratch | **2, 8** (one per level, each in the rear row, middle: 2 on the bottom level, 8 on the top) | [assumed] ADR-0016; **decided by T-0094** (conflict 9): one per level takes 4,103 level changes in a first deck pull to 129 and 22.0 h to 18.0 h `[computed from assumed: finding T-0082, seed 0]`. The twin and the service read them from `ICD-01-wall.json` (T-0196) |
| Photo station | **7**, the camera in bay **1** under it (7: column 0, level 1, rear row, left, in the input/output bin, with pocket walls and no floor; the card is photographed **held at travel height** over it; the camera looks up from the bottom-level pocket below) | [decided: ADR-0013 Amendment 1, T-0088]; the twin's `STATION_POCKETS` (README, conflict 4) |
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
| 3 × 3, for the record: growing upward is out of scope (O-5, ADR-0027) | 54 | 8 (a third scratch pocket, one per level) | 46 | 4,600 | 3,910 | 90 short at 85 % |

**One scratch pocket per level does not change the count**: the wall keeps two scratch pockets, one on each level,
in place of two on the top. A third scratch pocket (one per level and a spare on top) would cost 100 cards at every
width: 40 storage pockets and **4,000 cards full, 3,400 at 85 % at four columns**, so R6 would be met full by no margin
at all. So the budget stays at two. A 3-level wall would need a third scratch pocket to keep one per level (46
storage, 3,910 at 85 %, the row above; T-0198 brought the row in line with this sentence, it read 47 and 3,995); its numbering would also need `18 × column` in place of `12 × column` (section 2), which is
one more reason it stays out of scope. RK-25 (capacity) is unchanged by this task: R6 is met at four columns only
with every pocket full (ADR-0027).

### 4. Axis travel

| Axis | Travel | Home | Tag |
| --- | --- | --- | --- |
| X track | 649 mm at the MVP; in general **216 N + 1 mm**, well centre to the last pocket column's centre: 433, 649, 865 mm at N = 2, 3, 4. The wall-end switch on the cart trips on the cap's striker 5 mm further `[assumed]`, at 216 N + 6; past the trip the cart has at least 0.94 mm before the hard stop (with the leaf re-sized for the read lever, T-0255; 1.18 as T-0180 sized it), so `MEASURE_WALL` must stop within **0.74 mm** of the trip (it stops within 0.5) and must never reach the striker's window at travel speed (section 6) | At the well | [derived] ADR-0016, ADR-0027; `lanes/mech/section_check.py`; was 576 (README, conflict 2) |
| Y reach | 117 mm (head along the fixed beam); past zero the head has 1.5 mm to its hard stop (section 5, "Reach home") | Corridor end: 0 where the reach's home switch trips, the cup at Y_bin 155.5 | [derived] ADR-0016, Amendment 4 D6 (T-0417); was "about 200" |
| Z lift | 141.3 mm for two levels; +100 per level. Of it, **41.3** is the travel from a level's travel height down to a touch on the last card in a pocket: the cup lip goes from 43.1 to 3.3 (39.8) and on by the switch's 1.5 mm of travel at the trip | At the top: 0 where the upward switch trips (ADR-0020) | [derived] ADR-0016, ADR-0020; `lanes/mech/section_check.py`, `cad/parts/retriever_envelope.py` `B_MIN`; was "about 160" |

**Travel height, stated once.** On level `n` (0 at the bottom) a carrying head travels with its **cup lip 43.1 mm
above that level's bin underside**: wall top 40.8 + card clearance 2.0 + one card 0.3 `[derived from assumed: section
2, ADR-0016]`. The underside of the beam band is then at `b = 100 n + 83.1` (lip + head 40.0), its top at
`100 n + 98.1`, 1.9 mm under the bin above. Every other statement reads this one: the twin's 43.1 and `TRAVEL_LIP` in `cad/parts/retriever_envelope.py`, worked out from the twin's constants to 0.1 mm. ADR-0016's headroom
table (cup lip 43.1 above the underside, 40.1 above an empty floor) and the twin's lift reach of 41.3 are the same geometry: 40.1 is
lip to an empty floor, 41.3 is lift travel to a tripped touch on one card (40.1 − 0.3 + 1.5), so they differ by 1.2 mm
by definition (finding T-0079's "1.2 mm difference" is settled as no difference).

Positioning the drive must deliver: place error within **±0.75 mm** in X and Y `[assumed, ADR-0003]`; **lift within
±0.5 mm of a level's calibrated travel height** `[derived from assumed: lanes/mech/lift_tolerance.py, T-0094]` (was
±2 mm, ADR-0003, set against 56.5 mm of headroom: conflict 16). The drive's own terms (zero across homes, the level
offset's touch, nut backlash, step, 10 K of temperature) sum to 0.37 mm worst case. With ±0.5 the beam band keeps
1.03 mm to the bin above after the bin's height (TH-C1), its seat and the shelf's sag, and a held card keeps 1.5 mm
over the wall tops for its own curl and sag. **No clearance grows.** It breaks if the held card's underside hangs more
than 1.8 mm below the lip plane (the card's own 0.3 and these 1.5; B-002's mark TH-P16 is stricter: 1.2 on any machine, up to 1.5
only where every level's offset is under 0.9 mm; the head's peel posts alone let a flat card reach 0.6 mm at most, `[derived from
assumed: lanes/mech/peel_posts.py, T-0482]`), the shelf sags more than 1.18 mm after calibration (B-005), or the nut's
backlash exceeds 0.23 mm (B-002 stage 2). ±2 mm would have left −0.47 mm at the ceiling. The plunge itself ends on
the switch, so it needs no lift tolerance. The pocket mouth captures a card up to 3.0 mm off centre `[measured in
CAD: finding T-0057]`. On the top level the ceiling is a lid, which sags under a load put on top: section 5's lid row
says what that allows.

**The ceiling at home** (T-0198, `python3 lanes/mech/lift_tolerance.py`, which takes the stop distance from
`lanes/fw/home_overtravel.py`, T-0129: one set of figures for both lanes). `HOME` trips the lift's upward switch twice:
first wherever the cart is (the lever meets the floor of the bin above, or a lid on the top level), then in the well
(the lever meets the stop tab under the tower lid). At a trip the band's top is **0.9 mm** under what the lever meets
(ADR-0016 Amendment 4 D4). Taken from it, worst case `[derived from assumed]`:

| Trip | Set-up | Relief | Stop past the trip | Left (0.1 wanted) | Breaks when |
| --- | --- | --- | --- | --- | --- |
| Under a bin above | 0.18 | 0.37: floor not flat 0.10, bin tilted 0.07, floor full against empty 0.15, beam roll 0.05 | 0.20 at 10 mm/s | **0.15** | relief over 0.52, or set-up over 0.33 |
| Under a lid, nothing on top | 0.18 | 0.27: lid not flat 0.10, tilted 0.08, roll 0.05, own weight 0.05 | 0.20 | **0.25** | a load on the lid's middle over the lid row's figure (section 5) |
| In the well, under the tower lid | 0.18 | 0.25: tab's top end 0.10 above the lid, lid not flat 0.10, roll 0.05 | 0.20 | **0.27** | — |
| In the well, the reach drive under **column 0's** lid (x_bin up to +19) | 0.18 | 0.24: tab set against column 0, 0.14; lid not flat 0.10 | 0.20 | **0.28** | the tab not set against column 0: a fixed tab leaves **−0.68** when the tower's stack stands 1.1 mm higher than column 0's (worst case; 0.33 root-sum-square) and closes only up to 0.32 |

- **Set-up, 0.18 mm** (fw assumed 0 to 0.2: confirmed): band 1.9 under the lid judged by a feeler stack 0.05; the 1.0
  mm feeler 0.02; slot screws as they tighten 0.10; 10 K on the lever's root 0.01, all `[assumed]`. Done **under
  column 0's top-level lid, from the open side** (ADR-0016 Amendment 4 D4, T-0129). The stack lies on the top of the switch's
  printed ear, at the band's top (b + 15.0, T-0418). However high the ear prints, it is 0.9 mm under the lid at the trip, because the
  switch is set from it; the next hard thing stands 0.62 lower, so the table's room holds for every print within that.
- **Relief under a bin, 0.37 mm** replaces fw's assumed 0 to 0.3; fw's worst corner keeps 0.13 mm with it.
- **None of the lift drive's terms in this section's tolerance applies at home**: the trip is where the lever meets
  the ceiling, wherever the screw is; zero spread, the offset's touch and the screw's expansion move travel heights
  from the zero, not the trip. Backlash would add only if the carriage left the nut's lower flank when stopped dead:
  it decelerates at most 0.96 g (10 mm/s at fw's stiffest mode, 150 Hz), under 1 g; it would above 156 Hz.
- **The tower's stop is slotted, down only, and set against column 0** (decided by T-0198; ADR-0016 Amendment 4 D4):
  nothing ties the top of the tower's stack to column 0's, and in the well the reach drive is under column 0's lid
  while the lever is under the tab. See section 5's stop row.

**When the tower stands lower than column 0** (T-0247, the same script, "TOWER LOW"). The tab is then at the top of its slots
and the lift's zero is lower than column 0's lid would give, by up to **1.1 mm** worst case (0.33 root-sum-square: three pieces
and two seats a stack at ±0.10 mm, 0.10 between the feet `[assumed]`, on a flat shelf). Nothing is lost at the trip: column 0's lid is further away.
What it costs, worst case `[derived from assumed]`:

| Where | What happens | Figure | Holds? | Breaks when |
| --- | --- | --- | --- | --- |
| `HOME`'s way into the well, 1.0 mm under the first trip | The lever goes from column 0's lid to the tower's lid and tab, 1.50 lower (the stacks, and each lid's seat and flatness) | lead-in 2.5 on both edges at this seam (section 5, "The Z home line"; drawn by T-0460, was 1.0) | Yes | the step is over 2.5. The way out with the tower high needs more: 1.96 |
| The same | The lever is pressed past its trip | 0.52 against its overtravel 0.55 | Yes | the step is over 1.53 |
| The same | The band under the tower lid | 0.17 left | Yes | the step is over 1.67 |
| Travel height on every level | The level's offset has to make up 1.46 (the stacks 1.10, the tab printed low 0.10, the switch set early 0.18, the head 0.08); `dz_max` is 0.9 (ICD-03 section 5) and the calibration clips to it, so the lift travels 0.56 too low | 0.07 left under a card that hangs 1.0, with the drive's own 0.37 | Yes, barely; with the whole ±0.5 it is −0.06 | the tower is more than **1.17 mm** lower, or a card hangs more than 1.07 in that case, which is 1.37 to its **underside**, the face TH-P16 reads (TH-P16: 1.2 on any machine, up to 1.5 only where every level's offset is under 0.9 mm, so never in this case; `lanes/qa/held_card_hang.py`, T-0471) |
| Before the first calibration, no card | The cup's lip over the wall tops | 0.47 left | Yes | the need is over 1.93 |
| `PARK` with the offset at 0.9 | The band under the tower lid; the lever past its trip | 0.07 left; 0.40 of 0.55 | Yes | `dz_max` over 0.97: raising it is not the way out |

So `dz_max` stays 0.9 and the firmware does not change. At root-sum-square the offset needed is 0.37 and nothing is clipped. B-003
measures how true pieces print; the first build sees the difference itself, as a click when the cart rolls into the well with the
switch set and the tower's lid on: it clicks only when the tower stands about 1.0 mm low or more.

**The Z home lever at travel height** (T-0255, `python3 lanes/mech/section_check.py`, rows "Z home lever riding"). The
lever rides the ceiling at travel height (section 5, "The Z home line"); its trip is set 1.0 mm under column 0's top lid
(the feeler), and at travel the ceiling over its tip A (Y_bin 179.85) comes nearer by everything below, worst case
`[derived from assumed]`, the same terms as `lanes/mech/lift_tolerance.py` (one set of figures):

| Where it rides | Lift | Set-up | Beam roll | The ceiling there | A against its trip, worst case (root-sum-square) |
| --- | --- | --- | --- | --- | --- |
| Under a bin above | 0.50 | 0.18 | 0.05 | 0.54: bin height 0.12 (TH-C1), stacking seat 0.10, shelf sag 0.15, floor not flat 0.10, bin tilted 0.07 | **0.27 past it** (0.41 short of it) |
| Under a lid, loaded to the lid row's figure (0.53 kg, section 5) | 0.50 | 0.18 | 0.05 | 0.82: top bin 0.12, lid seat 0.10, rail seat 0.10, not flat 0.10, tilted 0.08, own weight 0.08, the load 0.24 | **0.55 past it** (0.37 short of it) |
| In the well, under the tab (`PARK`) | 0.50 | 0.18 | 0.05 | 0.14: tab's screws 0.10, the feeler 0.02, lowering it 0.02 | 0.13 short of it (0.46) |

So **the lever may trip while travelling** (T-0228 had "never trips, 0.32 short", which left out the ceiling's own
terms). What is required instead, and checked: (1) it is **never pressed past its overtravel** (OT min. 0.55
`[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-10]`): 0.55 at worst, under a lid loaded to
0.53 kg; more than **0.53 kg** on a lid's middle breaks it, the same load at which the lid's home budget ends (ADR-0018
Amendment 2's 0.45 kg leaves 0.04 mm). **That margin is thinner than any of the `[assumed]` terms under it**: 0.003 mm at
0.53 kg, and at 0.45 kg a lid out of flat by 0.14 mm instead of 0.10 uses it up. **The bench decides it: B-002 step 42**, the
lever riding a seam, which has to be run with the lever 0.55 mm past its trip as well as 1.0 short of it (T-0287, asked of `qa`); (2) **`HOME`'s retract releases it**: `homing_retract_dist` 2 leaves it 1.45
below its trip against MD max. 0.5; (3) **fw reads `Z_STOP` only in `G28 Z`** (`simulation/klipper/config/machine.cfg`:
`[stepper_z]` `endstop_pin: ^Z_STOP`, the two `G28 Z` of `[homing_override]`; nothing queries it), so a trip at travel
height is read by nothing, and a first raise that starts pressed stops at once and homes on the second approach
(Klipper's homing, as `simulation/klipper/test_macros.py` `home_axis` models it). fw must keep (3): the check row fails
if `machine.cfg` reads `Z_STOP` anywhere else. Lead-ins along the line (1.0 mm) exceed the largest step two
neighbouring ceilings can differ by, 0.82 (a loaded lid beside an empty one).

### 5. Envelopes

| Part | Must stay inside | Tag |
| --- | --- | --- |
| Any printed part | 250 × 250 × 250 mm | [assumed] design limit, Tyler's constraint in CLAUDE.md (Bambu Lab A1, 256 mm build volume; design to 250); CI-enforced (ADR-0004) |
| Outside width | **120 tower + 216 N + 82 cap: 634, 850, 1,066 mm** at N = 2, 3, 4 (the cap was 50: 602, 818, 1,034) | [derived from assumed] T-0166, `section_check.py` "end cap width needed" |
| Outside depth | **247 mm at the bins** (Y_bin −3 to 244); **250 at a seam post** (each joint frame's post stands 3 mm proud of the back covers, to 247); **251 over the tray lips** (the 4.0 mm lips stand in front of the input/output bin, from −7); **254 lip to post**; **271 at the lift tower**, where the screen's frame stands 21 mm proud of the bins (Y_bin −24 to 247). A shelf must hold **271**; 254 is enough along the rest of the wall | [measured: cad lock, findings T-0067, T-0165; `demo/cad_positions.json` `screen_frame`, T-0200]; ADR-0016 Amendments 1 and 4 (was 244: conflict 17) |
| Outside height | **275 mm** for two levels: 70 base + 2 × 100 + 5 lid; +100 per level | [measured: cad lock, finding T-0124]; ADR-0018 Amendment 1 (was 273 with a 3 mm lid) |
| Corridor, clear | Y_bin 194 to 241, open bin to bin sideways and vertically | [assumed] ADR-0015, ADR-0016 |
| Mast and lift carriage | Y_bin 210 to 239; riding parts reach, along X from the mast centre, **76.8 mm toward the tower** (the lift motor, in the base) and **toward the cap 107.0 mm below Z_bin −2** (the track motor and the wall-end switch, section 6) **and 106.0 mm above it** (the fixed leg of the mast's cable loop, on the cart). What rides the lift itself reaches **74.0** (the reach motor mount's cable tab, T-0443), and the cables tied to it 92. This is the one statement of the overhang; ADR-0016 and ADR-0027 point here | [derived from assumed] ADR-0016, ADR-0027 Amendment 1; `section_check.py` blocks "T-0166" and "T-0180"; the loop and the tab [derived: `cad/parts/retriever_envelope.py` `ML_X`, `CT_X1`; findings T-0406, T-0443] |
| Headroom above the wall tops, per level | 59.2 mm: 2.0 gap + 0.3 card + 40.0 head + 15.0 beam band + 1.9 spare | [derived] ADR-0016 |
| Pick head | At most 40.0 mm from the relaxed cup lip to the underside of the beam; nothing above the 15 mm band | [assumed] ADR-0016 |
| Pick head, near the cup | When the cup's switch trips, nothing on the head within 14 mm of the cup axis is lower than 5 mm above the cup lip (peel posts included), or calibration cannot touch the lead-in | [derived from assumed] finding T-0098 |
| Bins | No rail features; sides open above the wall tops over the full depth, so the beam passes from bin to bin | [assumed] ADR-0016 |
| Land webs (an upper bin's front shelf) | A **3.0 mm web on each land between front pockets** (bin x 72 and 144; not at the bin's ends), from the wall top up into the lintel, Y_bin 0.85 to 16.0. A card carried sideways along the front row would hit them: hence **the carried-card travel rule**, which is ICD-03's (section 4: with the pump on, the track moves and the lift changes level only with the cup at or behind Y_bin 144.75, Y_motion 10.75) | [assumed] ADR-0016 Amendment 1 (finding T-0093); place [derived: `cad/parts/bin_shell.py` `LAND_WEB_X`, `MOUTH_Y`, `LINTEL_Y`] |
| Beam and head, forward | **Nothing of the beam or the head comes forward of Y_bin 18.5** (front-row centre less the reach's 10 mm and half the head); the lintel and the webs end at 16.0, 2.5 mm short | [derived: `cad/parts/bin_shell.py` `BEAM_TIP_Y`, `LINTEL_Y`; finding T-0093] |
| Track rail | Bought 2020 rail in the base, centre Y_bin 165. **Cut per column: 543 mm in the starter (X_bin −111 to 432), 216 mm in each add-on, each ending flush with its column's right face**; the ends meet on the left base's last saddle, a wedge rib reaching 12 mm past the face; step ≤ 0.2 mm, gap ≤ 0.3 mm. Its tower end stands on a stop at X_bin −111, the datum along the wall | cuts [derived] ADR-0027 section 2; step and gap [assumed], B-006 measures the step |
| Top guide rail | Bought 2020 rail under the lids, Y_bin 219 to 239 (centre 229), Z_bin 180 to 200 at two levels; the mast's follower runs on the rear lip of its bottom slot. **Cut exactly as the track rail** (543, then 216 a column), its tower end on the same datum X_bin −111. **What carries it:** one 40 mm socket in the top tower segment (34 mm of rail in it) and **the rib of every joint frame, under each column's right edge**; the cap carries nothing of it. The rib runs from 10 mm left of the seam to 12 mm right of it, in the top slot of both pieces: a wedge in each and one snap across the seam. Cuts 1.5 mm out and 10 K move the last seam of four columns 3.3 mm along the rib, of 5.5 there are (T-0332; the snap was wider before). **What locates it across (Y):** the frame's tabs locate the frame against the top bins (no play backward, 1.0 mm forward), the rib locates the rail on the frame (no play), and **the tower socket does not locate it: its web and pad stand 0.5 mm off the rail each side**, so that a frame printed up to 0.23 % long or short does not bend the rail. **What backs it at the tower:** one M2 × 5 screw from behind through the tower's back wall and the socket's rear pad (X_bin −91, Z_bin 183.4), set once to touch the rail with the first two frames held back against the bins. It reaches the rail anywhere in those ±0.5 mm and its head stays inside the seam posts' line (Y_bin 247). The follower's push is backward, so the rail's tower end rests on the screw from the start: set to within 0.1 mm, the cup over the front row moves at most **0.05, 0.03 and 0.01 mm** at the three pocket columns of bin column 0, and nowhere else (bare, the 0.5 mm was up to 0.25 mm; the height check, TH-H1, is 0.15 mm and allows a setting error of 0.29 mm). Step at a seam ≤ 0.2 mm, gap ≤ 1 mm (the follower's 5 mm roller dips 0.05 mm) | cuts [derived] ADR-0027 section 2; rib, tab and socket as drawn [derived: `cad/parts/bin_shell.py` `top_rail_pieces()`, `frame_rib()`, `SOCKET_Y_PLAY`, `pad_screw()`], checked by `section_check.py` "T-0297" and "T-0328"; 0.23 %, 1.5 mm, the 0.1 mm setting and the step [assumed]; the cup's figures [derived from assumed] |
| Photo station | Card face at travel height over pocket 7, **Z_bin 142.8**; camera lens face **Z_bin 30.0** in bay 1, **112.8 mm** under the card; 125 mm clear below the card face (Z_bin 17.8 to 142.8); everything of the station below bay 1's wall top (Z_bin 40.8), clear of the cup's lip at 43.1. Card height repeatable within the lift's ±0.5 mm against ±2.5 asked. The field of view is ICD-06's (section 1) | [derived from assumed] ADR-0013 Amendment 1 (T-0088); ICD-06 section 1 |
| The lift's stop in the tower | A tab, x_bin −61.7 to −54.9, **Y_bin 178.8 to 195** (was 180: the read lever's tip A is at Y_bin 179.85, T-0228), its two X-facing underside edges led in **1.85 mm at 45°** (it can stand 1.8 under the tower's lid: 1.5 of slot, 0.1 of print, 0.2 of that lid; T-0460, was 1.5), on an arm from the tower's top rail socket, its underside **at most** in the ceiling plane Z_bin 200: **on two slots that let it come down 1.5 mm and no higher** (Z_bin 200 to 198.5). Set at assembly against column 0 (ADR-0016 Amendment 4 D4; **if the switch clicks on the feeler with the tab still at its top, the tower stands low: leave the tab there**, section 4; **if it does not click with the tab at its bottom, the tower stands high: hold the tab down there and tighten**, it wants 1.66 at worst, and 0.12 mm is then left over the reach drive with 0.45 kg on the lid, T-0460): lift held where the switch was set under column 0's top lid, cart into the well **with the tower's lid on** (without it the lever rises up to 3.1 mm on the way and meets the tab's side, whose lead-in is 1.85; T-0247), the lid off again, the 1.0 mm feeler on the lever, the tab lowered onto it until the switch trips, tightened. Nothing else over the band in the well stands lower than the tab | [assumed design value] T-0198, T-0228; budget [derived from assumed: `lanes/mech/lift_tolerance.py`] |
| The Z home line (the ceiling the Z home lever rides) | The lift's home switch is fitted **hinge toward the corridor** (Y_bin 193.8), so its lever's tip A rides at **Y_bin 179.85**. HOME's first raise needs the lever to meet whatever is above it wherever the cart is (ADR-0020), and the sheet bounds the lever's rest only from above (FP ≤ 10, up to 4.1 over its trip), so **at travel height the lever rides the ceiling**, pressed up to 3.1 mm and at worst 0.55 past its trip, never past its overtravel (section 4, "The Z home lever at travel height"; T-0255: was "never tripped, 0.32 mm short"), at most 0.25 N. Along X, over **Y_bin 178.8 to 181**, on every bin floor's underside, every lid, joint rib and the tower's tab: **every X-facing edge led in 1.0 mm at 45°** (the largest step between neighbouring ceilings is 0.82, where both rest on one joint frame); **at the tower's seam 2.5 mm, on the first column's lid at X_bin 0 and on the tower lid**, because nothing ties those two stacks and they may differ by up to 1.96 (T-0247, section 4; drawn so by T-0460, walked with either stack that much lower: `cad/parts/_zhome_line.py`; between level lids the 3 mm lever rises up to 1.15 into the two lead-ins and slides out on their slopes); **no gap wider than 2 mm** across the line, or both its edges lead in **4.7 mm**: the 3.1 the free lever rises over the plane as drawn, plus the 1.55 at most by which that plane comes nearer (section 4's table, under a loaded lid), 4.65 rounded up (T-0253, T-0297; T-0228 had 3.1, which leaves a face where a bin floor sits low). So **the input/output bin's floor leads in 4.7 mm at its left edge**, where the lever comes risen out of the well, **and every other bin edge 1.0 mm** (T-0465; 4.7 everywhere until then): two of those and a gap of up to 1.0 mm are no wider than the 3 mm lever, which cannot rise into them. Across position 7's floorless pocket the lever rides the bridge (next row). Only the bin over bay 1 (column 0, bottom level) has none: it stands on its base and the lever never rides under it. The switch fitted there is **the one of the four D2Fs with the highest OP, measured at 6.0 mm or more**: its true OP must be at least 5.9, or its case's top stands above the band once set, and the measurement (B-002 step 41, calipers) carries ±0.1 `[assumed]` (T-0255) | OP 6.8 ± 1.5, FP ≤ 10, MD ≤ 0.5, OF ≤ 0.25 N, holes 1.5 above the base `[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-10]`; the rest [derived]; 1.0 mm lead-in and 2 mm gap [assumed design value] T-0228; 4.7 mm [derived from assumed: `section_check.py` `ZH_FAR_NEED`, drawn as `bin_shell.py` `ZH_FAR`]; `section_check.py` "Z home" rows |
| Where the first raise has no ceiling (ADR-0020 Amendment 1, T-0464) | `HOME`'s first raise is safe where the ceiling over the lever is at most 0.9 mm higher than the one over the beam. Two parts of the drawing give it that ceiling on the bottom level (T-0465): **a bridge across position 7's opening, Y_bin 178.3 to 181.5, 3.0 mm thick, underside in the bin's underside plane, no lead-ins at the opening** (its left end is 1.85 mm thick, where the well's 4.7 mm lead-in runs 1.15 into it); and **lead-ins of 1.0 mm on every bin edge but the input/output bin's tower side**, which keeps 4.7. Before them it was not safe at the mast's X_bin 24.3 to 91.5 (position 7's open floor; the first pocket column is at 36) nor at 234.5 to 239.0 and every 216 mm on (bin seams). **Two places stay**, neither at a pocket column: X_bin −32.5 to 23.0 on the bottom level, where the cart is half out of the tower (the lift then pushes on the first bin with 9 to 29 N, `HOME` fails, and the cart is slid into the tower by hand), and 20.7 to 20.8 on the top level, at the tower's seam, under loose lids | [measured in CAD: `lanes/mech/home_raise.py`, run by `cad.yml`]; the push [derived from assumed: `lanes/elec/scripts/lift_current.py`]; the bridge [assumed design value] |
| Lid, under a load on top | The lift's budget on the top level (travel, and both home trips under a lid) allows, on the middle of the narrower drawn lid (an add-on column's, **195.6 mm**; the starter's first column's, **205.8 mm**, carries 5 % more: 0.56 kg at 5 mm) `[derived from assumed: lift_tolerance.py, PLA at 1,500 MPa]`: **5 mm lid 0.53 kg, 6 mm 0.98, 7 mm 1.56, 8 mm 2.33** (T-0255: the lever's tip at Y_bin 179.85, was 181; 0.51 and 0.96 before). The Z home lever riding under a lid reaches its overtravel at the same 0.53 kg (section 4). **What a person is told is 0.45 kg, anywhere on top** (ADR-0018 Amendment 2, the 5 mm lid; 2 kg would need 8 mm). The told load must not exceed the drawn lid's figure here | [derived from assumed] T-0198; the thickness is cad's (T-0188) |
| Reach home: switch, striker and hard stop | Everything rides the lift, on the root block, so tightening the belt does not move it. S-015's D2F on edge at the tower side of the beam: holes' line **X −25.65** from the mast, slots ±1.8 along X; case Y_bin 168.7 to 174.5, b + 2.0 to b + 14.8; tip A at b + 0.85. A 45° ramp on the pick head's plate trips it with the cup at **Y_bin 155.5 (Y_motion 0)** and pushes the lever at most 0.53 mm past its trip (0.55 allowed) however far the head runs on. **Hard stop 1.5 mm past the trip**: the belt clamp on a nose of the root block, Y_bin 176.5. The zero is within 0.5 mm of its drawn place. With its wires the seat fills X −31.6 to −20 over Y_bin 166.6 to 180, b to b + 15 | [derived from assumed] ADR-0016 Amendment 4 D6, `lanes/mech/section_check.py` block "T-0417" |
| Tray | Slides 97 mm out of the front; re-seats within ±0.7 mm (TH-Y1; design target 0.6 mm in total, ±0.3), which holds only if the lead-in passes at 2.0 mm (TH-P14); front-edge droop under 1.5 mm with 100 cards (TH-Y5) | [assumed] ADR-0015, ADR-0016; `lanes/qa/thresholds.md` (conflict 12) |
| Tube and head cable | Air tube, tee to cup: 2,050 mm to cut, **cut 2.1 m**, the same at 2, 3 and 4 columns; the cup switch's pair 2,150 mm | [derived from assumed: `lanes/elec/scripts/cable_runs.py`] ICD-02 section 4 (T-0240, T-0587) |

### 6. What ADR-0027 adds: the track drive and the pieces of a growing wall

All `[assumed design value]` unless tagged, each checked in `lanes/mech/section_check.py` (blocks "T-0166", "T-0180", "T-0255" and "T-0297"); drawn
since by `cad` (T-0187, T-0190, T-0191, T-0251, T-0252, T-0254). Riding parts are given from the mast centre, + toward the cap.

| Part | Envelope or rule | Tag |
| --- | --- | --- |
| Rack, one per base | A curb on the trough floor, Y_bin 180 to tooth tips at **194.0**, Z_bin −67 to −54; teeth on the rear face, module 1, **69 teeth in 216 mm** (pitch 3.1304 mm), pitch line Y_bin 193; ends at each face in the middle of a tooth gap. The tower base has none | [derived] ADR-0027 section 1 |
| Rack stub, on the end cap's base | 22 teeth (68.9 mm) from the cap's joint face; the pinion is on it whenever the mast is right of the last column's middle pocket | [derived] |
| Track motor (rides the cart) | StepperOnline 17HS15-1504S1, 42 × 42 × **39** mm, shaft down. Axis X +85.85, **Y_bin 203.62** (T-0189: rack pitch line 193 + pinion pitch radius 10 + 0.62 for the backlash below; 203 gives none); body X +64.7 to +107.0, Y_bin 182.47 to 224.77, Z_bin −42 to −3; shaft end at −66 | [verified: https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-63-74oz-in-1-5a-42x42x39mm-4-wires-w-1m-cable-connector-17hs15-1504s1, 2026-12-05] size; place [derived] |
| Pinion | KHK SS1-20A on that shaft, teeth Z_bin −65 to −55, hub above; 62.61 mm a turn | [verified: https://www.zoro.com/khk-usa-steel-spur-gears-ss1-20a/i/G604669976, 2026-12-05, via ADR-0027] |
| Backlash | 0.45 mm drawn in **the centre distance, not the teeth** (rack teeth full size, 20° basic rack `[assumed]`; the axis 0.45 / (2 tan 20°) = 0.62 mm past one pitch radius; pinion tips 0.87 mm off the rack's roots, 0.53 at the closest), 0.20 to 0.70 with the centre distance ±0.34 mm; **every pocket is approached from the same side** (without it the placing budget is not met) | [derived from assumed] |
| Tooth spacing across a seam | within ±0.15 mm | [assumed] B-006 |
| Retriever overhang from the mast centre | As section 5 ("Mast and lift carriage"): 76.8 toward the tower; toward the cap 107.0 below Z_bin −2, 106.0 above it on the cart and 74.0 on the lift | [derived] |
| What the cart carries for the cables | **The loop arm (P-034)**, on the track motor mount's arm: X +43 to +60, Y_bin 135.9 to 223, Z_bin −49.4 to −2; the track loop's moving end is tied under its sole. **The mast loop's foot (P-035)**, on the wall-end switch's web: X +87.5 to +97, Y_bin 202.5 to 227.1, Z_bin −1 to 36; the mast loop's fixed end is tied to it | [measured: `demo/cad_positions.json`; the mast in the well there, X_bin −37] T-0406, T-0445 |
| End cap | **82 mm wide** (was 50; **confirmed by T-0180, not 84**): 107.0 − 36 + 5 (trip) + 2.5 (to the hard stop) + 0.5 (motor to wall there) + 3 shell. Carries the rack stub, the striker leaf and the stop face; no rail, no socket, no wiring but the cover-loop link | [derived from assumed] |
| Striker and wall-end switch: the count | The switch **trips** 5 mm past the last pocket column (travel 216 N + 6: 438, 654, 870). Column count `N = round((T − 438) / 216) + 2` for a measured travel `T`; a remainder over ±10 mm is a fault. The trip sits within **±3.15, ±3.60, ±4.05 mm** of its nominal at 2, 3, 4 columns (a joint's 0.45 each, backlash 0.70, setting 0.2, the leaf's bend before the trip up to 1.36 with the read lever; T-0180's leaf: ±2.9, ±3.4, ±3.8), inside the ±10 mm window with 5 mm to spare | [assumed] ADR-0027 section 6; tolerance [derived from assumed] |
| Wall-end switch (rides the cart) | Register row S-015's D2F hinge-lever switch, **behind the track motor**: on edge, lever toward the cap, hinge at the top. Datum (its holes' centre line) **X +93.7** from the mast, in holes **slotted ±3.2 along X** (T-0255; T-0180 had +94.0, ±3.0); case Y_bin 230.1 to 235.9, Z_bin −14.8 to −2.0; its lever's tip A (13.95 from the hinge end, T-0228) at **Z_bin −15.95**; trips at **X +100.5**, at rest never past X +106.9 (the overhang stays 107.0). Two M2 screws along Y into a 3 mm web (Y_bin 227.1 to 230.1) on the track motor's mount. Its wires follow the motor's leads to the loop arm. 2.33 mm behind the motor's body with its axis at Y_bin 203.62 (T-0189) | [derived from assumed]; switch [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-09, via T-0129]: OP 6.8 ± 1.5, OT ≥ 0.55, FP ≤ 10, OF ≤ 0.25 N |
| Striker: a leaf | A printed leaf **1.8 mm (X) × 8 mm (Y_bin 229 to 237)** standing from the cap base's floor (Z_bin −67) to Z_bin −10, **its front top corner cut away: over Z_bin −15 it starts at Y_bin 230.9** (6.1 mm wide there, 0.8 behind the switch's web; T-0305), 0.95 mm above where the lever pushes, so its stiffness and stress are the full width's. Its face (lever side) **69.5 mm into the cap** from its joint face with the mast at the trip: X_bin 501.5, 717.5, 933.5 at N = 2, 3, 4 (T-0255, for the read lever; drawn by T-0254. T-0180 had 2.0 mm at 69.8). It bends 0.18 to 0.34 N/mm at the lever's tip (51.05 mm over the floor), so the lever trips with the leaf bent at most 1.36 mm and, past the lever's 0.55 mm of overtravel, the leaf bends instead of the lever: at most **1.01 N** on the lever at the hard stop, against 1.02 allowed (an annealed lever yields at 1.22 at A, 7.55 mm past the plunger); 12.0 MPa across its layers against 13.3 (0.99 N and 11.6 MPa before T-0330 budgeted the bench setting). Bent as far as it ever goes (3.64 mm at A) its back is **4.1 mm short of the cap's wall at the lever's tip A**, 51.05 mm over the floor, where every figure of this row is taken, and **3.4 mm short at its free end**, 57 mm up, which bends 0.64 mm further (T-0287, T-0330). T-0180's 2.0 mm leaf would put 1.26 N on the read lever. Nothing else stands in the cap at Y_bin 227 to 239 below Z_bin −2 | [derived from assumed] PLA modulus ±30 % |
| Hard stop | The track motor's mount (an 8 × 8 mm bumper level with the motor's far side, X +107.0) meets a **stop face on the cap base 0.5 mm proud of its inner wall**, **2.5 mm after the trip**: the furthest the cart can ever go; the motor's body is then 0.5 mm from the wall. **The switch is set on the bench, by calipers, before the cart goes into the bases** (in the wall no key reaches its screws: their heads stand 3.1 mm from the rear wall, T-0305). On the cap base, from one rule across its joint face, read with the depth rod the leaf's face 51 mm over the trough's floor and the stop face: their difference is **D** (9.0 drawn). The rod must only touch the leaf, which bends 0.1 mm under 2 g: keep the smallest of three readings. On the mount, motor on, from one rule flat on the motor's far side, read the plate's far edge (the bumper) and the lever's tip at its click: slide the switch until that difference is **D − 2.5** (6.5 drawn), tighten, read again and accept it within ±0.05. So set, the trip is **at most 0.2 mm late** (0.19: four readings 0.08, squareness over the 30 mm between lever and bumper 0.06, acceptance 0.05) **and at most 0.28 mm early** (the same, plus 0.03 the rod runs past the click and 0.06 it bends a stiff leaf), against 0.30 the lever's force allows; the leaf's own print (±0.3) would not fit, so 6.5 is never used unmeasured (T-0330; each term `[assumed]`, `section_check.py` block "T-0330"). **A switch at the sheet's lowest OP (5.3) is accepted, none is measured or set aside for this:** its case meets the leaf 0.30 mm past the trip, 0.25 mm (0.2 as cad measured it with the leaf bent) before the lever's overtravel is used. The switch has tripped, the case then carries the push instead of the lever, and the leaf bends that much more: 13.0 MPa against 13.3, its free end 3.1 mm from the wall. The stop takes the track motor's 45 N stall; met at the search's 40 mm/s it is a stall and lost steps (`HOME` after), never at travel speed (56 mJ at 200 mm/s) | [derived from assumed] |
| X home striker and switch: machine zero | The striker is **the bought cart plate's left edge** (X −32.75 from the mast; Z_bin −9.5 to −6.5): nothing is added to the cart. The switch, S-015's D2F, stands in the tower base on a printed stem that bends: on edge behind the track rail, hinge at the top, lever toward the cart, its holes' line at **X_bin −76.2** in slots ±1.8 along X; case Y_bin 178.2 to 184.0, Z_bin −6.15 to 6.65; lever's tip A at Z_bin −7.3. It trips with the plate's edge at X_bin −69.4 to −70.0 (−69.75 is the mast in the well). A printed nib beside the lever (face X_bin −69.7, Z_bin −11.5 to −5) takes the plate 0.305 mm after the trip, so the lever goes at most 0.41 past it (0.55 allowed) while the cart runs on up to 1.11 mm at 40 mm/s. **Set with a strip of a Magic card, one card thick and 10 mm wide, standing upright between the plate's edge and the nib, behind the lever and never over it** (over the lever it sets the switch one card late). Behind the lever the strip's plane is free from Y_bin 184.0 (the switch's case, at the right end of its slots; 182.6, the lever, elsewhere) to 196.0 (the lift's root block and its neck, at any height of the lift): **12.0 mm, so a strip up to 11 mm wide** with 0.5 to spare each side. A whole card does not fit. A straight 4 mm bar reaches both screws from the front with the strip in place. The stem fills X_bin −81.0 to −69.7, Y_bin 177.5 to 193.5 from the floor to Z_bin 7.65; the pair goes up behind it to X_bin −85.1 | [derived from assumed] `section_check.py` block "T-0373"; drawn and checked by `cad/parts/_xhome.py` (T-0379); the strip's room and the key's way [derived from CAD: `lanes/mech/home_strip.py`, run by `cad.yml`] (T-0393) |
| Left hard stop | A printed post in the tower base in front of the track rail: face **X_bin −72.2**, Y_bin 136 to 150, Z_bin −48 to −6, its foot stood back to X_bin −76 out of the cable loop's room, 18 mm deep. It stops the cart plate's left edge at least 1.89 mm after the trip and at most 3.0 mm of travel past the well (`HOME_OVER`), before the lift motor reaches the tower's wall: the furthest left the cart can ever go, if the switch never trips | [derived from assumed] as above |
| Stopping distance for `MEASURE_WALL` | **At most 0.74 mm past the trip** (least room 0.94 mm: 2.5 set − 0.2 setting − 1.36 the leaf's bend before the trip, less 0.2 for the cart's spring; T-0180's leaf: 0.98). The stepped search stops within 0.5 | [derived from assumed] T-0180; fw finding T-0169 |
| Bin placement: how far a joined bin may sit from its drawn place | **Bottom bin**, on its base's two front tongues: centre X ±1.1, Y ±0.6 mm, turn ±0.24°; wall tops ±0.3 over the base's foot. **Upper bin**, on the lintel's tongues with three wedge clips: X ±1.7, Y ±1.0, turn ±0.48°; wall tops ±0.5, two neighbours within 1.1 of each other. All worst case. The turn counts most: the tongues are at the front, the rear row 147 mm behind them. **At a pocket: at most 2.3 mm along X and 1.9 along Y**, 1.1 and 0.7 root-sum-square, of the ±3.0 `SET_POCKET_OFFSET` takes. This stands in place of the ±2.5 mm and ±0.3° ICD-03 section 6 (b) assumed: less shift, more turn, less at the pocket. **The same 3.0 also takes**, along X, X home 0.35, the base gaps 0.6 and the tooth spacing of every joint (0.10 each at TH-J2d): 3.5 worst case at three columns, 1.2 root-sum-square. So a worst-case wall can still pass 3.0; the calibration then stops and names the pocket, and that bin is reseated. Of 200 walls drawn at random from these terms none stopped, at 2, 3 or 4 columns, with joints up to 0.45 | tongues 0.2 mm a side over 96 mm, 0.5 at their ends [derived: `cad/parts/bin_shell.py` `FIT`, `FRONT_TONGUE_X`]; every feature ±0.10 off its place, pieces and seats ±0.10 [assumed]; sums [derived from assumed: `lanes/mech/bin_placement.py`]; the random walls [computed from assumed: `lanes/mech/bin_placement_walls.py`]. **B-003** measures the fit and how true pieces print, **B-006** the base joint (gap TH-J2c, spacing TH-J2d). No bench request measures a joined bin: the first calibration's offsets are the first reading (T-0247) |
| Joint frame, one per column, at its right edge | **Two printed pieces** (ADR-0027 Amendment 4, T-0332), together an L of 249 × 205 mm, 20 mm wide (X), parted at Y_bin 200. **The frame (P-031) stays on the wall**: the post, the plate over the rail, the rib and the snap. **The strut (P-033) lifts out** in front, held on the plate's lap by two M2 × 5 from above, with no play backward. As one: a strut in the lids' thickness (Z_bin 200 to 205, Y_bin −2 to 247) with a tab down a slot in each top bin's front lintel (bearing on the slot's rear face, Y_bin 14.4), on a post 20 × 6 mm (Y_bin 241 to 247) standing on the base's rear wall. Its rib in the top slot joins two top rail pieces and locates them across (section 5, "Top guide rail") | [derived from assumed] |
| Top rail piece of a column | Snapped to its joint frame before the frame goes on; the two are fitted as one piece, left end first under the rib of the frame before it. **It is not in the column when the base is pushed on; only the track rail joins by itself** | [assumed design value] T-0166, judgment call |
| Cable loop | Flat on the starter's floor, the bought 10 × 10 chain (15 × 17.4 mm outside): fixed end's mouth **X_bin 416**, fixed run Y_bin 86.7 to 101.7, moving run Y_bin 135.9 to 150.9, Z_bin −67 to **−49.6**, radius 24.6 mm (the chain takes 18); one 600 mm chain (30 links) serves N = 2 to 4. Moving end under the loop arm, its mouth at **X +61** from the mast. An add-on base keeps the lane Y_bin 135.9 to 153 clear (the chain and the tie round it) | [derived: `cad/parts/_loops.py`, `retriever_envelope.py` `LOOP_MOUTH_X`, `LOOP_LANE_Y`] T-0406, T-0445; how a real chain lies [assumed] |
| Trough keep-out | **Nothing fixed stands in a base behind Y_bin 128 above Z_bin −64, except the rail, its saddles, the rack curb, the loop's lane and, in the tower base, the X home switch's stem and the stop post (rows above).** The cart, lift motor and mast foot sweep to 2 mm from the rear wall | [derived] `cad/parts/retriever_envelope.py` |

### 7. Covers (ADR-0018 and its Amendment 1, ADR-0027; T-0198)

What the user lifts off, with the machine powered, to reach a jam or a dropped card (`JAMMED`, `LOOSE`). Covers
carry only themselves; grooves, ribs and edges locate them, gravity seats them, magnets retain them. Figures as drawn
today `[derived: lanes/mech/cover_check.py, on the drawn covers]` unless tagged (one per column between joint frames since T-0251).

| Cover | Count (MVP) | Rests on | Held by | Sensor (the cover loop, ICD-02 section 6) | Tag |
| --- | --- | --- | --- | --- | --- |
| Lid over a bin column | 3 (one per column, between joint frames: **195.6 mm wide**, and **205.8 in the starter's first column**, from the tower to the first frame; T-0251) | Front edge on the top bin's front; rear edge on the top rail, on the rib in its top slot | Two 6 × 3 mm N48 magnet pairs at the rear, partners in a keeper in the rail's top slot, 2.1 mm apart: 2.76 N a pair `[assumed: cad model]` | Reed in a pocket in the top bin's lintel, centre (x0 + 176, 8, 198.3); its magnet in the lid's underside at (x0 + 179, 8) (T-0275) | plate 5 mm; 300 g, and 316 g for the starter's first `[derived: lanes/mech/cover_check.py, PLA 1.24 g/cm³ assumed]`; load: section 5 |
| Back cover | 3 (one per column, between joint frames: 195.6 × 199 × 3, 205.6 wide in the starter's first column) | Its foot in the groove along the base's rear wall; 1.0 mm under the lid, whose lip overlaps it 2.5 mm | Two pairs at its head, partners in a keeper in the rail's rear slot | Reed in the rail's rear slot, centre (x0 + 108, 235.6, 190); magnet in the cover's boss at (x0 + 112.5, 240.6, 190) | 145 g, 152 the first column's `[derived: cover_check.py]`; a 0.2 mm slit to each frame |
| Tower lid | 1 | The top edges of the tower segment's three walls | Two pairs on a boss, 1.0 mm apart | Reed in a corner boss behind the front wall, 8.5 mm in from the outer face, y 4.5; magnet 4.5 mm further in | 180 g; lifting it does not move the lift's stop (on the shell, section 5) |
| Cap lid | 1 | The cap segment's three walls | Two pairs, as the tower lid | As the tower lid | 109 g |

- **Taking one off**: straight up (lids) or top edge back, then up (back covers); the heavier lid plate takes 8.6 N, the
  tower lid 12.1, the cap lid 11.4, a back cover 5.5 at its head, all under the 15 N mark `[derived from assumed:
  ADR-0018 Amendment 1]`. The machine may stand under a shelf: no cover tilts or hooks.
- **Reach** through an opening, from the back face: 54, 151 and 196 mm `[derived: lanes/mech/cover_check.py]`.
- **The loop**: one input (`^PA0`), every cover's reed and every column joint in series; a cover off stops every move
  (`E_COVER_OPEN`). Reed places and keep-outs (no magnet within 10 mm of a reed's end but its own) are ICD-02
  section 6's `[derived: lanes/elec/scripts/cover_sensor.py, T-0178]`.
- **Not allowed**: a magnet or keeper in a face a load passes through (bin fronts, clip joints, rail end seats,
  saddles); anything proud of a back cover's inner face except at its head (the mast's cable loop passes 1.0 mm away).

## Verification

- `cad` CI: every part within 250 mm; geometry lock (`cad/manifest.lock.json`).
- `lanes/mech/section_check.py` reads `simulation/twin/params.py` and fails if a stack-up in section 5 or a figure in section 6 stops fitting.
- `software/service/test_drawn_wall.py`: `ICD-01-wall.json` equals sections 2 and 3 of this file, value for value, and the service's wall
  equals the twin's at 2, 3 and 4 columns. `simulation/twin/test_icd.py`: the twin's pocket coordinates equal section 2.
- Bench: B-002 steps 21 and 22 (placing), 23 to 25 (tray); B-003 (print accuracy); B-004 (card size).

## Open in this draft

Nothing. Closed since the last count: the X home switch's row (section 6: what it is set with, T-0393); the bridge across position 7's opening and the 1.0 mm lead-ins at the bin seams are drawn (T-0465; section 5, "Where the first raise has no ceiling": the
two places that stay there stay by decision), a joined bin's placement (section 6), the tower standing low at home (section 4), the load
on a lid (T-0247). No figure is ahead of the drawing. Closed since the first draft: the top guide rail's play at the tower (a set screw, T-0328), Z home (ADR-0020), its
ceiling (T-0198) and its lever against the ceiling (T-0228, T-0255), the wall-end leaf for the read lever (T-0255), scratch pockets (one per level, T-0094; moved in the twin by T-0196), depth, tray floor and lift tolerance (T-0094), the photo
station's place (T-0088), the base's layout (drawn by T-0183), the covers (section 7, T-0198). Each is in
[`README.md`](README.md).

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
  62.7 above, now 64.2: T-0287; 76.8 toward the tower).
- 2026-12-10, T-0198: **the ceiling at home** budgeted at all three trips (section 4); the tower's stop slotted down
  only and set against column 0 (section 5; a fixed stop fails when the tower's stack stands over 0.32 mm higher than
  column 0's); what a lid may carry under the lift's budget (section 5: 2 kg needs an 8 mm lid; the drawn 5 mm carries
  0.51 kg); the covers listed (new section 7); T-0093's land webs and the beam's forward limit (section 5; the travel
  rule stays in ICD-03); the photo station as ADR-0013 Amendment 1 decided (sections 3 and 5); the 3 × 3 row
  corrected to 46 pockets and 3,910 cards; three rows tagged.
- 2026-12-10, T-0228: the D2F read off its drawing. Section 5: the tower's tab reaches Y_bin 178.8 and leads in 1.5 mm;
  new row "The Z home line": the lever rides the ceiling at travel height (a keeper would need 0.5 mm per switch), the
  line it rides has 1.0 mm lead-ins and no gap over 2 mm, and the Z home switch is the highest-OP of the four (≥ 5.9).
  Section 6: the wall-end row flags the read lever's tip (Z_bin −15.95) and the leaf's force (rework proposed).
- 2026-12-13, T-0255: section 4 gains "The Z home lever at travel height": every term that moves the ceiling counted at
  the three places it rides; the lever may trip at travel (0.27 under a bin, 0.55 under a lid at 0.53 kg) but never past
  its overtravel, `HOME`'s retract releases it, and fw reads `Z_STOP` only in `G28 Z`. Section 5: the Z home switch is
  the highest-OP D2F **measured at 6.0 or more**; the lid row 0.53 / 0.98 kg (A at 179.85). Section 6: the wall-end row
  states one tip (Z_bin −15.95); leaf 1.8 × 8 mm, datum X +93.7 slotted ±3.2, trip X +100.5, 0.99 N at the hard stop;
  `MEASURE_WALL` within 0.74 mm; the trip within ±3.15 / 3.60 / 4.05 mm.
- 2026-12-22, T-0287: the lids as drawn (sections 5 and 7): 195.6 mm wide, 205.8 in the starter's first column, 300 and 316 g,
  8.6 N to take the heavier off (were 196 or 216 mm, 332 g, 8.8 N), with the other covers' sizes and weights; the load figures are for the narrower and do not move. The
  overhang above Z_bin −2 is 64.2 mm (C7's mount plate; was 62.7). Section 6: the leaf's room to the cap's wall is 4.2 mm at
  the lever's tip and 3.6 mm at its free end. Section 4: the bench step that decides the lever's overtravel (B-002 step 42).
- 2026-12-22, T-0297: the top guide rail as drawn, in a row of its own (section 5): cut per column, on the tower's one socket
  and the joint frames' ribs, located across by the frames only; what the socket's 0.5 mm of play costs at bin column 0 is
  stated and open. The Z home line's lead-in beside an open gap is 4.7 mm on both edges (was 3.1 on the far one). Section 6:
  the joint frame's tabs.
- 2026-12-23, T-0330: section 6, the wall-end switch as drawn (T-0305): the striker leaf's front top corner is cut away over
  Z_bin −15; the switch is set on the bench by calipers (was a 2.5 mm hex key in the cap), with its budget: at most 0.2 mm
  late, so `MEASURE_WALL`'s 0.74 mm and the count's ±3.15 / 3.60 / 4.05 mm stand, and at most 0.28 mm early, so the lever
  takes 1.01 N at the hard stop (was 0.99) and the leaf 12.0 MPa; a switch at OP 5.3 is accepted.
- 2026-12-23, T-0328 (cad): the top guide rail's tower end is backed by a set screw through the socket's rear pad (section 5), so
  the open point of T-0297 is closed. The socket's web and pad stay 0.5 mm off the rail; no other figure of this document moves.
- 2026-12-23, T-0379: section 6 names what homes X (the cart plate's left edge on a switch on a bending stem) and the left hard stop
  (a post), both drawn in the tower base; sized by T-0373. No other figure changes.
- 2026-12-24, T-0386 (app): sections 2 and 3 are also a data file, `ICD-01-wall.json`, which the twin and the service read. No figure changes.
- 2026-12-24, T-0417: section 5 gains "Reach home": the switch, the ramp on the head that presses it and the hard stop, all on the root block; section 4's Y row says
  where zero trips. The travel (117 mm) and the zero (cup at Y_bin 155.5) are unchanged.
- 2026-12-24, T-0418 (cad): section 4 names the face the setting feelers touch, the top of the Z home switch's ear at b + 15.0. The switch's
  screws are turned round (heads toward the tower, ADR-0016 Amendment 4 D4). No figure of this document changes.
- 2026-12-25, T-0196 (sim): section 3's scratch row states one pair, 2 and 8, as decided by T-0094, and `ICD-01-wall.json` says the same, so
  the twin and the service use it. Pocket 9 is storage; the storage counts (17, 29, 41) do not change.
- 2026-12-25, T-0247: section 4 budgets the tower standing lower than column 0 (up to 1.1 mm): it closes with `dz_max` at 0.9 and no firmware
  change, but the lead-ins at the tower's seam must be 2.5 mm, not 1.0 (section 5, "The Z home line"). Section 6 gains "Bin placement" (what the drawn joint
  gives, against the 3.0 mm the calibration takes) and what the cart carries for the cables; the cable loop's row follows the drawn chain; the joint frame is
  two pieces. Section 5: the shelf must hold 271 mm at the tower; the overhang above Z_bin −2 is 106.0 on the cart and 74.0 on the lift (was 64.2); 5.5 mm of rib at a
  seam (was 4.0); the load a person is told is 0.45 kg.
- 2026-12-25, T-0460 (cad): the 2.5 mm lead-ins at the tower's seam are drawn (sections 4 and 5). Section 5's stop row: the tab leads in 1.85 mm (was 1.5) and
  says what to do when the tab reaches the bottom of its slots. The lever does rise between the two lead-ins, which section 5 had ruled out; it slides out.
- 2026-12-26, T-0464 (mech): section 5 gains "Where the first raise has no ceiling"; "Open in this draft" names what T-0465 has to draw. No drawn figure changed.
- 2026-12-26, T-0465 (cad): both are drawn. Section 5: "The Z home line" (4.7 mm only at the first column's left edge, 1.0 at every other bin edge) and "Where the first raise has no
  ceiling" (two places, both by decision). "Open in this draft" is down to T-0393.
- 2026-12-27, T-0393 (mech): section 6's X home row says what the switch is set with, a 10 mm strip of a card behind the lever (was "a Magic card"), and the room it has. Section 4
  names TH-P16's two marks and the face they are read to. No figure of the budget and nothing drawn changed. "Open in this draft" is empty.
- 2026-12-28, T-0482 (mech): section 4 says how far the peel posts alone let a flat card hang (0.6 mm; was not stated): their tips are 34 mm apart and 2.5 mm behind
  the lip (were 30 and 2). No other figure changes, and the head's 40 × 40 mm and the walls a post blocks (section 5; ICD-03 section 6) stay as they are.
- 2026-12-31, T-0587 (elec): section 4's row "Tube and head cable": the tube is cut 2.1 m (was 2.0) and the cup switch's pair 2,150 mm (was 2,050), counted to their ends at the
  pick head; ICD-02 section 4 has the working. No dimension of a part changes.
