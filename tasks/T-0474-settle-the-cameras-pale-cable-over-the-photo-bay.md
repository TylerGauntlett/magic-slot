---
id: T-0474
title: Settle whether the camera's pale flat cable over the photo bay must be blackened or covered
lane: vision
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/vision/, docs/interfaces/ICD-06-recognition.md, lanes/vision/findings/T-0474.md]
claimed_by: R-20261228-2013-worker-T-0474
---

## Goal

ICD-06 section 1a wants what the card can mirror to be matte black. The camera's flat cable is pale and, since ADR-0013 Amendment 3 (T-0274), stands about 17 mm above bay 1's floor. Two review notes (T-0269, T-0274) asked vision to decide whether it is blackened or covered, and ICD-06 does not mention the cable at all. ICD-06 is marked ready to freeze: settle this before G2 freezes it, so the freeze does not carry an open question.

## Context

- `lanes/vision/INBOX.md`, the two lines "from review of T-0269" and "review of T-0274"; `lanes/cad/findings/T-0274.md` (where the cable runs as drawn)
- ICD-06 sections 1 and 1a (grep "matte"); `lanes/vision/BRIDGE-SWEEP.md` and `software/recognition/synth.py` `StationBridge` for how T-0468 put a drawn thing into the picture and scored it on the same cards and seeds
- Where the cable stands against the camera's view and the lights comes from cad (`cad/assembly.py`, the camera's cable instance); figures typed into a vision script are held to cad or to ICD-01 by a test
- Drawn stand-ins are not evidence for real light: every result is `[assumed]` until B-001

## Acceptance criteria

- [ ] The finding says whether the cable is in the camera's view, and whether a glossy card can mirror it into the lens, from the drawn geometry (figures with sources).
- [ ] If it can show: a sweep like T-0468's (same cards and seeds, with and without a pale strip where the cable is, `expected` and `harsh`) says what it costs; the result is a table under `lanes/vision/`.
- [ ] A decision, as a judgment call with its alternative: leave it, blacken it (how, and with what: a register row or something owned, routed to bom), or cover it (routed to cad). ICD-06 gains a row or a sentence for the cable either way, with a change-log line, and stays marked ready unless the finding says why not.
- [ ] *(Added by review of T-0472, 2026-12-26)* The bay's black prints (bay 1, and the lens film's holder P-036, which stands round the lens and faces the card) are to be matte
      black by ICD-06; the bought black spool, S-086, is not sold as matte. The same decision says whether plain black PLA will do, or what else is used (a row for bom, or a
      finish such as matte paint or sanding), and ICD-06 says so.
- [ ] B-001's page gets a step or a note if real light must confirm it (read its `Status:` first). Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Moving the cable or the camera. Changing how a card is located.

Created by R-20261226-1734-synthesizer (2026-12-26): vision held one ready task; two proposals of the same question, merged (C-2149).

## Amendment (R-20261228-1511-synthesizer, 2026-12-28)

The six interface documents are **Frozen** since gate G2 (2026-12-28). If this task changes one: a value, a tolerance or a sentence that names nothing new goes in with one change-log
line; a new or changed name, shape, frame, pin, command or field needs an ADR that names every lane affected (`docs/interfaces/README.md`, ADR-0021 decision 5).
