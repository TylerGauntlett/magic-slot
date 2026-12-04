# Interface control documents

Each ICD is the contract at one boundary between lanes. When two lanes disagree, the ICD wins
(`meta/PROTOCOL.md`). All six are **Draft**; they are frozen at G2, after which a change needs an ADR.

Drafted 2026-12-04 by T-0023 from the F1 decisions: ADR-0002, 0003, 0005, 0006, 0012, 0013, 0015, 0016 and the
findings they cite. ICD-05 was written earlier by its owner (T-0018). The other five were drafted by `sys` on the
owners' behalf: each owner lane now owns its file and should correct it rather than work around it.

## The six

| ICD | Boundary | Owner | Consumers | Status | Drafted from |
| --- | --- | --- | --- | --- | --- |
| [ICD-01](ICD-01-mechanical.md) | Mechanical: frames, pocket grid and numbering, axis travel, envelopes | `mech` | `cad`, `fw`, `sim`, `app`, `elec`, `vision`, `docs` | Draft | ADR-0003, 0012, 0013, 0015, 0016; finding T-0057 |
| [ICD-02](ICD-02-electrical.md) | Electrical: supplies, board channels, Pi signals, moving cables | `elec` | `fw`, `mech`, `cad`, `app`, `bom`, `docs`, `sim` | Draft | ADR-0005, 0012, 0013, 0016 |
| [ICD-03](ICD-03-motion.md) | Motion: named commands, what the service reads, error strings | `fw` | `app`, `sim`, `qa` | Draft | findings T-0015, T-0041, T-0059 |
| [ICD-04](ICD-04-service-api.md) | Service API: between the web app and the service | `app` | `app` (web UI), `sim`, `docs`, `qa` | Draft; **every path is a first guess** | `lanes/app/RECORD.md`; finding T-0059 |
| [ICD-05](ICD-05-catalog-schema.md) | Catalog schema: logs, placement, suspect pockets | `app` | `sim`, `vision`, `qa`, `docs` | Draft; amendment pending (conflict 10) | T-0018, ADR-0012 |
| [ICD-06](ICD-06-vision.md) | Vision: capture geometry and lighting; picture in, identification out | `vision` | `app`, `elec`, `mech`, `cad`, `qa` | Draft | ADR-0006, 0013; findings T-0017, T-0058 |

How mature each is: ICD-05 has executed DDL behind it; ICD-01 and ICD-03 restate decisions that a script or a test
suite already checks; ICD-02 and ICD-06 restate ADRs nothing has exercised; ICD-04 is new text with no decision behind it.

## Unresolved conflicts between lanes

Found while drafting. "Draft takes" is what the ICD says today so that work can continue; "Settles it" is the task
or edit that would close it. None needs Tyler: where one is a matter of taste it is in the finding as a judgment call.

| # | Conflict | Between | Draft takes | Settles it |
| --- | --- | --- | --- | --- |
| 1 | **Level pitch is 90 mm or 100 mm.** ADR-0003, the architecture, finding T-0057 (headroom 49.2 mm) and the cad parts built before today use 90. ADR-0016 needs 100 for a 15 mm beam band. The twin's `PITCH_Z_MM` is already 100; its `POCKET_MOUTH_MM` (56.5) and `TRAVEL_Z_MM` (160) are still the old values | `mech` (ADR-0003 against ADR-0016), `cad`, `sim` | 100 mm (ICD-01 section 2), the newer decision, by the lane that owns it | `cad`: check T-0065's shell (PR #45) is 100 high. `sim`: T-0063 updates the stale constants. `mech`: mark ADR-0003's geometry table superseded |
| 2 | **Track travel and rail length.** ADR-0012 fixed "at most 635 mm on a 700 mm rail" and a 576 mm pocket span. ADR-0016 adds the well: 649 mm of travel, a rail of about 750 mm whose availability nobody has verified | `mech`, `fw`, `bom` | 649 mm, home at the well (ICD-01 section 4) | `bom`: look up a 750 mm (or longer, cut) 2020 rail. If none, the fallback in ADR-0016 (a well inside a pocket column) returns to 576 mm |
| 3 | **Which way Y runs, and which row is "front".** ADR-0003 and the twin measure reach from the picker, so row 0 at 48.5 mm was the front row when the picker stood in front of the wall. ADR-0015 moved the picker to the back: the twin's row 0 is now the rear row (the demo draws it so) while the constant is still called `FRONT_POCKET_Y_MM`. ADR-0016 measures Y from the front face instead. Reach travel is 200 mm in ADR-0003 and 117 mm in ADR-0016 | `mech`, `sim`, `fw`, `cad` | Two named frames with a conversion; row 0 = rear; reach 117 mm (ICD-01 section 1 and 2) | `sim` (T-0063): rename the constant, use 117. Everyone: say "bin frame" or "motion frame" when giving a Y |
| 4 | **Where the photo station is.** ADR-0013: in the plinth, in front of the input pocket on the bottom level. ADR-0015 and the twin: under a floorless pocket behind the feed tray on the top level, camera in the pocket below. ADR-0016: suggests the foot of the lift well, which would give two pockets back | `elec`/`vision` (ADR-0013), `mech` (ADR-0016), `sim` | The twin's layout (pockets 19 and 1), because the demo and the state machine already run on it | New task, `elec` with `vision`: station in the well or behind the feed; update ADR-0013. Worth doing before `cad` draws the input/output bin's floor |
| 5 | **The tray switches have no input, and two documents want different things.** ADR-0016: three switches in series on one input. The state machine: forgets the height of *the* tray that opened, which needs one input per tray. ADR-0005's pin table has neither | `mech`, `app`, `elec` | One series loop to a Pi GPIO (ICD-02 section 3); on "open" the service forgets all three tray heights, which costs one touch each | `elec`: confirm the pin, or move the loop to a board input. `app`: one line in `STATE_MACHINE.md` |
| 6 | **How the lift homes, and how `HOME` is safe with the cup down in a pocket.** Finding T-0015's sketch homes reach first and puts the lift's switch at the bottom. Finding T-0059 needs the lift raised first. ADR-0016 allows a level change (and so a full-height lift move) only in the well, and leaves 1.9 mm above the beam at travel height, so a blind raise can hit the bin above | `fw`, `app`, `mech` | The rule only: lift first, then reach, then track, then find zero in the well (ICD-03 section 4). The means is open | New task, `fw` with `mech`: choose the means (an upward-facing "ceiling" switch on the lift carriage is the obvious candidate) and write `[homing_override]`. ADR stub not written: the choice needs the retriever drawn first |
| 7 | **"Confident" is wrong about the printing 9.2 % of the time, and nothing downstream expects that.** Finding T-0058 measured it on real images. R1 asks for the exact printing. The state machine sends every non-confident card to the reject tray, which at 34 % to review would reject a third of a stack. `lanes/qa/thresholds.md` (in review) asks for 0 confident-and-wrong in 1,500 | `vision`, `app`, `qa`, requirements | A three-way outcome, `exact` / `name_only` / `none`; `name_only` cards are filed and listed for review (ICD-06 sections 2 and 3) | `vision`: the printing rule (finding T-0058, next task 1). `app`: `name_only` path in the state machine and the Review screen. `qa`: split TH-R1 into wrong name and wrong printing |
| 8 | **What the camera sees behind the card.** Both recognition runs lose 6 to 7 points of name accuracy on a black background. At the station the background is whatever is above the held card: the head, the beam, the underside of a bin | `vision`, `mech`, `cad` | Stated as undefined (ICD-06 section 1) | `cad` (T-0060, pick head): a light, matte backing plate on the head, larger than the card, or `vision` shows the outline step copes without one |
| 9 | **Scratch pockets: two on the top level, or one per level.** The twin reserves 20 and 21, both on the top level. ADR-0016 asks for one on every level so a dig never crosses levels (each crossing is a trip to the well) | `sim`, `app`, `mech` | The twin's two (ICD-01 section 3) | `app` (T-0062 or the planner task): measure the cost of cross-level digs in the twin, then set the roles |
| 10 | **ICD-05 and the state machine disagree.** Finding T-0059 lists the edits: two service tables, more `cause` values, the service writing a `correction`, a "missing" card, and section 3.6's "a fault marks both pockets" replaced by the touch table | `app` (both sides) | ICD-05 unchanged | The first proposed task of finding T-0059. Not done here: it is the owner's own file and already written up |
| 11 | **"The user never reaches inside" against two states that need a hand inside.** ADR-0015 requirement 5; `JAMMED` (card lodged in a pocket mouth) and `LOOSE` (card dropped in the corridor) in the state machine. No drawing gives access | `mech`, `cad`, `app`, `docs` | Listed as open in ICD-01 | `cad`/`mech`: lift-off lid as the service access, and a corridor floor that lets a card slide to a clean-out slot. `docs`: say "never in normal use; lid off to clear a fault" |
| 12 | **Tray tolerances differ between two documents written in parallel.** ADR-0016: re-seat within ±0.7 mm (target ±0.3), droop under 1.5 mm, with its own estimate of 0.93 to 1.0 mm. `lanes/qa/thresholds.md` (in review): ±0.25 mm and droop at most 1.0 mm, which the design's own estimate does not clear. The same page asks for a three-touch confirm where the state machine uses a second touch | `qa`, `mech`, `app` | ADR-0016's numbers (ICD-01 section 5), because they come with a design and bench steps | `qa`: bring TH-Y1, TH-Y5 and the confirm rule into line when T-0020 is reviewed or in its first follow-up |
| 13 | **Motor run current: 0.8 A or 1.0 A.** Finding T-0015's sketch against ADR-0005's power budget | `fw`, `elec` | 1.0 A RMS (ICD-02 section 2): `elec` owns it and the budget was computed with it | `fw` takes it when the first config is written; B-002 stage 2 tunes it |
| 14 | **The architecture no longer describes the machine.** `docs/ARCHITECTURE.md` still has a picker in front of open blocks, a camera on the carriage, 90 mm blocks and rack drives, with "proposal pending" notes from before ADR-0015 and ADR-0016 | `sys`, all | The ICDs follow the ADRs, not the architecture | New task, `sys`: rewrite the Concept, subsystem table and build stages from ADR-0015/0016 and these ICDs; list it in `human/REVIEW.md` |

Settled earlier and only waiting for a text edit: pocket clearance is 0.7 mm, not ADR-0003's 1.0 (finding T-0057);
the vacuum sensor is on the Pi (ADR-0012); pick and place are sequenced by the service, not by macros (finding T-0015).

## Not covered by any ICD yet

- **The base module's inside.** Track rail and cart, lift-motor trough, pump, valve, sensor, control board, 24 V
  adapter and the Pi all go in a base 70 mm high `[assumed, ADR-0015]`. No drawing or budget shows they fit. Proposed as a task.
- **Calibration.** Who measures the column and level offsets, how, and where they are stored touches ICD-01, ICD-03
  and ICD-04. ICD-03 section 4 takes a first position (the table lives in the firmware).
- **The recognition index**: how a new one reaches the Pi (ICD-06 section 4).

## Rules for editing

- The owner lane edits its ICD freely while it is Draft, and adds a line to the file's change log.
- A consumer that needs a change proposes it in a finding; the synthesizer routes it to the owner's inbox.
- Numbers keep their evidence tags. A number that exists in `simulation/twin/params.py` must match it; the twin is where a bench result lands first.
