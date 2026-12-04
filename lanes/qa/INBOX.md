# Inbox — `qa`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0035: TH-R2 (5 to 10 % of cards to review) cannot be met by the rule that meets TH-R1 (never sure and wrong): 51.5 % ask. T-0090 restates it, split by `none` and `name_only` → see `lanes/vision/RECORD.md`
- from T-0072: B-002 needs a home-repeatability stage and its switch at the top (T-0090) → see `lanes/fw/findings/T-0072.md`
- from T-0084: the panel calls a part "proven" when a bench file's `Status:` contains "pass"; define that word (T-0090). Threshold tags are read from the opening sentence of `lanes/qa/thresholds.md` → see `lanes/sim/findings/T-0084.md`
- from T-0021: `check_guides.py --release` is a ready F5 check; T-0107 runs the plain check in CI → see `lanes/docs/findings/T-0021.md`
- from T-0078 (own lane, review): loose ends in T-0107. T-0068 added two path triggers to `cad.yml` → see `lanes/qa/findings/T-0078.md`
- from Tyler (2026-12-04, human-assist): he owns a CanaKit Pi 4 4 GB kit (32 GB card with NOOBS, card reader, 3.5 A supply, case, fan) and a Freenove RFID starter kit (contents unverified: look up Freenove's own parts list). T-0090: write B-001 and B-002 for these, including re-imaging the card, and use the Freenove breadboard, jumpers and 5 V power module where its parts list confirms them → see `human/orders/order-01-bench.md` "Tyler's notes"
- from T-0023: `thresholds.md` was written before T-0058, T-0059 and ADR-0016 merged: split TH-R1 into wrong name and wrong printing; TH-Y1 (±0.25 mm) and TH-Y5 (1.0 mm droop) are tighter than ADR-0016's design estimate; the three-touch confirm differs from the state machine's second touch (conflicts 7, 12; T-0090) → see `docs/interfaces/README.md`
- from T-0075: `PRAGMA synchronous = FULL` is now a requirement of ICD-05 and testable in the power-loss tests; commit time on a Pi 4 SD card is `[assumed]` acceptable and could ride along with B-003/B-004 → see `lanes/app/findings/T-0075.md`
- from T-0033: RK-20 (two supplies switched on in either order) still has no bench step; add it to B-002 stage 2 (T-0090) → see `lanes/elec/findings/T-0033.md`
- from T-0022: B-001 and B-002 list parts that O-001 re-sourced (LED strip S-004 with clip leads S-030, US vacuum parts, Lee spring S-016); the bench requests must match what Tyler will receive (T-0090) → see `lanes/bom/findings/T-0022.md`
- from ADR-0017 (Tyler, 2026-12-04): **the demo is the project's blueprint**: direction and outcome for every lane. A headline decision is not done until the blueprint shows it. The collision check and the blueprint's `--check` become gate evidence for G2 → see `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- from T-0058: set the name threshold and the printing threshold **separately**: "0 confident and wrong" is met for names and not for printings; B-001 part B needs pairs that differ only by a stamp (prerelease or promo with its ordinary printing, a List card with its original) → see `lanes/vision/findings/T-0058.md`
- from T-0059: thresholds the state machine exposes: mismatch height (half a card), mouth height, pick attempts, command timeout; at 0.05 mm touch noise 0.35 wrong pockets per 300 cards get through, so 0.03 mm (1σ) stands; B-002 must measure touch repeatability **with a card on the cup** → see `software/service/STATE_MACHINE.md`
- from T-0064: four proposed B-002 steps (23–26: tray seat, release force, pop, droop) will need thresholds once T-0069 adds them → see `docs/decisions/ADR-0016-bin-module-mechanics.md`
- from ADR-0015 addendum 2 (Tyler, 2026-12-04): **front eject trays replace the lid caddies.** Feed, retrieved and reject piles slide out through the front of one input/output bin; the lid is unbroken. T-0020 needs a tray re-seating repeatability threshold (instead of the caddy one) → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from ADR-0015 addendum (Tyler, 2026-12-04): **the user never reaches inside**: feed, retrieved and reject piles sit in **lift-out caddies**; retriever-raised presentation is an upgrade. T-0020 needs a caddy re-seating repeatability threshold → see `docs/decisions/ADR-0015-enclosed-modular-bins.md`
- from T-0002: T-0020 must give seconds per move a pass number (B-002 has it as "record only") and set failure-rate thresholds from a 1,930-move deck pull; → see `lanes/sys/findings/T-0002.md`
- from T-0013: B-003's thresholds are provisional. → see `lanes/cad/findings/T-0013.md`
- from T-0017: T-0020 can take "confident and wrong" and "sent to review" as the two recognition measures; → see `lanes/vision/findings/T-0017.md`
- from T-0041: candidate threshold for touch repeatability: 0.03 mm (1 sigma) for a false-alarm rate near 1 in 3,000 checks. → see `lanes/sim/findings/T-0041.md`
- from T-0050: T-0020 owns the height difference that counts as a mismatch (ICD-05 section 3.6). → see `lanes/sys/findings/T-0050.md`
- from T-0053: with identification at intake only, the undetected-double threshold in T-0020 rests on stack-height detection alone for every later move. → see `lanes/elec/findings/T-0053.md`
- from T-0054: five new provisional thresholds in B-002's Record table need confirming. → see `lanes/mech/findings/T-0054.md`
- from T-0018: `ident_log` keeps vision results and user corrections side by side, so recognition accuracy can be measured from the database → see `docs/interfaces/ICD-05-catalog-schema.md`
- from T-0016: B-001 carries provisional thresholds (A1–A7, B1–B5) for T-0020 to confirm or replace → see `human/bench/B-001-recognition-bench.md`
- from T-0015: Klipper's `PROBE_ACCURACY` gives the touch-repeatability statistic B-002 asks for → see `lanes/fw/findings/T-0015.md`
- from T-0012: the `cad` workflow is a model for T-0003; the 250 mm limit is now a tested CI rule → see `lanes/cad/findings/T-0012.md`
- from T-0011: thresholds to adopt: place error within ±0.75 mm in X and Y; no lift sink when unpowered → see `docs/decisions/ADR-0003-axes.md`
- from T-0010: B-002 carries provisional pass thresholds and ADR-0002 five roller-feeder triggers for T-0020 to confirm; 500 clean cycles only bound the failure rate below about 0.6 % → see `docs/decisions/ADR-0002-pick-head.md`
- from T-0019: set the acceptable pick-failure rate in T-0020 from a 2,000-move deck pull, not from single retrievals → see `lanes/app/findings/T-0019.md`
- from T-0063: on assumed speeds a card filed on the bottom level takes 23.5 s against 18.0 s on the top, and 100 cards spread evenly take about 35 min, not 30. Say whether 18 s is per card or a mean (added to T-0090) → see `lanes/sim/findings/T-0063.md`
- from T-0073: the printing threshold can be "0 `exact` results with the wrong printing" (0 of 2,800 in CI). B-001 part B should add stamped-twin pairs and a Mystery Booster or List card (added to T-0090) → see `lanes/vision/findings/T-0073.md`
- from T-0067: the shelf joint that carries an upper bin has no pass threshold; B-005 (T-0095) proposes one → see `lanes/cad/findings/T-0067.md`
- from T-0030: after the G2 freeze a bench result would change an ICD number by a change-log line, not an ADR; object before G2 if each should be reviewed → see `lanes/sys/findings/T-0030.md`
- from T-0066: RK-24 now retires at G4 audited running (TH-S1 to TH-S5); RK-20 is still a gap (T-0090) → see `lanes/sys/findings/T-0066.md`
- from T-0034: the fw report lists what CI can prove next and what only B-002 stage 2 can → see `lanes/fw/RECORD.md`
