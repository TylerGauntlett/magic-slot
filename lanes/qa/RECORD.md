# Lane report — `qa`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

> **Status note (R-20261205-0802-synth, 2026-12-05).** **ADR-0023 moved bench pass from G3 to F4** (after Tyler's one order): this report's gate table, `thresholds.md` line 8 and the cold read (a narrower one is now needed before the order, OP-11) are behind; T-0113 and T-0138 bring them up. TH-H2's three-sample cure does not work on the configured firmware (T-0137).

> **Status note (R-20261204-1903-synth, 2026-12-04).** Written before T-0090 merged the same hour; T-0113 brings
> the report up to date. Until then `lanes/qa/thresholds.md` and the bench requests win over this page:
> - The key marks changed: TH-R1 and TH-R2 are split (a/b), about 50 % of cards asking for a printing is accepted
>   for the MVP, the tray re-seats within ±0.7 mm (not ±0.25), and TH-H4, TH-E1 and TH-Y7 are new. The "three rows
>   out of step" are reconciled, and B-001 and B-002 **can** now be read as written (stage 1 still waits on five
>   printed parts, T-0060).
> - The `run lock` check works again (T-0078 merged). The twin suite on `main` is 80 passed, 2 failed, 1 expected
>   failure, not 82 passing (T-0104).
> - Two of the new marks are being corrected: TH-H4 and TH-R2b's 40-card mark (T-0113).

Written by R-20261204-1827-worker (T-0039). Decisions 1 and 2 gather what `lanes/qa/thresholds.md` (finding T-0020)
and the four bench requests already say. Decision 3 had never been written down as one thing: it is assembled here
from `meta/PHASES.md`, `release/MANIFEST.md` and ADR-0017, and the three choices this report adds to them are
marked as judgment calls. No web lookup was made; every `[verified]` tag is carried from the document cited or is a
CI run read on 2026-12-04.

## Summary

This lane decides what "it works" means and how anyone would know: the pass marks for the bench tests, the checks
that run on every change, and the evidence each gate needs. The pass marks are written (40 of them, in
`lanes/qa/thresholds.md`) and every one is a reasoned guess until a bench test runs; **no bench test has run**. They
rest on three numbers that are yours to override: the catalog may be silently wrong once in 10,000 card moves, the
machine may need you once in 2,000 moves, and "overnight" means 10 hours. The honest limit, and the thing to look at
first, is in decision 1: **no bench test in the plan can prove those two rates**, so the bench only gives permission
to build, and the real proof is the first 3,000 moves of the finished machine, audited by hand (decision 3, G4).

## Headline decisions

### 1. Pass thresholds for picks, recognition and cycle time

Chosen: **three budgets, one for each kind of failure, and two time limits taken from what you said in Q-008.**
Every pass mark in the lane follows from these five numbers.

| What can go wrong | Budget | What you would see at that rate | Tag |
| --- | --- | --- | --- |
| **Silent error**: the catalog is wrong and nothing noticed (two cards lifted as one, a card filed under the wrong name with confidence) | 1 in 10,000 moves | About one first pull of a new deck in six (17.6 %) leaves one card in the wrong place; no card leaves the machine | [assumed] C-44; arithmetic [derived: `thresholds_calc.py` §2] |
| **Stop**: the machine cannot go on without you (a pick that fails three times, a jam, a noticed drop) | 1 in 2,000 moves | Filing 100 cards runs through untouched 19 times in 20 (95.1 %); a first deck pull needs about one visit (0.96 stops) | [assumed] C-43; [derived: §3] |
| **Self-recovered fault**: a retried pick, a double pick put back | 20 % added to move time | 47 minutes on a first deck pull at the allowed rates, of the 96 that 20 % allows | [assumed]; [derived: §4] |
| **Filing time** | 18 s per card | 100 cards in 30 min, unattended | Tyler, Q-008, `human/INBOX.md` 2026-12-01 |
| **Move time** | 15 s per pocket-to-pocket move | A first 100-card deck pull (1,930 moves [assumed: simulated, finding T-0019]) takes 8.0 h, leaving 2 h of a 10 h night for recovery | "overnight" is Tyler's (Q-008); 10 h is [assumed] C-42; [derived: §4] |

A bench count cannot show a rate that small. Seeing nothing go wrong in *n* tries only shows the true rate is below
about 3 ÷ *n*:

```
 what was seen           shows the rate is below      which is enough for
 ──────────────────────────────────────────────────────────────────────────────────
 0 in 100                3.0 %                        a go-ahead (hand rig, B-001)
 0 in 500  (B-002)       0.60 %                       permission to build the MVP
 0 in 3,000 (the MVP)    0.10 %                       a tenth of the way to the silent-error budget
 0 in 6,000              0.05 %                       the stop budget, 1 in 2,000
 0 in 30,000             0.01 %                       the silent-error budget, 1 in 10,000
                                                      (about 125 h of running at 15 s a move)
```

`[derived: thresholds_calc.py §1, exact 95 % bounds; re-run in this session]`

So every rate has three levels, and the report keeps them apart:

| Level | Sample | What passing means | Whose call |
| --- | --- | --- | --- |
| **Bench pass** | 100 to 800 cycles on a rig | Nothing is badly wrong; build the MVP | agents, at G3, on your measurements |
| **MVP pass** | the first 3,000 audited moves and three 100-card filing runs (TH-S1 to TH-S5) | The machine is usable | you, at G4; the five numbers are an offer you can ignore (C-54) |
| **Target** | what the design aims at; never demonstrated before release | — | — |

The pass marks you would notice, all [assumed] until measured (full list, with the reason for each: `thresholds.md`
sections 4 to 8):

| ID | In plain words | Bench pass |
| --- | --- | --- |
| TH-P1 | Double picks or drops that nothing flagged | 0 in 800 cycles |
| TH-P2 | Double picks of any kind | at most 10 in 500 (2 %), **only if** the software puts a double back on the spot and TH-H3 passes; otherwise at most 1 in 500 |
| TH-P4 | Picks still failing after three attempts | at most 1 in 500 |
| TH-P8 | Marks on the ten most-handled cards | none visible |
| TH-H1 | Height difference that makes a pocket suspect | 0.15 mm, half a card (card 0.3048 mm [verified: https://mtg.wiki/page/Card, 2026-12-01]; B-004 re-sets it) |
| TH-H2 | How repeatably the cup feels the top of a stack | 0.030 mm standard deviation; at 0.040 mm a deck pull raises 27 false alarms instead of 1.3 [derived: §5] |
| TH-H3 | Can the head feel one card from two before letting go | a step of 0.20 to 0.40 mm, 20 times in 20 |
| TH-R1 | Recognition confident and wrong | 0 of 100 photographs (B-001); 0 in at least 1,500 real images in CI |
| TH-R2 | Cards sent to you to settle | at most 10 of an awkward 100-card test deck; aim 5 % in ordinary filing |
| TH-T1 | Filing 100 cards, nobody touching it | 30 min or less |
| TH-T3 | One move, mean over a job | 15 s or less |
| TH-Y1 | Tray back in the same place after you close it | within ±0.25 mm |

**Three rows are known to be out of step and are described here as they stand; T-0090 reconciles them.**

| Row | As written | What has overtaken it | Tag |
| --- | --- | --- | --- |
| TH-R1 | One number for "confident and wrong" | Recognition now answers `exact`, `name_only` or `none` (ICD-06), so wrong name and wrong printing need separate marks. In CI the printing is confidently wrong 0 times in 2,800 and the name is right 99.8 %, at the price that 51.5 % of cards come back `name_only` and ask you for the printing. TH-R2's 10 % was written for the reject tray and does not describe that list | [measured: `vision real` CI, finding T-0073; scans, sample index, x86] |
| TH-Y1, TH-Y5 | Tray re-seats within ±0.25 mm; droops at most 1.0 mm | ADR-0016 designs for ±0.7 mm (aiming at ±0.3) and estimates 0.93 mm of droop against 1.5 mm of room. The interfaces index sides with ADR-0016 (conflict 12) | [assumed] both sides |
| TH-H2 confirm; TH-T1 | Three more touches settle an alarm; 18 s per filed card | The service uses one second touch (`software/service/STATE_MACHINE.md`). The twin files in 18.0 s on the top level and 23.5 s on the bottom, about 35 min per 100 spread evenly, so "18 s" must say whether it is a mean | [measured: twin, finding T-0063; assumed speeds, not the machine] |

Why: a threshold with no cost attached cannot be argued with, so each one is tied to what it does to you (a wrong
catalog, a trip to the machine, minutes of waiting). Three budgets, because the three failures cost different
things and a single "failure rate" would let a harmless retry and a corrupted catalog trade against each other.
Evidence: `lanes/qa/thresholds.md`, finding T-0020, `lanes/qa/thresholds_calc.py`. Judgment call? Yes: C-42, C-43,
C-44, C-50 to C-54.

### 2. Bench test plan

Chosen: **four small tests that each answer one question simulation cannot, cheapest first, and a rule for what a
failure means.** A fifth is being written. You run them; the lane says what to record and what counts as a pass.

| Test | The question | Needs | Pass marks | Where it stands |
| --- | --- | --- | --- | --- |
| [B-004](../../human/bench/B-004-measure-cards.md) measure cards | How big and how thick is a real card, and how tall is a stack of 100? | nothing; 10 minutes | none: it is a measurement. It re-sets TH-H1 and the pocket size | **runnable now** |
| [B-003](../../human/bench/B-003-tolerance-coupon.md) tolerance coupon | What clearances does your printer really hold? | filament; about 2 h printing, 30 min measuring | TH-C1 (100 mm within ±0.20 mm), TH-C2 | **runnable now** |
| B-005 shelf joint | Does the printed shelf carry a full upper bin? | filament | none yet; T-0095 proposes one and this lane adopts or changes it | being written (T-0095, `cad`) |
| [B-001](../../human/bench/B-001-recognition-bench.md) recognition | Is the picture sharp and glare-free (part A)? Does the Pi name cards from it, fast enough (part B)? | order O-001 | TH-R1 to TH-R5 | waits on O-001; its tables still carry the provisional marks (T-0090) |
| [B-002](../../human/bench/B-002-pick-rig.md) pick rig, stage 1 | Held by hand: does the cup lift one card and only one? 100 picks per head variant | order O-001 | TH-P9: one variant with 0 doubles, 0 drops | waits on O-001 |
| B-002 stage 2 | On the real lift: 500 cycles, then 300 on curled, nearly empty and full stacks; touch repeatability; holds with power off; later the tray | order O-002, not written yet (T-0077, T-0086) | TH-P1 to TH-P14, TH-H2, TH-H3, TH-T4, TH-Y1 to TH-Y6 | steps for TH-H3, card wear, the tray and the two power supplies are not in the request yet (T-0090) |

```
 now, nothing to buy          after O-001 (about 2 weeks' lead)      after O-002
 ─────────────────────        ──────────────────────────────────     ─────────────────────────
 B-004 cards                  B-001 A picture   B-001 B naming       B-002 stage 2  lift rig
 B-003 coupon                 B-002 stage 1     hand rig             500 + 300 cycles, tray
 B-005 shelf (T-0095)                │
                                     └─ no head variant passes ──▶ rework the head; after two rounds,
                                                                   a roller feeder per pocket (ADR-0002)
```

Three rules hold for every bench test:

- **A failed test produces a redesign task, never a waiver** (`meta/PHASES.md`, "Physical-world loop").
- **Between a pass and a trigger the answer is rework, not a new concept.** The storage concept is abandoned for a
  roller feeder only on one of five stated results after two rounds of changes to the head (`thresholds.md` section
  4; ADR-0002's wording of triggers 3 and 5 is still the old one, T-0090).
- **Where a bench request and `thresholds.md` disagree, `thresholds.md` wins** until the request is updated. Today
  they do disagree, and the requests also name parts that O-001 replaced: T-0090 makes them match what you will
  unpack. Do not run B-001 or B-002 from the requests as they are; B-003 and B-004 are fine.

What the bench will not cover, on purpose or not: lifetime wear on a card handled hundreds of times (RK-07, partly
answered by a proposed step picking 10 cards 200 times each); foil cards on the cup (RK-03, a gap); the two power
supplies switched on in either order (RK-20, a gap until T-0090 adds the step) (`docs/risks.md`).

Why: each test is the cheapest thing that can kill or keep one assumption, and the order follows cost and lead
time, so the two free tests are not held behind an order. Evidence: the bench requests, `thresholds.md` section 9,
ADR-0002. Judgment call? The staging was decided by `mech`, `vision` and `bom` (C-41); this lane's own call is the
"thresholds win" rule above, which is incremental.

### 3. How the release is verified before G5

Chosen: **every gate criterion gets a named check, run by a machine or by someone who did not write the thing
checked; where no such check exists yet, the report says so.** Nothing counts as verified because its author says
it is.

| Gate | What must be true (`meta/PHASES.md`) | The check | Run by | Exists today? |
| --- | --- | --- | --- | --- |
| every change | Task files well formed | `board` workflow | CI | Yes [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47396269837/job/145262489894, 2026-12-04] |
| every change | The blueprint shows only what the twin did | `demo` workflow, `demo/build.py --check` | CI | Yes [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47396269846/job/145262490738, 2026-12-04] |
| when its files change | Parts fit the printer (250 mm) and match the lock; twin, service, firmware and recognition tests pass | `cad`, `sim twin`, `service`, `sim-klipper`, `vision real` | CI | Yes: 82 twin tests and one expected failure, 60 service tests [measured: this session, `python3 -m pytest`] |
| every change | Two runs never work the same lane or task | `run lock` workflow | CI | **No: it fails at startup on every run**, so `meta/lock.py` is the only lock (T-0078) [verified: `gh api …/actions/workflows/run-lock.yml/runs`, runs 47397730573 to 47397875130 all `startup_failure`, 2026-12-04] |
| G2 | Interfaces frozen; the whole process passes in simulation | End-to-end suite against the ICDs; the retriever swept through every recorded move with no collision; `--check` | CI | Partly: the collision sweep is T-0081; the twin still defaults to the open wall (T-0091) |
| G3 | Each subsystem proven alone | Bench results against `thresholds.md`, recorded in `human/bench/` | you measure; the synthesizer compares | No results yet |
| G4 | The MVP works end to end | TH-S1 to TH-S5: three 100-card filing runs, a hand audit of every pocket after 3,000 moves, one deck pull left overnight | you | Proposed for your packet |
| G5 | Anyone can build it | The five release checks below | CI, a cold reader, you | None exists yet; nothing is in `release/` but the parts list |

The five release checks (the first two and the last are `meta/PHASES.md` and `release/MANIFEST.md` restated; what
this report adds is in bold):

1. **Each row of `release/MANIFEST.md` has its check as a CI job**, not a sentence: part IDs in the guide exist in
   the parts list or the print plan, every price verified within 30 days, every printed part within 250 mm.
2. No `[assumed]` tag anywhere in `release/`, searched for by CI.
3. A cold read of the guides: an agent session **given only the `release/` folder, with no access to the rest of the
   repository**, follows the three guides on paper and lists every step it could not carry out. **A blocking gap is
   a step that cannot be done from the words, part IDs and tools on the page.** Pass: none.
4. Your build at G4 from the draft guide, with every stumble logged in `human/bench/`, and each stumble closed.
5. The 3D demo matches the release and every lane report is ticked by you and matches what was built.

**One more guard, proposed:** a CI check that fails any pull request ticking a gate, a lane report or an order
approval without your recorded word under `human/` (first proposed in finding T-0003). Today that rule is kept by
the synthesizer reading the diff.

Why: the agents that write the design also review it, so the only independent evidence is a machine check, a
reader with no context, or your hands. Checks that exist only as sentences get skipped when a run is short of time.
Evidence: `meta/PHASES.md`, `release/MANIFEST.md`, ADR-0017, finding T-0003, the workflow files in
`.github/workflows/`. Judgment call? Yes: the three bold items (see the table below). None of the release checks is
built, and each has a proposed task in finding T-0039.

## Free to change without re-approval

- Any single pass mark in `thresholds.md` that moves because a measurement or a design number arrived (T-0090's
  three rows, B-004's thickness re-setting TH-H1, the tray marks following ADR-0016), provided the five budget
  numbers in decision 1 stay as they are.
- The steps, order, sample cards and Record tables of a bench request; adding a bench test.
- New pass marks for things that have none (the shelf joint, tray steps 23 to 26, commit time on the SD card).
- Which CI job carries which check; adding checks; the wording and tooling of the cold read.
- The assumed inputs behind the arithmetic (seconds per retry, seconds to settle a review card, moves per deck
  pull), when better figures come from the twin or the bench.

## Would need re-approval

- Changing a budget: silent errors 1 in 10,000 moves, stops 1 in 2,000, 20 % recovery time, or "overnight" = 10 h.
- Loosening the two times you gave (100 cards filed in 30 min; a first deck pull overnight).
- Accepting a failed bench test without a redesign, or changing the five results that abandon the suction head for
  a roller feeder.
- Dropping the bench / MVP / target split, that is, treating a bench pass as proof of a rate.
- Removing a release check from decision 3, or letting the author of a guide be its cold reader.
- Anything about what G4 or G5 mean: those are yours already.

## Supporting ADRs and findings

- [`lanes/qa/thresholds.md`](thresholds.md) and [`thresholds_calc.py`](thresholds_calc.py): the 40 pass marks and their arithmetic
- [Finding T-0020](findings/T-0020.md): how the thresholds were set, and what they ask of other lanes
- [Finding T-0003](findings/T-0003.md): the `board` check, what it does not catch
- [Finding T-0039](findings/T-0039.md): this report; proposed tasks for the release checks
- Bench requests: [B-001](../../human/bench/B-001-recognition-bench.md), [B-002](../../human/bench/B-002-pick-rig.md), [B-003](../../human/bench/B-003-tolerance-coupon.md), [B-004](../../human/bench/B-004-measure-cards.md)
- [ADR-0002](../../docs/decisions/ADR-0002-pick-head.md) (roller-feeder triggers), [ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md) (tray numbers), [ADR-0017](../../docs/decisions/ADR-0017-demo-is-the-blueprint.md) (the blueprint's checks as G2 evidence), [ADR-0009](../../docs/decisions/ADR-0009-run-lock.md) and [ADR-0010](../../docs/decisions/ADR-0010-parallel-lanes-and-chaining.md) (run lock)
- [`meta/PHASES.md`](../../meta/PHASES.md), [`release/MANIFEST.md`](../../release/MANIFEST.md), [`docs/risks.md`](../../docs/risks.md) (RK-01, RK-12, RK-20, RK-24), [`docs/interfaces/README.md`](../../docs/interfaces/README.md) conflicts 7 and 12
- Other lanes' results quoted: findings [T-0019](../app/findings/T-0019.md) (move counts), [T-0063](../sim/findings/T-0063.md) (filing time by level), [T-0073](../vision/findings/T-0073.md) (recognition in CI)

## What is proven, and how

| Claim | How it was shown | Tag |
| --- | --- | --- |
| The arithmetic behind every threshold (bounds, chances, times, false alarms) | `python3 lanes/qa/thresholds_calc.py`, re-run in this session; the figures quoted above match its output | [measured: this session] arithmetic on [assumed] inputs |
| At the allowed fault rates, no wrong pocket went unmarked in the twin at touch noise up to 0.05 mm (20 runs); at 2 % doubles without on-the-spot repair, 17 of 36 pockets end suspect | simulation, `thresholds_calc.py --twin`; not re-run today | [measured: twin, finding T-0020]; says nothing about suction, friction or curl |
| A malformed task file turns the `board` check red | a deliberately broken task on PR #31, then reverted | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/46746401436, 2026-12-01] |
| The `board` and `demo` checks are green on `main` at 95ed4ee | check runs read in this session | [verified: links in decision 3, 2026-12-04] |
| Recognition is confidently wrong about the printing 0 times in 2,800 | `vision real` CI on scans, a 3,478-image sample index, x86 | [measured: finding T-0073]; not photographs, not the Pi |
| The service's rules for doubles, jams and drops | 60 tests against the twin | [measured: this session]; open wall only (T-0092) |
| **Not proven:** every pass mark is the right number; any pick, touch, tray, print or timing behaviour of real hardware; that a first-time builder can follow the guide | — | all [assumed]; no bench result exists |

## Judgment calls

Already in `human/REVIEW.md` from finding T-0020:

| Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- |
| C-42 What "overnight" means | 10 hours, which sets 15 s per move | 8 h or 12 h | One number: 12 h relaxes the move to 18 s, 8 h tightens it to 12 s |
| C-43 How often the machine may need you | 1 stop in 2,000 moves | 1 in 18,000 (a new deck untouched 9 times in 10) | None on paper; tighter makes a roller feeder more likely |
| C-44 How often the catalog may be silently wrong | 1 in 10,000 moves | 1 in 30,000 | None on paper; it sets how long the MVP runs audited |
| C-50 Double picks | 2 % allowed on the bench, if the software undoes a double on the spot | 0.2 % now | One row; fails more pick heads at B-002 |
| C-51 Pick attempts before stopping | Three | Two | A software constant |
| C-52 Review queue | Up to 10 % of an awkward test deck, aiming at 5 % | Aim at 2 %, accepting more confident-and-wrong risk | The recognition cut-off; no hardware. Overtaken by the `name_only` list (T-0090) |
| C-53 Tray re-seating | Within ±0.25 mm, a third of the placing budget | ±0.5 mm or looser, leaning on the lead-in | One number. ADR-0016 designs to ±0.7 mm; T-0090 reconciles |
| C-54 MVP acceptance numbers | Offered TH-S1 to TH-S5 for your G4 packet | Leave G4 to your sense of "works" | None; ignore them |

New in this report (decision 3):

| Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- |
| What the cold reader is given | Only the `release/` folder | The whole repository | None: a line in the review's instructions. The whole repository would hide gaps the guide leaves |
| What counts as a blocking gap in the guide | A step that cannot be done from the words, part IDs and tools on the page | Anything the reader found unclear | None; a looser rule means more rework of the guide before G5 |
| Guarding your gates and approvals | A CI check that fails a pull request ticking one without your recorded word | Keep relying on the synthesizer reading the diff | Delete one workflow |
| The approval request this task's criteria ask for in `human/INBOX.md` | Not written: ADR-0014 retired it, and `human/REVIEW.md` is the synthesizer's page | Add a line to the inbox | One line |

## Waiting on the physical world

| Waiting on | What it settles | Assumed meanwhile |
| --- | --- | --- |
| B-004 (runnable now, 10 minutes) | Card thickness, which re-sets TH-H1 | 0.3048 mm, so 0.15 mm |
| B-003 (runnable now) | TH-C1, TH-C2; the clearances every part uses | ±0.20 mm on 100 mm |
| O-001 approved and delivered, then B-001 and B-002 stage 1 | TH-R1 to TH-R5 on real photographs; TH-P9 | every recognition and pick mark |
| O-002 (not written: T-0077, T-0086), then B-002 stage 2 | TH-P1 to TH-P14, TH-H2, TH-H3, TH-T4, the tray marks | touch repeatability 0.030 mm; doubles 2 %; lift-rig cycle 8 s |
| The built MVP (G4) | The two rate budgets and both time limits (TH-S1 to TH-S5) | 1 in 10,000; 1 in 2,000; 18 s; 15 s |

The lane itself needs no order. Open work that needs no hardware: T-0090 (make the thresholds and bench requests
agree), T-0078 (restore the run-lock check), and the proposed tasks for the release checks.
