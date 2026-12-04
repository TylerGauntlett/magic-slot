# Lane report — `sys`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

Written 2026-12-04 by T-0030 (run R-20261204-1512-worker-sys) against `main` at 45035a0.

> **Status note (R-20261204-1757-synth, 2026-12-04).** Merged alongside T-0066, which overtook three lines; T-0096 corrects them:
> - `docs/ARCHITECTURE.md` is now v1 and does describe the enclosed machine (its section 8 lists every change
>   since G0). The risk register has 28 rows, not 27.
> - Outside depth is 247 mm as drawn (T-0067), not 244.
> - "About 2,900 cards" for the first build is the full figure. Like for like with G0's 2,600 (at 85 % fill) it is
>   about 2,465. The table in decision 3 is right.

## Summary

The sys lane does not design a part of the machine. It decides **who owns what, what each lane must tell the others,
and which document is right when two disagree**, so that eleven lanes can work at once without colliding. So far it
has produced the risk register (27 risks), one reconciliation of the first lane decisions (ADR-0012), six interface
documents and a list of 14 known disagreements between lanes, each with an owner. All of it is paper: no interface
is frozen, no test yet checks a lane against an interface document, and `docs/ARCHITECTURE.md` still describes the
machine as it was before the enclosed bins (T-0066 rewrites it). **Look first at decision 2**, the rule for which
document wins, and at the capacity table in decision 3: the first build holds about 2,900 cards `[assumed]`, and the
4,000-card target is reached only by adding a third level.

## Headline decisions

### 1. System block diagram and which lane owns each subsystem

**Chosen:** the machine is three groups of things, and every box below has exactly one owning lane.

```mermaid
flowchart LR
  subgraph Phone["Phone or laptop"]
    UI[Web app]
  end
  subgraph Pi["Raspberry Pi 4, in the base"]
    SVC[Service: catalog, planner,<br/>pick-and-place sequencing]
    REC[Recognition]
    KL[Klipper + Moonraker]
  end
  subgraph Base["Base module"]
    BRD[Control board]
    VAC[Pump + vent valve]
    SEN[Vacuum sensor]
  end
  subgraph Bins["Bins, tower and cap"]
    RET[Retriever: track, lift, reach,<br/>cup and contact switch]
    CAM[Photo station: camera + lights]
    TRAY[Three trays + seated switches]
    POCK[Printed pockets]
  end
  UI <-->|ICD-04| SVC
  SVC --- REC
  CAM -->|ICD-06| REC
  SVC -->|ICD-03, nine commands| KL
  KL -->|USB| BRD
  BRD -->|ICD-02| RET
  BRD --> VAC
  VAC -.->|one tube| RET
  SEN -->|ICD-02, to the Pi| SVC
  TRAY -->|ICD-02, to the Pi| SVC
  RET ---|ICD-01| POCK
  SVC ---|ICD-05| DB[(Catalog and move log)]
```

| Subsystem | In plain words | Owner | Decided in |
| --- | --- | --- | --- |
| Pick head, three axes, pockets, lift tower, trays | How a card is picked, moved and stored | `mech` | ADR-0002, 0003, 0015, 0016; `lanes/mech/RECORD.md` |
| Printed parts | Every part drawn as code and proven to fit the printer | `cad` | ADR-0004; `lanes/cad/RECORD.md` |
| Board, motors, supplies, wiring | What is plugged into what | `elec` | ADR-0005, 0013; `lanes/elec/RECORD.md` |
| Motion firmware | Nine named commands; no decisions | `fw` | finding `lanes/fw/findings/T-0015.md`; report not written (T-0034) |
| Camera, lights, recognition | Picture in, card identity out | `vision` | ADR-0006, 0013; report not written (T-0035) |
| Catalog, planner, service, web app | Where every card is; what to move next; what you see | `app` | ICD-05; `lanes/app/RECORD.md` |
| Machine twin and the 3D demo (the blueprint) | A software copy of the machine that every change must pass | `sim` | ADR-0007, 0017; report not written (T-0046) |
| Parts list and orders | Every bought part with a checked price | `bom` | `release/bom/bom.csv`; report not written (T-0037) |
| Pass marks and bench protocols | What "works" means, in numbers | `qa` | `lanes/qa/thresholds.md`; report not written (T-0039) |
| Guides | Assembly, setup, user manual | `docs` | not started (T-0021) |
| Interfaces, cross-lane decisions, risks, release checklist | This lane | `sys` | this report |

Four things differ from the diagram Tyler approved at G0, each already decided by the lane that owns it:

| G0 architecture | Now | Why | Source |
| --- | --- | --- | --- |
| Open blocks, picker in front | Closed, stackable bins; retriever inside, behind the pockets | Tyler's direction | ADR-0015 (Accepted as direction) |
| Camera rides the picker | Camera fixed at a photo station; each card is identified once, at intake | Nothing electronic but motors and switches rides the retriever | ADR-0013 (C-07) |
| Pick and place are firmware macros | The service on the Pi sequences every step; the firmware only obeys | A macro cannot act on what it has just measured `[verified, finding T-0015]` | ICD-03 |
| Vacuum sensor on the control board | Sensor read by the Pi | The firmware has no way to read it `[verified: https://www.klipper3d.org/Config_Reference.html, 2026-12-01, by T-0015]` | ADR-0012 |

**Why:** one owner per subsystem means a disagreement always has someone who must settle it. **Evidence:** the
owner column of `docs/ARCHITECTURE.md` (approved at G0) is unchanged; the four changes are in the ADRs named.
**Judgment call?** Partly: this report draws the machine as the ADRs now describe it while the approved
architecture document still shows the old one (see J-1).

**Not yet shown in the blueprint.** ADR-0017 says a headline decision is not done until the demo shows it. The demo
shows the machine and the process; it does not yet show which lane owns which part or number. T-0084 (the blueprint
panel) adds that and fails the build if a shared number has no single owner.

### 2. The list of interfaces between lanes

**Chosen:** six interface documents (ICDs) in `docs/interfaces/`, one per boundary, each owned by one lane.

| ICD | What it fixes | Owner | How far it can be trusted today |
| --- | --- | --- | --- |
| [ICD-01](../../docs/interfaces/ICD-01-mechanical.md) mechanical | Where things are: pocket grid and numbering, axis travel, the space each part must stay inside | `mech` | Restates decisions a script re-derives (`lanes/mech/section_check.py`) |
| [ICD-02](../../docs/interfaces/ICD-02-electrical.md) electrical | Which supply, socket and pin each motor, output and switch uses | `elec` | Restates ADRs; nothing has exercised it |
| [ICD-03](../../docs/interfaces/ICD-03-motion.md) motion | The nine commands the service may send, and the error names it gets back | `fw` | Six command names already run in the twin; three are new |
| [ICD-04](../../docs/interfaces/ICD-04-service-api.md) service API | What the web app asks the service | `app` | A first guess throughout; no decision behind it |
| [ICD-05](../../docs/interfaces/ICD-05-catalog-schema.md) catalog | How cards, pockets and every move are recorded | `app` | The strongest: a test fails if the software and the document drift |
| [ICD-06](../../docs/interfaces/ICD-06-vision.md) vision | What the photo station must provide; what an identification returns | `vision` | Restates ADRs; the three-way result is being built (T-0073) |

**Which document wins a disagreement.** Highest first:

1. **Tyler's recorded decisions**: `docs/REQUIREMENTS.md`, the G0 list in `human/GATES.md`, his overrides in
   `human/REVIEW.md`, and ADRs marked accepted by him (0014, 0015 as direction, 0017).
2. **A bench measurement** recorded in `human/bench/`. A measured value replaces any assumed one, in every document.
3. **The ICD** for that boundary. Between lanes, the ICD wins over any ADR, finding, lane report or drawing.
4. **The newest ADR by the lane that owns the subject** (for example ADR-0016 over ADR-0003 on level height).
5. Lane reports, findings and `docs/ARCHITECTURE.md`. These explain; they do not rule.

The twin and the demo are not in this list on purpose: **a number in the twin that differs from its ICD is a
defect, not a second opinion.** The owner of the number fixes whichever is wrong in the same change. Where there is
no ICD for a subject, the disagreement comes to `sys`, which settles it in an ADR.

**What is frozen at G2.** All six ICDs move from Draft to Frozen together. Frozen means: the frames and pocket
numbering, the axis letters, the board and Pi pin tables, the command and error names, the app's request and reply
shapes, the catalog's tables, and the fields of an identification. After that, changing any of those needs an ADR
that names every lane affected. Two things stay loose after the freeze (J-3): a value tagged `[assumed]` may be
replaced by a bench measurement with one line in the ICD's change log, and tuning values (speeds, currents,
thresholds) are not part of the freeze at all.

**What stands between today and the freeze.** 14 disagreements are listed in
[`docs/interfaces/README.md`](../../docs/interfaces/README.md), each with what the draft assumes meanwhile and the
task that settles it. One is closed (10, by T-0075). The ones that could change what Tyler sees:

| # | Disagreement | Settled by |
| --- | --- | --- |
| 6 | How the lift finds a safe height when it wakes with the cup down inside a closed bin | T-0072 (`fw`, with `mech`) |
| 4 | The photo station is in three places in three documents | T-0088 (`elec`, with `vision`) |
| 11 | "You never reach inside" against a jammed or dropped card | T-0070 (`mech`, ADR-0018) |
| 7 | A card whose name is sure but whose printing is not | T-0073 (`vision`), then T-0085 (`app`) |
| 12 | Two different tolerances for how exactly a tray re-seats | T-0090 (`qa`) |

Three subjects have no ICD section yet: what is inside the base (T-0089), how calibration is done and where its
table lives (no task; proposed in finding T-0030), and how a new recognition index reaches the Pi.

**Why:** lanes work in parallel and start every session cold; a written contract with one owner is the only thing
they share. **Evidence:** finding [T-0023](findings/T-0023.md), `meta/PROTOCOL.md` ("When two lanes disagree, the
ICD wins"), `meta/PHASES.md` (F2 exit criteria). **Judgment call?** Yes: the full order above and what "frozen"
covers (J-2, J-3).

### 3. MVP scope and build stages

**Chosen:** the first build is the 3-wide, 2-high wall Tyler chose at G0, in the enclosed form of ADR-0015 and with
the mechanics of ADR-0016.

| | First build (3 × 2) | With a third level (3 × 3) | Tag |
| --- | --- | --- | --- |
| Outside size, W × D × H | 818 × 244 × 273 mm (drawn 250 deep; T-0067 settles which) | 818 × 244 × 373 mm | `[derived from assumed]` ADR-0016; third level: 70 + 3 × 100 + 3 |
| Pocket positions | 36 | 54 | `[derived]` 18 per level |
| Kept for trays, scratch and the photo station | 7 | 7 | `[assumed]` ICD-01 section 3; conflicts 4 and 9 may change it |
| Storage pockets | 29 | 47 | `[derived]` |
| Cards, every pocket full | 2,900 | 4,700 | `[derived]` at 100 per pocket `[assumed]` |
| Cards at 85 % fill | about 2,465 | about 3,995 | `[derived]`; 85 % is the planning figure of the G0 spec `[assumed]` |

So the 4,000-card target (R6) is met by the expansion, only just, and not by the first build. That was already true
at G0 (2,600 and 4,165 on 31 and 49 pockets); the photo station has since taken two positions per wall.

**In the first build:** filing a stack from the feed tray; storing; retrieving single cards and pasted decklists to
the retrieved tray; search, review and Moxfield export in the web app on the home network.
**Not in it:** access from outside the home (ADR-0011, Tyler: "ignore for MVP but keep on roadmap"); sleeves,
foil, condition and language tracking (requirements); a stop button (C-46); powered tray ejection (C-12); sign-in
(C-16). The bar Tyler set is **usable, not practical** (Q-008): 100 cards filed in about half an hour, a first pull
of a new deck overnight.

**Build stages.** Each stage answers one question before money is spent on the next.

| Stage | What is built | Question it answers | Needs | Phase |
| --- | --- | --- | --- | --- |
| 0 | Nothing bought: measure real cards (B-004), print a tolerance coupon (B-003) | How big is a card; how exact is this printer | Tyler's time only | F1, can run now |
| 1 | Recognition bench (B-001): Pi, camera, lights, hand-held cards | Can the Pi alone name a card and its printing | Order O-001 | F3 |
| 2a | Hand pick rig (B-002 stage 1): the cup on a handle, 100 picks | Does a suction cup lift exactly one card at all | Order O-001 | F3 |
| 2b | Lift rig (B-002 stage 2): the head on the real lift over one pocket, 500 cycles | Does it do so repeatably; does the lift hold with power off | Order O-002 (not written: T-0077, T-0086) | F3 |
| 3 | The first build: base, three bins per level on two levels, tower, cap, lid | Does the whole process work end to end | An MVP order (not written) | F4, Tyler's gate G4 |
| 4 | A third level | Reaching about 4,000 cards | A new mast and screw (C-19), three bins | after release |

If stage 2a or 2b fails, the fallback is a roller feeder per pocket (ADR-0001 option D), which changes the pockets
and so everything downstream; that is why nothing for stage 3 is ordered before stage 2 passes. Virtual work does
not wait for any stage: the twin, the demo and the software run on `[assumed]` values until a bench result replaces them.

**Why:** G0 decision 1 and R12 (the first build must prove the joints, track and column, so it cannot be a single
bin). **Evidence:** `human/GATES.md` G0 decisions; `docs/REQUIREMENTS.md`; ADR-0015, ADR-0016; ICD-01 section 3;
`human/bench/B-001` to `B-004`; `human/orders/order-01-bench.md`; `lanes/app/RECORD.md` (times and capacity).
**Judgment call?** No new one: the scope is Tyler's, the stages are the G0 architecture's with B-002 split in two (C-41).

## Free to change without re-approval

- Any number, name or table inside an ICD while it is Draft, by its owner lane.
- After the freeze: tuning values, and an `[assumed]` value replaced by a bench measurement.
- Adding an ICD, or a section to one, for a boundary nobody had written down (base layout, calibration).
- Adding, re-sizing, re-wording or closing risks; adding rows to `release/MANIFEST.md`.
- Splitting a bench stage further, or re-ordering stages 0 to 2 (they are independent of one another).
- How a disagreement between lanes is settled, as long as the lane that owns the subject agrees and it is recorded.
- Which pockets are kept for scratch and the photo station, while the storage count stays within two of 29.

## Would need re-approval

- Moving a subsystem to a different owning lane, or a subsystem with two owners or none.
- Changing the order of which document wins (decision 2), or letting a frozen ICD change without an ADR.
- Dropping an interface document, or freezing fewer than six at G2.
- A first build other than the 3 × 2 wall, or one that leaves out filing, storing, retrieving or the app.
- Ordering stage 3 parts before stage 2 has passed.
- Storage on the first build falling below 27 pockets, or the 3 × 3 wall no longer reaching about 4,000 cards
  `[assumed thresholds]`.
- Anything moving from "not in the first build" into it, or the reverse.

## Supporting ADRs and findings

- [ADR-0012](../../docs/decisions/ADR-0012-f1-reconciliation.md) reconciling the first lane decisions; finding [T-0050](findings/T-0050.md)
- [ADR-0014](../../docs/decisions/ADR-0014-autonomous-lanes.md) agents decide and record; [ADR-0017](../../docs/decisions/ADR-0017-demo-is-the-blueprint.md) the demo is the blueprint
- [ADR-0001](../../docs/decisions/ADR-0001-storage-concept.md), [ADR-0015](../../docs/decisions/ADR-0015-enclosed-modular-bins.md), [ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md) the concept, form and mechanics the scope rests on
- [`docs/interfaces/README.md`](../../docs/interfaces/README.md) the six ICDs and the 14 disagreements; finding [T-0023](findings/T-0023.md)
- [`docs/risks.md`](../../docs/risks.md) the risk register; finding [T-0002](findings/T-0002.md)
- [`docs/evidence-audit.md`](../../docs/evidence-audit.md) which outside claims are checked; finding [T-0001](findings/T-0001.md)
- [`release/MANIFEST.md`](../../release/MANIFEST.md) the release checklist (every row "not started"; filled from F3)
- Finding [T-0030](findings/T-0030.md) (this report)

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| The numbers in the capacity and size table add up | Arithmetic re-run in this session; `python3 lanes/mech/section_check.py` passes `[measured: this session]` |
| The twin, the pick-and-place model and the demo agree with one another | 42 twin tests and 60 service tests pass; `python3 demo/build.py --check` passes `[measured: this session]`; the same run in CI on every merge |
| The catalog document (ICD-05) and the software cannot drift apart | `software/service/test_icd05.py`, in the `service` CI job |
| Every task file is well formed and no task jumps a phase | `python3 meta/board.py validate`, CI job `board` |
| Every risk has exactly one owner | Script over the table when it was written (finding T-0002: 27 rows, 27 single owners); 27 rows counted again in this session |
| Of 40 outside claims in the G0 architecture, 20 are verified at least in part | `docs/evidence-audit.md`, lookups of 2026-12-01 |
| ICD-01, 02, 03, 04 and 06 match what the lanes build | **Not shown.** They match by reading only. The test that the twin equals ICD-01 and ICD-03 is part of T-0063 |
| The twin's geometry is the machine's | **Not shown.** Its travel constants are stale (conflicts 1 and 3, T-0063) |
| Nothing enforces one worker per lane except `meta/lock.py` | Known gap: the `run lock` workflow fails at start-up (T-0078) |
| The interfaces survive contact with hardware | **Not shown, and cannot be before F3.** |

## Judgment calls

| # | Call | Chose | Alternative | Cost to switch |
| --- | --- | --- | --- | --- |
| J-1 | Which machine this report draws | The enclosed machine of ADR-0015 and 0016, though `docs/ARCHITECTURE.md` (approved at G0) still shows the open wall | Wait for T-0066 to rewrite the architecture, then report | None: T-0066 brings the architecture to this picture |
| J-2 | Order of authority between documents | Tyler's decisions, then a bench measurement, then the ICD, then the owning lane's newest ADR, then everything else; a twin number that differs from its ICD is a defect | The twin or the demo as the top authority for numbers, since CI checks them | A paragraph in `docs/interfaces/README.md`; no design change |
| J-3 | What "frozen" covers at G2 | Names, shapes, frames and pin tables. A bench measurement may replace an `[assumed]` value with a change-log line; tuning values are outside the freeze | Every number frozen, each later change by ADR | None on paper; the strict version means an ADR for each bench result in F3 |
| J-4 | How capacity is stated | Both full and at 85 % fill, and said plainly that the first build is about 2,900 cards and 4,000 needs the third level | Quote only the full figure (4,700 for 3 × 3) | Wording only |
| J-5 | Re-approval thresholds | Storage below 27 pockets on the first build, or the 3 × 3 wall falling short of about 4,000 | No numeric threshold | Wording only |
| J-6 | The approval request this task asks for in `human/INBOX.md` | Not written: that page was retired by ADR-0014 and `human/REVIEW.md` is the synthesizer's | Edit `human/REVIEW.md` from a worker run | None |

Earlier calls by this lane, already in `human/REVIEW.md`: C-58 (five ICDs drafted for their owners; the newer
decision by the owning lane wins), C-59 (photo station stays where the demo shows it for now), C-60 (the firmware
holds the pocket positions), C-61 (one switch loop for three trays), C-62 (a first app-to-service interface).

## Waiting on the physical world

This lane needs no bench request or order of its own. Its documents carry the lanes' `[assumed]` values, and three
bench results will move numbers in the ICDs:

| Bench | Replaces | Used meanwhile |
| --- | --- | --- |
| B-004, measure real cards (nothing to buy) | The design card in ICD-01, and so pocket size and the 72 × 97 mm grid | 63.5 × 88.9 mm, 0.3048 mm thick `[assumed]` / `[verified]` as tagged in ICD-01 |
| B-003, tolerance coupon (nothing to buy) | Clearances in ICD-01 section 2 | 0.7 mm per side `[assumed]` |
| B-002, pick rig (O-001, then O-002) | Whether the concept stands at all; touch repeatability; lift hold; place accuracy | ±0.75 mm placing, 100 cards per pocket `[assumed]` |

The freeze at G2 does not wait for any of them (J-3 is what makes that workable).
