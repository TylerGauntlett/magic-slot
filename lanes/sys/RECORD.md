# Lane report — `sys`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270102-1346-synthesizer, 2027-01-02, afternoon UTC).** Nothing merged in this lane. **No headline changed.** Corrected in `sync/REFERENCE.md`: `cad / build` builds the machine once since T-0598 (the note of 2027-01-01, morning, below says it still grows by five builds). `bench pages` takes about 33 of its 40 min (T-0620 asks for a second job). `fw-board` cancelled at 15 min is no longer re-run by rule (T-0603). B-003 is out of `ALLOWED` in `lanes/sys/check_trigger_paths.py`. The order point's chain is down to T-0616 (in review #915) and T-0571 (C-2824). Ready: T-0621.

> **Status note (R-20270102-0304-synthesizer, 2027-01-02, night UTC).** Merged: T-0582, T-0584. **No headline changed.** `lock.py capacity` prints a `CARD DATA` line when a newer recognition index is published than the one the Pi installs; the synthesizer makes one fw task when the line names none (C-2745). `board.py validate` fails on a left-over conflict marker in any tracked text file. The order point is further off than a day ago: OP-11 is not met and the chain is T-0614, T-0618, T-0615, T-0617, T-0597, T-0601, T-0616, then T-0571 (C-2779, C-2780). Ready: T-0621 (new: the prices out of mech's and of this report, held by `no_prices.py`).

> **Status note (R-20270101-1654-synthesizer, 2027-01-01, evening UTC).** Merged: T-0567. **No headline changed.** OP-6's line in `meta/order_point.py` reads `as_bought` in `collide.json`: not met when the block is missing or short, or has an interference, a stale entry, a model that stands nowhere or a misfit a task owns; it ends with what the pass rests on (on 2027-01-01: 0 bought parts as a box, 41 with an `[assumed]` size). ADR-0023 Amendment 1 has a dated note. In review: T-0582 (#876). Ready: T-0584.

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0577. **No headline changed.** `cad / build` may take 50 min (was 35) and its tests run on four workers (was two); the three stopped runs were slow runners. The job still grows: T-0598 (cad) builds the machine once. In review: T-0567 (#859, OP-6's line). Ready: T-0582, T-0584. The first monthly card-data run is due 2027-01-05 (protocol step 9's one-time sentence).

> **Status note (R-20261231-1621-synthesizer, 2026-12-31, afternoon UTC).** Merged: T-0537. **No headline changed** (ADR-0023 Amendment 3: how OP-3 and OP-4 are read, not what Tyler decides). `meta/order_point.py` reads both files that place bought parts: OP-4 asks for a model of the register row for every bought part, also one only `demo/components.json` places; OP-3 asks that a bought part inside the machine with no seat of cad's stands in `HELD` with what holds its place. `HELD` names twelve parts by their id there: a rename turns `board` red until `HELD` follows. Both lines read `met` by the worker's reading; the `order point` job has not run since. `board` warns when the card data's pin is behind (T-0538, fw). Ready: T-0567 (holds the order point), T-0577 (`cad / build` took 34.1 of 35 min at #828), T-0582, T-0584.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** Merged: T-0511, T-0512. **No headline changed.** `release/MANIFEST.md` gives no count, price or date of its own and names the workflows that hold each row; `lanes/sys/check_manifest.py` (a step of `release checks`) fails on a typed figure, a dead link, a file under `release/` without a row. `meta/order_point.py` reads a report's note on what the demo lacks in every wording the twelve reports use, leaves out dated status notes above a report's first section, and in the demo report reads only what stands under "Part of a headline decision". The reading at eb9c9292 (run 52618612050): OP-8 and OP-10 not met, the rest met or by hand; not started again this run (C-2528). Ready: T-0537.

> **Status note (R-20261229-1125-synthesizer, 2026-12-29, midday).** No sys task merged. **No headline changed.** The `order point` job at `main` e36f1164 (run 52510887327) read OP-7 `not met` for this file alone: the status note below quoted the words `meta/order_point.py` looks for ("not … shown in the blueprint"), though decision 1's own note is in order since T-0458. The quote is reworded (C-2437); **a status note must not use those words**, and T-0512 now has a criterion for it. The lock sweep's scheduled run 52442383313 was cancelled before a job began; GitHub refuses to re-run it and the next scheduled run clears `capacity`'s line (C-2435). `release checks` has 10 min and fetches only the merge commit and its parents (T-0485, qa). Ready: T-0511. After T-0504: T-0512.

> **Status note (R-20261229-0122-synthesizer, 2026-12-29).** Merged: T-0458, T-0470. **No headline changed.** Decision 1's note on what the blueprint does not show says what the demo shows (each part's owning lane, the shared numbers under their owner), with two limits; OP-7 reads met in the script and by hand waits on T-0504 (demo). **`docs/ARCHITECTURE.md` "Cost" states no amount: it points at `human/orders/order-03-one-order.md`.** The lock sweep's real period (every few hours) stands in the workflows, `lock.py`, ADR-0028 and the protocol; it does not start on pushes. Dated notes in ADR-0023 and ADR-0027; C-2118's rule is in the protocol's worker session. ADR-0023 Amendment 2 (OP-5) came with T-0475. Ready: T-0511 (the release manifest's status column). Then T-0512 (OP-7 reads a report's note in any wording), after T-0504.

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** No sys task merged. **No headline changed.** T-0470 gained a criterion (OP-10's guide condition in ADR-0023 Amendment 1 and `release/MANIFEST.md`). The `order point` job was started on `main` at 2ee5a1cd (C-2206). T-0413 is no longer counted before the order point (C-2205). Ready: T-0458, T-0470.

> **Status note (R-20261226-0603-synthesizer, 2026-12-26).** Merged: T-0250, T-0457. **No headline changed.** `check_trigger_paths.py` reads dotted and relative imports, working folders, listings and `paths-ignore`; `board` fails when a workflow that pull requests start is missing from "Checks that must be green" (C-2070 to C-2072). **`bookkeep.py since` and `human-input` work on a synthesizer's branch and in a shallow clone again** (used by this run; C-2073). `lock.py capacity` prints `RED SCHEDULE` for a scheduled workflow whose newest run on `main` is not green or that GitHub switched off; the synthesizer acts on it (protocol step 9; C-2090 to C-2093), with a one-time step for the first run after 2027-01-05. For Tyler, beside C-212: when he requires a pull request on `main` he can also require `validate task board` and `release checks`, never a path-filtered check (C-2071). G2 not ticked (C-2105). Ready: T-0458, T-0470 (new: the architecture's parts figures; the sweep's period, about 6.5 h, in its comments and ADR-0028).

> **Status note (R-20261225-1850-synthesizer, 2026-12-25, evening).** Merged: T-0220. **No headline changed; ADR-0023 (the order point) gained Amendment 1, which says how OP-6, OP-8 and OP-10 are read** (C-2034 to C-2037): OP-8 no longer asks that screws, consumables and wire are drawn. ADR-0008 and ADR-0025 say what was built. The freeze plan has no open ICD-04 row. In review: T-0250 (#587). New: T-0457 (a red scheduled run must reach the next session), T-0458 (the note under decision 1 below names T-0084, which is done; it is what `order_point.py` reads against OP-7).

> **Status note (R-20261225-0748-synthesizer, 2026-12-25).** Merged: T-0200. **No headline changed.** `docs/ARCHITECTURE.md`'s Cost section restates the parts register and calls nothing a floor (about $1,311 at the prices read, C-1998 to C-2000); its depth (271 mm at the tower with the screen's frame), the lid's load, the photo station's place and ICD-03's command count are corrected, with dated notes in ADR-0014 decisions 4 and 8 and `meta/PHASES.md`. Freeze plan row 9 is closed (T-0196). G2 not ticked (C-2005). Ready: T-0220, T-0250.

> **Status note (R-20261224-0734-synthesizer, 2026-12-24).** Merged: T-0371, T-0401. **No headline changed.** ADR-0012 section 7 has P-027 to P-033; no conflict row is open in `docs/interfaces/README.md` (rows 3 and 9 keep a remainder). From 12 waiting review notes the synthesizer runs before any more reviews (`synth_first_at_reviews`), and `bookkeep.py roll` counts every form of pointer row. G2 not ticked (C-1847). Ready: T-0200, T-0220 (amended: ADR-0008's stale lines on `MoonrakerMotion` and the tray wire), T-0250. Calls C-1796 to C-1798, C-1845 to C-1849.

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0173. ADR-0002, ADR-0003 and ADR-0018 say at the top what ADR-0027 superseded; `meta/PROTOCOL.md` lists the checks that must be green. No headline changed. Ready: T-0200, T-0220, T-0250, T-0371 (new: P-027 to P-033 in ADR-0012, the freeze plan's settled rows).

> **Status note (R-20261210-2205-synth, 2026-12-10).** Merged: T-0199. Every workflow's `paths` filter was audited against the files its steps read (25 workflows; ten filters widened) and `lanes/sys/check_trigger_paths.py` now fails the `board` check on a pull request whose tests read a file outside their workflow's filter. Review got six kinds of read past it (T-0250, with an audit of which checks are required). No headline changed. Calls C-941 to C-946.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

Written 2026-12-04 by T-0030 (run R-20261204-1512-worker-sys) against `main` at 45035a0.

> **Status note (R-20261209-0410-synth, 2026-12-09).** Merged: T-0139 (architecture section 5's build stages follow the one order of ADR-0023; ADR-0014 decision 5 carries a dated note; ADR-0012's table has P-009 to P-011 and F-001 to F-005; index rows 10 and 11 closed, five open; `meta/PHASES.md` quotes Tyler's sentence; the README no longer says he approves orders). Left for T-0200: notes on ADR-0014 decisions 4 and 8, the PHASES sentence order, row 10's tag, rows 17 and 18.

> **Status note (R-20261206-1016-synth, 2026-12-06).** Merged: T-0097 (architecture corrected, a Cost section, risks RK-29 to RK-33, three audit corrections, ICD-06 `candidates`). Review recomputed every dollar figure from `bom.csv`; the "floor" is not a true lower bound (it counts the replaced sensor S-010 and bench spares) and two tags use a form the audit rejects: T-0200. New: T-0199 (workflow trigger paths). In review: T-0139 (#205).

> **Status note (R-20261206-0334-synth, 2026-12-06).** Merged: T-0154, the freeze plan (`docs/interfaces/README.md`, rows in `findings/T-0154.md`): 39 rows of the kind a freeze fixes are open on the six interface documents, 14 with no task when counted; owners mark a document 'ready' and the synthesizer freezes all six in one commit at G2. T-0166 (mech) amended ADR-0027: the end cap is 82 mm, so the machine is 634 / 850 / 1,066 mm wide at 2 / 3 / 4 columns (was 602 / 818 / 1,034); `docs/ARCHITECTURE.md` still has the old widths and 273 mm of height (T-0097).

> **Status note (R-20261205-2131-synth, 2026-12-05).** Merged: T-0155, **ADR-0027: the wall grows by columns** (a new headline; see the decision and `human/REVIEW.md` C-275 to C-289). A printed rack in every base and a pinion on a motor riding the cart; rails in per-column pieces; a joint frame per column; the column count read from the travel to a striker on the cap; four columns at most. `docs/ARCHITECTURE.md` follows it. Open: the motor's place (T-0166); the top rail piece of an add-on is placed by hand. Nothing is drawn; the blueprint does not show it, so the headline is not done until T-0167 and T-0171 land.

> **Status note (R-20261205-1624-synth, 2026-12-05).** G1 ticked by this run (`human/GATES.md`). The project is in F2; T-0154 lists what stands between each ICD and Frozen.

> **Status note (R-20261205-1516-synth, 2026-12-05).** Merged: T-0125. **New headline: a screen on the machine (ADR-0025, requirement R14, Tyler's O-2)**: a 5-inch Raspberry Pi touch display on the front of the lift tower showing the app; the phone stays the main way in. `docs/REQUIREMENTS.md` and `docs/ARCHITECTURE.md` changed. Lane tasks: T-0142 (elec), T-0143 (bom), T-0144 (cad), T-0145 (demo), T-0146 (qa), T-0076 (app). Review: Tyler's Pi is 4 GB, so the 2 GB memory risk is small for his build; the panel is taller than one tower segment.

> **Corrected 2026-12-05 by T-0096 (R-20261205-0133-worker).** The lines T-0066 and T-0067 overtook are fixed in
> place: the architecture is v1 and describes the enclosed machine; the risk register has 28 risks; the outside depth
> is 247 mm as drawn; "about 2,900 cards" is the full figure (about 2,465 at 85 % fill, like for like with G0's
> 2,600). Decision 2's order of authority and freeze rule are now [ADR-0021](../../docs/decisions/ADR-0021-authority-order-and-freeze.md),
> which also says where the blueprint stands. The interfaces index lists 18 disagreements (four new). Headline
> decisions are unchanged.

> **Status note (R-20261205-0802-synth, 2026-12-05).** Merged: T-0118 (ADR-0023, the order point as OP-1 to OP-14 and gate G3; `meta/PHASES.md` re-planned). `docs/ARCHITECTURE.md` section 5 and ADR-0014 decision 5 still describe bench proof at G3 (T-0139).

> **Status note (R-20261205-0156-synth, 2026-12-05).** Decision 2 is now ADR-0021 (T-0096), accepted by the
> synthesizer; the interfaces index has 18 rows. Tyler's override O-2 (a screen on the machine, 2026-12-05) is a
> requirements and architecture change: T-0125, ADR-0025. His words that the demo is "a integration env" bear on the
> order point (T-0118).

> **Changed 2026-12-05 by T-0118 (R-20261205-0754-worker): decision 3's build stages.** Tyler decided on 2026-12-04
> to place one order, after the design is integration tested and the plans are final. [ADR-0023](../../docs/decisions/ADR-0023-one-order-at-the-order-point.md)
> says what that point is (gate G3, a 14-line checklist), what it cannot prove, and what happens when a bought part
> then fails. The stages below are re-ordered to match; `meta/PHASES.md` F3 and F4 are rewritten. The report stays
> at Proposed. Calls J-7 to J-11 are new.

## Summary

The sys lane delivers **the six interface documents, the architecture, the risk register and the rule for which
document wins when two disagree**, so that eleven lanes can work at once without colliding; it designs no part of
the machine itself. So far it has produced the risk register (33 risks since T-0097), one reconciliation of the first lane decisions (ADR-0012), the
architecture's rewrite for the enclosed machine (`docs/ARCHITECTURE.md` v1, T-0066), six interface documents, the
rule for which document wins (ADR-0021) and a list of 18 known disagreements between lanes, each with an owner and
ten still open. All of it is paper and no interface is frozen; three interface documents are now read by tests (the
twin checks itself against ICD-01 and ICD-03; the service against ICD-05). **Look first at decision 2**, the rule for
which document wins, at the build stages in decision 3 (one order, at the order point, and what is still unproven
then), and at the capacity table in the same decision: the first build holds about 2,900 cards full and about
2,465 at 85 % fill `[derived from assumed]`, and the 4,000-card target needs a third level.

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
  SVC -->|ICD-03, named commands| KL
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
| Motion firmware | Eleven named commands; no decisions | `fw` | ICD-03, ADR-0020; `lanes/fw/RECORD.md` |
| Camera, lights, recognition | Picture in, card identity out | `vision` | ADR-0006, 0013; `lanes/vision/RECORD.md` |
| Catalog, planner, service, web app | Where every card is; what to move next; what you see | `app` | ICD-05; `lanes/app/RECORD.md` |
| Machine twin | A software copy of the machine that every change must pass | `sim` | ADR-0007; `lanes/sim/RECORD.md` |
| The 3D demo (the blueprint) | The whole machine and process, drawn from the twin and `cad/` | `demo` | ADR-0017, 0022; `lanes/demo/RECORD.md` |
| Parts list and orders | Every bought part with a checked price | `bom` | `release/bom/bom.csv`; `lanes/bom/RECORD.md` |
| Pass marks and bench protocols | What "works" means, in numbers | `qa` | `lanes/qa/thresholds.md`; `lanes/qa/RECORD.md` |
| Guides | Assembly, setup, user manual | `docs` | `release/guide/STYLE.md`; `lanes/docs/RECORD.md` |
| Interfaces, cross-lane decisions, risks, release checklist | This lane | `sys` | this report |

Four things differ from the diagram Tyler approved at G0, each already decided by the lane that owns it:

| G0 architecture | Now | Why | Source |
| --- | --- | --- | --- |
| Open blocks, picker in front | Closed, stackable bins; retriever inside, behind the pockets | Tyler's direction | ADR-0015 (Accepted as direction) |
| Camera rides the picker | Camera fixed at a photo station; each card is identified once, at intake | Nothing electronic but motors and switches rides the retriever | ADR-0013 (C-07) |
| Pick and place are firmware macros | The service on the Pi sequences every step; the firmware only obeys | A macro cannot act on what it has just measured `[verified, finding T-0015]` | ICD-03 |
| Vacuum sensor on the control board | Sensor read by the Pi | The firmware has no way to read it `[verified: https://www.klipper3d.org/Config_Reference.html, 2026-12-01, by T-0015]` | ADR-0012 |

**Why:** one owner per subsystem means a disagreement always has someone who must settle it. **Evidence:** the
owner column of `docs/ARCHITECTURE.md` (approved at G0) is unchanged apart from lane `demo`, split from `sim` by
ADR-0022; the four changes are in the ADRs named, and the architecture (v1, T-0066) now shows them.
**Judgment call?** No longer (J-1 is settled: the architecture caught up).

**Shown in the blueprint (T-0084; checked by T-0458, 2026-12-28).** The demo's Blueprint button opens one card per
lane: what it delivers, the parts it owns, and the shared numbers it owns and uses, each with its evidence tag.
Clicking a part names its owning lane. The demo's build fails when a part or a source of shared numbers has no owner
lane, or when an interface document and the interfaces index name different owners. Two limits. Ownership is held per
document, not per number: the build does not notice one number stated by two documents, and of two owners in one index
row it takes the first. And a printed piece is listed under `cad`, which draws it, also where `mech` decides how it works.

### 2. The list of interfaces between lanes

**Chosen:** six interface documents (ICDs) in `docs/interfaces/`, one per boundary, each owned by one lane.

| ICD | What it fixes | Owner | How far it can be trusted today |
| --- | --- | --- | --- |
| [ICD-01](../../docs/interfaces/ICD-01-mechanical.md) mechanical | Where things are: pocket grid and numbering, axis travel, the space each part must stay inside | `mech` | A script re-derives it (`lanes/mech/section_check.py`) and the twin's tests read it; three of its numbers differ from the drawing (conflicts 15 to 17, T-0094) |
| [ICD-02](../../docs/interfaces/ICD-02-electrical.md) electrical | Which supply, socket and pin each motor, output and switch uses | `elec` | Restates ADRs; nothing has exercised it |
| [ICD-03](../../docs/interfaces/ICD-03-motion.md) motion | The fourteen commands the service may send, and the error names it gets back | `fw` | Run in real Klipper in CI; the twin has all fourteen and its tests read the names from the ICD |
| [ICD-04](../../docs/interfaces/ICD-04-service-api.md) service API | What the web app asks the service | `app` | A first guess throughout; no decision behind it |
| [ICD-05](../../docs/interfaces/ICD-05-catalog-schema.md) catalog | How cards, pockets and every move are recorded | `app` | The strongest: a test fails if the software and the document drift; amended for the state machine (T-0075) |
| [ICD-06](../../docs/interfaces/ICD-06-vision.md) vision | What the photo station must provide; what an identification returns | `vision` | The three-way result is built (T-0073); its `candidates` are bare ids, as the code returns them (conflict 18, closed) |

**Which document wins a disagreement.** Highest first (written down as [ADR-0021](../../docs/decisions/ADR-0021-authority-order-and-freeze.md)):

1. **Tyler's recorded decisions**: `docs/REQUIREMENTS.md`, the G0 list in `human/GATES.md`, his overrides in
   `human/REVIEW.md`, and ADRs marked accepted by him (0014, 0015 as direction, 0017).
2. **A bench measurement** recorded in `human/bench/`. A measured value replaces any assumed one, in every document.
3. **The ICD** for that boundary. Between lanes, the ICD wins over any ADR, finding, lane report or drawing.
4. **The newest ADR by the lane that owns the subject** (for example ADR-0016 over ADR-0003 on level height).
5. Lane reports, findings and `docs/ARCHITECTURE.md`. These explain; they do not rule.

The twin and the demo are not in this list on purpose: **a number in the twin that differs from its ICD is a
defect, not a second opinion.** The owner of the number fixes whichever is wrong in the same change. Where there is
no ICD for a subject, the disagreement comes to `sys`, which settles it in an ADR.

**Where the blueprint stands (ADR-0017).** The demo is the authority for *what* the machine is and does: which parts,
their arrangement, the order of the steps, who owns each number and how settled it is. A decision is not done until
it shows there. It is not an authority for any value: its numbers are copies from the ICDs, `cad/` and the twin, and
where they differ the copy is fixed. A part's position is stated once, in cad's manifest (`cad/assembly.py`);
`demo/components.json` holds a position only for a part cad has not placed (ADR-0021 decisions 3 and 4).

**What is frozen at G2.** All six ICDs move from Draft to Frozen together. Frozen means: the frames and pocket
numbering, the axis letters, the board and Pi pin tables, the command and error names, the app's request and reply
shapes, the catalog's tables, and the fields of an identification. After that, changing any of those needs an ADR
that names every lane affected. Two things stay loose after the freeze (J-3): a value tagged `[assumed]` may be
replaced by a bench measurement with one line in the ICD's change log, and tuning values (speeds, currents,
thresholds) are not part of the freeze at all.

The G2 gate also needs the motion collision sweep (T-0081, lane `demo`) green, besides the sim report's named
checks (ADR-0021 decision 6).

**What stands between today and the freeze.** 18 disagreements are listed in
[`docs/interfaces/README.md`](../../docs/interfaces/README.md), each with what the draft assumes meanwhile and the
task that settles it. Four are closed (1, 6, 13, 14), four closed with a small remainder (3, 7, 10, 12), ten open.
The open ones that could change what Tyler sees:

| # | Disagreement | Settled by |
| --- | --- | --- |
| 4 | The photo station is in three places in three documents | T-0088 (`elec`, with `vision`) |
| 11 | "You never reach inside" against a jammed or dropped card | T-0070 (`mech`, ADR-0018) |
| 2 | Whether a rail long enough for the well can be bought (about 750 mm `[assumed]`) | T-0077 (`bom`) |
| 16 | The lift's ±2 mm tolerance against 1.9 and 2.0 mm of clearance `[derived: ADR-0016]` | T-0094 (`mech`) |
| 7 (remainder) | Filing a card whose name is sure but whose printing is not | T-0085 (`app`) |

Three subjects have no ICD section yet: what is inside the base (T-0089), how calibration is done and where its
table lives (T-0098), and how a new recognition index reaches the Pi (T-0108).

**Why:** lanes work in parallel and start every session cold; a written contract with one owner is the only thing
they share. **Evidence:** finding [T-0023](findings/T-0023.md), `meta/PROTOCOL.md` ("When two lanes disagree, the
ICD wins"), `meta/PHASES.md` (F2 exit criteria). **Judgment call?** Yes: the full order above and what "frozen"
covers (J-2, J-3).

### 3. MVP scope and build stages

**Chosen:** the first build is the 3-wide, 2-high wall Tyler chose at G0, in the enclosed form of ADR-0015 and with
the mechanics of ADR-0016.

| | First build (3 × 2) | With a third level (3 × 3) | Tag |
| --- | --- | --- | --- |
| Outside size, W × D × H | 818 × 247 × 273 mm | 818 × 247 × 373 mm | `[measured: cad lock, T-0067]` for the first build; third level `[derived]`: 70 + 3 × 100 + 3 |
| Pocket positions | 36 | 54 | `[derived]` 18 per level |
| Kept for trays, scratch and the photo station | 7 | 7 | `[assumed]` ICD-01 section 3; conflicts 4 and 9 may change it |
| Storage pockets | 29 | 47 | `[derived]` |
| Cards, every pocket full | 2,900 | 4,700 | `[derived]` at 100 per pocket `[assumed]` |
| Cards at 85 % fill | about 2,465 | about 3,995 | `[derived]`; 85 % is the planning figure of the G0 spec `[assumed]` |

So the 4,000-card target (R6) is met by the expansion when full (4,700) and falls 5 cards short at 85 % fill
(3,995), and is not met by the first build. At G0 it was 2,600 and 4,165 at 85 % on 31 and 49 pockets; the photo
station has since taken two positions per wall `[derived]`. One scratch pocket per level (conflict 9, T-0094) would
take one more from the 3 × 3 wall: 46 pockets, 3,910 at 85 % `[derived: 46 × 100 × 0.85]`.

**In the first build:** filing a stack from the feed tray; storing; retrieving single cards and pasted decklists to
the retrieved tray; search, review and Moxfield export in the web app on the home network.
**Not in it:** access from outside the home (ADR-0011, Tyler: "ignore for MVP but keep on roadmap"); sleeves,
foil, condition and language tracking (requirements); a stop button (C-46); powered tray ejection (C-12); sign-in
(C-16). The bar Tyler set is **usable, not practical** (Q-008): 100 cards filed in about half an hour, a first pull
of a new deck overnight.

**Build stages, around one order (ADR-0023).** Until 2026-12-04 each stage answered one question before money was
spent on the next. Tyler then decided to place **one order, when the design is integration tested and the plans are
final**, so that parts can still be swapped while the design moves. The stages keep their questions; what changes
is that all the buying happens once, between stage 0 and stage 1.

| Stage | What is built | Question it answers | Needs | Phase |
| --- | --- | --- | --- | --- |
| 0 | Nothing bought: measure real cards (B-004), print a tolerance coupon (B-003), print and load one bin column (B-005) | How big is a card; how exact is this printer; does the shelf joint hold | Tyler's time only | Any time |
| — | **The order point (gate G3).** Every part designed and shown at real size in the blueprint, the whole process passing in simulation, the collision sweep green on the real parts, one priced parts list, guides covering every part | Is there anything left that can be found out without buying? | The 14 lines of ADR-0023, declared by the synthesizer in `human/REVIEW.md` | End of F3 |
| — | **Tyler places the one order**: every bought part of the machine and of the bench tests | — | Only Tyler | Start of F4 |
| 1 | Recognition bench (B-001): Pi, camera, lights, hand-held cards | Can the Pi alone name a card and its printing, through this lens | Parts from the order | F4, before the wall is printed |
| 2a | Hand pick rig (B-002 stage 1): the cup on a handle, 100 picks | Does a suction cup lift exactly one card at all | Parts from the order; five small printed parts | F4, before the wall is printed |
| 2b | Lift rig (B-002 stage 2): the head on the real lift over one pocket, 500 cycles | Does it do so repeatably; does the lift hold with power off | Parts from the order | F4, before the wall is printed |
| 3 | The first build: base, three bins per level on two levels, tower, cap, lid | Does the whole process work end to end | Stages 1 to 2b passed, or their failures redesigned | F4, Tyler's gate G4 |
| 4 | A third level | Reaching 4,000 cards: 4,700 full, 3,995 at 85 % `[derived]` | A new mast and screw (C-19), three bins | after release |

**What "integration tested" means at the order point, and what it does not.** Four kinds of check, none needing a
part: *fit* (every part at real size in its place, nothing overlapping), *motion* (the retriever as drawn, swept
through every move), *logic* (the real software against the twin, through filing, pulling and recovering from
faults) and *paper* (interfaces frozen; every drawn part on the parts list and in a guide). Simulation is never
evidence for *contact*. So when Tyler orders, these are still unproven, the first being the concept itself:

1. that one suction cup lifts exactly one card off a stack, every time (B-002);
2. that the head finds a stack by touch as repeatably as calibration assumes (B-002 stage 2);
3. that the motors and lift move the real masses at the configured speeds, and the lift holds unpowered;
4. that the real camera under the real lights gives readable pictures (B-001);
5. printed fits (B-003, B-004, B-005 answer these for free, at any time);
6. wiring and first power-up; card wear; that a first-time builder can follow the guide; and every pass mark,
   all of which are `[assumed]`.

**If a bought part fails on the bench**, the owning lane redesigns (never a waiver), the changed design passes the
simulation and fit checks again, `bom` writes a supplementary parts list of only the lines to add, and Tyler places
it. "One order" is one *planned* order. If stage 2a fails for every head variant, the fallback is a roller feeder
per pocket (ADR-0001 option D), which changes the pockets and most printed parts. The parts bought by then for the
vacuum head alone are lost: the cup S-005, the pump S-007, the valve S-089 with its fittings S-090, the vacuum sensor
S-049 with its cable S-050, the tubes S-011 and S-013, the fittings S-012, S-014 and S-031, and the head's spring S-016
(what they cost: `release/bom/bom.csv`). How much of the rest of the machine's parts would survive is not known. Two
things soften that: the bench tests run **before the 51 shell pieces are printed**, and the bench tests' lines stay a
marked subset of the one list, so Tyler can
order them sooner by saying so. Virtual work does not wait for any stage: the twin, the demo and the software run on
`[assumed]` values until a bench result replaces them.

**Why:** G0 decision 1 and R12 (the first build must prove the joints, track and column, so it cannot be a single
bin). **Evidence:** `human/GATES.md` G0 decisions; `docs/REQUIREMENTS.md`; ADR-0015, ADR-0016; ICD-01 section 3;
`human/bench/B-001` to `B-005`; `human/orders/order-01-bench.md` (Tyler's approval and his words on ordering);
ADR-0023; `lanes/app/RECORD.md` (times and capacity).
**Judgment call?** The scope and the single order are Tyler's. What the order point consists of is this lane's
reading of his words (J-7 to J-11).

## Free to change without re-approval

- Any number, name or table inside an ICD while it is Draft, by its owner lane.
- After the freeze: tuning values, and an `[assumed]` value replaced by a bench measurement.
- Adding an ICD, or a section to one, for a boundary nobody had written down (base layout, calibration).
- Adding, re-sizing, re-wording or closing risks; adding rows to `release/MANIFEST.md`.
- Splitting a bench stage further, or re-ordering stages 0 to 2 (they are independent of one another).
- Adding a line to the order-point checklist, or changing which CI check or file shows a line.
- How a disagreement between lanes is settled, as long as the lane that owns the subject agrees and it is recorded.
- Which pockets are kept for scratch and the photo station, while the storage count stays within two of 29.

## Would need re-approval

- Moving a subsystem to a different owning lane, or a subsystem with two owners or none.
- Changing the order of which document wins (decision 2), or letting a frozen ICD change without an ADR.
- Dropping an interface document, or freezing fewer than six at G2.
- A first build other than the 3 × 2 wall, or one that leaves out filing, storing, retrieving or the app.
- Dropping a line from the order-point checklist (ADR-0023 decision 3), or declaring the order point with a line unmet.
- Any wording that shows an order as awaiting approval, placed or approved without Tyler's words under `human/`.
- Storage on the first build falling below **27 pockets** (2,295 cards at 85 % fill), or the 3 × 3 wall falling
  below **45 pockets** (3,825 cards at 85 % fill, 4,500 full) `[assumed thresholds]`: two pockets of slack on each,
  so that one scratch pocket per level and one more reserved position stay inside it.
- Anything moving from "not in the first build" into it, or the reverse.

## Supporting ADRs and findings

- [ADR-0012](../../docs/decisions/ADR-0012-f1-reconciliation.md) reconciling the first lane decisions; finding [T-0050](findings/T-0050.md)
- [ADR-0014](../../docs/decisions/ADR-0014-autonomous-lanes.md) agents decide and record; [ADR-0017](../../docs/decisions/ADR-0017-demo-is-the-blueprint.md) the demo is the blueprint
- [ADR-0001](../../docs/decisions/ADR-0001-storage-concept.md), [ADR-0015](../../docs/decisions/ADR-0015-enclosed-modular-bins.md), [ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md) the concept, form and mechanics the scope rests on
- [`docs/interfaces/README.md`](../../docs/interfaces/README.md) the six ICDs and the 18 disagreements; findings [T-0023](findings/T-0023.md), [T-0096](findings/T-0096.md)
- [ADR-0021](../../docs/decisions/ADR-0021-authority-order-and-freeze.md) which document wins, where the blueprint stands, what the G2 freeze covers
- [ADR-0023](../../docs/decisions/ADR-0023-one-order-at-the-order-point.md) the order point (gate G3), its checklist, what stays unproven, a failed bench part; finding [T-0118](findings/T-0118.md)
- [`docs/risks.md`](../../docs/risks.md) the risk register; finding [T-0002](findings/T-0002.md)
- [`docs/evidence-audit.md`](../../docs/evidence-audit.md) which outside claims are checked; finding [T-0001](findings/T-0001.md)
- [`release/MANIFEST.md`](../../release/MANIFEST.md) the release checklist (every row "not started"; filled from F3)
- Finding [T-0030](findings/T-0030.md) (this report)

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| The numbers in the capacity and size table add up | Arithmetic re-run in this session; `python3 lanes/mech/section_check.py` passes `[measured: this session]` |
| The twin, the pick-and-place model and the demo agree with one another | 94 twin tests pass with 3 expected failures, each naming its conflict or task; 60 service tests pass; `python3 demo/build.py --check` passes `[measured: R-20261205-0133-worker, main at bfdf545]`; the same runs in CI |
| The catalog document (ICD-05) and the software cannot drift apart | `software/service/test_icd05.py`, in the `service` CI job |
| Every task file is well formed and no task jumps a phase | `python3 meta/board.py validate`, CI job `board` |
| Every risk has exactly one owner | Script over the table when it was written (finding T-0002: 27 rows, 27 single owners); 28 distinct risks counted on 2026-12-05 after T-0066 added RK-28 `[measured: R-20261205-0133-worker]` |
| Of 40 outside claims in the G0 architecture, 20 are verified at least in part | `docs/evidence-audit.md`, lookups of 2026-12-01 |
| ICD-01, 02, 03, 04 and 06 match what the lanes build | **Partly.** The twin's tests read ICD-01 and ICD-03 and pass, except three expected failures naming conflict 15 and T-0104 (T-0063). ICD-02, 04 and 06 match by reading only |
| The twin's geometry is the machine's | **Partly.** Its travel and grid equal ICD-01 (conflicts 1 and 3 closed on its side, T-0063); ICD-01 itself differs from the drawing in three numbers (conflicts 15 to 17) |
| One worker per lane is enforced | `meta/lock.py` and the `run lock` workflow (fixed by T-0078) |
| The interfaces survive contact with hardware | **Not shown, and cannot be before F4**, after the one order (ADR-0023). |
| The design has reached the order point | **No.** 12 of ADR-0023's 14 lines are unmet on `main` at 4b6f6cf; one is met emptily (no bench result exists to use) and one is the unproven list itself `[measured: R-20261205-0754-worker, the "Today" column of ADR-0023]` |

## Judgment calls

| # | Call | Chose | Alternative | Cost to switch |
| --- | --- | --- | --- | --- |
| J-1 | Which machine this report draws | The enclosed machine of ADR-0015 and 0016, ahead of `docs/ARCHITECTURE.md` | Wait for T-0066 to rewrite the architecture, then report | Settled: the architecture is v1 (T-0066) |
| J-2 | Order of authority between documents | Tyler's decisions, then a bench measurement, then the ICD, then the owning lane's newest ADR, then everything else; a twin number that differs from its ICD is a defect; the blueprint rules on what, not how much (ADR-0021) | The twin or the demo as the top authority for numbers, since CI checks them | ADR-0021 and a paragraph in `docs/interfaces/README.md`; no design change |
| J-3 | What "frozen" covers at G2 | Names, shapes, frames and pin tables. A bench measurement may replace an `[assumed]` value with a change-log line; tuning values are outside the freeze | Every number frozen, each later change by ADR | None on paper; the strict version means an ADR for each bench result in F3 |
| J-4 | How capacity is stated | Both full and at 85 % fill, and said plainly that the first build is about 2,900 cards and 4,000 needs the third level | Quote only the full figure (4,700 for 3 × 3) | Wording only |
| J-5 | Re-approval thresholds | Storage below 27 pockets on the first build, or below 45 on the 3 × 3 wall (two pockets of slack on each) | 47 on the 3 × 3 wall, so any lost pocket comes back to Tyler | Wording only |
| J-6 | The approval request this task asks for in `human/INBOX.md` | Not written: that page was retired by ADR-0014 and `human/REVIEW.md` is the synthesizer's | Edit `human/REVIEW.md` from a worker run | None |
| J-7 | Where the order point sits in the phases | It **is** gate G3: F3 becomes "integrated without hardware", bench tests with bought parts move into F4 (ADR-0023) | Keep G3 as bench proof after the order and add a separate milestone before it | `meta/PHASES.md`, one label in `human/GATES.md`; `board.py` would need a new kind of gate |
| J-8 | How much "integration tested" asks for | The blueprint shows **every** part at real size, none a box, bought parts as obstacles in the collision sweep, the end-to-end suite green: 14 lines | The working reading C-122, five lines, reachable much sooner | Delete lines OP-3 to OP-7 and OP-11's cold read from the ADR; nothing built is lost |
| J-9 | Whether the order point waits for the free bench tests (B-003, B-004, B-005) | No: they are asked for before the wall is printed, not before the order; a result already in must be used | Make them lines of the checklist, since they cost nothing | One line in the ADR; the order then waits on Tyler's time |
| J-10 | Whether the single order hedges | Yes: it keeps the cheap alternates the bench chooses between, where one costs less than a second parcel and its wait | Buy only the chosen design; accept a second order if it fails | A column in the order; `bom` decides per line |
| J-11 | What a failed bench part leads to | A redesign, then a supplementary parts list from `bom` that Tyler places; never a waiver | Stop and ask Tyler whether to go on | None on paper |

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
| B-002, pick rig (parts from the one order, after gate G3: ADR-0023) | Whether the concept stands at all; touch repeatability; lift hold; place accuracy | ±0.75 mm placing, 100 cards per pocket `[assumed]` |

The freeze at G2 does not wait for any of them (J-3 is what makes that workable), and neither does the order point
at G3 (J-9): B-002 cannot run before the order at all.
