---
id: T-0543
title: Take prices and stock counts out of ICD-02, or hold them to the register by a check
lane: elec
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, lanes/elec/, lanes/elec/RECORD.md, lanes/elec/findings/T-0543.md]
claimed_by: R-20261231-1149-worker-T-0543
---

## Goal

ICD-02 section 6 still quotes S-051 at $7.95 with "5 in stock" at Adafruit; since T-0533 the register buys it from a UK shop at $13.00. T-0534 moved the pump and the valve, and the same kind of
note may stand elsewhere in ICD-02 and in `lanes/elec/RECORD.md`'s part table. After this task no price, seller or stock count in elec's frozen document can go stale: it is gone, or a check reads it from `release/bom/bom.csv`.

## Context

- `lanes/bom/findings/T-0533.md` and `lanes/mech/findings/T-0534.md`, Impacts (`elec`)
- ICD-02 is Frozen (C-2344): a price note is no part of the contract, so removing or correcting one needs a change-log line, not an ADR. No pin, output or value of the interface changes here.
- T-0513 also edits ICD-02 (section 7): merge `main` first, keep both sides.

## Acceptance criteria

- [ ] Every price, seller name and stock count in ICD-02 and in `lanes/elec/RECORD.md` is listed in the finding with what the register says today.
- [ ] Each is removed in favour of the register id (S-nnn), or kept and held equal to `release/bom/bom.csv` by a test that a planted difference fails. One change-log line in ICD-02.
- [ ] `elec cables`, `bom` and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Choosing parts or sellers (bom). ICD-02 section 7 (T-0513). The valve's screws (T-0541).

Created by R-20261229-2135-synthesizer (2026-12-29) from the review notes of T-0533 (#753) and T-0534 (#754).
