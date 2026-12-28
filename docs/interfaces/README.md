# Interface control documents

Each ICD is the contract at one boundary between lanes. When two lanes disagree, the ICD wins over any ADR, finding,
report, drawing, config or test; only Tyler's recorded decisions and a bench measurement rank above it. The twin,
cad's parts and the demo carry the ICDs' values and do not outrank them; the demo (the blueprint) rules on what the
machine is and does, not on any number. The full order is
[ADR-0021](../decisions/ADR-0021-authority-order-and-freeze.md).

All six are **Frozen** since gate G2 (2026-12-28, R-20261228-1511-synthesizer, at the commit after eaadbc7a, where the `order point` job's run
52323274917 read the whole hardware gate green). Frozen covers names, shapes, frames and pin tables; since the
freeze those change only by an ADR naming every lane affected. A bench measurement may still replace an `[assumed]`
value with one change-log line, and tuning values (speeds, currents, timeouts, pass marks) stay outside the freeze
(ADR-0021 decision 5).

Drafted 2026-12-04 by T-0023 from the F1 decisions: ADR-0002, 0003, 0005, 0006, 0012, 0013, 0015, 0016 and the
findings they cite. ICD-05 was written earlier by its owner (T-0018). The other five were drafted by `sys` on the
owners' behalf: each owner lane now owns its file and should correct it rather than work around it.

## The six

| ICD | Boundary | Owner | Consumers | Status | Drafted from |
| --- | --- | --- | --- | --- | --- |
| [ICD-01](ICD-01-mechanical.md) | Mechanical: frames, pocket grid and numbering, axis travel, envelopes | `mech` | `cad`, `fw`, `sim`, `app`, `elec`, `vision`, `docs` | **Frozen** (G2, 2026-12-28). Before: Draft, **ready to freeze** (T-0393, 2026-12-27: the X home switch's row says what the switch is set with, its room held by `lanes/mech/home_strip.py`). The bridge and the 1.0 mm lead-ins that give `HOME`'s first raise its ceiling are drawn (T-0465). A joined bin's placement and the tower standing low at home are stated since T-0247 (2026-12-25; sections 4 and 6). The 2.5 mm lead-in at the tower's seam (section 5) is drawn since T-0460. The top guide rail's play at the tower is closed by a set screw (section 5, T-0328) | ADR-0003, 0012, 0013, 0015, 0016, 0027; findings T-0057, T-0297 |
| [ICD-02](ICD-02-electrical.md) | Electrical: supplies, board channels, Pi signals, moving cables | `elec` | `fw`, `mech`, `cad`, `app`, `bom`, `docs`, `sim` | **Frozen** (G2, 2026-12-28). Before: Draft, **ready to freeze** (T-0300, 2026-12-25; C-2083) | ADR-0005, 0012, 0013, 0016 |
| [ICD-03](ICD-03-motion.md) | Motion: fourteen named commands, what the service reads, error strings | `fw` | `app`, `sim`, `qa` | **Frozen** (G2, 2026-12-28). Before: Draft, ready to freeze (T-0313) | findings T-0015, T-0041, T-0059; ADR-0020 |
| [ICD-04](ICD-04-service-api.md) | Service API: between the web app and the service | `app` | `app` (web UI), `sim`, `docs`, `qa` | **Frozen** (G2, 2026-12-28). Before: Draft, **ready to freeze** (T-0491, 2026-12-28; no change is expected after the mark: T-0447, T-0451 and T-0487 change no name; T-0431 merged before it). Written out as `software/app/openapi.yaml`, held to the text by a test (T-0219). Every path and method has a route since T-0454, each answer held to that file, and a test fails when one is missing on either side. | `lanes/app/RECORD.md`; findings T-0059, T-0150 |
| [ICD-05](ICD-05-catalog-schema.md) | Catalog schema: logs, placement, suspect pockets | `app` | `sim`, `vision`, `qa`, `docs` | **Frozen** (G2, 2026-12-28). Before: Draft, **ready to freeze** (T-0491, 2026-12-28; no change is expected after the mark: T-0447, T-0451 and T-0487 change no name; T-0431 merged before it). The freeze covers every table and view but the service's own `service_…` tables (section 5) | T-0018, ADR-0012; finding T-0059 |
| [ICD-06](ICD-06-vision.md) | Vision: capture geometry and lighting; picture in, identification out | `vision` | `app`, `fw`, `docs`, `elec`, `mech`, `cad`, `qa` | **Frozen** (G2, 2026-12-28). Before: Draft, **ready to freeze** (T-0208; kept by T-0237, T-0258, T-0282 and T-0294: every folder, reserved name, pin, exit code and manifest field in section 5 is `release/firmware/install.sh`'s and `vision-index.yml`'s as built, and `software/recognition/test_icd06.py` fails when they part; the re-run rule is closed, T-0256. The service's half of section 5 is not built (`app`, T-0324) and is marked so: a contract without code does not block a freeze, since no name in it is open) | ADR-0006, 0013; findings T-0017, T-0058, T-0212 |

How mature each is: ICD-05 has executed DDL behind it; ICD-01 and ICD-03 restate decisions that a script or a test
suite already checks; ICD-02 and ICD-06 restate ADRs nothing has exercised; ICD-04 is new text with no decision behind it. *[That was 2026-12-04. Since then
the service, the recognition and the cable checks run against ICD-04, ICD-06 and ICD-02 in CI (T-0220, 2026-12-25).]*

## Conflicts between lanes

First listed while drafting (T-0023, rows 1 to 14); brought up to date by T-0096 on 2026-12-05 from what merged
since (rows 15 to 18 are new). "Draft takes" is what the ICD says meanwhile so that work can continue; "Settles it"
names the owner's task. A closed row stays in the list so its number keeps meaning the same thing. None needs Tyler:
where one is a matter of taste it is a judgment call in a finding.

**Open: none. Closed: sixteen** (1, 2, 4 to 8, 10 to 18). **Closed with a remainder named in the row: two** (3: an old
name in two scripts; 9: `sim` T-0196). *[Recounted 2026-12-23 by T-0371: rows 5, 8 and 18 closed, row 2 had been closed by
T-0297, the remainders of rows 4 and 7 are done.]* Rows 9, 12, 15, 16 and 17 were closed by T-0094 (2026-12-06). *[Counts updated
2026-12-06 by T-0139: row 10's remainder closed, row 11 closed by ADR-0018. Recounted 2026-12-10 by T-0198: rows 9 and
17 were counted closed with a remainder in their cells; row 17's remainder is done (`docs/ARCHITECTURE.md` no longer
says 244) and row 9's is not (T-0196); row 11's remainder (ICD-01 listing the covers) is done; row 4 is settled by
ADR-0013 Amendment 1 with the drawing left.]*

| # | Conflict | Between | State | Draft takes | Settles it |
| --- | --- | --- | --- | --- | --- |
| 1 | **Level pitch is 90 mm or 100 mm.** ADR-0003 and the first cad parts used 90; ADR-0016 needs 100 for a 15 mm beam band | `mech`, `cad`, `sim` | **Closed** (2026-12-05). The twin's pitch is 100, its mouth 37.8 mm and its lift travel 141.3 mm, read by `test_icd.py` from ICD-01 `[measured: T-0063; 94 twin tests pass, this session]`; the drawn shell is 273 mm high = 70 + 2 × 100 + 3 `[measured: cad lock, T-0067]`; ADR-0003's geometry tables are marked superseded (T-0066). **What remains** is not the pitch: the lift tolerance it hid is row 16 | 100 mm (ICD-01 section 2) | Done: T-0063, T-0067, T-0066 |
| 2 | **Track travel and rail length.** ADR-0012 fixed at most 635 mm on a 700 mm rail; ADR-0016 adds the well: 649 mm of travel `[derived: ICD-01 section 4]`, a rail of about 750 mm `[assumed]` whose availability nobody has verified | `mech`, `fw`, `bom` | **Closed** (T-0297, 2026-12-22): the travel is 216 N + 1 mm (433, 649, 865 at 2, 3, 4 columns) and both rails are cut per column, 543 mm in the starter and 216 mm in each add-on (ADR-0027 section 2), from bars that `bom` looked up (T-0077). ICD-01 sections 4 and 5 state both, as drawn | 216 N + 1 mm, home at the well (ICD-01 section 4) | Done: T-0077, T-0166, T-0187, T-0252, T-0297 |
| 3 | **Which way Y runs, and which row is "front".** ADR-0015 moved the picker behind the pockets; ADR-0016 measures Y from the front | `mech`, `sim`, `fw`, `cad` | **Closed on the twin side** (T-0063): row 0 is the rear row, `REAR_ROW_Y_BIN_MM` 145.5 and `FRONT_ROW_Y_BIN_MM` 48.5, reach travel 117 mm, both frames tested against ICD-01 `[measured: T-0063]`. **What remains:** the old name `FRONT_POCKET_Y_MM` survives as an alias read by `cad/parts/bin_shell.py` and `lanes/mech/section_check.py` (T-0371: `test_macros.py` no longer reads it, and the depth is done, row 17) | Two named frames with a conversion; row 0 = rear (ICD-01 sections 1 and 2) | The alias: whichever of `cad`, `mech`, `fw` next touches its file drops it, then `sim` removes it. The depth: row 17 |
| 4 | **Where the photo station is.** ADR-0013: in the plinth; ADR-0015 and the twin: under a floorless pocket behind the feed tray (7 above 1); ADR-0016: suggests the foot of the lift well. The demo draws the lights 31 mm either side (finding T-0103) | `elec`, `vision`, `mech`, `sim` | **Closed** by ADR-0013 Amendment 1 (T-0088), 2026-12-09: the card is photographed held at travel height over **7**, the camera in bay **1** below, lens face Z_bin 30.0, 112.8 mm under the card; ICD-01 sections 3 and 5 state it (T-0198). Its remainder is done: the station is drawn (T-0217), `recog` finds the card in it (T-0237) | The twin's layout (positions 7 and 1), because the blueprint and the state machine run on it (ADR-0021 decision 3) | `elec` **T-0088**, then `cad` T-0061 draws it |
| 5 | **The tray switches.** ADR-0016: three switches in series on one input. The state machine and the twin (one seated signal per tray, T-0063) want to know which tray opened | `mech`, `app`, `elec` | **Closed** (T-0371, 2026-12-23) by ICD-02 section 3 (`elec` T-0071, T-0179; the switch's place T-0069): one switch per tray, each on its own Pi input, GPIO 17, 27 and 22 for trays 10, 11 and 12, low = seated. The service and the twin read `tray_seated(pocket)`, one answer per tray, and forget only the opened tray's height. ADR-0008 section 3 still decided for one bit; it carries a dated mark. Which tray takes which pin stays `[assumed]`, in order of pocket column. The code that reads the pins on a Pi is not written (`app`, proposed by T-0341): a contract without code, no name in it open | Three inputs, one per tray (ICD-02 section 3) | Done: T-0069, T-0071, T-0179 |
| 6 | **How the lift homes, and how `HOME` is safe with the cup down in a pocket** | `fw`, `app`, `mech` | **Closed** by ADR-0020 (T-0072): one upward switch on the beam, lift zero at the top, trip 1.0 mm above travel height `[assumed]`, run in real Klipper `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47370584653/job/145172076331, 2026-12-04]` | ICD-03 section 4 | Done. The stop the switch meets in the tower is `mech`/`cad`'s to place (ADR-0020 decision 3) |
| 7 | **"Confident" was wrong about the printing 9.2 % of the time** `[measured: finding T-0058]`, and nothing downstream expected that | `vision`, `app`, `qa` | **Closed on the vision and qa sides.** Vision returns `exact` / `name_only` / `none` and is never `exact` between printings that print the same collector line (T-0073). qa split the marks: **TH-R1a** wrong name, **TH-R1b** wrong printing; **TH-R2a** `none` at most 10 in 100, **TH-R2b** `name_only` about 50 % accepted for the MVP, target 25 % `[assumed: lanes/qa/thresholds.md]` (T-0090). Its remainder is done: the service files a `name_only` card and lists it for review (T-0085) | A three-way outcome; `name_only` cards are filed and listed for review (ICD-06 sections 2 and 3) | `app` **T-0085** |
| 8 | **What the camera sees behind the card.** Both recognition runs lose 6 to 7 points of name accuracy on a black background `[measured: findings T-0017, T-0058]` | `vision`, `mech`, `cad` | **Closed** (T-0371, 2026-12-23) by ICD-06 section 1a (T-0108, T-0208), which names what is behind the card: a gap 2.63 mm across and 3.38 mm along round a centred card, whose brightness may be anything that does not change, then position 7's walls in one matte mid-grey. No plate on the head. The card is found by its calibrated place and the difference from the empty station, in `recog` since T-0237. Its figures are `[assumed]` (synthetic pictures); B-001 part A is the first real one, a value and not a name. Was: both recognition runs lost 6 to 7 points of name accuracy on black `[measured: findings T-0017, T-0058]` | ICD-06 section 1a | Done: T-0108, T-0208, T-0237 |
| 9 | **Scratch pockets: two on the top level, or one per level.** | `sim`, `app`, `mech` | **Closed** by T-0094: one scratch pocket per level, **2 and 8**; 9 returns to storage, so the storage count is unchanged (ICD-01 section 3, with the capacity budget). The twin and the service use them since **T-0196** (2026-12-25). Was open, with data: a three-card dig from the bottom level takes 125 s against 84 s from the top `[computed from assumed: finding T-0063]`; one scratch pocket per level takes a first deck pull from 22.0 h to 18.0 h `[computed from assumed: finding T-0082, seed 0]` | 2 and 8 (ICD-01 section 3) | `mech` **T-0094** (section 3's pocket budget, and what one per level does to R6), then the twin follows |
| 10 | **ICD-05 and the state machine disagreed** (service tables, `cause` values, the service writing a correction, a missing card, section 3.6) | `app` | **Closed** by T-0075 (ICD-05 amended). *[2026-12-06, T-0139: the remainder is closed too.]* ICD-05 section 3.6 carries the mismatch threshold, **0.15 mm** `[assumed: lanes/qa/thresholds.md TH-H1]` (added by T-0092), and `software/service/test_icd05.py::test_the_mismatch_threshold_is_the_one_icd05_section_3_6_states` fails if the service's `MISMATCH_MM` drifts from it; `software/service/test_icd03.py` fails if the state machine uses a command or an error name that ICD-03 does not list. Both ran green in the `service` workflow at 50fafc0 `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51719055367, 2026-12-25]` | ICD-05 as amended | Done: T-0075, T-0092 |
| 11 | **"The user never reaches inside" against two states that need a hand inside** (`JAMMED`, `LOOSE`) | `mech`, `cad`, `app`, `docs` | **Closed** by ADR-0018 (T-0070, Tyler's O-1), 2026-12-06: the top plates and back covers lift off by hand on magnets with the machine powered; one cover loop stops every move while a cover is off; a jam or a dropped card is reached through the top or the back (reach 54, 151 and 196 mm from the back face `[derived]`, `lanes/mech/cover_check.py`). ICD-01 lists the covers, their seats, magnets and sensor places (section 7, T-0198); the cover sensor is chosen (`elec` T-0178, ICD-02 section 6). Whether a hand really gets a card out is first tried on the MVP: a risk (RK-28), not an interface | ADR-0018 | Done: T-0070, T-0178, T-0198 |
| 12 | **Tray tolerances differed between ADR-0016 and the qa page** | `qa`, `mech`, `app` | **Closed** (T-0090; ICD-01's stale note dropped by T-0094): TH-Y1 re-seat ±0.7 mm and TH-Y5 droop under 1.5 mm follow ADR-0016, and the confirm rule follows the state machine's second touch `[assumed: lanes/qa/thresholds.md]`. ICD-01 section 5's tray row now states TH-Y1 and TH-Y5 | ADR-0016's numbers (ICD-01 section 5) | `mech` drops the stale note in **T-0094** |
| 13 | **Motor run current: 0.8 A or 1.0 A** | `fw`, `elec` | **Closed**: `fw` took 1.0 A RMS from ICD-02 (T-0072). *[2026-12-25, T-0220: superseded by ICD-02 section 2, one current per motor: track 0.8 A run and 0.4 A hold, reach 0.49 A, lift 0.306 A (T-0179, T-0201)]* | ICD-02 section 2's currents | Done. B-002 stage 2 tunes it (a tuning value, outside the freeze) |
| 14 | **The architecture no longer described the machine** | `sys`, all | **Closed** by T-0066: `docs/ARCHITECTURE.md` is v1, the enclosed machine. Its depth (244) is row 17 | — | Done |
| 15 | **How high a tray floor is.** ICD-01 section 2 (from ADR-0016: 3 floor + 4 runner + 2 tray) puts it **9.0 mm** above the bin's underside; the drawn tray puts the pile 1.8 mm above a storage floor, **4.8 mm** `[measured: cad lock, finding T-0065]`. The twin holds a strict expected failure on it (`test_tray_floor_equals_icd01_section_2`); a tray-mouth jam reads differently at each height | `mech`, `cad`, `sim`, `app` | **Closed** by T-0094: **4.8 mm**, the drawn tray's (`cad/parts/bin_shell.py` `TRAY_DATUM`), which the twin already used; the strict expected failure is removed; a tray mouth reads 36.0 mm and the jam threshold there is 33.25 mm (ICD-01 section 2). Was: 9.0 mm (ICD-01 section 2); the twin's tray pockets use the drawn 4.8 mm and the test marks the gap | `mech` **T-0094**: one number both use; `sim` removes the expected-failure mark |
| 16 | **The lift's tolerance is bigger than its clearances.** ICD-01 section 4 asks the lift to be within **±2 mm** (ADR-0003's figure, set against 56.5 mm of headroom); under ADR-0016 a travelling card clears the pocket walls by **2.0 mm** and the beam clears the bin above by **1.9 mm** `[derived: ADR-0016]`, so a lift 2 mm out touches something | `mech`, `fw` | **Closed** by T-0094: **±0.5 mm** of a level's calibrated travel height; the drive's own terms sum to 0.37 mm worst case, leaving 1.03 mm at the ceiling and 1.5 mm for a held card's curl; no clearance grows `[derived from assumed: lanes/mech/lift_tolerance.py]`. **At home** (T-0198): 0.15 to 0.28 mm left at the three trips, with the tower's stop slotted and set against column 0, and a lid's load on top limited by the same budget (ICD-01 sections 4 and 5) | ±0.5 mm (ICD-01 section 4); was ±2 mm | `mech` **T-0094**: re-derive the tolerance for the ADR-0016 retriever, or say which clearance grows |
| 17 | **Outside depth: 244 or 247 mm.** ADR-0016 summed 194 pockets + 47 corridor + 3 back panel and left out the 3 mm front wall; the drawn shell is **247 mm** `[measured: cad lock, T-0067]` and ADR-0016 Amendment 1 takes it. ICD-01 section 2's "storage bin outside 216 × 244 × 100" and `docs/ARCHITECTURE.md` still say **244**. (The bin frame's back face at Y 244 is right: Amendment 1 puts the outside front face at −3) | `mech`, `sys`, `cad` | **Closed for ICD-01** by T-0094: bin 216 × 247 × 100, front face at −3, and the four drawn depths (247 / 250 / 251 / 254, T-0165). `docs/ARCHITECTURE.md` too since T-0097 (checked by T-0198: it no longer says 244). *[2026-12-25, T-0200: the screen's frame, drawn since, stands 21 mm in front of the bins at the tower, so the deepest line is **271 mm**; the architecture and the assembly guide say so, ICD-01's depth row does not count the screen yet (`mech`).]* | Was: 244 mm in ICD-01; every drawing and the twin's footprint use 247 | `mech` **T-0094** for ICD-01 (front face at −3, module 216 × 247 × 100); `sys` **T-0097** for the architecture |
| 18 | **ICD-06's `candidates` shape.** ICD-06 section 3 says a list of `{id, name, set, collector_number}` objects for "other printings of the same name"; the code returns a list of bare ids that **includes** the best guess first and holds only printings the evidence does not rule out (finding T-0073) | `vision`, `app` | **Closed** (T-0371, 2026-12-23) by ICD-06 section 2's `candidates` row, corrected by T-0097: a list of bare Scryfall ids, best guess first and included, `[id]` alone when the printing is certain, as `software/recognition/recog.py` returns it. The service stores the ids (`ident_candidate`, T-0085) | Bare ids, as the code (ICD-06 section 2) | Done: T-0097, T-0085 |

Settled earlier and since written into the ICDs: pocket clearance 0.7 mm per side (ICD-01 section 2), the vacuum
sensor on the Pi's I2C (ICD-02), pick and place sequenced by the service, not by macros (ICD-03).

Stale citations outside this file, for their owners: ICD-06 ("Thresholds") and `lanes/vision/RECORD.md` still cite
TH-R1 and TH-R2 by their old single names; the current names are TH-R1a/b and TH-R2a/b (T-0090).

## Freeze plan

Added 2026-12-05 by T-0154; the row-by-row tables, with file and line for every item, are in
[`lanes/sys/findings/T-0154.md`](../../lanes/sys/findings/T-0154.md). No status above was changed. Counts are of
rows in those tables, brought up to `main` at 94e9f57 after ADR-0027 merged `[derived: counted there, section "The
count on main at 94e9f57"]`: 39 frozen-type rows open, 14 with no task.

**What blocks a freeze** is only what the freeze covers (ADR-0021 decision 5): a name, a shape, a frame or a pin
that is open or disagrees with what was built. A value that a G2 check reads blocks the gate, not the freeze. Other
values and stale text block neither, and should be true before the text is frozen.

| Order | ICD | Frozen-type rows open | Of those, no task | Closed mostly by | Largest blocker |
| --- | --- | --- | --- | --- | --- |
| 1 | ICD-01 | 7 | 1 | `mech` T-0166 first, then T-0094 | Pocket numbering by level: a new column renumbers every upper pocket (O-5); "column" names two things |
| 2 | ICD-02 | 6 | 2 | `elec` T-0071 (amended for ADR-0027); `fw` T-0099 | No input for the cover loop or the wall-end switch; tray switches one loop or three |
| 3 | ICD-03 | 11 | 3 | `fw` T-0122, then T-0128, then T-0169 (T-0137 merged and closed three) | What refuses after a probe error; the travel rule; the calibration commands; measuring the wall, its error name, and pocket ids by column in the firmware (no task) |
| beside 1 to 3 | ICD-06 | 5 | 2 | `sys` T-0097; `app` T-0085; `vision` T-0108, T-0074 | A failure is not returned as `outcome: "none"`; `candidates` shape |
| 4 | ICD-05 | 4 | 2 | `app` T-0085; T-0170 | `name_only` cannot be recorded; no calibration tables; pocket states for a new or missing column |
| 5 | ICD-04 | 6 | 4 | `app` T-0150; T-0170 | No code implements it and no test reads it; about half of what the screens need has no task |

*[2026-12-23, T-0371: the table above is the count of 2026-12-05 and is kept as that. Read on `main` at 385d396, what is
still open in each: **ICD-01** T-0196 (the scratch pockets' ids; done 2026-12-25) and T-0247 (the bin placement tolerance; done 2026-12-25); **ICD-02** T-0240 (the
station's lights) and T-0300 (how the Pi's plugs are reached), its tray and cover inputs settled; **ICD-03** and **ICD-06**
marked ready by their owners, `candidates` and the failure record settled; **ICD-04** and **ICD-05** no open decision known, not
yet marked ready while the service's routes are still being added (`sync/DIGEST.md`; T-0220 recounts ICD-04's rows).]*

*[2026-12-25, T-0220: **ICD-04's seven rows in T-0154's table are all closed as far as a freeze goes: 0 open, 0 without a task.** Rows 1, 4
and 5 by T-0150 (what the screens need; a second job answers `busy`; cards taken, a pocket doubted by a person, the vocabulary of
`stopped_because`). Rows 3 and 6 by T-0261 (calibration kinds; decklists, photos, no authentication on the home network). Row 2 by T-0170 and T-0352
to T-0361: capacity and column states in `/status`, and the jobs `add_column`, `check_columns` and `empty_column` exist. Row 7 by T-0219 and T-0341: the
OpenAPI file, its test, and service tests that hold each answer to it. Row 2 waits on
nothing more. Row 7 waits on work and not on a name: the four paths and methods with no route (`GET /photos/{card_id}`, `POST /cards/{card_id}/write_off`, `GET` and `PUT
/settings`), and a test that every path has one. No open task holds those (proposed to `app`).]* *[2026-12-27: built by T-0454.]*

*[2026-12-28, T-0491: **ICD-04 and ICD-05 are marked ready; all six now are.** Row by row in `lanes/app/findings/T-0491.md`: 0 open in either.]*

**How they freeze.** The owner marks its file "Draft, ready to freeze" when its table in the finding is empty, in
the order above, because pocket ids and frames (ICD-01) and inputs (ICD-02) are read by the rest. The synthesizer
sets all six to Frozen in one commit when G2's other criterion holds, so "frozen together at G2" stands.

**What the end-to-end suite (T-0045) has to show for each:** ICD-01, numbering by column at 2, 3 and 4 columns and
the collision sweep on the current envelopes, with no expected failure naming an ICD (one does today:
`simulation/twin/test_icd.py:65`); ICD-02, a tray-open and a cover-open scenario on the signals as the pin tables
state them; ICD-03, the twin driven only through the named commands, with a probe error then `HOME`, a carried
travel under the rule and the wall measured; ICD-06, identification through the synthetic camera in the ICD's
record shape, a failure included; ICD-05, the ground-truth check after a `name_only` card, a column added, a column
missing and a restart mid-move; ICD-04, nothing through HTTP: it is held by its own contract test.

**Stale in the table above, left for T-0139, which edits it:** row 2 (the rail was looked up by T-0077; ADR-0016
Amendment 2 and then ADR-0027 set the lengths; what remains is ICD-01's track row), row 10 (closed: ICD-05 section
3.6 carries the 0.15 mm threshold), row 11 (closed by ADR-0018; what remains is ICD-01 listing the covers).

## Not covered by any ICD yet

- **The base module's inside.** Track rail and cart, lift-motor trough, pump, valve, sensor, control board, 24 V
  adapter and the Pi all go in a base 70 mm high `[assumed, ADR-0015]`. No drawing or budget shows they fit:
  `mech` T-0089.
- **Calibration.** Who measures the column and level offsets, how, and where they are stored touches ICD-01, ICD-03
  and ICD-04. ICD-03 has `SET_POCKET_OFFSET` and keeps the table in the firmware; the method is `fw` T-0098.
- ~~The recognition index: how a new one reaches the Pi~~: covered by ICD-06 section 5 (T-0108, T-0258, T-0294).

## Rules for editing

- The owner lane edits its ICD freely while it is Draft, and adds a line to the file's change log.
- A consumer that needs a change proposes it in a finding; the synthesizer routes it to the owner's inbox.
- Numbers keep their evidence tags. A number that exists in `simulation/twin/params.py` must match it; the twin is where a bench result lands first.
- A disagreement that no ICD covers comes to `sys`, which settles it in an ADR (ADR-0021 decision 1). A new conflict gets the next number here; a settled one is marked closed, not deleted.
