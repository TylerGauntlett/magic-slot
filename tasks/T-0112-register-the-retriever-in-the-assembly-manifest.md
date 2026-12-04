---
id: T-0112
title: Register the retriever in the assembly manifest and make the manifest complete by rule
lane: cad
phase: F1
status: todo
priority: 2
depends_on: []
needs: none
outputs: [cad/assembly.py, cad/tests/, cad/build.py, cad/README.md, lanes/cad/findings/T-0112.md]
claimed_by:
---

## Goal

T-0079's manifest shows the retriever as 11 placeholder boxes although T-0068 drew it as 20 checked solids the same hour. Register the drawn retriever, and add the rule that keeps the manifest from falling behind again.

## Context

- `lanes/cad/findings/T-0079.md` (proposed next tasks 2 and 4), `lanes/cad/findings/T-0068.md`, `cad/parts/retriever_envelope.py`
- Review of #85: `cad/build.py` calls `export()` without the interference check; it runs only through pytest or `assembly.py --check`, and `cad/README.md` reads as if the build ran it
- Lane `demo` (T-0110, T-0080) reads `assembly.json`; say in the finding what changed for it
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] The retriever's solids are instances in `assembly.json` with their axes; the placeholder rows they replace are gone
- [ ] A test fails when a file in `cad/parts/` (other than studies and samples, named in one list) has no row in the manifest
- [ ] `cad/build.py` runs the static interference and pocket checks, or the README says exactly which command does
- [ ] The `cad` check and `demo/build.py --check` pass; the artifact stays under 10 MB
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1903-synth from the findings merged on 2026-12-04.
