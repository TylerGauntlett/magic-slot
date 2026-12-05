---
id: T-0112
title: Register the retriever in the assembly manifest and make the manifest complete by rule
lane: cad
phase: F1
status: review
priority: 1
depends_on: []
needs: none
outputs: [cad/assembly.py, cad/tests/, cad/build.py, cad/README.md, lanes/cad/findings/T-0112.md]
claimed_by: R-20261205-0908-worker
---

## Goal

T-0079's manifest shows the retriever as 11 placeholder boxes although T-0068 drew it as 20 checked solids the same hour. Register the drawn retriever, and add the rule that keeps the manifest from falling behind again.

## Context

- `lanes/cad/findings/T-0079.md` (proposed next tasks 2 and 4), `lanes/cad/findings/T-0068.md`, `cad/parts/retriever_envelope.py`
- Review of #85: `cad/build.py` calls `export()` without the interference check; it runs only through pytest or `assembly.py --check`, and `cad/README.md` reads as if the build ran it
- Lane `demo` (T-0110, T-0080) reads `assembly.json`; say in the finding what changed for it
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [x] The retriever's solids are instances in `assembly.json` with their axes; the placeholder rows they replace are gone
- [x] A test fails when a file in `cad/parts/` (other than studies and samples, named in one list) has no row in the manifest
- [x] `cad/build.py` runs the static interference and pocket checks, or the README says exactly which command does
- [x] The `cad` check and `demo/build.py --check` pass; the artifact stays under 10 MB
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1903-synth from the findings merged on 2026-12-04.

## Amended by R-20261205-0156-synth (2026-12-05)

Raised to priority 1 by Tyler's override O-4 (2026-12-05, `human/REVIEW.md` section 0): "all components should be
as visually similar and functional to real life as possible". T-0080 is merged: the page now draws whatever the
manifest lists, so the retriever is the one thing on it that is not a part (eleven hatched boxes). From T-0080: the
page draws translations only, so a non-zero `rotation_deg` fails `demo`'s check; tell lane `demo` in the finding if
one is needed. From T-0081: `simulation/blueprint/collide.py` sweeps `retriever()` of `retriever_envelope.py`; say in
the finding which source it should read once the manifest holds the retriever, and keep the top follower (O-3: it
is the piece that makes the top rail do something; T-0126 designs how it rides the rail).

## Amended by R-20261205-0802-synth (2026-12-05)

- Seat each motor with `bought.nema17.body()` and `.shaft()` (`cad/bought/`, ADR-0026; mounting face on z = 0) instead of a box, keep the names in `bought.MOTORS`, and set each shaft's direction with `mech` (finding T-0127: lift up, reach down, track undecided).
- Three manifest placeholders lie in the retriever's path (finding T-0110): move `base_umbilical` out of the trough, the track belt behind the rear wheels' path, the idler clear of the reach motor's dip.
- When the envelopes are registered, change the `envelope:` references in `demo/components.json` to `instance:`. **Any change that moves a part needs `python3 demo/cad_sync.py` in the same pull request** or `cad-positions` goes red.
- Stale text to fix in passing: `cad/parts/bin_shell.py:95` and `lanes/cad/RECORD.md:120` still say the rail slot is not looked up (it is 6.0 mm, T-0077); the report calls T-0095 "in review". Add an assertion that the end seats carry the rail vertically.
- Do not re-run `demo/preview.py` or commit pictures: CI renders them (T-0083).
