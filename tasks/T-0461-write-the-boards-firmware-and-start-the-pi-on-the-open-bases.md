---
id: T-0461
title: Move the board's firmware and the Pi's first start into the assembly guide, on the open bases
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/guide/ASSEMBLY.md, release/guide/SETUP.md, lanes/docs/findings/T-0461.md]
claimed_by: R-20261226-0038-worker-T-0461
---

## Goal

A builder writes the control board's firmware, starts the Pi once and proves the USB cable between them while the bases are still open. In the
closed machine the board, its card slot and both ends of that cable cannot be reached without a tool (T-0300).

## Context

- `lanes/elec/findings/T-0300.md`: "Firmware on the open bases", "Wording for the docs lane" (the `SETUP.md` rows and `ASSEMBLY.md` step 23.3). ICD-02 section 7, the
  table "What a person reaches with the machine closed"
- `release/guide/ASSEMBLY.md` steps 8.6 to 8.12 (the board's first power, the Pi's cord); `release/guide/SETUP.md` chapters 1 and 2 (steps 1.1 to 1.8, 2.1 to 2.6)
- One card serves both: the board's firmware first, then the Pi's system on the same card, then the card into the Pi
- The guide's step numbers are cited in other files: `lanes/docs/findings/T-0424.md` shows how a renumbering was written down. **Never run this together with
  another task that edits the guide's steps: T-0419, T-0442, T-0363, T-0414**

## Acceptance criteria

- [ ] `SETUP.md` chapter 1 and steps 2.1 to 2.6 are steps of the assembly guide on the open bases, after step 8.8 and before a bin goes on; `SETUP.md` starts from
      a Pi that has started once, and no chapter of either guide sends the reader to the board's or the Pi's card slot as part of a first build
- [ ] The part ends with a check that proves card, firmware and cable at once: with both powered, `ls /dev/serial/by-id/` on the Pi shows a name that starts
      `usb-Klipper_`. After it both USB plugs are taped to their sockets, with the tape named by its register row
- [ ] The `OPEN`s that wait on T-0300 in `SETUP.md` (chapter 1's head, steps 1.4, 1.6, 2.4, 2.5) and in `ASSEMBLY.md` step 23.3 are gone, with the finding's wording where a sentence is still
      needed; step 3.2 and the "no network" row no longer offer an Ethernet cable
- [ ] Every renumbered step is in a table in the finding, and every other file that cites one follows; `guide pages` is green
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The user manual (T-0462). Where `firmware.bin` is published (fw). Any change of a part.

Created by R-20261225-2251-reviewer (2026-12-25) from the review of T-0300 (#591).
