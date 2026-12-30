---
id: T-0573
title: Say in both guides how the cover sensors' wires lie in the bases and how the plug goes into the post's foot
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0309]
needs: none
outputs: [release/guide/ASSEMBLY.md, release/guide/USER_MANUAL.md, lanes/docs/findings/T-0573.md]
claimed_by: R-20261230-2215-worker-T-0573
---

## Goal

T-0309 drew the way of the cover sensors' wires through the bases and the plug's pocket in each joint frame's foot. The two guides still say neither is drawn, in seven `OPEN`s. After this task they say what
the builder does, so the cold read for the order point (T-0570) can start.

## Context

- `lanes/cad/findings/T-0309.md`: "What is drawn" and "How the wires and the plug go in (for the guides)", six points. The order matters: the lead's bare end goes in **from behind, before it is soldered**.
- The `OPEN`s: `grep -n "T-0309" release/guide/*.md` (`ASSEMBLY.md`: two after step 2.9, one each in chapters 6, 23 and 24; `USER_MANUAL.md`: chapters 13 and 16).
- `docs/interfaces/ICD-02-electrical.md` section 6, rows "Wire", "The base's two wires on the plug's lead" and "The plug's room"; `lanes/docs/findings/T-0385.md` (chapter 1, where the leads are soldered).
- The pocket's size is `[assumed]` until B-006 step 3.12; whether the bars print whole and a hand can hook the wires is `[assumed]` until B-006 Part C.

## Acceptance criteria

- [ ] No `OPEN` in `release/guide/` names T-0309. Chapter 1 or 2 has the lead go in from behind before its joints are soldered; the joints lie in front of y 82; the wires are taped down where the groove is open, and a straight edge
      over the tape between the rack's curb and the back wall shows nothing standing up (the track motor's shaft turns 1.0 mm above the floor there).
- [ ] The post goes on with the lead in its notch and not under the foot (assembly step 24.2, manual step 13.2); the plug and its spare lead go into the pocket behind the three bars, before the back cover, with the mast parked elsewhere
      (24.11 and the manual's step), and nothing stands in front of the post's front face.
- [ ] `W15`'s way across the front of the base is said, or its `OPEN` stays under another task with the reason.
- [ ] Any picture a changed step needs comes from the drawn parts. `guide pages`, `release checks` and `board` pass. Evidence tags; finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Redrawing anything in `cad/`. B-006's page (T-0574). The screen's flat cable (T-0197).

Created by R-20261230-2046-reviewer (2026-12-30) from T-0309's review (#804).
