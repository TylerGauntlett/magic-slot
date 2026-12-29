---
id: T-0500
title: Fetch newer card data from the app, or decide that it comes only with a new install and say so in both guides
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [software/service/, software/app/web/app.js, release/guide/USER_MANUAL.md, release/guide/SETUP.md, lanes/app/findings/T-0500.md]
claimed_by: R-20261229-1643-worker-T-0500
---

## Goal

The user manual (chapter 10, an `OPEN` mark) and `SETUP.md` step 6.2 both tell a person that newer card data is fetched "from the app". The app has no button for it, and ICD-06 section 5's
"Check for an update" is the one part of the service's half that is not built. After this task the guides and the machine say the same thing.

## Context

- `docs/interfaces/ICD-06-vision.md` section 5, the row "Check for an update" and "What the service must do" (the document is Frozen or about to be: build what it says, add no name)
- `lanes/docs/findings/T-0449.md`, "Proposed next tasks"; `lanes/app/findings/T-0324.md` and `T-0341.md` (what of section 5 is built), by section
- `software/recognition/card_data`: `locked()` is taken before anything touches `.index.*` (ICD-06 section 5)
- Agent sessions and the playground cannot reach the release pages; CI can (`vision-index.yml` publishes the `index-*` releases)

## Acceptance criteria

- [ ] Decided and recorded as a judgment call: built now, or card data comes only with a new install until after the first build. Cheapest to reverse wins.
- [ ] If built: More › Setup shows the card data's date and count and "Check for an update"; the service does what ICD-06 section 5 says, refuses an index naming a set its software does not
      know, and never fetches in the background; tests against a stand-in release, the lock included.
- [ ] If not built: ICD-06 section 5 keeps its mark, and the app says how card data is renewed.
- [ ] Either way the manual's `OPEN` and `SETUP.md` step 6.2 say what a person really does (merge `main` first if T-0462 is open).
- [ ] `service`, `guide pages` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- How the index is built and published (vision). Updating the software itself.

Created by R-20261228-1511-synthesizer (2026-12-28) from the review note of T-0449 (#695).
