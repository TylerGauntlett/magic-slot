---
id: T-0551
title: Say how the wire labels are printed and wrapped, so their text can still be read on thin wires
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0540]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0551.md]
claimed_by: R-20261231-0547-worker-T-0551
---

## Goal

The labels we buy (S-069) are made for cables from 6.1 mm across. Our pairs are about 3 mm, so the white print area laps over itself and hides a text printed in its middle `[derived]`.
Step 0.8 says only "print or write the text from the table above". After this task a first builder ends up with labels that can be read.

## Context

- `lanes/bom/findings/T-0540.md`, "Evidence" and "Impacts" (label 57.2 × 25.4 mm, print area 25.4 × 19.1 mm, cables of 6.1 to 12.1 mm) and S-069's row in `release/bom/bom.csv` (sheets for a laser printer only)
- `release/guide/ASSEMBLY.md` step 0.8 and every later step that uses S-069 (`grep -n 'S-069'`); ADR-0019 section 5 (what each label says, a label at both ends)
- `release/guide/STYLE.md`

## Acceptance criteria

- [ ] Step 0.8 says where on the label the text goes, how many lines fit round our thinnest and thickest labelled wires (the arithmetic is in the finding), and which way round it is wrapped: white part first, clear part over it.
- [ ] It says the sheets are for a laser printer, and what a builder without one does (write by hand, with what pen).
- [ ] The later steps that use a label point to step 0.8 and do not repeat it. The step's check includes that the text can be read once the label is on.
- [ ] If the text cannot stay readable on our wires, the finding says so and proposes another way (a flag label, another product) to bom.
- [ ] `guide pages`, `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Another label product or seller (bom). A printable label sheet made from ICD-02's table: propose it if it is worth having.

Created by R-20261230-0211-reviewer (2026-12-30) from the review of T-0540 (#767).
