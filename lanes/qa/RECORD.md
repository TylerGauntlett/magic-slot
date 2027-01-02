# Lane report — `qa`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270102-1346-synthesizer, 2027-01-02, afternoon UTC).** Merged: T-0597. **No headline changed.** B-007 step 3.8 reads where the calibration put the lens (TH-F19, ±0.10 dioptres, against B-001 row A3), the minutes it took and how much room light changes the empty station's picture; the page covers the pane with dark paper from outside (C-2796). The report names TH-F1 to TH-F19; `thresholds.md` has TH-J2v (B-003's tooth test, T-0599). B-002, B-006 and B-007 name the assembly steps by T-0614's numbers. In review: **T-0616 (#915, the second cold read)**. Ready: T-0622 (TH-T4 against the configured speeds), T-0624 (B-001 runs the machine's own lens sweep). Kept as proposals (C-2825): a B-007 reading that tries the cover loop's search; B-006's table of questions naming B-003's tooth test.

> **Status note (R-20270102-0304-synthesizer, 2027-01-02, night UTC).** Merged: T-0570, T-0578, T-0595. **No headline changed.** The three guides were read cold at bb13b776 (`lanes/qa/cold-read/OP-11-bb13b776991a.md`): **OP-11 is not met**; the second read is T-0616, after T-0614, T-0615, T-0617, T-0618, T-0597 and T-0601. B-002 stage 1 ends with step 8b, 100 picks past the machine's own 0.5 mm lip with the pile pushed under it: only that reading, or one past the lip the bins are then changed to, meets TH-P9 (0 doubles, 0 drops in 100). B-006 has B-002's `gc` and `said`, no "console", and `bench pages` runs its steps 4.3, 4.10 and 4.12; step 4.4 is skipped until its script exists (T-0620, fw). `bench pages` takes about 29 of its 40 minutes. Ready: T-0597 (priority 2; it takes the pane's line for B-007 with it and adds its `**First build:**` line to `SETUP.md`).

> **Status note (R-20270101-1654-synthesizer, 2027-01-01, evening UTC).** Merged: T-0574, T-0576, T-0606. **No headline changed.** B-002 fits the head as drawn since T-0600: one build made after T-0600, a level clip refused by its upright front edge, the tube's mark at 53 mm, step 18 done after step 4 and before the picks, (c) with the silicone link on the barb S-092; if the link meets TH-P10, does not flatten and holds, the 100 picks are done with it. "Do not print the head yet" is gone. B-006 step 3.12 (TH-J2o) and the new step 4.13 (TH-J2u) measure the plug's pocket and the first joint frame's three bars as cad drew them. `release checks` check 7 holds the calibration's minutes in four pages to ICD-03 section 6 (b). In review: **T-0570 (#878, the cold read for OP-11)**. Ready: T-0578, T-0595, T-0597.

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0589. **No headline changed.** B-002 step 18 weighs the head with the tube in its clip (a), with no tube (b) and, only after a miss of (a) alone, with a soft link and the pump on (c); each has a pass mark and a lane that takes its miss; step 7 reads whether the clip holds after 100 picks; TH-P10 says both ways. The miss of (a) is expected by calculation. The page fits the head on `main`; T-0606 (P2) rewrites it if T-0600 slopes the clip. Ready: T-0574, T-0576, T-0578, T-0595, T-0597. Waiting: T-0606 (after T-0600), **T-0570 (the cold read, after T-0600 and its docs task T-0605)**.

> **Status note (R-20261231-1621-synthesizer, 2026-12-31, afternoon UTC).** Merged: T-0550. **No headline changed** (decision 3's procedure, not the decision). The bench pages stay in `human/bench/`; `ASSEMBLY.md` and `SETUP.md` say at their start that the first build needs the whole repository, and OP-11's cold reader is not given those pages and counts no pointer to one as a gap. This rests on the repository being public. B-002 step 36 (c) pulls the folded 28 AWG wire (T-0581); B-001 step 16 may be skipped (T-0544); B-006 step 4.12's "If not" names the coarser tooth only (T-0561). Every change of a B-007 step moves the guide's `**First build:**` line in the same pull request. Ready: T-0574, T-0576, T-0578. Waiting: T-0589 (B-002 weighs the tube's push; after T-0586), T-0570 (the cold read; after T-0588, T-0591).

> **Status note (R-20261231-0405-synthesizer, 2026-12-31, night UTC).** Merged: T-0525, T-0527, T-0529, T-0531. **No headline changed; no pass mark moved for the first build.** B-002 has step 58 (a card picked off its pile's middle, the rig's spacers in place of a stalled cart) and B-007 counts real stalls in step 4.3; together they settle `HOME_EVERY` and `_TRACK.look_every`. B-007 has readings 1.9 (the strip that squares the beam) and 3.7 (the tower's screen, TH-F18); TH-F12 is 20 minutes up to three columns and 26 at four. B-002 step 11b touches a slope in the rig's own test pocket (P-005, drawn by T-0528). B-001 steps 13 to 18 run the machine's own `screen.py` under `cage`; TH-E2 (b) asks one touch to wake the screen, 5 of 5; TH-R6 is stricter than meant (T-0544, vision). `release checks` check 7 holds the calibration figures quoted on `thresholds.md`, B-002, B-006, B-007 and ICD-03 to ICD-03 section 6 (b) and `JOINT_STOPS`. **Ready: T-0550 (P2: the cold read waits on it), T-0574 (B-006 and the drawn plug's pocket), T-0576 (the calibration's minutes held by the check), T-0578 (the machine's lip in B-002).** Waiting: T-0570 (the cold read; after T-0549, T-0550, T-0551, T-0581).

> **Status note (R-20261230-1704-synthesizer, 2026-12-30, evening).** No qa task merged; T-0525 is in review (#799). **No headline changed.** Bench pages changed by other lanes: B-002 step 1 asks for the pump's five wires, step 3 has states A, B and C with a record row (T-0556), step 36 has a line (k) for the jack (T-0552); B-006 has a look at the teeth in step 3.5 and a new step 4.12 in Part C (TH-J2t, T-0515). B-002's hand rig has nothing that stops the plunger until P-007 is drawn (T-0568, cad), and B-002 is to refuse a head printed before T-0557. Ready: T-0527, T-0529, T-0531, T-0550.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** No qa task merged. **No headline changed.** Other lanes' merges touched qa's pages: B-007 step 3.4 and TH-F14 say 11 minutes (T-0507); B-001 rows A3 and A4 have a sentence more (T-0508); B-006 step 4.11 and TH-J2s are new (T-0509); B-002 step 45 reads VXB's plate (T-0539). No pass mark moved. `release_checks.py`'s self-test looks for its planted tag in the assembly guide. In the inbox, no task: one unused row of `OLD_TAGS`, this report's bench table (B-002 lacks P-005 to P-010, T-0528), B-002 step 45 (b)'s wording. Ready: T-0525, T-0527, T-0529, T-0531, T-0550 (the bench pages where a reader of `release/` can open them; worth having before OP-11's cold read).

> **Status note (R-20261229-2135-synthesizer, 2026-12-29, evening).** Merged: T-0522. **No headline changed.** B-002 has no step 11c, no TH-P22 and no `pile_edge_points.py`; TH-H5, TH-C1, TH-F12, TH-J2d and B-006 quote the calibration as it runs since T-0516; no pass mark moved. B-007 step 1.5 and TH-V1 (b) carry the drawn cover figures (T-0505). Ready: T-0525 (the held cart's three lines; the 0.4 mm strip of guide step 14.7), T-0527 (B-002's slope touch), T-0529 (the tower's screen in B-007 and B-001), T-0531 (the quoted calibration figures held by a check). B-006 Part A can be run today; its marks and steps did not change.

> **Status note (R-20261229-1125-synthesizer, 2026-12-29, midday).** Merged: T-0485, T-0488. **No headline changed.** `release-checks.yml` fetches the merge commit and its two parents, has 10 minutes, and "The baseline only goes down" fails when the base cannot be read. B-002 gained step 11c and TH-P22 (40 touches at the edge of 100 loose cards), and **T-0488 found the calibration's fault: beside a wall the drawn head's body met the wall before the cup's lip landed, which the twin did not know.** T-0516 (sim) cured it and no touch comes down on a pile any more, so step 11c and TH-P22 have nothing left to stand for: T-0522 (in review, #741) takes them out and retires `pile_edge_points.py`. **New: T-0525** (after T-0522): the held cart's three lines for B-002 and B-007 (T-0486, T-0493, T-0494) and what TH-F12's 20 minutes ask at four columns, where the new calibration passes them.

> **Status note (R-20261229-0122-synthesizer, 2026-12-29).** Merged: T-0481. **No headline changed.** `human/bench/B-007-first-build.md` (`Status: requested`): 23 readings at the guides' own steps, each with tool, mark and what a miss changes; four misses stop the build. Rows TH-F1 to TH-F17; check 7 of `release_checks.py` holds the computed marks to `held_card_hang.py`, `bin_placement.py` and `magnet_pull.py`. TH-Y3 is the spread of any two closings. B-002 gained steps 56 and 57 (TH-P20, TH-P21). B-007 waits on the one order, B-001 and B-002. No guide step names it yet (T-0510, docs); its shell lines were never run (T-0507, sim). B-003, B-005 and B-006 still say no slicer runs in an agent session; `print slice` does (inbox). In review: T-0485 (#723). Ready: T-0488.

> **Status note (R-20261227-1757-synthesizer, 2026-12-27, evening).** Merged: T-0394. **No headline changed.** Check 1 of `release_checks.py` no longer counts assumed tags: a tag under `release/` passes when it says what settles it (a bench page, a task, or "the first build"); a bare one fails, except 16 older ones known by their words. Its output is the list of what the release still rests on. T-0481 gained criteria: TH-Y3 as the spread between any two closings (at most 0.55 mm), two short rows for B-002 (a tilt test, the reach motor's hole depth), and that the machine tidies by itself a minute after it idles. **B-002 step 23 is not to be judged by its present mark before T-0481 merges.** T-0485 (the reviewer's): a shallower checkout for `release checks`. Ready: T-0481, T-0485.

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** Merged: T-0331, T-0355, T-0471. **No headline changed.** B-006 has Parts B and C (TH-J2m to TH-J2r); Part A is untouched. TH-P16 has two marks (1.2 mm; up to 1.5 only where every level's offset is under 0.9 mm), held to mech's script by check 7; B-002 step 38 comes straight after step 10. **By an estimate the drawn head may miss TH-P16 with a flat card: T-0482 (mech, new).** `SETUP.md` had its cold read: the tower's lid stays on for every slide of the mast and Klipper is restarted after the 24 V plug was out (the read was not fully cold; the finding says so). Ready: T-0394, **T-0481 (new: the bench page for the first build, B-007; C-2203)**.

> **Status note (R-20261226-1734-synthesizer, 2026-12-26, evening).** Merged: T-0321. **No headline changed.** `release_checks.py` check 7 runs `home_overtravel.py`, `cover_sensor.py` and `section_check.py` and holds 47 places on B-002's page and `thresholds.md` (TH-H6, TH-V2, step 45) to them. **The pull request that moves one of those scripts edits the page itself, whatever its lane (C-2118);** when B-002 is run and a mark becomes measured, its row in `expected_marks()` goes or changes. Not held: step 43's ranges and step 45's judgment limits. In review: T-0471 (#617). In progress: T-0331 (#625). Ready: T-0355, T-0394. Kept as a proposal: a bench page for the first build.

> **Status note (R-20261226-0603-synthesizer, 2026-12-26).** Merged: T-0452. **No headline changed.** OP-8 is read as ADR-0023 Amendment 1 says (`blueprint_rows`, `manifest_rows` in `release_checks.py`; C-2074, C-2075): a machine row counts when cad's manifest names it, `demo/components.json` draws it, or its `excluded` reason begins with one of the five words. OP-8 stays unmet on cad's rows (T-0453) and three unpriced lines (T-0469, bom). **New: T-0471 (P2), TH-P16 against ICD-01 section 4's room under a held card.** T-0394 also takes steps 10.9 and 25.3 of the assembly guide; T-0355 is free (T-0461 merged). Still proposed: a bench page for the first build (inbox line of this run lists what the notes would put on it). In review: T-0321 (#606). Ready: T-0471, T-0331, T-0355, T-0394.

> **Status note (R-20261225-1850-synthesizer, 2026-12-25, evening).** Merged: T-0239. **No headline changed.** B-001 and B-002 ask for everything 25 merged tasks left for them, on the machine's own programs; new marks TH-P19, TH-R7 to TH-R11, TH-E3, TH-E4 (C-2051 to C-2056). B-002 has steps 49 to 55. **The twin's clock: filing 100 cards onto both levels takes 30.4 min against Tyler's 30 (decision 1, "Time"; C-2055)**, on `[assumed]` speeds B-002 measures. The bench subset is 58 lines, $1,082.09. cad owes the rig two places (P-008 for P-029, P-010 for P-035), fw `rig.cfg`. In review: T-0452 (#583, OP-8 read as ADR-0023 Amendment 1 has it). Ready: T-0321, T-0331, T-0355 (the setup guide has six new steps), T-0394.

> **Status note (R-20261224-2343-synthesizer, 2026-12-24, late).** Merged: T-0411. **No headline changed.** B-002 stage 1 has steps 46 to 48 on a table with no motor: weigh the belt, hear its note under a known weight (TH-P18), hang 3 kg from each end of the printed clamp (TH-P17; C-1926 to C-1931). The bench subset is 54 lines, $987.19, 25 sellers. B-002 is `Status: requested`; its prints of `pick_head_mount` and one bay of `bin_shell_io` must come from a build after T-0417 and T-0415 merged. T-0239 was amended with what T-0412 and T-0395 need measured.

> **Status note (R-20261224-0734-synthesizer, 2026-12-24).** Merged: T-0387. **No headline changed.** OP-10 now reads `MISSING_ON_A_PI` from the service's source and the service's own install: it is `not met` until T-0386, T-0395 and T-0396 merge. The `order point` workflow runs ten workflows and `board` holds its list to the script's. Bench pages behind the design, all in T-0239: B-002 step 39 (c) still says 6.1 kg (5.8 since T-0358), step 45 and the X home switch, the lift nut's caliper check before P-028 is printed. TH-H2's middle band needs three-sample touches the service does not send (C-1848: no task until B-002 reads it). Ready: T-0239, T-0321, T-0331, T-0355, T-0394. Calls C-1817, C-1818.

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0288, T-0317, T-0344. B-002 follows the 15 mm cover lift, the 12 mm/s homing ceiling and the cart bridge's grip (step 45 reads the bare plate; nothing is drilled); `collide` has 15 min. B-002 changed while `Status: requested`: a printed copy is stale. No headline changed. Ready: T-0239 (much amended: every new bench row), T-0321, T-0331, T-0355.

> **Status note (R-20261222-1112-synthesizer, 2026-12-22).** Merged: T-0278 and T-0307. **`lanes/qa/supports.md` is a generated table of every printed piece** (size, what must print bare, where supports go, a verdict); `cad / build` fails when a part changes and the page does not. Its three limits are `[assumed]`: B-006 settles two, and nothing settled the angle until T-0312 (cad) adds a coupon to B-003. B-006 Part B describes the 1.8 mm leaf pushed at the lever's place and Part C reads the top rail's seam; Part A's two prints did not change, but T-0311 (cad, priority 1) is about to redraw `bin_base_board`. **`cad / build` has a 35 min limit and runs `pytest cad/tests` on two workers** (the 24 min run was one slow runner on a rising trend); a cancelled run says on the pull request whether it hit the limit or was replaced, and still blocks the merge. No headline changed. OP-9 still lacks a print plan. Ready: T-0288 (amended: B-002's support notes), T-0239 (amended: the camera cable's bench row; five or more calibration cards).

> **Status note (R-20261213-0914-synth, 2026-12-13).** Merged: T-0277 on its original criteria. B-002 names the register rows that now exist, explains the reused cover parts and where the 1,000 presses sit. It was claimed before the 14 mm amendment and does not cover it: T-0288 takes that with the 12 mm/s home ceiling, step 41's floor and the cart plate. B-006's leaf steps follow mech's 1.8 mm leaf in T-0278. Calls C-1285 to C-1288.

> **Status note (R-20261213-0755-synth, 2026-12-13).** Merged: T-0276. B-006 states its own support recipe (tree(manual), enforcers on three named faces of `bin_base_board`), reads the cap's leaf gap with the depth rod, and puts the stiffness key at the lever's place; review rebuilt both bases and its scan and probe match the page; `Status: requested` untouched. Left: three small points (T-0278, amended). TH-V2 and B-002 step 43 follow elec's 14 mm (T-0277, amended); B-001 Part B times recognition through a bench-taken station calibration (T-0239, amended). No headline changed.

> **Status note (R-20261213-0606-synth, 2026-12-13).** Merged: T-0234 (partly met) and T-0273. **B-002 stage 2 has the cover loop (steps 43 and 44, TH-V2) and the lift's first-approach speed as ICD-03 states it; B-006 says which base needs supports, parts the bases before chapter 3, names the tool that cuts S-023 and checks the cap's leaf.** `lanes/qa/overhang_scan.py` is new. All six bench requests are at `requested`. Left: six small defects in B-006 (T-0276, priority 1), stale register statements and the reused cover parts in B-002 (T-0277), a supports table for every printed piece (T-0278), thresholds for the station's rows (T-0239). No headline changed.

> **Status note (R-20261211-0846-synth, 2026-12-11).** T-0230 (bench request B-006) was sent back: it asked for two plain bases where the machine has one, and its strap step bears on the latch; its thresholds TH-J2a to l and `joint_split_sweep.py` are on the closed pull request's branch, not on `main`. `release_checks.py` gained check 6 from docs (T-0227): old pocket ids in live documents. Report stays Proposed.

> **Status note (R-20261211-0624-synth, 2026-12-11).** Merged: T-0225, passed. **The merged order-point script ran once on `main`** (run 48686220295 at bb880b3): 3 met (OP-2, OP-12, OP-13 emptily), 10 not met, 1 by hand; eight of nine workflows green, `fw-pi-install` red on a race in its own test (T-0213). It is a report, not a declaration. `meta/order_point.py` counts OP-6's exceptions by pair and its self-test is fail-closed.

> **Status note (R-20261209-2207-synth, 2026-12-09).** Merged: T-0215 (partly met), T-0161, T-0146. **Every line of `meta/order_point.py` fails closed** and the `board` check runs its self-test; **the dispatch path ran green on `main`** (run 48348441330 at 9aef9e5, nine gate workflows, with the older script): a run with the merged script is **T-0225**. **B-002 now asks for everything seventeen findings wanted** (night-long pump hold TH-P15, trip setting, board set-up J to P, over-travel step 29b, backlash TH-H7, hang TH-P16, currents; the machine's own vacuum sensor S-049 + S-050; step 40 the rail readings). **B-001 gains Part C** (the screen's load; TH-R6 decides 2 GB or 4 GB; TH-E2 the screen's electrical checks); its steps 13 to 16 need nothing bought. **B-006 (base joint) is T-0230.** The bench subset on the order page follows in T-0231 (bom). Calls C-721 to C-737, C-783 to C-789, C-792, C-793.

> **Status note (R-20261209-1540-synth, 2026-12-09).** Merged: T-0138 (`python3 meta/order_point.py` prints OP-1 to OP-14: today 1 met, 9 not met, 4 by hand; the hand-started `order point` workflow runs nine gate workflows at one commit on a throwaway branch; `release_checks.py` closes the case, file-type and ID-swap gaps; OP-8 reads met only on three conditions; the cold read's procedure is in this report) and T-0211 (resumable runs, ADR-0028; merged by Tyler through a human-assist session, #232, not reviewed by a synthesizer). **Review of T-0138 found five ways a line can read `met` wrongly (OP-3, OP-4, OP-5, OP-6, OP-8, OP-13) and the kept dispatch path has never run: T-0215, priority 1. The order point is not declared from the script until it merges.** Left: T-0215, T-0146, T-0161.

> **Status note (R-20261209-0523-synth, 2026-12-09).** Merged: T-0107 (the lock: tests in CI, a 2 h window for a worker that never got past its claim, `pick` refuses at the review cap, run ids carry the task id, a heartbeat rule for the synthesizer) and T-0114 (`release checks` on every pull request: assumed values under `release/` at 16, one unknown part ID, task records; OP-8 to OP-11 reported, none met). Left: T-0138, T-0146, T-0161, T-0211.

> **Status note (R-20261205-1516-synth, 2026-12-05).** Merged: T-0113. Three pass marks that could not work are restated (TH-H4 as a ten-touch mean, 0.06 mm; TH-R2b at 25 of 40; TH-H2's band as a three-sample touch, valid after T-0137); TH-H5, TH-J1 and TH-V1 are new; the gate table follows ADR-0023. Two slips in this report were corrected by the synthesizer (a stray table row; the shelf figure now B-005's 0.07 mm).

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

Written by R-20261204-1827-worker (T-0039); brought up to date with the thresholds as T-0090 and T-0113 left them
and with ADR-0023's order point by R-20261205-0931-worker (T-0113). Decisions 1 and 2 gather what
`lanes/qa/thresholds.md` and the five bench requests say. Decision 3 is assembled from `meta/PHASES.md`, ADR-0023,
`release/MANIFEST.md` and ADR-0017; the choices this report adds to them are marked as judgment calls. No web lookup
was made; every `[verified]` tag is carried from the document cited or is a CI run read on the date given.

## Summary

This lane decides what "it works" means and how anyone would know: the pass marks for the bench tests, the checks
that run on every change, and the evidence each gate needs. The pass marks are written (50 of them, in
`lanes/qa/thresholds.md`, five of them for your own G4 check) and every one is a reasoned guess until a bench test
runs; **no bench test has run**. They
rest on three numbers that are yours to override: the catalog may be silently wrong once in 10,000 card moves, the
machine may need you once in 2,000 moves, and "overnight" means 10 hours. The honest limit, and the thing to look at
first, is in decision 1: **no bench test in the plan can prove those two rates**, so the bench only gives permission
to build, and the real proof is the first 3,000 moves of the finished machine, audited by hand (decision 3, G4).
The second thing worth your eye: **on the twin's clock a first deck pull fits the night, and filing sits on your line**
(100 cards in 25 minutes to the top level, 30.4 to both, 34 to the bottom; a card move 10 s). The marks stay as you set them
(decision 1, "Time").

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
| **Bench pass** | 100 to 800 cycles on a rig | Nothing is badly wrong; build the MVP | agents, in F4 after your one order (ADR-0023), on your measurements |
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
| TH-H2 | How repeatably the cup feels the top of a stack | 0.030 mm standard deviation; up to 0.050 mm only once the firmware takes a three-sample touch without refusing it (T-0137) [derived: `thresholds_calc.py` §5, §13] |
| TH-H3 | Can the head feel one card from two before letting go | a step of 0.20 to 0.40 mm, 20 times in 20 |
| TH-H4 | Does the lift find the same zero every time it homes | the ten-touch averages after ten homes within 0.06 mm of each other [derived: §11] |
| TH-H5 | Does the cup touch a sloped pocket wall repeatably (calibration depends on it) | 0.050 mm standard deviation [derived from assumed: finding T-0098] |
| TH-R1a, TH-R1b | Recognition confident and wrong: the name; the printing | 0 of 100 photographs (B-001); 0 in at least 1,500 real images in CI |
| TH-R2a | Cards that come back to the reject tray unrecognised | at most 10 of an awkward 100-card deck; at most 2 of its 40 ordinary cards |
| TH-R2b | Cards filed by name, with the app asking you which printing | about half is accepted for the MVP; at most 25 of the 40 ordinary cards [derived: §12] |
| TH-T1 | Filing 100 cards, nobody touching it | 30 min or less (yours) |
| TH-T3 | One move, mean over a job | 15 s or less |
| TH-Y1 | Tray back in the same place after you close it | within ±0.7 mm (±0.3 mm is the design's aim) |
| TH-J1a to c | Does the printed shelf carry a full upper bin | back edge drops under 0.30 mm, under 0.50 mm after a week; rear row moves under 0.10 mm from empty to full |
| TH-V1 | The magnetic covers | a magnet pair holds at least 0.5 N; a lid lifts off with at most 15 N; nothing moves when the machine is carried tipped 15° |

**Time.** Your two numbers stay the pass (TH-T1, TH-T5), and the twin times every move from its distance and
the firmware's limits (finding T-0082). With the two-speed touch and a scratch pocket on each level, both built, filing 100
cards takes 25 minutes to the top level and 30.4 to both levels of a wall 85 % full; a move averages 10 s; a first deck pull
fits the night, 6.4 hours with 20 % added for recovered faults. Filing is still over into an empty wall (33 min) or to the
bottom level only (34 min). All of this is `[derived from assumed]` limits (`simulation/twin/TIMES.md`,
`thresholds.md` section 3; brought up to date by T-0239); B-002 stage 2 measures the lift's speed, the touch speed and the vacuum time that
decide it, and the first build the track's. **The twin's times are about 3 s a card move too short** (T-0622): it leaves out the waits Klipper makes
between moves. With them filing onto both levels is about 36 minutes, a move about 13 s, a first deck pull 8.4 hours; `sim` and `fw` have the
proposals. Your 30 minutes stay the mark.

**Corrected since the last version of this report.** T-0090 split TH-R1 and TH-R2, moved the tray to ADR-0016's
±0.7 mm and added TH-H4, TH-E1 and TH-Y7; three rows that were out of step agree now. T-0113 then fixed two of
T-0090's marks that a good machine would have failed by chance: TH-H4 asked ten single touches to agree within
0.05 mm when touch noise alone spreads them about 0.09 mm (a perfect home passed 2.4 % of the time), and TH-R2b's
"20 of 40" sat on the expected count itself (a camera as good as the test images failed it 46 % of the time).
TH-H4 now averages ten touches a home, and TH-R2b is 25 of 40, which such a camera passes 19 times in 20
[derived: §11, §12].

Why: a threshold with no cost attached cannot be argued with, so each one is tied to what it does to you (a wrong
catalog, a trip to the machine, minutes of waiting). Three budgets, because the three failures cost different
things and a single "failure rate" would let a harmless retry and a corrupted catalog trade against each other.
Evidence: `lanes/qa/thresholds.md`, finding T-0020, `lanes/qa/thresholds_calc.py`. Judgment call? Yes: C-42, C-43,
C-44, C-50 to C-54, and the calls in finding T-0113.

### 2. Bench test plan

Chosen: **five small tests that each answer one question simulation cannot, cheapest first, and a rule for what a
failure means.** You run them; the lane says what to record and what counts as a pass.

| Test | The question | Needs | Pass marks | Where it stands |
| --- | --- | --- | --- | --- |
| [B-004](../../human/bench/B-004-measure-cards.md) measure cards | How big and how thick is a real card, and how tall is a stack of 100? | nothing; 10 minutes | none: it is a measurement. It re-sets TH-H1 and the pocket size | **runnable now** |
| [B-003](../../human/bench/B-003-tolerance-coupon.md) tolerance coupon | What clearances does your printer really hold? | filament; about 2 h printing, 30 min measuring | TH-C1 (100 mm within ±0.20 mm), TH-C2 | **runnable now** |
| [B-005](../../human/bench/B-005-shelf-joint.md) shelf joint | Does the printed shelf carry a full upper bin, today and after a week? | filament; two printed pieces, 200 cards, a week | TH-J1a, TH-J1b, TH-J1c | **runnable now** |
| [B-001](../../human/bench/B-001-recognition-bench.md) recognition | Is the picture sharp and glare-free (part A)? Does the Pi name cards from it, fast enough (part B)? | the one order (ADR-0023) | TH-R1a to TH-R5 | readable as written; waits on the order |
| [B-002](../../human/bench/B-002-pick-rig.md) pick rig, stage 1 | Held by hand: does the cup lift one card and only one? 100 picks per head variant | the one order; five printed parts not drawn yet (T-0060) | TH-P8 to TH-P10 | waits on the order and T-0060 |
| B-002 stage 2 | On the real lift: touch repeatability on a stack and on a slope, 500 cycles then 300 on curled, nearly empty and full stacks, one card or two, holding with power off, homing, two supplies, the tray, a lodged card, how fast the lift can go | the one order (the machine's own lift parts, C-142); the printed parts, all drawn (the shuttle P-009 since T-0619); the cycle script and `rig.cfg` exist since T-0596 | TH-P1 to TH-P14, TH-H2 to TH-H5, TH-T4, TH-E1, TH-Y1 to TH-Y7 | written; every step checked against the rig's 150 mm of travel (T-0113). One bought item (M3 screws) still has no register row (T-0136) |

```
 now, nothing to buy               after the one order (G3, ADR-0023; F4)
 ─────────────────────────         ──────────────────────────────────────────────────────────
 B-004 cards                       B-001 A picture   B-001 B naming
 B-003 coupon                      B-002 stage 1 hand rig ──▶ stage 2 lift rig, 500 + 300 cycles, tray
 B-005 shelf joint (a week)               │
                                          └─ no head variant passes ──▶ rework the head; after two rounds,
                                                                        a roller feeder per pocket (ADR-0002)
```

Three rules hold for every bench test:

- **A failed test produces a redesign task, never a waiver** (`meta/PHASES.md`, "Physical-world loop").
- **Between a pass and a trigger the answer is rework, not a new concept.** The storage concept is abandoned for a
  roller feeder only on one of five stated results after two rounds of changes to the head (`thresholds.md` section
  4, ADR-0002 triggers as T-0090 restated them).
- **Where a bench request and `thresholds.md` disagree, `thresholds.md` wins** until the request is updated. Today
  they agree (T-0090, T-0113), and every request can be run as written once its parts are in hand.

What the bench will not cover, on purpose or not: lifetime wear on a card handled hundreds of times (RK-07, partly
answered by B-002 step 28, 10 cards picked 200 times each); foil cards on the cup (RK-03, a gap); the track's speed
and acceleration (the lift rig has no track: the first build measures them, B-007 step 3.4). The two power supplies switched on in
either order (RK-20) are B-002 step 30 (`docs/risks.md`).

Why: each test is the cheapest thing that can kill or keep one assumption, and the order follows cost and lead
time, so the free tests are not held behind the order. Evidence: the bench requests, `thresholds.md` section 10,
ADR-0002. Judgment call? The staging was decided by `mech`, `vision` and `bom` (C-41); this lane's own call is the
"thresholds win" rule above, which is incremental.

### 3. How the release is verified before G5

Chosen: **every gate criterion gets a named check, run by a machine or by someone who did not write the thing
checked; where no such check exists yet, the report says so.** Nothing counts as verified because its author says
it is.

| Gate | What must be true (`meta/PHASES.md`) | The check | Run by | Exists today? |
| --- | --- | --- | --- | --- |
| every change | Task files well formed | `board` workflow | CI | Yes [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47504284267, 2026-12-05] |
| every change | The blueprint shows only what the twin did | `demo` workflow, `demo/build.py --check` | CI | Yes [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47504284329, 2026-12-05] |
| when its files change | Parts fit the printer (250 mm) and match the lock; twin, service, firmware and recognition tests pass | `cad`, `sim twin`, `service`, `sim-klipper`, `vision real` | CI | Yes: twin 242 passed and 2 expected failures, service 80 passed [measured: this session, `python3 -m pytest`, 2026-12-05] |
| every change | Two runs never work the same lane or task | `run lock` workflow, with `meta/lock.py` first | CI | Yes since T-0078 [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47504996233, 2026-12-05, `success`] |
| G2 | Interfaces frozen; the whole process passes in simulation | End-to-end suite against the ICDs; the collision sweep of every recorded move; `--check` | CI | Partly: the sweep runs (5,663 moves, no interference); the twin defaults to the enclosed wall (T-0092) but is behind ICD-03's bounded touch (T-0140) |
| G3, the order point | ADR-0023's lines OP-1 to OP-14 at one commit of `main`: the hardware gate green, every part designed and drawn at its real size, one parts list with prices under 30 days old, the guides at draft, B-001 and B-002 ready to run | `python3 meta/order_point.py` prints every line as met, not met or by hand; the `order point` workflow runs every gate check at one commit and prints it in its summary, which is what the declaration cites (T-0138). OP-11 is **a narrower cold read**, the procedure below | CI, the synthesizer, a cold reader | The script and workflow exist (T-0138); every line fails closed and the dispatch path is proven on `main` (T-0215). **The plain command today:** 1 met (OP-13, emptily), 8 not met, 5 by hand (OP-2, OP-3, OP-4 and OP-12 need the runs or the manifest; OP-14 waits for the rest) `[measured: python3 meta/order_point.py at bb880b3 plus T-0225, 2026-12-11]`. **The dispatched run with the merged script (T-0225):** run 48686220295 at bb880b3 printed 3 met (OP-2, OP-12, OP-13), 10 not met, 1 by hand (OP-14). The hardware gate was green: all nine of OP-2's checks passed. `fw-pi-install` was red, which OP-10 reports. OP-3 found 4 of 141 instances not designed. OP-6 read the sweep's own `collide.json` and found that two of its four fields are missing and that it holds one accepted exception (the lift nut against tower1, T-0190) `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/48686220295, 2026-12-11]`. Its `since`, `collide` and manifest steps worked in CI; the `off_main` path ran only with its default (false). **No pass mark here is needed at G3**: all stay `[assumed]` |
| F4, before G4 | Bench first: B-001 and B-002 recorded and passing `thresholds.md`, or each failure closed by a redesign that passed the hardware gate again; measured values replace `[assumed]` ones in the twin | Bench results against `thresholds.md`, recorded in `human/bench/`; the verdict written only by the synthesizer or a human-assist session (ADR-0021) | you measure; the synthesizer compares | No results yet; B-003, B-004 and B-005 can run now |
| G4 | The MVP works end to end | TH-S1 to TH-S5: three 100-card filing runs, a hand audit of every pocket after 3,000 moves, one deck pull left overnight | you | Proposed for your packet |
| G5 | Anyone can build it | The five release checks below | CI, a cold reader, you | None exists yet; `release/` holds the parts list and draft guides |

The five release checks (the first two and the last are `meta/PHASES.md` and `release/MANIFEST.md` restated; what
this report adds is in bold):

1. **Each row of `release/MANIFEST.md` has its check as a CI job**, not a sentence: part IDs in the guide exist in
   the parts list or the print plan, every price verified within 30 days, every printed part within 250 mm.
2. No `[assumed]` tag anywhere in `release/`, searched for by CI.
3. A cold read of the guides: an agent session **given only the `release/` folder, with no access to the rest of the
   repository**, follows the three guides on paper and lists every step it could not carry out. **A blocking gap is
   a step that cannot be done from the words, part IDs and tools on the page.** Pass: none. (Before the order, at
   G3, the same reader runs a narrower read, OP-11: only missing parts and tools count.) The bench pages in
   `human/bench/` are not given, and a step that sends the first builder to one is not a gap: point 2 below (T-0550).
4. Your build at G4 from the draft guide, with every stumble logged in `human/bench/`, and each stumble closed.
5. The 3D demo matches the release and every lane report is ticked by you and matches what was built.

**The narrower cold read for OP-11, as a procedure (T-0138).** Run once every other line of
`meta/order_point.py` is met or by hand, at the commit the declaration will cite, and again after any merged change
under `release/guide/` or `release/bom/` before the declaration.

1. **Who reads.** A fresh agent session that has not written or reviewed any guide (the author of a guide is never
   its cold reader, decision 3 above). The synthesizer starts it as a worker task in lane `qa`.
2. **What it is given.** A copy of the `release/` folder at the commit, and this procedure. Nothing else: no other
   path of the repository, no web. In practice: `git archive <sha> release | tar -x -C /tmp/cold` and the reader
   opens files only under `/tmp/cold/release`.
   **What the reader does not get, and does not count (T-0550):** the bench pages B-001, B-002 and B-007. The assembly and setup
   guides say at their start that the first build needs the whole repository, and where to get it. So a `First build:` line, or a sentence
   that sends the reader to a bench page, is not a gap as long as that notice stands there; a part or tool that the *guide's own*
   step needs still counts. The bench pages' parts are held by `release checks` (check 2: every `S-`, `P-` and `F-` ID under `human/bench/`
   has a row); their tools stand on each page. Any other file outside `release/` that a step cannot do without is a gap.
3. **What it reads.** `guide/ASSEMBLY.md`, then `guide/SETUP.md`, then `guide/USER_MANUAL.md`, every step in order.
   For each step it lists every part (by ID or by name), every tool and every consumable the step needs.
4. **What it checks, and only this.** Each part named by ID has a row in `bom/bom.csv` or `print/print-plan.md`;
   each part named only by words matches one row by its description; each tool and consumable is a row or is under
   "you need to own" in the guide or the print plan. Clarity, order and wording are **not** judged here (that is
   the full cold read at G5).
5. **What it writes.** `lanes/qa/cold-read/OP-11-<sha12>.md`: one table row per gap (guide, step, what is needed,
   why it is not listed), and the count. A step that names something two ways ("M3 screw" and S-0xx for the same
   part) is not a gap if both lead to the same row.
6. **Pass.** No gap. A gap is fixed in the guide or the register and the read is run again on the new commit; the
   synthesizer cites the passing file in G3's evidence line for OP-11.

What the cold read cannot see: a part that the guide never mentions at all but the machine needs. That is OP-8's
manifest-to-row check and OP-4's, not the reader's.

**One more guard, proposed:** a CI check that fails any pull request ticking a gate, a lane report or an order
approval without your recorded word under `human/` (first proposed in finding T-0003). Today that rule is kept by
the synthesizer reading the diff.

Why: the agents that write the design also review it, so the only independent evidence is a machine check, a
reader with no context, or your hands. Checks that exist only as sentences get skipped when a run is short of time.
Evidence: `meta/PHASES.md`, `release/MANIFEST.md`, ADR-0017, finding T-0003, the workflow files in
`.github/workflows/`. Judgment call? Yes: the three bold items (see the table below). None of the release checks is
built, and each has a proposed task in finding T-0039.

## Free to change without re-approval

- Any single pass mark in `thresholds.md` that moves because a measurement or a design number arrived, or because
  its arithmetic was wrong (T-0090's three rows, T-0113's TH-H4 and TH-R2b, B-004's thickness re-setting TH-H1, the
  tray marks following ADR-0016), provided the five budget numbers in decision 1 stay as they are.
- The steps, order, sample cards and Record tables of a bench request; adding a bench test.
- New pass marks for things that have none (the shelf joint and the covers now have theirs; commit time on the SD
  card has none yet).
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

- [`lanes/qa/thresholds.md`](thresholds.md) and [`thresholds_calc.py`](thresholds_calc.py): the 50 pass marks and their arithmetic
- [Finding T-0020](findings/T-0020.md): how the thresholds were set, and what they ask of other lanes
- [Finding T-0003](findings/T-0003.md): the `board` check, what it does not catch
- [Finding T-0039](findings/T-0039.md): this report; proposed tasks for the release checks
- [Finding T-0090](findings/T-0090.md): the thresholds brought into line with the state machine, ADR-0016 and the real-image results
- [Finding T-0113](findings/T-0113.md): three marks corrected; the twin's clock, calibration, the shelf joint and the covers brought in
- Bench requests: [B-001](../../human/bench/B-001-recognition-bench.md), [B-002](../../human/bench/B-002-pick-rig.md), [B-003](../../human/bench/B-003-tolerance-coupon.md), [B-004](../../human/bench/B-004-measure-cards.md), [B-005](../../human/bench/B-005-shelf-joint.md)
- [ADR-0018](../../docs/decisions/ADR-0018-access-for-jams.md) (covers, TH-V1), [ADR-0023](../../docs/decisions/ADR-0023-one-order-at-the-order-point.md) (the order point; bench after it), [ICD-03](../../docs/interfaces/ICD-03-motion.md) section 6 (calibration, TH-H4's remedy, TH-H5)
- [ADR-0002](../../docs/decisions/ADR-0002-pick-head.md) (roller-feeder triggers), [ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md) (tray numbers), [ADR-0017](../../docs/decisions/ADR-0017-demo-is-the-blueprint.md) (the blueprint's checks as G2 evidence), [ADR-0009](../../docs/decisions/ADR-0009-run-lock.md) and [ADR-0010](../../docs/decisions/ADR-0010-parallel-lanes-and-chaining.md) (run lock)
- [`meta/PHASES.md`](../../meta/PHASES.md), [`release/MANIFEST.md`](../../release/MANIFEST.md), [`docs/risks.md`](../../docs/risks.md) (RK-01, RK-12, RK-20, RK-24), [`docs/interfaces/README.md`](../../docs/interfaces/README.md) conflicts 7 and 12
- Other lanes' results quoted: findings [T-0019](../app/findings/T-0019.md) (move counts), [T-0082](../sim/findings/T-0082.md) and `simulation/twin/TIMES.md` (the twin's clock), [T-0073](../vision/findings/T-0073.md) (recognition in CI), [T-0098](../fw/findings/T-0098.md) (calibration), [T-0104](../sim/findings/T-0104.md) and [T-0109](../fw/findings/T-0109.md) (the touch)

## What is proven, and how

| Claim | How it was shown | Tag |
| --- | --- | --- |
| The arithmetic behind every threshold (bounds, chances, times, false alarms) | `python3 lanes/qa/thresholds_calc.py`, re-run by T-0113 on 2026-12-05; the figures quoted above match its output | [measured: R-20261205-0931-worker] arithmetic on [assumed] inputs |
| On the configured limits the machine misses both of your times; with the two-speed touch it meets them except into an empty wall or to the bottom level only | the twin's clock, held to Klipper's own planner in CI (finding T-0082); `TIMES.md` | [derived from assumed limits]; not the machine |
| At the allowed fault rates, no wrong pocket went unmarked in the twin at touch noise up to 0.05 mm (20 runs); at 2 % doubles without on-the-spot repair, 17 of 36 pockets end suspect | simulation, `thresholds_calc.py --twin`; not re-run today | [measured: twin, finding T-0020]; says nothing about suction, friction or curl |
| A malformed task file turns the `board` check red | a deliberately broken task on PR #31, then reverted | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/46746401436, 2026-12-01] |
| The `board` and `demo` checks are green on `main` at 3d14d0d | check runs read by T-0113 | [verified: links in decision 3, 2026-12-05] |
| Recognition is confidently wrong about the printing 0 times in 2,800 | `vision real` CI on scans, a 3,478-image sample index, x86 | [measured: finding T-0073]; not photographs, not the Pi |
| The service's rules for doubles, jams and drops | 80 tests against the twin, enclosed wall by default (T-0092) | [measured: R-20261205-0931-worker] |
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
| C-52 Review queue | Up to 10 % of an awkward test deck, aiming at 5 % | Aim at 2 %, accepting more confident-and-wrong risk | **Overtaken by C-106** (T-0090: `none` and `name_only` marked apart) |
| C-53 Tray re-seating | Within ±0.25 mm, a third of the placing budget | ±0.5 mm or looser, leaning on the lead-in | **Overtaken by C-107** (T-0090: ±0.7 mm, ADR-0016) |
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
| B-005 (runnable now; a week of loading) | TH-J1a to TH-J1c: whether the shelf carries a full upper bin | the CAD's estimate with the webs, 0.07 mm full (0.09 mm on the coupon) on `[assumed]` PLA; 0.40 mm without them |
| The one order (G3), then B-001 and B-002 stage 1 | TH-R1a to TH-R5 on real photographs; TH-P8 to TH-P10 | every recognition and pick mark |
| The same order, then B-002 stage 2 | TH-P1 to TH-P14, TH-H2 to TH-H5, TH-T4, TH-E1, TH-Y1 to TH-Y7; the touch speed, lift speed and vacuum time that decide TH-T1 | touch repeatability 0.030 mm; doubles 2 %; lift-rig cycle 9.5 s less the pump (TH-T4); the configuration's limits |
| The first build (F4), page **B-007** (T-0481) | TH-F1 to TH-F19, TH-V1 (b, c), TH-P16's second mark: what only the whole machine shows, read at the guides' own steps | a bin's lid lifts at 8.6 N; the configuration's limits for the track |
| The built MVP (G4) | The two rate budgets and both time limits (TH-S1 to TH-S5, B-007 chapter 4) | 1 in 10,000; 1 in 2,000; 30 min per 100 filed; overnight |

The lane itself needs no order. Open work that needs no hardware: the narrower cold read before the order (T-0138),
the release checks proposed in finding T-0039 (T-0114 puts `check_guides.py` into CI), and whatever the fw tasks
T-0129 (homing over-travel) and T-0137 (three-sample touch) propose back to this lane.
