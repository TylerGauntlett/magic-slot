---
id: T-0371
title: Bring ADR-0012's part numbers up to the drawing, and close the freeze plan's rows that are already settled
lane: sys
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0012-f1-reconciliation.md, docs/interfaces/README.md, lanes/sys/findings/T-0371.md]
claimed_by: R-20261223-2302-worker-T-0371
---

## Goal

Every printed part number in use (P-027 to P-033) is in ADR-0012 section 7, so `release_checks.py` accepts them in the register and the guides can
name pieces by number. The freeze plan's index shows only rows that are still open, so gate G2's count is true.

## Context

- `lanes/sys/INBOX.md` lines from T-0251, T-0257, T-0285 (P-027 to P-032 missing; `release_checks.py` rejects P-032); review notes of T-0172 (P-031
  and P-033 named by file in the guide) and T-0332 (next free P-034)
- Review note of T-0294: `docs/interfaces/README.md` rows 8 and 18 read "open" though ICD-06 sections 1a and 3 settled both. `order_point.py` counts
  rows 5, 8 and 18 as open today
- ADR-0027 lines on the strut "hooked over the top bin's front": drawn as a tab in a slot, and since Amendment 4 a part of its own (P-033)

## Acceptance criteria

- [ ] ADR-0012 section 7 lists P-027 to P-033 with the names `cad/parts` and the register use; a line of `release_checks.py` or its test fails when a
      P- number in the register is not in the ADR (it does today for P-032: show it passing after).
- [ ] Rows 8 and 18 of the freeze plan are closed with the section that settled each, or the finding says what is still open in them. Row 5 (the tray
      switches) is read against ICD-02 section 3 and ADR-0008 section 3 (one bit for three trays, review note T-0341): closed, or one named task holds it.
- [ ] ADR-0027's "hooks over" wording is corrected to the drawn tab, as a dated mark, not a rewrite.
- [ ] `python3 meta/order_point.py` prints OP-1's open rows as the page now has them.
- [ ] Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Freezing an ICD (the synthesizer, at G2); T-0200's and T-0220's own rows.

Sources: review notes T-0172, T-0285, T-0294, T-0297, T-0332, T-0341.

Created by R-20261223-1241-synthesizer (2026-12-23) from the review notes named above.
