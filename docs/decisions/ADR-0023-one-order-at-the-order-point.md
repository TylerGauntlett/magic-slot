# ADR-0023: One order, at the order point — what "integration tested and plans final" is checked by

Status: Proposed (T-0118, 2026-12-05; Amendment 1, T-0220, 2026-12-25: how OP-6, OP-8 and OP-10 are read; Amendment 2, T-0475, 2026-12-28: how OP-5 is read; Amendment 3, T-0537, 2026-12-31: how OP-3 and OP-4 are read). Carries out Tyler's decision of 2026-12-04; replaces the synthesizer's working reading C-122
Lanes affected: all. `sim`, `qa` and `bom` have report statements that no longer fit (listed in finding T-0118)
Tier: **headline** for lane `sys` (its report's decision 3, the build stages, is rewritten). Tyler can override any
part of it; what is his own decision and what is this lane's reading of it are kept apart below.

Run: R-20261205-0754-worker (T-0118).

## Context

Tyler, 2026-12-04 (`human/orders/order-01-bench.md`):

> "I approve the parts list at this time. I will not order until all parts have been fully integration tested
> and plans finalized. This allows the system to seal parts if it's determined to need different physical requirements"

("seal" is read as "swap", R-20261204-2310-human-assist.) The same day: "Yea stop showing awaiting approval".
And on 2026-12-05, of the demo (`human/REVIEW.md` section 0, override O-4):

> "This is a integration env that shows the real dimensions of the pieces and the functionality"

The phases were written for the opposite order of events. `meta/PHASES.md` had the bench parts (O-001, then O-002)
bought during F1 and F2, the bench tests run in F3, and gate G3 resting on their results; the machine's parts were
bought after that. The sys report said "nothing for stage 3 is ordered before stage 2 passes" and listed the
reverse under "would need re-approval". Tyler has now chosen the reverse himself. Three things follow:

- **G3 as written can never be ticked before the order**, because it needs bench results that need bought parts,
  and by the no-phase-jumping rule no F4 task (the release draft, the full parts list, the guides) could then be
  worked before the order either. But "plans final" *is* that F4 work. The phases deadlock.
- **Nothing says what "integration tested" means while no part exists.** The project's own rule is that simulation
  is evidence for logic and geometry and never for contact (suction, friction, card curl, print tolerances;
  `CLAUDE.md`, ADR-0017 decision 4).
- **Nothing says what happens when a bought part then fails its bench test**, which is the case his decision gives up
  protection against.

## Options

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **A. The order point is gate G3, redefined as "everything designed, integration tested without hardware, plans final"; bench tests with bought parts move into F4 (chosen)** | One name for one event; G1 to G3 stay agent gates and G4, G5 stay Tyler's, so `CLAUDE.md`, the protocol and `board.py` need no change; no gate waits on bought parts; the work the order point needs (release draft, full parts list, guides) becomes F3 work and is workable as soon as G2 is ticked | "Bench proof" no longer has a gate of its own: it becomes the first exit criterion of F4, inside Tyler's gate G4 | `meta/PHASES.md`, one label in `human/GATES.md`, three lane reports |
| B. Keep G3 as bench proof, after the order; add a new milestone "OP" between G2 and G3 | Bench proof keeps a gate | A seventh checkpoint that is not a gate, so no-phase-jumping does not see it: either F4 work is done under an F3 label or `board.py` learns a new kind of gate. An agent gate (G3) would then wait on Tyler ordering, which ADR-0014 forbids | `board.py`, the protocol, `CLAUDE.md` |
| C. Keep the working reading C-122 as it is (G2, the hardware gate, CAD v1, a priced list, guides drafted) and leave the phases alone | No edit | Leaves the deadlock; and C-122 would call the design "integration tested" while the retriever is eleven boxes in the blueprint and bought parts are not obstacles in the sweep, which is not what Tyler described on 2026-12-05 | None now, a wrong "you can order" later |
| D. Recommend ordering the bench parts first after all | Proves the pick before the machine's parts are bought | It is the plan Tyler was shown and chose against, for a stated reason. Not an agent's call | — |

## Decision

### 1. The order point is gate G3

There is **one planned order**: every bought part of the machine and of the bench tests, placed by Tyler once, at
the **order point**. The order point is reached when every line of the checklist in decision 3 is met at one commit
of `main`. That is now the exit of phase F3, and ticking **G3** is how it is recorded.

In ADR-0017's words for how settled a part is (*concept*, *designed*, *proven*): **at the order point nothing is
left at *concept*; everything is *designed*; almost nothing is *proven*.** Proof comes after the order, in F4.

### 2. What "integration tested" means before any part exists

A part is integration tested when every place it meets another part, another lane's work or the user has been
exercised by a check that would fail if the two sides disagreed. Without hardware there are four such kinds of
check, and one thing none of them can do.

| Kind | What is checked | By |
| --- | --- | --- |
| **Fit** | Every part, printed and bought, at its real size and in its real place: nothing overlaps, every printed part fits the printer, every seat matches the part that sits in it | `cad` (interference check on the assembly manifest); the blueprint drawn from that manifest, with bought parts modelled from their datasheets (ADR-0026, in review as T-0127) |
| **Motion** | The retriever, as drawn, swept through every move the process makes, against everything fixed; the commands accepted by real Klipper within the same travel limits | `demo` job `collide` (T-0081); `sim-klipper` |
| **Logic** | The real service, the twin, the simulated camera and the command stream Klipper accepted, run together through filing, pulling a card, pulling a deck and recovering from injected faults; the catalog equals the twin at the end | The end-to-end suite (T-0045, not built); `sim twin`, `service`, `vision real` |
| **Paper** | Names and numbers that cross a boundary are the same on both sides: interface documents frozen and read by tests; every part in the drawing is on the parts list or the print plan, and the reverse; every guide step names parts and tools that exist | G2; the release checks (T-0114, not built) |
| **Contact** | **Not testable without hardware, and not claimed.** Suction on a card, one card separating from a stack, friction, curl, printed fits, a real lens under real lights, wiring, motors under load | Bench tests, after the order |

This is the blueprint Tyler called the integration environment, taken at its word: the order point requires **the
blueprint to show every part at its real size, in its place, doing its job in the replay, with the collision sweep
green on those real parts** (lines OP-3 to OP-7). The working reading C-122 did not require that, and is replaced.

### 3. The checklist

Every line names the gate, CI check or file that shows it. "Today" is `main` at 4b6f6cf, 2026-12-05.

| # | Must be true | Shown by | Today |
| --- | --- | --- | --- |
| OP-1 | Interfaces frozen; the whole process passes in simulation | **G2** ticked in `human/GATES.md` with its evidence (ADR-0021 decisions 5 and 6); no conflict row still open in `docs/interfaces/README.md` | No: G1 is one criterion short; ten rows open `[verified: sync/DIGEST.md, 2026-12-05]` |
| OP-2 | The hardware gate is green at one commit of `main` | Check runs **at the declared commit** for `board`, `cad`, `sim twin`, `sim-klipper`, `service`, `vision real`, `demo` (jobs `build` and `collide`) and the end-to-end suite | No: the suite is not built (T-0045). Three of these run only when their own files change `[verified: paths filters in .github/workflows/sim-twin.yml, service.yml, sim-klipper.yml, 2026-12-05]`, so one commit seldom carries them all: a workflow that runs every one on demand is proposed (finding) |
| OP-3 *(read with Amendment 3)* | No part is a box: every instance in cad's manifest is `designed` | `python3 demo/build.py --check` reports 0 "not designed yet"; `demo/components.json` places no part the manifest does not | No: 15 of 68 placed instances are hatched boxes, the whole retriever among them `[measured: finding T-0080]` (T-0112) |
| OP-4 *(read with Amendment 3)* | Every bought part is drawn as the part it is | Every bought instance in the manifest has a `model` (ADR-0026) whose `register row` exists in `release/bom/bom.csv` | No: ADR-0026 and its first family are in review (T-0127) |
| OP-5 *(read with Amendment 2)* | Every position is stated once | `stated_twice` in `demo/blueprint.json` is empty | No: 11 entries `[measured: this session]` (T-0110, in review) |
| OP-6 *(read with Amendment 1)* | The full clearance sweep passes | `collide` green with the retriever's drawn parts in place of its envelopes and with bought parts as obstacles | No: envelopes; bought parts are not obstacles (proposed after T-0110 and T-0112) |
| OP-7 | The blueprint shows every headline decision and everything Tyler has asked for | Every task made from an override in `human/REVIEW.md` section 0 is `done`; no lane report carries a "not yet shown in the blueprint" note; the digest's watch list has no "blueprint is behind" line | No: four overrides of 2026-12-05 are open |
| OP-8 *(read with Amendment 1)* | One priced parts list | Every bought part of the machine and of B-001 and B-002 is a row of `release/bom/bom.csv` with `date_verified` no more than 30 days before the declaration and a substitute; every bought instance in the manifest maps to a row and every machine row to an instance; the one order under `human/orders/` is generated from the register (T-0120) | No: 30 rows, bench parts only; no list for the machine (T-0086, T-0102, T-0120) |
| OP-9 | Print set and print plan | `release/print/` built by the `cad` workflow; `print-plan.md` names every `P-` ID once, with filament per part; filament and every tool a guide step uses are on the list or under "you need to own" | No: neither exists |
| OP-10 *(read with Amendment 1)* | Firmware and Pi software at draft in `release/` | The checks in `release/MANIFEST.md`: the config loads in the simulator and matches ICD-02's pin table; the install script runs on a clean Pi OS image | No |
| OP-11 | The three guides cover every part | `release/guide/ASSEMBLY.md`, `SETUP.md`, `USER_MANUAL.md`; the release check finds every part ID in the list or the print plan; **a cold read** (an agent given only `release/`, `lanes/qa/RECORD.md` decision 3) finds no step that needs a part or tool that is not listed | No: assembly guide at draft, five chapters |
| OP-12 | The bench tests can start the day the parts arrive | B-001 and every stage of B-002 cite only register rows; their printed parts (P-003 to P-007) pass `cad` | No: T-0086 (in review), T-0060 |
| OP-13 | Every bench result already in hand is used | No file in `human/bench/` has `Status: results in` or `failed`; a `measured` or `passed` value has replaced its `[assumed]` one (ADR-0021 decision 1.2) | Met, emptily: no result exists |
| OP-14 | What stays unproven is written down for Tyler, with the order lines each item puts at risk | The declaration in `human/REVIEW.md` (decision 5), built from every open risk in `docs/risks.md` whose test is a bench test with bought parts, and from the `[assumed]` rows of `lanes/qa/thresholds.md` | The list is decision 6 below; the per-line marks are T-0120's |

The 30 days are the project's existing rule for a release parts list (`release/MANIFEST.md`), applied to the order.

Not on the checklist, on purpose:

- **Tyler's ticks on lane reports.** They are his and nothing waits on them (ADR-0014). The declaration lists which
  reports he has not ticked.
- **The free bench tests** (B-003 tolerance coupon, B-004 card size, B-005 shelf joint). An agent gate does not wait
  on Tyler's time. They need nothing bought and they change printed parts far more than bought ones, so they are
  asked for **before the wall is printed**, not before the order. If their results are in, OP-13 makes sure they are used.
- **Any pass mark in `lanes/qa/thresholds.md`.** All are `[assumed]` until a bench test; none can be met before the order.

### 4. The phases

`meta/PHASES.md` is amended in the same pull request:

| Phase | Was | Now |
| --- | --- | --- |
| F3 | Subsystems: each proven alone on the bench; G3 "bench proof accepted" | **Integrated without hardware**: the checklist above; **G3 (agent) = the order point** |
| F4 | Integrated MVP: release at draft, full parts list, Tyler builds | **Order, bench, build**: Tyler places the one order; B-001 and B-002 run on its parts; the hardware gate passes again on measured values; Tyler builds the first machine; **G4 (Tyler)** |

F1, F2 and F5 keep their criteria. Bench tests that need nothing bought still run at any time.

### 5. Who declares it, who orders

- **The synthesizer declares the order point**: it ticks G3 with one evidence line per checklist row (run links at
  the declared commit), and writes at the top of `human/REVIEW.md`: that the point is reached, the commit, the date
  the oldest price was read and the date the list goes stale, the total, and the unproven list. Until then section 3
  says "not reached" and names the unmet lines by number. **It never writes "awaiting approval"** (Tyler, 2026-12-04).
- **Only Tyler places the order.** No agent marks an order placed or approved without his words under `human/`.
- **Order-ready is a state, not only an event.** G3 stays ticked, so F4 work is not frozen, but each run the
  synthesizer re-checks three things and says "order point holds" or "lapsed, because …" in section 3: OP-2 still
  green on `main`; no merged change to a bought part since the declaration without its row re-read; no price older
  than 30 days. `bom` re-reads prices before they lapse (a recurring task the synthesizer creates when the oldest
  price is 21 days old `[assumed]` lead).
- **He can order sooner.** The bench tests' lines are kept as a marked subset of the one list (T-0120). If Tyler
  says "order the bench parts now", that subset is the order and B-001 and B-002 run at once; nothing in this ADR
  has to be undone except the sentence that says there is one order.

### 6. What stays unproven when he orders

Plainly, so the declaration cannot read as more than it is:

1. **That one suction cup lifts exactly one card off a stack, every time.** This is the concept (ADR-0001, ADR-0002;
   risks RK-01, RK-02). Only B-002 shows it. If no head variant passes, the fallback is a roller feeder per pocket
   (ADR-0001 option D), which changes the pockets, the head and so most printed parts. The vacuum-head lines bought
   by then are $151.68 of today's bench list `[derived: release/bom/bom.csv rows S-005, S-007, S-010 to S-014, S-016,
   S-031, prices verified 2026-12-04]`; how many of the machine's other lines survive a change of concept is not known.
2. **That the head finds a stack and a wall by touch as repeatably as calibration and height checks assume**
   (calibration breaks near 0.07 mm of touch noise `[derived from assumed]`, ICD-03 section 6). B-002 stage 2.
3. **That the motors, belts and lift move the real masses at the configured limits without skipping, and the lift
   holds with power off.** Both speeds Tyler accepted are computed on `[assumed]` limits (finding T-0082).
4. **That the real camera under the real lights gives pictures the recognition can read.** Recognition is measured
   on scans in CI (`vision real`), not on this lens, distance and glare. B-001.
5. **Printed fits**: clearances, tray seating, the shelf joint under load, the pocket against a real card. B-003,
   B-004 and B-005 answer these with nothing bought, at any time.
6. **Wiring and first power-up**: that switches read the right way round, the board's pins are as documented, two
   supplies switched on in either order do no harm.
7. **Card wear** from the cup and the peel.
8. **That a first-time builder can follow the guide.** A cold read is not a build; that is G4.
9. **Every pass mark itself.** The thresholds are `[assumed]` offers, not measurements.

### 7. When a bought part fails on the bench

"One order" means one *planned* order. It is honest only with this said: **a bench test that fails leads to a
second, smaller order.**

1. The synthesizer or a human-assist session writes the verdict `failed` (ADR-0021 decision 7) and creates a
   redesign task in the lane that owns the part. A failure is a redesign, never a waiver.
2. The redesign's finding names every bought part it adds, drops or swaps. The changed design passes the hardware
   gate (OP-2) and the fit and sweep lines (OP-3 to OP-6) again before anything is listed.
3. **`bom` proposes the supplement**: a list under `human/orders/` of only the lines to add, each with what it
   replaces and which bought lines become spare. The synthesizer shows it in `human/REVIEW.md` section 3 as a change
   to the parts lists, with its total, not as a request. **Tyler places it.**
4. To make a supplement less likely, the one order keeps the cheap alternates the bench exists to choose between
   (both cameras, the comparison cup, pump and valve), wherever an alternate costs less than a second parcel and its
   wait. `bom` decides line by line and marks them.
5. **Use order after delivery: bench first, then print the wall.** B-001 and B-002 (with its five small printed
   parts) are run before the 51 shell pieces `[measured: finding T-0067]` are printed, so a failed pick costs bought parts but not a week of
   printing. The assembly guide says so in its first chapter (proposed to `docs`).

## Consequences

- `meta/PHASES.md`: F3 and F4 rewritten; physical-world loop steps 2 and 4 reworded. `human/GATES.md`'s G3 label
  ("on measured results, bench proof accepted") is stale; new wording is proposed to the synthesizer in the finding
  (this task may not edit that file's gates).
- `lanes/sys/RECORD.md` decision 3: the build stages are re-ordered around one order; "ordering stage 3 parts before
  stage 2 has passed" leaves the re-approval list, since Tyler decided it.
- `sim`, `qa`, `bom` and `docs` reports and the tasks T-0120, T-0114 and T-0045 are affected; proposals in the finding.
- The order point is far: 12 of 14 lines are unmet today. That is the cost of taking "integration tested" at the
  blueprint's word. The alternative, C-122's five lines, would have been reached sooner and meant less.
- No bench test with bought parts can inform the design before the order. Every lane keeps working on `[assumed]`
  values through G3, and the twin's measured values arrive in F4.
- Revisit if Tyler orders the bench parts early (decision 5), or if a line of the checklist turns out to be
  uncheckable in CI: the fix is to build the check or to drop the line in an amendment, not to tick past it.

## Amendment 1 (T-0220, R-20261225-1210-worker-T-0220, 2026-12-25): how OP-6, OP-8 and OP-10 are read

What must be true does not change in any line. Three "Shown by" cells could not be checked as written, so this says what shows them.
`meta/order_point.py` (lane `qa`) is the reader. Where it reads a line more strictly than this, the strict reading stands until the script changes.

### OP-6: the sweep says what it swept

`collide` is green at the commit, **and** the `collide.json` of that run says all four:

| Field | Must be | Why |
| --- | --- | --- |
| `drawn_retriever` | `true` | Every moving body is a drawn part or a bought part's model, none an envelope box |
| `bought_obstacles` | a number above 0 | Bought parts stand in the way as they will in the machine |
| `interferences` | an empty list | Nothing hit |
| `accepted` | an empty list | A known exception is not a pass |

A field that is missing counts as not met. The script reads it so already (T-0215). The sweep writes the last two; the first two are
T-0222's (`demo`), so OP-6 cannot be met before that task merges.

*Note, 2027-01-01 (T-0567).* A fifth field is read since T-0554 writes it: `as_bought`, the bought parts at their real shapes. It must be there, with
at least one part, no interference, no stale entry and no model that stands nowhere. A misfit that it lets through because a task owns it is a known
exception, so it is not a pass either; a screw thread drawn as a plain cylinder in its hole is no misfit. The line also names how many bought parts
are still a box and how many rest on an `[assumed]` size. That alone never turns it to not met: those sizes are read on the bench, most of them from parts the order buys.

### OP-8: which rows need no instance

The line asks that every machine row maps to an instance, so that nothing is paid for that the drawing does not know. Read literally
it can never pass: screws, glue and wire are bought and are never placed one by one in cad's manifest. On 2026-12-24 the script listed 71 machine
rows without an instance `[measured: order point run 51482847938]`.

**A row with `use: machine` is accounted for when one of these holds:**

1. **Drawn by cad:** a bought part in cad's manifest names the row in its `model.bom_id`.
2. **Drawn by the blueprint:** a component or a run in `demo/components.json` names it. Whether that part has a designed place is
   OP-3's question, not this line's.
3. **Exempt:** the row stands in the `excluded` list of `demo/components.json` and its reason begins with one of five words:

| Reason begins with | What it covers | What checks it instead |
| --- | --- | --- |
| `fastener:` | Screws, nuts, washers, shims under a screw or a bearing | The quantities in `lanes/bom/build_bom.py`; the assembly guide's steps |
| `consumable:` | Glue, retaining compound, labels, heat-shrink, cable ties, filament | The guide's steps; OP-9 for filament |
| `wire:`, `cable:` | Wire and cables that share another row's drawn run | ICD-02's wire table; `elec cables` for the moving ones |
| `small wiring part:` | Lever connectors, pigtails, jumpers, the fuse and its holder | ICD-02's wire table |

**No other reason exempts a row.** `small part:`, `thin film:` or "drawn by cad, not here" mean that the row still needs 1 or 2. A
part that has a seat, holds a clearance or stands in the light is never a consumable. A new row is not exempt until someone writes
its reason, and `demo`'s build already fails on a row that is neither drawn nor excluded, so the list cannot fall behind the register.

On today's files 41 of the 89 machine rows are drawn by the blueprint and 38 are exempt. **Ten are left**
`[measured: release/bom/bom.csv against demo/components.json, 2026-12-25; cad's manifest not read]`:

| Row | What closes it |
| --- | --- |
| S-041 magnets, S-042 cover reeds, S-071 shim strip, F-014 and F-015 dowel pins | cad draws each already; its instance has to name the row in a `model` block (OP-4 asks the same) |
| S-051 joint contacts, S-072 pump feet, S-078 polarising film | Not drawn anywhere: each has a seat or stands in the light path, so it is drawn |
| S-055 pigtails, S-076 cable ties | The reason's first word: `small wiring part:` and `consumable:` |

The other direction is unchanged: every bought instance in the manifest maps to a row, with no exemption.

### OP-10: the install on a clean Pi OS image

"The install script runs on a clean Pi OS image" reads: **both install scripts, `release/firmware/install.sh` and `release/software/install.sh`,
run twice on the files of the Raspberry Pi OS Lite (64-bit) image pinned in `release/firmware/versions.env`, with systemd running, on
an arm64 runner; that is the job named "the Pi OS image" of `fw-pi-install` and of `service install`, green at the commit. The
installed service then lacks nothing to run the real machine** (`MISSING_ON_A_PI` in `software/service/hardware.py` is empty, T-0387). `fw-board` still
shows that the config loads and matches ICD-02's pins.

T-0138 proposed the image booted under `systemd-nspawn`. T-0213 built it as a container holding the image's own files, and that is what
is written here, because it is what runs. Neither proves the Pi's own kernel, its boot, its USB, pins or camera. The first boot on a
real Pi is B-002's setup K and L (`human/bench/B-002-pick-rig.md`), after the order; it belongs on OP-14's list, not in this line.

*[2026-12-28, T-0470: since T-0329 the line asks one thing more. **The guide release pinned in `release/firmware/versions.env`
(`GUIDE_TAG`), which the Pi installs, is what `release/guide/` builds at the commit.** `lanes/fw/guide_pin.py` compares them in the
`order point` workflow and `meta/order_point.py` reads its result: a page that differs, or a comparison that was not made, is not met.
Every guide edit puts the pin behind, so the guide is published and pinned again as the last change before the order point.]*

## Amendment 2 (T-0475, R-20261228-2031-worker-T-0475, 2026-12-28): how OP-5 is read

"`stated_twice` in `demo/blueprint.json` is empty" could never be met. That table did not list positions: it paired cad's name for a bought
part with the parts list's name for it, so that the page draws the part once and its card shows the register's row. It grew with every
part cad drew (11 entries on 2026-12-05, 29 on 2026-12-28), and emptying it would draw those parts twice. It is now called `same_part`.

**OP-5 reads: no position is typed twice.** A part or run of `demo/components.json` that names cad's box (`cad.ref`) carries no coordinate of
the wall frame, right or wrong; it may say only how it sits in that box. Every component named in `same_part` names cad's box.
`demo/stated_once.py` lists what breaks this; `demo/build.py --check` fails on it on every pull request, and `meta/order_point.py` reads the
line from it. A missing or renamed file or table is not met.

Not judged by this line, and named here so that nobody reads more into it: the eight parts in the bases (control board, pump, valve, tee, Pi,
vacuum sensor, light regulator, 24 V jack) and the track's home switch have no instance in cad's manifest. `demo/components.json` types their
places, and cad's seats and `lanes/mech/section_check.py` give them too. `lanes/mech/base_layout.py` holds the pairs together in the `cad`
workflow: the eight to 0.000001 mm, the switch to 0.05 mm. Two numbers that cannot disagree on `main` do not hold up the order.

## Amendment 3 (T-0537, R-20261231-0225-worker-T-0537, 2026-12-31): how OP-3 and OP-4 are read

Two files place bought parts: cad's manifest and `demo/components.json`. `meta/order_point.py` read only the first, so both lines read met
while eleven bought parts that only the second one placed were still boxes (finding T-0504). They have models since T-0535, T-0536 and T-0555;
this amendment makes the lines see the next one.

**OP-4 reads: every bought part has a model with a register row, whichever file places it.** Tyler's O-4 and ADR-0026 say "every bought part", and
a box is a shape nobody has settled, so it cannot be on "the plans are final". A part of `demo/components.json` that is one of cad's bought
instances (by its `cad.ref` or by `same_part` in `demo/blueprint.json`) is judged in the manifest. Every other one must name a model that the
manifest carries, of the same register row as the part. The line names those that do not.

**OP-3 keeps its first clause; its second ("`demo/components.json` places no part the manifest does not") now reads: no bought part inside the
machine stands where nothing holds it.** As written it could be met only by giving twelve parts a second home in the manifest, which Amendment 2
already declined for OP-5. A part that names no seat of cad's must be listed, with what holds its place, in `HELD` in `meta/order_point.py`;
one that is not listed is not met.

| Parts with no cad reference, 2026-12-31 | What holds the place |
| --- | --- |
| Control board, pump, valve, tee, Pi, vacuum sensor, light regulator, 24 V jack, the track's home switch | `lanes/mech/base_layout.py`, against cad's seats, in the `cad` workflow |
| The valve's two fittings | `demo/tests/test_models.py`, against the valve's ports |
| The microSD card | The Pi's slot; no check of its own |
| The two power bricks (`outside`) | Nothing: they lie on the floor or in the wall socket |

Not judged by these two lines, and named here so that nobody reads more into them: the runs under `paths` (wires, tubes, cords, chains), which
are drawn as lines at their own thickness; what `excluded` leaves off the page, each with its reason; whether a model has the right
shape or an `[assumed]` size (T-0563; OP-6, T-0567); and a plain shape the page draws over a part that cad's model already shows
(today the track pinion), which OP-4 names without failing.
