---
id: T-0418
title: Make the lift's home switch one a person can screw on and set
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0301, T-0408]
needs: none
outputs: [cad/parts/beam_root.py, docs/decisions/ADR-0016-bin-module-mechanics.md, docs/interfaces/ICD-01-mechanical.md, lanes/cad/findings/T-0418.md]
claimed_by: R-20261224-1914-worker-T-0418
---

## Goal

The lift's home switch can be fitted, loosened, set and tightened with a tool that exists. As drawn its two screws have their heads toward the beam's edge, 2.0 mm away, and a
bought M2 socket head (F-008) is 2 mm high: no key goes in. Without the switch the lift has no zero. The root block (P-028) is a print, so this comes before the order point.

## Context

- `lanes/docs/findings/T-0301.md`, Evidence and Impacts (cad, mech); `release/guide/ASSEMBLY.md` chapter 21 and its `OPEN`
- `cad/parts/beam_root.py`: `z_home_cradle`, `z_home_slots`, `HS_*`; `lanes/mech/section_check.py`: the "Z home" rows, `HS_X`, `HS_SLOT`, `case_mid`
- ADR-0016 Amendment 4 D4 (how it is set) and ICD-01 section 4, "The ceiling at home"
- T-0408 and T-0417 also change the root block: merge `main` first

## Acceptance criteria

- [ ] Both screws are turned by a named tool with the lift standing where the setting is done; a check in `beam_root.py` or `section_check.py` fails when the tool's path is blocked.
- [ ] The switch still slides ±1.5 mm and still trips 1.0 mm above travel height; the envelope on that side holds and `collide.py` adds no `ACCEPTED` line.
- [ ] D4 says which hard face the 1.0 + 0.9 mm feelers touch while the lift is held under the first lid (the highest thing there today is the soft air tube), and how far that face is from the lid.
- [ ] The finding says where the person stands and reaches from, step by step, so that `docs` can write it (T-0419).
- [ ] The blueprint shows it (`demo/`); lock and positions files follow; `cad`, `demo` and `board` are green.
- [ ] Finding written with evidence tags, Impacts (docs, bom if a screw or nut changes), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The lift stop (`bin_tower_stop`), which can be reached. The reach's home switch (T-0417). The guide (T-0419).

Created by R-20261224-1112-reviewer (2026-12-24) from review of T-0301 (#517).
