# ADR-0012: Reconciling the first F1 decisions

Status: Proposed
Lanes affected: sys, mech, elec, fw, vision, app, cad, bom, sim, qa, docs
Tier: incremental (synthesizer accepts). It chooses between things the lanes already proposed so that their
documents agree; it adds no headline decision and changes none. Every headline choice it touches is still a
proposal that reaches Tyler through its lane record at G1.

Run: R-20261201-2054-worker (T-0050). No new lookups were made: every figure below is carried from the cited
document with that document's tag, or is arithmetic on such figures and tagged `[derived]`.

## Context

The first eight F1 tasks ran in parallel on 2026-12-01, each before the others had landed. The synthesizer found
nine places where two of their documents assume different things (run R-20261201-2041-synth). T-0023 is about to
draft the ICDs and four tasks are about to draft lane records; they need one set of numbers. The rule used for
every conflict: **the lane that owns the subject decides it, unless another lane has verified evidence that the
owner's assumption cannot work.**

## Decisions

| # | Conflict | Decision | Settled here, or by |
| --- | --- | --- | --- |
| 1 | Light voltage | The lights are the **5 V strip** of ADR-0006, fed from the 24 V rail through a step-down regulator and switched by board output FAN1. Never from the Pi | Here; regulator part and wiring by T-0052 |
| 2 | Lift drive in firmware | Firmware follows ADR-0003: **T8 screw, `rotation_distance: 8`, no `gear_ratio`**. The geared lift motor is dropped as an option | Here |
| 3 | Vacuum sensor wiring | The sensor is read by the **Pi over I2C**, not by the control board | Here |
| 4 | Pump location and X travel | Pump, valve and sensor are **stationary in the plinth**. 576 mm and 648 mm are two different quantities; both stand, with names | Here |
| 5 | Card size | **63.5 × 88.9 mm is the design card** everywhere until B-004 measures real cards | Here; measurement requested by T-0051 |
| 6 | Camera position | Not decided here | **T-0053** (ADR-0013) |
| 7 | Part and bench IDs | `B-nnn` means a bench request and nothing else. Parts are `S-nnn` sourced (bought), `P-nnn` printed, `F-nnn` fasteners | Here |
| 8 | Catalog state for double picks | ICD-05 gains an append-only **pocket check log** and a derived pocket state, `ok` or `suspect` | Here (Draft); re-verify procedure by an `app` task |
| 9 | Architecture text | Seven subsystem rows, three risk rows and one build-stage line are **marked** "proposal pending in lane record" with links. No approved wording is rewritten | Here |

### 1. Light voltage — 5 V strip, powered from the 24 V rail, switched by the board

- ADR-0006 chose a 5 V high-CRI strip; two 100 mm pieces draw about 1.6 W, 0.32 A at 5 V `[derived in ADR-0006]`.
  ADR-0005 switches lights from FAN1, which switches the 24 V supply voltage, and already says "a 5 V or 12 V
  strip needs a regulator".
- **The strip stays 5 V.** `vision` owns the light, the strip is the part B-001 tests, and picture quality is
  what the choice was made on. A 24 V strip would be a new part nobody has looked up.
- **It is powered from the 24 V rail through a 24 V → 5 V step-down regulator, and switched by FAN1 (PC7).**
  The lights therefore stay on the machine's supply and inside ADR-0005's 5 W allowance: 1.6 W ÷ 0.85 regulator
  efficiency `[assumed]` = 1.9 W at 24 V, 0.08 A `[derived]`.
- **Never from the Pi**: not its USB ports and not its 5 V header pins. ADR-0005 holds the Pi's USB load to
  500 mA `[assumed]` and B-001 already says not to power the strip from the Pi.
- Left to **T-0052** (it already depends on this ADR and verifies the board's limits): which regulator; whether
  FAN1 switches the regulator's input or the strip's negative lead; and whether the board's own 5 V rail could
  carry 0.32 A instead, which would remove the regulator. The regulator in ADR-0005's Pi-power table that is
  cheap (DFR0831, 24 V maximum input) has no input margin on a 24 V rail, so it is not assumed here.
- B-001 is unchanged: on the recognition bench the strip runs from a phone charger and is switched by hand.

### 2. Lift drive in firmware — the leadscrew

- `mech` owns the drives. ADR-0003 chose a T8 leadscrew with 8 mm lead and no gearbox, and belts with 20-tooth
  GT2 pulleys on X and Y. The firmware skeleton in `lanes/fw/findings/T-0015.md` was written before that and
  carries a placeholder (`rotation_distance: 40`, `gear_ratio: 5:1`), tagged `[assumed]` there. By coincidence the
  placeholder also works out to 400 steps per mm (200 × 16 × 5 ÷ 40), so anything already run against it moved the
  lift correctly; it still describes a drive nobody chose, and its fallback differs.
- Firmware values that follow from ADR-0003 `[derived; the drive choices themselves are proposals]`:

| Axis | `rotation_distance` | `gear_ratio` | Steps per mm at 16 microsteps | Fallback |
| --- | --- | --- | --- | --- |
| X track | 40 (20 teeth × 2 mm) | none | 200 × 16 ÷ 40 = 80 | printed rack: re-derive |
| Y reach | 40 | none | 80 | printed rack: re-derive |
| Z lift | **8** | **none** | 200 × 16 ÷ 8 = 400 | 2 mm-lead screw: `rotation_distance: 2`, 1600 |

- `max_z_velocity`: ADR-0003 plans on 10 turns per second `[assumed]`, which is 80 mm/s; the skeleton's
  50 mm/s `[assumed]` is the safer starting value and stays until B-002 measures the lift.
- ADR-0005 motor option B (geared NEMA 17 for the lift) and its sentence about a rack-climbing lift no longer
  apply: T-0011 landed and did not choose a climbing lift. All three axes use the 17HS19-2004S1.

### 3. Vacuum sensor wiring — the Pi's I2C bus

- T-0015 verified that Klipper has no configuration section for an MPRLS or any vacuum sensor, so a sensor wired
  to the control board cannot be read. That is verified evidence against ADR-0005's assumption ("a vacuum sensor
  would land here, suitability [assumed]") and it wins.
- The sensor (Adafruit 3965 MPRLS, I2C address 0x18 `[verified in ADR-0002]`) connects to the **Pi's I2C pins**
  and is read by the service. "Is a card on the cup" is a check the service makes between firmware commands,
  not a firmware interlock.
- This fits decision 4: the sensor sits in the plinth beside the pump, so the I2C wires are short and do not
  flex. Whether the sensor board accepts the Pi's 3.3 V logic directly was not looked up `[assumed]`; `elec`
  confirms it when it draws the harness.
- It also constrains T-0053: if the Pi were to ride on the picker, the sensor's four wires would have to ride
  with it, or the I2C bus would have to run the length of the umbilical.

### 4. Pump location and X travel — plinth; two named distances

- `mech` owns the vacuum chain and ADR-0002 gives its reason for the plinth: line length does not matter
  pneumatically (9.8 mL of line, cleared in about 0.24 s `[derived in ADR-0002]`) and one tube replaces six
  flexing conductors. ADR-0003 only listed "pump" inside an `[assumed]` 2.5 kg moving mass, with no argument.
  **Pump, valve and sensor are stationary in the plinth.**
- ADR-0003's 2.5 kg X moving mass stays as an upper bound; removing the pump only lowers it, and the motor
  margin (about 57 N available against 5 N needed `[derived in ADR-0003]`) does not depend on it.
- The two travel figures measure different things and both are right:

| Name | Value | What it is | Use it for |
| --- | --- | --- | --- |
| X pocket span | 576 mm `[derived: 8 column pitches × 72 mm, from the assumed 216 mm block]` | First to last pocket centre on the 3 × 2 wall | Motion planning, move times, calibration table |
| X umbilical allowance | 648 mm `[derived: 3 blocks × 216 mm]` | Whole wall width | Sizing tube and cable only; an upper bound on anything the carriage can do |
| X axis travel (`position_max`) | not fixed here | Pocket span plus overtravel and any station outside the span | ICD-01 sets it. A 700 mm rail with a 65 mm carriage plate allows at most 635 mm `[derived from ADR-0003]` |

- The Z figures differ the same way and get the same treatment: about 160 mm of working travel (ADR-0003),
  180 mm for sizing the tube (ADR-0002). The 2.0 m tube and head cable are unchanged.
- T-0053 may add a photo station outside the pocket span or change the carriage height. The 635 mm rail limit
  and the 2.0 m tube are the two numbers it has to check against.

### 5. Card size — 63.5 × 88.9 mm is the design card

- Two verified sources disagree: 63 × 88 mm `[verified: https://mtg.wiki/page/Card, 2026-12-01]` and
  63.5 × 88.9 mm `[verified: https://draftsim.com/mtg-card-size/, 2026-12-01]`. Neither is a measurement.
- **Anything a card must fit into or be seen within uses 63.5 × 88.9 mm**: pockets, test pockets, pocket pitch,
  camera field. **Anything that must stay inside the card's outline uses 63 × 88 mm**: peel-post spacing, cup
  position, a stand's support ledge. Each size is the conservative one for its job.
- This holds until bench request B-004 (written by T-0051) reports measured cards. Then the measured size
  replaces both and the tag becomes `[measured: B-004]`.
- `docs/REQUIREMENTS.md` R1 keeps "63 × 88 mm": there it names the kind of card, not a design dimension.

### 6. Camera position — decided by T-0053

- ADR-0006 needs about 125 mm of clear height under the held card (110 mm lens to card plus board and mount);
  ADR-0003 assumed a camera on the lift carriage and 56.5 mm of headroom above a full stack. They cannot both
  hold with the camera inside the pocket headroom. T-0053 (lane `elec`, ready, output ADR-0013) chooses between
  a camera on the carriage, the Pi on the picker, and a fixed photo station.
- Until ADR-0013 exists: ICD-01 keeps the pocket figures (56.5 mm headroom, 90 mm level pitch, all
  `[assumed]`) and leaves the carriage envelope and the photo position open; ADR-0003's Z moving mass
  ("…, camera") is provisional; the mech record (T-0031) waits, as the board already says.
- What this ADR fixes for T-0053 to work within: decisions 1 (5 V lights switched by the board), 3 (sensor on
  the Pi's I2C) and 4 (pump in the plinth; 635 mm and 2.0 m limits).

### 7. One ID scheme

| Prefix | Means | Allocated by | Example |
| --- | --- | --- | --- |
| `B-nnn` | **Bench request**, and nothing else. Also the evidence tag `[measured: B-nnn]` | the task that writes the request | B-002 |
| `S-nnn` | **Sourced part**: anything bought | `bom` | S-007, the pump |
| `P-nnn` | **Printed part** | `cad` | P-003, the pick head |
| `F-nnn` | **Fastener** | `bom` | — |

- Why bench requests keep `B`: the prefix is already in `CLAUDE.md` (the evidence tag), the protocol
  (`needs: bench:B-xxx`), several task files and two file names. The bought-part meaning was used nowhere yet
  except one line of `lanes/bom/LANE.md`.
- Three digits, numbered once for the whole project, never reused and never renumbered. The same part has the
  same ID in every document. Variants of one printed part take a letter (P-004a). Things Tyler already owns and
  that are not part of the machine (ruler, phone charger, test cards) get no ID.
- A group not yet broken into parts (the lift axis, in B-002) has no ID; it is named in words until the task
  that chooses its parts allocates them.
- First allocation, applied to B-001 and B-002 in this change. T-0022 starts the BOM register from this table
  and may split a row into several IDs, but must keep the IDs below.

*[2026-12-04, T-0066: the S-015 and S-016 rows were the other way round here. They are swapped to match B-002 and
`release/bom/bom.csv`, which every later document follows: S-015 is the switch, S-016 the spring.]*

| ID | Part | Was |
| --- | --- | --- |
| S-001 | Raspberry Pi 4 (with its power supply and microSD card) | B-001 P-01, B-002 E-02 |
| S-002 | Raspberry Pi Camera Module 3, standard lens | B-001 P-02 |
| S-003 | Raspberry Pi Camera Module 3 Wide | B-001 P-03 |
| S-004 | 5 V white LED strip, 4000 K, CRI ≥ 90 | B-001 P-04 |
| S-005 | Bellows cup, 13 mm, Schmalz 10.01.06.00086 | B-002 V-01 |
| S-006 | Bellows cup, 16 mm, SMC ZPT16BS-B5 | B-002 V-02 |
| S-007 | 24 V pump (Opulo's pump and valve set until 2026-12-29; now Kamoer KVP04-1.1-24, and the valve is S-089: ADR-0002 Amendment 1) | B-002 V-03 |
| S-008 | Comparison pump, Adafruit 4699 | B-002 V-04 |
| S-009 | Comparison valve, DFRobot DFR0866 | B-002 V-05 |
| S-010 | Pressure sensor, Adafruit 3965 MPRLS | B-002 V-06 |
| S-011 | Tube, 4 mm OD × 2.5 mm ID polyurethane | B-002 V-07 |
| S-012 | Fitting, M5 male to 4 mm push-in | B-002 V-08 |
| S-013 | Silicone tube, 3 mm ID × 5 mm OD | B-002 V-09 |
| S-014 | Y or T splitter (not yet sourced) | B-002 V-10 |
| S-015 | Cup contact switch (chosen by T-0054) | B-002 M-01 |
| S-016 | Plunger spring (chosen by T-0054) | B-002 M-01 |
| S-017 | Control board, BIGTREETECH SKR Mini E3 V3.0 | B-002 E-01 |
| S-018 | 24 V supply, Mean Well GST90A24-P1M | B-002 E-01 |
| P-001 | Card stand for the recognition bench | B-001 P-06 |
| P-002 | Light diffuser | B-001 P-07 |
| P-003 | Pick head | B-002 P-01 |
| P-004 | Peel-post inserts (a, b, c) | B-002 P-02 |
| P-005 | Test pocket (two needed) | B-002 P-03, P-05 |
| P-006 | Pocket-mouth lip inserts (a, b, c) | B-002 P-04 |
| P-007 | Hand handle for the pick head | B-002 P-06 |
| P-008 | Bracket, pick head to lift carriage *[drawn 2027-01-01, T-0580: `rig_bracket`, on the machine's root block]* | B-002 P-07 |
| P-009 | Pocket shuttle with snap-in spacers (B-002 stage 2) *[added 2026-12-06, T-0139; drawn 2027-01-02, T-0619: `rig_shuttle`, `rig_key`, `rig_spacer_1`, `_1_5`, `_2`, `_2_5`, `_3_5`; with `rig_bay`, `rig_bay_tail` and `rig_tray`, one tray bay to stand on it]* | — (B-002, "The shuttle") |
| P-010 | Rig column parts: motor mount, nut mount, top bush, home-switch stop, base (B-002 stage 2) *[added 2026-12-06, T-0139; drawn 2027-01-01, T-0580: `rig_foot`, `rig_deck`, `rig_stop`. The nut sits in the machine's own root block (P-028), and there is no top bush]* | — (same) |
| P-011 | Assembly prop, `bin_prop` (a tool, not in the finished wall) *[added 2026-12-06, T-0139]* | — (finding `lanes/cad/findings/T-0121.md`) |
| P-027 | Mast cap, `mast_cap` *[P-027 to P-033 added 2026-12-23, T-0371]* | "P-012 proposed" (`lanes/cad/RECORD.md`, T-0202) |
| P-028 | Beam root block, `beam_root` | "P-026 proposed" (same) |
| P-029 | Reach motor mount, `reach_motor_mount` (ADR-0016 Amendment 3 C7) | — |
| P-030 | Cart bridge, `cart_bridge` (ADR-0016 Amendment 3 C7) | — |
| P-031 | Joint frame, `bin_frame`: the post, the plate over the top rail and the rib; one per bin column (ADR-0027 section 2 and Amendment 4) | the whole frame, before T-0332 cut it in two |
| P-032 | The lift's stop, `bin_tower_stop` (ADR-0016 Amendment 4 D4) | — |
| P-033 | The joint frame's strut, `bin_strut`: one per bin column (ADR-0027 Amendment 4) | the front of P-031, before T-0332 |
| P-034 | Loop arm, `loop_arm`: the cart's arm that the track loop's moving end is tied under *[added 2026-12-24, T-0406]* | — |
| P-035 | The mast loop's foot, `mast_loop_foot`: an angle on the track motor mount *[added 2026-12-24, T-0406]* | — |
| P-036 | Lens film holder: `lens_film_cap` on the camera's lens holder and `lens_film_ring`, which turns the film in it; two prints, one of each *[added 2026-12-26, T-0472]* | — |
| F-001 to F-005 | Fasteners: M5 drop-in tee nuts (F-001), M5 × 12 socket screws (F-002), M3 × 10 and M3 × 16 socket screws (F-003, F-004), thin M3 nuts (F-005) *[added 2026-12-06, T-0139; F-002 retired 2026-12-26, T-0469]* | — (`release/bom/bom.csv`, T-0086 and T-0136) |

*[2026-12-06, T-0139: the IDs after this ADR were handed out by later tasks; the table now lists them up to P-011
and F-005. Next free: **P-012**, F-006, S-043 (`sync/DIGEST.md`). The docs lane's proposed shell-piece IDs (finding
`lanes/docs/findings/T-0106.md`, P-011 `bin_shell` onward) move up by one and start at **P-012**; `cad` assigns them
when the pieces get IDs.]*

*[2026-12-23, T-0371: P-027 to P-033 are listed above as `cad` allocated them (`lanes/cad/RECORD.md`, "Printed-part
numbers"; T-0202, T-0251, T-0253, T-0332). **P-012 to P-026 stay reserved** for the docs lane's fifteen shell pieces; none
is given out, so none has a row, and a file under `release/` or `human/bench/` that uses one fails
`lanes/qa/release_checks.py`. That check reads the
`P-` rows of this table, one ID to a row (a range is not read), so **whoever gives out a `P-` ID adds its row here in the
same pull request**. Next free: **P-037** (P-036 until 2026-12-26, T-0472). `S-` and `F-` IDs after the ones above are in `release/bom/bom.csv` and are
not repeated here; the "next free" figures for them in the note above are out of date.]*

### 8. Catalog state for double picks — a pocket check log in ICD-05

- ADR-0002's third layer of defence (stack-height detection) finds a double pick one visit late, and T-0015
  shows that a firmware fault drops whatever was on the cup. In both cases the catalog's record of a pocket may
  be wrong, and ICD-05 had no way to say so.
- ICD-05 keeps to its own rule (the log is the truth, state is its replay): a new append-only table
  `pocket_check_log` records `suspect` and `verified` events per pocket, and a view `pocket_state` gives each
  pocket's current state, `ok` or `suspect`. No existing table changes. The DDL was executed together with the
  rest of the ICD's schema in this run and the view checked against a three-pocket example.
- Rules added to ICD-05 section 3.6: which pockets become suspect (after a height mismatch, the pocket touched
  **and** the pocket that received the last card taken from it; after a fault with a card in the air, the source
  and the intended destination); the planner neither takes from, digs through nor files onto a suspect pocket;
  only a re-verify or a person clears the state, and differences found are written as `correction` moves.
- Not decided here: the re-verify procedure itself (how the service empties and re-identifies a pocket, and
  where the cards go meanwhile). That is the pick-and-place state machine `fw` proposed for `app` in T-0015.

### 9. Architecture text — marked, not rewritten

`docs/ARCHITECTURE.md` is the baseline Tyler approved at G0. Where a lane now proposes something different, the
approved text stays and gains a note in the form "*Proposal pending in lane record:* …" with links to the ADR
and the record. Marked: the Track, Lift, Pick head, Vacuum, Control electronics, Motion firmware and Camera
rows; the "Double picks", "Printed racks too imprecise" and "Lift drops when unpowered" risks; build stage 3. A
status line at the top explains the marks. When Tyler approves a lane record, the synthesizer replaces the marked
row with the approved wording.

## Edits this ADR requires

Made in this change (inside `docs/` and `human/bench/`):

| File | Edit | For |
| --- | --- | --- |
| `docs/decisions/ADR-0002-pick-head.md` | Tube table, Track row: "648 mm travel" becomes wall width, with the 576 mm pocket span named. Consequences: sensor route is the Pi's I2C pins; "pick macro" and "place macro" become sequences run by the service | 3, 4 |
| `docs/decisions/ADR-0003-axes.md` | X moving mass: pump removed, 2.5 kg kept as an upper bound. Geometry and Z rows: camera position and headroom marked as waiting on T-0053. Card row: design size stated | 4, 5, 6 |
| `docs/decisions/ADR-0005-controller-and-power.md` | Motor option B and the rack-climbing sentence marked not needed. Spare-inputs row: sensor goes to the Pi. Lights: 5 V strip through a regulator, FAN1. `vision` and `fw` consequences updated | 1, 2, 3 |
| `docs/decisions/ADR-0006-camera.md` | `elec` consequence: lights are 5 V from the 24 V rail through a regulator, switched by FAN1 | 1 |
| `docs/interfaces/ICD-05-catalog-schema.md` | `pocket_check_log`, `pocket_state`, section 3.6, entity table and section 5 | 8 |
| `docs/ARCHITECTURE.md` | Marks as listed under decision 9. Called out in `human/INBOX.md` | 9 |
| `human/bench/B-001-recognition-bench.md` | IDs renumbered to the scheme above | 7 |
| `human/bench/B-002-pick-rig.md` | IDs renumbered; test pocket is 63.5 × 88.9 mm; controller row names the chosen board and supply; sensor row says which pins | 3, 5, 7 |

Needed outside this task's files; proposed, not made:

| File | Exact edit | Owner |
| --- | --- | --- |
| `lanes/bom/LANE.md`, Scope | "Part IDs: `B-xxx` bought, `P-xxx` printed, `F-xxx` fasteners." becomes "Part IDs: `S-xxx` sourced (bought), `P-xxx` printed, `F-xxx` fasteners (ADR-0012). `B-xxx` is a bench request." | synthesizer or `bom` |
| `meta/PHASES.md`, "Part IDs" sentence | "(`P-xxx` printed, `B-xxx` bought… see `lanes/bom/LANE.md`)" becomes "(`P-xxx` printed, `S-xxx` sourced… see ADR-0012)" | synthesizer |
| `cad/parts/sample_tray.py`, line 8 | `CARD_W, CARD_L = 63.0, 88.0  # card size, docs/REQUIREMENTS.md R1` becomes `CARD_W, CARD_L = 63.5, 88.9  # design card, ADR-0012`; regenerate `cad/manifest.lock.json` | `cad` (T-0057 can carry it) |
| Firmware config, when the `fw` lane first writes one (the T-0015 skeleton is a finding and is not edited) | `[stepper_z]`: `rotation_distance: 8`, delete `gear_ratio: 5:1`; `position_max` from ICD-01, not 650 and 180 | `fw` |
| `simulation/` config from T-0040, if it copied the skeleton | Same two `[stepper_z]` lines | `sim` |
| `tasks/T-0054-…md`, Goal | "(item M-01)" becomes "(items S-015 and S-016)" | synthesizer |
| `lanes/cad/INBOX.md`, `lanes/bom/INBOX.md` | Old IDs (P-01 to P-07, P-06, V-01 to V-10) read as the new ones in the table above | synthesizer, when routing this finding |

## Consequences

- T-0023 can draft ICD-01, ICD-02 and ICD-03 from one set of numbers: the design card, the two X distances,
  steps per mm, the sensor on the Pi, 5 V lights on FAN1. Only the camera position stays open, behind T-0053.
- T-0052 inherits one question from decision 1: how the 5 V for the lights is made and switched.
- The pocket check log is Draft like the rest of ICD-05; `app` owns it and may reshape it before G2.
- Bench requests B-003 and B-004, being written by T-0013 and T-0051, should take their part IDs from this
  scheme: next free numbers are S-019 and P-009. *[2026-12-06, T-0139: now S-043, P-012, F-006; see the table.]*
  *[2026-12-23, T-0371: next free `P-` is P-034 (P-037 since 2026-12-26, T-0472); `S-` and `F-`: see `release/bom/bom.csv`.]*

**Revisit if**: B-004 measures a card outside both published sizes; T-0052 finds no board output can switch the
lights; T-0053 puts the Pi on the picker (decisions 3 and 4 then need the sensor and tube runs re-checked); Tyler
rejects a lane record whose proposal is marked in the architecture.
