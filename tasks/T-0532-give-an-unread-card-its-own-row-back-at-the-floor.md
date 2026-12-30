---
id: T-0532
title: Give a card the camera could not read its own row back at the pocket's floor, when only one card can be it
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0499]
needs: none
outputs: [software/service/pickplace.py, software/service/STATE_MACHINE.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0532.md]
claimed_by: R-20261230-2222-worker-T-0532
---

## Goal

Since T-0499 a pocket check keeps the place of a card it read as `none`. Still, that card's old row goes `missing` and a second row on the reject tray waits for a person to name it, although often
exactly one card of the pocket was read by nobody and it lay at that very place. After this task such a card has one row again, or the finding shows with the soak's counts why it must not.

## Context

- `lanes/app/findings/T-0499.md`: "Proposed next tasks" and the first two judgment calls (a stray at the very same place is the risk)
- `software/service/pickplace.py`: `_rematch` (`unread`, `whole`), `_keep_read`, `_reseat`; `software/service/STATE_MACHINE.md` section 6 and section 9, T-0499's table (phantom missing)
- `docs/interfaces/ICD-05-catalog-schema.md` section 3.4: no frozen table, view or column changes
- The card lies on the reject tray afterwards: its row must say so, and a person must still be able to see that the camera could not read it

## Acceptance criteria

- [ ] The soak first counts how many phantom missing cards are of this kind (one card of the pocket unread, one `none`, the same place).
- [ ] Those get their own row back at the floor, with the new row removed as `rematch` does; two unread cards, a `none` at another place, or a card a person named meanwhile change nothing. A test for each.
- [ ] A stray that cannot be read, lying where a card was taken away unseen, is tested, and the finding says what the catalog then claims and how a person finds out.
- [ ] The soak still shows no wrong settle and no case without a known cause; section 9 has the new row beside T-0499's.
- [ ] `service`, `sim e2e` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Reading the card a second time. How often a real card reads `none`: B-001.

Created by R-20261229-1517-reviewer (2026-12-29) from T-0499's finding (#747).
