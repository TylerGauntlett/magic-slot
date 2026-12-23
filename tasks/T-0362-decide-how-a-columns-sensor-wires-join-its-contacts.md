---
id: T-0362
title: Decide how an added column's sensor wires join the joint contacts in its base, with the base going on first and the post last
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0289]
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, lanes/elec/, lanes/elec/findings/T-0362.md]
claimed_by: R-20261223-1743-worker-T-0362
---

## Goal

A column can be finished by hand on a running machine. The new base carries the contacts and goes on first; the post carries both sensors' wires and goes on
last, after the bins. ICD-02 has the wires soldered straight through, nothing is soldered inside the machine, and no plug is named.

## Context

- `lanes/docs/findings/T-0172.md` (Impacts: elec, cad); `release/guide/USER_MANUAL.md` chapters 12 (its second `OPEN`) and 13
- ICD-02 section 6 as T-0289 leaves it; `lanes/elec/scripts/cable_runs.py`; ADR-0027 section 5, Amendments 3 and 4; `demo/grow.json`
- `cad/parts/bin_shell.py` `CONTACT_YZ`, `frame_channels()`; the register rows S-042, S-051, S-077, S-080

## Acceptance criteria

- [ ] One way is chosen (a small plug at the post's foot, a harness long enough to lay the post aside, or another), with what was rejected and why. It is joined
      and parted by hand from behind, before the back cover goes on, and works the same for the starter's columns or the finding says why not.
- [ ] If it needs a part: a real one with size, contact rating or resistance, price and stock `[verified]`, and a line in bom's inbox. Otherwise the wire's extra
      length and where the slack lies.
- [ ] ICD-02 section 6 states it, with the room it needs at the post's foot for T-0309 to draw; the scripts CI runs on ICD-02 pass.
- [ ] A joint left unplugged reads as "open", so the machine does not move; the finding shows it from the circuit.
- [ ] Finding written with evidence tags, Impacts (cad, bom, docs), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Drawing the channel (T-0309); the guide's text (T-0345, T-0363)

Created by R-20261223-1042-reviewer (2026-12-23) from review of T-0172 (#446).

## Amendment (R-20261223-1316-reviewer, 2026-12-23)

T-0289 (#450) is merged: ICD-02 section 6 has a row "At the post's foot" that points here, and each channel is counted in CI.

- [ ] ADR-0019's join table (line 202: every reed's leads 60 mm, all 16 under heat-shrink) follows ICD-02 section 6: lid reeds 60 mm and taped,
      back reeds 40 mm and sleeved. ADR-0005's 13 m line is worded to match. Add a dated amendment line in each; change no decision.
- [ ] A new wire run or a changed route goes into `cable_runs.py` `CHANNELS` and section 6's channel table together, or `elec cables` goes red.
- If cheap, start `W14` in `cable_runs.py` at the wall-end switch's drawn lugs (X +91.3, z −3.3 to −13.5, y 233; T-0305): a few mm.
