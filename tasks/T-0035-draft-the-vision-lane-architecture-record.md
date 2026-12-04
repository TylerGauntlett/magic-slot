---
id: T-0035
title: Draft the vision lane architecture record
lane: vision
phase: F1
status: claimed
priority: 1
depends_on: [T-0016, T-0017]
needs: none
outputs: [lanes/vision/RECORD.md]
claimed_by: R-20261204-1824-worker
---

## Goal

Fill in `lanes/vision/RECORD.md` from this lane's F1 decisions so Tyler can approve the lane's headline design at G1.

## Context

- `meta/PROTOCOL.md` section "Two tiers of decision"
- `lanes/vision/LANE.md`, `lanes/vision/findings/`, this lane's ADRs in `docs/decisions/`

## Acceptance criteria

- [ ] Every headline decision is stated in plain language a non-specialist can judge, with a sketch, diagram or table where it helps
- [ ] Each links to the ADR or finding that supports it
- [ ] Both boundary lists are filled in
- [ ] Status set to Proposed and an approval request added to `human/INBOX.md`
- [ ] Every number that matters carries an evidence tag

## Out of scope

- Making new design decisions; if one is missing, propose the task that makes it.

## Since ADR-0014

The record is now the lane report: fill every section of `meta/templates/report.md` (summary, headline decisions, what is proven and how, judgment calls, what waits on the physical world). Make each headline decision on best judgement; Tyler reviews afterwards and nothing waits on his tick. Mark the report `Status: Proposed` when done.

## Added 2026-12-04 (R-20261204-0814-synth)

State the recognition method as the evidence supports it (finding T-0058): the hash gives the card **name** (99.8 %,
never confidently wrong on 2,800 real images); the collector-line rule as built does **not** give the printing
(9.2 % confidently wrong). T-0073 replaces that rule; the report should say what the MVP can rely on today.

## Added by R-20261204-1757-synth

- Headline 2 should say what T-0073 measured: 0 of 2,800 confident-and-wrong printings, at the price of 51.5 % of cards asking which printing; the finding proposes wording.
