# User manual

Status: Skeleton (T-0021, 2026-12-04). Headings only; steps follow `STYLE.md`. Chapters 2 to 9 follow the eight app screens in `lanes/app/RECORD.md`.

## 1. The machine in one page
<!-- source: docs/ARCHITECTURE.md "What it does"; lanes/sys/RECORD.md plain-words scope list -->

### The three trays
<!-- source: ADR-0015 addendum 2 (feed, retrieved, reject; the only place cards go in or come out) -->

### What you never need to do
<!-- source: ADR-0015 (the user does not reach inside in normal use; lid off only to clear a fault, conflict 11, T-0070) -->

## 2. Home: what the machine is doing
<!-- source: lanes/app/RECORD.md, screen "Home" -->

## 3. Add cards
<!-- source: screen "Add cards"; ADR-0015 addendum 2 ("set the stack on the feed tray and push it shut") -->

### Cards that come back on the reject tray
<!-- source: docs/ARCHITECTURE.md "Filing (intake)" -->

## 4. Search
<!-- source: screen "Search"; requirement R4 -->

## 5. Retrieve a card or a deck
<!-- source: screen "Retrieve"; requirement R3; ADR-0016 (the tray pops, a hand pulls it out) -->

### How long it takes
<!-- source: lanes/app/findings/T-0019.md (a new deck is a long job; returning a deck together makes the next pull fast); lanes/qa/thresholds.md -->

## 6. Decks: what is out, and returning it
<!-- source: screen "Decks"; requirements, Want: checked out to a deck and checked back in -->

## 7. Review: choosing the right version of a card
<!-- source: screen "Review"; lanes/vision/findings/T-0073.md (the machine knows the card but often asks which version) -->

## 8. When the machine asks for you
<!-- source: screen "Needs attention"; software/service/STATE_MACHINE.md -->

### A card is stuck in a pocket
<!-- source: lanes/docs/INBOX.md line from T-0059 -->

### A card is loose inside
<!-- source: lanes/docs/INBOX.md line from T-0059 -->

### A pocket the machine no longer trusts
<!-- source: docs/interfaces/ICD-05-catalog-schema.md (suspect pocket); screen "Needs attention" -->

### A missing card
<!-- source: docs/interfaces/ICD-05-catalog-schema.md section 3.7; INBOX line from T-0075 -->

## 9. Export for Moxfield
<!-- source: screen "Export and setup"; ADR-0011 decision 4; requirement R4 -->

## 10. Maintenance
<!-- source: release/MANIFEST.md row "User manual" (must cover maintenance); contents unknown until the first build -->

## 11. Troubleshooting
<!-- source: release/MANIFEST.md row "User manual"; docs/interfaces/ICD-03-motion.md (error strings) -->

### Opening the machine to clear a fault
<!-- source: INBOX line from T-0023 (conflict 11); jam access is T-0070 -->

## 12. Adding storage
<!-- source: requirement R10; points to ASSEMBLY.md "Growing the machine" -->

## Words used in this manual
<!-- source: STYLE.md "Words"; docs/ARCHITECTURE.md section 1 -->
