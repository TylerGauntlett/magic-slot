---
id: T-0549
title: Hold the guides' first-build lines to B-007's readings by a check, and let the user manual's tags name B-007
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0542, T-0529]
needs: none
outputs: [release/guide/USER_MANUAL.md, release/guide/ASSEMBLY.md, lanes/docs/, .github/workflows/guide-pages.yml, lanes/docs/findings/T-0549.md]
claimed_by: R-20261231-0807-worker-T-0549
---

## Goal

Since T-0510 the assembly guide and the setup guide name every reading of B-007 (`**First build:**` lines, "reading 1.7 of B-007"). Nothing notices when a B-007 step is moved, added or taken out, or when a guide step moves away from
B-007's "When". The user manual still says "settled by the first build" where B-007 has a reading. After this task a test holds the two together and the manual names B-007.

## Context

- `lanes/docs/findings/T-0510.md`: Evidence (which reading at which step), Proposed next tasks; `release/guide/STYLE.md` rule 10
- `human/bench/B-007-first-build.md`: the `### Step` headings and each step's "When"; `lanes/docs/check_guides.py` and `test_check_guides.py` (extend them, no second reader)
- Runs after T-0542 (the same checker) and T-0529 (which changes B-007's steps)

## Acceptance criteria

- [ ] A test fails when a reading of B-007 is named in no guide, when a guide names one that does not exist, and when B-007's "When" names a guide step (`A-…`, `S-…`) that does not carry the reading; one planted fault for each.
- [ ] `human/bench/B-007-first-build.md` is in both path lists of `guide-pages.yml`, so a change to it starts the test.
- [ ] Every tag of `USER_MANUAL.md` that says "settled by the first build" names the reading of B-007 that settles it, or the finding says that there is none.
- [ ] `ASSEMBLY.md` step 14.7 has the "First build:" line for reading 1.9 of B-007 (the strip that sets the beam square, T-0525). On B-007's page 1.9 stands between 1.3 and 1.4 on purpose: the test does not ask for the readings in number order.
- [ ] A chapter or step number that one guide names in another ("step 3.5 of the setup guide") is looked up in the guide it names, not in the one it stands in; a planted wrong number fails. `headings()` and `named_numbers()` in `test_check_guides.py` (T-0542) can be used again.
- [ ] The user manual's first mention of B-007 says where that page is: its reader may not have read the start of the other guides (T-0550).
- [ ] No step is renumbered. `guide pages`, `release checks` and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- New readings or pass marks in B-007 (qa). The guide's pin (OP-10).

Created by R-20261229-2327-reviewer (2026-12-29) from the review of T-0510 (#762).

Note from R-20261230-0641-synthesizer (2026-12-30, review note of T-0513): this task edits `USER_MANUAL.md`. While there, step 19.3 says the retriever stands "about 12 cm" left of the column; the near side has 13 mm to spare (`lanes/elec/scripts/bins_out.py`), so write "at least 12 cm".

The criteria on numbers between guides and on where B-007 is were added by R-20261231-0547-reviewer (2026-12-31) from the reviews of T-0542 (#820) and T-0550 (#821).
