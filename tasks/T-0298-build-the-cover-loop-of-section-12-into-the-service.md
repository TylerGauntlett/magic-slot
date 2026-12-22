---
id: T-0298
title: Build the cover loop of STATE_MACHINE section 12 into the service, with the right cause when a cover stays open in mid-carry
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0291]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, software/service/STATE_MACHINE.md, lanes/app/findings/T-0298.md]
claimed_by: R-20261222-1912-worker-T-0298
---

## Goal

T-0261 wrote the cover loop as section 12 of `software/service/STATE_MACHINE.md` and marked it "not exercised": no
code carries it out. T-0281's review read one consequence from the code: with the cover loop opened and **still open**
in mid-carry, `_set_down_for_count`'s `HOME` is refused `E_COVER_OPEN`, `_home` wraps it as `HomeFailed`, and the job
ends `FAULT` (`home_failed`) with the card held and the pump on. Safe, but the wrong cause word for the person: the app
should say "close the cover" and carry on when it closes.

## Context

- `lanes/app/findings/T-0261.md` and `T-0281.md` ("Proposed next tasks"); `STATE_MACHINE.md` section 12 and the
  `count_lost_held` row of section 4; ICD-04's `covers.closed` (read by section).
- `Twin.open_cover` / `close_cover` exist since T-0229.
- After T-0291 (same three files; `test_every_transition…` catches a badly merged table).
- Added on review of T-0291: `reverify_stopped` joined the `CHECK` on `pocket_check_log.cause` (ICD-05 2), and
  `CREATE TABLE IF NOT EXISTS` changes no `CHECK` on a table already there. In a catalog made before T-0291 the first stopped
  re-verify's mark is refused by SQLite, inside start-up too (read from the code, not run).

## Acceptance criteria

- [ ] `E_COVER_OPEN` is handled before the retry count; the `COVER` state exists with its `cover_open` item; the touches
      owed after an unasked opening in a job are done, as section 12 says (or section 12 is corrected with the reason).
- [ ] A cover opened and still open with a card held does not end in `home_failed`: the job waits in `COVER`, the card
      stays held, and the job carries on when the loop closes. A test reproduces the old outcome on today's code first.
- [ ] Tests open the twin's loop at every cycle state; the "not exercised" marks in section 12 are replaced by those tests.
- [ ] `holds_the_starter` and `counted_before_beyond` are deleted from `test_pickplace.py`.
- [ ] `pytest software` passes and `sim e2e` is green on the pull request's head; ICD-04 changes only if a name changes.
- [ ] A catalog whose `pocket_check_log` lacks `reverify_stopped` opens and can be marked (`Machine._migrate` rebuilds the
      table, with a test), or ICD-05 3.9 says catalogs from before the G2 freeze are not carried over.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The decklist parser (ICD-04 2e) and keeping photos (2f): app, proposed. The firmware's side of the loop.

Created by R-20261214-1504-synth (2026-12-14).
