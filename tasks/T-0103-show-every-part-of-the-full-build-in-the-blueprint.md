---
id: T-0103
title: Show every part of the full build in the blueprint: motors, drives, electronics, power and plumbing
lane: demo
phase: F1
status: claimed
priority: 0
depends_on: []
needs: none
outputs: [demo/components.json, demo/build.py, demo/template.html, demo/preview-closed.png, demo/preview-xray.png, demo/tests/, lanes/demo/RECORD.md, lanes/demo/findings/T-0103.md]
claimed_by: R-20261204-1819-worker
---

## Goal

Today the blueprint shows the printed bins and the retriever's motion. Make it show the whole machine a builder
would assemble, so every lane can see how its pieces fit with the others: every bought and electrical part in place,
moving with its axis where it moves, connected by its belt, screw, wire or tube, and identifiable by click.
The working replay that exists today keeps working throughout.

## Context

- `docs/decisions/ADR-0022-demo-lane.md`, `docs/decisions/ADR-0017-demo-is-the-blueprint.md`, `lanes/demo/LANE.md`
- `release/bom/bom.csv` (the parts list), `docs/ARCHITECTURE.md` (subsystems), `docs/decisions/ADR-0003-axes.md`,
  ADR-0013 (camera and Pi), ADR-0015 and ADR-0016 (enclosed bins, tower, base), ADR-0020 if merged (lift homing)
- `docs/interfaces/ICD-02-electrical.md`; open placement tasks whose answers will replace your guesses:
  T-0089 (base layout), T-0088 (photo station), T-0087 (wiring), T-0071 (cable loops), T-0069 (tray latch)
- T-0102 (bom) adds a machine / bench only / owned column to `bom.csv`; once merged, use it for the coverage check
- `demo/README.md`, `cad/manifest.lock.json`, `simulation/twin/params.py`

## Acceptance criteria

- [ ] `demo/components.json` lists one entry per physical part instance: BOM id (`S-nnn`), name, owning lane,
      category (motion, electronics, power, pneumatics, light/camera, switches, wiring), envelope in mm with an
      evidence tag (looked-up datasheet `[verified: …]`, otherwise `[assumed]`), position and rotation in the 3 × 2
      wall, the twin axis it rides on if it moves, what it connects to, and fidelity (`concept`, `designed`, `proven`).
- [ ] A test in CI fails if any BOM row with a physical presence is neither in `components.json` nor in its
      `excluded` list with a reason (tools, spares, comparison parts, consumables).
- [ ] Motion parts are shown in place and move with the replay: the three steppers, the track belt with its pulleys
      and idlers on the rail, the lift leadscrew, nut and coupler on the column, the reach drive, gantry wheels.
- [ ] Electronics, power and pneumatics are shown in place: control board, Pi, camera, light, pump, valve, vacuum
      sensor, suction cup, the 24 V adapter brick outside the enclosure with its cord and the DC jack in the base,
      the Pi supply, switches; wire and tube runs drawn as paths through the cable loops.
- [ ] The machine has no screen (ADR-0022 decision 5); the blueprint shows where the user interacts instead (the
      web app on a phone or browser), and does not draw a display.
- [ ] Views: toggle each category on and off; an exploded view that separates modules and lifts bought parts off
      their mounts; clicking any part shows its BOM id, owning lane, source file and fidelity. Placeholders and
      bought parts are visually distinct from designed printed parts and never look finished.
- [ ] Every placement nobody has decided is a judgment call listed in the finding and sent to the owning lane's
      inbox (mech, elec, cad) as a proposal; parts that do not fit where they must go are reported as conflicts,
      not hidden.
- [ ] `python3 demo/build.py --check` passes; `python3 demo/preview.py` re-run so the README pictures show the full build.
- [ ] `lanes/demo/RECORD.md` drafted: what the lane delivers, what the blueprint now shows and what it does not yet.
- [ ] Finding written with Impacts and Proposed next tasks. If this is too big for one session, the output is a
      decomposition into child tasks in lane `demo` (priority 0) with the inventory (`components.json`) done first.

## Out of scope

- Choosing parts (elec, mech, bom) or designing mounts and brackets (cad). Physics, Blender, photoreal rendering.
- Moving the positions into `cad/`'s assembly manifest: T-0080 does that once T-0079 lands.
