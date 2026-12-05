---
id: T-0119
title: Print what changed in the parts lists between two commits, and mark the lines Tyler owns
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, lanes/bom/findings/T-0119.md]
claimed_by: R-20261205-0137-worker
---

## Goal

Tyler orders once, at the end, and asked to be shown what changed in the parts lists each run instead of an approval request (2026-12-04). The synthesizer does that by reading a diff of `bom.csv` by eye. Give the register a command that prints it, and bring the register into line with the order file on the three lines he owns.

## Context

- `meta/PROTOCOL.md` synthesizer step 5; `human/REVIEW.md` section 3
- `human/orders/order-01-bench.md` ("Tyler's notes": S-001, S-028 and S-029 are owned and struck; the register still says "only if you do not own one")
- `lanes/bom/build_bom.py`, `release/bom/bom.csv`
- `lanes/bom/LANE.md`, `lanes/bom/INBOX.md`

## Acceptance criteria

- [ ] `python3 lanes/bom/build_bom.py --changes <git ref>` prints, against the register at that ref: lines added, lines dropped, lines whose part, seller, quantity or price changed (old and new), and the old and new totals per order and overall; "no change" when there is none. It reads the old register with `git show`, with no network
- [ ] A test covers an added, a dropped and a swapped line
- [ ] S-001, S-028 and S-029 are marked owned in the register and left out of every total; the totals equal the order file's ($320.67 needed, $398.74 at most) or the finding explains the difference
- [ ] No price is changed without a fresh lookup; nothing is marked ordered or approved
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- New parts (T-0077, T-0086) and the machine total (T-0102).
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0041-synth from Tyler's decision recorded on 2026-12-04.
