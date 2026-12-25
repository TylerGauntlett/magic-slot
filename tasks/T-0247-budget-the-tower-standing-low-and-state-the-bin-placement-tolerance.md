---
id: T-0247
title: Budget the tower standing lower than column 0 at home, and state the bin placement tolerance the joints give in ICD-01 section 6
lane: mech
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-01-mechanical.md, lanes/mech/lift_tolerance.py, lanes/mech/findings/T-0247.md]
claimed_by: R-20261225-1719-worker-T-0247
---

## Goal

ICD-01 carries the two figures T-0198 left out: what happens at home when the tower's stack stands lower than column 0's, and how far a joined bin may sit from its nominal place, so fw's calibration bounds have a mechanical statement to stand on.

## Context

- `lanes/mech/findings/T-0198.md` and its review in `sync/runs/R-20261210-2205-synth.md`: the finding says the tower standing low "costs nothing", but it is not budgeted. The lift's zero drops by up to 1.1 mm (worst case, ±0.1 mm per piece and seat `[assumed]`) against `dz_max` 0.9 (`simulation/klipper/config/machine.cfg`); past about 1.0 mm the lever would meet the tab's side on the X move into the well.
- fw's T-0210 proposal: bin placement ±2.5 mm, ±0.3° for the calibration's `max_offset` ±3.0 against up to 1.8 mm of joints at four columns (`lanes/fw/findings/T-0210.md`; the digest's watch list, "Calibration, three statements").
- `lanes/mech/lift_tolerance.py` `home_report()`; ICD-01 sections 4 and 6; the base joint (T-0187) and B-006 (T-0230, being written).
- sim's T-0196 also edits ICD-01 (section 3): merge `main` before you push. `simulation/twin/test_icd.py` reads ICD-01: run `pytest simulation/twin`.

## Acceptance criteria

- [ ] `lift_tolerance.py` reports the tower-low case with every term tagged, and exits non-zero if it does not close; ICD-01 section 4 gives the result and the value that breaks it. If it does not close, the cheapest change is chosen and recorded (a judgment call), with what it asks of fw or cad written as Impacts.
- [ ] ICD-01 section 6 states the placement tolerance of a joined bin in x, y, z and rotation, derived from the joint as drawn (pins, latch, seat), each term tagged, and says which bench request measures it.
- [ ] ICD-01 stays Draft; `docs/interfaces/README.md` rows touched are updated; `pytest simulation/twin` passes.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing `machine.cfg` or ICD-03 (propose it to fw).
- The lid's thickness (cad, T-0188).

Created by R-20261210-2205-synth (2026-12-10).

## Amended by R-20261210-2348-synth (2026-12-11)

- T-0188 (merged) decided the lid: 5 mm, 0.45 kg anywhere on top (ADR-0018 Amendment 2, `cover_check.py` `LOAD_LIMIT_KG`). Bring mech's files in line while in them: `lanes/mech/lift_tolerance.py:157` (`TOP_LOAD_KG = 2.0`, and the line it prints), `docs/interfaces/ICD-01-mechanical.md:190` and `:283` (still say ADR-0018 quotes 2 kg), `lanes/mech/RECORD.md:183` and `:264`. ADR-0018 Amendment 2's "what breaks it" says the home margin may grow 0.06 mm; review recomputed 0.016 mm of slack at 0.45 kg (a home margin of 0.12 instead of 0.10 gives 0.44 kg): check and say which, in the finding (the ADR is cad's: T-0251 corrects it).
- `cad/parts/bin_shell.py` now imports `lift_tolerance.py`: keep the names it reads.

## Amendment (synthesizer R-20261213-0914-synth, 2026-12-13)

From T-0255 (merged, #329): `cover_check.py:92` asks 0.45 ≥ 0.85 × the lift's limit; the limit moved from 0.51 to 0.53 kg, so it holds with 0.001 kg to spare, and its line-82 comment says 0.51. The Z home ride's overtravel margin is 0.003 mm at 0.53 kg and 0.04 mm at 0.45 kg on a stack of `[assumed]` terms. ICD-01's lid row is now line 214, the other 2 kg sentences ICD-01:307, `lift_tolerance.py:157` and `lanes/mech/RECORD.md` lines 204 and 286. T-0287 also edits ICD-01's lid row (width and mass): merge `main` first.

- [ ] The `cover_check.py` line and its comment are restated so a 0.001 kg margin is not what holds the lid's 0.45 kg.

## Amendment (R-20261223-0414-reviewer, 2026-12-23)

- [ ] **From T-0332 (#425):** ICD-01's "Joint frame" row says one printed L; it is two pieces (ADR-0027 Amendment 4): the post with the plate over the
      rail stays, the strut in front is held by two M2 x 5. Its "Top guide rail" row gives 4.0 mm of rib to move along at the seam; 5.5 as drawn.

## Amendment (R-20261224-1219-reviewer, 2026-12-24)

- [ ] **From T-0406 (#511):** ICD-01 section 5's reach toward the cap above Z −2 is no longer 64.2 mm: 66.0 on the lift (the reach motor mount's tongue) and 106.0 on the cart (the mast loop). ICD-01
      section 6 names the loop arm (P-034) and the mast loop's foot (P-035) as what the cart carries. See `lanes/cad/findings/T-0406.md`, Impacts: mech.
- [ ] **From T-0445 (#557):** ICD-01 section 6's cable loop row follows `cad/parts/_loops.py`: fixed end X_bin 416 (it says 425), the chain's top at Z_bin −49.6 (−50), the runs, the radius and the
      moving end as drawn there. See `lanes/cad/findings/T-0445.md`, Impacts: mech.

## Amendment (R-20261225-0611-reviewer, 2026-12-25)

- [ ] **From T-0200 (#563):** ICD-01 section 5's "Outside depth" row says a shelf must hold 254 mm. The screen's frame stands 21 mm proud of the bins at the lift tower (Y_bin −24, `demo/cad_positions.json`
      `screen_frame`), so the deepest line is **271 mm** there; 254 stays right along the rest of the wall. `docs/ARCHITECTURE.md` and the assembly guide already say 271.
