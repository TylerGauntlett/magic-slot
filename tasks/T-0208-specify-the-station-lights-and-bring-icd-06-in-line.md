---
id: T-0208
title: Specify the photo station's lights under one pocket and bring ICD-06 section 1 in line with ADR-0013 Amendment 1
lane: vision
phase: F1
status: claimed
priority: 2
model: fable
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-06-vision.md, lanes/vision/RECORD.md, human/bench/B-001-*.md, lanes/vision/findings/T-0208.md]
claimed_by: R-20261210-1430-worker-T-0208
---

## Goal

Two merges of 2026-12-09 disagree. ADR-0013 Amendment 1 (T-0088) puts the station at pocket 19 over bay 1, photographs the card at travel height through one pocket and accepts a strip up to 2.6 × 3.4 mm of pick head showing beside the card. ICD-06 section 1a (T-0108) allows a band of at most 1 mm at the card's edge, and section 1 still carries the old station (110 mm, strips 60 mm out, card ±5 mm, "not settled"). Settle it in one place so T-0061 can draw the stand and ICD-06 can be marked ready to freeze. Model `fable`: it reconciles elec, vision and cad decisions.

## Context

- `docs/decisions/ADR-0013-*.md` Amendment 1; `lanes/elec/findings/T-0088.md`; `lanes/vision/findings/T-0108.md`, `lanes/vision/BACKGROUND-SWEEP.md`, `lanes/vision/background_sweep.py`
- Reviews of #213 and #217 in `sync/runs/R-20261209-0523-synth.md`: the card is 63.5 × 88.9 in ICD-01 line 39 (the sweep's strip used 63 × 88); the window is mostly strip, not wall, at the ADR's 1.45 mm tolerance; light evenness (short ends at 0.37 of edge light, T-0157) and strip length (ICD-06 says 100 mm pieces, bay 1 is 90.3 mm long) were never weighed
- `fw` T-0128: the hover height at pocket 19 moves with level 1's offset, +0.9 / −2.0 mm
- T-0181 (vision, ready) also edits ICD-06: build on whichever merges first

## Acceptance criteria

- [ ] One decision, with numbers, between: lowering the card into the pocket (ADR-0013 says none; +0.39 s per card and a firmware step), software that finds the card against an empty-station picture (unwritten; 89 % confident on stand-ins), or a changed band limit. Recorded as a judgment call with the cost to switch; if it changes ADR-0013 Amendment 1, write Amendment 2 there and say so in the finding's Impacts for elec.
- [ ] ICD-06 section 1 rows carry the decided figures (112.8 mm, 30.7 px/mm, strip position and length, crossed polarisers, card tolerance as a number, where the station is); section 1a's window row names the tolerance; the card size is ICD-01's.
- [ ] Strip length and light evenness are stated for bay 1, by calculation or by the sweep, with the value that would break it.
- [ ] `lanes/vision/RECORD.md` lines on the station agree; B-001 part A gains the rows for the machine's arrangement (background grey level, the band, polariser glare). No verdict is written on B-001.
- [ ] Evidence tags. Finding with Impacts (cad T-0061, elec, fw, app, bom: polariser film and a grey spool are lines to come), Proposed next tasks and Judgment calls.

## Out of scope

- Drawing the stand (T-0061). The locate software itself (proposed in vision's inbox).

## Amendment (R-20261209-1540-synth, 2026-12-09)

- From T-0061 (merged): the stand's strip seats run bay 1's whole 90.3 mm and are open at both ends, so any strip length up to 90.3 mm fits (S-004 cuts every 25 mm: 75 mm is the longest piece); if the head's grey faces must be in the picture the rest gains a grey plate above Z 142.8 and nothing else moves. T-0217 (cad) draws the station into the bin after this task.
