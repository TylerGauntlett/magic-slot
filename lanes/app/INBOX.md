# Inbox — `app`

The synthesizer routes other lanes' findings here. Newest first.

- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. Deck-pull and intake times will be re-reported from real move times (T-0082) → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0058: the review queue is large (34 % of cards with OCR, 48 % without) and its common item is "name known, pick the printing"; retrieval by name is unaffected, exports with prices are; T-0062 should treat an unreviewed card's printing as uncertain → see `lanes/vision/findings/T-0058.md`
- from T-0064: a dig that crosses levels costs about 2.5 s each way (trip to the well); keep a scratch pocket per level and plan by level → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from T-0065: a pile on a tray sits 1.8 mm higher than in a storage pocket; without a floor offset per pocket, counts on trays are off by six cards → see `lanes/cad/findings/T-0065.md`
- from T-0059: ICD-05 and `STATE_MACHINE.md` disagree on five points (T-0075 amends the ICD); planner obligations from section 8 belong in T-0062 → see `lanes/app/findings/T-0059.md`
- from ADR-0015 addendum 2 (Tyler, 2026-12-04): **front eject trays replace the lid caddies.** Feed, retrieved and reject piles slide out through the front of one input/output bin; the lid is unbroken. The app ejects the retrieved tray when a job is done and refuses to run with a tray open → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 addendum (Tyler, 2026-12-04): **the user never reaches inside**: feed, retrieved and reject piles sit in **lift-out caddies**; retriever-raised presentation is an upgrade. The app says when the retrieved caddy is ready and refuses to run with a caddy missing → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 (Tyler, 2026-12-04): the machine is **enclosed, stackable tissue-box bins** with the track and retriever inside a back corridor, and **feed / retrieved piles under openings on top**. Intake reads from a top feed pile of up to 100 cards; retrieved cards collect in a top pile the user empties → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0014 (2026-12-04): judgment call C-06 — Moxfield CSV import/export **tolerant of column variants** (accept the known third-party header sets, report unknown columns), verified the first time Tyler imports → see `human/REVIEW.md`
- from T-0002: RK-13 (deck pulls) has no retiring activity. → see `lanes/sys/findings/T-0002.md`
- from T-0017: the review queue is a normal path, not an exception. → see `lanes/vision/findings/T-0017.md`
- from T-0040: nothing here exercises Moonraker. → see `lanes/sim/findings/T-0040.md`
- from T-0041: the pick-and-place state machine needs, per pocket, (a) a suspect flag, (b) the last measured height, kept across restarts, and (c) the rule that a card moved out of a… → see `lanes/sim/findings/T-0041.md`
- from T-0041: please ship the ICD-05 schema and `replay()` as importable code. → see `lanes/sim/findings/T-0041.md`
- from T-0050: ICD-05 has a new append-only `pocket_check_log` and `pocket_state` view (section 3.6). → see `lanes/sys/findings/T-0050.md`
- from T-0051: if foil and plain thickness differ by more than 0.05 mm, counting cards from stack height needs a thickness per card type, and the catalog needs to know which cards ar… → see `lanes/mech/findings/T-0051.md`
- from T-0053: intake is pick → draw back to the station → stop → photograph → file. → see `lanes/elec/findings/T-0053.md`
- from T-0018: (own lane) proposed and not yet tasks: Moxfield exporter (waits on Q-006), Scryfall bulk loader, in-flight moves and crash recovery (after ICD-03), shared reference implementation of ICD-05 → see `lanes/app/findings/T-0018.md`
- from T-0016: setup needs a one-time focus sweep per machine, stored as a calibration value → see `docs/decisions/ADR-0006-camera.md`
- from T-0015: the service owns pick-and-place sequencing and every decision (a Klipper macro cannot branch on what it measured); call named macros only, never raw moves; stop uses `/printer/emergency_stop`; after a fault re-home and mark the pockets involved unverified → see `lanes/fw/findings/T-0015.md`
- from T-0011: the calibration screen must capture per-column and per-level offsets, not one origin → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: stack-height detection finds a double pick one visit late, so the catalog needs a "suspect pocket" state and a re-verify operation. The ICD-05 draft has neither yet → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0001: T-0019 should sweep 12, 20 and 30 s per move; Moxfield import columns are unverified → see `docs/evidence-audit.md`
- from ADR-0011 (human-assist, 2026-12-01): remote view, export and Moxfield interop stay in this lane; ICD-04 needs export and deck-import endpoints; T-0036 must carry decisions 2 and 4 into headline 1 → see `docs/decisions/ADR-0011-remote-access-and-interop.md`
- from Tyler (2026-12-01): "Decks should be entered into the catalog fairly quickly but can take minutes to return cards." Intake speed is the priority; whole-deck pulls taking hours are not accepted until he answers Q-008 → see `human/INBOX.md`
- from T-0019: (own lane) proposed incremental decisions for the planner: `relocate` digging and `returns-pocket` placement. Proposed, not yet tasks: decklist planner with copy choice; steady-state study. T-0036 (record) is now unblocked and must carry the deck-pull times into headline 3 → see `lanes/app/findings/T-0019.md`
