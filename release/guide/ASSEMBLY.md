# Assembly guide

Status: Skeleton (T-0021, 2026-12-04). Headings only; steps follow `STYLE.md`. The chapter order is a first proposal: where the retriever and the electronics go in relative to the bins is not decided.

## Before you start
<!-- source: STYLE.md (reader, directions, how to read a step); release/MANIFEST.md "How the pieces combine" steps 1-3 -->

### What you need on the table
<!-- source: release/bom/bom.csv, release/print/print-plan.md (does not exist yet) -->

### Tools
<!-- source: gathered from the Tools line of every step; none known yet -->

### How to read a step
<!-- source: STYLE.md -->

## 1. Bases and keys
<!-- source: lanes/cad/findings/T-0067.md, Impacts, docs: "bases and keys" first; pieces bin_base, bin_tower_base, bin_cap_base, bin_key -->

## 2. Track rail
<!-- source: T-0067: "track rail onto the saddles"; ADR-0016 (rail in the base) -->

## 3. Inside the base: control board, Pi, pump and valve
<!-- source: docs/ARCHITECTURE.md section 1 (base module) and section 3 (vacuum, control electronics). Mounts are not drawn; whether it fits is T-0089 -->

## 4. Retriever: cart, mast and lift
<!-- source: docs/ARCHITECTURE.md "The retriever" (track cart, one-piece mast, leadscrew lift); T-0068 draws it -->

## 5. Retriever: beam and pick head
<!-- source: docs/ARCHITECTURE.md "The retriever" (fixed beam, reach axis, cup on a sprung plunger, contact switch); ADR-0002 -->

## 6. Bottom level: bins, lift tower and end cap
<!-- source: T-0067: "bottom bins and tower and cap segments" -->

## 7. Back panels
<!-- source: T-0067: "back panels"; lanes/docs/INBOX.md line from T-0064 and T-0065 -->

## 8. Upper level: bins and clips
<!-- source: T-0067: "upper bins, three clips each"; the input/output bin goes on the top level -->

## 9. Photo station: camera and lights
<!-- source: ADR-0013, docs/ARCHITECTURE.md section 3. Position not settled (T-0088) -->

## 10. Trays and tray switches
<!-- source: ADR-0015 addendum 2; docs/ARCHITECTURE.md (three trays, seated switches); switches T-0071 -->

## 11. Cables and tube
<!-- source: lanes/elec/RECORD.md decision 3 (wiring rules); wiring design is T-0087 -->

## 12. Window panes, lids and top guide rail
<!-- source: T-0067: "panels, lids with the top rail"; piece bin_window -->

## 13. Check before first power
<!-- source: STYLE.md rule 4 (a check closes each chapter); hands over to SETUP.md -->

## Growing the machine
<!-- source: requirement R10; lanes/docs/INBOX.md line from T-0064 and T-0065 -->

### Adding a bin sideways
<!-- source: docs/decisions/ADR-0016-bin-module-mechanics.md, "Growing the wall" -->

### Adding a level
<!-- source: docs/decisions/ADR-0016-bin-module-mechanics.md, "Growing the wall" -->
