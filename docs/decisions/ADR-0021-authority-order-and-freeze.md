# ADR-0021: Which document wins, where the blueprint stands, and what the G2 freeze covers

Status: Accepted by the synthesizer (R-20261205-0156-synth, 2026-12-05) as an incremental decision; Tyler can override it (calls C-133 to C-135 in `human/REVIEW.md`)
Lanes affected: all
Tier: **incremental** for the synthesizer to accept. It writes down decision 2 of `lanes/sys/RECORD.md` (calls J-2
and J-3, already in that report) and reconciles it with ADR-0017. Nothing Tyler would see, pay for or build changes.
Changing the order itself would need his re-review (`lanes/sys/RECORD.md`, "Would need re-approval").

Run: R-20261205-0133-worker (T-0096).

## Context

- Twelve lanes work at once and start every session cold. When two files disagree, a session needs one rule to know
  which to follow and who fixes the other. `meta/PROTOCOL.md` says only "the ICD wins; if there is no ICD, raise it
  to `sys`". The fuller order lives in a lane report (sys decision 2), which no other lane is told to read.
- ADR-0017 (Tyler) makes the demo the **blueprint**: "the direction and outcome for every lane"; `CLAUDE.md` says
  what a lane designs "must fit it, or change it on purpose". The sys report left the twin and the demo out of the
  order on purpose ("a number in the twin that differs from its ICD is a defect"). Read side by side, the two can
  look like rival authorities. They are not, but nothing says so.
- Positions of the same part are stated in two files: `cad/assembly.py` (its output `assembly.json`, T-0079) and
  `demo/components.json` (T-0103), which disagree by up to 22 mm on seven parts `[measured: lanes/demo/RECORD.md, status note]`.
- `meta/PHASES.md` freezes every ICD at G2 without saying what "frozen" covers. Read strictly, every bench result in
  F3 would need an ADR.
- Two reports disagree on whether the motion collision sweep (T-0081, lane `demo`) is part of the G2 gate: the qa
  report's G2 row names it; the sim report's gate list names `demo`'s replay check and `cad`'s static check only.

## Options

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **A. Fixed order of documents; the blueprint rules on direction and completeness, never on values (chosen)** | One rule for every disagreement; each number has one source and one owner; matches what CI already does (the twin's tests read the ICDs and fail when they differ) | The blueprint can show a value an ICD has since changed; someone must notice. CI catches it only where a test reads both | This page and two lines in `meta/PROTOCOL.md` |
| B. The blueprint (and the twin behind it) as the top authority for numbers, since CI checks it | One place to look | The twin and the demo are built *from* the ICDs and `cad/`; making the copy outrank the source means a typo in `params.py` silently becomes the design. ADR-0017 itself says a part's position is stated once, in `cad/` | Re-pointing every CI test that reads an ICD |
| C. No order: each disagreement settled case by case by `sys` | No rule to get wrong | Every disagreement waits for a `sys` run; lanes cannot proceed on their own (against ADR-0014) | Ongoing |
| D. Freeze every number at G2; each later change by ADR | Nothing moves silently | An ADR for each bench result in F3, roughly one per row of `lanes/qa/thresholds.md` | Paper only, but a lot of it |

## Decision

**1. Order of authority, highest first.**

1. **Tyler's recorded decisions**: `docs/REQUIREMENTS.md`, the G0 decisions in `human/GATES.md`, his overrides in
   `human/REVIEW.md`, and any ADR whose `Status:` line records his acceptance (today 0001, 0009, 0010, 0014, 0015
   as direction, 0017, 0022, 0024).
2. **A bench measurement** recorded in `human/bench/` with status `measured` or `results in` (for its numbers; only
   `passed` or `failed` says whether a design meets its mark). A measured value replaces the `[assumed]` one in every
   document, landing first in the twin (`docs/interfaces/README.md`, "Rules for editing").
3. **The ICD** for that boundary. Between lanes, the ICD wins over any ADR, finding, report, drawing, config or test.
4. **The newest ADR of the lane that owns the subject** (ADR-0016 over ADR-0003 on level pitch). An ADR by a lane
   that does not own the subject is a proposal to the owner.
5. **Everything else** explains and does not rule: lane reports, findings, `docs/ARCHITECTURE.md`, guides.

Within one rank the newer document wins. Where no ICD covers a subject and two lanes' ADRs disagree, `sys` settles
it in an ADR.

**2. Copies are not authorities.** The twin (`simulation/twin/params.py`), the firmware config
(`simulation/klipper/config/`), cad's parts and manifest, the service's constants and the demo all **carry** values
from the ranks above. A copy that differs from its source is a defect, fixed by the owner of the number in the same
change, whichever side is wrong. A copy can still be **evidence** that its source is wrong: when a drawing or a
simulation shows that an ICD number cannot be built (the drawn shell is 247 mm deep where ICD-01 said 244), the
lane that found it records the conflict in `docs/interfaces/README.md` and may carry a strict expected-failure test
naming it, and the ICD still wins until its owner changes it.

**3. Where the blueprint stands (ADR-0017).** The blueprint is the authority for **direction and completeness**:
which parts the machine has and how they are arranged, the order of the steps in the process, which lane owns each
shared number, and how settled each part is (*concept*, *designed*, *proven*). A lane that decides something the
blueprint does not show has not finished until the blueprint shows it, and until it does, other lanes may keep
working to what the blueprint shows. The blueprint is **not** an authority for any value: every number, size and
position it shows is a copy (rule 2) from an ICD, from `cad/`, or from the twin, and where it differs from its
source the blueprint is what gets fixed. It is also not evidence for contact physics (ADR-0017 decision 4).
In short: the blueprint says **what** the machine is and does; the ICDs and the owning lanes' ADRs say **how much**.

**4. A part's position is stated once: in cad's manifest.** `cad/assembly.py` (its output `assembly.json`) states
the position of every part it lists. `demo/components.json` may state a position only for a part cad's manifest does
not yet list, marked *concept*; where both state one, cad's wins and the demo entry is a defect (T-0110 removes the
duplicates). cad's positions sit inside ICD-01's frames and envelopes; where they contradict ICD-01, ICD-01 wins
and the contradiction becomes a row in `docs/interfaces/README.md`.

**5. What the G2 freeze covers.** All six ICDs move from Draft to **Frozen** together, at one commit, recorded in
each file's `Status:` line. Frozen means these may change only through an ADR by the owning lane that names every
lane affected, with the twin, the demo and every consumer updated in the same pull request so CI stays green:

- **names**: axis letters, pocket ids and numbering, command names, error names, part IDs, field and table names;
- **shapes**: command parameters and what each command leaves, the service API's requests and replies, the
  catalog's tables and columns, the fields of an identification;
- **frames**: both coordinate frames, their datums and the conversion between them;
- **pin tables**: the board's and the Pi's.

Not frozen:

- an `[assumed]` value replaced by a bench measurement: one line in the ICD's change log citing the `B-xxx`, provided
  no frozen item changes and the CI checks that read the ICD stay green (otherwise it is an ADR);
- **tuning values**: speeds, accelerations, run currents, timeouts, retry counts, and the pass marks in
  `lanes/qa/thresholds.md`. The owner changes them with a change-log line;
- values derived from either of the above, which follow their inputs.

**6. The G2 gate includes the motion collision sweep.** G2's exit criterion "end-to-end simulation suite passes
against the draft ICDs" (`meta/PHASES.md`) means the sim report's named checks **and** lane `demo`'s sweep of the
retriever through every replayed move (T-0081, ADR-0017 decision 2.ii), green at one commit. At G2 the sweep may run
on placeholder envelopes for parts not yet drawn; G3's "full-wall clearance sweep" is the same check on CAD v1 of
every part. This is the stricter reading, and the cheaper to reverse: dropping a check from a gate later is one line.

**7. Who writes a bench result's verdict.** Only the synthesizer or a human-assist session sets a bench request's
status to `passed`, `failed` or `measured`, never the worker whose design is tested (`lanes/qa/thresholds.md`
section 9). The rule is now also in `meta/PROTOCOL.md`.

## Consequences

- `meta/PROTOCOL.md` points to this ADR where it says the ICD wins.
- Each ICD's change log becomes the record of every value that moved after the freeze; a value changed without a
  line is a defect the synthesizer reverts.
- `lanes/sim/RECORD.md` decision 3 should list T-0081 among the G2 checks (proposed to `sim`).
- Until T-0110 lands, `demo/components.json` and `cad/assembly.py` disagree on seven parts; rule 4 says which to
  believe meanwhile.
- Revisit if a whole class of disagreement keeps arising between a copy and its source with no CI test reading both:
  the fix is a test, not a change of order.
